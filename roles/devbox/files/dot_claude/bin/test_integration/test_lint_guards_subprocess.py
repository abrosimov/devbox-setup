"""Subprocess tests for the lint guard and the type-check hint.

Each test starts the hook script as Claude Code does (JSON on stdin, exit code and
stdout/stderr as the contract) and checks what the model would be shown.
"""

from __future__ import annotations

import json
import os
import stat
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


@pytest.mark.integration
class TestLintGuard:
    def test_lazy_annotation_is_blocked_with_the_decision_order_on_stderr(
        self,
        tmp_path: Path,
    ) -> None:
        result = _run_guard(tmp_path, new=f"def f(x: {ANY}) -> None: ...\n")

        assert result.returncode == 2
        assert result.stdout == ""
        assert "BLOCKED" in result.stderr
        assert "Decision order: concrete type" in result.stderr
        assert "Traceback" not in result.stderr

    def test_skip_marker_is_blocked_with_the_fix_or_delete_hint(self, tmp_path: Path) -> None:
        result = _run_guard(tmp_path, new="@pytest.mark.skip(reason='later')\ndef test_a(): ...\n")

        assert result.returncode == 2
        assert "Make the test pass or delete it" in result.stderr

    def test_suppression_without_a_reason_is_blocked_and_with_one_is_allowed(
        self,
        tmp_path: Path,
    ) -> None:
        bare = _run_guard(tmp_path / "bare", new=f"import os  {NOQA}: F401\n")
        reasoned = _run_guard(
            tmp_path / "reasoned",
            new=f"import os  {NOQA}: F401  # WHY: re-exported for plugins\n",
        )

        assert bare.returncode == 2
        assert "Lint suppression directive detected" in bare.stderr
        assert reasoned.returncode == 0
        assert reasoned.stderr == ""

    def test_object_parameter_is_accepted_with_a_warning_on_stdout(self, tmp_path: Path) -> None:
        result = _run_guard(tmp_path, new="def sink(value: object) -> None: ...\n")

        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert output["hookSpecificOutput"]["hookEventName"] == "PreToolUse"
        assert "[lint-guard]" in output["hookSpecificOutput"]["additionalContext"]
        assert "permissionDecision" not in output["hookSpecificOutput"]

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
        assert result.stderr == ""

    def test_cast_method_call_is_allowed(self, tmp_path: Path) -> None:
        result = _run_guard(tmp_path, new="value = frame.cast(int)\n")

        assert result.returncode == 0

    def test_decision_order_names_the_coded_suppression_a_genuine_escape_hatch_needs(
        self,
        tmp_path: Path,
    ) -> None:
        result = _run_guard(tmp_path, new=f"def f(x: {ANY}) -> None: ...\n")

        assert result.returncode == 2
        assert "on a coded suppression" in result.stderr
        assert "`noqa: ANN401`" in result.stderr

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

        assert weakened.returncode == 2
        assert "Lint suppression directive detected" in weakened.stderr
        assert renamed.returncode == 0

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
        assert result.stderr == ""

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

        assert adjacent.returncode == 0
        assert separated.returncode == 2
        assert ": any" in separated.stderr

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

        assert result.returncode == 2
        assert "BLOCKED" in result.stderr

    def test_multi_edit_without_a_list_of_edits_is_allowed(self, tmp_path: Path) -> None:
        payload = {
            "tool_name": "MultiEdit",
            "tool_input": {"file_path": "/repo/src/mod.py", "edits": f"x: {ANY} = 1"},
        }

        result = _run_payload(tmp_path, payload)

        assert result.returncode == 0
        assert result.stdout == ""

    def test_notebook_code_cell_is_blocked_and_markdown_cell_is_allowed(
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

        assert code.returncode == 2
        assert markdown.returncode == 0
        assert markdown.stderr == ""


FAKE_PYREFLY = (
    "#!/bin/sh\n"
    'printf \'%s\\n\' "$*" > "$FAKE_ARGS_FILE"\n'
    "printf '%s\\n' \"$FAKE_PYREFLY_OUTPUT\"\n"
    "exit 1\n"
)


def _fake_pyrefly(directory: Path) -> Path:
    directory.mkdir(parents=True)
    script = directory / "pyrefly"
    script.write_text(FAKE_PYREFLY, encoding="utf-8")
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return directory


@pytest.mark.integration
class TestTypecheckHint:
    def test_type_errors_are_reported_with_the_decision_order_hint(self, tmp_path: Path) -> None:
        project = tmp_path / "proj"
        project.mkdir()
        (project / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
        target = project / "x.py"
        target.write_text("x = 1\n", encoding="utf-8")
        args_file = tmp_path / "args.txt"
        fake_bin = _fake_pyrefly(tmp_path / "fakebin")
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
            str(target),
        ]
