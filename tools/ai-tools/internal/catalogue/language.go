package catalogue

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"os"
	"path"
	"strings"
)

const shebangReadLimit = 256

const (
	envShortOptionsWithValue = "CLPSUau"
	envSplitString           = 'S'
)

var (
	forbiddenInterpreters = map[string]bool{
		"sh": true, "bash": true, "dash": true, "ash": true, "zsh": true, "fish": true,
		"ksh": true, "mksh": true, "csh": true, "tcsh": true, "pwsh": true, "powershell": true,
		"perl": true,
	}
	forbiddenExtensions = map[string]bool{
		".sh": true, ".bash": true, ".zsh": true, ".fish": true, ".ksh": true, ".csh": true, ".tcsh": true,
		".ps1": true, ".psm1": true, ".pl": true, ".pm": true,
	}
	// GNU env long options mapped to the short option they share, 0 when they take no separate value;
	// the signal options take a value only when it is attached with "=".
	envLongOptions = map[string]byte{
		"argv0": 'a', "chdir": 'C', "split-string": envSplitString, "unset": 'u',
		"block-signal": 0, "default-signal": 0, "ignore-signal": 0, "list-signal-handling": 0,
		"ignore-environment": 0, "null": 0, "debug": 0, "help": 0, "version": 0,
	}
)

func forbiddenLanguage(language string) bool {
	name := strings.ToLower(strings.TrimSpace(language))
	return name == "shell" || forbiddenInterpreters[name]
}

// interpreterOf names the program an argument vector or shebang starts, looking through env,
// and strips version suffixes so that perl5.36 and ksh93 are recognised.
func interpreterOf(argv []string) string {
	for len(argv) > 0 {
		name := strings.TrimRight(strings.ToLower(path.Base(argv[0])), "0123456789.")
		if name != "env" {
			return name
		}
		argv = envCommand(argv[1:])
	}
	return ""
}

// envCommand returns the command env runs, parsing options as GNU and BSD env do: options first,
// then NAME=VALUE assignments, then the command; -S splits its value into further arguments.
func envCommand(args []string) []string {
	for len(args) > 0 {
		arg := args[0]
		args = args[1:]
		var option byte
		var value string
		var attached bool
		switch {
		case arg == "--":
			return withoutAssignments(args)
		case arg == "-":
			continue
		case strings.HasPrefix(arg, "--"):
			option, value, attached = envLongOption(arg[2:])
		case strings.HasPrefix(arg, "-"):
			option, value, attached = envShortOption(arg[1:])
		default:
			return withoutAssignments(append([]string{arg}, args...))
		}
		if option == 0 {
			continue
		}
		if !attached {
			if len(args) == 0 {
				return nil
			}
			value, args = args[0], args[1:]
		}
		if option == envSplitString {
			args = append(strings.Fields(value), args...)
		}
	}
	return nil
}

func envShortOption(cluster string) (option byte, value string, attached bool) {
	for i := range len(cluster) {
		if strings.IndexByte(envShortOptionsWithValue, cluster[i]) >= 0 {
			return cluster[i], cluster[i+1:], i+1 < len(cluster)
		}
	}
	return 0, "", false
}

// envLongOption accepts unambiguous prefixes, as getopt_long does.
func envLongOption(arg string) (option byte, value string, attached bool) {
	name, value, attached := strings.Cut(arg, "=")
	option, ok := envLongOptions[name]
	if !ok {
		matches := 0
		for long, short := range envLongOptions {
			if strings.HasPrefix(long, name) {
				matches++
				option = short
			}
		}
		if matches != 1 {
			return 0, "", false
		}
	}
	if option == 0 {
		return 0, "", false
	}
	return option, value, attached
}

func withoutAssignments(args []string) []string {
	for len(args) > 0 && strings.Contains(args[0], "=") {
		args = args[1:]
	}
	return args
}

func checkLanguageOnDisk(root string, files []string, problems *problemSet) {
	for _, f := range files {
		if ext := strings.ToLower(path.Ext(f)); forbiddenExtensions[ext] {
			problems.add(repoPath(f), ext+" files are not allowed: shell and Perl are forbidden under "+ToolsDir)
			continue
		}
		interpreter, err := shebangInterpreter(diskPath(root, f))
		if err != nil {
			problems.add(repoPath(f), err.Error())
			continue
		}
		if forbiddenInterpreters[interpreter] {
			problems.add(repoPath(f), "shebang runs "+interpreter+": shell and Perl are forbidden under "+ToolsDir)
		}
	}
}

func shebangInterpreter(file string) (string, error) {
	f, err := os.Open(file)
	if err != nil {
		return "", fmt.Errorf("reading shebang: %w", err)
	}
	head := make([]byte, shebangReadLimit)
	n, err := io.ReadFull(f, head)
	if errors.Is(err, io.EOF) || errors.Is(err, io.ErrUnexpectedEOF) {
		err = nil
	}
	if err = errors.Join(err, f.Close()); err != nil {
		return "", fmt.Errorf("reading shebang: %w", err)
	}
	line, ok := bytes.CutPrefix(head[:n], []byte("#!"))
	if !ok {
		return "", nil
	}
	line, _, _ = bytes.Cut(line, []byte("\n"))
	return interpreterOf(strings.Fields(string(line))), nil
}
