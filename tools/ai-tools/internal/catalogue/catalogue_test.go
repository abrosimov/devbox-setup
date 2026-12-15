package catalogue_test

import (
	"bytes"
	"context"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/stretchr/testify/suite"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
)

var errSinkClosed = errors.New("sink closed")

type OpenedCatalogueTestSuite struct {
	CatalogueTestSuite
	exe string
}

func TestOpenedCatalogueTestSuite(t *testing.T) {
	suite.Run(t, new(OpenedCatalogueTestSuite))
}

func (s *OpenedCatalogueTestSuite) SetupTest() {
	s.CatalogueTestSuite.SetupTest()
	s.setupHelper()
}

func (s *OpenedCatalogueTestSuite) SetupSubTest() {
	s.CatalogueTestSuite.SetupSubTest()
	s.setupHelper()
}

func (s *OpenedCatalogueTestSuite) setupHelper() {
	exe, err := os.Executable()
	s.Require().NoError(err)
	s.exe = exe
	s.T().Setenv(helperEnv, "1")
}

func (s *OpenedCatalogueTestSuite) addTested(dir string, argv ...string) {
	slug := filepath.Base(dir)
	s.addTool(dir, areaTool(slug, func(t *aitoolsv1.Tool) { t.Test = argv }))
}

type cancelOnWrite struct {
	cancel context.CancelFunc
	buf    bytes.Buffer
}

func (w *cancelOnWrite) Write(p []byte) (int, error) {
	w.cancel()
	return w.buf.Write(p)
}

type failingWriter struct{}

func (failingWriter) Write([]byte) (int, error) {
	return 0, errSinkClosed
}

func (s *OpenedCatalogueTestSuite) TestRunTestsReportsEveryOutcomeAndKeepsGoing() {
	s.addTested("area/a-failing", s.exe, "fail")
	s.addTested("area/b-passing", s.exe, "ok")
	s.addTested("area/c-missing", filepath.Join(s.root, "no-such-program"))
	s.addTested("area/d-passing", s.exe, "ok")
	cat, open := s.open()
	s.Require().Empty(open)
	var stdout, stderr bytes.Buffer

	result, err := cat.RunTests(s.T().Context(), &stdout, &stderr)

	s.Require().NoError(err)
	s.Require().Equal(2, result.Passed)
	s.Require().Empty(result.Untested)
	s.Require().Equal([]string{toolPath("area/a-failing"), toolPath("area/c-missing")}, problemPaths(result.Failures))
	s.Require().Equal(2, strings.Count(stdout.String(), "helper-stdout"))
	s.Require().Equal(2, strings.Count(stderr.String(), "helper-stderr"))
}

func (s *OpenedCatalogueTestSuite) TestRunTestsWithOnlyPassingToolsHasNoFailures() {
	s.addTested("area/a", s.exe, "ok")
	cat, _ := s.open()

	result, err := cat.RunTests(s.T().Context(), &bytes.Buffer{}, &bytes.Buffer{})

	s.Require().NoError(err)
	s.Require().Equal(1, result.Passed)
	s.Require().Empty(result.Failures)
}

func (s *OpenedCatalogueTestSuite) TestToolsWithoutATestAreListedAsUntested() {
	s.addTool("area/old", areaTool("old", func(t *aitoolsv1.Tool) {
		t.Status = aitoolsv1.Status_STATUS_SUPERSEDED
		t.Test = nil
	}))
	s.addTool("probes/2026-12/looked", probeTool("looked", "2026-12-03"))
	s.addTested("area/tested", s.exe, "ok")
	cat, _ := s.open()

	result, err := cat.RunTests(s.T().Context(), &bytes.Buffer{}, &bytes.Buffer{})

	s.Require().NoError(err)
	s.Require().Equal([]string{toolPath("area/old"), toolPath("probes/2026-12/looked")}, result.Untested)
	s.Require().Equal(1, result.Passed)
	s.Require().Empty(result.Failures)
}

func (s *OpenedCatalogueTestSuite) TestForbiddenInterpreterInATestIsNotExecuted() {
	cases := []struct {
		name string
		argv func(sentinel string) []string
	}{
		{name: "sh", argv: func(sentinel string) []string { return []string{"sh", "-c", "touch " + sentinel} }},
		{name: "bash through absolute path", argv: func(sentinel string) []string { return []string{"/bin/bash", "-c", "touch " + sentinel} }},
		{name: "sh through env", argv: func(sentinel string) []string {
			return []string{"env", "FOO=1", "sh", "-c", "touch " + sentinel}
		}},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			sentinel := filepath.Join(s.root, "sentinel")
			s.addTested("area/foo", tc.argv(sentinel)...)
			cat, _ := s.open()

			result, err := cat.RunTests(s.T().Context(), &bytes.Buffer{}, &bytes.Buffer{})

			s.Require().NoError(err)
			s.Require().Zero(result.Passed)
			s.Require().Equal([]string{toolPath("area/foo")}, problemPaths(result.Failures))
			s.Require().NoFileExists(sentinel)
		})
	}
}

func (s *OpenedCatalogueTestSuite) TestTestsRunFromTheRepositoryRoot() {
	s.addTested("area/foo", s.exe, "cwd")
	cat, _ := s.open()
	var stdout bytes.Buffer

	result, err := cat.RunTests(s.T().Context(), &stdout, &bytes.Buffer{})

	s.Require().NoError(err)
	s.Require().Equal(1, result.Passed)
	var reported string
	for line := range strings.SplitSeq(stdout.String(), "\n") {
		if value, ok := strings.CutPrefix(line, "cwd="); ok {
			reported = value
		}
	}
	want, err := filepath.EvalSymlinks(s.root)
	s.Require().NoError(err)
	got, err := filepath.EvalSymlinks(reported)
	s.Require().NoError(err)
	s.Require().Equal(want, got)
}

func (s *OpenedCatalogueTestSuite) TestRelativeProgramPathResolvesAgainstTheRoot() {
	s.Require().NoError(os.MkdirAll(filepath.Join(s.root, "ai/tools/area/foo"), 0o755))
	s.Require().NoError(os.Symlink(s.exe, filepath.Join(s.root, "ai/tools/area/foo/helper")))
	s.addTested("area/foo", "./ai/tools/area/foo/helper", "ok")
	s.addTested("area/bar", "./ai/tools/area/foo/absent", "ok")
	cat, _ := s.open()

	result, err := cat.RunTests(s.T().Context(), &bytes.Buffer{}, &bytes.Buffer{})

	s.Require().NoError(err)
	s.Require().Equal(1, result.Passed)
	s.Require().Equal([]string{toolPath("area/bar")}, problemPaths(result.Failures))
}

func (s *OpenedCatalogueTestSuite) TestCancelledContextRunsNothing() {
	sentinel := filepath.Join(s.root, "sentinel")
	s.addTested("area/foo", s.exe, "touch", sentinel)
	cat, _ := s.open()
	ctx, cancel := context.WithCancel(s.T().Context())
	cancel()

	result, err := cat.RunTests(ctx, &bytes.Buffer{}, &bytes.Buffer{})

	s.Require().ErrorIs(err, context.Canceled)
	s.Require().Zero(result.Passed)
	s.Require().NoFileExists(sentinel)
}

func (s *OpenedCatalogueTestSuite) TestCancellationDuringTheRunSkipsTheRemainingTools() {
	first := filepath.Join(s.root, "first")
	second := filepath.Join(s.root, "second")
	s.addTested("area/a-first", s.exe, "touch", first)
	s.addTested("area/b-second", s.exe, "touch", second)
	cat, _ := s.open()
	ctx, cancel := context.WithCancel(s.T().Context())
	stdout := &cancelOnWrite{cancel: cancel}

	_, err := cat.RunTests(ctx, stdout, &bytes.Buffer{})

	s.Require().ErrorIs(err, context.Canceled)
	s.Require().NoFileExists(second)
}

func (s *OpenedCatalogueTestSuite) TestOutputFailureStopsTheRun() {
	sentinel := filepath.Join(s.root, "sentinel")
	s.addTested("area/foo", s.exe, "touch", sentinel)
	cat, _ := s.open()

	_, err := cat.RunTests(s.T().Context(), failingWriter{}, &bytes.Buffer{})

	s.Require().ErrorIs(err, errSinkClosed)
	s.Require().NoFileExists(sentinel)
}
