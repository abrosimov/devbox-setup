package catalogue_test

import (
	"strings"
	"testing"

	"github.com/stretchr/testify/suite"
	"google.golang.org/protobuf/encoding/protojson"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
)

type ManifestTestSuite struct {
	CatalogueTestSuite
}

func TestManifestTestSuite(t *testing.T) {
	suite.Run(t, new(ManifestTestSuite))
}

func (s *ManifestTestSuite) validJSON() string {
	data, err := protojson.Marshal(areaTool("foo"))
	s.Require().NoError(err)
	return string(data)
}

func (s *ManifestTestSuite) TestParseProblems() {
	valid := s.validJSON()
	withExtra := func(extra string) string {
		return strings.TrimSuffix(valid, "}") + "," + extra + "}"
	}
	cases := []struct {
		name string
		raw  string
	}{
		{name: "unknown field", raw: withExtra(`"bogus":1`)},
		{name: "duplicate key", raw: withExtra(`"slug":"other"`)},
		{name: "truncated JSON", raw: `{"slug":`},
		{name: "not JSON", raw: "slug: foo\n"},
		{name: "empty file", raw: ""},
		{name: "array instead of object", raw: "[]"},
		{name: "unknown status string", raw: strings.Replace(valid, "STATUS_REUSABLE", "STATUS_BOGUS", 1)},
		{name: "dry_run given as a string", raw: withExtra(`"dry_run":"python3 main.py"`)},
		{name: "finding given as a number", raw: withExtra(`"finding":42`)},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			s.write("area/foo/tool.json", tc.raw)

			cat, open := s.open()

			s.Require().Equal([]string{manifestPath("area/foo")}, problemPaths(open))
			s.Require().Zero(cat.ToolCount())
			s.Require().Equal([]string{manifestPath("area/foo")}, problemPaths(s.checkOnce()))
		})
	}
}

func (s *ManifestTestSuite) TestParseProblemKeepsOtherToolsLoaded() {
	s.write("area/broken/tool.json", "{")
	s.addTool("area/fine", areaTool("fine"))

	cat, open := s.open()

	s.Require().Equal([]string{manifestPath("area/broken")}, problemPaths(open))
	s.Require().Equal(1, cat.ToolCount())
}

func (s *ManifestTestSuite) TestManifestRules() {
	cases := []struct {
		name    string
		edit    func(*aitoolsv1.Tool)
		invalid bool
	}{
		{name: "a complete manifest", edit: func(*aitoolsv1.Tool) {}},
		{name: "every optional field set", edit: func(t *aitoolsv1.Tool) {
			t.UseWhen = []string{"formatting"}
			t.NotFor = []string{"linting"}
			t.DryRun = []string{"python3", "main.py", "--dry-run"}
			t.Kadmos = "kadmos://notes/foo"
			t.Finding = "worked"
		}},
		{name: "slug differs from the directory", edit: func(t *aitoolsv1.Tool) { t.Slug = "bar" }, invalid: true},
		{name: "slug missing", edit: func(t *aitoolsv1.Tool) { t.Slug = "" }, invalid: true},
		{name: "title missing", edit: func(t *aitoolsv1.Tool) { t.Title = "" }, invalid: true},
		{name: "title blank", edit: func(t *aitoolsv1.Tool) { t.Title = " \t" }, invalid: true},
		{name: "purpose missing", edit: func(t *aitoolsv1.Tool) { t.Purpose = "" }, invalid: true},
		{name: "purpose blank", edit: func(t *aitoolsv1.Tool) { t.Purpose = "  " }, invalid: true},
		{name: "language missing", edit: func(t *aitoolsv1.Tool) { t.Language = "" }, invalid: true},
		{name: "language blank", edit: func(t *aitoolsv1.Tool) { t.Language = "  " }, invalid: true},
		{name: "run missing", edit: func(t *aitoolsv1.Tool) { t.Run = nil }, invalid: true},
		{name: "created missing", edit: func(t *aitoolsv1.Tool) { t.Created = "" }, invalid: true},
		{name: "status missing", edit: func(t *aitoolsv1.Tool) { t.Status = aitoolsv1.Status_STATUS_UNSPECIFIED }, invalid: true},
		{name: "status number outside the enum", edit: func(t *aitoolsv1.Tool) { t.Status = aitoolsv1.Status(99) }, invalid: true},
		{name: "empty use_when element", edit: func(t *aitoolsv1.Tool) { t.UseWhen = []string{"formatting", ""} }, invalid: true},
		{name: "blank use_when element", edit: func(t *aitoolsv1.Tool) { t.UseWhen = []string{" "} }, invalid: true},
		{name: "empty not_for element", edit: func(t *aitoolsv1.Tool) { t.NotFor = []string{""} }, invalid: true},
		{name: "empty run element", edit: func(t *aitoolsv1.Tool) { t.Run = []string{"python3", ""} }, invalid: true},
		{name: "empty dry_run element", edit: func(t *aitoolsv1.Tool) { t.DryRun = []string{""} }, invalid: true},
		{name: "empty test element", edit: func(t *aitoolsv1.Tool) { t.Test = []string{"python3", ""} }, invalid: true},
		{name: "empty supersedes element", edit: func(t *aitoolsv1.Tool) { t.Supersedes = []string{""} }, invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			s.addTool("area/foo", areaTool("foo", tc.edit))

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath("area/foo")), s.check())
		})
	}
}

func (s *ManifestTestSuite) TestCreatedFormat() {
	cases := []struct {
		created string
		invalid bool
	}{
		{created: "2026-01-01"},
		{created: "2026-12-31"},
		{created: "2028-02-29"},
		{created: "2027-02-29", invalid: true},
		{created: "2026-02-30", invalid: true},
		{created: "2026-13-01", invalid: true},
		{created: "2026-12-32", invalid: true},
		{created: "2026-1-5", invalid: true},
		{created: "15-12-2026", invalid: true},
		{created: "2026/12/15", invalid: true},
		{created: " 2026-12-15", invalid: true},
		{created: "2026-12-15T00:00:00Z", invalid: true},
		{created: "tomorrow", invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.created, func() {
			s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Created = tc.created }))

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath("area/foo")), s.check())
		})
	}
}

func (s *ManifestTestSuite) TestKadmosMustBeAbsolute() {
	cases := []struct {
		kadmos  string
		invalid bool
	}{
		{kadmos: ""},
		{kadmos: "kadmos://notes/foo"},
		{kadmos: "https://example.org/notes/foo"},
		{kadmos: "obsidian://open?vault=notes&file=foo"},
		{kadmos: "notes/foo.md", invalid: true},
		{kadmos: "/notes/foo.md", invalid: true},
		{kadmos: "foo", invalid: true},
		{kadmos: "://missing-scheme", invalid: true},
		{kadmos: "http://[::1", invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.kadmos, func() {
			s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Kadmos = tc.kadmos }))

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath("area/foo")), s.check())
		})
	}
}

func (s *ManifestTestSuite) TestStatusRules() {
	probeInArea := func(finding string, test []string) *aitoolsv1.Tool {
		return probeTool("foo", "2026-12-01", func(t *aitoolsv1.Tool) {
			t.Finding = finding
			t.Test = test
		})
	}
	withStatus := func(status aitoolsv1.Status, test []string) func(*aitoolsv1.Tool) {
		return func(t *aitoolsv1.Tool) {
			t.Status = status
			t.Test = test
		}
	}
	unittest := []string{"python3", "-m", "unittest"}
	cases := []struct {
		name    string
		dir     string
		tool    *aitoolsv1.Tool
		invalid bool
	}{
		{name: "reusable with a test", dir: "area/foo", tool: areaTool("foo")},
		{name: "reusable without a test", dir: "area/foo", tool: areaTool("foo", withStatus(aitoolsv1.Status_STATUS_REUSABLE, nil)), invalid: true},
		{name: "shared with a test", dir: "area/foo", tool: areaTool("foo", withStatus(aitoolsv1.Status_STATUS_SHARED, unittest))},
		{name: "shared without a test", dir: "area/foo", tool: areaTool("foo", withStatus(aitoolsv1.Status_STATUS_SHARED, nil)), invalid: true},
		{name: "probe with a finding and no test", dir: "probes/2026-12/foo", tool: probeInArea("found it", nil)},
		{name: "probe with a test and no finding", dir: "probes/2026-12/foo", tool: probeInArea("", unittest)},
		{name: "probe with neither test nor finding", dir: "probes/2026-12/foo", tool: probeInArea("", nil), invalid: true},
		{name: "probe with a whitespace finding", dir: "probes/2026-12/foo", tool: probeInArea(" \n\t", nil), invalid: true},
		{name: "probe outside probes", dir: "area/foo", tool: probeInArea("found it", unittest), invalid: true},
		{name: "reusable under probes", dir: "probes/2026-12/foo", tool: areaTool("foo", func(t *aitoolsv1.Tool) { t.Created = "2026-12-02" }), invalid: true},
		{name: "shared under probes", dir: "probes/2026-12/foo", tool: areaTool("foo", withStatus(aitoolsv1.Status_STATUS_SHARED, unittest), func(t *aitoolsv1.Tool) { t.Created = "2026-12-02" }), invalid: true},
		{name: "superseded in an area without a test", dir: "area/foo", tool: areaTool("foo", withStatus(aitoolsv1.Status_STATUS_SUPERSEDED, nil))},
		{name: "superseded under probes without a test", dir: "probes/2026-12/foo", tool: areaTool("foo", withStatus(aitoolsv1.Status_STATUS_SUPERSEDED, nil), func(t *aitoolsv1.Tool) { t.Created = "2026-12-02" })},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			s.addTool(tc.dir, tc.tool)

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath(tc.dir)), s.check())
		})
	}
}

func (s *ManifestTestSuite) TestProbeCreatedMustFallInItsMonth() {
	cases := []struct {
		created string
		invalid bool
	}{
		{created: "2026-12-01"},
		{created: "2026-12-31"},
		{created: "2026-11-30", invalid: true},
		{created: "2027-01-01", invalid: true},
		{created: "2025-12-15", invalid: true},
		{created: "2026-01-15", invalid: true},
	}
	for _, tc := range cases {
		s.Run(tc.created, func() {
			s.addTool("probes/2026-12/foo", probeTool("foo", tc.created))

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath("probes/2026-12/foo")), s.check())
		})
	}
}

func (s *ManifestTestSuite) TestDuplicateSlugs() {
	s.Run("unique slugs in different areas", func() {
		s.addTool("area-a/foo", areaTool("foo"))
		s.addTool("area-b/bar", areaTool("bar"))

		s.Require().Empty(s.check())
	})

	s.Run("same slug in two areas", func() {
		s.addTool("area-a/foo", areaTool("foo"))
		s.addTool("area-b/foo", areaTool("foo"))

		s.Require().Equal([]string{manifestPath("area-a/foo"), manifestPath("area-b/foo")}, s.check())
	})

	s.Run("same slug in an area and a probe", func() {
		s.addTool("area-a/foo", areaTool("foo"))
		s.addTool("probes/2026-12/foo", probeTool("foo", "2026-12-01"))

		s.Require().Equal([]string{manifestPath("area-a/foo"), manifestPath("probes/2026-12/foo")}, s.check())
	})

	s.Run("same slug in probes of two months", func() {
		s.addTool("probes/2026-11/foo", probeTool("foo", "2026-11-01"))
		s.addTool("probes/2026-12/foo", probeTool("foo", "2026-12-01"))

		s.Require().Equal([]string{manifestPath("probes/2026-11/foo"), manifestPath("probes/2026-12/foo")}, s.check())
	})
}

func (s *ManifestTestSuite) TestSupersedes() {
	superseded := func(t *aitoolsv1.Tool) {
		t.Status = aitoolsv1.Status_STATUS_SUPERSEDED
		t.Test = nil
	}
	cases := []struct {
		name    string
		setup   func()
		invalid bool
	}{
		{
			name: "reference that resolves",
			setup: func() {
				s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Supersedes = []string{"bar"} }))
				s.addTool("area/bar", areaTool("bar", superseded))
			},
		},
		{
			name: "reference to a probe",
			setup: func() {
				s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Supersedes = []string{"old-probe"} }))
				s.addTool("probes/2026-12/old-probe", probeTool("old-probe", "2026-12-01", superseded))
			},
		},
		{
			name: "unknown slug",
			setup: func() {
				s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Supersedes = []string{"ghost"} }))
			},
			invalid: true,
		},
		{
			name: "self reference",
			setup: func() {
				s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Supersedes = []string{"foo"} }))
			},
			invalid: true,
		},
		{
			name: "duplicate entry",
			setup: func() {
				s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Supersedes = []string{"bar", "bar"} }))
				s.addTool("area/bar", areaTool("bar", superseded))
			},
			invalid: true,
		},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			tc.setup()

			s.Require().Equal(expectedPaths(tc.invalid, manifestPath("area/foo")), s.check())
		})
	}
}

func expectedPaths(invalid bool, path string) []string {
	if invalid {
		return []string{path}
	}
	return []string{}
}
