package catalogue_test

import (
	"fmt"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"slices"
	"testing"

	"github.com/stretchr/testify/suite"
	"google.golang.org/protobuf/encoding/protojson"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
	"github.com/abrosimov/devbox-setup/tools/ai-tools/internal/catalogue"
)

const (
	helperEnv    = "AITOOLS_TEST_HELPER"
	toolsPrefix  = "ai/tools/"
	manifestName = "tool.json"
)

// TestMain doubles the test binary as the program that tool tests run, so that no external
// interpreter is needed to observe how the runner starts commands.
func TestMain(m *testing.M) {
	if os.Getenv(helperEnv) == "1" {
		os.Exit(helperProcess(os.Args[1:]))
	}
	os.Exit(m.Run())
}

func helperProcess(args []string) int {
	if len(args) == 0 {
		return 64
	}
	switch args[0] {
	case "ok":
		if _, err := fmt.Fprintln(os.Stdout, "helper-stdout"); err != nil {
			return 4
		}
		fmt.Fprintln(os.Stderr, "helper-stderr")
		return 0
	case "fail":
		return 3
	case "cwd":
		wd, err := os.Getwd()
		if err != nil {
			return 4
		}
		if _, err := fmt.Fprintln(os.Stdout, "cwd="+wd); err != nil {
			return 4
		}
		return 0
	case "touch":
		if len(args) < 2 || os.WriteFile(args[1], nil, 0o644) != nil {
			return 4
		}
		return 0
	default:
		return 64
	}
}

type CatalogueTestSuite struct {
	suite.Suite
	root string
}

func (s *CatalogueTestSuite) SetupTest() {
	s.reset()
}

func (s *CatalogueTestSuite) SetupSubTest() {
	s.reset()
}

func (s *CatalogueTestSuite) reset() {
	t := s.T()
	t.Setenv("GIT_CONFIG_GLOBAL", os.DevNull)
	t.Setenv("GIT_CONFIG_NOSYSTEM", "1")
	s.root = t.TempDir()
	s.git("init", "-q")
}

func (s *CatalogueTestSuite) git(args ...string) {
	out, err := exec.CommandContext(s.T().Context(), "git", append([]string{"-C", s.root}, args...)...).CombinedOutput()
	s.Require().NoError(err, string(out))
}

// writeRoot writes a file at a path relative to the repository root.
func (s *CatalogueTestSuite) writeRoot(rel, content string) {
	full := filepath.Join(s.root, filepath.FromSlash(rel))
	s.Require().NoError(os.MkdirAll(filepath.Dir(full), 0o755))
	s.Require().NoError(os.WriteFile(full, []byte(content), 0o644))
}

// write writes a file at a path relative to ai/tools.
func (s *CatalogueTestSuite) write(rel, content string) {
	s.writeRoot(toolsPrefix+rel, content)
}

func (s *CatalogueTestSuite) addTool(dir string, manifest *aitoolsv1.Tool) {
	data, err := protojson.Marshal(manifest)
	s.Require().NoError(err)
	s.write(path.Join(dir, manifestName), string(data))
}

func (s *CatalogueTestSuite) read(rel string) []byte {
	data, err := os.ReadFile(filepath.Join(s.root, filepath.FromSlash(rel)))
	s.Require().NoError(err)
	return data
}

func (s *CatalogueTestSuite) open() (*catalogue.Catalogue, []catalogue.Problem) {
	cat, problems, err := catalogue.Open(s.T().Context(), s.root)
	s.Require().NoError(err)
	return cat, problems
}

// checkOnce opens the catalogue and checks it against whatever index is on disk.
func (s *CatalogueTestSuite) checkOnce() []catalogue.Problem {
	cat, open := s.open()
	problems, err := cat.Check(open)
	s.Require().NoError(err)
	return problems
}

// check regenerates the index first, so that the result names only the problems the fixture
// itself carries and never the absence of the index.
func (s *CatalogueTestSuite) check() []string {
	cat, _ := s.open()
	s.Require().NoError(cat.WriteIndex())
	return problemPaths(s.checkOnce())
}

func (s *CatalogueTestSuite) writeIndex() {
	cat, _ := s.open()
	s.Require().NoError(cat.WriteIndex())
}

func problemPaths(problems []catalogue.Problem) []string {
	paths := make([]string, 0, len(problems))
	for _, p := range problems {
		if !slices.Contains(paths, p.Path) {
			paths = append(paths, p.Path)
		}
	}
	slices.Sort(paths)
	return paths
}

func toolPath(rel string) string {
	return toolsPrefix + rel
}

func manifestPath(dir string) string {
	return toolsPrefix + dir + "/" + manifestName
}

func areaTool(slug string, edits ...func(*aitoolsv1.Tool)) *aitoolsv1.Tool {
	tool := &aitoolsv1.Tool{
		Slug:     slug,
		Title:    "A tool",
		Purpose:  "Does one thing",
		Status:   aitoolsv1.Status_STATUS_REUSABLE,
		Language: "python",
		Run:      []string{"python3", "main.py"},
		Test:     []string{"python3", "-m", "unittest"},
		Created:  "2026-12-15",
	}
	for _, edit := range edits {
		edit(tool)
	}
	return tool
}

func probeTool(slug, created string, edits ...func(*aitoolsv1.Tool)) *aitoolsv1.Tool {
	tool := &aitoolsv1.Tool{
		Slug:     slug,
		Title:    "A probe",
		Purpose:  "Looks at one thing",
		Status:   aitoolsv1.Status_STATUS_PROBE,
		Language: "python",
		Run:      []string{"python3", "probe.py"},
		Finding:  "It does not work",
		Created:  created,
	}
	for _, edit := range edits {
		edit(tool)
	}
	return tool
}
