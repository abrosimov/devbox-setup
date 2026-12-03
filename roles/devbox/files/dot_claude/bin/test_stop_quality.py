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
from _claude_lib import findings, paths, session_state
from _claude_lib.proc import CmdResult

CHAIN_COUNTER = "stop-chain-blocks"


def _ok(stdout: str = "") -> CmdResult:
    return CmdResult(stdout=stdout, stderr="", returncode=0, timed_out=False)


def _fail(stdout: str = "") -> CmdResult:
    return CmdResult(stdout=stdout, stderr="", returncode=1, timed_out=False)


@pytest.fixture
def state(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> session_state.SessionState:
    monkeypatch.setattr(paths, "temp_roots", lambda: (tmp_path / "scratch",))
    return session_state.SessionState(tmp_path / "state" / "sess-1")


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    return repo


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


@dataclass
class GateProbe:
    results: list[stop_quality.CheckResult]
    changed: dict[Path, frozenset[int] | None] | None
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
    stub_diff: bool = True,
) -> GateProbe:
    def fmt(_changes: stop_quality.ChangeSet) -> stop_quality.QualityPipeline:
        pipeline = stop_quality.QualityPipeline.start()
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


def _edited_file(
    tmp_path: Path,
    state: session_state.SessionState,
    name: str = "changed.py",
) -> tuple[Path, Path]:
    repo = _repo(tmp_path)
    target = repo / name
    target.write_text("x = 1\n", encoding="utf-8")
    state.record_edit(target)
    return repo, target


def _as_block(outcome: stop_quality.Block | stop_quality.Context | None) -> stop_quality.Block:
    assert isinstance(outcome, stop_quality.Block)
    return outcome


def _as_context(outcome: stop_quality.Block | stop_quality.Context | None) -> stop_quality.Context:
    assert isinstance(outcome, stop_quality.Context)
    return outcome


def _unified_diff(name: str, *hunks: str) -> str:
    header = (
        f"diff --git a/{name} b/{name}\nindex 1111111..2222222 100644\n--- a/{name}\n+++ b/{name}\n"
    )
    return header + "".join(hunks)


class TestCollectSessionChanges:
    def test_only_files_the_session_edited_are_collected(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = _repo(tmp_path)
        edited = repo / "pkg" / "edited.py"
        edited.parent.mkdir()
        edited.write_text("x = 1\n", encoding="utf-8")
        (repo / "users_own_dirty_work.py").write_text("y = 2\n", encoding="utf-8")
        state.record_edit(edited)

        changes = stop_quality.collect_session_changes(state, repo / "pkg")

        assert changes.root == repo.resolve()
        assert changes.files == (edited.resolve(),)

    def test_deleted_temp_and_out_of_project_files_are_dropped(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = _repo(tmp_path)
        deleted = repo / "deleted.py"
        deleted.write_text("", encoding="utf-8")
        scratch = tmp_path / "scratch" / "probe.py"
        scratch.parent.mkdir()
        scratch.write_text("", encoding="utf-8")
        neighbour = tmp_path / "other-repo" / "x.py"
        neighbour.parent.mkdir()
        neighbour.write_text("", encoding="utf-8")
        for file_path in (deleted, scratch, neighbour):
            state.record_edit(file_path)
        deleted.unlink()

        assert stop_quality.collect_session_changes(state, repo).files == ()

    def test_cwd_outside_a_repository_is_its_own_project(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        workdir = tmp_path / "plain"
        workdir.mkdir()
        target = workdir / "a.py"
        target.write_text("", encoding="utf-8")
        state.record_edit(target)

        changes = stop_quality.collect_session_changes(state, workdir)

        assert changes.root == workdir.resolve()
        assert changes.files == (target.resolve(),)


class TestBatching:
    def test_only_go_files_are_formatted_and_with_goimports_local(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "go.mod").write_text("module example.com/project\n", encoding="utf-8")
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
        files = tuple(tmp_path / name for name in ("a.go", "b.go", "a.py", "b.py", "a.ts", "b.tsx"))
        for file_path in files:
            file_path.write_text("", encoding="utf-8")
        calls: list[list[str]] = []

        def run(command: list[str], **_kwargs: object) -> CmdResult:
            calls.append(command)
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        stop_quality.format_changes(stop_quality.ChangeSet(root=tmp_path, files=files))

        writers = [call for call in calls if call[:3] != ["go", "env", "GOPATH"]]
        assert len(writers) == 1
        assert writers[0][0].endswith("goimports")
        assert writers[0][1:3] == ["-local", "example.com/project"]
        assert set(writers[0][4:]) == {str(tmp_path / "a.go"), str(tmp_path / "b.go")}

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
        calls: list[list[str]] = []

        def run(command: list[str], **_kwargs: object) -> CmdResult:
            calls.append(command)
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        issues = stop_quality.lint_changes(stop_quality.ChangeSet(root=tmp_path, files=files))

        assert issues == []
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

        hadolint = next(call for call in calls if call[0] == "hadolint")
        dclint = next(call for call in calls if call[0] == "dclint")
        ruff = next(call for call in calls if call[:2] == ["ruff", "check"])
        eslint = next(call for call in calls if call[:2] == ["npx", "eslint"])
        assert {str(tmp_path / "Dockerfile"), str(tmp_path / "worker.Dockerfile")} <= set(
            hadolint,
        )
        assert {str(tmp_path / "compose.yml"), str(tmp_path / "docker-compose.yaml")} <= set(
            dclint,
        )
        assert {str(tmp_path / "a.py"), str(tmp_path / "b.py")} <= set(ruff)
        assert {str(tmp_path / "a.ts"), str(tmp_path / "b.tsx")} <= set(eslint)

    def test_ruff_only_python_project_does_not_activate_pyrefly(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        target = tmp_path / "changed.py"
        target.write_text("", encoding="utf-8")
        calls: list[list[str]] = []

        def run(command: list[str], **_kwargs: object) -> CmdResult:
            calls.append(command)
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        changes = stop_quality.ChangeSet(root=tmp_path, files=(target,))

        assert stop_quality.lint_changes(changes) == []
        assert [call[:2] for call in calls] == [["ruff", "check"]]

    def test_python_without_config_does_not_activate_pyrefly(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        target = tmp_path / "changed.py"
        target.write_text("", encoding="utf-8")
        calls: list[list[str]] = []

        def run(command: list[str], **_kwargs: object) -> CmdResult:
            calls.append(command)
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        changes = stop_quality.ChangeSet(root=tmp_path, files=(target,))

        assert stop_quality.lint_changes(changes) == []
        assert [call[:2] for call in calls] == [["ruff", "check"]]

    def test_package_json_without_eslint_config_does_not_activate_eslint(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        (tmp_path / "package.json").write_text("{}\n", encoding="utf-8")
        target = tmp_path / "changed.js"
        target.write_text("", encoding="utf-8")
        calls: list[list[str]] = []

        def run(command: list[str], **_kwargs: object) -> CmdResult:
            calls.append(command)
            return _ok()

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)
        changes = stop_quality.ChangeSet(root=tmp_path, files=(target,))

        assert stop_quality.lint_changes(changes) == []
        assert calls == []


class TestQualityPipeline:
    def test_subprocess_timeout_is_capped_by_remaining_budget(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        now = [100.0]
        pipeline = stop_quality.QualityPipeline.start(timeout=50, clock=lambda: now[0])
        observed_timeouts: list[int] = []

        def run(
            _command: list[str],
            *,
            timeout: int,
            **_kwargs: object,
        ) -> CmdResult:
            observed_timeouts.append(timeout)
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

        def run(_command: list[str], **_kwargs: object) -> CmdResult:
            message = "process must not start after the deadline"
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

        def run(_command: list[str], **_kwargs: object) -> CmdResult:
            return CmdResult(stdout="", stderr="", returncode=-1, timed_out=True)

        monkeypatch.setattr(stop_quality.proc, "run_cmd", run)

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
        assert "did not complete" in message


class TestMain:
    @staticmethod
    def _run(monkeypatch: pytest.MonkeyPatch, payload: dict[str, str | bool]) -> str:
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload)))
        stdout = io.StringIO()
        monkeypatch.setattr(sys, "stdout", stdout)
        assert stop_quality.main() == 0
        return stdout.getvalue()

    @staticmethod
    def _session(
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> tuple[Path, Path, dict[str, str | bool]]:
        monkeypatch.setattr(session_state, "state_root", lambda: state.directory.parent)
        repo = _repo(tmp_path)
        target = repo / "changed.py"
        target.write_text("x = 1\n", encoding="utf-8")
        state.record_edit(target)
        payload: dict[str, str | bool] = {
            "session_id": "sess-1",
            "cwd": str(repo),
            "stop_hook_active": False,
        }
        return repo, target, payload

    @staticmethod
    def _counting_lint(
        monkeypatch: pytest.MonkeyPatch,
        results: list[stop_quality.CheckResult],
        *,
        changed: dict[Path, frozenset[int] | None] | None = None,
    ) -> GateProbe:
        return _install_gate(monkeypatch, GateProbe(results=results, changed=changed))

    def test_empty_input_skips_pipeline(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            stop_quality,
            "collect_session_changes",
            lambda *_a: (_ for _ in ()).throw(AssertionError),
        )
        assert self._run(monkeypatch, {}) == ""

    def test_active_stop_hook_still_runs_the_gate(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target, payload = self._session(monkeypatch, tmp_path, state)
        probe = self._counting_lint(
            monkeypatch,
            [_located(repo, target, 1)],
            changed={target.resolve(): frozenset({1})},
        )

        output = json.loads(self._run(monkeypatch, {**payload, "stop_hook_active": True}))

        assert output["decision"] == "block"
        assert probe.lint_runs == 1

    def test_missing_session_id_is_silent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            stop_quality,
            "collect_session_changes",
            lambda *_a: (_ for _ in ()).throw(AssertionError),
        )
        assert self._run(monkeypatch, {"stop_hook_active": False}) == ""

    def test_finding_next_to_a_changed_line_blocks_the_stop_with_a_reason(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target, payload = self._session(monkeypatch, tmp_path, state)
        probe = self._counting_lint(
            monkeypatch,
            [_located(repo, target, 1)],
            changed={target.resolve(): frozenset({1})},
        )

        output = json.loads(self._run(monkeypatch, payload))

        assert set(output) == {"decision", "reason"}
        assert output["decision"] == "block"
        assert "ruff: changed.py:1: F401 unused 1" in output["reason"]
        assert "within 25 lines of lines this session changed" in output["reason"]
        assert "block 1 of at most 3" in output["reason"]
        assert probe.lint_inputs[0].files == (target.resolve(),)

    def test_distant_finding_is_reported_once_per_change_and_does_not_block(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target, payload = self._session(monkeypatch, tmp_path, state)
        probe = self._counting_lint(
            monkeypatch,
            [_located(repo, target, 80)],
            changed={target.resolve(): frozenset({1})},
        )

        first = json.loads(self._run(monkeypatch, payload))
        second = self._run(monkeypatch, payload)

        assert set(first) == {"additionalContext"}
        assert "ruff: changed.py:80: F401 unused 80" in first["additionalContext"]
        assert "(not blocking)" in first["additionalContext"]
        assert "candidates for a separate defect report" in first["additionalContext"]
        assert second == ""
        assert probe.lint_runs == 1

    def test_identical_report_after_a_new_edit_is_not_reinjected(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target, payload = self._session(monkeypatch, tmp_path, state)
        probe = self._counting_lint(
            monkeypatch,
            [_located(repo, target, 80)],
            changed={target.resolve(): frozenset({1})},
        )

        first = self._run(monkeypatch, payload)
        other = repo / "other.md"
        other.write_text("notes\n", encoding="utf-8")
        state.record_edit(other)
        target.write_text("x = 1\ny = 2\n", encoding="utf-8")
        second = self._run(monkeypatch, payload)

        assert first
        assert second == ""
        assert probe.lint_runs == 2

    def test_a_different_report_after_a_new_edit_is_injected_again(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target, payload = self._session(monkeypatch, tmp_path, state)
        probe = self._counting_lint(
            monkeypatch,
            [_located(repo, target, 80)],
            changed={target.resolve(): frozenset({1})},
        )

        first = self._run(monkeypatch, payload)
        probe.results = [_located(repo, target, 90)]
        target.write_text("x = 1\ny = 2\n", encoding="utf-8")
        second = self._run(monkeypatch, payload)

        assert "changed.py:80" in first
        assert "changed.py:90" in second

    def test_clean_session_files_are_silent_and_not_rechecked(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        _repo_root, _target, payload = self._session(monkeypatch, tmp_path, state)
        probe = self._counting_lint(monkeypatch, [])

        assert self._run(monkeypatch, payload) == ""
        assert self._run(monkeypatch, payload) == ""
        assert probe.lint_runs == 1
        assert probe.diff_runs == 0

    def test_session_without_edits_runs_nothing(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        monkeypatch.setattr(session_state, "state_root", lambda: state.directory.parent)
        repo = _repo(tmp_path)
        dirty = repo / "users_own_dirty_work.py"
        dirty.write_text("import os\n", encoding="utf-8")
        probe = self._counting_lint(monkeypatch, [_located(repo, dirty, 1)])

        assert self._run(monkeypatch, {"session_id": "sess-1", "cwd": str(repo)}) == ""
        assert probe.lint_runs == 0

    def test_stop_hook_active_false_resets_the_chain_counter(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        monkeypatch.setattr(session_state, "state_root", lambda: state.directory.parent)
        state.set_counter(CHAIN_COUNTER, 3)
        payload = {"session_id": "sess-1", "cwd": str(_repo(tmp_path)), "stop_hook_active": False}

        assert self._run(monkeypatch, payload) == ""
        assert state.counter(CHAIN_COUNTER) == 0

    def test_stop_hook_active_true_keeps_the_chain_counter(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        monkeypatch.setattr(session_state, "state_root", lambda: state.directory.parent)
        state.set_counter(CHAIN_COUNTER, 3)
        payload = {"session_id": "sess-1", "cwd": str(_repo(tmp_path)), "stop_hook_active": True}

        assert self._run(monkeypatch, payload) == ""
        assert state.counter(CHAIN_COUNTER) == 3

    def test_missing_stop_hook_active_counts_as_a_new_turn(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        monkeypatch.setattr(session_state, "state_root", lambda: state.directory.parent)
        state.set_counter(CHAIN_COUNTER, 2)

        assert self._run(monkeypatch, {"session_id": "sess-1", "cwd": str(_repo(tmp_path))}) == ""
        assert state.counter(CHAIN_COUNTER) == 0


class TestChangeFingerprint:
    def test_unchanged_files_have_a_stable_fingerprint(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        _repo_root, target = _edited_file(tmp_path, state)
        changes = stop_quality.ChangeSet(root=tmp_path, files=(target,))

        assert stop_quality.change_fingerprint(changes) == stop_quality.change_fingerprint(changes)

    def test_an_edit_changes_the_fingerprint(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        _repo_root, target = _edited_file(tmp_path, state)
        changes = stop_quality.ChangeSet(root=tmp_path, files=(target,))
        before = stop_quality.change_fingerprint(changes)

        target.write_text("x = 1\ny = 2\n", encoding="utf-8")

        assert stop_quality.change_fingerprint(changes) != before

    def test_a_file_deleted_after_collection_does_not_break_the_fingerprint(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        _repo_root, target = _edited_file(tmp_path, state)
        changes = stop_quality.ChangeSet(root=tmp_path, files=(target,))
        target.unlink()

        assert stop_quality.change_fingerprint(changes).startswith("stop-check:")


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


class TestCheckResults:
    @staticmethod
    def _python_project(tmp_path: Path) -> tuple[Path, Path]:
        root = tmp_path.resolve()
        (root / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        target = root / "a.py"
        target.write_text("x = 1\n", encoding="utf-8")
        return root, target

    def test_findings_are_located_and_limited_to_the_edited_files(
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

    def test_findings_only_in_files_the_session_did_not_edit_report_nothing(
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

    def test_eslint_findings_in_files_the_session_did_not_edit_report_nothing(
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

    def test_a_checker_that_prints_its_findings_on_stderr_is_still_read_from_both_streams(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        (root / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        target = root / "a.py"
        target.write_text("x = 1\n", encoding="utf-8")
        self._answer(
            monkeypatch,
            CmdResult(stdout="", stderr="a.py:4:1: F401 unused", returncode=1, timed_out=False),
        )

        results = stop_quality.lint_changes(stop_quality.ChangeSet(root=root, files=(target,)))

        assert [(item.line, item.message) for item in results[0].located] == [(4, "F401 unused")]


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

    def test_findings_reported_with_absolute_paths_are_placed_on_the_edited_file(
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

    def test_added_line_that_looks_like_a_hunk_header_is_not_a_hunk(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        diff = _unified_diff("a.py", "@@ -1 +1,2 @@\n-old\n+new\n+@@ -9 +90 @@\n")

        assert stop_quality.parse_changed_lines(diff, root) == {root / "a.py": frozenset({1, 2})}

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


@dataclass
class FakeGit:
    tracked: tuple[str, ...] = ()
    diff_output: str = ""
    ls_files_ok: bool = True
    diff_ok: bool = True
    commands: list[list[str]] = field(default_factory=list)
    cwds: list[Path | None] = field(default_factory=list)
    timeouts: list[int] = field(default_factory=list)

    def __call__(
        self,
        command: list[str],
        *,
        cwd: Path | None = None,
        timeout: int = 30,
    ) -> CmdResult:
        self.commands.append(command)
        self.cwds.append(cwd)
        self.timeouts.append(timeout)
        if command[:2] == ["git", "ls-files"]:
            listing = "".join(f"{name}\0" for name in self.tracked)
            return _ok(listing) if self.ls_files_ok else _fail()
        if command[3:4] == ["diff"]:
            return _ok(self.diff_output) if self.diff_ok else _fail()
        message = f"unexpected command {command}"
        raise AssertionError(message)

    def diff_commands(self) -> list[list[str]]:
        return [command for command in self.commands if command[3:4] == ["diff"]]


class TestChangedLines:
    @staticmethod
    def _changes(root: Path, *names: str) -> stop_quality.ChangeSet:
        return stop_quality.ChangeSet(root=root, files=tuple(root / name for name in names))

    def test_untracked_file_counts_as_fully_changed_without_asking_for_a_diff(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        git = FakeGit(tracked=())
        monkeypatch.setattr(stop_quality.proc, "run_cmd", git)

        result = stop_quality.changed_lines(
            self._changes(root, "new.py"),
            stop_quality.QualityPipeline.start(),
        )

        assert result == {root / "new.py": None}
        assert git.diff_commands() == []

    def test_tracked_file_gets_the_lines_of_its_hunks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        git = FakeGit(
            tracked=("a.py",),
            diff_output=_unified_diff("a.py", "@@ -3 +3 @@\n-o\n+n\n"),
        )
        monkeypatch.setattr(stop_quality.proc, "run_cmd", git)

        result = stop_quality.changed_lines(
            self._changes(root, "a.py"),
            stop_quality.QualityPipeline.start(),
        )

        assert result == {root / "a.py": frozenset({3})}

    def test_tracked_file_the_diff_does_not_mention_has_no_changed_lines(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        git = FakeGit(tracked=("a.py",), diff_output="")
        monkeypatch.setattr(stop_quality.proc, "run_cmd", git)

        result = stop_quality.changed_lines(
            self._changes(root, "a.py"),
            stop_quality.QualityPipeline.start(),
        )

        assert result == {root / "a.py": frozenset()}

    def test_tracked_and_untracked_files_are_told_apart(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        git = FakeGit(
            tracked=("a.py",),
            diff_output=_unified_diff("a.py", "@@ -1 +1,2 @@\n+x\n+y\n"),
        )
        monkeypatch.setattr(stop_quality.proc, "run_cmd", git)

        result = stop_quality.changed_lines(
            self._changes(root, "a.py", "new.py"),
            stop_quality.QualityPipeline.start(),
        )

        assert result == {root / "a.py": frozenset({1, 2}), root / "new.py": None}
        assert str(root / "new.py") not in git.diff_commands()[0]

    def test_diff_is_taken_against_head_with_no_context_lines_in_the_repository_root(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        git = FakeGit(tracked=("a.py",), diff_output="")
        monkeypatch.setattr(stop_quality.proc, "run_cmd", git)

        stop_quality.changed_lines(
            self._changes(root, "a.py"),
            stop_quality.QualityPipeline.start(),
        )

        (command,) = git.diff_commands()
        assert {"-U0", "--no-ext-diff", "--no-renames", "HEAD"} <= set(command)
        assert command[command.index("--") + 1 :] == [str(root / "a.py")]
        assert git.cwds == [root, root]
        assert git.timeouts == [10, 10]

    def test_failed_file_listing_means_git_cannot_say(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        monkeypatch.setattr(stop_quality.proc, "run_cmd", FakeGit(ls_files_ok=False))

        result = stop_quality.changed_lines(
            self._changes(root, "a.py"),
            stop_quality.QualityPipeline.start(),
        )

        assert result is None

    def test_failed_diff_means_git_cannot_say_even_for_untracked_files(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        monkeypatch.setattr(
            stop_quality.proc,
            "run_cmd",
            FakeGit(tracked=("a.py",), diff_ok=False),
        )

        result = stop_quality.changed_lines(
            self._changes(root, "a.py", "new.py"),
            stop_quality.QualityPipeline.start(),
        )

        assert result is None

    def test_exhausted_pipeline_deadline_means_git_cannot_say(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        monkeypatch.setattr(stop_quality.proc, "run_cmd", FakeGit())
        pipeline = stop_quality.QualityPipeline.start(timeout=50, clock=iter([0.0, 100.0]).__next__)

        result = stop_quality.changed_lines(self._changes(root, "a.py"), pipeline)

        assert result is None
        assert pipeline.advisories == [
            "git ls-files: skipped because the pipeline deadline was exhausted"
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

    def test_finding_on_a_changed_line_is_near(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        target = root / "m.py"

        report = stop_quality.classify(
            [_located(root, target, 100)],
            {target: frozenset({100})},
            [],
        )

        assert len(report.near) == 1
        assert report.distant == ()

    def test_untracked_file_is_changed_throughout(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        target = root / "new.py"

        report = stop_quality.classify([_located(root, target, 1, 5000)], {target: None}, [])

        assert len(report.near) == 2
        assert report.distant == ()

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
        target = root / "m.py"

        report = stop_quality.classify(
            [_unplaced(root, "config is broken", tool="pyrefly")],
            {target: None},
            [],
        )

        assert report.near == ()
        assert report.distant == ()
        assert report.unplaced == ("pyrefly:\nconfig is broken",)
        assert not report.empty

    def test_findings_from_several_checkers_are_all_classified(self, tmp_path: Path) -> None:
        root = tmp_path.resolve()
        target = root / "m.py"

        report = stop_quality.classify(
            [
                _located(root, target, 10, tool="ruff"),
                _located(root, target, 90, tool="pyrefly"),
            ],
            {target: frozenset({10})},
            [],
        )

        assert report.near == ("ruff: m.py:10: F401 unused 10",)
        assert report.distant == ("pyrefly: m.py:90: F401 unused 90",)

    def test_finding_outside_the_checker_root_is_rendered_with_its_full_path(
        self,
        tmp_path: Path,
    ) -> None:
        root = (tmp_path / "project").resolve()
        outside = (tmp_path / "elsewhere").resolve() / "m.py"
        result = _located(root, outside, 1)

        report = stop_quality.classify([result], {outside: None}, [])

        assert report.near == (f"ruff: {outside.as_posix()}:1: F401 unused 1",)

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

        assert reason.startswith(
            "[stop-quality] The project's checks report 2 finding(s) within 25"
        )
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
        distant_at = reason.index("further than 25 lines from the lines this session changed")
        unplaced_at = reason.index("Checker output that names no line")
        advisory_at = reason.index("Some quality checks did not complete")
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
            "[stop-quality] No checker finding lies within 25 lines of the lines this session "
            "changed.",
        )

    def test_advisory_says_changed_lines_are_unknown_when_git_could_not_tell(
        self,
        tmp_path: Path,
    ) -> None:
        root = tmp_path.resolve()
        report = stop_quality.classify([_located(root, root / "m.py", 1)], None, [])

        message = stop_quality.render_advisory_message(report)

        assert message.startswith("[stop-quality] Quality checks on the files this session edited")
        assert "Git could not say which lines this session changed" in message
        assert "further than 25 lines" not in message
        assert "(not blocking)" in message


class TestEvaluateStop:
    @staticmethod
    def _gate(
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
        *,
        found: tuple[int, ...] = (1,),
        changed: frozenset[int] | None = frozenset({1}),
    ) -> tuple[Path, GateProbe]:
        repo, target = _edited_file(tmp_path, state)
        results = [_located(repo, target, *found)] if found else []
        probe = GateProbe(results=results, changed={target.resolve(): changed})
        return target, _install_gate(monkeypatch, probe)

    @staticmethod
    def _stop(
        state: session_state.SessionState,
        target: Path,
        *,
        continuing: bool,
    ) -> stop_quality.Block | stop_quality.Context | None:
        return stop_quality.evaluate_stop(state, target.parent, continuing=continuing)

    @staticmethod
    def _rewrite(target: Path, version: int) -> None:
        target.write_text("x = 1\n" * (version + 2), encoding="utf-8")

    def test_near_finding_blocks_with_the_first_attempt(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)

        block = _as_block(self._stop(state, target, continuing=False))

        assert "block 1 of at most 3" in block.reason
        assert "changed.py:1:" in block.reason
        assert state.counter(CHAIN_COUNTER) == 1

    def test_fourth_stop_on_the_same_unfixed_change_ends_the_turn_with_findings_unresolved(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)

        attempts = [_as_block(self._stop(state, target, continuing=False)).reason for _ in range(3)]
        fourth = _as_context(self._stop(state, target, continuing=False))

        for number, reason in enumerate(attempts, start=1):
            assert f"block {number} of at most 3" in reason
        assert "unresolved" in fourth.message
        assert "- ruff: changed.py:1: F401 unused 1" in fourth.message

    def test_unresolved_findings_are_not_repeated_on_later_stops_of_the_same_change(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state)
        for _ in range(3):
            _as_block(self._stop(state, target, continuing=False))
        _as_context(self._stop(state, target, continuing=False))
        runs_before = probe.lint_runs

        assert self._stop(state, target, continuing=False) is None
        assert probe.lint_runs == runs_before

    def test_fourth_block_in_one_turn_is_refused_even_though_each_attempt_edits_the_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)
        outcomes: list[stop_quality.Block | stop_quality.Context | None] = []

        for version in range(4):
            self._rewrite(target, version)
            outcomes.append(self._stop(state, target, continuing=version > 0))

        reasons = [_as_block(outcome).reason for outcome in outcomes[:3]]
        assert "block 1 of at most 3" in reasons[0]
        assert "block 2 of at most 3" in reasons[1]
        assert "block 3 of at most 3" in reasons[2]
        assert "unresolved" in _as_context(outcomes[3]).message

    def test_new_turn_resets_the_chain_and_blocks_again(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)
        for version in range(3):
            self._rewrite(target, version)
            _as_block(self._stop(state, target, continuing=version > 0))
        self._rewrite(target, 3)
        assert isinstance(self._stop(state, target, continuing=True), stop_quality.Context)

        self._rewrite(target, 4)
        block = _as_block(self._stop(state, target, continuing=False))

        assert "block 1 of at most 3" in block.reason
        assert state.counter(CHAIN_COUNTER) == 1

    def test_continuing_turn_keeps_counting_where_the_chain_stood(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)
        state.set_counter(CHAIN_COUNTER, 2)

        block = _as_block(self._stop(state, target, continuing=True))

        assert "block 3 of at most 3" in block.reason
        assert state.counter(CHAIN_COUNTER) == 3

    def test_a_new_turn_forgets_the_chain_but_not_the_per_change_count(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)
        _as_block(self._stop(state, target, continuing=False))
        _as_block(self._stop(state, target, continuing=False))

        block = _as_block(self._stop(state, target, continuing=False))

        assert "block 3 of at most 3" in block.reason

    def test_per_change_count_does_not_carry_to_an_edited_file(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)
        for _ in range(3):
            _as_block(self._stop(state, target, continuing=False))
        self._rewrite(target, 1)

        block = _as_block(self._stop(state, target, continuing=False))

        assert "block 1 of at most 3" in block.reason

    def test_stop_hook_not_active_resets_the_chain_even_without_edits(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        state.set_counter(CHAIN_COUNTER, 3)

        assert stop_quality.evaluate_stop(state, _repo(tmp_path), continuing=False) is None
        assert state.counter(CHAIN_COUNTER) == 0

    def test_continuing_does_not_reset_the_chain_without_edits(
        self,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        state.set_counter(CHAIN_COUNTER, 3)

        assert stop_quality.evaluate_stop(state, _repo(tmp_path), continuing=True) is None
        assert state.counter(CHAIN_COUNTER) == 3

    def test_distant_finding_never_blocks_and_never_counts(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state, found=(80,))

        context = _as_context(self._stop(state, target, continuing=False))

        assert "(not blocking)" in context.message
        assert state.counter(CHAIN_COUNTER) == 0

    def test_checker_output_without_a_line_never_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target = _edited_file(tmp_path, state)
        probe = _install_gate(
            monkeypatch,
            GateProbe(results=[_unplaced(repo, "config is broken")], changed={}),
        )

        context = _as_context(self._stop(state, target, continuing=False))

        assert "names no line" in context.message
        assert "config is broken" in context.message
        assert state.counter(CHAIN_COUNTER) == 0
        assert probe.diff_runs == 0

    def test_unknown_changed_lines_never_block_and_say_so(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo, target = _edited_file(tmp_path, state)
        _install_gate(monkeypatch, GateProbe(results=[_located(repo, target, 1)], changed=None))

        context = _as_context(self._stop(state, target, continuing=False))

        assert "Git could not say which lines this session changed" in context.message
        assert state.counter(CHAIN_COUNTER) == 0

    def test_untracked_file_is_changed_throughout_so_a_far_finding_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state, found=(500,), changed=None)

        block = _as_block(self._stop(state, target, continuing=False))

        assert "changed.py:500:" in block.reason

    def test_changed_lines_are_asked_for_only_when_a_checker_located_something(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state, found=())

        assert self._stop(state, target, continuing=False) is None
        assert probe.diff_runs == 0

    def test_clean_change_is_remembered_and_not_rechecked(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state, found=())

        assert self._stop(state, target, continuing=False) is None
        assert self._stop(state, target, continuing=False) is None
        assert probe.lint_runs == 1

    def test_blocking_change_is_checked_again_on_every_stop(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state)

        _as_block(self._stop(state, target, continuing=False))
        _as_block(self._stop(state, target, continuing=False))

        assert probe.lint_runs == 2

    def test_fixing_the_finding_lets_the_turn_end_quietly(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state)
        _as_block(self._stop(state, target, continuing=False))
        probe.results = []
        self._rewrite(target, 1)

        assert self._stop(state, target, continuing=True) is None

    def test_incomplete_checks_are_reported_once_and_the_change_is_rechecked_next_time(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state, found=())
        probe.advisories = ["ruff (x): timed out after 30s"]

        first = _as_context(self._stop(state, target, continuing=False))
        second = self._stop(state, target, continuing=False)

        assert "did not complete" in first.message
        assert "- ruff (x): timed out after 30s" in first.message
        assert second is None
        assert probe.lint_runs == 2

    def test_incomplete_checks_accompany_a_block(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, probe = self._gate(monkeypatch, tmp_path, state)
        probe.advisories = ["ruff (x): timed out after 30s"]

        block = _as_block(self._stop(state, target, continuing=False))

        assert "- ruff (x): timed out after 30s" in block.reason

    def test_counters_are_kept_per_session(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        target, _probe = self._gate(monkeypatch, tmp_path, state)
        other_session = session_state.SessionState(state.directory.parent / "sess-2")
        other_session.record_edit(target)
        for _ in range(3):
            _as_block(self._stop(state, target, continuing=False))

        block = _as_block(
            stop_quality.evaluate_stop(other_session, target.parent, continuing=False)
        )

        assert "block 1 of at most 3" in block.reason


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def hermetic_git(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", os.devnull)
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")


@pytest.mark.usefixtures("hermetic_git")
class TestGateWithGit:
    @staticmethod
    def _init(tmp_path: Path) -> Path:
        repo = tmp_path.resolve() / "repo"
        repo.mkdir()
        _git(repo, "init", "-q")
        return repo

    @staticmethod
    def _hundred_lines(repo: Path, name: str = "m.py") -> Path:
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("".join(f"v{n} = {n}\n" for n in range(1, 101)), encoding="utf-8")
        return target

    @staticmethod
    def _commit_all(repo: Path) -> None:
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "init")

    @staticmethod
    def _change_line_50(target: Path) -> None:
        lines = target.read_text(encoding="utf-8").splitlines(keepends=True)
        lines[49] = "v50 = 'changed'\n"
        target.write_text("".join(lines), encoding="utf-8")

    @staticmethod
    def _stop(
        monkeypatch: pytest.MonkeyPatch,
        state: session_state.SessionState,
        repo: Path,
        target: Path,
        *found: int,
    ) -> stop_quality.Block | stop_quality.Context | None:
        state.record_edit(target)
        _install_gate(
            monkeypatch,
            GateProbe(results=[_located(repo, target, *found)], changed=None),
            stub_diff=False,
        )
        return stop_quality.evaluate_stop(state, repo, continuing=False)

    @pytest.mark.parametrize("line", [25, 50, 75])
    def test_finding_within_25_lines_of_the_changed_line_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
        line: int,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        self._commit_all(repo)
        self._change_line_50(target)

        block = _as_block(self._stop(monkeypatch, state, repo, target, line))

        assert f"m.py:{line}:" in block.reason

    @pytest.mark.parametrize("line", [24, 76, 100])
    def test_finding_further_than_25_lines_from_the_changed_line_does_not_block(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
        line: int,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        self._commit_all(repo)
        self._change_line_50(target)

        context = _as_context(self._stop(monkeypatch, state, repo, target, line))

        assert f"m.py:{line}:" in context.message
        assert "further than 25 lines from the lines this session changed" in context.message

    def test_near_and_distant_findings_are_split_between_the_sections(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        self._commit_all(repo)
        self._change_line_50(target)

        block = _as_block(self._stop(monkeypatch, state, repo, target, 75, 76))

        blocking, _, rest = block.reason.partition("further than 25 lines")
        assert "m.py:75:" in blocking
        assert "m.py:76:" not in blocking
        assert "m.py:76:" in rest

    def test_untracked_file_counts_as_fully_changed(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        self._commit_all(repo)
        target = self._hundred_lines(repo, "fresh.py")

        block = _as_block(self._stop(monkeypatch, state, repo, target, 1, 100))

        assert "fresh.py:1:" in block.reason
        assert "fresh.py:100:" in block.reason

    def test_staged_new_file_counts_as_fully_changed(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        (repo / "keep.txt").write_text("x\n", encoding="utf-8")
        self._commit_all(repo)
        target = self._hundred_lines(repo, "fresh.py")
        _git(repo, "add", "fresh.py")

        block = _as_block(self._stop(monkeypatch, state, repo, target, 100))

        assert "fresh.py:100:" in block.reason

    def test_tracked_file_without_changes_never_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        self._commit_all(repo)

        context = _as_context(self._stop(monkeypatch, state, repo, target, 1))

        assert "further than 25 lines" in context.message

    def test_staged_change_is_measured_against_head_like_an_unstaged_one(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        self._commit_all(repo)
        self._change_line_50(target)
        _git(repo, "add", "m.py")

        block = _as_block(self._stop(monkeypatch, state, repo, target, 60))

        assert "m.py:60:" in block.reason

    def test_changes_made_in_earlier_commits_are_not_this_sessions_lines(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        self._commit_all(repo)
        self._change_line_50(target)
        self._commit_all(repo)

        context = _as_context(self._stop(monkeypatch, state, repo, target, 50))

        assert "further than 25 lines" in context.message

    def test_repository_without_a_commit_cannot_say_which_lines_changed_so_nothing_blocks(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo)
        _git(repo, "add", "-A")

        context = _as_context(self._stop(monkeypatch, state, repo, target, 1))

        assert "Git could not say which lines this session changed" in context.message

    def test_directory_that_is_not_a_repository_cannot_say_which_lines_changed(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        plain = tmp_path.resolve() / "plain"
        plain.mkdir()
        target = self._hundred_lines(plain)

        context = _as_context(self._stop(monkeypatch, state, plain, target, 1))

        assert "Git could not say which lines this session changed" in context.message

    def test_path_with_spaces_is_measured_like_any_other(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        state: session_state.SessionState,
    ) -> None:
        repo = self._init(tmp_path)
        target = self._hundred_lines(repo, "my dir/a b.py")
        self._commit_all(repo)
        self._change_line_50(target)

        block = _as_block(self._stop(monkeypatch, state, repo, target, 50))

        assert "my dir/a b.py:50:" in block.reason
