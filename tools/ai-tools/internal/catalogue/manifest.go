package catalogue

import (
	"fmt"
	"net/url"
	"os"
	"path"
	"strings"
	"time"

	"google.golang.org/protobuf/encoding/protojson"

	aitoolsv1 "github.com/abrosimov/devbox-setup/tools/ai-tools/gen/aitools/v1"
)

type tool struct {
	dir      toolDir
	manifest *aitoolsv1.Tool
}

func (t tool) path() string {
	return repoPath(t.dir.rel)
}

func load(root string, dirs []toolDir, problems *problemSet) []tool {
	tools := make([]tool, 0, len(dirs))
	for _, dir := range dirs {
		manifestPath := repoPath(path.Join(dir.rel, ManifestFile))
		data, err := os.ReadFile(diskPath(root, path.Join(dir.rel, ManifestFile)))
		if err != nil {
			problems.add(manifestPath, fmt.Sprintf("reading manifest: %v", err))
			continue
		}
		manifest := &aitoolsv1.Tool{}
		if err := protojson.Unmarshal(data, manifest); err != nil {
			problems.add(manifestPath, fmt.Sprintf("parsing manifest: %v", err))
			continue
		}
		tools = append(tools, tool{dir: dir, manifest: manifest})
	}
	return tools
}

func validate(tools []tool, problems *problemSet) {
	bySlug := make(map[string][]string)
	for _, t := range tools {
		bySlug[t.manifest.GetSlug()] = append(bySlug[t.manifest.GetSlug()], t.path())
	}

	for _, t := range tools {
		manifestPath := repoPath(path.Join(t.dir.rel, ManifestFile))
		for _, message := range manifestProblems(t) {
			problems.add(manifestPath, message)
		}
		if others := bySlug[t.manifest.GetSlug()]; t.manifest.GetSlug() != "" && len(others) > 1 {
			problems.add(manifestPath, fmt.Sprintf("slug %q is used by more than one tool: %s", t.manifest.GetSlug(), strings.Join(others, ", ")))
		}
		for _, slug := range t.manifest.GetSupersedes() {
			if strings.TrimSpace(slug) != "" && slug != t.manifest.GetSlug() && len(bySlug[slug]) == 0 {
				problems.add(manifestPath, fmt.Sprintf("supersedes %q, which is not a tool in this repository", slug))
			}
		}
	}
}

func manifestProblems(t tool) []string {
	m := t.manifest
	var out []string

	if m.GetSlug() != t.dir.slug {
		out = append(out, fmt.Sprintf("slug %q does not match its directory name %q", m.GetSlug(), t.dir.slug))
	}
	out = append(out, requiredText("title", m.GetTitle())...)
	out = append(out, requiredText("purpose", m.GetPurpose())...)
	out = append(out, listProblems("use_when", m.GetUseWhen())...)
	out = append(out, listProblems("not_for", m.GetNotFor())...)
	out = append(out, statusProblems(t)...)

	switch {
	case strings.TrimSpace(m.GetLanguage()) == "":
		out = append(out, "language is required")
	case forbiddenLanguage(m.GetLanguage()):
		out = append(out, fmt.Sprintf("language %q is forbidden: shell and Perl are not allowed", m.GetLanguage()))
	}

	if len(m.GetRun()) == 0 {
		out = append(out, "run is required")
	}
	out = append(out, argvProblems("run", m.GetRun())...)
	out = append(out, argvProblems("dry_run", m.GetDryRun())...)
	out = append(out, argvProblems("test", m.GetTest())...)

	out = append(out, createdProblems(t)...)
	out = append(out, listProblems("supersedes", m.GetSupersedes())...)
	seen := make(map[string]bool)
	for _, slug := range m.GetSupersedes() {
		if slug == m.GetSlug() {
			out = append(out, "a tool cannot supersede itself")
		}
		if seen[slug] {
			out = append(out, fmt.Sprintf("supersedes lists %q more than once", slug))
		}
		seen[slug] = true
	}

	if kadmos := m.GetKadmos(); kadmos != "" {
		if u, err := url.Parse(kadmos); err != nil || !u.IsAbs() {
			out = append(out, fmt.Sprintf("kadmos %q is not an absolute URI", kadmos))
		}
	}
	return out
}

func statusProblems(t tool) []string {
	m := t.manifest
	switch status := m.GetStatus(); status {
	case aitoolsv1.Status_STATUS_UNSPECIFIED:
		return []string{"status is required"}
	case aitoolsv1.Status_STATUS_PROBE:
		var out []string
		if !t.dir.isProbe() {
			out = append(out, "a probe lives under "+ToolsDir+"/probes/<yyyy-mm>/")
		}
		if len(m.GetTest()) == 0 && strings.TrimSpace(m.GetFinding()) == "" {
			out = append(out, "a probe without a test needs a finding")
		}
		return out
	case aitoolsv1.Status_STATUS_REUSABLE, aitoolsv1.Status_STATUS_SHARED:
		var out []string
		if t.dir.isProbe() {
			out = append(out, fmt.Sprintf("a %s tool lives under %s/<area>/, not under probes/", status, ToolsDir))
		}
		if len(m.GetTest()) == 0 {
			out = append(out, fmt.Sprintf("a %s tool needs a test", status))
		}
		return out
	case aitoolsv1.Status_STATUS_SUPERSEDED:
		return nil
	default:
		return []string{fmt.Sprintf("unknown status %d", status)}
	}
}

func createdProblems(t tool) []string {
	created := t.manifest.GetCreated()
	if created == "" {
		return []string{"created is required"}
	}
	if _, err := time.Parse(time.DateOnly, created); err != nil {
		return []string{fmt.Sprintf("created %q is not a date in the form YYYY-MM-DD", created)}
	}
	if t.dir.isProbe() && !strings.HasPrefix(created, t.dir.month+"-") {
		return []string{fmt.Sprintf("created %s is not in the month of the probe's directory, %s", created, t.dir.month)}
	}
	return nil
}

func requiredText(field, value string) []string {
	if strings.TrimSpace(value) == "" {
		return []string{field + " is required"}
	}
	return nil
}

func listProblems(field string, values []string) []string {
	var out []string
	for i, v := range values {
		if strings.TrimSpace(v) == "" {
			out = append(out, fmt.Sprintf("%s[%d] is empty", field, i))
		}
	}
	return out
}

func argvProblems(field string, argv []string) []string {
	out := listProblems(field, argv)
	if interpreter := interpreterOf(argv); forbiddenInterpreters[interpreter] {
		out = append(out, fmt.Sprintf("%s starts %s: commands run without a shell, and shell and Perl are forbidden", field, interpreter))
	}
	return out
}
