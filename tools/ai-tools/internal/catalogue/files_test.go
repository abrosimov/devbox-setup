package catalogue_test

import (
	"context"
	"os/exec"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/suite"

	"github.com/abrosimov/devbox-setup/tools/ai-tools/internal/catalogue"
)

type FilesTestSuite struct {
	CatalogueTestSuite
}

func TestFilesTestSuite(t *testing.T) {
	suite.Run(t, new(FilesTestSuite))
}

func (s *FilesTestSuite) TestOpenFailsOutsideAGitWorkTree() {
	outside := s.T().TempDir()
	s.T().Setenv("GIT_CEILING_DIRECTORIES", filepath.Dir(outside))

	cat, _, err := catalogue.Open(s.T().Context(), outside)

	var exitErr *exec.ExitError
	s.Require().ErrorAs(err, &exitErr)
	s.Require().Nil(cat)
}

func (s *FilesTestSuite) TestOpenFailsForAMissingRoot() {
	missing := filepath.Join(s.root, "does-not-exist")

	cat, _, err := catalogue.Open(s.T().Context(), missing)

	var exitErr *exec.ExitError
	s.Require().ErrorAs(err, &exitErr)
	s.Require().Nil(cat)
}

func (s *FilesTestSuite) TestOpenWithACancelledContextReturnsTheCancellation() {
	ctx, cancel := context.WithCancel(s.T().Context())
	cancel()

	cat, _, err := catalogue.Open(ctx, s.root)

	s.Require().ErrorIs(err, context.Canceled)
	s.Require().Nil(cat)
}

func (s *FilesTestSuite) TestRepositoryWithoutToolsHasNothingToCheck() {
	s.writeRoot("README.md", "no tools here\n")

	cat, open := s.open()

	s.Require().Empty(open)
	s.Require().Zero(cat.ToolCount())
	s.Require().Empty(s.checkOnce())
}

func (s *FilesTestSuite) TestUntrackedFilesAreExamined() {
	s.addTool("area/foo", areaTool("foo"))

	cat, open := s.open()

	s.Require().Empty(open)
	s.Require().Equal(1, cat.ToolCount())
}

func (s *FilesTestSuite) TestStagedAndUntrackedFilesAreNotCountedTwice() {
	s.addTool("area/foo", areaTool("foo"))
	s.write("area/foo/main.py", "print('x')\n")
	s.git("add", "--", "ai/tools/area/foo/tool.json")

	cat, open := s.open()

	s.Require().Empty(open)
	s.Require().Equal(1, cat.ToolCount())
	s.Require().Empty(s.check())
}

func (s *FilesTestSuite) TestFileNamesWithSpacesAndAccentsAreFound() {
	s.addTool("area/foo", areaTool("foo"))
	s.write("area/foo/données et notes.sh", "echo hi\n")

	s.Require().Equal([]string{toolPath("area/foo/données et notes.sh")}, s.check())
}
