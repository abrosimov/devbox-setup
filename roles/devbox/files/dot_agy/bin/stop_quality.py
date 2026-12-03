#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _agy_lib import env, findings, hooks, io_json, paths, proc

GIT_TIMEOUT: Final[int] = 10
FORMAT_TIMEOUT: Final[int] = 15
CHECK_TIMEOUT: Final[int] = 30
PIPELINE_TIMEOUT: Final[int] = 50

NEAR_CHANGE_RADIUS: Final[int] = 25
STOP_BLOCK_LIMIT: Final[int] = 3
MAX_LISTED_FINDINGS: Final[int] = 40
MAX_UNPLACED_LINES: Final[int] = 20
SESSION_ID_RE: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$")
PYREFLY_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?:ERROR|WARN)\s+(?P<path>.+?):(?P<line>\d+):\d+(?:-\d+(?::\d+)?)?:\s+(?P<message>\S.*)$",
)
TSC_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?P<path>[^\s(][^(]*)\((?P<line>\d+),\d+\):\s+(?P<message>\S.*)$",
)
HUNK_HEADER_RE: Final[re.Pattern[str]] = re.compile(
    r"^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,(?P<count>\d+))? @@",
)

GO_MARKERS: Final[tuple[str, ...]] = ("go.mod",)
RUFF_MARKERS: Final[tuple[str, ...]] = (
    "pyproject.toml",
    "ruff.toml",
    ".ruff.toml",
)
PRETTIER_MARKERS: Final[tuple[str, ...]] = (
    ".prettierrc",
    ".prettierrc.json",
    ".prettierrc.js",
    ".prettierrc.cjs",
    "prettier.config.js",
    "prettier.config.cjs",
    "prettier.config.mjs",
    "package.json",
)
ESLINT_MARKERS: Final[tuple[str, ...]] = (
    ".eslintrc",
    ".eslintrc.json",
    ".eslintrc.yaml",
    ".eslintrc.yml",
    ".eslintrc.js",
    ".eslintrc.cjs",
    "eslint.config.js",
    "eslint.config.cjs",
    "eslint.config.mjs",
    "eslint.config.ts",
)
TYPESCRIPT_MARKERS: Final[tuple[str, ...]] = ("tsconfig.json",)
JAVASCRIPT_EXTENSIONS: Final[frozenset[str]] = frozenset({".js", ".jsx", ".ts", ".tsx"})
TYPESCRIPT_EXTENSIONS: Final[frozenset[str]] = frozenset({".ts", ".tsx"})
GO_MODULE_RE: Final[re.Pattern[str]] = re.compile(r"^module\s+(\S+)", re.MULTILINE)
PYREFLY_PYPROJECT_RE: Final[re.Pattern[str]] = re.compile(r"^\[tool\.pyrefly\]\s*$", re.MULTILINE)
# pyrefly's default `full-text` format spans several lines per diagnostic;
# `min-text` is one line per error and `--summary=none` removes the progress
# bar and the error tally, so the advisory shown to the model stays compact.
PYREFLY_OUTPUT_FLAGS: Final[tuple[str, ...]] = (
    "--output-format",
    "min-text",
    "--summary=none",
)


@dataclass(frozen=True)
class ChangeSet:
    root: Path
    files: tuple[Path, ...]
    untracked: frozenset[Path] = field(default_factory=frozenset)


@dataclass
class QualityPipeline:
    expires_at: float
    clock: Callable[[], float]
    advisories: list[str]

    @classmethod
    def start(
        cls,
        timeout: int = PIPELINE_TIMEOUT,
        clock: Callable[[], float] = time.monotonic,
    ) -> QualityPipeline:
        return cls(expires_at=clock() + timeout, clock=clock, advisories=[])

    def run(
        self,
        command: list[str],
        *,
        cwd: Path,
        cap: int,
        label: str,
    ) -> proc.CmdResult | None:
        remaining = int(self.expires_at - self.clock())
        if remaining < 1:
            self.advisories.append(f"{label}: skipped because the pipeline deadline was exhausted")
            return None
        timeout = min(cap, remaining)
        result = proc.run_cmd(command, cwd=cwd, timeout=timeout)
        if result.timed_out:
            self.advisories.append(f"{label}: timed out after {timeout}s")
        return result


def collect_git_changes(
    cwd: Path,
    pipeline: QualityPipeline | None = None,
) -> ChangeSet | None:
    active_pipeline = pipeline or QualityPipeline.start()
    root_result = active_pipeline.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=cwd,
        cap=GIT_TIMEOUT,
        label="Git repository discovery",
    )
    if root_result is None or not root_result.success or not root_result.stdout.strip():
        return None

    root = Path(root_result.stdout.rstrip("\r\n")).resolve()
    tracked = active_pipeline.run(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", "-z", "HEAD", "--"],
        cwd=root,
        cap=GIT_TIMEOUT,
        label="Git tracked-change discovery",
    )
    untracked = active_pipeline.run(
        ["git", "ls-files", "--others", "--exclude-standard", "-z", "--"],
        cwd=root,
        cap=GIT_TIMEOUT,
        label="Git untracked-file discovery",
    )

    relative_paths: set[str] = set()
    for result in (tracked, untracked):
        if result is not None and result.success:
            relative_paths.update(name for name in result.stdout.split("\0") if name)
    untracked_names = (
        {name for name in untracked.stdout.split("\0") if name}
        if untracked is not None and untracked.success
        else set()
    )

    files: list[Path] = []
    untracked_files: set[Path] = set()
    for name in sorted(relative_paths):
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            continue
        candidate = root / relative
        if candidate.is_symlink():
            continue
        try:
            resolved = candidate.resolve(strict=True)
        except (OSError, RuntimeError):
            continue
        if resolved.is_relative_to(root) and resolved.is_file():
            files.append(candidate)
            if name in untracked_names:
                untracked_files.add(candidate)
    return ChangeSet(root=root, files=tuple(files), untracked=frozenset(untracked_files))


def _group_by_root(
    files: tuple[Path, ...],
    extensions: frozenset[str],
    markers: tuple[str, ...],
    fallback: Path | None,
) -> dict[Path, tuple[Path, ...]]:
    grouped: dict[Path, list[Path]] = {}
    for file_path in files:
        if file_path.suffix.lower() not in extensions:
            continue
        root = paths.find_project_root(file_path.parent, markers) or fallback
        if root is not None:
            grouped.setdefault(root, []).append(file_path)
    return {
        root: tuple(grouped[root])
        for root in sorted(grouped, key=lambda candidate: candidate.as_posix())
    }


def _ancestors_within(start: Path, boundary: Path) -> tuple[Path, ...]:
    resolved_boundary = boundary.resolve()
    current = start.resolve()
    if not current.is_relative_to(resolved_boundary):
        return ()
    ancestors: list[Path] = []
    while True:
        ancestors.append(current)
        if current == resolved_boundary:
            return tuple(ancestors)
        current = current.parent


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _find_pyrefly_root(start: Path, boundary: Path) -> Path | None:
    # pyrefly reads only `pyrefly.toml` and `[tool.pyrefly]` in pyproject.toml,
    # so there is no setup.cfg section to look for.
    for candidate in _ancestors_within(start, boundary):
        if (candidate / "pyrefly.toml").is_file():
            return candidate
        if PYREFLY_PYPROJECT_RE.search(_read_text(candidate / "pyproject.toml")):
            return candidate
    return None


def _package_has_eslint_config(path: Path) -> bool:
    try:
        data: object = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and "eslintConfig" in data


def _find_eslint_root(start: Path, boundary: Path) -> Path | None:
    for candidate in _ancestors_within(start, boundary):
        if any((candidate / marker).is_file() for marker in ESLINT_MARKERS):
            return candidate
        if _package_has_eslint_config(candidate / "package.json"):
            return candidate
    return None


def _group_by_finder(
    files: tuple[Path, ...],
    extensions: frozenset[str],
    boundary: Path,
    finder: Callable[[Path, Path], Path | None],
) -> dict[Path, tuple[Path, ...]]:
    grouped: dict[Path, list[Path]] = {}
    for file_path in files:
        if file_path.suffix.lower() not in extensions:
            continue
        root = finder(file_path.parent, boundary)
        if root is not None:
            grouped.setdefault(root, []).append(file_path)
    return {
        root: tuple(grouped[root])
        for root in sorted(grouped, key=lambda candidate: candidate.as_posix())
    }


def _go_groups(files: tuple[Path, ...]) -> dict[Path, tuple[Path, ...]]:
    return _group_by_root(files, frozenset({".go"}), GO_MARKERS, None)


def _go_module(root: Path) -> str | None:
    try:
        content = (root / "go.mod").read_text(encoding="utf-8")
    except OSError:
        return None
    match = GO_MODULE_RE.search(content)
    return match.group(1) if match else None


def _goimports_command(root: Path, pipeline: QualityPipeline) -> str:
    result = pipeline.run(
        ["go", "env", "GOPATH"],
        cwd=root,
        cap=FORMAT_TIMEOUT,
        label=f"go env GOPATH ({root})",
    )
    if result is not None and result.success and result.stdout.strip():
        first_gopath = result.stdout.strip().split(os.pathsep, maxsplit=1)[0]
        candidate = Path(first_gopath) / "bin" / "goimports"
        if candidate.is_file():
            return str(candidate)
    return "goimports"


def _run_formatter(
    command: list[str],
    *,
    cwd: Path,
    label: str,
    count: int,
    pipeline: QualityPipeline,
) -> None:
    result = pipeline.run(
        command,
        cwd=cwd,
        cap=FORMAT_TIMEOUT,
        label=f"{label} ({cwd})",
    )
    if result is not None and result.success:
        sys.stderr.write(f"[stop-quality] {label}: formatted {count} file(s)\n")


def _format_go(changes: ChangeSet, pipeline: QualityPipeline) -> None:
    groups = _go_groups(changes.files)
    if not groups:
        return
    goimports = _goimports_command(next(iter(groups)), pipeline)
    for root, files in groups.items():
        module = _go_module(root)
        if module is None:
            continue
        command = [goimports, "-local", module, "-w", *(str(file_path) for file_path in files)]
        _run_formatter(
            command,
            cwd=root,
            label="goimports",
            count=len(files),
            pipeline=pipeline,
        )


def _format_python(changes: ChangeSet, pipeline: QualityPipeline) -> None:
    groups = _group_by_root(
        changes.files,
        frozenset({".py"}),
        RUFF_MARKERS,
        changes.root,
    )
    for root, files in groups.items():
        file_args = [str(file_path) for file_path in files]
        _run_formatter(
            ["ruff", "check", "--fix", "--quiet", *file_args],
            cwd=root,
            label="ruff check --fix",
            count=len(files),
            pipeline=pipeline,
        )
        _run_formatter(
            ["ruff", "format", "--quiet", *file_args],
            cwd=root,
            label="ruff format",
            count=len(files),
            pipeline=pipeline,
        )


def _format_javascript(changes: ChangeSet, pipeline: QualityPipeline) -> None:
    groups = _group_by_root(
        changes.files,
        JAVASCRIPT_EXTENSIONS,
        PRETTIER_MARKERS,
        None,
    )
    for root, files in groups.items():
        command = ["npx", "prettier", "--write", *(str(file_path) for file_path in files)]
        _run_formatter(
            command,
            cwd=root,
            label="prettier",
            count=len(files),
            pipeline=pipeline,
        )


def format_changes(
    changes: ChangeSet,
    pipeline: QualityPipeline | None = None,
) -> QualityPipeline:
    active_pipeline = pipeline or QualityPipeline.start()
    # Without an edit ledger an untracked file may be the operator's scratch
    # file, so only tracked files are rewritten.
    tracked = replace(
        changes,
        files=tuple(file_path for file_path in changes.files if file_path not in changes.untracked),
        untracked=frozenset(),
    )
    _format_go(tracked, active_pipeline)
    _format_python(tracked, active_pipeline)
    _format_javascript(tracked, active_pipeline)
    return active_pipeline


def _combined_output(result: proc.CmdResult) -> str:
    return "\n".join(part for part in (result.stdout.strip(), result.stderr.strip()) if part)


@dataclass(frozen=True)
class CheckResult:
    tool: str
    root: Path
    located: tuple[findings.Finding, ...]
    unplaced: str | None


def parse_pyrefly(output: str, cwd: Path) -> list[findings.Finding]:
    return findings.parse_with(PYREFLY_LINE_RE, output, cwd)


def parse_tsc(output: str, cwd: Path) -> list[findings.Finding]:
    return findings.parse_with(TSC_LINE_RE, output, cwd)


def _keep_all(found: list[findings.Finding]) -> list[findings.Finding]:
    return found


# Checkers that lint a whole package (golangci-lint, tsc) also report files
# outside the change set; those findings are dropped. Output that names no line
# at all (a crashed checker, a broken config) is kept as unplaced. A JSON report
# is read from stdout alone, because any warning on stderr would make it unparseable.
def _check_result(
    tool: str,
    result: proc.CmdResult | None,
    *,
    root: Path,
    files: tuple[Path, ...],
    parse: Callable[[str, Path], list[findings.Finding]],
    keep: Callable[[list[findings.Finding]], list[findings.Finding]] = _keep_all,
    stdout_only: bool = False,
) -> CheckResult | None:
    if result is None or result.success or result.timed_out:
        return None
    output = _combined_output(result)
    reported = parse(result.stdout if stdout_only else output, root)
    changed_files = {file_path.resolve() for file_path in files}
    kept = keep([item for item in reported if item.path in changed_files])
    if kept:
        return CheckResult(tool=tool, root=root, located=tuple(kept), unplaced=None)
    if reported:
        return None
    return CheckResult(
        tool=tool,
        root=root,
        located=(),
        unplaced=output or f"exited with status {result.returncode}",
    )


def _is_dockerfile(file_path: Path) -> bool:
    name = file_path.name.lower()
    return name == "dockerfile" or name.startswith("dockerfile.") or name.endswith(".dockerfile")


def _is_compose_file(file_path: Path) -> bool:
    name = file_path.name.lower()
    return file_path.suffix.lower() in {".yml", ".yaml"} and name.startswith(
        ("compose", "docker-compose"),
    )


def _lint_containers(changes: ChangeSet, pipeline: QualityPipeline) -> list[CheckResult | None]:
    results: list[CheckResult | None] = []
    dockerfiles = tuple(file_path for file_path in changes.files if _is_dockerfile(file_path))
    if dockerfiles:
        result = pipeline.run(
            ["hadolint", "--no-color", *(str(file_path) for file_path in dockerfiles)],
            cwd=changes.root,
            cap=CHECK_TIMEOUT,
            label="hadolint",
        )
        results.append(
            _check_result(
                "hadolint",
                result,
                root=changes.root,
                files=dockerfiles,
                parse=findings.parse_located_lines,
                keep=findings.drop_hadolint_low_severity,
            ),
        )

    compose_files = tuple(file_path for file_path in changes.files if _is_compose_file(file_path))
    if compose_files:
        result = pipeline.run(
            ["dclint", "--formatter", "json", *(str(file_path) for file_path in compose_files)],
            cwd=changes.root,
            cap=CHECK_TIMEOUT,
            label="dclint",
        )
        results.append(
            _check_result(
                "dclint",
                result,
                root=changes.root,
                files=compose_files,
                parse=findings.parse_json_report,
                stdout_only=True,
            ),
        )
    return results


def _go_targets(root: Path, files: tuple[Path, ...]) -> list[str]:
    relative_dirs = {file_path.parent.relative_to(root).as_posix() for file_path in files}
    if "." in relative_dirs:
        return ["./..."]
    return [f"./{relative_dir}/..." for relative_dir in sorted(relative_dirs)]


def _lint_go(changes: ChangeSet, pipeline: QualityPipeline) -> list[CheckResult | None]:
    results: list[CheckResult | None] = []
    for root, files in _go_groups(changes.files).items():
        result = pipeline.run(
            [
                "golangci-lint",
                "run",
                "--fast-only",
                # Relative paths would be relative to the config file, which may sit above go.mod.
                "--path-mode=abs",
                "--output.text.print-issued-lines=false",
                "--output.text.colors=false",
                *_go_targets(root, files),
            ],
            cwd=root,
            cap=CHECK_TIMEOUT,
            label=f"golangci-lint ({root})",
        )
        results.append(
            _check_result(
                "golangci-lint",
                result,
                root=root,
                files=files,
                parse=findings.parse_located_lines,
            ),
        )
    return results


def _lint_python(changes: ChangeSet, pipeline: QualityPipeline) -> list[CheckResult | None]:
    results: list[CheckResult | None] = []
    groups = _group_by_root(
        changes.files,
        frozenset({".py"}),
        RUFF_MARKERS,
        changes.root,
    )
    for root, files in groups.items():
        file_args = [str(file_path) for file_path in files]
        ruff_result = pipeline.run(
            ["ruff", "check", "--output-format", "concise", *file_args],
            cwd=root,
            cap=CHECK_TIMEOUT,
            label=f"ruff ({root})",
        )
        results.append(
            _check_result(
                "ruff",
                ruff_result,
                root=root,
                files=files,
                parse=findings.parse_located_lines,
            ),
        )

    pyrefly_groups = _group_by_finder(
        changes.files,
        frozenset({".py"}),
        changes.root,
        _find_pyrefly_root,
    )
    for root, files in pyrefly_groups.items():
        file_args = [str(file_path) for file_path in files]
        base = ["uv", "run", "pyrefly"] if (root / "uv.lock").exists() else ["pyrefly"]
        command = [*base, "check", *PYREFLY_OUTPUT_FLAGS, *file_args]
        pyrefly_result = pipeline.run(
            command,
            cwd=root,
            cap=CHECK_TIMEOUT,
            label=f"pyrefly ({root})",
        )
        results.append(
            _check_result("pyrefly", pyrefly_result, root=root, files=files, parse=parse_pyrefly),
        )
    return results


def _lint_javascript(changes: ChangeSet, pipeline: QualityPipeline) -> list[CheckResult | None]:
    results: list[CheckResult | None] = []
    eslint_groups = _group_by_finder(
        changes.files,
        JAVASCRIPT_EXTENSIONS,
        changes.root,
        _find_eslint_root,
    )
    for root, files in eslint_groups.items():
        result = pipeline.run(
            [
                "npx",
                "eslint",
                "--no-error-on-unmatched-pattern",
                "--format",
                "json",
                *(str(file_path) for file_path in files),
            ],
            cwd=root,
            cap=CHECK_TIMEOUT,
            label=f"eslint ({root})",
        )
        results.append(
            _check_result(
                "eslint",
                result,
                root=root,
                files=files,
                parse=findings.parse_json_report,
                stdout_only=True,
            ),
        )

    typescript_groups = _group_by_root(
        changes.files,
        TYPESCRIPT_EXTENSIONS,
        TYPESCRIPT_MARKERS,
        None,
    )
    for root, files in typescript_groups.items():
        result = pipeline.run(
            ["npx", "tsc", "--noEmit"],
            cwd=root,
            cap=CHECK_TIMEOUT,
            label=f"tsc ({root})",
        )
        results.append(_check_result("tsc", result, root=root, files=files, parse=parse_tsc))
    return results


def lint_changes(
    changes: ChangeSet,
    pipeline: QualityPipeline | None = None,
) -> list[CheckResult]:
    active_pipeline = pipeline or QualityPipeline.start()
    results = [
        *_lint_containers(changes, active_pipeline),
        *_lint_go(changes, active_pipeline),
        *_lint_python(changes, active_pipeline),
        *_lint_javascript(changes, active_pipeline),
    ]
    return [result for result in results if result is not None]


# With -U0 an added line that itself starts with "++ " is printed as "+++ ",
# so file headers are read only between "diff --git" and the first hunk. Git
# ends the header with a TAB when the path contains a space.
def parse_changed_lines(diff_output: str, root: Path) -> dict[Path, frozenset[int]]:
    collected: dict[Path, set[int]] = {}
    current: set[int] | None = None
    in_header = False
    for line in diff_output.splitlines():
        if line.startswith("diff --git "):
            in_header = True
            current = None
            continue
        if in_header and line.startswith("+++ "):
            target = line.removeprefix("+++ ").removesuffix("\t")
            if target != "/dev/null":
                path = (root / target.removeprefix("b/")).resolve()
                current = collected.setdefault(path, set())
            continue
        match = HUNK_HEADER_RE.match(line)
        if match is None:
            continue
        in_header = False
        if current is None:
            continue
        start = int(match.group("start"))
        count = int(match.group("count") or "1")
        if count == 0:
            current.add(max(start, 1))
        else:
            current.update(range(start, start + count))
    return {path: frozenset(lines) for path, lines in collected.items()}


# An untracked file has no known changed lines (None): it may be the operator's
# scratch file rather than the agent's. A tracked file the diff does not mention
# has no changed line. None overall: Git could not tell.
def changed_lines(
    changes: ChangeSet,
    pipeline: QualityPipeline,
) -> dict[Path, frozenset[int] | None] | None:
    result: dict[Path, frozenset[int] | None] = {
        file_path.resolve(): None for file_path in changes.untracked
    }
    tracked_files = [file_path for file_path in changes.files if file_path not in changes.untracked]
    if not tracked_files:
        return result
    diff = pipeline.run(
        [
            "git",
            "-c",
            "core.quotePath=false",
            "diff",
            "-U0",
            "--no-color",
            "--no-ext-diff",
            "--no-renames",
            "--src-prefix=a/",
            "--dst-prefix=b/",
            "HEAD",
            "--",
            *(str(file_path) for file_path in tracked_files),
        ],
        cwd=changes.root,
        cap=GIT_TIMEOUT,
        label="git diff",
    )
    if diff is None or not diff.success:
        return None
    hunks = parse_changed_lines(diff.stdout, changes.root)
    for file_path in tracked_files:
        resolved = file_path.resolve()
        result[resolved] = hunks.get(resolved, frozenset())
    return result


@dataclass(frozen=True)
class GateReport:
    near: tuple[str, ...]
    distant: tuple[str, ...]
    unplaced: tuple[str, ...]
    advisories: tuple[str, ...]
    lines_known: bool
    untracked: tuple[str, ...] = ()

    @property
    def empty(self) -> bool:
        return not (self.near or self.distant or self.untracked or self.unplaced or self.advisories)


def _render_finding(result: CheckResult, item: findings.Finding) -> str:
    location = (
        item.path.relative_to(result.root) if item.path.is_relative_to(result.root) else item.path
    )
    return f"{result.tool}: {location.as_posix()}:{item.line}: {item.message}"


def _truncated_output(text: str) -> str:
    lines = text.splitlines()
    if len(lines) <= MAX_UNPLACED_LINES:
        return text
    hidden = len(lines) - MAX_UNPLACED_LINES
    return "\n".join([*lines[:MAX_UNPLACED_LINES], f"... and {hidden} more line(s)"])


def classify(
    results: list[CheckResult],
    changed: dict[Path, frozenset[int] | None] | None,
    advisories: list[str],
) -> GateReport:
    near: list[str] = []
    distant: list[str] = []
    untracked: list[str] = []
    unplaced: list[str] = []
    for result in results:
        if result.unplaced is not None:
            unplaced.append(f"{result.tool}:\n{_truncated_output(result.unplaced)}")
        for item in result.located:
            rendered = _render_finding(result, item)
            if changed is None:
                distant.append(rendered)
                continue
            match changed.get(item.path, frozenset()):
                case None:
                    untracked.append(rendered)
                case lines if findings.is_near(item.line, lines, NEAR_CHANGE_RADIUS):
                    near.append(rendered)
                case _:
                    distant.append(rendered)
    return GateReport(
        near=tuple(near),
        distant=tuple(distant),
        unplaced=tuple(unplaced),
        advisories=tuple(advisories),
        lines_known=changed is not None,
        untracked=tuple(untracked),
    )


def _bullets(items: tuple[str, ...]) -> str:
    shown = [f"- {item}" for item in items[:MAX_LISTED_FINDINGS]]
    if len(items) > MAX_LISTED_FINDINGS:
        shown.append(f"- ... and {len(items) - MAX_LISTED_FINDINGS} more")
    return "\n".join(shown)


def _secondary_sections(report: GateReport) -> list[str]:
    sections: list[str] = []
    if report.distant:
        where = (
            f"further than {NEAR_CHANGE_RADIUS} lines from the changed lines"
            if report.lines_known
            else "in the changed files; Git could not say which lines changed"
        )
        sections.append(
            f"Findings {where} (not blocking). They are outside your task: list them in "
            "your report as candidates for a separate defect report.\n" + _bullets(report.distant),
        )
    if report.untracked:
        sections.append(
            "Findings in files Git does not track, so it cannot say which lines changed "
            "(not blocking). Fix those in files you created; list the rest in your report.\n"
            + _bullets(report.untracked),
        )
    if report.unplaced:
        sections.append(
            "Checker output that names no line in the changed files (not blocking):\n\n"
            + "\n\n".join(report.unplaced),
        )
    if report.advisories:
        sections.append(
            "Quality checks were incomplete; list them in your report:\n"
            + "\n".join(f"- {item}" for item in report.advisories),
        )
    return sections


def render_block_reason(report: GateReport, attempt: int) -> str:
    head = (
        f"[stop-quality] Quality checks report {len(report.near)} finding(s) within "
        f"{NEAR_CHANGE_RADIUS} lines of changed lines. Fix them before completing the task "
        f"(block {attempt} of at most {STOP_BLOCK_LIMIT} for this change; after that the "
        "task completes with them listed as unresolved).\n" + _bullets(report.near)
    )
    return "\n\n".join([head, *_secondary_sections(report)])


def render_unresolved_message(report: GateReport) -> str:
    head = (
        f"[stop-quality] The stop gate has blocked {STOP_BLOCK_LIMIT} times for this change "
        f"and now lets the task complete. These findings within {NEAR_CHANGE_RADIUS} lines of "
        "changed lines are unresolved; list them in your report as unresolved:\n"
        + _bullets(report.near)
    )
    return "\n\n".join([head, *_secondary_sections(report)])


def render_advisory_message(report: GateReport) -> str:
    head = (
        f"[stop-quality] No finding lies within {NEAR_CHANGE_RADIUS} lines of changed lines."
        if report.lines_known
        else "[stop-quality] Quality checks reported:"
    )
    return "\n\n".join([head, *_secondary_sections(report)])


def change_fingerprint(changes: ChangeSet) -> str:
    material: list[str] = []
    for file_path in changes.files:
        try:
            stat = file_path.stat()
        except OSError:
            continue
        material.append(f"{file_path}\0{stat.st_mtime_ns}\0{stat.st_size}")
    return hashlib.sha256("\n".join(material).encode("utf-8")).hexdigest()


@dataclass
class GateState:
    chain: int
    changes: dict[str, int]


def gate_state_path(session_id: str | None, root: Path) -> Path:
    if session_id is not None and SESSION_ID_RE.match(session_id):
        key = session_id
    else:
        key = hashlib.sha256(str(root).encode("utf-8")).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / f"agy-stop-quality-{key}.json"


def load_gate_state(path: Path) -> GateState:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError:
        return GateState(chain=0, changes={})
    data = io_json.safe_load_json(raw)
    chain = data.get("chain")
    changes = data.get("changes")
    return GateState(
        chain=chain if isinstance(chain, int) else 0,
        changes=(
            {
                key: value
                for key, value in changes.items()
                if isinstance(key, str) and isinstance(value, int)
            }
            if isinstance(changes, dict)
            else {}
        ),
    )


def save_gate_state(path: Path, state: GateState) -> None:
    try:
        paths.atomic_write(path, json.dumps({"chain": state.chain, "changes": state.changes}))
    except OSError:
        return


# A block makes the agent continue and fire Stop again with continuationActive
# set; the chain counter caps consecutive blocks within one turn even when every
# attempt edits the files and so changes the fingerprint.
def claim_block(state: GateState, fingerprint: str) -> int | None:
    change_blocks = state.changes.get(fingerprint, 0)
    if change_blocks >= STOP_BLOCK_LIMIT or state.chain >= STOP_BLOCK_LIMIT:
        return None
    attempt = max(change_blocks, state.chain) + 1
    state.changes[fingerprint] = change_blocks + 1
    state.chain += 1
    return attempt


@dataclass(frozen=True)
class Block:
    reason: str


@dataclass(frozen=True)
class Context:
    message: str


def evaluate_stop(
    cwd: Path,
    *,
    session_id: str | None,
    continuing: bool,
) -> Block | Context | None:
    pipeline = QualityPipeline.start()
    changes = collect_git_changes(cwd, pipeline)
    if changes is None or not changes.files:
        if pipeline.advisories:
            return Context(render_advisory_message(classify([], None, pipeline.advisories)))
        return None

    state_path = gate_state_path(session_id, changes.root)
    state = load_gate_state(state_path)
    if not continuing:
        state.chain = 0

    format_changes(changes, pipeline)
    results = lint_changes(changes, pipeline)
    changed = changed_lines(changes, pipeline) if any(result.located for result in results) else {}
    report = classify(results, changed, pipeline.advisories)

    outcome: Block | Context | None
    if report.near:
        attempt = claim_block(state, change_fingerprint(changes))
        outcome = (
            Block(render_block_reason(report, attempt))
            if attempt is not None
            else Context(render_unresolved_message(report))
        )
    elif report.empty:
        outcome = None
    else:
        outcome = Context(render_advisory_message(report))
    save_gate_state(state_path, state)
    return outcome


# The payload cwd is the agent's working directory, which need not be the hook
# process's; it is empty when the conversation has no workspace.
def agent_cwd(data: dict[str, object]) -> Path:
    match data.get("cwd"):
        case str(value) if value and Path(value).is_absolute() and Path(value).is_dir():
            return Path(value)
        case _:
            return Path.cwd()


def main() -> int:
    env.setup()
    data = hooks.read_hook_input()
    if not data:
        return hooks.ALLOW
    conversation_value = data.get("conversationId")
    outcome = evaluate_stop(
        agent_cwd(data),
        session_id=conversation_value if isinstance(conversation_value, str) else None,
        continuing=data.get("continuationActive") is True,
    )
    match outcome:
        case Block(reason=reason):
            hooks.write_stop_block(reason)
        case Context(message=message):
            hooks.write_stop_allow(message)
        case None:
            pass
    return hooks.ALLOW


if __name__ == "__main__":
    sys.exit(main())
