#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _claude_lib import env, findings, hooks, paths, proc, session_state

GIT_TIMEOUT: Final[int] = 10
FORMAT_TIMEOUT: Final[int] = 15
CHECK_TIMEOUT: Final[int] = 30
PIPELINE_TIMEOUT: Final[int] = 50

NEAR_CHANGE_RADIUS: Final[int] = 25
STOP_BLOCK_LIMIT: Final[int] = 3
CHAIN_BLOCKS_COUNTER: Final[str] = "stop-chain-blocks"
CHANGE_BLOCKS_PREFIX: Final[str] = "stop-blocks:"
MAX_LISTED_FINDINGS: Final[int] = 40
MAX_UNPLACED_LINES: Final[int] = 20

GO_MARKERS: Final[tuple[str, ...]] = ("go.mod",)
RUFF_MARKERS: Final[tuple[str, ...]] = (
    "pyproject.toml",
    "ruff.toml",
    ".ruff.toml",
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
# Any header under `tool.pyrefly` counts, including `[tool.pyrefly.errors]` and
# `[[tool.pyrefly.sub-config]]`: a project can configure pyrefly entirely through
# subtables without ever writing the bare `[tool.pyrefly]` header.
PYREFLY_PYPROJECT_RE: Final[re.Pattern[str]] = re.compile(
    r"^\[\[?tool\.pyrefly[.\]]",
    re.MULTILINE,
)
# pyrefly's default `full-text` format spends several lines and a source excerpt
# per diagnostic; the stop message is injected into context, so it gets the
# one-line-per-error form instead.
PYREFLY_OUTPUT_FORMAT: Final[str] = "min-text"
PYREFLY_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?:ERROR|WARN)\s+(?P<path>.+?):(?P<line>\d+):\d+(?:-\d+(?::\d+)?)?:\s+(?P<message>\S.*)$",
)
TSC_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?P<path>[^\s(][^(]*)\((?P<line>\d+),\d+\):\s+(?P<message>\S.*)$",
)
HUNK_HEADER_RE: Final[re.Pattern[str]] = re.compile(
    r"^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,(?P<count>\d+))? @@",
)


@dataclass(frozen=True)
class ChangeSet:
    root: Path
    files: tuple[Path, ...]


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


def session_project_root(cwd: Path) -> Path:
    resolved = cwd.resolve()
    return paths.find_git_root(resolved) or resolved


# The ledger holds every path the session's Edit/Write/MultiEdit/NotebookEdit
# calls touched (post_edit_lint.py records it), subagents included. Files the
# session changed only through Bash are not in it.
def collect_session_changes(state: session_state.SessionState, cwd: Path) -> ChangeSet:
    root = session_project_root(cwd)
    files = tuple(
        path
        for path in state.edited_paths()
        if path.is_file() and path.is_relative_to(root) and not paths.is_temp_path(path)
    )
    return ChangeSet(root=root, files=files)


def change_fingerprint(changes: ChangeSet) -> str:
    material: list[str] = []
    for file_path in changes.files:
        try:
            stat = file_path.stat()
        except OSError:
            continue
        material.append(f"{file_path}\0{stat.st_mtime_ns}\0{stat.st_size}")
    digest = hashlib.sha256("\n".join(material).encode("utf-8")).hexdigest()
    return f"stop-check:{digest}"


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


# goimports -local is the global rules' Go formatting invariant, and this is the
# hook that enforces it; it only ever sees the session's own Go files. Nothing
# else is rewritten: other languages are reported, never reformatted.
def format_changes(
    changes: ChangeSet,
    pipeline: QualityPipeline | None = None,
) -> QualityPipeline:
    active_pipeline = pipeline or QualityPipeline.start()
    _format_go(changes, active_pipeline)
    return active_pipeline


def _combined_output(result: proc.CmdResult) -> str:
    return "\n".join(part for part in (result.stdout.strip(), result.stderr.strip()) if part)


@dataclass(frozen=True)
class CheckResult:
    tool: str
    root: Path
    located: tuple[findings.Finding, ...]
    unplaced: str | None


def _parse_with(pattern: re.Pattern[str], output: str, cwd: Path) -> list[findings.Finding]:
    found: list[findings.Finding] = []
    for line in output.splitlines():
        match = pattern.match(line.strip())
        if match is None:
            continue
        raw = Path(match.group("path"))
        found.append(
            findings.Finding(
                path=(raw if raw.is_absolute() else cwd / raw).resolve(),
                line=int(match.group("line")),
                message=match.group("message").strip(),
            ),
        )
    return found


def parse_pyrefly(output: str, cwd: Path) -> list[findings.Finding]:
    return _parse_with(PYREFLY_LINE_RE, output, cwd)


def parse_tsc(output: str, cwd: Path) -> list[findings.Finding]:
    return _parse_with(TSC_LINE_RE, output, cwd)


def _keep_all(found: list[findings.Finding]) -> list[findings.Finding]:
    return found


# Checkers that lint a whole package (golangci-lint, tsc) also report files the
# session never edited; those findings are dropped. Output that names no line at
# all (a crashed checker, a broken config) is kept as unplaced. A JSON report is
# read from stdout alone, because any warning on stderr would make it unparseable.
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
    session_files = {file_path.resolve() for file_path in files}
    kept = keep([item for item in reported if item.path in session_files])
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
        check = [
            "pyrefly",
            "check",
            "--output-format",
            PYREFLY_OUTPUT_FORMAT,
            *(str(file_path) for file_path in files),
        ]
        command = ["uv", "run", *check] if (root / "uv.lock").exists() else check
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


# A file Git does not track is changed as a whole (None). A tracked file the
# diff does not mention has no changed line. None overall: Git could not tell.
def changed_lines(
    changes: ChangeSet,
    pipeline: QualityPipeline,
) -> dict[Path, frozenset[int] | None] | None:
    file_args = [str(file_path) for file_path in changes.files]
    listed = pipeline.run(
        ["git", "ls-files", "-z", "--", *file_args],
        cwd=changes.root,
        cap=GIT_TIMEOUT,
        label="git ls-files",
    )
    if listed is None or not listed.success:
        return None
    tracked = {(changes.root / name).resolve() for name in listed.stdout.split("\0") if name}
    result: dict[Path, frozenset[int] | None] = {
        file_path: None for file_path in changes.files if file_path not in tracked
    }
    tracked_files = [file_path for file_path in changes.files if file_path in tracked]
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
        result[file_path] = hunks.get(file_path, frozenset())
    return result


@dataclass(frozen=True)
class GateReport:
    near: tuple[str, ...]
    distant: tuple[str, ...]
    unplaced: tuple[str, ...]
    advisories: tuple[str, ...]
    lines_known: bool

    @property
    def empty(self) -> bool:
        return not (self.near or self.distant or self.unplaced or self.advisories)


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
    unplaced: list[str] = []
    for result in results:
        if result.unplaced is not None:
            unplaced.append(f"{result.tool}:\n{_truncated_output(result.unplaced)}")
        for item in result.located:
            rendered = _render_finding(result, item)
            lines = changed.get(item.path, frozenset()) if changed is not None else frozenset()
            if changed is not None and findings.is_near(item.line, lines, NEAR_CHANGE_RADIUS):
                near.append(rendered)
            else:
                distant.append(rendered)
    return GateReport(
        near=tuple(near),
        distant=tuple(distant),
        unplaced=tuple(unplaced),
        advisories=tuple(advisories),
        lines_known=changed is not None,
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
            f"further than {NEAR_CHANGE_RADIUS} lines from the lines this session changed"
            if report.lines_known
            else "in these files; Git could not say which lines this session changed"
        )
        sections.append(
            f"Findings {where} (not blocking). They are outside your task: list them in "
            "your report as candidates for a separate defect report.\n" + _bullets(report.distant),
        )
    if report.unplaced:
        sections.append(
            "Checker output that names no line in these files (not blocking):\n\n"
            + "\n\n".join(report.unplaced),
        )
    if report.advisories:
        sections.append(
            "Some quality checks did not complete; list them in your report:\n"
            + "\n".join(f"- {item}" for item in report.advisories),
        )
    return sections


def render_block_reason(report: GateReport, attempt: int) -> str:
    head = (
        f"[stop-quality] The project's checks report {len(report.near)} finding(s) within "
        f"{NEAR_CHANGE_RADIUS} lines of lines this session changed. Fix them before you end "
        f"the turn (block {attempt} of at most {STOP_BLOCK_LIMIT} for this change; after "
        "that the turn ends with them listed as unresolved).\n" + _bullets(report.near)
    )
    return "\n\n".join([head, *_secondary_sections(report)])


def render_unresolved_message(report: GateReport) -> str:
    head = (
        f"[stop-quality] The stop gate has blocked {STOP_BLOCK_LIMIT} times for this change "
        f"and now lets the turn end. These findings within {NEAR_CHANGE_RADIUS} lines of "
        "lines this session changed are unresolved; list them in your report as "
        "unresolved:\n" + _bullets(report.near)
    )
    return "\n\n".join([head, *_secondary_sections(report)])


def render_advisory_message(report: GateReport) -> str:
    head = (
        f"[stop-quality] No checker finding lies within {NEAR_CHANGE_RADIUS} lines of the "
        "lines this session changed."
        if report.lines_known
        else "[stop-quality] Quality checks on the files this session edited reported:"
    )
    return "\n\n".join([head, *_secondary_sections(report)])


@dataclass(frozen=True)
class Block:
    reason: str


@dataclass(frozen=True)
class Context:
    message: str


def _hook_cwd(data: dict[str, object]) -> Path:
    cwd = data.get("cwd")
    return Path(cwd) if isinstance(cwd, str) and cwd else Path.cwd()


def _claim_block(state: session_state.SessionState, fingerprint: str) -> int | None:
    change_key = CHANGE_BLOCKS_PREFIX + fingerprint
    change_blocks = state.counter(change_key)
    chain_blocks = state.counter(CHAIN_BLOCKS_COUNTER)
    if change_blocks >= STOP_BLOCK_LIMIT or chain_blocks >= STOP_BLOCK_LIMIT:
        return None
    state.set_counter(change_key, change_blocks + 1)
    state.set_counter(CHAIN_BLOCKS_COUNTER, chain_blocks + 1)
    return max(change_blocks, chain_blocks) + 1


# A block makes Claude continue the turn and fire Stop again with
# stop_hook_active set; the chain counter caps consecutive blocks within one
# turn even when every attempt edits the files and so changes the fingerprint.
def evaluate_stop(
    state: session_state.SessionState,
    cwd: Path,
    *,
    continuing: bool,
) -> Block | Context | None:
    if not continuing and state.counter(CHAIN_BLOCKS_COUNTER) != 0:
        state.set_counter(CHAIN_BLOCKS_COUNTER, 0)
    changes = collect_session_changes(state, cwd)
    if not changes.files:
        return None
    seen = state.seen_keys()
    if change_fingerprint(changes) in seen:
        return None

    pipeline = format_changes(changes)
    results = lint_changes(changes, pipeline)
    changed = changed_lines(changes, pipeline) if any(result.located for result in results) else {}
    report = classify(results, changed, pipeline.advisories)
    fingerprint = change_fingerprint(changes)

    if report.near:
        attempt = _claim_block(state, fingerprint)
        if attempt is not None:
            return Block(render_block_reason(report, attempt))
        message = render_unresolved_message(report)
    elif report.empty:
        state.mark_seen([fingerprint])
        return None
    else:
        message = render_advisory_message(report)

    if not report.advisories:
        state.mark_seen([fingerprint])
    report_key = "stop-report:" + hashlib.sha256(message.encode("utf-8")).hexdigest()
    if report_key in seen:
        return None
    state.mark_seen([report_key])
    return Context(message)


def main() -> int:
    env.setup()
    data = hooks.read_hook_input()
    if not data:
        return hooks.ALLOW
    state = session_state.SessionState.from_hook_input(data)
    if state is None:
        return hooks.ALLOW
    outcome = evaluate_stop(state, _hook_cwd(data), continuing=data.get("stop_hook_active") is True)
    match outcome:
        case Block(reason=reason):
            hooks.write_stop_block(reason)
        case Context(message=message):
            hooks.write_additional_context(message)
        case None:
            pass
    return hooks.ALLOW


if __name__ == "__main__":
    sys.exit(main())
