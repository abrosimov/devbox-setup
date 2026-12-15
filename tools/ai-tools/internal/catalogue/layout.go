package catalogue

import (
	"fmt"
	"path"
	"regexp"
	"slices"
	"strings"
	"time"
)

const (
	probesDir   = "probes"
	monthLayout = "2006-01"
)

var (
	namePattern  = regexp.MustCompile(`^[a-z0-9]+(-[a-z0-9]+)*$`)
	topLevelFile = map[string]bool{IndexFile: true, "README.md": true}
)

type toolDir struct {
	rel   string
	slug  string
	month string
}

func (d toolDir) isProbe() bool {
	return d.month != ""
}

func discover(files []string, problems *problemSet) []toolDir {
	found := make(map[string]toolDir)
	hasManifest := make(map[string]bool)
	for _, f := range files {
		parts := strings.Split(f, "/")
		if len(parts) == 1 {
			if !topLevelFile[f] {
				problems.add(repoPath(f), "unexpected file; the top level of "+ToolsDir+" holds only index.json, README.md and tool directories")
			}
			continue
		}

		dir, depth, ok := placeTool(parts, problems)
		if !ok {
			continue
		}
		found[dir.rel] = dir
		switch {
		case len(parts) == depth+1 && parts[depth] == ManifestFile:
			hasManifest[dir.rel] = true
		case parts[len(parts)-1] == ManifestFile:
			problems.add(repoPath(f), "a manifest belongs directly in its tool directory, "+repoPath(dir.rel))
		}
	}

	dirs := make([]toolDir, 0, len(found))
	for rel, dir := range found {
		if !hasManifest[rel] {
			problems.add(repoPath(rel), "tool directory has no "+ManifestFile)
			continue
		}
		dirs = append(dirs, dir)
	}
	slices.SortFunc(dirs, func(a, b toolDir) int { return strings.Compare(a.rel, b.rel) })
	return dirs
}

func placeTool(parts []string, problems *problemSet) (toolDir, int, bool) {
	file := repoPath(path.Join(parts...))
	if parts[0] == probesDir {
		if len(parts) < 4 {
			problems.add(file, "probes live in "+ToolsDir+"/probes/<yyyy-mm>/<slug>/; no other files are allowed under probes/")
			return toolDir{}, 0, false
		}
		month, slug := parts[1], parts[2]
		if _, err := time.Parse(monthLayout, month); err != nil {
			problems.add(repoPath(path.Join(probesDir, month)), "probe month directory must be named yyyy-mm")
			return toolDir{}, 0, false
		}
		rel := path.Join(probesDir, month, slug)
		if !validName(rel, slug, problems) {
			return toolDir{}, 0, false
		}
		return toolDir{rel: rel, slug: slug, month: month}, 3, true
	}

	if len(parts) < 3 {
		problems.add(file, fmt.Sprintf("an area directory holds only tool directories; move this file into %s/<slug>/", repoPath(parts[0])))
		return toolDir{}, 0, false
	}
	area, slug := parts[0], parts[1]
	rel := path.Join(area, slug)
	if !validName(area, area, problems) || !validName(rel, slug, problems) {
		return toolDir{}, 0, false
	}
	return toolDir{rel: rel, slug: slug}, 2, true
}

func validName(rel, name string, problems *problemSet) bool {
	if namePattern.MatchString(name) {
		return true
	}
	problems.add(repoPath(rel), fmt.Sprintf("directory name %q must be lowercase kebab-case", name))
	return false
}
