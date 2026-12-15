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

var (
	forbiddenInterpreters = map[string]bool{
		"sh": true, "bash": true, "dash": true, "ash": true, "zsh": true, "fish": true,
		"ksh": true, "mksh": true, "csh": true, "tcsh": true, "perl": true,
	}
	forbiddenExtensions = map[string]bool{
		".sh": true, ".bash": true, ".zsh": true, ".fish": true, ".ksh": true, ".csh": true, ".tcsh": true,
		".pl": true, ".pm": true,
	}
)

func forbiddenLanguage(language string) bool {
	name := strings.ToLower(strings.TrimSpace(language))
	return name == "shell" || forbiddenInterpreters[name]
}

// interpreterOf names the program an argument vector or shebang starts, looking through env,
// and strips version suffixes so that perl5.36 and ksh93 are recognised.
func interpreterOf(argv []string) string {
	if len(argv) == 0 {
		return ""
	}
	name := path.Base(argv[0])
	if name == "env" {
		name = ""
		for _, arg := range argv[1:] {
			if strings.HasPrefix(arg, "-") || strings.Contains(arg, "=") {
				continue
			}
			if fields := strings.Fields(arg); len(fields) > 0 {
				name = path.Base(fields[0])
			}
			break
		}
	}
	return strings.TrimRight(strings.ToLower(name), "0123456789.")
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
