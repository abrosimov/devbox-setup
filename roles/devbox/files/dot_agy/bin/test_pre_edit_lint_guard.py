from __future__ import annotations

import io
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pre_edit_lint_guard


def test_file_extension_returns_lower() -> None:
    assert pre_edit_lint_guard.file_extension("x.PY") == "py"
    assert pre_edit_lint_guard.file_extension("/tmp/foo.ts") == "ts"
    assert pre_edit_lint_guard.file_extension("no-ext") == ""
    assert pre_edit_lint_guard.file_extension("") == ""


def test_patterns_for_ext_handles_tsx_alias() -> None:
    tsx_patterns = pre_edit_lint_guard.patterns_for_ext("tsx")
    ts_patterns = pre_edit_lint_guard.patterns_for_ext("ts")
    assert tsx_patterns == ts_patterns


def test_detect_suppression_finds_noqa() -> None:
    findings = pre_edit_lint_guard.detect_suppression("x = 1  # noqa", "", is_edit=False)
    assert any(f.directive == "# noqa" for f in findings)


def test_detect_suppression_skips_when_already_present() -> None:
    findings = pre_edit_lint_guard.detect_suppression(
        "x = 1  # noqa: F401",
        "x = 0  # noqa: F401",
        is_edit=True,
    )
    assert findings == []


def test_detect_suppression_catches_eslint_disable() -> None:
    findings = pre_edit_lint_guard.detect_suppression("// eslint-disable", "", is_edit=False)
    assert any(f.directive == "eslint-disable" for f in findings)


def test_detect_suppression_catches_pyrefly_ignore() -> None:
    # Verbatim output of `pyrefly suppress`: the space before the bracket is what
    # the tool writes, so the pattern must not require `ignore[`.
    findings = pre_edit_lint_guard.detect_suppression(
        "    return None  # pyrefly: ignore [bad-return]",
        "",
        is_edit=False,
    )
    assert any(f.directive == "# pyrefly: ignore" for f in findings)


def test_detect_suppression_catches_pyrefly_unspaced_and_blanket_forms() -> None:
    # The hand-written unspaced variant and the file-level blanket are the two
    # other shapes the same directive takes.
    unspaced = pre_edit_lint_guard.detect_suppression(
        "x = 1  # pyrefly:ignore[bad-assignment]",
        "",
        is_edit=False,
    )
    blanket = pre_edit_lint_guard.detect_suppression(
        "# pyrefly: ignore-errors\n",
        "",
        is_edit=False,
    )
    assert any(f.directive == "# pyrefly: ignore" for f in unspaced)
    assert any(f.directive == "# pyrefly: ignore" for f in blanket)


def test_is_self_referential_covers_only_the_guard_and_its_test() -> None:
    assert pre_edit_lint_guard.is_self_referential("/repo/bin/pre_edit_lint_guard.py")
    assert pre_edit_lint_guard.is_self_referential("/repo/bin/test_pre_edit_lint_guard.py")
    assert not pre_edit_lint_guard.is_self_referential("/repo/bin/bash_decision_gate.py")
    assert not pre_edit_lint_guard.is_self_referential("/repo/bin/pre_bash_toolchain_guard.py")
    assert not pre_edit_lint_guard.is_self_referential("")


def test_detect_lazy_types_python_any() -> None:
    findings = pre_edit_lint_guard.detect_lazy_types("def f() -> Any: ...", "", "py", is_edit=False)
    assert findings


def test_detect_lazy_types_typescript_any() -> None:
    findings = pre_edit_lint_guard.detect_lazy_types("const x: any = 1", "", "ts", is_edit=False)
    assert findings


def test_detect_lazy_types_go_empty_interface() -> None:
    findings = pre_edit_lint_guard.detect_lazy_types("var x interface{}", "", "go", is_edit=False)
    assert findings


def test_detect_lazy_types_skips_when_in_old_text() -> None:
    findings = pre_edit_lint_guard.detect_lazy_types(
        "def f() -> Any: pass",
        "def f() -> Any: ...",
        "py",
        is_edit=True,
    )
    assert findings == []


def test_main_allows_unknown_tool(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {"tool_name": "Bash", "tool_input": {"command": "# noqa"}}

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""


def test_main_blocks_suppression(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {
        "tool_name": "Write",
        "tool_input": {"file_path": "/tmp/x.py", "content": "import os  # noqa: F401"},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.denied, run
    assert "Lint suppression" in run.reason


def test_main_allows_suppression_literal_in_the_guards_own_source(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A pattern entry necessarily contains the directive it blocks, so without
    # the exemption the list could never gain another entry.
    payload = {
        "tool_name": "Write",
        "tool_input": {
            "file_path": "/repo/bin/pre_edit_lint_guard.py",
            "content": '_sup(r"# pyrefly:\\s*ignore", "Python", "# pyrefly: ignore"),',
        },
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""


def test_main_allows_suppression_literal_in_the_guards_own_test(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {
        "tool_name": "Write",
        "tool_input": {
            "file_path": "/repo/bin/test_pre_edit_lint_guard.py",
            "content": 'assert detect("x  # pyrefly: ignore [bad-return]")',
        },
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""


def test_main_still_blocks_suppression_in_a_sibling_file(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # The exemption is keyed on the two file names, not on the directory they
    # live in: the guards alongside this one stay covered.
    payload = {
        "tool_name": "Write",
        "tool_input": {
            "file_path": "/repo/bin/bash_decision_gate.py",
            "content": "x = 1  # pyrefly: ignore [bad-assignment]",
        },
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.denied, run
    assert "Lint suppression" in run.reason


def test_main_blocks_lazy_typing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {
        "tool_name": "Write",
        "tool_input": {"file_path": "/tmp/x.py", "content": "def f() -> Any: pass"},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.denied, run
    assert "Lazy typing" in run.reason


def test_self_referential_exemption_does_not_cover_lazy_typing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Only the suppression check is exempted. Nothing about maintaining the
    # pattern list requires the guard's own source to carry lazy annotations.
    payload = {
        "tool_name": "Write",
        "tool_input": {
            "file_path": "/repo/bin/pre_edit_lint_guard.py",
            "content": "def f() -> Any: pass",
        },
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.denied, run
    assert "Lazy typing" in run.reason


def test_main_allows_clean_edit(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {
        "tool_name": "Edit",
        "tool_input": {"file_path": "/tmp/x.py", "old_string": "x = 1", "new_string": "x: int = 1"},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""


@dataclass(frozen=True)
class GuardRun:
    code: int
    stdout: str
    stderr: str

    @property
    def decision(self) -> str | None:
        return self._payload.get("decision") if self.stdout else None

    @property
    def reason(self) -> str:
        return self._payload.get("reason", "") if self.stdout else ""

    @property
    def denied(self) -> bool:
        return self.code == 0 and self.stderr == "" and self.decision == "deny"

    @property
    def permitted(self) -> bool:
        return self.code == 0 and self.stderr == "" and self.decision in {None, "allow"}

    @property
    def _payload(self) -> dict[str, str]:
        parsed: dict[str, str] = json.loads(self.stdout)
        return parsed


def _run_raw(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    raw: str,
) -> GuardRun:
    monkeypatch.setattr(sys, "stdin", io.StringIO(raw))
    code = pre_edit_lint_guard.main()
    captured = capsys.readouterr()
    return GuardRun(code=code, stdout=captured.out, stderr=captured.err)


def _guard(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    new: str,
    old: str | None = None,
    path: str = "/repo/src/mod.py",
) -> GuardRun:
    payload: dict[str, str | dict[str, str]]
    if old is None:
        payload = {"tool_name": "Write", "tool_input": {"file_path": path, "content": new}}
    else:
        payload = {
            "tool_name": "Edit",
            "tool_input": {"file_path": path, "old_string": old, "new_string": new},
        }
    return _run_raw(monkeypatch, capsys, json.dumps(payload))


def _multi_edit(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *pairs: tuple[str, str],
    path: str = "/repo/src/mod.py",
) -> GuardRun:
    edits = [{"old_string": old, "new_string": new} for old, new in pairs]
    payload = {"tool_name": "MultiEdit", "tool_input": {"file_path": path, "edits": edits}}
    return _run_raw(monkeypatch, capsys, json.dumps(payload))


def _notebook_cell(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    source: str,
    *,
    cell_type: str | None = "code",
    path: str = "/repo/nb.ipynb",
) -> GuardRun:
    tool_input = {"notebook_path": path, "new_source": source}
    if cell_type is not None:
        tool_input["cell_type"] = cell_type
    payload = {"tool_name": "NotebookEdit", "tool_input": tool_input}
    return _run_raw(monkeypatch, capsys, json.dumps(payload))


ANY = "Any"
COMMENT_MARKER = {".py": "#", ".go": "//", ".ts": "//", ".tsx": "//", ".js": "//"}
DICT_DIRECTIVE = "dict[str, object] / Mapping[str, object]"

BLOCKED_ADDED_LINES = [
    pytest.param(f"def f(x: {ANY}) -> None: ...", ".py", f": {ANY}", id="py-parameter-any"),
    pytest.param(f"def f() -> {ANY}: ...", ".py", f"-> {ANY}", id="py-return-any"),
    pytest.param("values: list[Any] = []", ".py", "Any in an annotation", id="py-any-in-brackets"),
    pytest.param("alias = typing.Any", ".py", "Any in an annotation", id="py-typing-dot-any"),
    pytest.param("from typing import Any", ".py", "from typing import Any", id="py-import-any"),
    pytest.param(
        "from typing import Optional, Any",
        ".py",
        "from typing import Any",
        id="py-import-any-after-another-name",
    ),
    pytest.param(
        "from typing import (Any, Optional)",
        ".py",
        "Any in an annotation",
        id="py-import-any-parenthesised",
    ),
    pytest.param("    Any,", ".py", "Any in an annotation", id="py-import-any-on-its-own-line"),
    pytest.param("value = foo(Any)", ".py", "Any in an annotation", id="py-any-as-an-argument"),
    pytest.param(f"x: {ANY} | None = 1", ".py", f": {ANY}", id="py-any-in-a-union"),
    pytest.param(f"x: {ANY}; y = 1", ".py", f": {ANY}", id="py-any-before-a-semicolon"),
    pytest.param("x: dict[str, object] = {}", ".py", DICT_DIRECTIVE, id="py-dict-str-object"),
    pytest.param(
        "x: Dict[str, object] = {}", ".py", DICT_DIRECTIVE, id="py-typing-dict-str-object"
    ),
    pytest.param(
        "def f(x: Mapping[str, object]) -> None: ...",
        ".py",
        DICT_DIRECTIVE,
        id="py-mapping-str-object",
    ),
    pytest.param(
        "x: dict[str,object] = {}",
        ".py",
        DICT_DIRECTIVE,
        id="py-dict-str-object-without-spaces",
    ),
    pytest.param("def f() -> object: ...", ".py", "-> object", id="py-return-object"),
    pytest.param("result = cast(int, value)", ".py", "cast(", id="py-cast"),
    pytest.param("result = typing.cast(int, value)", ".py", "cast(", id="py-typing-cast"),
    pytest.param("print(cast(int, value))", ".py", "cast(", id="py-cast-inside-a-call"),
    pytest.param(
        "def f(**kwargs: object) -> None: ...",
        ".py",
        "**name: object|Any",
        id="py-kwargs-object",
    ),
    pytest.param(
        f"def f(**opts: {ANY}) -> None: ...",
        ".py",
        "**name: object|Any",
        id="py-kwargs-any",
    ),
    pytest.param("handler: Callable[..., int]", ".py", "Callable[...,", id="py-callable-ellipsis"),
    pytest.param("pytest.skip('flaky')", ".py", "pytest.skip", id="py-pytest-skip"),
    pytest.param("@pytest.mark.skip(reason='x')", ".py", "pytest.mark.skip", id="py-mark-skip"),
    pytest.param("@pytest.mark.skipif(WINDOWS, reason='x')", ".py", "skipif", id="py-mark-skipif"),
    pytest.param("@pytest.mark.xfail", ".py", "xfail", id="py-mark-xfail"),
    pytest.param("pytest.xfail('x')", ".py", "xfail", id="py-pytest-xfail"),
    pytest.param("np = pytest.importorskip('numpy')", ".py", "importorskip", id="py-importorskip"),
    pytest.param(f"label = 'ok'; value: {ANY} = 1", ".py", f": {ANY}", id="py-after-a-string"),
    pytest.param(
        f'tag = "#"; value: {ANY} = 1', ".py", f": {ANY}", id="py-after-a-hash-in-a-string"
    ),
    pytest.param('t.Skip("flaky")', ".go", "t.Skip(", id="go-skip"),
    pytest.param('t.Skipf("flaky %d", n)', ".go", "t.Skip(", id="go-skipf"),
    pytest.param("t.SkipNow()", ".go", "t.Skip(", id="go-skipnow"),
    pytest.param("if testing.Short() {", ".go", "testing.Short()", id="go-testing-short"),
    pytest.param("var x interface{}", ".go", "interface{}", id="go-empty-interface"),
    pytest.param("test.skip('x', () => {});", ".js", "test.skip / it.skip", id="js-test-skip"),
    pytest.param("it.skip('x', () => {});", ".js", "test.skip / it.skip", id="js-it-skip"),
    pytest.param(
        "describe.skip('x', () => {});",
        ".js",
        "test.skip / it.skip",
        id="js-describe-skip",
    ),
    pytest.param("test.fails('x', () => {});", ".js", "test.fails", id="js-test-fails"),
    pytest.param("it.skip('x', () => {});", ".ts", "test.skip / it.skip", id="ts-it-skip"),
    pytest.param("it.skip('x', () => {});", ".tsx", "test.skip / it.skip", id="tsx-it-skip"),
    pytest.param("test.fails('x', () => {});", ".ts", "test.fails", id="ts-test-fails"),
    pytest.param("const x: any = 1;", ".ts", ": any", id="ts-annotation-any"),
    pytest.param("const y = z as any;", ".ts", "as any", id="ts-as-any"),
    pytest.param("const y = <any>z;", ".ts", "<any>", id="ts-angle-any"),
    pytest.param(
        'const u = "http://x"; const v: any = 1;',
        ".ts",
        ": any",
        id="ts-after-a-url-in-a-string",
    ),
]


@pytest.mark.parametrize(("line", "ext", "directive"), BLOCKED_ADDED_LINES)
def test_pattern_on_an_added_line_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
    directive: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=f"x = 1\n{line}\n", old="x = 1", path=f"/repo/mod{ext}")

    assert run.denied, run
    assert "BLOCKED" in run.reason
    assert directive in run.reason


@pytest.mark.parametrize(("line", "ext", "directive"), BLOCKED_ADDED_LINES)
def test_pattern_in_a_written_file_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
    directive: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.denied, run
    assert directive in run.reason


LINES_ENDING_IN_THE_MATCH = {
    "py-import-any",
    "py-import-any-after-another-name",
    "py-import-any-on-its-own-line",
}
CARRIED_OVER_LINES = [
    item for item in BLOCKED_ADDED_LINES if item.id not in LINES_ENDING_IN_THE_MATCH
]
TRAILING_COMMENT_LINES = [
    item for item in BLOCKED_ADDED_LINES if item.id in LINES_ENDING_IN_THE_MATCH
]


@pytest.mark.parametrize(("line", "ext", "directive"), CARRIED_OVER_LINES)
def test_same_text_carried_over_from_a_replaced_line_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
    directive: str,
) -> None:
    marker = COMMENT_MARKER[ext]

    run = _guard(
        monkeypatch,
        capsys,
        old=line,
        new=f"{line}  {marker} touched",
        path=f"/repo/mod{ext}",
    )

    assert run.permitted, (directive, run)
    assert run.stderr == ""


@pytest.mark.parametrize(("line", "ext", "directive"), TRAILING_COMMENT_LINES)
def test_trailing_comment_added_to_a_line_that_already_carried_the_pattern_is_not_new(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
    directive: str,
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=line,
        new=f"{line}  # touched",
        path=f"/repo/mod{ext}",
    )

    assert run.permitted, (directive, run)
    assert run.stderr == ""


def test_second_pattern_added_to_a_line_the_edit_rewrites_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=f"def f(a: {ANY}) -> None: ...",
        new=f"def f(a: {ANY}, b: {ANY}) -> None: ...",
    )

    assert run.denied, run


@pytest.mark.parametrize(("line", "ext", "directive"), BLOCKED_ADDED_LINES)
def test_a_reindented_unchanged_line_adds_nothing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
    directive: str,
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=f"{line}\nx = 1",
        new=f"if ready:\n    {line}\n    x = 1",
        path=f"/repo/mod{ext}",
    )

    assert run.permitted, (directive, run)


@pytest.mark.parametrize(
    ("old", "new", "ext"),
    [
        pytest.param(
            f"def f(a: {ANY}) -> None: ...",
            f"def g(a: {ANY}) -> None: ...",
            ".py",
            id="py-rename",
        ),
        pytest.param(f"x: {ANY} = 1", f"y: {ANY} = 1", ".py", id="py-renamed-variable"),
        pytest.param("t.Skip('a')", "t.Skip('b')", ".go", id="go-skip-message-edited"),
        pytest.param("it.skip('a', f);", "it.skip('b', f);", ".js", id="js-skip-title-edited"),
        pytest.param("const a: any = 1;", "const b: any = 1;", ".ts", id="ts-any-renamed"),
    ],
)
def test_pattern_on_a_line_the_edit_rewrites_is_carried_over_not_added(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    old: str,
    new: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, old=old, new=new, path=f"/repo/mod{ext}")

    assert run.permitted, run
    assert run.stderr == ""


def test_second_occurrence_added_next_to_a_kept_line_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=f"x: {ANY} = 1",
        new=f"x: {ANY} = 1\ny: {ANY} = 2",
    )

    assert run.denied, run
    assert f": {ANY}" in run.reason


def test_replacing_a_lazy_annotation_with_a_concrete_one_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=f"def f(a: {ANY}) -> {ANY}: ...",
        new="def f(a: int) -> int: ...",
    )

    assert run.permitted, run


def test_deleting_the_lazy_line_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, old=f"x: {ANY} = 1\ny = 2", new="y = 2")

    assert run.permitted, run


IGNORED_LINES = [
    pytest.param("msg = 'from typing import Any'", ".py", id="py-single-quoted-string"),
    pytest.param(f'msg = "value: {ANY}"', ".py", id="py-double-quoted-string"),
    pytest.param(f"# value: {ANY}", ".py", id="py-comment-line"),
    pytest.param(f"x = 1  # -> {ANY} is banned here", ".py", id="py-trailing-comment"),
    pytest.param(f"    Note: {ANY} caller may retry.", ".py", id="py-any-in-prose-after-a-colon"),
    pytest.param(f'"Returns: {ANY} value"', ".py", id="py-any-in-a-bare-string-statement"),
    pytest.param(f"    # Note: {ANY} caller may retry.", ".py", id="py-any-in-prose-comment"),
    pytest.param("name = 'pytest.skip'", ".py", id="py-skip-in-a-string"),
    pytest.param("# @pytest.mark.skip", ".py", id="py-skip-in-a-comment"),
    pytest.param("msg = 'dict[str, object] is banned'", ".py", id="py-dict-in-a-string"),
    pytest.param("# result = cast(int, x)", ".py", id="py-cast-in-a-comment"),
    pytest.param('// t.Skip("x")', ".go", id="go-skip-in-a-comment"),
    pytest.param('msg := "testing.Short()"', ".go", id="go-short-in-a-string"),
    pytest.param("// var x interface{}", ".go", id="go-interface-in-a-comment"),
    pytest.param("// test.skip('x', f);", ".js", id="js-skip-in-a-comment"),
    pytest.param('const label = "it.skip";', ".ts", id="ts-skip-in-a-string"),
    pytest.param("const m = `x: any`;", ".ts", id="ts-any-in-a-template-literal"),
    pytest.param("// const x: any = 1;", ".ts", id="ts-any-in-a-comment"),
]


@pytest.mark.parametrize(("line", "ext"), IGNORED_LINES)
def test_pattern_inside_a_string_or_comment_is_ignored(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.permitted, run
    assert run.stderr == ""


@pytest.mark.parametrize(
    ("line", "ext"),
    [
        pytest.param("test.skip('x', f);", ".py", id="js-skip-in-python"),
        pytest.param('t.Skip("x")', ".py", id="go-skip-in-python"),
        pytest.param("pytest.skip('x')", ".go", id="python-skip-in-go"),
        pytest.param(f"x: {ANY} = 1", ".go", id="python-any-in-go"),
        pytest.param(f"x: {ANY} = 1", ".ts", id="python-any-in-typescript"),
        pytest.param("const x: any = 1;", ".js", id="typescript-any-in-javascript"),
        pytest.param("var x interface{}", ".py", id="go-interface-in-python"),
        pytest.param(f"x: {ANY} = 1", ".md", id="python-any-in-markdown"),
        pytest.param("pytest.skip('x')", "", id="python-skip-without-an-extension"),
    ],
)
def test_patterns_apply_only_to_the_language_of_the_file(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.permitted, run


@pytest.mark.parametrize(
    "line",
    [
        "value = frame.cast(int)",
        "value = self.cast(raw)",
        "value = np.asarray(y).cast(t)",
        "value = broadcast(x)",
        "value = forecast(z)",
        "value = t.cast(int, raw)",
    ],
)
def test_cast_as_a_method_or_part_of_another_name_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line)

    assert run.permitted, run


@pytest.mark.parametrize(
    "line",
    [
        "x: Anything = 1",
        "many_any: int = 1",
        "Any_value: int = 1",
        "x: dict[str, int] = {}",
        "x: dict[str, object | None] = {}",
        "handler: Callable[[int], str]",
        "handler: Callable[P, int]",
        "def f(**kwargs: int) -> None: ...",
        "x = pytest.param(1, id='a')",
        "@pytest.mark.parametrize('a', [1])",
    ],
)
def test_near_misses_of_the_blocked_patterns_are_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line)

    assert run.permitted, run


ALLOWED_SUPPRESSIONS = [
    pytest.param(
        "import os  # noqa: F401  # WHY: re-exported for plugins",
        ".py",
        id="noqa-with-why",
    ),
    pytest.param(
        "x = 1  # noqa: E501, F401  # WHY: generated", ".py", id="noqa-two-codes-with-why"
    ),
    pytest.param(
        "import os  # noqa: F401  # TEMP: https://github.com/org/repo/issues/12",
        ".py",
        id="noqa-with-temp-url",
    ),
    pytest.param(
        "x = f()  # pyrefly: ignore[bad-assignment]  # WHY: vendor stub is wrong",
        ".py",
        id="pyrefly-with-why",
    ),
    pytest.param(
        "x = f()  # pyrefly: ignore [bad-assignment]  # WHY: vendor stub is wrong",
        ".py",
        id="pyrefly-spaced-bracket-with-why",
    ),
    pytest.param(
        "x = f()  # pyrefly: ignore[bad-assignment, bad-return]  # WHY: vendor stub is wrong",
        ".py",
        id="pyrefly-two-codes-with-why",
    ),
    pytest.param(
        "x = f()  # type: ignore[arg-type]  # WHY: stub gap",
        ".py",
        id="type-ignore-with-why",
    ),
    pytest.param(
        "x = f()  # type: ignore[arg-type]  # TEMP: https://example.com/issues/1",
        ".py",
        id="type-ignore-with-temp-url",
    ),
    pytest.param(
        "defer f.Close() //nolint:errcheck // WHY: best-effort cleanup",
        ".go",
        id="nolint-with-why",
    ),
    pytest.param(
        "f() //nolint:errcheck,gosec // WHY: audited call",
        ".go",
        id="nolint-two-linters-with-why",
    ),
    pytest.param(
        "f() //nolint:errcheck // TEMP: https://github.com/org/repo/issues/3",
        ".go",
        id="nolint-with-temp-url",
    ),
    pytest.param(
        "// eslint-disable-next-line @typescript-eslint/no-explicit-any -- WHY: vendor type",
        ".ts",
        id="eslint-next-line-with-why",
    ),
    pytest.param(
        "// eslint-disable-next-line no-console, no-var -- WHY: legacy bootstrap",
        ".js",
        id="eslint-next-line-two-rules-with-why",
    ),
    pytest.param(
        "// eslint-disable-next-line no-console -- TEMP: https://github.com/org/repo/issues/4",
        ".js",
        id="eslint-next-line-with-temp-url",
    ),
]


@pytest.mark.parametrize(("line", "ext"), ALLOWED_SUPPRESSIONS)
def test_suppression_with_an_explicit_code_and_a_reason_marker_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.permitted, run
    assert run.stderr == ""


BLOCKED_SUPPRESSIONS = [
    pytest.param("import os  # noqa", ".py", id="noqa-bare"),
    pytest.param("import os  # noqa: F401", ".py", id="noqa-code-without-marker"),
    pytest.param("import os  # noqa  # WHY: because", ".py", id="noqa-marker-without-code"),
    pytest.param("import os  # noqa: F401  # WHY:", ".py", id="noqa-why-without-a-reason"),
    pytest.param("import os  # noqa: F401  # TEMP: PROJ-123", ".py", id="noqa-temp-without-a-url"),
    pytest.param(
        "import os  # noqa: F401  # TEMP: http://tracker.example/1",
        ".py",
        id="noqa-temp-with-a-plain-http-url",
    ),
    pytest.param("import os  # noqa: F401  WHY: re-export", ".py", id="noqa-marker-without-hash"),
    pytest.param("x = f()  # type: ignore", ".py", id="type-ignore-bare"),
    pytest.param("x = f()  # type: ignore  # WHY: stub gap", ".py", id="type-ignore-without-code"),
    pytest.param("x = f()  # type: ignore[arg-type]", ".py", id="type-ignore-without-marker"),
    pytest.param("x = f()  # pyrefly: ignore", ".py", id="pyrefly-bare"),
    pytest.param("x = f()  # pyrefly: ignore  # WHY: stub gap", ".py", id="pyrefly-without-code"),
    pytest.param(
        "x = f()  # pyrefly: ignore [bad-return]",
        ".py",
        id="pyrefly-spaced-code-without-marker",
    ),
    pytest.param(
        "# pyrefly: ignore-errors  # WHY: whole file",
        ".py",
        id="pyrefly-file-level-blanket",
    ),
    pytest.param("f() //nolint", ".go", id="nolint-bare"),
    pytest.param("f() //nolint // WHY: audited", ".go", id="nolint-without-linter"),
    pytest.param("f() //nolint:errcheck", ".go", id="nolint-without-marker"),
    pytest.param("// eslint-disable-next-line no-console", ".js", id="eslint-without-marker"),
    pytest.param(
        "// eslint-disable-next-line -- WHY: legacy bootstrap",
        ".js",
        id="eslint-next-line-without-rule",
    ),
    pytest.param("/* eslint-disable */", ".js", id="eslint-block-blanket"),
    pytest.param(
        "// eslint-disable no-console -- WHY: legacy bootstrap",
        ".js",
        id="eslint-file-level-even-with-why",
    ),
    pytest.param(
        "// eslint-disable-line no-console -- WHY: legacy bootstrap",
        ".js",
        id="eslint-line-form-even-with-why",
    ),
    pytest.param("// @ts-ignore", ".ts", id="ts-ignore-bare"),
    pytest.param("// @ts-ignore -- WHY: vendor type", ".ts", id="ts-ignore-even-with-why"),
    pytest.param("// @ts-expect-error -- WHY: vendor type", ".ts", id="ts-expect-error-with-why"),
    pytest.param('@SuppressWarnings("unchecked")', ".java", id="java-suppress-warnings"),
    pytest.param(
        "import os  # noqa: F401  # WHY: re-export  # type: ignore",
        ".py",
        id="allowed-form-followed-by-a-bare-one",
    ),
    pytest.param(
        "x = f()  # type: ignore  # noqa: F401  # WHY: re-export",
        ".py",
        id="bare-form-followed-by-an-allowed-one",
    ),
]


@pytest.mark.parametrize(("line", "ext"), BLOCKED_SUPPRESSIONS)
def test_suppression_without_a_code_or_a_reason_marker_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


def test_reason_marker_on_a_different_line_does_not_count(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new="# WHY: external API\nimport os  # noqa: F401\n")

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


def test_blocked_suppression_message_lists_the_accepted_forms(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new="import os  # noqa")

    assert "WHY: <reason>" in run.reason
    assert "TEMP: <https URL" in run.reason
    assert "eslint-disable-next-line" in run.reason
    assert "//nolint:<linter>" in run.reason


def test_bare_suppression_carried_over_from_a_replaced_line_is_not_new(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, old="x = 1  # noqa", new="y = 1  # noqa")

    assert run.permitted, run


def test_bare_suppression_added_to_a_line_that_had_none_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, old="x = 1", new="x = 1  # noqa")

    assert run.denied, run


EXEMPT_BY_SUPPRESSION = [
    pytest.param(
        f"x: {ANY} = load()  # pyrefly: ignore[bad-assignment]  # WHY: untyped vendor API",
        ".py",
        id="any-annotation",
    ),
    pytest.param(
        f"def f() -> {ANY}: ...  # noqa: ANN401  # WHY: plugin hook returns anything",
        ".py",
        id="any-return",
    ),
    pytest.param(
        "result = cast(int, value)  # type: ignore[redundant-cast]  # WHY: stub is wrong",
        ".py",
        id="cast",
    ),
    pytest.param(
        "x: dict[str, object] = {}  # noqa: ANN401  # WHY: wire format is open",
        ".py",
        id="dict-str-object",
    ),
    pytest.param(
        "@pytest.mark.skip(reason='x')  # noqa: PT004  # TEMP: https://github.com/org/repo/issues/9",
        ".py",
        id="pytest-skip",
    ),
    pytest.param(
        't.Skip("needs a tty") //nolint:staticcheck // WHY: platform gap',
        ".go",
        id="go-skip",
    ),
    pytest.param(
        "const x: any = 1; // eslint-disable-next-line no-var -- WHY: vendor type",
        ".ts",
        id="ts-any",
    ),
]


@pytest.mark.parametrize(("line", "ext"), EXEMPT_BY_SUPPRESSION)
def test_line_with_an_allowed_suppression_is_exempt_from_the_typing_and_skip_checks(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.permitted, run
    assert run.stderr == ""


def test_allowed_suppression_does_not_exempt_the_next_line(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new=f"import os  # noqa: F401  # WHY: re-export\nvalue: {ANY} = 1\n",
    )

    assert run.denied, run
    assert f": {ANY}" in run.reason


def _warning_context(run: GuardRun) -> str:
    payload: dict[str, str] = json.loads(run.stdout)
    assert set(payload) == {"decision", "reason"}
    assert payload["decision"] == "allow"
    return payload["reason"]


@pytest.mark.parametrize(
    ("content", "flagged"),
    [
        pytest.param("def f(x: object) -> None: ...", "def f(x: object)", id="plain-parameter"),
        pytest.param(
            "async def f(self, x: object = None) -> None: ...",
            "async def f(self, x: object = None)",
            id="async-with-a-default",
        ),
        pytest.param("def f(*args: object) -> None: ...", "def f(*args: object)", id="star-args"),
        pytest.param(
            "def f(\n    a: int,\n    b: object,\n) -> None:\n    ...",
            "b: object,",
            id="multi-line-signature",
        ),
        pytest.param(
            "def __lt__(self, other: object) -> bool: ...",
            "def __lt__(self, other: object)",
            id="other-dunder-is-not-exempt",
        ),
        pytest.param(
            "class C:\n    def __eq__(self, other: object) -> bool: ...\n"
            "    def helper(self, x: object) -> None: ...",
            "def helper(self, x: object)",
            id="exempt-neighbour-does-not-shield-a-helper",
        ),
    ],
)
def test_object_parameter_warns_without_blocking(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    content: str,
    flagged: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=content)

    assert run.decision == "allow"
    assert run.permitted, run
    context = _warning_context(run)
    assert "[lint-guard]" in context
    assert flagged in context
    assert "Decision order: concrete type" in context
    assert "on a coded suppression" in context


@pytest.mark.parametrize("name", ["__eq__", "__ne__", "__contains__"])
def test_object_parameter_is_accepted_silently_in_the_comparison_dunders(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    name: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=f"def {name}(self, other: object) -> bool: ...")

    assert run.permitted, run
    assert run.stdout == ""


@pytest.mark.parametrize("name", ["__eq__", "__ne__", "__contains__"])
def test_object_parameter_on_a_continuation_line_of_a_dunder_is_accepted_silently(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    name: str,
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new=f"def {name}(\n    self,\n    other: object,\n) -> bool:\n    return False",
    )

    assert run.permitted, run
    assert run.stdout == ""


@pytest.mark.parametrize(
    ("content", "ext"),
    [
        pytest.param("def f(x: int) -> None: ...", ".py", id="concrete-parameter"),
        pytest.param("value: object = 3", ".py", id="annotated-assignment-in-a-body"),
        pytest.param("# def f(x: object) -> None: ...", ".py", id="in-a-comment"),
        pytest.param("msg = 'def f(x: object) -> None'", ".py", id="in-a-string"),
        pytest.param("function f(x: object) {}", ".ts", id="typescript-is-not-python"),
        pytest.param("func f(x object) {}", ".go", id="go-is-not-python"),
    ],
)
def test_no_object_parameter_warning_for_other_text(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    content: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=content, path=f"/repo/mod{ext}")

    assert run.permitted, run
    assert run.stdout == ""


def test_object_parameter_carried_over_from_a_replaced_line_does_not_warn(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old="def f(x: object) -> None: ...",
        new="def g(x: object) -> None: ...",
    )

    assert run.permitted, run
    assert run.stdout == ""


def test_object_parameter_added_by_an_edit_warns(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old="def f(x: int) -> None: ...",
        new="def f(x: object) -> None: ...",
    )

    assert run.permitted, run
    assert "def f(x: object)" in _warning_context(run)


def test_object_parameter_on_a_line_with_an_allowed_suppression_does_not_warn(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new="def sink(x: object) -> None: ...  # noqa: ANN401  # WHY: accepts anything",
    )

    assert run.permitted, run
    assert run.stdout == ""


def test_a_blocking_pattern_wins_over_the_object_parameter_warning(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new=f"def f(x: object, y: {ANY}) -> None: ...")

    assert run.denied, run
    assert run.stdout.count('"decision"') == 1
    assert "[lint-guard]" not in run.stdout
    assert set(json.loads(run.stdout)) == {"decision", "reason"}


def test_a_block_is_one_json_object_with_exit_zero_and_nothing_on_stderr(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new=f"def f(x: {ANY}) -> None: ...")

    assert run.code == 0
    assert run.stderr == ""
    payload: dict[str, str] = json.loads(run.stdout)
    assert set(payload) == {"decision", "reason"}
    assert payload["decision"] == "deny"
    assert payload["reason"].startswith("BLOCKED: Lazy typing or test-skip pattern detected")


def test_a_suppression_block_carries_the_whole_message_as_the_reason(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new="import os  # noqa")

    payload: dict[str, str] = json.loads(run.stdout)
    assert payload["decision"] == "deny"
    assert payload["reason"].startswith(
        "BLOCKED: Lint suppression directive detected: # noqa (Python). "
    )
    assert "`# noqa: <CODE>  # WHY: <reason>`" in payload["reason"]
    assert payload["reason"].endswith("\n")


def test_a_suppression_block_wins_over_the_lazy_typing_block(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new=f"x: {ANY} = load()  # noqa")

    assert run.denied, run
    assert run.stdout.count('"decision"') == 1
    assert "Lint suppression directive detected" in run.reason
    assert "Lazy typing" not in run.reason


def test_the_object_parameter_warning_is_an_allow_decision_with_the_message_as_the_reason(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new="def sink(x: object) -> None: ...")

    assert run.code == 0
    assert run.stderr == ""
    payload: dict[str, str] = json.loads(run.stdout)
    assert payload["decision"] == "allow"
    assert payload["reason"].startswith("[lint-guard] Parameter typed `object`")


TYPING_HINT_LINES = [
    f"def f(x: {ANY}) -> None: ...",
    f"def f() -> {ANY}: ...",
    "from typing import Any",
    "x: dict[str, object] = {}",
    "def f() -> object: ...",
    "y = cast(int, v)",
    "def f(**kw: object) -> None: ...",
    "handler: Callable[..., int]",
]


@pytest.mark.parametrize("line", TYPING_HINT_LINES)
def test_typing_hint_gives_the_decision_order_and_does_not_recommend_object(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line)

    assert run.denied, run
    assert "Decision order: concrete type" in run.reason
    assert "only with `# WHY:`" in run.reason
    assert "on a coded suppression" in run.reason
    assert "`noqa: ANN401`" in run.reason
    assert "use object" not in run.reason.lower()
    assert "object or a protocol" not in run.reason.lower()


def test_typing_hint_points_to_the_accepted_suppression_forms_for_a_genuine_escape_hatch(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new=f"def f(x: {ANY}) -> None: ...")

    assert "ask the user for approval" in run.reason
    assert "WHY: <reason>" in run.reason


@pytest.mark.parametrize(
    ("line", "ext"),
    [
        ("pytest.skip('x')", ".py"),
        ("@pytest.mark.xfail", ".py"),
        ('t.Skip("x")', ".go"),
        ("it.skip('x', f);", ".js"),
    ],
)
def test_skip_hint_says_to_fix_or_delete_the_test(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(monkeypatch, capsys, new=line, path=f"/repo/mod{ext}")

    assert run.denied, run
    assert "Make the test pass or delete it" in run.reason


def test_typescript_any_hint_names_unknown_as_the_replacement(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, new="const x: any = 1;", path="/repo/mod.ts")

    assert run.denied, run
    assert "Use unknown" in run.reason


@pytest.mark.parametrize(
    ("old", "new"),
    [
        pytest.param(
            "x = 1  # noqa: E501  # WHY: url",
            "x = 1  # noqa",
            id="allowed-form-replaced-by-a-bare-one",
        ),
        pytest.param(
            "x = 1  # noqa",
            "x = 1  # noqa  # touched",
            id="text-appended-after-the-directive",
        ),
        pytest.param("x = 1  # noqa: E501", "x = 1  # noqa: F401", id="another-code"),
        pytest.param("x = f()  # type: ignore", "x = f()  # noqa", id="another-directive"),
        pytest.param("a  # noqa", "a  # noqa\nb  # noqa", id="second-copy-beside-a-kept-line"),
        pytest.param(
            "a  # noqa",
            "b  # noqa\nc  # noqa",
            id="one-removed-comment-excuses-only-one-of-two-added",
        ),
        pytest.param(
            "a  # noqa\nb = 1",
            "a  # noqa\nb = 1  # noqa",
            id="bare-comment-added-to-another-line-beside-a-kept-one",
        ),
    ],
)
def test_suppression_is_carried_over_only_when_its_whole_text_stood_on_a_removed_line(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    old: str,
    new: str,
) -> None:
    run = _guard(monkeypatch, capsys, old=old, new=new)

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


@pytest.mark.parametrize(
    ("old", "new"),
    [
        pytest.param("x = 1  # noqa", "y = 1  # noqa", id="renamed-line"),
        pytest.param(
            "a  # noqa\nb  # noqa",
            "c  # noqa\nd  # noqa",
            id="two-removed-comments-excuse-two-added",
        ),
        pytest.param("a  # noqa\nb  # noqa", "c  # noqa", id="fewer-comments-than-before"),
        pytest.param(
            "x = 1  # noqa",
            "x = 1  # noqa: E501  # WHY: url",
            id="bare-form-replaced-by-an-allowed-one",
        ),
        pytest.param("x = f()  # type: ignore", "y = f()  # type: ignore", id="other-directive"),
    ],
)
def test_suppression_whose_whole_text_stood_on_a_removed_line_is_not_new(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    old: str,
    new: str,
) -> None:
    run = _guard(monkeypatch, capsys, old=old, new=new)

    assert run.permitted, run
    assert run.stderr == ""


@pytest.mark.parametrize(
    ("old", "new", "directive"),
    [
        pytest.param(
            "x = cast(int, v)",
            "x = cast(int, cast(int, v))",
            "cast(",
            id="one-removed-cast-cannot-excuse-two-on-the-rewritten-line",
        ),
        pytest.param(
            "x = cast(int, v)",
            "y = cast(int, v)\nz = cast(str, w)",
            "cast(",
            id="one-removed-cast-cannot-excuse-two-on-two-lines",
        ),
        pytest.param(
            f"x: {ANY} = 1",
            f"x: {ANY} = 1\nx: {ANY} = 1",
            f": {ANY}",
            id="duplicating-a-line-adds-it",
        ),
        pytest.param(
            "x = cast(int, v)",
            f"def f() -> {ANY}: ...",
            f"-> {ANY}",
            id="a-removed-cast-does-not-excuse-another-pattern",
        ),
        pytest.param(
            f"x: {ANY} = 1\ny = 2",
            f"x: {ANY} = 1\ny = cast(int, v)",
            "cast(",
            id="a-kept-annotation-does-not-excuse-a-new-cast",
        ),
    ],
)
def test_lazy_patterns_are_compared_by_count_per_pattern(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    old: str,
    new: str,
    directive: str,
) -> None:
    run = _guard(monkeypatch, capsys, old=old, new=new)

    assert run.denied, run
    assert directive in run.reason


@pytest.mark.parametrize(
    ("old", "new"),
    [
        pytest.param(
            f"a: {ANY} = 1\nb: {ANY} = 2",
            f"c: {ANY} = 1\nd: {ANY} = 2",
            id="two-removed-annotations-excuse-two-added",
        ),
        pytest.param(
            "x = cast(int, cast(int, v))",
            "y = cast(int, cast(int, v))",
            id="both-casts-on-the-rewritten-line-were-there-before",
        ),
        pytest.param(
            "x = cast(int, v)\ny = cast(int, w)",
            "x = cast(int, v)",
            id="deleting-one-of-two-casts",
        ),
    ],
)
def test_lazy_patterns_that_were_there_before_are_not_new_when_the_counts_hold(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    old: str,
    new: str,
) -> None:
    run = _guard(monkeypatch, capsys, old=old, new=new)

    assert run.permitted, run
    assert run.stderr == ""


@given(removed=st.integers(min_value=0, max_value=4), added=st.integers(min_value=0, max_value=4))
def test_each_removed_suppression_excuses_exactly_one_added_one(removed: int, added: int) -> None:
    old = "\n".join(f"old{i} = 1  # noqa" for i in range(removed))
    new = "\n".join(f"new{i} = 1  # noqa" for i in range(added))

    findings = pre_edit_lint_guard.detect_suppression(new, old, is_edit=True)

    assert bool(findings) == (added > removed)


@given(removed=st.integers(min_value=0, max_value=4), added=st.integers(min_value=0, max_value=4))
def test_each_removed_lazy_annotation_excuses_exactly_one_added_one(
    removed: int,
    added: int,
) -> None:
    old = "\n".join(f"old{i}: {ANY} = 1" for i in range(removed))
    new = "\n".join(f"new{i}: {ANY} = 1" for i in range(added))

    findings = pre_edit_lint_guard.detect_lazy_types(new, old, "py", is_edit=True)

    assert bool(findings) == (added > removed)


DOCSTRING_QUOTES = '"' * 3


def test_any_in_a_sentence_of_a_docstring_is_prose_not_an_annotation(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    source = (
        "def f() -> int:\n"
        f"    {DOCSTRING_QUOTES}Summary.\n\n"
        f"    Note: {ANY} caller may retry.\n"
        f"    {DOCSTRING_QUOTES}\n"
        "    return 1\n"
    )

    run = _guard(monkeypatch, capsys, new=source)

    assert run.permitted, run
    assert run.stderr == ""


def test_prose_line_added_to_an_existing_docstring_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    old = f"    {DOCSTRING_QUOTES}Summary.\n    {DOCSTRING_QUOTES}"
    new = (
        f"    {DOCSTRING_QUOTES}Summary.\n\n"
        f"    Note: {ANY} caller may retry.\n"
        f"    {DOCSTRING_QUOTES}"
    )

    run = _guard(monkeypatch, capsys, old=old, new=new)

    assert run.permitted, run
    assert run.stderr == ""


def test_annotation_inside_a_docstring_example_is_still_judged_line_by_line(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    source = f"{DOCSTRING_QUOTES}Example:\n    x: {ANY} = 1\n{DOCSTRING_QUOTES}\n"

    run = _guard(monkeypatch, capsys, new=source)

    assert run.denied, run
    assert f": {ANY}" in run.reason


ESLINT_NEXT_LINE_WITH_WHY = (
    "// eslint-disable-next-line @typescript-eslint/no-explicit-any -- WHY: vendor"
)
ESLINT_NEXT_LINE_WITHOUT_WHY = "// eslint-disable-next-line @typescript-eslint/no-explicit-any"


@pytest.mark.parametrize(
    ("line", "ext"),
    [
        pytest.param("const x: any = 1;", ".ts", id="ts-annotation-any"),
        pytest.param("const y = z as any;", ".ts", id="ts-as-any"),
        pytest.param("const y = <any>z;", ".ts", id="ts-angle-any"),
        pytest.param("it.skip('x', () => {});", ".js", id="js-skip"),
    ],
)
def test_next_line_directive_with_a_reason_exempts_the_line_below_it(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    line: str,
    ext: str,
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new=f"{ESLINT_NEXT_LINE_WITH_WHY}\n{line}\n",
        path=f"/repo/mod{ext}",
    )

    assert run.permitted, run
    assert run.stderr == ""


def test_next_line_directive_already_above_an_edited_line_exempts_it(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=f"{ESLINT_NEXT_LINE_WITH_WHY}\nconst x = 1;",
        new=f"{ESLINT_NEXT_LINE_WITH_WHY}\nconst x: any = 1;",
        path="/repo/mod.ts",
    )

    assert run.permitted, run
    assert run.stderr == ""


def test_next_line_directive_without_a_reason_is_blocked_as_a_suppression(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new=f"{ESLINT_NEXT_LINE_WITHOUT_WHY}\nconst x: any = 1;\n",
        path="/repo/mod.ts",
    )

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


def test_next_line_directive_without_a_reason_exempts_nothing_when_it_was_already_there(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        old=f"{ESLINT_NEXT_LINE_WITHOUT_WHY}\nconst a = 1;",
        new=f"{ESLINT_NEXT_LINE_WITHOUT_WHY}\nconst x: any = 1;",
        path="/repo/mod.ts",
    )

    assert run.denied, run
    assert "Lazy typing or test-skip pattern detected" in run.reason
    assert ": any" in run.reason


def test_a_blank_line_between_the_directive_and_the_code_breaks_the_exemption(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new=f"{ESLINT_NEXT_LINE_WITH_WHY}\n\nconst x: any = 1;\n",
        path="/repo/mod.ts",
    )

    assert run.denied, run
    assert ": any" in run.reason


def test_next_line_directive_exempts_only_the_line_directly_below_it(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(
        monkeypatch,
        capsys,
        new=f"{ESLINT_NEXT_LINE_WITH_WHY}\nconst x: any = 1;\nconst y: any = 2;\n",
        path="/repo/mod.ts",
    )

    assert run.denied, run
    assert ": any" in run.reason


def test_multi_edit_checks_every_edit_for_lazy_typing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(
        monkeypatch,
        capsys,
        ("a = 1", "a = 2"),
        ("b = 1", f"b: {ANY} = 1"),
    )

    assert run.denied, run
    assert f": {ANY}" in run.reason


def test_multi_edit_checks_every_edit_for_suppressions(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(monkeypatch, capsys, ("a = 1", "a = 2"), ("b = 1", "b = 1  # noqa"))

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


def test_multi_edit_reads_the_language_from_the_file_path(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(
        monkeypatch,
        capsys,
        ("var a int", "var a interface{}"),
        path="/repo/mod.go",
    )

    assert run.denied, run
    assert "interface{}" in run.reason


def test_multi_edit_pairs_each_edit_with_its_own_old_text(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(
        monkeypatch,
        capsys,
        (f"a: {ANY} = 1", f"b: {ANY} = 1"),
        (f"c: {ANY} = 1", f"d: {ANY} = 1"),
    )

    assert run.permitted, run
    assert run.stderr == ""


def test_multi_edit_does_not_let_one_edit_excuse_what_another_adds(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(
        monkeypatch,
        capsys,
        (f"a: {ANY} = 1", "a = 1"),
        ("c = 1", f"d: {ANY} = 1"),
    )

    assert run.denied, run
    assert f": {ANY}" in run.reason


def test_multi_edit_reports_the_object_parameter_warning_without_blocking(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(
        monkeypatch, capsys, ("def f(x: int) -> None: ...", "def f(x: object) -> None: ...")
    )

    assert run.permitted, run
    assert "def f(x: object)" in _warning_context(run)


def test_multi_edit_with_no_edits_changes_nothing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _multi_edit(monkeypatch, capsys)

    assert run.permitted, run
    assert run.stdout == ""
    assert run.stderr == ""


@pytest.mark.parametrize(
    "edits",
    [
        pytest.param("oops", id="string"),
        pytest.param(None, id="null"),
        pytest.param(5, id="number"),
        pytest.param({"old_string": "x", "new_string": f"y: {ANY} = 1"}, id="a-single-edit-object"),
    ],
)
def test_multi_edit_whose_edits_is_not_a_list_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    edits: str | int | dict[str, str] | None,
) -> None:
    payload = {
        "tool_name": "MultiEdit",
        "tool_input": {"file_path": "/repo/mod.py", "edits": edits},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""
    assert run.stderr == ""


def test_multi_edit_skips_entries_that_are_not_objects_but_checks_the_others(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    edits = ["junk", 3, None, {"old_string": "", "new_string": f"y: {ANY} = 1"}]
    payload = {
        "tool_name": "MultiEdit",
        "tool_input": {"file_path": "/repo/mod.py", "edits": edits},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.denied, run
    assert f": {ANY}" in run.reason


@pytest.mark.parametrize(
    "edit",
    [
        pytest.param({"old_string": "x"}, id="no-new-string"),
        pytest.param({"old_string": "x", "new_string": 5}, id="new-string-is-a-number"),
        pytest.param({"old_string": f"x: {ANY} = 1", "new_string": ""}, id="deletion"),
    ],
)
def test_multi_edit_entry_without_new_text_adds_nothing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    edit: dict[str, str] | dict[str, str | int],
) -> None:
    payload = {
        "tool_name": "MultiEdit",
        "tool_input": {"file_path": "/repo/mod.py", "edits": [edit]},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stderr == ""


def test_notebook_code_cell_is_checked_as_python(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(monkeypatch, capsys, f"x: {ANY} = 1\n", cell_type="code")

    assert run.denied, run
    assert f": {ANY}" in run.reason


def test_notebook_cell_without_a_type_is_checked_as_python(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(monkeypatch, capsys, "result = cast(int, v)\n", cell_type=None)

    assert run.denied, run
    assert "cast(" in run.reason


def test_notebook_code_cell_with_a_bare_suppression_is_blocked(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(monkeypatch, capsys, "import os  # noqa\n")

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


def test_notebook_code_cell_with_an_allowed_suppression_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(monkeypatch, capsys, "import os  # noqa: F401  # WHY: re-export\n")

    assert run.permitted, run
    assert run.stderr == ""


def test_notebook_cell_source_counts_as_added_in_full(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(monkeypatch, capsys, f"a: {ANY} = 1\nb: {ANY} = 2\n")

    assert run.denied, run
    assert f": {ANY}" in run.reason


def test_notebook_markdown_cell_is_not_checked_for_lazy_typing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(
        monkeypatch,
        capsys,
        f"Declare it as\n\nx: {ANY} = 1\n\nand call cast(int, v)\n",
        cell_type="markdown",
    )

    assert run.permitted, run
    assert run.stderr == ""


def test_notebook_markdown_cell_is_still_checked_for_suppressions(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(
        monkeypatch,
        capsys,
        "Silence the linter with import os  # noqa\n",
        cell_type="markdown",
    )

    assert run.denied, run
    assert "Lint suppression directive detected" in run.reason


def test_notebook_code_cell_reports_the_object_parameter_warning_without_blocking(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _notebook_cell(monkeypatch, capsys, "def f(x: object) -> None: ...\n")

    assert run.permitted, run
    assert "def f(x: object)" in _warning_context(run)


def test_notebook_edit_without_new_source_changes_nothing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    payload = {
        "tool_name": "NotebookEdit",
        "tool_input": {"notebook_path": "/repo/nb.ipynb", "edit_mode": "delete", "cell_id": "c1"},
    }

    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""
    assert run.stderr == ""


def test_edit_with_an_empty_new_string_is_allowed(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run = _guard(monkeypatch, capsys, old=f"x: {ANY} = 1", new="")

    assert run.permitted, run


@pytest.mark.parametrize("tool_name", ["Read", "Bash", ""])
def test_main_leaves_other_tools_to_their_own_guards(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tool_name: str,
) -> None:
    payload = {
        "tool_name": tool_name,
        "tool_input": {"file_path": "/repo/mod.py", "new_string": f"x: {ANY} = 1"},
    }
    run = _run_raw(monkeypatch, capsys, json.dumps(payload))

    assert run.permitted, run
    assert run.stdout == ""


_safe_alphabet = st.characters(
    blacklist_categories=("Cs",),
    blacklist_characters=("\x00",),
)


@given(
    prefix=st.text(alphabet=_safe_alphabet, max_size=50),
    suffix=st.text(alphabet=_safe_alphabet, max_size=50),
    directive=st.sampled_from(
        [
            "# noqa",
            "# NOQA",
            "# noqa: F401",
            "# type: ignore",
            "# type:ignore",
            "# pyrefly: ignore [bad-return]",
            "# pyrefly:ignore[bad-return]",
            "# pyrefly: ignore-errors",
            "//nolint",
            "// nolint:errcheck",
            "@ts-ignore",
            "@ts-expect-error",
            "eslint-disable",
            "eslint-disable-next-line",
            "@SuppressWarnings",
            '@SuppressWarnings("all")',
        ]
    ),
)
def test_suppression_always_detected(prefix: str, directive: str, suffix: str) -> None:
    prefix = prefix.replace("\x00", "")
    suffix = suffix.replace("\x00", "")
    content = f"{prefix}{directive}{suffix}"
    findings = pre_edit_lint_guard.detect_suppression(content, "", is_edit=False)
    assert findings, f"missed: {directive!r} in {content!r}"


@given(content=st.text(alphabet=_safe_alphabet, max_size=200))
def test_detector_never_crashes_on_arbitrary_input(content: str) -> None:
    suppression = pre_edit_lint_guard.detect_suppression(content, "", is_edit=False)
    lazy = pre_edit_lint_guard.detect_lazy_types(content, "", "py", is_edit=False)
    assert isinstance(suppression, list)
    assert isinstance(lazy, list)


_extensions = st.sampled_from(["py", "ts", "tsx", "js", "go", "md", ""])


@given(
    text=st.text(alphabet=_safe_alphabet, max_size=200),
    ext=_extensions,
)
def test_an_edit_that_changes_nothing_adds_nothing(text: str, ext: str) -> None:
    assert pre_edit_lint_guard.detect_suppression(text, text, is_edit=True) == []
    assert pre_edit_lint_guard.detect_lazy_types(text, text, ext, is_edit=True) == []
    assert pre_edit_lint_guard.detect_object_parameters(text, text, ext, is_edit=True) == []


@given(
    text=st.text(alphabet=_safe_alphabet, max_size=200),
    ext=_extensions,
)
def test_a_write_is_an_edit_that_replaces_nothing(text: str, ext: str) -> None:
    assert pre_edit_lint_guard.detect_lazy_types(
        text, "", ext, is_edit=False
    ) == pre_edit_lint_guard.detect_lazy_types(text, "", ext, is_edit=True)
    assert pre_edit_lint_guard.detect_object_parameters(
        text, "", ext, is_edit=False
    ) == pre_edit_lint_guard.detect_object_parameters(text, "", ext, is_edit=True)


@given(
    new=st.text(alphabet=_safe_alphabet, max_size=200),
    old=st.text(alphabet=_safe_alphabet, max_size=200),
    ext=_extensions,
)
def test_detectors_never_crash_on_arbitrary_edits(new: str, old: str, ext: str) -> None:
    assert isinstance(pre_edit_lint_guard.detect_suppression(new, old, is_edit=True), list)
    assert isinstance(pre_edit_lint_guard.detect_lazy_types(new, old, ext, is_edit=True), list)
    assert isinstance(
        pre_edit_lint_guard.detect_object_parameters(new, old, ext, is_edit=True), list
    )
