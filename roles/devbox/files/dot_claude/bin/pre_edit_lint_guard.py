#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Final

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _claude_lib import hooks


@dataclass(frozen=True)
class SuppressionPattern:
    regex: re.Pattern[str]
    lang: str
    directive: str


@dataclass(frozen=True)
class LazyTypePattern:
    regex: re.Pattern[str]
    directive: str
    fix: str


@dataclass(frozen=True)
class SourceLine:
    text: str
    # Carries an allowed suppression, or follows an allowed next-line directive.
    exempt: bool


@dataclass(frozen=True)
class EditLines:
    added: tuple[SourceLine, ...]
    removed: tuple[SourceLine, ...]
    context: tuple[str, ...]


@dataclass(frozen=True)
class TextChange:
    new_text: str
    old_text: str
    is_edit: bool


def _sup(pattern: str, lang: str, directive: str) -> SuppressionPattern:
    return SuppressionPattern(re.compile(pattern, re.IGNORECASE), lang, directive)


SUPPRESSION_PATTERNS: Final[tuple[SuppressionPattern, ...]] = (
    _sup(r"//\s*nolint", "Go", "//nolint"),
    _sup(r"# noqa", "Python", "# noqa"),
    _sup(r"# type:\s*ignore", "Python", "# type: ignore"),
    # `\s*` after the colon covers both what pyrefly's own writer emits and what
    # a human hand-writes, and the absent `[` covers the file-level blanket
    # `ignore-errors` as well as the per-error bracketed form.
    _sup(r"# pyrefly:\s*ignore", "Python", "# pyrefly: ignore"),
    _sup(r"@ts-ignore", "TypeScript", "@ts-ignore"),
    _sup(r"@ts-expect-error", "TypeScript", "@ts-expect-error"),
    _sup(r"eslint-disable", "TypeScript", "eslint-disable"),
    _sup(r"@SuppressWarnings", "Java", "@SuppressWarnings"),
)

_REASON_MARKER: Final[str] = r"(?:WHY:\s*\S|TEMP:\s*https://\S+)"
# These directives cover the line below them, not their own.
ALLOWED_NEXT_LINE_PATTERNS: Final[tuple[re.Pattern[str], ...]] = (
    re.compile(
        rf"//\s*eslint-disable-next-line\s+[@\w/-]+(?:\s*,\s*[@\w/-]+)*\s+--\s*{_REASON_MARKER}",
    ),
)
ALLOWED_SUPPRESSION_PATTERNS: Final[tuple[re.Pattern[str], ...]] = (
    re.compile(rf"#\s*noqa:\s*[A-Z]+\d+(?:\s*,\s*[A-Z]+\d+)*\s+#\s*{_REASON_MARKER}"),
    re.compile(rf"#\s*pyrefly:\s*ignore\s*\[[\w-]+(?:\s*,\s*[\w-]+)*\]\s+#\s*{_REASON_MARKER}"),
    re.compile(rf"#\s*type:\s*ignore\[[\w-]+(?:\s*,\s*[\w-]+)*\]\s+#\s*{_REASON_MARKER}"),
    re.compile(rf"//nolint:[\w-]+(?:,[\w-]+)*\s+//\s*{_REASON_MARKER}"),
    *ALLOWED_NEXT_LINE_PATTERNS,
)
ALLOWED_SUPPRESSION_FORMS: Final[str] = (
    "`# noqa: <CODE>  # WHY: <reason>`, `# pyrefly: ignore[<code>]  # WHY: <reason>`, "
    "`# type: ignore[<code>]  # WHY: <reason>`, `//nolint:<linter> // WHY: <reason>`, "
    "`// eslint-disable-next-line <rule> -- WHY: <reason>`; `TEMP: <https URL of the "
    "upstream issue>` may replace `WHY: <reason>`"
)

# Every entry in SUPPRESSION_PATTERNS spells out verbatim the directive it
# blocks, so this guard's own source and its own test are the only two files that
# cannot be written while the guard watches them. Without this exemption the
# pattern list is frozen: nobody could ever add a pattern to it again, and the
# test could not pin one. Deliberately keyed on these two file names and nothing
# wider — every other file in this directory, including the other guards, stays
# covered.
SELF_REFERENTIAL_FILES: Final[frozenset[str]] = frozenset(
    {
        "pre_edit_lint_guard.py",
        "test_pre_edit_lint_guard.py",
    }
)

TYPING_DECISION_ORDER: Final[str] = (
    "Decision order: concrete type → TypedDict/Protocol/type parameter/overload → "
    "schema-generated type → `match` over a format alias → `object` only for sinks/`__eq__` "
    "→ `Any`/`cast` only with `# WHY:` on a coded suppression: a `noqa: ANN401` comment "
    "followed by `# WHY: <reason>` on the same line."
)
SKIP_MARKER_FIX: Final[str] = (
    "Make the test pass or delete it; a skipped or expected-to-fail test hides the defect."
)

_PY_ANY_IMPORT_RE: Final[re.Pattern[str]] = re.compile(
    r"from\s+typing\s+import\s+(?:[^#\n]*,\s*)?Any(?:\s*,|\s*$|\s*\))",
)
# In code, `Any` after a colon, an arrow, `(` or `=` is followed by punctuation or
# the end of the line; in prose inside a docstring it is followed by a word.
_ANY_ENDS_EXPRESSION: Final[str] = r"(?=\s*(?:[=,;:|)\]]|$))"
_PY_ANY_IN_ANNOTATION_RE: Final[re.Pattern[str]] = re.compile(
    rf"(?::|->)(?:\s*(?:[\w.]+\s*)?[\[\],|])*\s*Any\b{_ANY_ENDS_EXPRESSION}"
    r"|\[[^\]]*?\bAny\b"
    r"|\btyping\.Any\b"
    r"|\bimport\b.*\bAny\b"
    rf"|[(=]\s*Any\b{_ANY_ENDS_EXPRESSION}"
    r"|^\s*Any\s*[,)]?\s*$",
)

LAZY_TYPE_PATTERNS_BY_LANG: Final[dict[str, tuple[LazyTypePattern, ...]]] = {
    "py": (
        LazyTypePattern(
            _PY_ANY_IMPORT_RE,
            "from typing import Any",
            "Import and use specific types. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(
            re.compile(rf":\s*Any\b{_ANY_ENDS_EXPRESSION}"),
            ": Any",
            TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(
            re.compile(rf"->\s*Any\b{_ANY_ENDS_EXPRESSION}"),
            "-> Any",
            "Specify the actual return type. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(_PY_ANY_IN_ANNOTATION_RE, "Any in an annotation", TYPING_DECISION_ORDER),
        LazyTypePattern(
            re.compile(r"\b(?:dict|Dict|Mapping)\s*\[\s*str\s*,\s*object\s*\]"),
            "dict[str, object] / Mapping[str, object]",
            "Model the keys with a TypedDict or a dataclass. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(
            re.compile(r"->\s*object\b"),
            "-> object",
            "Return the type the caller receives. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(
            re.compile(r"(?<![\w.])cast\s*\(|\btyping\.cast\s*\("),
            "cast(",
            "Narrow with isinstance or `match` instead. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(
            re.compile(r"\*\*\s*\w+\s*:\s*(?:object|Any)\b"),
            "**name: object|Any",
            "Name the keyword parameters, or use Unpack[TypedDict]. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(
            re.compile(r"\bCallable\s*\[\s*\.\.\.\s*,"),
            "Callable[...,",
            "Spell out the parameters, or use a ParamSpec or a Protocol. " + TYPING_DECISION_ORDER,
        ),
        LazyTypePattern(re.compile(r"\bpytest\.skip\b"), "pytest.skip", SKIP_MARKER_FIX),
        LazyTypePattern(
            re.compile(r"\bpytest\.mark\.skip\b"),
            "pytest.mark.skip",
            SKIP_MARKER_FIX,
        ),
        LazyTypePattern(re.compile(r"\bskipif\b"), "skipif", SKIP_MARKER_FIX),
        LazyTypePattern(re.compile(r"\bxfail\b"), "xfail", SKIP_MARKER_FIX),
        LazyTypePattern(re.compile(r"\bimportorskip\b"), "importorskip", SKIP_MARKER_FIX),
    ),
    "ts": (
        LazyTypePattern(
            re.compile(r":\s*any\b(?!\s*\[)"),
            ": any",
            "Use unknown + type guard, or a specific type/interface.",
        ),
        LazyTypePattern(
            re.compile(r"\bas\s+any\b"),
            "as any",
            "Use a proper type assertion (as SpecificType) or fix the type mismatch.",
        ),
        LazyTypePattern(
            re.compile(r"<any\s*>"),
            "<any>",
            "Use a specific generic type parameter.",
        ),
    ),
    "js": (
        LazyTypePattern(
            re.compile(r"\b(?:test|it|describe)\.skip\b"),
            "test.skip / it.skip / describe.skip",
            SKIP_MARKER_FIX,
        ),
        LazyTypePattern(re.compile(r"\btest\.fails\b"), "test.fails", SKIP_MARKER_FIX),
    ),
    "go": (
        LazyTypePattern(
            re.compile(r"interface\s*\{\s*\}"),
            "interface{}",
            "Use the 'any' builtin (Go 1.18+) or preferably a concrete type/interface.",
        ),
        LazyTypePattern(re.compile(r"\bt\.Skip(?:f|Now)?\("), "t.Skip(", SKIP_MARKER_FIX),
        LazyTypePattern(re.compile(r"\btesting\.Short\(\)"), "testing.Short()", SKIP_MARKER_FIX),
    ),
}
LANGUAGE_BY_EXT: Final[dict[str, str]] = {
    "py": "py",
    "ts": "ts",
    "tsx": "ts",
    "mts": "ts",
    "cts": "ts",
    "js": "js",
    "jsx": "js",
    "mjs": "js",
    "cjs": "js",
    "go": "go",
}
# TypeScript test files use the same skip markers as JavaScript ones.
LANGUAGE_INCLUDES: Final[dict[str, tuple[str, ...]]] = {"ts": ("ts", "js")}

_DOUBLE_QUOTED_RE: Final[re.Pattern[str]] = re.compile(r'"(?:[^"\\]|\\.)*"')
_SINGLE_QUOTED_RE: Final[re.Pattern[str]] = re.compile(r"'(?:[^'\\]|\\.)*'")
_BACKTICK_QUOTED_RE: Final[re.Pattern[str]] = re.compile(r"`[^`]*`")

GUARDED_TOOLS: Final[frozenset[str]] = frozenset({"Edit", "MultiEdit", "NotebookEdit", "Write"})

OBJECT_PARAMETER_EXEMPT: Final[frozenset[str]] = frozenset({"__eq__", "__ne__", "__contains__"})
_DEF_RE: Final[re.Pattern[str]] = re.compile(r"^\s*(?:async\s+)?def\s+(?P<name>\w+)\s*\(")
_DEF_OBJECT_PARAMETER_RE: Final[re.Pattern[str]] = re.compile(r"\w\s*:\s*object\b")
_OBJECT_PARAMETER_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*\*{0,2}\w+\s*:\s*object\b\s*(?:=[^,]*)?[,)]",
)


def _text(tool_input: dict[str, object], key: str) -> str:
    value = tool_input.get(key, "")
    return value if isinstance(value, str) else ""


def _multi_edit_changes(tool_input: dict[str, object]) -> tuple[TextChange, ...]:
    match tool_input.get("edits"):
        case list() as edits:
            return tuple(
                TextChange(_text(edit, "new_string"), _text(edit, "old_string"), is_edit=True)
                for edit in edits
                if isinstance(edit, dict)
            )
        case _:
            return ()


def collect_changes(tool_name: str, tool_input: dict[str, object]) -> tuple[TextChange, ...]:
    match tool_name:
        case "Edit":
            changes = (
                TextChange(
                    _text(tool_input, "new_string"),
                    _text(tool_input, "old_string"),
                    is_edit=True,
                ),
            )
        case "MultiEdit":
            changes = _multi_edit_changes(tool_input)
        # The cell's previous source is not in the payload, so all of it counts as added.
        case "NotebookEdit":
            changes = (TextChange(_text(tool_input, "new_source"), "", is_edit=False),)
        case "Write":
            changes = (TextChange(_text(tool_input, "content"), "", is_edit=False),)
        case _:
            changes = ()
    return tuple(change for change in changes if change.new_text)


# A notebook code cell is checked as Python; a markdown cell only for suppressions.
def target_path_and_ext(tool_name: str, tool_input: dict[str, object]) -> tuple[str, str]:
    if tool_name != "NotebookEdit":
        file_path = _text(tool_input, "file_path")
        return file_path, file_extension(file_path)
    notebook_path = _text(tool_input, "notebook_path")
    return notebook_path, "" if _text(tool_input, "cell_type") == "markdown" else "py"


def allowed_suppression_spans(line: str) -> list[tuple[int, int]]:
    return [
        match.span() for pattern in ALLOWED_SUPPRESSION_PATTERNS for match in pattern.finditer(line)
    ]


def has_allowed_suppression(line: str) -> bool:
    return bool(allowed_suppression_spans(line))


def has_allowed_next_line_directive(line: str) -> bool:
    return any(pattern.search(line) for pattern in ALLOWED_NEXT_LINE_PATTERNS)


def _source_lines(lines: tuple[str, ...]) -> list[SourceLine]:
    return [
        SourceLine(
            text=line,
            exempt=has_allowed_suppression(line)
            or (index > 0 and has_allowed_next_line_directive(lines[index - 1])),
        )
        for index, line in enumerate(lines)
    ]


def _unmatched(lines: tuple[str, ...], others: tuple[str, ...]) -> tuple[SourceLine, ...]:
    available = Counter(line.strip() for line in others)
    kept: list[SourceLine] = []
    for line in _source_lines(lines):
        key = line.text.strip()
        if not key:
            continue
        if available[key] > 0:
            available[key] -= 1
        else:
            kept.append(line)
    return tuple(kept)


# A line counts as added when its text does not occur in the replaced text as
# often, so re-indenting or moving lines adds nothing, while editing or
# duplicating a line adds it.
def split_edit(new_text: str, old_text: str, *, is_edit: bool) -> EditLines:
    new_lines = tuple(new_text.splitlines())
    old_lines = tuple(old_text.splitlines()) if is_edit else ()
    return EditLines(
        added=_unmatched(new_lines, old_lines),
        removed=_unmatched(old_lines, new_lines),
        context=new_lines,
    )


def _disallowed_suppressions(line: str) -> list[tuple[SuppressionPattern, str]]:
    spans = allowed_suppression_spans(line)
    hits: list[tuple[SuppressionPattern, str]] = []
    for pattern in SUPPRESSION_PATTERNS:
        for match in pattern.regex.finditer(line):
            if not any(start <= match.start() < end for start, end in spans):
                hits.append((pattern, line[match.start() :].strip()))
                break
    return hits


def _suppression_tails(line: str) -> list[str]:
    return [
        line[match.start() :].strip()
        for pattern in SUPPRESSION_PATTERNS
        for match in pattern.regex.finditer(line)
    ]


# A suppression the edit only carries along (the same comment, word for word,
# stood on a line the edit replaced) is not a new one; each replaced comment
# carries over once.
def detect_suppression(
    new_text: str,
    old_text: str,
    *,
    is_edit: bool,
) -> list[SuppressionPattern]:
    lines = split_edit(new_text, old_text, is_edit=is_edit)
    carried = Counter(tail for line in lines.removed for tail in _suppression_tails(line.text))
    findings: list[SuppressionPattern] = []
    for line in lines.added:
        for pattern, tail in _disallowed_suppressions(line.text):
            if carried[tail] > 0:
                carried[tail] -= 1
            elif pattern not in findings:
                findings.append(pattern)
    return findings


def file_extension(file_path: str) -> str:
    if not file_path:
        return ""
    return file_path.rsplit(".", 1)[-1].lower() if "." in file_path else ""


def is_self_referential(file_path: str) -> bool:
    return Path(file_path).name in SELF_REFERENTIAL_FILES


def language_for_ext(ext: str) -> str:
    return LANGUAGE_BY_EXT.get(ext, "")


def patterns_for_ext(ext: str) -> tuple[LazyTypePattern, ...]:
    language = language_for_ext(ext)
    included = LANGUAGE_INCLUDES.get(language, (language,))
    return tuple(
        pattern for name in included for pattern in LAZY_TYPE_PATTERNS_BY_LANG.get(name, ())
    )


def strip_strings_and_comments(line: str, language: str) -> str:
    code = _SINGLE_QUOTED_RE.sub("''", _DOUBLE_QUOTED_RE.sub('""', line))
    match language:
        case "py":
            return code.split("#", 1)[0]
        case "go" | "ts" | "js":
            return _BACKTICK_QUOTED_RE.sub("``", code).split("//", 1)[0]
        case _:
            return code


def _occurrences(
    lines: tuple[SourceLine, ...],
    patterns: tuple[LazyTypePattern, ...],
    language: str,
) -> Counter[LazyTypePattern]:
    counts: Counter[LazyTypePattern] = Counter()
    for line in lines:
        if line.exempt:
            continue
        code = strip_strings_and_comments(line.text, language).rstrip()
        for pattern in patterns:
            counts[pattern] += sum(1 for _ in pattern.regex.finditer(code))
    return counts


# A pattern the edit only carries along (it stood on a line the edit replaced,
# e.g. a renamed parameter) is not a new one; each replaced occurrence carries
# over once.
def detect_lazy_types(
    new_text: str,
    old_text: str,
    ext: str,
    *,
    is_edit: bool,
) -> list[LazyTypePattern]:
    patterns = patterns_for_ext(ext)
    if not patterns:
        return []
    language = language_for_ext(ext)
    lines = split_edit(new_text, old_text, is_edit=is_edit)
    added = _occurrences(lines.added, patterns, language)
    removed = _occurrences(lines.removed, patterns, language)
    return [pattern for pattern in patterns if added[pattern] > removed[pattern]]


def _enclosing_def(context: tuple[str, ...], line: str) -> str | None:
    if line not in context:
        return None
    for candidate in reversed(context[: context.index(line)]):
        match = _DEF_RE.match(candidate)
        if match is not None:
            return match.group("name")
    return None


def detect_object_parameters(
    new_text: str,
    old_text: str,
    ext: str,
    *,
    is_edit: bool,
) -> list[str]:
    if language_for_ext(ext) != "py":
        return []
    lines = split_edit(new_text, old_text, is_edit=is_edit)
    removed_code = "\n".join(strip_strings_and_comments(line.text, "py") for line in lines.removed)
    flagged: list[str] = []
    for line in lines.added:
        if line.exempt:
            continue
        code = strip_strings_and_comments(line.text, "py")
        definition = _DEF_RE.match(code)
        if definition is not None:
            name: str | None = definition.group("name")
            hit = _DEF_OBJECT_PARAMETER_RE.search(code, definition.end())
        else:
            name = _enclosing_def(lines.context, line.text)
            hit = _OBJECT_PARAMETER_LINE_RE.match(code)
        if hit is None or name in OBJECT_PARAMETER_EXEMPT or hit.group(0) in removed_code:
            continue
        flagged.append(line.text.strip())
    return flagged


def format_suppression_message(findings: list[SuppressionPattern]) -> str:
    directives = ", ".join(f"{f.directive} ({f.lang})" for f in findings)
    return (
        f"BLOCKED: Lint suppression directive detected: {directives}. "
        "Fix the underlying lint issue instead of suppressing it. "
        "Fix hierarchy: fix code → refactor → ask user → suppress (with approval only). "
        "An approved suppression is accepted only with an explicit code and a reason marker "
        f"on the same line: {ALLOWED_SUPPRESSION_FORMS}.\n"
    )


def format_lazy_message(findings: list[LazyTypePattern]) -> str:
    details = "\n".join(f"  • {f.directive} → {f.fix}" for f in findings)
    return (
        f"BLOCKED: Lazy typing or test-skip pattern detected:\n{details}\n"
        f"{TYPING_DECISION_ORDER} "
        "If an escape hatch is genuinely needed, ask the user for approval and mark the line "
        f"with a suppression in the accepted form: {ALLOWED_SUPPRESSION_FORMS}.\n"
    )


def format_object_parameter_warning(lines: list[str]) -> str:
    shown = "\n".join(f"  • {line}" for line in lines)
    return (
        "[lint-guard] Parameter typed `object` (accepted, but check it):\n"
        f"{shown}\n"
        "`object` accepts anything and forces narrowing at every use; it fits sinks and "
        f"`__eq__`/`__ne__`/`__contains__`. {TYPING_DECISION_ORDER}"
    )


def parse_hook_data(
    data: dict[str, object],
) -> tuple[str, dict[str, object]] | None:
    tool_value = data.get("tool_name", "")
    tool_name = tool_value if isinstance(tool_value, str) else ""
    if tool_name not in GUARDED_TOOLS:
        return None
    tool_input_value = data.get("tool_input", {})
    if not isinstance(tool_input_value, dict):
        return None
    return tool_name, tool_input_value


def check_suppression(changes: tuple[TextChange, ...]) -> int:
    found = dict.fromkeys(
        finding
        for change in changes
        for finding in detect_suppression(change.new_text, change.old_text, is_edit=change.is_edit)
    )
    findings = list(found)
    if not findings:
        return hooks.ALLOW
    sys.stderr.write(format_suppression_message(findings))
    return hooks.BLOCK


def check_lazy_types(changes: tuple[TextChange, ...], ext: str) -> int:
    found = dict.fromkeys(
        finding
        for change in changes
        for finding in detect_lazy_types(
            change.new_text,
            change.old_text,
            ext,
            is_edit=change.is_edit,
        )
    )
    findings = list(found)
    if not findings:
        return hooks.ALLOW
    sys.stderr.write(format_lazy_message(findings))
    return hooks.BLOCK


def warn_object_parameters(changes: tuple[TextChange, ...], ext: str) -> None:
    flagged = [
        line
        for change in changes
        for line in detect_object_parameters(
            change.new_text,
            change.old_text,
            ext,
            is_edit=change.is_edit,
        )
    ]
    if flagged:
        hooks.write_pre_tool_use_context(format_object_parameter_warning(flagged))


def main() -> int:
    data = hooks.read_hook_input()
    if not data:
        return hooks.ALLOW

    parsed = parse_hook_data(data)
    if parsed is None:
        return hooks.ALLOW
    tool_name, tool_input_value = parsed

    changes = collect_changes(tool_name, tool_input_value)
    if not changes:
        return hooks.ALLOW

    file_path, ext = target_path_and_ext(tool_name, tool_input_value)
    if not is_self_referential(file_path):
        suppression_status = check_suppression(changes)
        if suppression_status != hooks.ALLOW:
            return suppression_status

    lazy_status = check_lazy_types(changes, ext)
    if lazy_status != hooks.ALLOW:
        return lazy_status
    warn_object_parameters(changes, ext)
    return hooks.ALLOW


if __name__ == "__main__":
    sys.exit(main())
