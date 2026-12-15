package catalogue

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path"
	"path/filepath"
	"strings"
)

const shebangReadLimit = 256

const (
	envShortOptionsWithValue = "CLPSUau"
	envSplitString           = 'S'
	envSplitWhitespace       = " \t\n\v\f\r"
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
	envControlEscapes = map[byte]byte{'f': '\f', 'n': '\n', 'r': '\r', 't': '\t', 'v': '\v'}
)

func forbiddenLanguage(language string) bool {
	name := programName(strings.TrimSpace(language))
	return name == "shell" || forbiddenInterpreters[name]
}

// programName strips a version suffix, so that perl5.36 and ksh93 are recognised.
func programName(name string) string {
	return strings.TrimRight(strings.ToLower(name), "0123456789.")
}

// interpreterOf names the program an argument vector or shebang starts, looking through env.
func interpreterOf(argv []string) string {
	for len(argv) > 0 {
		name := programName(path.Base(argv[0]))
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
			args = append(splitEnvString(value), args...)
		}
	}
	return nil
}

// splitEnvString splits a -S value as GNU env does, leaving ${NAME} unexpanded. Strings GNU env
// rejects are split leniently instead, so that a malformed string cannot hide a program name.
func splitEnvString(s string) []string {
	var (
		args  []string
		arg   strings.Builder
		inArg bool
		quote byte
	)
	endArg := func() {
		if inArg {
			args = append(args, arg.String())
			arg.Reset()
			inArg = false
		}
	}
	for i := 0; i < len(s); i++ {
		c := s[i]
		switch {
		case quote == '\'' && c == '\\' && i+1 < len(s) && (s[i+1] == '\\' || s[i+1] == '\''):
			i++
			arg.WriteByte(s[i])
		case quote != 0 && c == quote:
			quote = 0
		case quote == '\'':
			arg.WriteByte(c)
		case quote == 0 && (c == '\'' || c == '"'):
			quote = c
			inArg = true
		case quote == 0 && strings.IndexByte(envSplitWhitespace, c) >= 0:
			endArg()
		case quote == 0 && c == '#' && !inArg:
			return args
		case c == '\\':
			if i+1 == len(s) {
				continue
			}
			i++
			switch e := s[i]; e {
			case '_':
				if quote == 0 {
					endArg()
					continue
				}
				arg.WriteByte(' ')
			case 'c':
				endArg()
				return args
			default:
				if control, ok := envControlEscapes[e]; ok {
					e = control
				}
				arg.WriteByte(e)
			}
			inArg = true
		default:
			arg.WriteByte(c)
			inArg = true
		}
	}
	endArg()
	return args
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
		target, err := linkTarget(diskPath(root, f))
		if err != nil {
			problems.add(repoPath(f), err.Error())
			continue
		}
		if forbiddenInterpreters[programName(filepath.Base(target))] {
			problems.add(repoPath(f), "links to "+target+": shell and Perl are forbidden under "+ToolsDir)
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

func linkTarget(file string) (string, error) {
	info, err := os.Lstat(file)
	if err != nil {
		return "", fmt.Errorf("inspecting file: %w", err)
	}
	if info.Mode()&fs.ModeSymlink == 0 {
		return "", nil
	}
	target, err := os.Readlink(file)
	if err != nil {
		return "", fmt.Errorf("reading link: %w", err)
	}
	return target, nil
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
	interpreter := interpreterOf(strings.Fields(string(line)))
	if forbiddenInterpreters[interpreter] {
		return interpreter, nil
	}
	if linux := interpreterOf(linuxShebangArgv(string(line))); forbiddenInterpreters[linux] {
		return linux, nil
	}
	return interpreter, nil
}

// linuxShebangArgv splits a shebang line as the Linux kernel does: the interpreter path, then the
// rest of the line as one argument, which env -S then splits with its quotes intact.
func linuxShebangArgv(line string) []string {
	line = strings.Trim(line, " \t")
	if line == "" {
		return nil
	}
	i := strings.IndexAny(line, " \t")
	if i < 0 {
		return []string{line}
	}
	return []string{line[:i], strings.TrimLeft(line[i+1:], " \t")}
}
