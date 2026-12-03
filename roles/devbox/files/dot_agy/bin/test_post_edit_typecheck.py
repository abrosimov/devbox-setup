from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

sys.path.insert(0, str(Path(__file__).resolve().parent))

import post_edit_typecheck
from _agy_lib.proc import CmdResult

if TYPE_CHECKING:
    import pytest


def _ok() -> CmdResult:
    return CmdResult(stdout="", stderr="", returncode=0, timed_out=False)


def _fail(stdout: str) -> CmdResult:
    return CmdResult(stdout=stdout, stderr="", returncode=1, timed_out=False)


def test_pyrefly_report_returns_none_when_passes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x: int = 1\n", encoding="utf-8")
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _ok())
    assert post_edit_typecheck.pyrefly_report(target) is None


def test_pyrefly_report_invokes_check_subcommand_with_one_line_format(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x: int = 1\n", encoding="utf-8")
    captured: list[list[str]] = []

    def _record(cmd: list[str], **_kwargs: object) -> CmdResult:
        captured.append(cmd)
        return _ok()

    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", _record)
    assert post_edit_typecheck.pyrefly_report(target) is None
    assert captured == [
        [
            "uv",
            "run",
            "pyrefly",
            "check",
            "--output-format",
            "min-text",
            "--summary=none",
            str(target),
        ]
    ]


def test_pyrefly_report_filters_to_error_lines(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x = 1\n", encoding="utf-8")
    # Verbatim `pyrefly check --output-format min-text` output, plus an INFO
    # line of the kind `--summary=none` normally suppresses — the filter must
    # keep only the ERROR lines either way.
    output = (
        " INFO 2 errors\n"
        "ERROR x.py:2:12-13: Returned type `int` is not assignable to declared"
        " return type `str` [bad-return]\n"
        "ERROR x.py:5:10-17: `Literal['hello']` is not assignable to `int` [bad-assignment]\n"
    )
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(output))
    report = post_edit_typecheck.pyrefly_report(target)
    assert report is not None
    assert "pyrefly errors in x.py" in report
    assert "[bad-return]" in report
    assert "[bad-assignment]" in report
    assert "INFO" not in report


def test_pyrefly_report_truncates_above_max(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x = 1\n", encoding="utf-8")
    lines = "\n".join(
        f"ERROR x.py:{i}:1-5: Could not find name `n{i}` [unknown-name]" for i in range(15)
    )
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(lines))
    report = post_edit_typecheck.pyrefly_report(target)
    assert report is not None
    assert "and 5 more" in report


def test_pyrefly_report_ends_with_the_fix_hint_and_the_typing_decision_order(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x = 1\n", encoding="utf-8")
    output = "ERROR x.py:2:1-5: Could not find name `n` [unknown-name]\n"
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(output))

    report = post_edit_typecheck.pyrefly_report(target)

    assert report is not None
    assert "\nFix type errors. Decision order: concrete type" in report
    assert report.endswith(
        "`Any`/`cast` only with `# WHY:` on a coded suppression: a `noqa: ANN401` comment "
        "followed by `# WHY: <reason>` on the same line."
    )
    assert report.count("on a coded suppression") == 1
    assert "object` only for sinks" in report


def test_pyrefly_report_hint_does_not_tell_the_model_to_reach_for_any(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x = 1\n", encoding="utf-8")
    output = "ERROR x.py:2:1-5: Could not find name `n` [unknown-name]\n"
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(output))

    report = post_edit_typecheck.pyrefly_report(target)

    assert report is not None
    assert "instead of Any" not in report
    assert "use object" not in report.lower()


def test_pyrefly_report_keeps_the_hint_after_the_truncation_note(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    target = tmp_path / "x.py"
    target.write_text("x = 1\n", encoding="utf-8")
    lines = "\n".join(
        f"ERROR x.py:{i}:1-5: Could not find name `n{i}` [unknown-name]" for i in range(15)
    )
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(lines))

    report = post_edit_typecheck.pyrefly_report(target)

    assert report is not None
    assert report.index("... and 5 more") < report.index("Fix type errors. Decision order:")


def test_tsc_report_carries_no_python_typing_hint(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    (project / "tsconfig.json").write_text("{}", encoding="utf-8")
    target = project / "src" / "x.ts"
    target.parent.mkdir()
    target.write_text("export const x: number = 1;", encoding="utf-8")
    output = "src/x.ts(2,1): error TS2322: Type bad"
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(output))

    report = post_edit_typecheck.tsc_report(target)

    assert report is not None
    assert "Decision order" not in report


def test_pyrefly_report_skips_without_project(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    target = tmp_path / "x.py"
    target.write_text("x = 1\n", encoding="utf-8")
    monkeypatch.setattr(post_edit_typecheck.paths, "find_project_root", lambda *_a, **_k: None)
    assert post_edit_typecheck.pyrefly_report(target) is None


def test_tsc_report_filters_to_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    (project / "tsconfig.json").write_text("{}", encoding="utf-8")
    target = project / "src" / "x.ts"
    target.parent.mkdir()
    target.write_text("export const x: number = 1;", encoding="utf-8")
    output = "src/x.ts(2,1): error TS2322: Type bad\nother.ts(5,1): error TS999"
    monkeypatch.setattr(post_edit_typecheck.proc, "run_cmd", lambda *_a, **_k: _fail(output))
    report = post_edit_typecheck.tsc_report(target)
    assert report is not None
    assert "x.ts" in report
    assert "other.ts" not in report


def test_report_for_returns_none_for_unknown_ext(tmp_path: Path) -> None:
    target = tmp_path / "x.txt"
    target.write_text("hello", encoding="utf-8")
    assert post_edit_typecheck.report_for(target) is None


def test_main_writes_when_report_present(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    target = tmp_path / "x.py"
    target.write_text("x = 1", encoding="utf-8")
    monkeypatch.setattr(
        post_edit_typecheck, "report_for", lambda _p: "[typecheck] pyrefly errors in x.py:\nfoo"
    )
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            json.dumps(
                {
                    "tool_input": {"file_path": str(target)},
                }
            )
        ),
    )
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    assert post_edit_typecheck.main() == 0
    payload = json.loads(out.getvalue())
    assert "pyrefly errors" in payload["additionalContext"]


def test_main_silent_when_no_report(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    target = tmp_path / "x.py"
    target.write_text("x = 1", encoding="utf-8")
    monkeypatch.setattr(post_edit_typecheck, "report_for", lambda _p: None)
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            json.dumps(
                {
                    "tool_input": {"file_path": str(target)},
                }
            )
        ),
    )
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    assert post_edit_typecheck.main() == 0
    assert out.getvalue() == ""
