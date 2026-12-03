from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import stop_quality
from _agy_lib import findings
from _agy_lib.proc import CmdResult


def _ok(stdout: str = "") -> CmdResult:
    return CmdResult(stdout=stdout, stderr="", returncode=0, timed_out=False)


def _fail(stdout: str = "") -> CmdResult:
    return CmdResult(stdout=stdout, stderr="", returncode=1, timed_out=False)


def _located(root: Path, path: Path, *lines: int, tool: str = "ruff") -> stop_quality.CheckResult:
    return stop_quality.CheckResult(
        tool=tool,
        root=root.resolve(),
        located=tuple(
            findings.Finding(path=path.resolve(), line=line, message=f"F401 unused {line}")
            for line in lines
        ),
        unplaced=None,
    )


def _unplaced(root: Path, output: str, tool: str = "pyrefly") -> stop_quality.CheckResult:
    return stop_quality.CheckResult(tool=tool, root=root.resolve(), located=(), unplaced=output)


def _unified_diff(name: str, *hunks: str) -> str:
    header = (
        f"diff --git a/{name} b/{name}\nindex 1111111..2222222 100644\n--- a/{name}\n+++ b/{name}\n"
    )
    return header + "".join(hunks)


def _as_block(outcome: stop_quality.Block | stop_quality.Context | None) -> stop_quality.Block:
    assert isinstance(outcome, stop_quality.Block)
    return outcome


def _as_context(outcome: stop_quality.Block | stop_quality.Context | None) -> stop_quality.Context:
    assert isinstance(outcome, stop_quality.Context)
    return outcome


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.fixture(autouse=True)
def gate_dir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    directory = tmp_path.resolve() / "gate-state"
    directory.mkdir()
    monkeypatch.setattr(stop_quality.tempfile, "gettempdir", lambda: str(directory))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")
    return directory


def _init(tmp_path: Path, name: str = "repo") -> Path:
    repo = tmp_path.resolve() / name
    repo.mkdir()
    _git(repo, "init", "-q")
    return repo


def _commit_all(repo: Path) -> None:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "init")


def _hundred_lines(repo: Path, name: str = "m.py") -> Path:
    target = repo / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("".join(f"v{n} = {n}\n" for n in range(1, 101)), encoding="utf-8")
    return target


def _change_line_50(target: Path) -> None:
    lines = target.read_text(encoding="utf-8").splitlines(keepends=True)
    lines[49] = "v50 = 'changed'\n"
    target.write_text("".join(lines), encoding="utf-8")


def _committed_change(tmp_path: Path) -> tuple[Path, Path]:
    repo = _init(tmp_path)
    target = _hundred_lines(repo)
    _commit_all(repo)
    _change_line_50(target)
    return repo, target


@dataclass
class GateProbe:
    results: list[stop_quality.CheckResult]
    changed: dict[Path, frozenset[int] | None] | None = None
    advisories: list[str] = field(default_factory=list)
    lint_inputs: list[stop_quality.ChangeSet] = field(default_factory=list)
    diff_runs: int = 0

    @property
    def lint_runs(self) -> int:
        return len(self.lint_inputs)


def _install_gate(
    monkeypatch: pytest.MonkeyPatch,
    probe: GateProbe,
    *,
    stub_diff: bool = False,
) -> GateProbe:
    def fmt(
        _changes: stop_quality.ChangeSet,
        pipeline: stop_quality.QualityPipeline,
    ) -> stop_quality.QualityPipeline:
        pipeline.advisories.extend(probe.advisories)
        return pipeline

    def lint(
        changes: stop_quality.ChangeSet,
        _pipeline: stop_quality.QualityPipeline,
    ) -> list[stop_quality.CheckResult]:
        probe.lint_inputs.append(changes)
        return list(probe.results)

    def diff(
        _changes: stop_quality.ChangeSet,
        _pipeline: stop_quality.QualityPipeline,
    ) -> dict[Path, frozenset[int] | None] | None:
        probe.diff_runs += 1
        return probe.changed

    monkeypatch.setattr(stop_quality, "format_changes", fmt)
    monkeypatch.setattr(stop_quality, "lint_changes", lint)
    if stub_diff:
        monkeypatch.setattr(stop_quality, "changed_lines", diff)
    return probe


class TestCollectGitChanges:
    def test_modified_and_untracked_files_are_collected_and_untracked_ones_are_marked(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        tracked = _hundred_lines(repo, "tracked.py")
        _hundred_lines(repo, "unchanged.py")
        _commit_all(repo)
        _change_line_50(tracked)
        fresh = _hundred_lines(repo, "fresh.py")

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert changes.root == repo
        assert changes.files == (fresh, tracked)
        assert changes.untracked == frozenset({fresh})

    def test_ignored_and_unchanged_files_are_not_collected(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        (repo / ".gitignore").write_text("*.log\n", encoding="utf-8")
        (repo / "kept.py").write_text("x = 1\n", encoding="utf-8")
        _commit_all(repo)
        (repo / "noise.log").write_text("x\n", encoding="utf-8")

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert changes.files == ()

    def test_staged_new_file_is_collected_but_is_not_untracked(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        staged = _hundred_lines(repo, "staged.py")
        _git(repo, "add", "staged.py")

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert changes.files == (staged,)
        assert changes.untracked == frozenset()

    def test_deleted_file_is_not_collected(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        gone = _hundred_lines(repo, "gone.py")
        _commit_all(repo)
        gone.unlink()

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert changes.files == ()

    def test_renamed_file_is_collected_under_its_new_name(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        _hundred_lines(repo, "old.py")
        _commit_all(repo)
        _git(repo, "mv", "old.py", "new.py")

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert changes.files == (repo / "new.py",)

    def test_symlink_is_not_collected(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        real = _hundred_lines(repo, "real.py")
        _commit_all(repo)
        (repo / "link.py").symlink_to(real)

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert changes.files == ()

    def test_names_with_spaces_and_non_ascii_characters_survive(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        spaced = _hundred_lines(repo, "my dir/a b.py")
        accented = _hundred_lines(repo, "café.py")

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert set(changes.files) == {spaced, accented}

    def test_files_are_listed_in_sorted_order(self, tmp_path: Path) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        for name in ("c.py", "a.py", "b.py"):
            _hundred_lines(repo, name)

        changes = stop_quality.collect_git_changes(repo)

        assert changes is not None
        assert [path.name for path in changes.files] == ["a.py", "b.py", "c.py"]

    def test_root_is_the_repository_root_when_started_in_a_subdirectory(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        fresh = _hundred_lines(repo, "pkg/fresh.py")

        changes = stop_quality.collect_git_changes(repo / "pkg")

        assert changes is not None
        assert changes.root == repo
        assert changes.files == (fresh,)

    def test_directory_outside_a_repository_has_no_changes_to_collect(
        self,
        tmp_path: Path,
    ) -> None:
        plain = tmp_path.resolve() / "plain"
        plain.mkdir()

        assert stop_quality.collect_git_changes(plain) is None

    def test_timed_out_discovery_is_an_advisory_not_a_crash(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        timed_out = CmdResult(stdout="", stderr="", returncode=-1, timed_out=True)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: timed_out)
        pipeline = stop_quality.QualityPipeline.start()

        assert stop_quality.collect_git_changes(tmp_path, pipeline) is None
        assert pipeline.advisories == ["Git repository discovery: timed out after 10s"]


class TestParseChangedLines:
    @pytest.mark.parametrize(
        ("header", "expected"),
        [
            pytest.param("@@ -3 +3 @@", {3}, id="one-line-replaced"),
            pytest.param("@@ -3,0 +4,2 @@", {4, 5}, id="two-lines-added"),
            pytest.param("@@ -1,0 +1,3 @@", {1, 2, 3}, id="three-lines-added-at-the-top"),
            pytest.param("@@ -5,2 +4,0 @@", {4}, id="lines-deleted-marks-the-line-now-in-place"),
            pytest.param("@@ -1,2 +0,0 @@", {1}, id="lines-deleted-at-the-top-clamp-to-one"),
            pytest.param("@@ -7 +7,1 @@", {7}, id="explicit-count-of-one"),
            pytest.param("@@ -20,3 +20,3 @@ def f():", {20, 21, 22}, id="heading-after-the-header"),
        ],
    )
    def test_hunk_header_gives_the_new_side_lines(
        self,
        tmp_path: Path,
        header: str,
        expected: set[int],
    ) -> None:
        root = tmp_path.resolve()

        parsed = stop_quality.parse_changed_lines(_unified_diff("a.py", f"{header}\n+x\n"), root)

        assert parsed == {(root / "a.py"): frozenset(expected)}

    def test_hunks_and_files_are_kept_apart(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        diff = _unified_diff(
            "a.py",
            "@@ -3 +3 @@\n-old\n+new\n",
            "@@ -10,0 +11,2 @@\n+x\n+y\n",
        ) + _unified_diff("pkg/b.py", "@@ -1,2 +1,3 @@\n+a\n")

        parsed = stop_quality.parse_changed_lines(diff, root)

        assert parsed == {
            root / "a.py": frozenset({3, 11, 12}),
            root / "pkg" / "b.py": frozenset({1, 2, 3}),
        }

    def test_deleted_file_has_no_changed_lines_and_does_not_leak_into_its_neighbours(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        deleted = (
            "diff --git a/gone.py b/gone.py\ndeleted file mode 100644\nindex 111..000\n"
            "--- a/gone.py\n+++ /dev/null\n@@ -1,3 +0,0 @@\n-a\n-b\n-c\n"
        )
        diff = _unified_diff("a.py", "@@ -2 +2 @@\n-o\n+n\n") + deleted

        assert stop_quality.parse_changed_lines(diff, root) == {root / "a.py": frozenset({2})}

    def test_added_line_that_looks_like_a_file_header_is_not_a_file_header(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        diff = _unified_diff(
            "a.py",
            "@@ -1 +1,2 @@\n-old\n+new\n+++ b/elsewhere.py\n",
        ) + _unified_diff("c.py", "@@ -4 +4 @@\n-x\n+y\n")

        parsed = stop_quality.parse_changed_lines(diff, root)

        assert parsed == {root / "a.py": frozenset({1, 2}), root / "c.py": frozenset({4})}

    def test_file_without_hunks_is_still_listed_with_no_lines(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        mode_only = (
            "diff --git a/run.sh b/run.sh\nold mode 100644\nnew mode 100755\n"
            "--- a/run.sh\n+++ b/run.sh\n"
        )

        assert stop_quality.parse_changed_lines(mode_only, root) == {root / "run.sh": frozenset()}

    def test_empty_diff_has_no_files(self, tmp_path: Path) -> None:
        assert stop_quality.parse_changed_lines("", tmp_path) == {}

    def test_path_with_spaces_is_found_although_git_ends_its_header_with_a_tab(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        diff = (
            "diff --git a/my dir/a b.py b/my dir/a b.py\nindex 111..222 100644\n"
            "--- a/my dir/a b.py\t\n+++ b/my dir/a b.py\t\n@@ -2,0 +3 @@\n+c\n"
        )

        assert stop_quality.parse_changed_lines(diff, root) == {
            root / "my dir" / "a b.py": frozenset({3}),
        }

    def test_a_spaced_path_followed_by_a_plain_one_keeps_both_entries(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        spaced = (
            "diff --git a/my dir/a b.py b/my dir/a b.py\nindex 111..222 100644\n"
            "--- a/my dir/a b.py\t\n+++ b/my dir/a b.py\t\n@@ -1 +1 @@\n-x\n+\ty\t\n"
        )
        diff = spaced + _unified_diff("plain.py", "@@ -4,0 +5,2 @@\n+a\n+b\n")

        assert stop_quality.parse_changed_lines(diff, root) == {
            root / "my dir" / "a b.py": frozenset({1}),
            root / "plain.py": frozenset({5, 6}),
        }

    def test_a_spaced_path_yields_exactly_one_entry_and_no_tab_named_sibling(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        diff = (
            "diff --git a/a b.py b/a b.py\nindex 111..222 100644\n"
            "--- a/a b.py\t\n+++ b/a b.py\t\n@@ -2 +2 @@\n-x\n+y\n"
        )

        parsed = stop_quality.parse_changed_lines(diff, root)

        assert list(parsed) == [root / "a b.py"]
        assert all("\t" not in path.name for path in parsed)


class TestChangedLines:
    def test_untracked_files_are_changed_throughout_and_need_no_diff(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        fresh = root / "fresh.py"

        def must_not_run(*_args: list[str], **_kwargs: Path) -> CmdResult:
            message = "no git command is needed for untracked files"
            raise AssertionError(message)

        monkeypatch.setattr(stop_quality.proc, "run_cmd", must_not_run)
        changes = stop_quality.ChangeSet(root=root, files=(fresh,), untracked=frozenset({fresh}))

        result = stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        assert result == {fresh: None}

    def test_untracked_files_are_keyed_by_their_resolved_path(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        unresolved = root / "pkg" / ".." / "fresh.py"
        changes = stop_quality.ChangeSet(
            root=root,
            files=(unresolved,),
            untracked=frozenset({unresolved}),
        )

        result = stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        assert result == {root / "fresh.py": None}

    def test_untracked_files_never_reach_the_git_diff(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        fresh = _hundred_lines(repo, "fresh.py")
        seen: list[list[str]] = []
        real_run = stop_quality.proc.run_cmd

        def run(command: list[str], *, cwd: Path | None = None, timeout: int = 30) -> CmdResult:
            seen.append(command)
            return real_run(command, cwd=cwd, timeout=timeout)

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        changes = stop_quality.ChangeSet(
            root=repo,
            files=(fresh, target),
            untracked=frozenset({fresh}),
        )

        stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        (command,) = seen
        assert command[command.index("--") + 1 :] == [str(target)]

    def test_tracked_file_gets_the_lines_of_its_hunks(self, tmp_path: Path) -> None:
        repo, target = _committed_change(tmp_path)
        changes = stop_quality.ChangeSet(root=repo, files=(target,))

        result = stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        assert result == {target: frozenset({50})}

    def test_tracked_file_the_diff_does_not_mention_has_no_changed_lines(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        target = _hundred_lines(repo)
        _commit_all(repo)
        changes = stop_quality.ChangeSet(root=repo, files=(target,))

        result = stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        assert result == {target: frozenset()}

    def test_tracked_and_untracked_files_are_told_apart(self, tmp_path: Path) -> None:
        repo, target = _committed_change(tmp_path)
        fresh = _hundred_lines(repo, "fresh.py")
        changes = stop_quality.ChangeSet(
            root=repo,
            files=(fresh, target),
            untracked=frozenset({fresh}),
        )

        result = stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        assert result == {fresh: None, target: frozenset({50})}

    def test_failed_diff_means_git_cannot_say_even_for_untracked_files(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        fresh = _hundred_lines(repo, "fresh.py")
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail())
        changes = stop_quality.ChangeSet(
            root=repo,
            files=(fresh, target),
            untracked=frozenset({fresh}),
        )

        result = stop_quality.changed_lines(changes, stop_quality.QualityPipeline.start())

        assert result is None

    def test_diff_is_taken_against_head_with_no_context_lines(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        target = root / "a.py"
        seen: list[list[str]] = []
        seen_cwds: list[Path | None] = []

        def run(command: list[str], *, cwd: Path | None = None, timeout: int = 30) -> CmdResult:
            seen.append(command)
            seen_cwds.append(cwd)
            assert timeout == 10
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)

        stop_quality.changed_lines(
            stop_quality.ChangeSet(root=root, files=(target,)),
            stop_quality.QualityPipeline.start(),
        )

        (command,) = seen
        assert {"-U0", "--no-ext-diff", "--no-renames", "HEAD"} <= set(command)
        assert command[command.index("--") + 1 :] == [str(target)]
        assert seen_cwds == [root]

    def test_exhausted_pipeline_deadline_means_git_cannot_say(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        pipeline = stop_quality.QualityPipeline.start(timeout=50, clock=iter([0.0, 100.0]).__next__)

        result = stop_quality.changed_lines(
            stop_quality.ChangeSet(root=root, files=(root / "a.py",)),
            pipeline,
        )

        assert result is None
        assert pipeline.advisories == [
            "git diff: skipped because the pipeline deadline was exhausted",
        ]


class TestClassify:
    def test_finding_25_lines_from_a_changed_line_is_near_and_26_is_distant(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        target = root / "m.py"

        report = stop_quality.classify(
            [_located(root, target, 74, 75, 125, 126)],
            {target: frozenset({100})},
            [],
        )

        assert report.near == ("ruff: m.py:75: F401 unused 75", "ruff: m.py:125: F401 unused 125")
        assert report.distant == (
            "ruff: m.py:74: F401 unused 74",
            "ruff: m.py:126: F401 unused 126",
        )
        assert report.lines_known

    def test_distance_is_measured_to_the_nearest_of_several_hunks(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        target = root / "m.py"

        report = stop_quality.classify(
            [_located(root, target, 35, 36, 85, 86, 200)],
            {target: frozenset({10, 60})},
            [],
        )

        assert [item.split(":")[2] for item in report.near] == ["35", "36", "85"]
        assert [item.split(":")[2] for item in report.distant] == ["86", "200"]

    def test_untracked_file_findings_get_their_own_section_and_never_block(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        target = root / "new.py"

        report = stop_quality.classify([_located(root, target, 1, 5000)], {target: None}, [])

        assert report.near == ()
        assert report.distant == ()
        assert report.untracked == (
            "ruff: new.py:1: F401 unused 1",
            "ruff: new.py:5000: F401 unused 5000",
        )
        assert report.lines_known
        assert not report.empty

    def test_untracked_findings_are_kept_apart_from_tracked_ones_in_the_same_run(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        tracked = root / "m.py"
        fresh = root / "new.py"

        report = stop_quality.classify(
            [_located(root, tracked, 50, 90), _located(root, fresh, 3, tool="pyrefly")],
            {tracked: frozenset({50}), fresh: None},
            [],
        )

        assert report.near == ("ruff: m.py:50: F401 unused 50",)
        assert report.distant == ("ruff: m.py:90: F401 unused 90",)
        assert report.untracked == ("pyrefly: new.py:3: F401 unused 3",)

    def test_untracked_findings_alone_make_the_report_non_empty(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        fresh = root / "new.py"

        report = stop_quality.classify([_located(root, fresh, 1)], {fresh: None}, [])

        assert (report.near, report.distant, report.unplaced, report.advisories) == ((), (), (), ())
        assert not report.empty

    def test_untracked_file_and_tracked_file_without_hunks_are_told_apart(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        fresh = root / "new.py"
        tracked = root / "m.py"

        report = stop_quality.classify(
            [_located(root, fresh, 1), _located(root, tracked, 1)],
            {fresh: None, tracked: frozenset()},
            [],
        )

        assert report.untracked == ("ruff: new.py:1: F401 unused 1",)
        assert report.distant == ("ruff: m.py:1: F401 unused 1",)

    def test_untracked_finding_is_distant_when_git_could_not_tell(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        fresh = root / "new.py"

        report = stop_quality.classify([_located(root, fresh, 1)], None, [])

        assert report.untracked == ()
        assert len(report.distant) == 1
        assert not report.lines_known

    def test_tracked_file_without_hunks_never_blocks(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        target = root / "m.py"

        report = stop_quality.classify([_located(root, target, 1)], {target: frozenset()}, [])

        assert report.near == ()
        assert len(report.distant) == 1
        assert report.lines_known

    def test_file_missing_from_the_changed_lines_never_blocks(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()

        report = stop_quality.classify(
            [_located(root, root / "m.py", 1)],
            {root / "other.py": frozenset({1})},
            [],
        )

        assert report.near == ()
        assert len(report.distant) == 1

    def test_unknown_changed_lines_never_block(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()

        report = stop_quality.classify([_located(root, root / "m.py", 1)], None, [])

        assert report.near == ()
        assert len(report.distant) == 1
        assert not report.lines_known

    def test_checker_output_without_a_line_is_unplaced_and_never_near(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()

        report = stop_quality.classify(
            [_unplaced(root, "config is broken", tool="pyrefly")],
            {root / "m.py": None},
            [],
        )

        assert report.near == ()
        assert report.distant == ()
        assert report.unplaced == ("pyrefly:\nconfig is broken",)
        assert not report.empty

    def test_report_is_empty_only_without_findings_unplaced_output_and_advisories(self) -> None:
        assert stop_quality.classify([], {}, []).empty
        assert not stop_quality.classify([], {}, ["x: timed out after 30s"]).empty


class TestRendering:
    @staticmethod
    def _report(
        root: Path,
        *,
        near: tuple[int, ...] = (),
        distant: tuple[int, ...] = (),
        unplaced: str | None = None,
        advisories: tuple[str, ...] = (),
        changed_line: int = 1,
    ) -> stop_quality.GateReport:
        target = root / "m.py"
        results = [_located(root, target, *near, *distant)] if near or distant else []
        if unplaced is not None:
            results.append(_unplaced(root, unplaced))
        changed: dict[Path, frozenset[int] | None] = {target: frozenset({changed_line})}
        return stop_quality.classify(results, changed, list(advisories))

    def test_block_reason_lists_the_blocking_findings_and_the_attempt(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._report(tmp_path.resolve(), near=(1, 2))

        reason = stop_quality.render_block_reason(report, 2)

        assert reason.startswith("[stop-quality] Quality checks report 2 finding(s) within 25")
        assert "(block 2 of at most 3 for this change;" in reason
        assert "- ruff: m.py:1: F401 unused 1\n- ruff: m.py:2: F401 unused 2" in reason

    def test_block_reason_adds_distant_unplaced_and_incomplete_sections_after_the_blocking_ones(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._report(
            tmp_path.resolve(),
            near=(1,),
            distant=(90,),
            unplaced="config is broken",
            advisories=("ruff (x): timed out after 30s",),
        )

        reason = stop_quality.render_block_reason(report, 1)

        near_at = reason.index("m.py:1:")
        distant_at = reason.index("further than 25 lines from the changed lines")
        unplaced_at = reason.index("Checker output that names no line")
        advisory_at = reason.index("Quality checks were incomplete")
        assert near_at < distant_at < unplaced_at < advisory_at
        assert "(not blocking)" in reason
        assert "candidates for a separate defect report" in reason
        assert "- ruff: m.py:90: F401 unused 90" in reason
        assert "config is broken" in reason
        assert "- ruff (x): timed out after 30s" in reason

    def test_blocking_list_is_capped_at_forty_findings(self, tmp_path: Path) -> None:
        report = self._report(tmp_path.resolve(), near=tuple(range(1, 46)), changed_line=25)

        reason = stop_quality.render_block_reason(report, 1)

        assert reason.count("\n- ruff: m.py:") == 40
        assert "- ruff: m.py:40:" in reason
        assert "- ruff: m.py:41:" not in reason
        assert reason.endswith("- ... and 5 more")

    def test_forty_findings_are_listed_in_full(self, tmp_path: Path) -> None:
        report = self._report(tmp_path.resolve(), near=tuple(range(1, 41)), changed_line=20)

        reason = stop_quality.render_block_reason(report, 1)

        assert reason.count("\n- ruff: m.py:") == 40
        assert "more" not in reason.splitlines()[-1]

    def test_distant_list_is_capped_at_forty_findings(self, tmp_path: Path) -> None:
        report = self._report(tmp_path.resolve(), distant=tuple(range(100, 150)))

        message = stop_quality.render_advisory_message(report)

        assert message.count("\n- ruff: m.py:") == 40
        assert "- ... and 10 more" in message

    @staticmethod
    def _untracked_report(
        root: Path,
        *,
        near: tuple[int, ...] = (),
        untracked: tuple[int, ...] = (),
        distant: tuple[int, ...] = (),
        unplaced: str | None = None,
    ) -> stop_quality.GateReport:
        tracked = root / "m.py"
        fresh = root / "new.py"
        results = [_located(root, tracked, *near, *distant)] if near or distant else []
        if untracked:
            results.append(_located(root, fresh, *untracked))
        if unplaced is not None:
            results.append(_unplaced(root, unplaced))
        changed: dict[Path, frozenset[int] | None] = {tracked: frozenset({1}), fresh: None}
        return stop_quality.classify(results, changed, [])

    def test_untracked_section_names_the_reason_and_says_not_blocking(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._untracked_report(tmp_path.resolve(), untracked=(4,))

        message = stop_quality.render_advisory_message(report)

        assert message.startswith(
            "[stop-quality] No finding lies within 25 lines of changed lines."
        )
        assert "Findings in files Git does not track" in message
        assert "(not blocking)" in message
        assert "- ruff: new.py:4: F401 unused 4" in message

    def test_untracked_section_comes_after_the_distant_one_and_before_the_unplaced_one(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._untracked_report(
            tmp_path.resolve(),
            near=(1,),
            distant=(90,),
            untracked=(4,),
            unplaced="config is broken",
        )

        reason = stop_quality.render_block_reason(report, 1)

        near_at = reason.index("m.py:1:")
        distant_at = reason.index("further than 25 lines from the changed lines")
        untracked_at = reason.index("Findings in files Git does not track")
        unplaced_at = reason.index("Checker output that names no line")
        assert near_at < distant_at < untracked_at < unplaced_at

    def test_untracked_findings_are_not_counted_among_the_blocking_ones(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._untracked_report(tmp_path.resolve(), near=(1,), untracked=(4, 5, 6))

        reason = stop_quality.render_block_reason(report, 1)

        assert "report 1 finding(s) within 25" in reason
        head = reason.split("\n\n", maxsplit=1)[0]
        assert "new.py" not in head

    def test_unresolved_message_carries_the_untracked_section_too(self, tmp_path: Path) -> None:
        report = self._untracked_report(tmp_path.resolve(), near=(1,), untracked=(4,))

        message = stop_quality.render_unresolved_message(report)

        assert "- ruff: new.py:4: F401 unused 4" in message
        assert "Findings in files Git does not track" in message

    def test_untracked_list_is_capped_at_forty_findings(self, tmp_path: Path) -> None:
        report = self._untracked_report(tmp_path.resolve(), untracked=tuple(range(1, 51)))

        message = stop_quality.render_advisory_message(report)

        assert message.count("\n- ruff: new.py:") == 40
        assert "- ... and 10 more" in message

    def test_message_without_untracked_findings_has_no_untracked_section(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._untracked_report(tmp_path.resolve(), distant=(90,))

        message = stop_quality.render_advisory_message(report)

        assert "Git does not track" not in message

    def test_unplaced_output_is_capped_at_twenty_lines(self, tmp_path: Path) -> None:
        output = "\n".join(f"line {n}" for n in range(1, 31))
        report = self._report(tmp_path.resolve(), unplaced=output)

        message = stop_quality.render_advisory_message(report)

        assert "line 20" in message
        assert "line 21" not in message
        assert "... and 10 more line(s)" in message

    def test_unplaced_output_of_twenty_lines_is_shown_whole(self, tmp_path: Path) -> None:
        output = "\n".join(f"line {n}" for n in range(1, 21))
        report = self._report(tmp_path.resolve(), unplaced=output)

        message = stop_quality.render_advisory_message(report)

        assert "line 20" in message
        assert "more line(s)" not in message

    def test_unresolved_message_says_the_gate_gave_up_and_lists_the_findings(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._report(tmp_path.resolve(), near=(1,), distant=(90,))

        message = stop_quality.render_unresolved_message(report)

        assert "has blocked 3 times for this change" in message
        assert "unresolved" in message
        assert "- ruff: m.py:1: F401 unused 1" in message
        assert "- ruff: m.py:90: F401 unused 90" in message

    def test_advisory_says_no_finding_is_near_when_the_changed_lines_are_known(
        self,
        tmp_path: Path,
    ) -> None:
        report = self._report(tmp_path.resolve(), distant=(90,))

        message = stop_quality.render_advisory_message(report)

        assert message.startswith(
            "[stop-quality] No finding lies within 25 lines of changed lines.",
        )

    def test_advisory_says_changed_lines_are_unknown_when_git_could_not_tell(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        report = stop_quality.classify([_located(root, root / "m.py", 1)], None, [])

        message = stop_quality.render_advisory_message(report)

        assert message.startswith("[stop-quality] Quality checks reported:")
        assert "Git could not say which lines changed" in message
        assert "further than 25 lines" not in message
        assert "(not blocking)" in message


class TestGateState:
    def test_state_lives_in_the_temp_directory_under_the_session_id(
        self,
        gate_dir: Path,
        tmp_path: Path,
    ) -> None:
        path = stop_quality.gate_state_path("sess-1", tmp_path)

        assert path == gate_dir / "agy-stop-quality-sess-1.json"

    @pytest.mark.parametrize("session_id", [None, "", "../escape", "a/b", ".hidden", "x" * 129])
    def test_unusable_session_id_falls_back_to_a_hash_of_the_repository_root(
        self,
        gate_dir: Path,
        tmp_path: Path,
        session_id: str | None,
    ) -> None:
        path = stop_quality.gate_state_path(session_id, tmp_path)

        assert path.parent == gate_dir
        assert path.name.startswith("agy-stop-quality-")
        assert path.name.endswith(".json")
        assert len(path.stem.removeprefix("agy-stop-quality-")) == 16

    def test_fallback_name_is_stable_per_root_and_differs_between_roots(
        self,
        tmp_path: Path,
    ) -> None:
        first = stop_quality.gate_state_path(None, tmp_path / "a")
        again = stop_quality.gate_state_path(None, tmp_path / "a")
        other = stop_quality.gate_state_path(None, tmp_path / "b")

        assert first == again
        assert first != other

    def test_missing_state_file_reads_as_a_fresh_gate(self, tmp_path: Path) -> None:
        state = stop_quality.load_gate_state(tmp_path / "absent.json")

        assert (state.chain, state.changes) == (0, {})

    @pytest.mark.parametrize("content", ["{not json", "", "[1, 2]", "3", "null"])
    def test_unreadable_state_file_reads_as_a_fresh_gate(
        self,
        tmp_path: Path,
        content: str,
    ) -> None:
        path = tmp_path / "state.json"
        path.write_text(content, encoding="utf-8")

        state = stop_quality.load_gate_state(path)

        assert (state.chain, state.changes) == (0, {})

    def test_values_of_the_wrong_type_are_ignored(self, tmp_path: Path) -> None:
        path = tmp_path / "state.json"
        path.write_text(
            json.dumps({"chain": "2", "changes": {"a": 1, "b": "x", "c": 2.5}}),
            encoding="utf-8",
        )

        state = stop_quality.load_gate_state(path)

        assert (state.chain, state.changes) == (0, {"a": 1})

    def test_changes_that_are_not_an_object_are_ignored(self, tmp_path: Path) -> None:
        path = tmp_path / "state.json"
        path.write_text(json.dumps({"chain": 2, "changes": [1, 2]}), encoding="utf-8")

        state = stop_quality.load_gate_state(path)

        assert (state.chain, state.changes) == (2, {})

    def test_state_round_trips(self, tmp_path: Path) -> None:
        path = tmp_path / "state.json"
        stop_quality.save_gate_state(path, stop_quality.GateState(chain=2, changes={"fp": 3}))

        state = stop_quality.load_gate_state(path)

        assert (state.chain, state.changes) == (2, {"fp": 3})
        assert json.loads(path.read_text(encoding="utf-8")) == {"chain": 2, "changes": {"fp": 3}}

    def test_unwritable_state_location_is_survived(self, tmp_path: Path) -> None:
        blocker = tmp_path / "file"
        blocker.write_text("", encoding="utf-8")

        stop_quality.save_gate_state(
            blocker / "state.json",
            stop_quality.GateState(chain=1, changes={}),
        )

        assert blocker.read_text(encoding="utf-8") == ""


class TestClaimBlock:
    def test_first_claim_is_attempt_one_and_counts_against_both_limits(self) -> None:
        state = stop_quality.GateState(chain=0, changes={})

        assert stop_quality.claim_block(state, "fp") == 1
        assert (state.chain, state.changes) == (1, {"fp": 1})

    def test_attempt_follows_the_larger_of_the_two_counts(self) -> None:
        state = stop_quality.GateState(chain=2, changes={"fp": 1})

        assert stop_quality.claim_block(state, "fp") == 3

    def test_third_block_for_a_change_is_the_last(self) -> None:
        state = stop_quality.GateState(chain=0, changes={"fp": 3})

        assert stop_quality.claim_block(state, "fp") is None
        assert state.changes == {"fp": 3}

    def test_third_block_in_a_chain_is_the_last_even_for_a_new_change(self) -> None:
        state = stop_quality.GateState(chain=3, changes={})

        assert stop_quality.claim_block(state, "new") is None
        assert (state.chain, state.changes) == (3, {})

    def test_refused_claim_does_not_alter_the_counts(self) -> None:
        state = stop_quality.GateState(chain=0, changes={"fp": 3, "other": 1})

        stop_quality.claim_block(state, "fp")

        assert (state.chain, state.changes) == (0, {"fp": 3, "other": 1})


class TestEvaluateStop:
    @staticmethod
    def _gate(
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        *,
        found: tuple[int, ...] = (50,),
    ) -> tuple[Path, Path, GateProbe]:
        repo, target = _committed_change(tmp_path)
        results = [_located(repo, target, *found)] if found else []
        return repo, target, _install_gate(monkeypatch, GateProbe(results=results))

    @staticmethod
    def _stop(
        repo: Path,
        *,
        continuing: bool,
        session_id: str | None = "sess-1",
    ) -> stop_quality.Block | stop_quality.Context | None:
        return stop_quality.evaluate_stop(repo, session_id=session_id, continuing=continuing)

    @staticmethod
    def _rewrite(target: Path, version: int) -> None:
        _change_line_50(target)
        with target.open("a", encoding="utf-8") as handle:
            handle.write("pad = 0\n" * (version + 1))

    def test_finding_on_a_changed_line_blocks_with_the_first_attempt(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, probe = self._gate(monkeypatch, tmp_path)

        block = _as_block(self._stop(repo, continuing=False))

        assert "block 1 of at most 3" in block.reason
        assert "- ruff: m.py:50: F401 unused 50" in block.reason
        assert probe.lint_runs == 1

    def test_fourth_stop_on_the_same_unfixed_change_ends_the_turn_with_findings_unresolved(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)

        attempts = [_as_block(self._stop(repo, continuing=False)).reason for _ in range(3)]
        fourth = _as_context(self._stop(repo, continuing=False))

        for number, reason in enumerate(attempts, start=1):
            assert f"block {number} of at most 3" in reason
        assert "unresolved" in fourth.message
        assert "- ruff: m.py:50: F401 unused 50" in fourth.message

    def test_fourth_block_in_one_turn_is_refused_even_though_each_attempt_edits_the_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target, _probe = self._gate(monkeypatch, tmp_path)
        outcomes: list[stop_quality.Block | stop_quality.Context | None] = []

        for version in range(4):
            self._rewrite(target, version)
            outcomes.append(self._stop(repo, continuing=version > 0))

        reasons = [_as_block(outcome).reason for outcome in outcomes[:3]]
        assert "block 1 of at most 3" in reasons[0]
        assert "block 2 of at most 3" in reasons[1]
        assert "block 3 of at most 3" in reasons[2]
        assert "unresolved" in _as_context(outcomes[3]).message

    def test_new_turn_resets_the_chain_and_blocks_again(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target, _probe = self._gate(monkeypatch, tmp_path)
        for version in range(3):
            self._rewrite(target, version)
            _as_block(self._stop(repo, continuing=version > 0))
        self._rewrite(target, 3)
        assert isinstance(self._stop(repo, continuing=True), stop_quality.Context)

        self._rewrite(target, 4)
        block = _as_block(self._stop(repo, continuing=False))

        assert "block 1 of at most 3" in block.reason

    def test_continuing_turn_keeps_counting_where_the_chain_stood(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)
        stop_quality.save_gate_state(
            gate_dir / "agy-stop-quality-sess-1.json",
            stop_quality.GateState(chain=2, changes={}),
        )

        block = _as_block(self._stop(repo, continuing=True))

        assert "block 3 of at most 3" in block.reason

    def test_a_turn_that_is_not_a_continuation_forgets_the_chain(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)
        stop_quality.save_gate_state(
            gate_dir / "agy-stop-quality-sess-1.json",
            stop_quality.GateState(chain=3, changes={}),
        )

        block = _as_block(self._stop(repo, continuing=False))

        assert "block 1 of at most 3" in block.reason

    def test_a_new_turn_forgets_the_chain_but_not_the_per_change_count(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)
        _as_block(self._stop(repo, continuing=False))
        _as_block(self._stop(repo, continuing=False))

        block = _as_block(self._stop(repo, continuing=False))

        assert "block 3 of at most 3" in block.reason

    def test_per_change_count_does_not_carry_to_an_edited_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target, _probe = self._gate(monkeypatch, tmp_path)
        for _ in range(3):
            _as_block(self._stop(repo, continuing=False))
        self._rewrite(target, 1)

        block = _as_block(self._stop(repo, continuing=False))

        assert "block 1 of at most 3" in block.reason

    def test_counters_are_kept_per_session(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)
        for _ in range(3):
            _as_block(self._stop(repo, continuing=False))

        block = _as_block(self._stop(repo, continuing=False, session_id="sess-2"))

        assert "block 1 of at most 3" in block.reason

    def test_counters_are_written_to_the_session_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)

        _as_block(self._stop(repo, continuing=False))

        written = json.loads((gate_dir / "agy-stop-quality-sess-1.json").read_text("utf-8"))
        assert written["chain"] == 1
        assert list(written["changes"].values()) == [1]

    def test_without_a_session_id_the_counters_follow_the_repository(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)
        for _ in range(3):
            _as_block(self._stop(repo, continuing=False, session_id=None))

        fourth = self._stop(repo, continuing=False, session_id=None)

        assert "unresolved" in _as_context(fourth).message

    def test_corrupt_state_file_is_treated_as_a_fresh_gate(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path)
        (gate_dir / "agy-stop-quality-sess-1.json").write_text("{broken", encoding="utf-8")

        block = _as_block(self._stop(repo, continuing=True))

        assert "block 1 of at most 3" in block.reason

    @staticmethod
    def _repo_with_a_fresh_file(tmp_path: Path) -> tuple[Path, Path]:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        return repo, _hundred_lines(repo, "fresh.py")

    def test_finding_in_an_untracked_file_never_blocks_and_never_counts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, fresh = self._repo_with_a_fresh_file(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, fresh, 1, 100)]))

        context = _as_context(self._stop(repo, continuing=False))

        assert "Findings in files Git does not track" in context.message
        assert "- ruff: fresh.py:1: F401 unused 1" in context.message
        assert "- ruff: fresh.py:100: F401 unused 100" in context.message
        written = json.loads((gate_dir / "agy-stop-quality-sess-1.json").read_text("utf-8"))
        assert written == {"chain": 0, "changes": {}}

    def test_untracked_findings_ride_along_with_a_block_in_a_tracked_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        fresh = _hundred_lines(repo, "fresh.py")
        probe = GateProbe(results=[_located(repo, target, 50), _located(repo, fresh, 7)])
        _install_gate(monkeypatch, probe)

        block = _as_block(self._stop(repo, continuing=False))

        assert "report 1 finding(s) within 25" in block.reason
        assert "- ruff: fresh.py:7: F401 unused 7" in block.reason
        assert "Findings in files Git does not track" in block.reason

    def test_untracked_files_are_linted_and_marked_as_untracked(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, fresh = self._repo_with_a_fresh_file(tmp_path)
        probe = _install_gate(monkeypatch, GateProbe(results=[]))

        assert self._stop(repo, continuing=False) is None

        assert probe.lint_runs == 1
        assert probe.lint_inputs[0].files == (fresh,)
        assert probe.lint_inputs[0].untracked == frozenset({fresh})

    def test_a_staged_new_file_is_not_marked_as_untracked(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, fresh = self._repo_with_a_fresh_file(tmp_path)
        _git(repo, "add", "fresh.py")
        probe = _install_gate(monkeypatch, GateProbe(results=[]))

        self._stop(repo, continuing=False)

        assert probe.lint_inputs[0].files == (fresh,)
        assert probe.lint_inputs[0].untracked == frozenset()

    def test_untracked_only_change_set_runs_no_formatter_but_is_still_linted(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, fresh = self._repo_with_a_fresh_file(tmp_path)
        (repo / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        (repo / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        (repo / "package.json").write_text("{}\n", encoding="utf-8")
        for name in ("fresh.go", "fresh.ts"):
            (repo / name).write_text("", encoding="utf-8")
        real_run = stop_quality.proc.run_cmd
        commands: list[list[str]] = []

        def run(command: list[str], *, cwd: Path | None = None, timeout: int = 30) -> CmdResult:
            if command[0] != "git":
                commands.append(command)
                return _ok()
            return real_run(command, cwd=cwd, timeout=timeout)

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)

        outcome = self._stop(repo, continuing=False)

        assert outcome is None
        assert sorted(command[0] for command in commands) == ["golangci-lint", "ruff"]
        (ruff,) = (command for command in commands if command[0] == "ruff")
        assert ruff[:2] == ["ruff", "check"]
        assert "--fix" not in ruff
        assert ruff[-1] == str(fresh)

    def test_distant_finding_never_blocks_and_never_counts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, _target, _probe = self._gate(monkeypatch, tmp_path, found=(90,))

        context = _as_context(self._stop(repo, continuing=False))

        assert "(not blocking)" in context.message
        assert "- ruff: m.py:90: F401 unused 90" in context.message
        written = json.loads((gate_dir / "agy-stop-quality-sess-1.json").read_text("utf-8"))
        assert written == {"chain": 0, "changes": {}}

    def test_checker_output_without_a_line_never_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_unplaced(repo, "config is broken")]))

        context = _as_context(self._stop(repo, continuing=False))

        assert "names no line" in context.message
        assert "config is broken" in context.message

    def test_clean_change_is_silent_and_changed_lines_are_never_asked_for(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target = _committed_change(tmp_path)
        probe = _install_gate(monkeypatch, GateProbe(results=[]), stub_diff=True)

        assert self._stop(repo, continuing=False) is None
        assert probe.diff_runs == 0

    def test_incomplete_checks_are_reported_when_nothing_is_wrong(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, probe = self._gate(monkeypatch, tmp_path, found=())
        probe.advisories = ["ruff (x): timed out after 30s"]

        context = _as_context(self._stop(repo, continuing=False))

        assert "- ruff (x): timed out after 30s" in context.message

    def test_incomplete_checks_accompany_a_block(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target, probe = self._gate(monkeypatch, tmp_path)
        probe.advisories = ["ruff (x): timed out after 30s"]

        block = _as_block(self._stop(repo, continuing=False))

        assert "- ruff (x): timed out after 30s" in block.reason

    def test_no_changes_means_no_gate_and_no_state_file(
        self,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo = _init(tmp_path)
        (repo / "kept.py").write_text("x = 1\n", encoding="utf-8")
        _commit_all(repo)

        assert self._stop(repo, continuing=False) is None
        assert list(gate_dir.iterdir()) == []

    def test_directory_that_is_not_a_repository_is_silent(self, tmp_path: Path) -> None:
        plain = tmp_path.resolve() / "plain"
        plain.mkdir()

        assert self._stop(plain, continuing=False) is None

    def test_timed_out_git_discovery_is_reported_as_an_advisory(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        timed_out = CmdResult(stdout="", stderr="", returncode=-1, timed_out=True)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: timed_out)

        context = _as_context(self._stop(tmp_path, continuing=False))

        assert "Git repository discovery: timed out after 10s" in context.message
        assert "Quality checks reported:" in context.message


class TestGateWithGit:
    @staticmethod
    def _stop(
        monkeypatch: pytest.MonkeyPatch,
        repo: Path,
        target: Path,
        *found: int,
    ) -> stop_quality.Block | stop_quality.Context | None:
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, *found)]))
        return stop_quality.evaluate_stop(repo, session_id="sess-1", continuing=False)

    @pytest.mark.parametrize("line", [25, 50, 75])
    def test_finding_within_25_lines_of_the_changed_line_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        line: int,
    ) -> None:
        repo, target = _committed_change(tmp_path)

        block = _as_block(self._stop(monkeypatch, repo, target, line))

        assert f"m.py:{line}:" in block.reason

    @pytest.mark.parametrize("line", [24, 76, 100])
    def test_finding_further_than_25_lines_from_the_changed_line_does_not_block(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        line: int,
    ) -> None:
        repo, target = _committed_change(tmp_path)

        context = _as_context(self._stop(monkeypatch, repo, target, line))

        assert f"m.py:{line}:" in context.message
        assert "further than 25 lines from the changed lines" in context.message

    def test_near_and_distant_findings_are_split_between_the_sections(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)

        block = _as_block(self._stop(monkeypatch, repo, target, 75, 76))

        blocking, _, rest = block.reason.partition("further than 25 lines")
        assert "m.py:75:" in blocking
        assert "m.py:76:" not in blocking
        assert "m.py:76:" in rest

    def test_untracked_file_is_reported_without_blocking(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        target = _hundred_lines(repo, "fresh.py")

        context = _as_context(self._stop(monkeypatch, repo, target, 1, 100))

        assert "Findings in files Git does not track" in context.message
        assert "fresh.py:1:" in context.message
        assert "fresh.py:100:" in context.message
        assert "further than 25 lines" not in context.message

    def test_untracked_file_in_a_repository_with_a_tracked_change_does_not_block_on_its_own(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target = _committed_change(tmp_path)
        fresh = _hundred_lines(repo, "fresh.py")

        context = _as_context(self._stop(monkeypatch, repo, fresh, 50))

        assert "fresh.py:50:" in context.message

    def test_staged_new_file_counts_as_fully_changed(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        target = _hundred_lines(repo, "fresh.py")
        _git(repo, "add", "fresh.py")

        block = _as_block(self._stop(monkeypatch, repo, target, 100))

        assert "fresh.py:100:" in block.reason

    def test_file_with_only_a_mode_change_has_no_changed_lines_so_nothing_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        target = _hundred_lines(repo)
        _commit_all(repo)
        target.chmod(0o755)

        context = _as_context(self._stop(monkeypatch, repo, target, 1))

        assert "further than 25 lines" in context.message

    def test_staged_change_is_measured_against_head_like_an_unstaged_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _git(repo, "add", "m.py")

        block = _as_block(self._stop(monkeypatch, repo, target, 60))

        assert "m.py:60:" in block.reason

    def test_failed_git_diff_cannot_say_which_lines_changed_so_nothing_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        real_run = stop_quality.proc.run_cmd

        def run(command: list[str], *, cwd: Path | None = None, timeout: int = 30) -> CmdResult:
            if "-U0" in command:
                return _fail()
            return real_run(command, cwd=cwd, timeout=timeout)

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)

        context = _as_context(self._stop(monkeypatch, repo, target, 50))

        assert "Git could not say which lines changed" in context.message

    def test_path_with_spaces_is_measured_like_any_other(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        target = _hundred_lines(repo, "my dir/a b.py")
        _commit_all(repo)
        _change_line_50(target)

        block = _as_block(self._stop(monkeypatch, repo, target, 50))

        assert "my dir/a b.py:50:" in block.reason


class TestMain:
    @staticmethod
    def _run(
        monkeypatch: pytest.MonkeyPatch,
        payload: dict[str, str | bool | int | list[str] | None],
    ) -> str:
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
        stdout = io.StringIO()
        monkeypatch.setattr(sys, "stdout", stdout)
        assert stop_quality.main() == 0
        return stdout.getvalue()

    def test_empty_input_is_silent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def must_not_run(*_args: Path, **_kwargs: str | bool | None) -> None:
            message = "an empty hook payload must not start the gate"
            raise AssertionError(message)

        monkeypatch.setattr(stop_quality, "evaluate_stop", must_not_run)

        assert self._run(monkeypatch, {}) == ""

    def test_blocking_finding_is_written_as_a_continue_decision_with_exit_status_zero(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        output = json.loads(self._run(monkeypatch, {"conversationId": "conv-1"}))

        assert set(output) == {"decision", "reason"}
        assert output["decision"] == "continue"
        assert "block 1 of at most 3" in output["reason"]
        assert "- ruff: m.py:50: F401 unused 50" in output["reason"]

    def test_distant_finding_is_written_as_an_allow_decision_with_the_reason(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 90)]))
        monkeypatch.chdir(repo)

        output = json.loads(self._run(monkeypatch, {"conversationId": "conv-1"}))

        assert set(output) == {"decision", "reason"}
        assert output["decision"] == "allow"
        assert "(not blocking)" in output["reason"]
        assert "- ruff: m.py:90: F401 unused 90" in output["reason"]

    def test_untracked_finding_is_written_as_an_allow_decision(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo = _init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        _commit_all(repo)
        fresh = _hundred_lines(repo, "fresh.py")
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, fresh, 3)]))
        monkeypatch.chdir(repo)

        output = json.loads(self._run(monkeypatch, {"conversationId": "conv-1"}))

        assert output["decision"] == "allow"
        assert "Findings in files Git does not track" in output["reason"]

    def test_unresolved_findings_after_the_last_block_are_written_as_an_allow_decision(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        outputs = [
            json.loads(self._run(monkeypatch, {"conversationId": "conv-1"})) for _ in range(4)
        ]

        assert [output["decision"] for output in outputs] == [
            "continue",
            "continue",
            "continue",
            "allow",
        ]
        assert "unresolved" in outputs[3]["reason"]

    def test_clean_change_prints_nothing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[]))
        monkeypatch.chdir(repo)

        assert self._run(monkeypatch, {"conversationId": "conv-1"}) == ""

    def test_the_gate_runs_when_the_continuation_flag_is_set(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        probe = _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        output = json.loads(
            self._run(monkeypatch, {"conversationId": "conv-1", "continuationActive": True}),
        )

        assert output["decision"] == "continue"
        assert probe.lint_runs == 1

    def test_continuation_flag_true_keeps_and_false_resets_the_chain(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)
        stop_quality.save_gate_state(
            gate_dir / "agy-stop-quality-conv-1.json",
            stop_quality.GateState(chain=2, changes={}),
        )

        kept = json.loads(
            self._run(monkeypatch, {"conversationId": "conv-1", "continuationActive": True}),
        )
        reset = json.loads(
            self._run(monkeypatch, {"conversationId": "conv-1", "continuationActive": False}),
        )

        assert "block 3 of at most 3" in kept["reason"]
        assert "block 2 of at most 3" in reset["reason"]

    @pytest.mark.parametrize(
        "flags",
        [
            pytest.param({}, id="absent"),
            pytest.param({"stop_hook_active": True}, id="claude-flag-only"),
            pytest.param({"continuationActive": "true"}, id="string"),
            pytest.param({"continuationActive": 1}, id="number"),
            pytest.param({"continuationActive": None}, id="null"),
        ],
    )
    def test_only_a_true_continuation_flag_keeps_the_chain(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
        flags: dict[str, str | bool | int | None],
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)
        stop_quality.save_gate_state(
            gate_dir / "agy-stop-quality-conv-1.json",
            stop_quality.GateState(chain=2, changes={}),
        )

        output = json.loads(self._run(monkeypatch, {"conversationId": "conv-1", **flags}))

        assert "block 1 of at most 3" in output["reason"]

    def test_state_is_keyed_on_the_conversation_id(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        self._run(monkeypatch, {"conversationId": "conv-1"})

        assert [path.name for path in gate_dir.iterdir()] == ["agy-stop-quality-conv-1.json"]

    def test_conversations_do_not_share_counters(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)
        for _ in range(3):
            self._run(monkeypatch, {"conversationId": "conv-1"})

        output = json.loads(self._run(monkeypatch, {"conversationId": "conv-2"}))

        assert output["decision"] == "continue"
        assert "block 1 of at most 3" in output["reason"]

    def test_the_claude_session_id_key_is_ignored(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        self._run(monkeypatch, {"session_id": "sess-1"})

        names = [path.name for path in gate_dir.iterdir()]
        assert len(names) == 1
        assert names[0] != "agy-stop-quality-sess-1.json"
        assert len(names[0].removeprefix("agy-stop-quality-").removesuffix(".json")) == 16

    @pytest.mark.parametrize(
        "conversation_id",
        [
            pytest.param(5, id="number"),
            pytest.param(["conv-1"], id="list"),
            pytest.param(None, id="null"),
            pytest.param("../x", id="path-traversal"),
            pytest.param("a/b", id="slash"),
            pytest.param("", id="empty"),
        ],
    )
    def test_unusable_conversation_id_falls_back_to_the_repository_hash(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        gate_dir: Path,
        conversation_id: str | int | list[str] | None,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        self._run(monkeypatch, {"conversationId": conversation_id, "other": True})

        (state_file,) = gate_dir.iterdir()
        assert state_file.name == stop_quality.gate_state_path(None, repo).name

    def test_the_agent_working_directory_from_the_payload_wins_over_the_process_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        elsewhere = tmp_path.resolve() / "elsewhere"
        elsewhere.mkdir()
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(elsewhere)

        output = json.loads(self._run(monkeypatch, {"conversationId": "c", "cwd": str(repo)}))

        assert output["decision"] == "continue"
        assert "- ruff: m.py:50: F401 unused 50" in output["reason"]

    def test_payload_working_directory_is_what_git_is_asked_about(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, _target = _committed_change(tmp_path)
        elsewhere = tmp_path.resolve() / "elsewhere"
        elsewhere.mkdir()
        probe = _install_gate(monkeypatch, GateProbe(results=[]))
        monkeypatch.chdir(elsewhere)

        self._run(monkeypatch, {"conversationId": "c", "cwd": str(repo)})

        assert [item.root for item in probe.lint_inputs] == [repo]

    @pytest.mark.parametrize(
        "cwd",
        [
            pytest.param("", id="empty"),
            pytest.param("relative/dir", id="relative"),
            pytest.param(5, id="number"),
            pytest.param(None, id="null"),
            pytest.param(["x"], id="list"),
        ],
    )
    def test_unusable_payload_working_directory_falls_back_to_the_process_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        cwd: str | int | list[str] | None,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        output = json.loads(self._run(monkeypatch, {"conversationId": "c", "cwd": cwd}))

        assert output["decision"] == "continue"

    def test_payload_working_directory_that_does_not_exist_falls_back_to_the_process_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)
        missing = tmp_path.resolve() / "does-not-exist"

        output = json.loads(self._run(monkeypatch, {"conversationId": "c", "cwd": str(missing)}))

        assert output["decision"] == "continue"

    def test_payload_working_directory_that_is_a_file_falls_back_to_the_process_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)
        not_a_directory = tmp_path.resolve() / "plain-file"
        not_a_directory.write_text("", encoding="utf-8")

        output = json.loads(
            self._run(monkeypatch, {"conversationId": "c", "cwd": str(not_a_directory)}),
        )

        assert output["decision"] == "continue"

    def test_payload_without_a_working_directory_uses_the_process_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        repo, target = _committed_change(tmp_path)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 50)]))
        monkeypatch.chdir(repo)

        output = json.loads(self._run(monkeypatch, {"conversationId": "c"}))

        assert output["decision"] == "continue"


class TestQualityPipeline:
    def test_subprocess_timeout_is_capped_by_remaining_budget(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        now = [100.0]
        pipeline = stop_quality.QualityPipeline.start(timeout=50, clock=lambda: now[0])
        observed_timeouts: list[int] = []

        def run(_command: list[str], *, timeout: int, cwd: Path) -> CmdResult:
            observed_timeouts.append(timeout)
            assert cwd == tmp_path
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        now[0] = 125.0

        result = pipeline.run(
            ["quality-check"],
            cwd=tmp_path,
            cap=stop_quality.CHECK_TIMEOUT,
            label="quality-check",
        )

        assert result is not None
        assert observed_timeouts == [25]

    def test_exhausted_budget_skips_later_processes(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        now = [100.0]
        pipeline = stop_quality.QualityPipeline.start(timeout=50, clock=lambda: now[0])

        def run(_command: list[str], *, timeout: int, cwd: Path) -> CmdResult:
            message = f"process must not start after the deadline ({timeout}s in {cwd})"
            raise AssertionError(message)

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        now[0] = 150.0

        result = pipeline.run(
            ["later-check"],
            cwd=tmp_path,
            cap=stop_quality.CHECK_TIMEOUT,
            label="later-check",
        )

        assert result is None
        assert pipeline.advisories == [
            "later-check: skipped because the pipeline deadline was exhausted",
        ]

    def test_timed_out_process_is_named_in_advisory(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        pipeline = stop_quality.QualityPipeline.start(timeout=50, clock=lambda: 100.0)
        timed_out = CmdResult(stdout="", stderr="", returncode=-1, timed_out=True)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: timed_out)

        pipeline.run(
            ["slow-check"],
            cwd=tmp_path,
            cap=stop_quality.FORMAT_TIMEOUT,
            label="slow-check",
        )

        message = stop_quality.render_advisory_message(
            stop_quality.classify([], None, pipeline.advisories),
        )
        assert "slow-check: timed out after 15s" in message
        assert "Quality checks were incomplete" in message


class TestBatching:
    @staticmethod
    def _recording_run(
        monkeypatch: pytest.MonkeyPatch,
    ) -> list[list[str]]:
        calls: list[list[str]] = []

        def run(command: list[str], *, cwd: Path | None = None, timeout: int = 30) -> CmdResult:
            calls.append(command)
            assert cwd is not None
            assert timeout >= 1
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        return calls

    def test_files_are_formatted_by_language_with_goimports_local(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
        files = tuple(
            tmp_path / name for name in ("a.go", "b.go", "a.py", "b.py", "a.ts", "b.tsx", "n.md")
        )
        for file_path in files:
            file_path.write_text("", encoding="utf-8")
        calls = self._recording_run(monkeypatch)

        stop_quality.format_changes(stop_quality.ChangeSet(root=tmp_path, files=files))

        writers = [call for call in calls if call[:3] != ["go", "env", "GOPATH"]]
        goimports = next(call for call in writers if call[0].endswith("goimports"))
        ruff_fix = next(call for call in writers if call[:3] == ["ruff", "check", "--fix"])
        ruff_format = next(call for call in writers if call[:2] == ["ruff", "format"])
        prettier = next(call for call in writers if call[:3] == ["npx", "prettier", "--write"])
        assert len(writers) == 4
        assert goimports[1:3] == ["-local", "example.com/project"]
        assert set(goimports[4:]) == {str(tmp_path / "a.go"), str(tmp_path / "b.go")}
        assert set(ruff_fix[4:]) == {str(tmp_path / "a.py"), str(tmp_path / "b.py")}
        assert set(ruff_format[3:]) == {str(tmp_path / "a.py"), str(tmp_path / "b.py")}
        assert set(prettier[3:]) == {str(tmp_path / "a.ts"), str(tmp_path / "b.tsx")}

    @staticmethod
    def _mixed_project(tmp_path: Path) -> tuple[tuple[Path, ...], frozenset[Path]]:
        (tmp_path / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
        names = ("tracked.go", "fresh.go", "tracked.py", "fresh.py", "tracked.ts", "fresh.tsx")
        files = tuple(tmp_path / name for name in names)
        for file_path in files:
            file_path.write_text("", encoding="utf-8")
        untracked = frozenset(
            file_path for file_path in files if file_path.name.startswith("fresh")
        )
        return files, untracked

    def test_formatters_receive_only_the_tracked_files(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        files, untracked = self._mixed_project(tmp_path)
        calls = self._recording_run(monkeypatch)

        stop_quality.format_changes(
            stop_quality.ChangeSet(root=tmp_path, files=files, untracked=untracked),
        )

        writers = [call for call in calls if call[:3] != ["go", "env", "GOPATH"]]
        goimports = next(call for call in writers if call[0].endswith("goimports"))
        ruff_fix = next(call for call in writers if call[:3] == ["ruff", "check", "--fix"])
        ruff_format = next(call for call in writers if call[:2] == ["ruff", "format"])
        prettier = next(call for call in writers if call[:3] == ["npx", "prettier", "--write"])
        assert len(writers) == 4
        assert goimports[4:] == [str(tmp_path / "tracked.go")]
        assert ruff_fix[4:] == [str(tmp_path / "tracked.py")]
        assert ruff_format[3:] == [str(tmp_path / "tracked.py")]
        assert prettier[3:] == [str(tmp_path / "tracked.ts")]

    def test_no_formatter_runs_when_every_changed_file_is_untracked(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        files, _untracked = self._mixed_project(tmp_path)
        calls = self._recording_run(monkeypatch)

        stop_quality.format_changes(
            stop_quality.ChangeSet(root=tmp_path, files=files, untracked=frozenset(files)),
        )

        assert calls == []

    def test_formatting_skips_the_untracked_files_but_leaves_the_change_set_intact(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        files, untracked = self._mixed_project(tmp_path)
        self._recording_run(monkeypatch)
        changes = stop_quality.ChangeSet(root=tmp_path, files=files, untracked=untracked)

        stop_quality.format_changes(changes)

        assert changes.files == files
        assert changes.untracked == untracked

    def test_checkers_still_receive_the_untracked_files(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        files, untracked = self._mixed_project(tmp_path)
        calls = self._recording_run(monkeypatch)

        stop_quality.lint_changes(
            stop_quality.ChangeSet(root=tmp_path, files=files, untracked=untracked),
        )

        ruff = next(call for call in calls if call[:2] == ["ruff", "check"])
        assert {str(tmp_path / "tracked.py"), str(tmp_path / "fresh.py")} <= set(ruff)

    def test_checkers_receive_one_batch_per_project(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        (tmp_path / "pyproject.toml").write_text(
            "[tool.ruff]\n[tool.pyrefly]\n",
            encoding="utf-8",
        )
        (tmp_path / "uv.lock").write_text("", encoding="utf-8")
        (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
        (tmp_path / ".eslintrc.json").write_text("{}\n", encoding="utf-8")
        (tmp_path / "tsconfig.json").write_text("{}\n", encoding="utf-8")
        names = (
            "a.go",
            "b.go",
            "a.py",
            "b.py",
            "a.ts",
            "b.tsx",
            "Dockerfile",
            "worker.Dockerfile",
            "compose.yml",
            "docker-compose.yaml",
        )
        files = tuple(tmp_path / name for name in names)
        for file_path in files:
            file_path.write_text("", encoding="utf-8")
        calls = self._recording_run(monkeypatch)

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=tmp_path, files=files))

        assert results == []
        expected_prefixes = (
            ("hadolint",),
            ("dclint",),
            ("golangci-lint",),
            ("ruff", "check"),
            ("uv", "run", "pyrefly", "check"),
            ("npx", "eslint"),
            ("npx", "tsc"),
        )
        for prefix in expected_prefixes:
            assert len([call for call in calls if tuple(call[: len(prefix)]) == prefix]) == 1
        pyrefly = next(call for call in calls if call[:3] == ["uv", "run", "pyrefly"])
        assert pyrefly[3:7] == ["check", "--output-format", "min-text", "--summary=none"]
        assert {str(tmp_path / "a.py"), str(tmp_path / "b.py")} <= set(pyrefly)

    def test_ruff_only_python_project_does_not_activate_pyrefly(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        target = tmp_path / "changed.py"
        target.write_text("", encoding="utf-8")
        calls = self._recording_run(monkeypatch)

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=tmp_path, files=(target,)))

        assert results == []
        assert [call[:2] for call in calls] == [["ruff", "check"]]

    def test_package_json_without_eslint_config_does_not_activate_eslint(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
        target = tmp_path / "changed.js"
        target.write_text("", encoding="utf-8")
        calls = self._recording_run(monkeypatch)

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=tmp_path, files=(target,)))

        assert results == []
        assert calls == []


class TestCheckResults:
    @staticmethod
    def _python_project(tmp_path: Path) -> tuple[Path, Path]:
        root = tmp_path.resolve()
        (root / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        target = root / "a.py"
        target.write_text("x = 1\n", encoding="utf-8")
        return root, target

    def test_findings_are_located_and_limited_to_the_changed_files(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        output = (
            "a.py:3:5: F541 f-string without any placeholders\n"
            "b.py:1:1: F401 unused import\n"
            "Found 2 errors.\n"
        )
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(output))

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert len(results) == 1
        assert results[0].tool == "ruff"
        assert results[0].unplaced is None
        assert results[0].located == (
            findings.Finding(path=target, line=3, message="F541 f-string without any placeholders"),
        )

    def test_output_that_names_no_line_is_kept_as_unplaced(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        output = "error: Failed to parse pyproject.toml\n"
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(output))

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert len(results) == 1
        assert results[0].located == ()
        assert results[0].unplaced == "error: Failed to parse pyproject.toml"

    def test_checker_that_fails_without_output_is_unplaced_with_its_exit_status(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(""))

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [item.unplaced for item in results] == ["exited with status 1"]

    def test_findings_only_in_files_outside_the_change_set_report_nothing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        output = "b.py:1:1: F401 unused import\n"
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(output))

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert results == []

    def test_stderr_is_read_as_well_as_stdout(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        crashed = CmdResult(stdout="", stderr="a.py:2:1: E999 boom", returncode=1, timed_out=False)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: crashed)

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [(item.line, item.message) for item in results[0].located] == [(2, "E999 boom")]

    def test_passing_check_reports_nothing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _ok("a.py:1:1: x"))

        assert stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,))) == []

    def test_timed_out_check_reports_no_findings_but_leaves_an_advisory(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._python_project(tmp_path)
        timed_out = CmdResult(stdout="a.py:1:1: E1 x", stderr="", returncode=-1, timed_out=True)
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: timed_out)
        pipeline = stop_quality.QualityPipeline.start()

        results = stop_quality.lint_changes(
            stop_quality.ChangeSet(root=root, files=(target,)),
            pipeline,
        )

        assert results == []
        assert pipeline.advisories == [f"ruff ({root}): timed out after 30s"]

    def test_pyrefly_output_is_parsed_into_located_findings(self, tmp_path: Path) -> None:
        output = (
            "ERROR a.py:2:12-13: Returned type `int` is not assignable [bad-return]\n"
            "WARN sub/b.py:7:1: Missing annotation [implicit-any]\n"
            " INFO 2 errors\n"
        )

        parsed = stop_quality.parse_pyrefly(output, tmp_path)

        assert [(item.path, item.line, item.message) for item in parsed] == [
            (
                (tmp_path / "a.py").resolve(),
                2,
                "Returned type `int` is not assignable [bad-return]",
            ),
            ((tmp_path / "sub" / "b.py").resolve(), 7, "Missing annotation [implicit-any]"),
        ]

    def test_tsc_output_is_parsed_into_located_findings(self, tmp_path: Path) -> None:
        output = "src/x.ts(2,1): error TS2322: Type bad\nFound 1 error in src/x.ts:2\n"

        parsed = stop_quality.parse_tsc(output, tmp_path)

        assert [(item.path, item.line, item.message) for item in parsed] == [
            ((tmp_path / "src" / "x.ts").resolve(), 2, "error TS2322: Type bad"),
        ]


NODE_WARNING = "(node:4242) [DEP0040] DeprecationWarning: The `punycode` module is deprecated."


def _eslint_report(target: Path, line: int = 3) -> str:
    return json.dumps(
        [
            {
                "filePath": str(target),
                "messages": [
                    {"ruleId": "no-var", "severity": 2, "message": "Unexpected var.", "line": line},
                ],
            },
        ],
    )


def _dclint_report(target: Path) -> str:
    return json.dumps(
        [
            {
                "filePath": str(target),
                "messages": [
                    {
                        "rule": "no-version-field",
                        "type": "error",
                        "message": "Version is deprecated.",
                        "line": 1,
                    },
                ],
            },
        ],
    )


class TestJsonReportCheckers:
    @staticmethod
    def _eslint_project(tmp_path: Path) -> tuple[Path, Path]:
        root = tmp_path.resolve()
        (root / "package.json").write_text("{}\n", encoding="utf-8")
        (root / ".eslintrc.json").write_text("{}\n", encoding="utf-8")
        target = root / "a.js"
        target.write_text("var x = 1;\n", encoding="utf-8")
        return root, target

    @staticmethod
    def _compose_project(tmp_path: Path) -> tuple[Path, Path]:
        root = tmp_path.resolve()
        target = root / "compose.yml"
        target.write_text("version: '3'\n", encoding="utf-8")
        return root, target

    @staticmethod
    def _answer(monkeypatch: pytest.MonkeyPatch, result: CmdResult) -> None:
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: result)

    def test_eslint_findings_survive_a_warning_on_stderr(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._eslint_project(tmp_path)
        self._answer(
            monkeypatch,
            CmdResult(
                stdout=_eslint_report(target),
                stderr=NODE_WARNING,
                returncode=1,
                timed_out=False,
            ),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [item.tool for item in results] == ["eslint"]
        assert results[0].unplaced is None
        assert results[0].located == (
            findings.Finding(path=target, line=3, message="error Unexpected var. (no-var)"),
        )

    def test_dclint_findings_survive_a_warning_on_stderr(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._compose_project(tmp_path)
        self._answer(
            monkeypatch,
            CmdResult(
                stdout=_dclint_report(target),
                stderr=NODE_WARNING,
                returncode=1,
                timed_out=False,
            ),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [item.tool for item in results] == ["dclint"]
        assert results[0].unplaced is None
        assert results[0].located == (
            findings.Finding(
                path=target,
                line=1,
                message="error Version is deprecated. (no-version-field)",
            ),
        )

    def test_eslint_report_alone_on_stdout_is_read_as_before(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._eslint_project(tmp_path)
        self._answer(
            monkeypatch,
            CmdResult(stdout=_eslint_report(target), stderr="", returncode=1, timed_out=False),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [item.line for item in results[0].located] == [3]

    def test_eslint_report_printed_on_stderr_only_is_not_read(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._eslint_project(tmp_path)
        report = _eslint_report(target)
        self._answer(
            monkeypatch,
            CmdResult(stdout="", stderr=report, returncode=1, timed_out=False),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert len(results) == 1
        assert results[0].located == ()
        assert results[0].unplaced == report

    def test_unplaced_eslint_output_keeps_stdout_and_stderr(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._eslint_project(tmp_path)
        self._answer(
            monkeypatch,
            CmdResult(
                stdout="Oops! Something went wrong! :(",
                stderr="ESLint couldn't find a configuration file.",
                returncode=2,
                timed_out=False,
            ),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert results[0].located == ()
        assert results[0].unplaced == (
            "Oops! Something went wrong! :(\nESLint couldn't find a configuration file."
        )

    def test_unplaced_dclint_output_keeps_the_stderr_text(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._compose_project(tmp_path)
        self._answer(
            monkeypatch,
            CmdResult(stdout="", stderr=NODE_WARNING, returncode=1, timed_out=False),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert results[0].located == ()
        assert results[0].unplaced == NODE_WARNING

    def test_eslint_with_an_empty_report_and_a_failing_exit_is_unplaced_with_stderr(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._eslint_project(tmp_path)
        self._answer(
            monkeypatch,
            CmdResult(stdout="[]", stderr=NODE_WARNING, returncode=1, timed_out=False),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert results[0].located == ()
        assert results[0].unplaced == f"[]\n{NODE_WARNING}"

    def test_eslint_findings_in_files_outside_the_change_set_report_nothing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root, target = self._eslint_project(tmp_path)
        other = root / "other.js"
        self._answer(
            monkeypatch,
            CmdResult(
                stdout=_eslint_report(other),
                stderr=NODE_WARNING,
                returncode=1,
                timed_out=False,
            ),
        )

        assert stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,))) == []


class TestGolangciLintCommand:
    @staticmethod
    def _commands(
        monkeypatch: pytest.MonkeyPatch,
        root: Path,
        names: tuple[str, ...],
    ) -> list[tuple[list[str], Path | None]]:
        (root / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        files: list[Path] = []
        for name in names:
            file_path = root / name
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text("package p\n", encoding="utf-8")
            files.append(file_path)
        calls: list[tuple[list[str], Path | None]] = []

        def run(command: list[str], *, cwd: Path | None = None, timeout: int = 30) -> CmdResult:
            calls.append((command, cwd))
            assert timeout > 0
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=tuple(files)))
        return [call for call in calls if call[0][0] == "golangci-lint"]

    def test_runs_with_absolute_paths_and_only_the_fast_linters_in_the_module_root(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()

        calls = self._commands(monkeypatch, root, ("a.go",))

        assert calls == [
            (
                [
                    "golangci-lint",
                    "run",
                    "--fast-only",
                    "--path-mode=abs",
                    "--output.text.print-issued-lines=false",
                    "--output.text.colors=false",
                    "./...",
                ],
                root,
            ),
        ]

    def test_does_not_pass_the_golangci_lint_v1_fast_flag(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        calls = self._commands(monkeypatch, tmp_path.resolve(), ("a.go",))

        assert "--fast" not in calls[0][0]

    def test_lints_only_the_packages_the_session_edited(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()

        calls = self._commands(monkeypatch, root, ("pkg/b.go", "cmd/app/main.go", "pkg/c.go"))

        assert len(calls) == 1
        assert calls[0][0][-2:] == ["./cmd/app/...", "./pkg/..."]
        assert "--path-mode=abs" in calls[0][0]

    def test_findings_reported_with_absolute_paths_are_placed_on_the_changed_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        (root / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        target = root / "pkg" / "a.go"
        target.parent.mkdir()
        target.write_text("package pkg\n", encoding="utf-8")
        output = f"{target}:7:2: S1000: should use a plain channel send (staticcheck)\n"
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(output))

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [item.tool for item in results] == ["golangci-lint"]
        assert results[0].located == (
            findings.Finding(
                path=target,
                line=7,
                message="S1000: should use a plain channel send (staticcheck)",
            ),
        )


class TestContainers:
    def test_hadolint_info_and_style_findings_are_dropped(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        dockerfile = tmp_path / "Dockerfile"
        dockerfile.write_text("FROM ubuntu\n", encoding="utf-8")
        output = (
            "Dockerfile:1 DL3006 warning: Always tag the version\n"
            "Dockerfile:2 DL3015 info: Avoid additional packages\n"
            "Dockerfile:3 DL3048 style: Invalid label key\n"
        )
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(output))
        changes = stop_quality.ChangeSet(root=tmp_path, files=(dockerfile,))

        results = stop_quality.lint_changes(changes)

        assert len(results) == 1
        assert results[0].tool == "hadolint"
        assert results[0].unplaced is None
        assert [(item.line, item.message) for item in results[0].located] == [
            (1, "DL3006 warning: Always tag the version"),
        ]

    def test_hadolint_with_only_info_findings_reports_nothing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        dockerfile = tmp_path / "Dockerfile"
        dockerfile.write_text("FROM ubuntu\n", encoding="utf-8")
        output = "Dockerfile:2 DL3015 info: Avoid additional packages\n"
        monkeypatch.setattr(stop_quality.proc, "run_cmd", lambda *_a, **_k: _fail(output))
        changes = stop_quality.ChangeSet(root=tmp_path, files=(dockerfile,))

        assert stop_quality.lint_changes(changes) == []
