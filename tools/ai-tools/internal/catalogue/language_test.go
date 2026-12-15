package catalogue_test

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/suite"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
)

type LanguageTestSuite struct {
	CatalogueTestSuite
}

func TestLanguageTestSuite(t *testing.T) {
	suite.Run(t, new(LanguageTestSuite))
}

func (s *LanguageTestSuite) TestLanguageField() {
	cases := []struct {
		language string
		invalid  bool
	}{
		{language: "python"},
		{language: "go"},
		{language: "Python"},
		{language: "typescript"},
		{language: "shell", invalid: true},
		{language: "Shell", invalid: true},
		{language: "bash", invalid: true},
		{language: "Bash", invalid: true},
		{language: " zsh ", invalid: true},
		{language: "sh", invalid: true},
		{language: "dash", invalid: true},
		{language: "fish", invalid: true},
		{language: "ksh", invalid: true},
		{language: "csh", invalid: true},
		{language: "tcsh", invalid: true},
		{language: "perl", invalid: true},
		{language: "perl5", invalid: true},
		{language: "ksh93", invalid: true},
		{language: "PERL", invalid: true},
		{language: "pwsh", invalid: true},
		{language: "powershell", invalid: true},
		{language: "PowerShell", invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.language, func() {
			s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Language = tc.language }))

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath("area/foo")), s.check())
		})
	}
}

func (s *LanguageTestSuite) TestForbiddenFileExtensions() {
	cases := []struct {
		file    string
		invalid bool
	}{
		{file: "run.py"},
		{file: "main.go"},
		{file: "notes.sh.txt"},
		{file: "shell.py"},
		{file: "run.sh", invalid: true},
		{file: "run.bash", invalid: true},
		{file: "run.zsh", invalid: true},
		{file: "run.fish", invalid: true},
		{file: "run.ksh", invalid: true},
		{file: "run.csh", invalid: true},
		{file: "run.tcsh", invalid: true},
		{file: "run.pl", invalid: true},
		{file: "run.pm", invalid: true},
		{file: "run.PL", invalid: true},
		{file: "run.Sh", invalid: true},
		{file: "run.ps1", invalid: true},
		{file: "run.PS1", invalid: true},
		{file: "mod.psm1", invalid: true},
		{file: "scripts/nested/run.fish", invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.file, func() {
			s.addTool("area/foo", areaTool("foo"))
			s.write("area/foo/"+tc.file, "print('x')\n")

			s.Require().Equal(expectedPaths(tc.invalid, toolPath("area/foo/"+tc.file)), s.check())
		})
	}
}

func (s *LanguageTestSuite) TestForbiddenExtensionAtTopLevelIsReported() {
	s.write("setup.sh", "echo hi\n")

	s.Require().Equal([]string{toolPath("setup.sh")}, s.check())
}

func (s *LanguageTestSuite) TestShebangs() {
	cases := []struct {
		name    string
		content string
		invalid bool
	}{
		{name: "no shebang", content: "print('x')\n"},
		{name: "empty file", content: ""},
		{name: "bare shebang marker", content: "#!"},
		{name: "python3 through env", content: "#!/usr/bin/env python3\nprint('x')\n"},
		{name: "python3 directly", content: "#!/usr/bin/python3\n"},
		{name: "python through env -S with flags", content: "#!/usr/bin/env -S python3 -u\n"},
		{name: "shell named only after the first line", content: "print('x')\n#!/bin/bash\n"},
		{name: "shell named in a comment", content: "# runs bash later\n"},
		{name: "bash", content: "#!/bin/bash\necho hi\n", invalid: true},
		{name: "sh", content: "#!/bin/sh\n", invalid: true},
		{name: "dash", content: "#!/bin/dash\n", invalid: true},
		{name: "bash through env", content: "#!/usr/bin/env bash\n", invalid: true},
		{name: "bash through env -S", content: "#!/usr/bin/env -S bash -e\n", invalid: true},
		{name: "bash through env with an assignment", content: "#!/usr/bin/env FOO=1 bash\n", invalid: true},
		{name: "bash through env -i", content: "#!/usr/bin/env -i bash\n", invalid: true},
		{name: "bash through env -S after a quoted assignment", content: "#!/usr/bin/env -S FOO='a b' bash\n", invalid: true},
		{name: "bash through env -S as a quoted word", content: "#!/usr/bin/env -S \"bash\" -e\n", invalid: true},
		{name: "perl with a version suffix", content: "#!/usr/bin/env perl5.36\n", invalid: true},
		{name: "perl with a flag", content: "#!/usr/bin/perl -w\n", invalid: true},
		{name: "ksh with a version suffix", content: "#!/bin/ksh93\n", invalid: true},
		{name: "fish", content: "#!/usr/bin/fish\n", invalid: true},
		{name: "space after the marker", content: "#! /bin/zsh\n", invalid: true},
		{name: "uppercase interpreter", content: "#!/bin/BASH\n", invalid: true},
		{name: "carriage return line ending", content: "#!/bin/bash\r\necho hi\r\n", invalid: true},
		{name: "doubled space inside env line", content: "#!/usr/bin/env   bash\n", invalid: true},
		{name: "shell shebang with no newline", content: "#!/bin/bash", invalid: true},
		{name: "pwsh through env", content: "#!/usr/bin/env pwsh\n", invalid: true},
		{name: "bash through env through env", content: "#!/usr/bin/env /usr/bin/env bash\n", invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			s.addTool("area/foo", areaTool("foo"))
			s.write("area/foo/entry", tc.content)

			s.Require().Equal(expectedPaths(tc.invalid, toolPath("area/foo/entry")), s.check())
		})
	}
}

func (s *LanguageTestSuite) TestShellShebangIsFoundWhateverTheFileIsNamed() {
	names := []string{"main.py", "entry", "run.txt", "données.py", "with space.py", "dir with space/x.py"}
	for _, name := range names {
		s.Run(name, func() {
			s.addTool("area/foo", areaTool("foo"))
			s.write("area/foo/"+name, "#!/bin/bash\n")

			s.Require().Equal([]string{toolPath("area/foo/" + name)}, s.check())
		})
	}
}

func (s *LanguageTestSuite) TestShebangLongerThanTheReadLimitStillIdentifiesTheInterpreter() {
	padding := make([]byte, 300)
	for i := range padding {
		padding[i] = 'x'
	}
	s.addTool("area/foo", areaTool("foo"))
	s.write("area/foo/entry", "#!/bin/bash "+string(padding)+"\n")

	s.Require().Equal([]string{toolPath("area/foo/entry")}, s.check())
}

func (s *LanguageTestSuite) TestSymlinks() {
	cases := []struct {
		name    string
		target  func(dir string) string
		invalid bool
	}{
		{name: "absolute path to python3", target: func(string) string { return "/usr/bin/python3" }},
		{name: "absolute path to sh", target: func(string) string { return "/bin/sh" }, invalid: true},
		{name: "relative path to sh", target: func(dir string) string {
			resolved, err := filepath.EvalSymlinks(dir)
			s.Require().NoError(err)
			rel, err := filepath.Rel(resolved, "/bin/sh")
			s.Require().NoError(err)
			return rel
		}, invalid: true},
		{name: "relative bash name", target: func(string) string { return "bash" }, invalid: true},
		{name: "absolute path to perl with a version suffix", target: func(string) string { return "/usr/bin/perl5.36" }, invalid: true},
		{name: "existing file named perl with a version suffix", target: func(string) string {
			s.write("area/foo/perl5.36", "print('x')\n")
			return "perl5.36"
		}, invalid: true},
		{name: "dangling link", target: func(string) string { return "missing-target" }, invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			s.addTool("area/foo", areaTool("foo"))
			dir := filepath.Join(s.root, "ai", "tools", "area", "foo")
			s.Require().NoError(os.Symlink(tc.target(dir), filepath.Join(dir, "run")))
			s.git("add", "--", "ai/tools/area/foo/run")

			s.Require().Equal(expectedPaths(tc.invalid, toolPath("area/foo/run")), s.check())
		})
	}
}

func (s *LanguageTestSuite) TestCommandInterpreters() {
	cases := []struct {
		name    string
		argv    []string
		invalid bool
	}{
		{name: "python script", argv: []string{"python3", "x"}},
		{name: "python through env", argv: []string{"env", "FOO=1", "python3", "x"}},
		{name: "python through absolute env", argv: []string{"/usr/bin/env", "python3"}},
		{name: "go run", argv: []string{"go", "run", "."}},
		{name: "shell named only as an argument", argv: []string{"python3", "bash"}},
		{name: "bash", argv: []string{"bash", "x"}, invalid: true},
		{name: "sh -c", argv: []string{"/bin/sh", "-c", "echo hi"}, invalid: true},
		{name: "zsh alone", argv: []string{"zsh"}, invalid: true},
		{name: "fish", argv: []string{"fish", "x"}, invalid: true},
		{name: "uppercase bash", argv: []string{"BASH", "x"}, invalid: true},
		{name: "perl with a version suffix", argv: []string{"perl5.36", "x"}, invalid: true},
		{name: "perl through env with an assignment", argv: []string{"env", "FOO=1", "perl", "x"}, invalid: true},
		{name: "bash through absolute env", argv: []string{"/usr/bin/env", "bash"}, invalid: true},
		{name: "bash through env after a separator", argv: []string{"env", "--", "bash"}, invalid: true},
		{name: "bash through env -i", argv: []string{"env", "-i", "bash", "x"}, invalid: true},
		{name: "bash through env -S string", argv: []string{"env", "-S", "bash -e"}, invalid: true},
		{name: "env -u with no value", argv: []string{"env", "-u"}},
		{name: "env -u NAME python", argv: []string{"env", "-u", "HOME", "python3"}},
		{name: "env command named after an assignment", argv: []string{"env", "FOO=1", "-i", "bash"}},
		{name: "pwsh", argv: []string{"pwsh", "x"}, invalid: true},
		{name: "powershell", argv: []string{"powershell", "x"}, invalid: true},
		{name: "pwsh by absolute path", argv: []string{"/usr/local/bin/pwsh"}, invalid: true},
		{name: "mixed case PowerShell", argv: []string{"PowerShell", "x"}, invalid: true},
		{name: "pwsh through env", argv: []string{"env", "pwsh"}, invalid: true},
		{name: "bash through env -u attached value", argv: []string{"env", "-uHOME", "bash"}, invalid: true},
		{name: "bash through env -iu", argv: []string{"env", "-iu", "HOME", "bash"}, invalid: true},
		{name: "bash through env -iu attached value", argv: []string{"env", "-iuHOME", "bash"}, invalid: true},
		{name: "bash through env --unset=NAME", argv: []string{"env", "--unset=HOME", "bash"}, invalid: true},
		{name: "bash through env --chdir=DIR", argv: []string{"env", "--chdir=/tmp", "bash"}, invalid: true},
		{name: "bash through env --argv0=NAME", argv: []string{"env", "--argv0=x", "bash"}, invalid: true},
		{name: "bash through env --unset NAME", argv: []string{"env", "--unset", "HOME", "bash"}, invalid: true},
		{name: "bash through env --chdir DIR", argv: []string{"env", "--chdir", "/tmp", "bash"}, invalid: true},
		{name: "bash through env abbreviated --uns", argv: []string{"env", "--uns", "HOME", "bash"}, invalid: true},
		{name: "bash through env -P", argv: []string{"env", "-P", "/bin", "bash"}, invalid: true},
		{name: "bash through env -L", argv: []string{"env", "-L", "user", "bash"}, invalid: true},
		{name: "bash through env -U", argv: []string{"env", "-U", "user", "bash"}, invalid: true},
		{name: "bash through env -a", argv: []string{"env", "-a", "name", "bash"}, invalid: true},
		{name: "bash through env --block-signal", argv: []string{"env", "--block-signal", "bash"}, invalid: true},
		{name: "bash through env --ignore-signal=SIG", argv: []string{"env", "--ignore-signal=INT", "bash"}, invalid: true},
		{name: "bash through env -S with a single-quoted program", argv: []string{"env", "-S", "'bash' -c true"}, invalid: true},
		{name: "bash through env -S with a double-quoted program", argv: []string{"env", "-S", "\"bash\" -c true"}, invalid: true},
		{name: "bash through env -S with an option", argv: []string{"env", "-S", "-u HOME bash"}, invalid: true},
		{name: "bash through env -S with an assignment", argv: []string{"env", "-S", "FOO=1 bash"}, invalid: true},
		{name: "bash through env --split-string=", argv: []string{"env", "--split-string=bash -e"}, invalid: true},
		{name: "bash through env after a separator and an assignment", argv: []string{"env", "--", "FOO=1", "bash"}, invalid: true},
		{name: "bash through env after a lone dash", argv: []string{"env", "-", "bash"}, invalid: true},
		{name: "bash through env through env", argv: []string{"env", "env", "bash"}, invalid: true},
		{name: "bash through uppercase absolute env", argv: []string{"/usr/bin/ENV", "bash"}, invalid: true},
		{name: "env -S backslash-underscore inside a word", argv: []string{"env", "-S", "a\\_bash"}},
		{name: "env -S leading backslash-underscore", argv: []string{"env", "-S", "\\_bash"}, invalid: true},
		{name: "env -S comment from the start", argv: []string{"env", "-S", "#bash"}},
		{name: "env -S comment after a program", argv: []string{"env", "-S", "bash #x"}, invalid: true},
		{name: "env -S backslash-c ends the string", argv: []string{"env", "-S", "bash\\c ignored"}, invalid: true},
		{name: "env -S unterminated single quote", argv: []string{"env", "-S", "'bash"}, invalid: true},
		{name: "env -S backslash before an ordinary letter", argv: []string{"env", "-S", "\\bash"}, invalid: true},
		{name: "env -S quoted program name with a space", argv: []string{"env", "-S", "\"ba sh\""}},
	}
	fields := []struct {
		name string
		set  func(*aitoolsv1.Tool, []string)
	}{
		{name: "run", set: func(t *aitoolsv1.Tool, argv []string) { t.Run = argv }},
		{name: "dry_run", set: func(t *aitoolsv1.Tool, argv []string) { t.DryRun = argv }},
		{name: "test", set: func(t *aitoolsv1.Tool, argv []string) { t.Test = argv }},
	}
	for _, field := range fields {
		for _, tc := range cases {
			s.Run(field.name+"/"+tc.name, func() {
				s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { field.set(t, tc.argv) }))

				s.Require().Equal(expectedPaths(tc.invalid, manifestPath("area/foo")), s.check())
			})
		}
	}
}

// env options that take a value must not make the value look like the program env starts.
func (s *LanguageTestSuite) TestEnvOptionWithAnArgumentDoesNotHideTheInterpreter() {
	argvCases := []struct {
		name string
		argv []string
	}{
		{name: "env -u NAME bash", argv: []string{"env", "-u", "HOME", "bash", "x"}},
		{name: "env -C DIR bash", argv: []string{"env", "-C", "/tmp", "bash", "x"}},
		{name: "env -u NAME perl", argv: []string{"env", "-u", "HOME", "perl", "x"}},
	}
	for _, tc := range argvCases {
		s.Run("argv "+tc.name, func() {
			s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Run = tc.argv }))

			s.Require().Equal([]string{manifestPath("area/foo")}, s.check())
		})
	}

	s.Run("shebang env -u NAME bash", func() {
		s.addTool("area/foo", areaTool("foo"))
		s.write("area/foo/entry", "#!/usr/bin/env -u HOME bash\n")

		s.Require().Equal([]string{toolPath("area/foo/entry")}, s.check())
	})
}
