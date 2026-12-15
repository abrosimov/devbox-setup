package catalogue

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"slices"
	"strings"
)

const (
	ToolsDir     = "ai/tools"
	IndexFile    = "index.json"
	ManifestFile = "tool.json"
)

func repoPath(rel string) string {
	return path.Join(ToolsDir, rel)
}

func diskPath(root, rel string) string {
	return filepath.Join(root, filepath.FromSlash(repoPath(rel)))
}

// listFiles returns the files under ai/tools that Git tracks or would track, relative to ai/tools,
// so that ignored artefacts such as virtual environments are neither catalogued nor checked.
func listFiles(ctx context.Context, root string) ([]string, error) {
	cmd := exec.CommandContext(ctx, "git", "-C", root,
		"ls-files", "-z", "--cached", "--others", "--exclude-standard", "--deduplicate", "--", ToolsDir)
	var stderr bytes.Buffer
	cmd.Stderr = &stderr
	out, err := cmd.Output()
	if err != nil {
		return nil, fmt.Errorf("listing files under %s in %s: %w: %s", ToolsDir, root, err, strings.TrimSpace(stderr.String()))
	}

	var files []string
	for _, p := range strings.Split(string(out), "\x00") {
		rel, ok := strings.CutPrefix(p, ToolsDir+"/")
		if !ok || rel == "" {
			continue
		}
		info, err := os.Lstat(diskPath(root, rel))
		if errors.Is(err, fs.ErrNotExist) {
			continue
		}
		if err != nil {
			return nil, fmt.Errorf("inspecting %s: %w", p, err)
		}
		if info.IsDir() {
			continue
		}
		files = append(files, rel)
	}
	slices.Sort(files)
	return files, nil
}
