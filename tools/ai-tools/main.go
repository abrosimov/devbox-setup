package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"os/signal"
	"slices"
	"syscall"

	"github.com/abrosimov/devbox-setup/tools/ai-tools/internal/catalogue"
)

const (
	exitOK      = 0
	exitFailed  = 1
	exitUsage   = 2
	usageHeader = `Usage: ai-tools <command> [--root DIR]

Commands:
  index   regenerate ai/tools/index.json from every tool.json
  check   validate manifests, layout, the language rule and the index
  test    run every tool's declared test

`
)

func main() {
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	code := run(ctx, os.Args[1:], os.Stdout, os.Stderr)
	stop()
	os.Exit(code)
}

// console keeps the first write error so that output failures can decide the exit code once.
type console struct {
	w   io.Writer
	err error
}

func (c *console) print(text string) {
	if c.err == nil {
		_, c.err = io.WriteString(c.w, text)
	}
}

func run(ctx context.Context, args []string, stdout, stderr io.Writer) int {
	out := &console{w: stdout}
	errOut := &console{w: stderr}
	code := dispatch(ctx, args, out, errOut)
	if code == exitOK && out.err != nil {
		return exitFailed
	}
	return code
}

func dispatch(ctx context.Context, args []string, out, errOut *console) int {
	if len(args) == 0 {
		errOut.print(usageHeader)
		return exitUsage
	}
	command := args[0]
	switch command {
	case "help", "-h", "-help", "--help":
		out.print(usageHeader)
		return exitOK
	case "index", "check", "test":
	default:
		errOut.print(fmt.Sprintf("ai-tools: unknown command %q\n\n%s", command, usageHeader))
		return exitUsage
	}

	flags := flag.NewFlagSet("ai-tools "+command, flag.ContinueOnError)
	flags.SetOutput(errOut.w)
	root := flags.String("root", ".", "repository root")
	if err := flags.Parse(args[1:]); err != nil {
		if errors.Is(err, flag.ErrHelp) {
			return exitOK
		}
		return exitUsage
	}
	if flags.NArg() > 0 {
		errOut.print(fmt.Sprintf("ai-tools %s: unexpected arguments %q\n", command, flags.Args()))
		return exitUsage
	}

	cat, openProblems, err := catalogue.Open(ctx, *root)
	if err != nil {
		errOut.print(fmt.Sprintf("ai-tools %s: %v\n", command, err))
		return exitFailed
	}
	switch command {
	case "index":
		return runIndex(cat, openProblems, out, errOut)
	case "check":
		return runCheck(cat, openProblems, out, errOut)
	default:
		return runTests(ctx, cat, openProblems, out, errOut)
	}
}

func runIndex(cat *catalogue.Catalogue, openProblems []catalogue.Problem, out, errOut *console) int {
	if len(openProblems) > 0 {
		report(errOut, openProblems)
		errOut.print(fmt.Sprintf("ai-tools index: not written, %d problems\n", len(openProblems)))
		return exitFailed
	}
	if err := cat.WriteIndex(); err != nil {
		errOut.print(fmt.Sprintf("ai-tools index: %v\n", err))
		return exitFailed
	}
	out.print(fmt.Sprintf("wrote %s/%s with %d tools\n", catalogue.ToolsDir, catalogue.IndexFile, cat.ToolCount()))
	return exitOK
}

func runCheck(cat *catalogue.Catalogue, openProblems []catalogue.Problem, out, errOut *console) int {
	problems, err := cat.Check(openProblems)
	if err != nil {
		errOut.print(fmt.Sprintf("ai-tools check: %v\n", err))
		return exitFailed
	}
	if len(problems) > 0 {
		report(errOut, problems)
		errOut.print(fmt.Sprintf("ai-tools check: %d problems\n", len(problems)))
		return exitFailed
	}
	out.print(fmt.Sprintf("ai-tools check: %d tools, no problems\n", cat.ToolCount()))
	return exitOK
}

func runTests(ctx context.Context, cat *catalogue.Catalogue, openProblems []catalogue.Problem, out, errOut *console) int {
	result, err := cat.RunTests(ctx, out.w, errOut.w)
	failures := slices.Concat(openProblems, result.Failures)
	for _, untested := range result.Untested {
		out.print("no test declared: " + untested + "\n")
	}
	report(errOut, failures)
	if err != nil {
		errOut.print(fmt.Sprintf("ai-tools test: %v\n", err))
		return exitFailed
	}
	out.print(fmt.Sprintf("ai-tools test: %d passed, %d failed\n", result.Passed, len(failures)))
	if len(failures) > 0 {
		return exitFailed
	}
	return exitOK
}

func report(c *console, problems []catalogue.Problem) {
	for _, p := range problems {
		c.print(p.String() + "\n")
	}
}
