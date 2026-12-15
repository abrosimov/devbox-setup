package catalogue

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"
)

type Catalogue struct {
	root  string
	files []string
	tools []tool
}

func (c *Catalogue) ToolCount() int {
	return len(c.tools)
}

func (c *Catalogue) indexPath() string {
	return filepath.Join(c.root, filepath.FromSlash(ToolsDir), IndexFile)
}

// Open reads every manifest; the problems it returns are layout and parse errors, and the
// catalogue then holds only the tools that loaded.
func Open(ctx context.Context, root string) (*Catalogue, []Problem, error) {
	files, err := listFiles(ctx, root)
	if err != nil {
		return nil, nil, err
	}
	var problems problemSet
	tools := load(root, discover(files, &problems), &problems)
	return &Catalogue{root: root, files: files, tools: tools}, problems.sorted(), nil
}

func (c *Catalogue) WriteIndex() error {
	rendered, err := renderIndex(buildIndex(c.tools))
	if err != nil {
		return err
	}
	if err := os.MkdirAll(filepath.Dir(c.indexPath()), 0o755); err != nil {
		return fmt.Errorf("creating %s: %w", ToolsDir, err)
	}
	if err := os.WriteFile(c.indexPath(), rendered, 0o644); err != nil {
		return fmt.Errorf("writing %s/%s: %w", ToolsDir, IndexFile, err)
	}
	return nil
}

// Check returns the validation problems; the index is compared only when every manifest loaded,
// because an index of a partial catalogue would report a misleading difference.
func (c *Catalogue) Check(openProblems []Problem) ([]Problem, error) {
	var problems problemSet
	for _, p := range openProblems {
		problems.add(p.Path, p.Message)
	}
	validate(c.tools, &problems)
	checkLanguageOnDisk(c.root, c.files, &problems)

	if len(openProblems) == 0 && len(c.files) > 0 {
		if err := c.checkIndex(&problems); err != nil {
			return nil, err
		}
	}
	return problems.sorted(), nil
}

func (c *Catalogue) checkIndex(problems *problemSet) error {
	want, err := renderIndex(buildIndex(c.tools))
	if err != nil {
		return err
	}
	got, err := os.ReadFile(c.indexPath())
	indexPath := repoPath(IndexFile)
	switch {
	case errors.Is(err, fs.ErrNotExist):
		problems.add(indexPath, "missing; run `ai-tools index`")
	case err != nil:
		return fmt.Errorf("reading %s: %w", indexPath, err)
	case !bytes.Equal(got, want):
		problems.add(indexPath, "out of date; run `ai-tools index`")
	}
	return nil
}

type TestResult struct {
	Passed   int
	Untested []string
	Failures []Problem
}

func (c *Catalogue) RunTests(ctx context.Context, stdout, stderr io.Writer) (TestResult, error) {
	var result TestResult
	for _, t := range c.tools {
		if err := ctx.Err(); err != nil {
			return result, fmt.Errorf("running tests: %w", err)
		}
		argv := t.manifest.GetTest()
		if len(argv) == 0 {
			result.Untested = append(result.Untested, t.path())
			continue
		}
		if refused := argvProblems("test", argv); len(refused) > 0 {
			result.Failures = append(result.Failures, Problem{Path: t.path(), Message: "test not run: " + strings.Join(refused, "; ")})
			continue
		}

		if _, err := fmt.Fprintf(stdout, "=== RUN  %s: %s\n", t.path(), strings.Join(argv, " ")); err != nil {
			return result, fmt.Errorf("writing test output: %w", err)
		}
		cmd := exec.CommandContext(ctx, argv[0], argv[1:]...)
		cmd.Dir = c.root
		cmd.Stdout = stdout
		cmd.Stderr = stderr
		start := time.Now()
		runErr := cmd.Run()
		elapsed := time.Since(start).Round(time.Millisecond)

		verdict := "PASS"
		if runErr != nil {
			verdict = "FAIL"
			result.Failures = append(result.Failures, Problem{Path: t.path(), Message: "test failed: " + runErr.Error()})
		} else {
			result.Passed++
		}
		if _, err := fmt.Fprintf(stdout, "--- %s %s (%s)\n", verdict, t.path(), elapsed); err != nil {
			return result, fmt.Errorf("writing test output: %w", err)
		}
	}
	return result, nil
}
