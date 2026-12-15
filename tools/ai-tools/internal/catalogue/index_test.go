package catalogue_test

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"slices"
	"testing"

	"github.com/stretchr/testify/suite"
	"google.golang.org/protobuf/encoding/protojson"
	"google.golang.org/protobuf/proto"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
)

const indexRel = "ai/tools/index.json"

type IndexTestSuite struct {
	CatalogueTestSuite
}

func TestIndexTestSuite(t *testing.T) {
	suite.Run(t, new(IndexTestSuite))
}

type indexDocument struct {
	Tools []struct {
		Path     string                     `json:"path"`
		Manifest map[string]json.RawMessage `json:"manifest"`
	} `json:"tools"`
}

func (s *IndexTestSuite) parseIndex() indexDocument {
	var doc indexDocument
	s.Require().NoError(json.Unmarshal(s.read(indexRel), &doc))
	return doc
}

func (s *IndexTestSuite) TestEntriesAreSortedByPath() {
	s.addTool("zeta/a", areaTool("a"))
	s.addTool("alpha/b", areaTool("b"))
	s.addTool("probes/2026-12/p", probeTool("p", "2026-12-03"))
	s.addTool("alpha/a-tool", areaTool("a-tool"))
	s.writeIndex()

	var got []string
	for _, entry := range s.parseIndex().Tools {
		got = append(got, entry.Path)
	}

	s.Require().Equal([]string{
		"ai/tools/alpha/a-tool",
		"ai/tools/alpha/b",
		"ai/tools/probes/2026-12/p",
		"ai/tools/zeta/a",
	}, got)
}

func (s *IndexTestSuite) TestEntriesCarryTheManifests() {
	first := areaTool("first", func(t *aitoolsv1.Tool) {
		t.UseWhen = []string{"formatting"}
		t.NotFor = []string{"linting"}
		t.DryRun = []string{"python3", "main.py", "--dry-run"}
		t.Kadmos = "kadmos://notes/first"
	})
	second := probeTool("second", "2026-12-03")
	s.addTool("area/first", first)
	s.addTool("probes/2026-12/second", second)
	s.writeIndex()

	var index aitoolsv1.Index
	s.Require().NoError(protojson.Unmarshal(s.read(indexRel), &index))

	s.Require().Len(index.GetTools(), 2)
	s.Require().Equal("ai/tools/area/first", index.GetTools()[0].GetPath())
	s.Require().True(proto.Equal(first, index.GetTools()[0].GetManifest()))
	s.Require().Equal("ai/tools/probes/2026-12/second", index.GetTools()[1].GetPath())
	s.Require().True(proto.Equal(second, index.GetTools()[1].GetManifest()))
}

func (s *IndexTestSuite) TestKeysAreSnakeCase() {
	s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) {
		t.UseWhen = []string{"formatting"}
		t.NotFor = []string{"linting"}
		t.DryRun = []string{"python3", "main.py", "--dry-run"}
	}))
	s.writeIndex()

	manifest := s.parseIndex().Tools[0].Manifest

	s.Require().Contains(manifest, "use_when")
	s.Require().Contains(manifest, "not_for")
	s.Require().Contains(manifest, "dry_run")
	s.Require().NotContains(manifest, "useWhen")
	s.Require().NotContains(manifest, "notFor")
	s.Require().NotContains(manifest, "dryRun")
}

func (s *IndexTestSuite) TestRenderingIsTerminatedByExactlyOneNewline() {
	s.addTool("area/foo", areaTool("foo"))
	s.writeIndex()

	data := s.read(indexRel)

	s.Require().True(bytes.HasSuffix(data, []byte("}\n")))
	s.Require().False(bytes.HasSuffix(data, []byte("\n\n")))
	s.Require().True(json.Valid(data))
}

func (s *IndexTestSuite) TestEmptyCatalogueRendersAsAnEmptyObject() {
	s.writeIndex()

	s.Require().Equal("{}\n", string(s.read(indexRel)))
	s.Require().Empty(s.checkOnce())
}

func (s *IndexTestSuite) TestRewritingIsIdempotent() {
	s.addTool("area/foo", areaTool("foo"))
	s.addTool("area/bar", areaTool("bar"))
	s.writeIndex()
	first := s.read(indexRel)

	for range 3 {
		s.writeIndex()
	}

	s.Require().Equal(string(first), string(s.read(indexRel)))
}

func (s *IndexTestSuite) TestBytesDoNotDependOnCreationOrder() {
	names := []string{"zeta", "alpha", "mid"}
	for _, name := range names {
		s.addTool("area/"+name, areaTool(name))
	}
	s.writeIndex()
	forward := s.read(indexRel)

	s.reset()
	for _, name := range slices.Backward(names) {
		s.addTool("area/"+name, areaTool(name))
	}
	s.writeIndex()

	s.Require().Equal(string(forward), string(s.read(indexRel)))
}

func (s *IndexTestSuite) TestCheckTracksTheIndex() {
	s.addTool("area/foo", areaTool("foo"))
	s.Require().Equal([]string{indexRel}, problemPaths(s.checkOnce()), "index missing")

	s.writeIndex()
	s.Require().Empty(s.checkOnce(), "index fresh")

	s.addTool("area/foo", areaTool("foo", func(t *aitoolsv1.Tool) { t.Title = "Renamed" }))
	s.Require().Equal([]string{indexRel}, problemPaths(s.checkOnce()), "manifest edited after indexing")

	s.writeIndex()
	s.Require().Empty(s.checkOnce(), "index fresh again")

	s.addTool("area/bar", areaTool("bar"))
	s.Require().Equal([]string{indexRel}, problemPaths(s.checkOnce()), "tool added after indexing")

	s.writeIndex()
	s.Require().Empty(s.checkOnce(), "index fresh after the addition")

	s.Require().NoError(os.RemoveAll(filepath.Join(s.root, "ai/tools/area/bar")))
	s.Require().Equal([]string{indexRel}, problemPaths(s.checkOnce()), "tool removed after indexing")
}

func (s *IndexTestSuite) TestCheckComparesBytes() {
	cases := []struct {
		name    string
		rewrite func(*IndexTestSuite, []byte) string
	}{
		{name: "compact rendering of the same content", rewrite: func(s *IndexTestSuite, rendered []byte) string {
			var compact bytes.Buffer
			s.Require().NoError(json.Compact(&compact, rendered))
			compact.WriteByte('\n')
			return compact.String()
		}},
		{name: "missing final newline", rewrite: func(_ *IndexTestSuite, rendered []byte) string {
			return string(bytes.TrimSuffix(rendered, []byte("\n")))
		}},
		{name: "doubled final newline", rewrite: func(_ *IndexTestSuite, rendered []byte) string {
			return string(rendered) + "\n"
		}},
		{name: "empty file", rewrite: func(*IndexTestSuite, []byte) string { return "" }},
	}
	for _, tc := range cases {
		s.Run(tc.name, func() {
			s.addTool("area/foo", areaTool("foo"))
			s.writeIndex()
			s.writeRoot(indexRel, tc.rewrite(s, s.read(indexRel)))

			s.Require().Equal([]string{indexRel}, problemPaths(s.checkOnce()))
		})
	}
}

func (s *IndexTestSuite) TestCheckDoesNotCompareTheIndexWhenAManifestFailsToLoad() {
	s.addTool("area/fine", areaTool("fine"))
	s.write("area/broken/tool.json", "{")

	s.Require().Equal([]string{manifestPath("area/broken")}, problemPaths(s.checkOnce()))
}

func (s *IndexTestSuite) TestIndexOfAPartialCatalogueExcludesTheBrokenTool() {
	s.addTool("area/fine", areaTool("fine"))
	s.write("area/broken/tool.json", "{")
	s.writeIndex()

	doc := s.parseIndex()

	s.Require().Len(doc.Tools, 1)
	s.Require().Equal("ai/tools/area/fine", doc.Tools[0].Path)
}
