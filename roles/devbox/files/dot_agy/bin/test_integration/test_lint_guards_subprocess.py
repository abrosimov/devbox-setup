"""Subprocess tests for the lint guard, the type-check hint and the stop gate.

Each test starts the hook script as the agent does (JSON on stdin, exit code and
stdout/stderr as the contract) and checks what the model would be shown.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
from typing import TYPE_CHECKING

import pytest

from test_integration.runner import RunRequest, RunResult, run_script
from test_integration.targets import BIN_DIR

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

ANY = "Any"
NOQA = "# no" + "qa"
DOCSTRING_QUOTES = '"' * 3
ESLINT_NEXT_LINE = (
    "// es" + "lint-disable-next-line @typescript-eslint/no-explicit-any -- WHY: vendor"
)


def _run_guard(
    tmp_path: Path,
    *,
    new: str,
    old: str | None = None,
    file_path: str = "/repo/src/mod.py",
) -> RunResult:
    tool_input = {"file_path": file_path}
    if old is None:
        tool_input["content"] = new
        payload = {"tool_name": "Write", "tool_input": tool_input}
    else:
        tool_input["old_string"] = old
        tool_input["new_string"] = new
        payload = {"tool_name": "Edit", "tool_input": tool_input}
    return _run_payload(tmp_path, payload)


def _run_payload(
    tmp_path: Path,
    payload: Mapping[str, str | Mapping[str, str | Sequence[Mapping[str, str]]]],
) -> RunResult:
    request = RunRequest(
        script_path=BIN_DIR / "pre_edit_lint_guard.py",
        stdin=json.dumps(payload),
        timeout=10,
    )
    return run_script(request, tmp_path)


def _decision(result: RunResult) -> dict[str, str]:
    parsed: dict[str, str] = json.loads(result.stdout)
    return parsed


@pytest.mark.integration
class TestLintGuard:
    def test_lazy_annotation_is_denied_with_the_decision_order_as_the_reason(
        self,
        tmp_path: Path,
    ) -> None:
        result = _run_guard(tmp_path, new=f"def f(x: {ANY}) -> None: ...\n")

        assert result.returncode == 0
        assert result.stderr == ""
        decision = _decision(result)
        assert set(decision) == {"decision", "reason"}
        assert decision["decision"] == "deny"
        assert "BLOCKED" in decision["reason"]
        assert "Decision order: concrete type" in decision["reason"]
        assert "on a coded suppression" in decision["reason"]
        assert "Traceback" not in result.stdout

    def test_skip_marker_is_denied_with_the_fix_or_delete_hint(self, tmp_path: Path) -> None:
        result = _run_guard(tmp_path, new="@pytest.mark.skip(reason='later')\ndef test_a(): ...\n")

        assert result.returncode == 0
        assert _decision(result)["decision"] == "deny"
        assert "Make the test pass or delete it" in _decision(result)["reason"]

    def test_suppression_without_a_reason_is_denied_and_with_one_is_allowed(
        self,
        tmp_path: Path,
    ) -> None:
        bare = _run_guard(tmp_path / "bare", new=f"import os  {NOQA}: F401\n")
        reasoned = _run_guard(
            tmp_path / "reasoned",
            new=f"import os  {NOQA}: F401  # WHY: re-exported for plugins\n",
        )

        assert bare.returncode == 0
        assert _decision(bare)["decision"] == "deny"
        assert "Lint suppression directive detected" in _decision(bare)["reason"]
        assert reasoned.returncode == 0
        assert reasoned.stdout == ""
        assert reasoned.stderr == ""

    def test_object_parameter_is_accepted_with_an_allow_decision_carrying_the_warning(
        self,
        tmp_path: Path,
    ) -> None:
        result = _run_guard(tmp_path, new="def sink(value: object) -> None: ...\n")

        assert result.returncode == 0
        decision = _decision(result)
        assert set(decision) == {"decision", "reason"}
        assert decision["decision"] == "allow"
        assert "[lint-guard]" in decision["reason"]

    def test_a_block_wins_over_the_object_parameter_warning_with_one_object_on_stdout(
        self,
        tmp_path: Path,
    ) -> None:
        result = _run_guard(tmp_path, new=f"def sink(a: object, b: {ANY}) -> None: ...\n")

        decision = _decision(result)
        assert decision["decision"] == "deny"
        assert "[lint-guard]" not in result.stdout

    def test_object_parameter_of_an_equality_method_passes_silently(self, tmp_path: Path) -> None:
        result = _run_guard(tmp_path, new="def __eq__(self, other: object) -> bool: ...\n")

        assert result.returncode == 0
        assert result.stdout == ""

    def test_pattern_carried_over_by_an_edit_is_allowed(self, tmp_path: Path) -> None:
        result = _run_guard(
            tmp_path,
            old=f"def f(x: {ANY}) -> None: ...",
            new=f"def g(x: {ANY}) -> None: ...",
        )

        assert result.returncode == 0
        assert result.stdout == ""
        assert result.stderr == ""

    def test_cast_method_call_is_allowed(self, tmp_path: Path) -> None:
        result = _run_guard(tmp_path, new="value = frame.cast(int)\n")

        assert result.returncode == 0
        assert result.stdout == ""

    def test_suppression_is_carried_over_only_when_its_whole_text_stood_on_a_removed_line(
        self,
        tmp_path: Path,
    ) -> None:
        weakened = _run_guard(
            tmp_path / "weakened",
            old=f"x = 1  {NOQA}: E501  # WHY: url",
            new=f"x = 1  {NOQA}",
        )
        renamed = _run_guard(
            tmp_path / "renamed",
            old=f"x = 1  {NOQA}",
            new=f"y = 1  {NOQA}",
        )

        assert _decision(weakened)["decision"] == "deny"
        assert renamed.stdout == ""

    def test_prose_mentioning_any_in_a_docstring_is_not_an_annotation(
        self,
        tmp_path: Path,
    ) -> None:
        source = (
            "def f() -> int:\n"
            f"    {DOCSTRING_QUOTES}Summary.\n\n"
            f"    Note: {ANY} caller may retry.\n"
            f"    {DOCSTRING_QUOTES}\n"
            "    return 1\n"
        )

        result = _run_guard(tmp_path, new=source)

        assert result.returncode == 0
        assert result.stdout == ""

    def test_next_line_directive_exempts_the_line_below_it_and_a_blank_line_breaks_that(
        self,
        tmp_path: Path,
    ) -> None:
        adjacent = _run_guard(
            tmp_path / "adjacent",
            new=f"{ESLINT_NEXT_LINE}\nconst x: any = 1;\n",
            file_path="/repo/mod.ts",
        )
        separated = _run_guard(
            tmp_path / "separated",
            new=f"{ESLINT_NEXT_LINE}\n\nconst x: any = 1;\n",
            file_path="/repo/mod.ts",
        )

        assert adjacent.stdout == ""
        assert _decision(separated)["decision"] == "deny"

    def test_multi_edit_is_checked_edit_by_edit(self, tmp_path: Path) -> None:
        edits = [
            {"old_string": "a = 1", "new_string": "a = 2"},
            {"old_string": "b = 1", "new_string": f"b: {ANY} = 1"},
        ]
        payload = {
            "tool_name": "MultiEdit",
            "tool_input": {"file_path": "/repo/src/mod.py", "edits": edits},
        }

        result = _run_payload(tmp_path, payload)

        assert result.returncode == 0
        assert _decision(result)["decision"] == "deny"

    def test_multi_edit_without_a_list_of_edits_is_allowed(self, tmp_path: Path) -> None:
        payload = {
            "tool_name": "MultiEdit",
            "tool_input": {"file_path": "/repo/src/mod.py", "edits": f"x: {ANY} = 1"},
        }

        result = _run_payload(tmp_path, payload)

        assert result.returncode == 0
        assert result.stdout == ""

    def test_notebook_code_cell_is_denied_and_markdown_cell_is_allowed(
        self,
        tmp_path: Path,
    ) -> None:
        source = f"x: {ANY} = 1\n"
        code = _run_payload(
            tmp_path / "code",
            {
                "tool_name": "NotebookEdit",
                "tool_input": {
                    "notebook_path": "/repo/nb.ipynb",
                    "cell_type": "code",
                    "new_source": source,
                },
            },
        )
        markdown = _run_payload(
            tmp_path / "markdown",
            {
                "tool_name": "NotebookEdit",
                "tool_input": {
                    "notebook_path": "/repo/nb.ipynb",
                    "cell_type": "markdown",
                    "new_source": source,
                },
            },
        )

        assert _decision(code)["decision"] == "deny"
        assert markdown.stdout == ""


def _fake_tool(directory: Path, name: str, script: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_text(script, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return directory


FAKE_PYREFLY = (
    "#!/bin/sh\n"
    'printf \'%s\\n\' "$*" > "$FAKE_ARGS_FILE"\n'
    "printf '%s\\n' \"$FAKE_PYREFLY_OUTPUT\"\n"
    "exit 1\n"
)


@pytest.mark.integration
class TestTypecheckHint:
    def test_type_errors_are_reported_with_the_decision_order_hint(self, tmp_path: Path) -> None:
        project = tmp_path / "proj"
        project.mkdir()
        (project / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
        target = project / "x.py"
        target.write_text("x = 1\n", encoding="utf-8")
        args_file = tmp_path / "args.txt"
        fake_bin = _fake_tool(tmp_path / "fakebin", "pyrefly", FAKE_PYREFLY)
        request = RunRequest(
            script_path=BIN_DIR / "post_edit_typecheck.py",
            stdin=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(target)}}),
            env_overrides={
                "PATH": f"{fake_bin}{os.pathsep}{os.environ.get('PATH', '')}",
                "FAKE_PYREFLY_OUTPUT": "ERROR x.py:2:1-5: Could not find name `n` [unknown-name]",
                "FAKE_ARGS_FILE": str(args_file),
            },
            cwd=project,
            timeout=30,
        )

        result = run_script(request, tmp_path / "run")

        assert result.returncode == 0
        context = json.loads(result.stdout)["additionalContext"]
        assert "[typecheck] pyrefly errors in x.py" in context
        assert "x.py:2:1-5: Could not find name `n` [unknown-name]" in context
        assert "\nFix type errors. Decision order: concrete type" in context
        assert args_file.read_text(encoding="utf-8").split() == [
            "check",
            "--output-format",
            "min-text",
            "--summary=none",
            str(target),
        ]


FAKE_RUFF = (
    "#!/bin/sh\n"
    'case "$*" in\n'
    "  *--output-format*) printf '%s\\n' \"$FAKE_RUFF_OUTPUT\"; exit 1 ;;\n"
    "esac\n"
    "exit 0\n"
)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        },
    )


def _repo_with_a_changed_line(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    target = repo / "m.py"
    target.write_text("".join(f"v{n} = {n}\n" for n in range(1, 101)), encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "init")
    lines = target.read_text(encoding="utf-8").splitlines(keepends=True)
    lines[49] = "v50 = 'changed'\n"
    target.write_text("".join(lines), encoding="utf-8")
    return repo


def _stop(
    tmp_path: Path,
    repo: Path,
    ruff_output: str,
    *,
    continuing: bool = False,
    conversation_id: str = "conv-e2e",
    working_directory: Path | None = None,
    process_directory: Path | None = None,
    ruff: str = FAKE_RUFF,
) -> RunResult:
    fake_bin = _fake_tool(tmp_path / "fakebin", "ruff", ruff)
    payload = {
        "conversationId": conversation_id,
        "hook_event_name": "Stop",
        "continuationActive": continuing,
        "cwd": str(working_directory if working_directory is not None else repo),
    }
    request = RunRequest(
        script_path=BIN_DIR / "stop_quality.py",
        stdin=json.dumps(payload),
        env_overrides={
            "PATH": f"{fake_bin}{os.pathsep}{os.environ.get('PATH', '')}",
            "FAKE_RUFF_OUTPUT": ruff_output,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_SYSTEM": os.devnull,
        },
        cwd=process_directory if process_directory is not None else repo,
        timeout=60,
    )
    return run_script(request, tmp_path / "run")


@pytest.mark.integration
class TestStopGate:
    def test_finding_within_25_lines_of_the_changed_line_continues_the_agent(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _repo_with_a_changed_line(tmp_path)

        result = _stop(tmp_path, repo, "m.py:75:1: F401 `os` imported but unused")

        assert result.returncode == 0
        assert "Traceback" not in result.stderr
        output = json.loads(result.stdout)
        assert set(output) == {"decision", "reason"}
        assert output["decision"] == "continue"
        assert "m.py:75: F401 `os` imported but unused" in output["reason"]
        assert "block 1 of at most 3" in output["reason"]

    def test_finding_26_lines_away_is_reported_with_an_allow_decision(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _repo_with_a_changed_line(tmp_path)

        result = _stop(tmp_path, repo, "m.py:76:1: F401 `os` imported but unused")

        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert set(output) == {"decision", "reason"}
        assert output["decision"] == "allow"
        assert "(not blocking)" in output["reason"]

    def test_checker_output_without_a_line_is_reported_with_an_allow_decision(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _repo_with_a_changed_line(tmp_path)

        result = _stop(tmp_path, repo, "error: Failed to parse pyproject.toml")

        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert output["decision"] == "allow"
        assert "names no line" in output["reason"]
        assert "Failed to parse pyproject.toml" in output["reason"]

    def test_finding_in_an_untracked_file_is_reported_with_an_allow_decision(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _repo_with_a_changed_line(tmp_path)
        _git(repo, "add", "m.py")
        _git(repo, "commit", "-q", "-m", "second")
        (repo / "fresh.py").write_text("x = 1\n", encoding="utf-8")

        result = _stop(tmp_path, repo, "fresh.py:1:1: F401 `os` imported but unused")

        output = json.loads(result.stdout)
        assert output["decision"] == "allow"
        assert "Findings in files Git does not track" in output["reason"]
        assert "fresh.py:1: F401 `os` imported but unused" in output["reason"]

    def test_clean_change_prints_nothing(self, tmp_path: Path) -> None:
        repo = _repo_with_a_changed_line(tmp_path)

        result = _stop(tmp_path, repo, "", ruff="#!/bin/sh\nexit 0\n")

        assert result.returncode == 0
        assert result.stdout == ""
        assert "Traceback" not in result.stderr

    def test_fourth_stop_on_an_unfixed_change_ends_the_turn_with_the_findings_unresolved(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _repo_with_a_changed_line(tmp_path)
        finding = "m.py:50:1: F401 `os` imported but unused"

        outputs = [json.loads(_stop(tmp_path, repo, finding).stdout) for _ in range(4)]

        assert [output["decision"] for output in outputs] == [
            "continue",
            "continue",
            "continue",
            "allow",
        ]
        assert "block 3 of at most 3" in outputs[2]["reason"]
        assert "unresolved" in outputs[3]["reason"]

    def test_the_gate_runs_when_the_continuation_flag_is_set(self, tmp_path: Path) -> None:
        repo = _repo_with_a_changed_line(tmp_path)

        result = _stop(
            tmp_path,
            repo,
            "m.py:50:1: F401 `os` imported but unused",
            continuing=True,
        )

        assert json.loads(result.stdout)["decision"] == "continue"

    def test_conversations_are_counted_separately(self, tmp_path: Path) -> None:
        repo = _repo_with_a_changed_line(tmp_path)
        finding = "m.py:50:1: F401 `os` imported but unused"
        for _ in range(3):
            _stop(tmp_path, repo, finding, conversation_id="conv-a")

        other = json.loads(_stop(tmp_path, repo, finding, conversation_id="conv-b").stdout)

        assert other["decision"] == "continue"
        assert "block 1 of at most 3" in other["reason"]

    def test_the_agent_working_directory_in_the_payload_is_the_repository_checked(
        self,
        tmp_path: Path,
    ) -> None:
        repo = _repo_with_a_changed_line(tmp_path)
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()

        result = _stop(
            tmp_path,
            repo,
            "m.py:50:1: F401 `os` imported but unused",
            working_directory=repo,
            process_directory=elsewhere,
        )

        assert json.loads(result.stdout)["decision"] == "continue"

    def test_a_process_directory_outside_a_repository_is_silent_when_the_payload_has_none(
        self,
        tmp_path: Path,
    ) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        fake_bin = _fake_tool(tmp_path / "fakebin", "ruff", FAKE_RUFF)
        request = RunRequest(
            script_path=BIN_DIR / "stop_quality.py",
            stdin=json.dumps({"conversationId": "conv-e2e", "hook_event_name": "Stop"}),
            env_overrides={
                "PATH": f"{fake_bin}{os.pathsep}{os.environ.get('PATH', '')}",
                "FAKE_RUFF_OUTPUT": "m.py:50:1: F401 `os` imported but unused",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_SYSTEM": os.devnull,
            },
            cwd=elsewhere,
            timeout=60,
        )

        result = run_script(request, tmp_path / "run")

        assert result.returncode == 0
        assert result.stdout == ""
