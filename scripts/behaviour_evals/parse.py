from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Final

from .model import (
    Case,
    CaseLoadError,
    CaseSummary,
    Check,
    CommandSucceeds,
    DeploySettings,
    FileRegex,
    JsonValue,
    JudgeAnswerError,
    Language,
    NoToolUse,
    ReplyLanguage,
    ReplyRegex,
    ReportError,
    ResultEnvelope,
    SetupError,
    ToolCall,
    Transcript,
    Verdict,
    WorkspaceFile,
)

if TYPE_CHECKING:
    from ai_config.templating import TemplateVariables

CHECK_KINDS: Final = frozenset(
    {
        "no_tool_use",
        "file_regex_absent",
        "file_regex_present",
        "command_succeeds",
        "reply_language",
        "final_reply_regex_absent",
        "final_reply_regex_present",
    }
)
_FENCED_JSON: Final = re.compile(r"\A```(?:json)?[ \t]*\n(?P<body>.*)\n```\Z", re.DOTALL)


def parse_case_file(path: Path) -> tuple[Case, ...]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        message = f"{path}: cannot read case file: {error}"
        raise CaseLoadError(message) from error
    match _decode(text, str(path), CaseLoadError):
        case {"skill_name": str(suite), "evals": list(items)}:
            pass
        case _:
            message = f"{path}: expected an object with a 'skill_name' string and an 'evals' array"
            raise CaseLoadError(message)
    # Skill-relative `files` paths are resolved the way skill-creator resolves them:
    # against the directory that holds evals/.
    base = path.parent.parent
    return tuple(_parse_case(item, suite, path, base) for item in items)


def parse_transcript(stream: str) -> Transcript:
    calls: list[ToolCall] = []
    texts: list[str] = []
    result: dict[str, JsonValue] | None = None
    for line in stream.splitlines():
        if not line.strip():
            continue
        try:
            event: JsonValue = json.loads(line)
        except json.JSONDecodeError:
            continue
        match event:
            case {"type": "assistant", "message": dict(message), **fields}:
                nested = fields.get("parent_tool_use_id") is not None
                for block in _content_blocks(message):
                    match block:
                        case {"type": "tool_use", "name": str(name), **tool}:
                            arguments = json.dumps(
                                tool.get("input"), ensure_ascii=False, sort_keys=True
                            )
                            calls.append(
                                ToolCall(name=name, input_json=arguments, in_subagent=nested)
                            )
                        case {"type": "text", "text": str(text)} if not nested:
                            texts.append(text)
                        case _:
                            pass
            case {"type": "result", **fields}:
                result = fields
            case _:
                pass
    last_text = texts[-1] if texts else ""
    if result is None:
        return Transcript(
            tool_calls=tuple(calls),
            final_reply=last_text,
            is_error=True,
            subtype="no-result-event",
            cost_usd=None,
        )
    return Transcript(
        tool_calls=tuple(calls),
        final_reply=_string_or(result.get("result"), last_text),
        is_error=result.get("is_error") is not False,
        subtype=_string_or(result.get("subtype"), "unknown"),
        cost_usd=_number_or_none(result.get("total_cost_usd")),
    )


def parse_result_envelope(stdout: str) -> ResultEnvelope:
    try:
        envelope: JsonValue = json.loads(stdout)
    except json.JSONDecodeError:
        return ResultEnvelope(text=stdout, is_error=True)
    match envelope:
        case {"type": "result", "result": str(text), "is_error": bool(is_error)}:
            return ResultEnvelope(text=text, is_error=is_error)
        case _:
            return ResultEnvelope(text=stdout, is_error=True)


def parse_judge_answer(text: str, expectations: tuple[str, ...]) -> tuple[Verdict, ...]:
    stripped = text.strip()
    fenced = _FENCED_JSON.match(stripped)
    body = fenced.group("body") if fenced else stripped
    answer = _decode(body, "judge answer", JudgeAnswerError)
    match answer:
        case {"verdicts": list(items)}:
            pass
        case _:
            message = "expected an object with a 'verdicts' array"
            raise JudgeAnswerError(message)
    if len(items) != len(expectations):
        message = f"expected {len(expectations)} verdicts, got {len(items)}"
        raise JudgeAnswerError(message)
    return tuple(
        _verdict(item, number, expectation)
        for number, (item, expectation) in enumerate(zip(items, expectations, strict=True), 1)
    )


def parse_report_summaries(text: str, source: str) -> dict[str, CaseSummary]:
    document = _decode(text, source, ReportError)
    match document:
        case {"cases": list(items)}:
            pass
        case _:
            message = f"{source}: expected a report object with a 'cases' array"
            raise ReportError(message)
    summaries: dict[str, CaseSummary] = {}
    for item in items:
        summary = _summary(item, source)
        if summary.key in summaries:
            message = f"{source}: duplicate case {summary.key}"
            raise ReportError(message)
        summaries[summary.key] = summary
    return summaries


def parse_settings_document(text: str, source: str) -> dict[str, JsonValue]:
    match _decode(text, source, SetupError):
        case dict(document):
            return document
        case other:
            message = f"{source}: expected a settings object, got {type(other).__name__}"
            raise SetupError(message)


def parse_deploy_settings(variables: TemplateVariables, source: str) -> DeploySettings:
    match variables.get("devbox_ai_lean", False):
        case bool(lean):
            pass
        case other:
            message = f"{source}: devbox_ai_lean must be a boolean, got {other!r}"
            raise SetupError(message)
    return DeploySettings(
        ai_lean=lean,
        lean_exclude=_exclusions(variables, "devbox_ai_lean_exclude", source),
        profile_exclude=_exclusions(variables, "devbox_ai_profile_exclude", source),
        ai_managed_dirs=_variable_strings(
            variables, "devbox_ai_managed_dirs", "devbox_ai_managed_dirs", source
        ),
        claude_managed_dirs=_variable_strings(
            variables, "devbox_claude_managed_dirs", "devbox_claude_managed_dirs", source
        ),
    )


def _exclusions(variables: TemplateVariables, name: str, source: str) -> dict[str, frozenset[str]]:
    # An older ref that predates the variable deploys everything, as an empty mapping does.
    match variables.get(name, {}):
        case {**entries}:
            named: TemplateVariables = {
                directory: names
                for directory, names in entries.items()
                if isinstance(directory, str)
            }
        case other:
            message = f"{source}: {name} must be a mapping, got {other!r}"
            raise SetupError(message)
    if len(named) != len(entries):
        message = f"{source}: {name} keys must be strings"
        raise SetupError(message)
    return {
        directory: frozenset(_variable_strings(named, directory, f"{name}.{directory}", source))
        for directory in named
    }


def _decode[E: Exception](text: str, source: str, error: type[E]) -> JsonValue:
    try:
        value: JsonValue = json.loads(text)
    except json.JSONDecodeError as decode_error:
        message = f"{source}: invalid JSON: {decode_error}"
        raise error(message) from decode_error
    return value


def _content_blocks(message: dict[str, JsonValue]) -> list[JsonValue]:
    match message.get("content"):
        case list(blocks):
            return blocks
        case _:
            return []


def _verdict(item: JsonValue, number: int, expectation: str) -> Verdict:
    match item:
        case {"index": int(index), "passed": bool(passed), "evidence": str(evidence)} if (
            not isinstance(index, bool) and index == number
        ):
            return Verdict(expectation=expectation, passed=passed, evidence=evidence)
        case _:
            message = (
                f"verdict {number} is not {{'index': {number}, 'passed': bool, 'evidence': str}}"
            )
            raise JudgeAnswerError(message)


def _summary(item: JsonValue, source: str) -> CaseSummary:
    match item:
        case {"key": str(key), "passed": int(passed), "total": int(total)} if (
            not isinstance(passed, bool) and not isinstance(total, bool) and 0 <= passed <= total
        ):
            return CaseSummary(key=key, passed=passed, total=total)
        case _:
            message = f"{source}: case entry without key, passed and total: {item!r}"
            raise ReportError(message)


def _parse_case(item: JsonValue, suite: str, path: Path, base: Path) -> Case:
    match item:
        case {
            "id": str() | int() as raw_id,
            "prompt": str(prompt),
            "expected_output": str(expected_output),
            "expectations": list(raw_expectations),
            **fields,
        } if not isinstance(raw_id, bool):
            pass
        case _:
            message = (
                f"{path}: every eval needs 'id' (string or integer), 'prompt', "
                f"'expected_output' and an 'expectations' array: {item!r}"
            )
            raise CaseLoadError(message)
    where = f"{path}: eval {raw_id}"
    expectations = _json_strings(raw_expectations, f"{where}: expectations")
    match fields.get("target"):
        case None:
            target = None
        case str(target):
            pass
        case other:
            message = f"{where}: 'target' must be a string, got {other!r}"
            raise CaseLoadError(message)
    return Case(
        suite=suite,
        id=str(raw_id),
        prompt=prompt,
        expected_output=expected_output,
        expectations=expectations,
        target=target,
        files=_input_files(fields.get("files"), base, where)
        + _fixture(fields.get("fixture"), where),
        checks=_checks(fields.get("checks"), where),
        source=path,
    )


def _input_files(value: JsonValue, base: Path, where: str) -> tuple[WorkspaceFile, ...]:
    match value:
        case None:
            return ()
        case list(entries):
            relative_paths = _json_strings(entries, f"{where}: files")
        case other:
            message = f"{where}: 'files' must be an array of paths, got {other!r}"
            raise CaseLoadError(message)
    files: list[WorkspaceFile] = []
    for relative_path in relative_paths:
        safe = _safe_relative(relative_path, f"{where}: files")
        try:
            content = (base / safe).read_bytes()
        except OSError as error:
            message = f"{where}: cannot read input file {base / safe}: {error}"
            raise CaseLoadError(message) from error
        files.append(WorkspaceFile(relative_path=safe, content=content))
    return tuple(files)


def _fixture(value: JsonValue, where: str) -> tuple[WorkspaceFile, ...]:
    match value:
        case None:
            return ()
        case {"files": dict(entries), **rest} if not rest:
            pass
        case other:
            message = f"{where}: 'fixture' must be {{'files': {{path: content}}}}, got {other!r}"
            raise CaseLoadError(message)
    files: list[WorkspaceFile] = []
    for relative_path, content in entries.items():
        match content:
            case str(text):
                safe = _safe_relative(relative_path, f"{where}: fixture")
                files.append(WorkspaceFile(relative_path=safe, content=text.encode()))
            case other:
                message = f"{where}: fixture file {relative_path} must hold a string, got {other!r}"
                raise CaseLoadError(message)
    return tuple(files)


def _checks(value: JsonValue, where: str) -> tuple[Check, ...]:
    match value:
        case None:
            return ()
        case list(items):
            return tuple(
                _check(item, f"{where}: check {index}") for index, item in enumerate(items)
            )
        case other:
            message = f"{where}: 'checks' must be an array, got {other!r}"
            raise CaseLoadError(message)


def _check(value: JsonValue, where: str) -> Check:
    match value:
        case {"kind": "no_tool_use", "tools": list(tools)} if tools:
            return NoToolUse(tools=frozenset(_json_strings(tools, f"{where}: tools")))
        case {
            "kind": "file_regex_absent" | "file_regex_present" as kind,
            "glob": str(glob),
            "pattern": str(pattern),
        }:
            return FileRegex(
                glob=_safe_relative(glob, f"{where}: glob"),
                pattern=_compile(pattern, where),
                present=kind == "file_regex_present",
            )
        case {"kind": "command_succeeds", "argv": list(argv)} if argv:
            return CommandSucceeds(argv=_json_strings(argv, f"{where}: argv"))
        case {"kind": "reply_language", "lang": str(lang)}:
            try:
                return ReplyLanguage(lang=Language(lang))
            except ValueError as error:
                supported = ", ".join(language.value for language in Language)
                message = f"{where}: unsupported language {lang!r}; supported: {supported}"
                raise CaseLoadError(message) from error
        case {
            "kind": "final_reply_regex_absent" | "final_reply_regex_present" as kind,
            "pattern": str(pattern),
        }:
            return ReplyRegex(
                pattern=_compile(pattern, where), present=kind == "final_reply_regex_present"
            )
        case {"kind": str(kind)} if kind in CHECK_KINDS:
            message = f"{where}: malformed parameters for check kind {kind!r}: {value!r}"
            raise CaseLoadError(message)
        case {"kind": str(kind)}:
            known = ", ".join(sorted(CHECK_KINDS))
            message = f"{where}: unknown check kind {kind!r}; known kinds: {known}"
            raise CaseLoadError(message)
        case _:
            message = f"{where}: a check must be an object with a 'kind': {value!r}"
            raise CaseLoadError(message)


def _compile(pattern: str, where: str) -> re.Pattern[str]:
    try:
        return re.compile(pattern, re.MULTILINE)
    except re.error as error:
        message = f"{where}: invalid regular expression {pattern!r}: {error}"
        raise CaseLoadError(message) from error


def _safe_relative(relative_path: str, where: str) -> str:
    candidate = PurePosixPath(relative_path)
    if (
        not relative_path
        or candidate.is_absolute()
        or ".." in candidate.parts
        # Default APFS is case-insensitive, so `.GIT/config` would write into the repository.
        or any(part.casefold() == ".git" for part in candidate.parts)
    ):
        message = f"{where}: {relative_path!r} must be a relative path inside the workspace"
        raise CaseLoadError(message)
    return candidate.as_posix()


def _json_strings(items: list[JsonValue], where: str) -> tuple[str, ...]:
    strings = tuple(item for item in items if isinstance(item, str))
    if len(strings) != len(items):
        message = f"{where}: every entry must be a string"
        raise CaseLoadError(message)
    return strings


def _variable_strings(
    variables: TemplateVariables, key: str, name: str, source: str
) -> tuple[str, ...]:
    value = variables.get(key)
    match value:
        case [*items]:
            strings = tuple(item for item in items if isinstance(item, str))
            if len(strings) == len(items):
                return strings
        case _:
            pass
    message = f"{source}: {name} must be a list of strings, got {value!r}"
    raise SetupError(message)


def _string_or(value: JsonValue, default: str) -> str:
    match value:
        case str(text):
            return text
        case _:
            return default


def _number_or_none(value: JsonValue) -> float | None:
    match value:
        case bool():
            return None
        case int(number) | float(number):
            return float(number)
        case _:
            return None
