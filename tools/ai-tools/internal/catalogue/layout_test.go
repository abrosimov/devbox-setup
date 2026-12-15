package catalogue_test

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/stretchr/testify/suite"
)

type LayoutTestSuite struct {
	CatalogueTestSuite
}

func TestLayoutTestSuite(t *testing.T) {
	suite.Run(t, new(LayoutTestSuite))
}

func (s *LayoutTestSuite) TestValidLayoutHasNoProblems() {
	s.addTool("lint/format-yaml", areaTool("format-yaml"))
	s.addTool("lint/format-toml", areaTool("format-toml"))
	s.addTool("probes/2026-12/dns-timing", probeTool("dns-timing", "2026-12-03"))
	s.write("README.md", "index of tools")

	cat, open := s.open()
	s.Require().Empty(open)
	s.Require().Equal(3, cat.ToolCount())
	s.Require().Empty(s.check())
}

func (s *LayoutTestSuite) TestLayoutProblems() {
	cases := []struct {
		name  string
		setup func()
		want  []string
	}{
		{
			name: "file directly in an area directory",
			setup: func() {
				s.addTool("area/foo", areaTool("foo"))
				s.write("area/notes.txt", "x")
			},
			want: []string{toolPath("area/notes.txt")},
		},
		{
			name:  "file directly in probes",
			setup: func() { s.write("probes/notes.txt", "x") },
			want:  []string{toolPath("probes/notes.txt")},
		},
		{
			name: "file directly in a month directory",
			setup: func() {
				s.addTool("probes/2026-12/foo", probeTool("foo", "2026-12-01"))
				s.write("probes/2026-12/notes.txt", "x")
			},
			want: []string{toolPath("probes/2026-12/notes.txt")},
		},
		{
			name:  "month 13",
			setup: func() { s.addTool("probes/2026-13/foo", probeTool("foo", "2026-12-01")) },
			want:  []string{toolPath("probes/2026-13")},
		},
		{
			name:  "month without a leading zero",
			setup: func() { s.addTool("probes/2026-1/foo", probeTool("foo", "2026-01-01")) },
			want:  []string{toolPath("probes/2026-1")},
		},
		{
			name:  "month zero",
			setup: func() { s.addTool("probes/2026-00/foo", probeTool("foo", "2026-01-01")) },
			want:  []string{toolPath("probes/2026-00")},
		},
		{
			name:  "month directory named with a day",
			setup: func() { s.addTool("probes/2026-12-01/foo", probeTool("foo", "2026-12-01")) },
			want:  []string{toolPath("probes/2026-12-01")},
		},
		{
			name:  "uppercase area",
			setup: func() { s.addTool("Area/foo", areaTool("foo")) },
			want:  []string{toolPath("Area")},
		},
		{
			name:  "underscore area",
			setup: func() { s.addTool("my_area/foo", areaTool("foo")) },
			want:  []string{toolPath("my_area")},
		},
		{
			name:  "uppercase slug",
			setup: func() { s.addTool("area/Foo", areaTool("Foo")) },
			want:  []string{toolPath("area/Foo")},
		},
		{
			name:  "underscore slug",
			setup: func() { s.addTool("area/my_tool", areaTool("my_tool")) },
			want:  []string{toolPath("area/my_tool")},
		},
		{
			name:  "slug with a doubled hyphen",
			setup: func() { s.addTool("area/foo--bar", areaTool("foo--bar")) },
			want:  []string{toolPath("area/foo--bar")},
		},
		{
			name:  "slug with a leading hyphen",
			setup: func() { s.addTool("area/-foo", areaTool("-foo")) },
			want:  []string{toolPath("area/-foo")},
		},
		{
			name:  "uppercase probe slug",
			setup: func() { s.addTool("probes/2026-12/Foo", probeTool("Foo", "2026-12-01")) },
			want:  []string{toolPath("probes/2026-12/Foo")},
		},
		{
			name:  "underscore probe slug",
			setup: func() { s.addTool("probes/2026-12/my_probe", probeTool("my_probe", "2026-12-01")) },
			want:  []string{toolPath("probes/2026-12/my_probe")},
		},
		{
			name:  "tool directory without a manifest",
			setup: func() { s.write("area/foo/main.py", "print('x')\n") },
			want:  []string{toolPath("area/foo")},
		},
		{
			name:  "probe directory without a manifest",
			setup: func() { s.write("probes/2026-12/foo/main.py", "print('x')\n") },
			want:  []string{toolPath("probes/2026-12/foo")},
		},
		{
			name: "manifest nested inside a tool directory",
			setup: func() {
				s.addTool("area/foo", areaTool("foo"))
				s.addTool("area/foo/sub", areaTool("sub"))
			},
			want: []string{toolPath("area/foo/sub/tool.json")},
		},
		{
			name: "manifest nested inside a probe directory",
			setup: func() {
				s.addTool("probes/2026-12/foo", probeTool("foo", "2026-12-01"))
				s.addTool("probes/2026-12/foo/sub", probeTool("sub", "2026-12-01"))
			},
			want: []string{toolPath("probes/2026-12/foo/sub/tool.json")},
		},
		{
			name:  "manifest at the top level",
			setup: func() { s.addTool(".", areaTool("foo")) },
			want:  []string{toolPath("tool.json")},
		},
		{
			name:  "unexpected top-level file",
			setup: func() { s.write("notes.txt", "x") },
			want:  []string{toolPath("notes.txt")},
		},
		{
			name:  "top-level README is allowed",
			setup: func() { s.write("README.md", "x") },
			want:  nil,
		},
		{
			name: "ignored files are not examined",
			setup: func() {
				s.writeRoot(".gitignore", ".venv/\n")
				s.addTool("area/foo", areaTool("foo"))
				s.write("area/foo/.venv/bin/activate.fish", "set -x A b\n")
				s.write("area/foo/.venv/bin/pip", "#!/bin/bash\n")
			},
			want: nil,
		},
		{
			name: "the same files are examined when not ignored",
			setup: func() {
				s.addTool("area/foo", areaTool("foo"))
				s.write("area/foo/.venv/bin/activate.fish", "set -x A b\n")
				s.write("area/foo/.venv/bin/pip", "#!/bin/bash\n")
			},
			want: []string{
				toolPath("area/foo/.venv/bin/activate.fish"),
				toolPath("area/foo/.venv/bin/pip"),
			},
		},
		{
			name: "tracked file deleted from disk is skipped",
			setup: func() {
				s.addTool("area/foo", areaTool("foo"))
				s.write("area/foo/old.fish", "set -x A b\n")
				s.write("area/gone.txt", "x")
				s.git("add", "--", "ai/tools")
				s.Require().NoError(os.Remove(filepath.Join(s.root, "ai/tools/area/foo/old.fish")))
				s.Require().NoError(os.Remove(filepath.Join(s.root, "ai/tools/area/gone.txt")))
			},
			want: nil,
		},
		{
			name: "tracked file still on disk is examined",
			setup: func() {
				s.addTool("area/foo", areaTool("foo"))
				s.write("area/foo/old.fish", "set -x A b\n")
				s.git("add", "--", "ai/tools")
			},
			want: []string{toolPath("area/foo/old.fish")},
		},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			tc.setup()
			s.Require().Equal(tc.want, nilIfEmpty(s.check()))
		})
	}
}

func (s *LayoutTestSuite) TestStrayFileDoesNotHideLoadableTools() {
	s.addTool("area/foo", areaTool("foo"))
	s.write("area/notes.txt", "x")

	cat, open := s.open()

	s.Require().Equal([]string{toolPath("area/notes.txt")}, problemPaths(open))
	s.Require().Equal(1, cat.ToolCount())
}

func nilIfEmpty(paths []string) []string {
	if len(paths) == 0 {
		return nil
	}
	return paths
}
