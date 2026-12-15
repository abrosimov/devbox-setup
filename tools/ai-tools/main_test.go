package main_test

import (
	"bytes"
	"os"
	"os/exec"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/suite"
	"google.golang.org/protobuf/encoding/protojson"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
)

const (
	exitOK     = 0
	exitFailed = 1
	exitUsage  = 2
	indexRel   = "ai/tools/index.json"
)

type MainTestSuite struct {
	suite.Suite
	binary string
	root   string
}

func TestMainTestSuite(t *testing.T) {
	suite.Run(t, new(MainTestSuite))
}

type outcome struct {
	code   int
	stdout string
	stderr string
}

func (s *MainTestSuite) SetupSuite() {
	s.binary = filepath.Join(s.T().TempDir(), "ai-tools")
	out, err := exec.CommandContext(s.T().Context(), "go", "build", "-o", s.binary, ".").CombinedOutput()
	s.Require().NoError(err, string(out))
}

func (s *MainTestSuite) SetupTest() {
	s.reset()
}

func (s *MainTestSuite) SetupSubTest() {
	s.reset()
}

func (s *MainTestSuite) reset() {
	t := s.T()
	t.Setenv("GIT_CONFIG_GLOBAL", os.DevNull)
	t.Setenv("GIT_CONFIG_NOSYSTEM", "1")
	s.root = t.TempDir()
	out, err := exec.CommandContext(t.Context(), "git", "-C", s.root, "init", "-q").CombinedOutput()
	s.Require().NoError(err, string(out))
}

func (s *MainTestSuite) run(dir string, args ...string) outcome {
	cmd := exec.CommandContext(s.T().Context(), s.binary, args...)
	cmd.Dir = dir
	var stdout, stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	err := cmd.Run()
	code := exitOK
	if err != nil {
		var exitErr *exec.ExitError
		s.Require().ErrorAs(err, &exitErr)
		code = exitErr.ExitCode()
	}
	return outcome{code: code, stdout: stdout.String(), stderr: stderr.String()}
}

func (s *MainTestSuite) runInRoot(args ...string) outcome {
	return s.run(s.T().TempDir(), append(args, "--root", s.root)...)
}

func (s *MainTestSuite) writeFile(rel, content string) {
	full := filepath.Join(s.root, filepath.FromSlash(rel))
	s.Require().NoError(os.MkdirAll(filepath.Dir(full), 0o755))
	s.Require().NoError(os.WriteFile(full, []byte(content), 0o644))
}

func (s *MainTestSuite) addTool(slug string, edit func(*aitoolsv1.Tool)) {
	tool := &aitoolsv1.Tool{
		Slug:     slug,
		Title:    "A tool",
		Purpose:  "Does one thing",
		Status:   aitoolsv1.Status_STATUS_REUSABLE,
		Language: "python",
		Run:      []string{"python3", "main.py"},
		Test:     []string{s.binary, "help"},
		Created:  "2026-12-15",
	}
	if edit != nil {
		edit(tool)
	}
	data, err := protojson.Marshal(tool)
	s.Require().NoError(err)
	s.writeFile("ai/tools/area/"+slug+"/tool.json", string(data))
}

func (s *MainTestSuite) TestUsage() {
	cases := []struct {
		name string
		args []string
		code int
	}{
		{name: "no arguments", args: nil, code: exitUsage},
		{name: "help", args: []string{"help"}, code: exitOK},
		{name: "-h", args: []string{"-h"}, code: exitOK},
		{name: "-help", args: []string{"-help"}, code: exitOK},
		{name: "--help", args: []string{"--help"}, code: exitOK},
		{name: "unknown command", args: []string{"frobnicate"}, code: exitUsage},
		{name: "flag before the command", args: []string{"--root", ".", "check"}, code: exitUsage},
		{name: "extra positional argument to check", args: []string{"check", "extra"}, code: exitUsage},
		{name: "extra positional argument to index", args: []string{"index", "extra"}, code: exitUsage},
		{name: "extra positional argument to test", args: []string{"test", "extra"}, code: exitUsage},
		{name: "unknown flag", args: []string{"check", "--bogus"}, code: exitUsage},
		{name: "root without a value", args: []string{"check", "--root"}, code: exitUsage},
		{name: "help for a command", args: []string{"check", "-h"}, code: exitOK},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			got := s.run(s.root, tc.args...)

			s.Require().Equal(tc.code, got.code)
		})
	}
}

func (s *MainTestSuite) TestHelpPrintsUsageToStdout() {
	got := s.run(s.root, "help")

	s.Require().Equal(exitOK, got.code)
	s.Require().NotEmpty(got.stdout)
	s.Require().Empty(got.stderr)
}

func (s *MainTestSuite) TestMisuseReportsOnStderrOnly() {
	got := s.run(s.root, "frobnicate")

	s.Require().Equal(exitUsage, got.code)
	s.Require().Empty(got.stdout)
	s.Require().NotEmpty(got.stderr)
}

func (s *MainTestSuite) TestRootThatIsNotAGitWorkTreeFails() {
	outside := s.T().TempDir()
	s.T().Setenv("GIT_CEILING_DIRECTORIES", filepath.Dir(outside))

	for _, command := range []string{"index", "check", "test"} {
		s.Run(command, func() {
			got := s.run(s.T().TempDir(), command, "--root", outside)

			s.Require().Equal(exitFailed, got.code)
			s.Require().NotEmpty(got.stderr)
		})
	}
}

func (s *MainTestSuite) TestMissingRootFails() {
	got := s.run(s.root, "check", "--root", filepath.Join(s.root, "does-not-exist"))

	s.Require().Equal(exitFailed, got.code)
}

func (s *MainTestSuite) TestRootDefaultsToTheWorkingDirectory() {
	s.addTool("foo", nil)

	indexed := s.run(s.root, "index")
	checked := s.run(s.root, "check")

	s.Require().Equal(exitOK, indexed.code)
	s.Require().Equal(exitOK, checked.code)
	s.Require().FileExists(filepath.Join(s.root, indexRel))
}

func (s *MainTestSuite) TestIndexThenCheckSucceeds() {
	s.addTool("foo", nil)

	missing := s.runInRoot("check")
	indexed := s.runInRoot("index")
	checked := s.runInRoot("check")

	s.Require().Equal(exitFailed, missing.code)
	s.Require().Contains(missing.stderr, indexRel)
	s.Require().Equal(exitOK, indexed.code)
	s.Require().FileExists(filepath.Join(s.root, indexRel))
	s.Require().Equal(exitOK, checked.code)
}

func (s *MainTestSuite) TestIndexOfAnEmptyRepositoryIsAnEmptyObject() {
	got := s.runInRoot("index")

	s.Require().Equal(exitOK, got.code)
	data, err := os.ReadFile(filepath.Join(s.root, indexRel))
	s.Require().NoError(err)
	s.Require().Equal("{}\n", string(data))
}

func (s *MainTestSuite) TestCheckReportsEachProblemWithItsPath() {
	s.addTool("foo", func(t *aitoolsv1.Tool) { t.Title = "" })
	s.writeFile("ai/tools/stray.txt", "x")

	got := s.runInRoot("check")

	s.Require().Equal(exitFailed, got.code)
	s.Require().Contains(got.stderr, "ai/tools/area/foo/tool.json")
	s.Require().Contains(got.stderr, "ai/tools/stray.txt")
}

func (s *MainTestSuite) TestIndexRefusesToWriteWhenAManifestFailsToParse() {
	s.addTool("foo", nil)
	s.writeFile("ai/tools/area/broken/tool.json", "{")

	got := s.runInRoot("index")

	s.Require().Equal(exitFailed, got.code)
	s.Require().NoFileExists(filepath.Join(s.root, indexRel))
}

func (s *MainTestSuite) TestIndexRefusalLeavesAnExistingIndexUntouched() {
	s.addTool("foo", nil)
	s.Require().Equal(exitOK, s.runInRoot("index").code)
	before, err := os.ReadFile(filepath.Join(s.root, indexRel))
	s.Require().NoError(err)
	s.writeFile("ai/tools/area/broken/tool.json", "{")

	got := s.runInRoot("index")

	after, err := os.ReadFile(filepath.Join(s.root, indexRel))
	s.Require().NoError(err)
	s.Require().Equal(exitFailed, got.code)
	s.Require().Equal(string(before), string(after))
}

func (s *MainTestSuite) TestTestCommandSucceedsWhenEveryTestPasses() {
	s.addTool("foo", nil)
	s.addTool("bar", nil)

	got := s.runInRoot("test")

	s.Require().Equal(exitOK, got.code)
}

func (s *MainTestSuite) TestTestCommandFailsWhenOneTestFails() {
	s.addTool("a-passing", nil)
	s.addTool("b-failing", func(t *aitoolsv1.Tool) { t.Test = []string{s.binary, "frobnicate"} })
	s.addTool("c-passing", nil)

	got := s.runInRoot("test")

	s.Require().Equal(exitFailed, got.code)
	s.Require().Contains(got.stderr, "ai/tools/area/b-failing")
	s.Require().NotContains(got.stderr, "ai/tools/area/a-passing")
	s.Require().NotContains(got.stderr, "ai/tools/area/c-passing")
}

func (s *MainTestSuite) TestToolWithoutATestIsListedAndDoesNotFailTheRun() {
	s.addTool("foo", func(t *aitoolsv1.Tool) {
		t.Status = aitoolsv1.Status_STATUS_SUPERSEDED
		t.Test = nil
	})

	got := s.runInRoot("test")

	s.Require().Equal(exitOK, got.code)
	s.Require().Contains(got.stdout, "ai/tools/area/foo")
}

func (s *MainTestSuite) TestTestCommandFailsOnAManifestThatDoesNotParse() {
	s.addTool("foo", nil)
	s.writeFile("ai/tools/area/broken/tool.json", "{")

	got := s.runInRoot("test")

	s.Require().Equal(exitFailed, got.code)
	s.Require().Contains(got.stderr, "ai/tools/area/broken/tool.json")
}

func (s *MainTestSuite) TestTestCommandDoesNotRunAForbiddenInterpreter() {
	sentinel := filepath.Join(s.root, "sentinel")
	s.addTool("foo", func(t *aitoolsv1.Tool) { t.Test = []string{"sh", "-c", "touch " + sentinel} })

	got := s.runInRoot("test")

	s.Require().Equal(exitFailed, got.code)
	s.Require().NoFileExists(sentinel)
}

func (s *MainTestSuite) TestCheckOfARepositoryWithoutToolsSucceeds() {
	got := s.runInRoot("check")

	s.Require().Equal(exitOK, got.code)
	s.Require().Empty(got.stderr)
}
