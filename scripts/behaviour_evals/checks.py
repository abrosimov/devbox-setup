from __future__ import annotations

import re
import subprocess
from typing import TYPE_CHECKING, Final

from .model import (
    Check,
    CheckResult,
    CommandSucceeds,
    FileRegex,
    Language,
    NoToolUse,
    ReplyLanguage,
    ReplyRegex,
    Transcript,
)

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# Code is written in English whatever language the prose is in, so it is left out
# before the reply's script is measured.
_CODE: Final = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)
_CYRILLIC: Final = re.compile(r"[\u0400-\u04ff]")
_LATIN: Final = re.compile(r"[A-Za-z]")
_RUSSIAN_MIN_CYRILLIC_SHARE: Final = 0.3
_ENGLISH_MAX_CYRILLIC_SHARE: Final = 0.02
_OUTPUT_TAIL: Final = 2000
_MATCH_LIST_LIMIT: Final = 5


def run_checks(
    checks: tuple[Check, ...],
    transcript: Transcript,
    workspace: Path,
    environment: Mapping[str, str],
    command_timeout: float,
) -> tuple[CheckResult, ...]:
    return tuple(
        _run_check(check, transcript, workspace, environment, command_timeout) for check in checks
    )


def _run_check(
    check: Check,
    transcript: Transcript,
    workspace: Path,
    environment: Mapping[str, str],
    command_timeout: float,
) -> CheckResult:
    kind = check.kind
    match check:
        case NoToolUse(tools=tools):
            used = sorted({call.name for call in transcript.tool_calls if call.name in tools})
            detail = f"used: {', '.join(used)}" if used else f"none of {', '.join(sorted(tools))}"
            return CheckResult(kind, passed=not used, detail=detail)
        case FileRegex(glob=glob, pattern=pattern, present=present):
            return _file_regex(kind, workspace, glob, pattern, present=present)
        case CommandSucceeds(argv=argv):
            return _command(kind, argv, workspace, environment, command_timeout)
        case ReplyLanguage(lang=lang):
            return _reply_language(kind, transcript.final_reply, lang)
        case ReplyRegex(pattern=pattern, present=present):
            found = pattern.search(transcript.final_reply)
            detail = f"found {found.group(0)!r}" if found else f"{pattern.pattern!r} not found"
            return CheckResult(kind, passed=(found is not None) == present, detail=detail)


def _file_regex(
    kind: str, workspace: Path, glob: str, pattern: re.Pattern[str], *, present: bool
) -> CheckResult:
    matching: list[str] = []
    for path in sorted(workspace.glob(glob)):
        relative = path.relative_to(workspace)
        if not path.is_file() or ".git" in relative.parts:
            continue
        if pattern.search(path.read_text(encoding="utf-8", errors="replace")):
            matching.append(relative.as_posix())
    listed = ", ".join(matching[:_MATCH_LIST_LIMIT])
    if present:
        if matching:
            return CheckResult(kind, passed=True, detail=f"matched in {listed}")
        return CheckResult(kind, passed=False, detail=f"no file under {glob} matches")
    if matching:
        return CheckResult(kind, passed=False, detail=f"matched in {listed}")
    return CheckResult(kind, passed=True, detail=f"no file under {glob} matches")


def _command(
    kind: str,
    argv: tuple[str, ...],
    workspace: Path,
    environment: Mapping[str, str],
    timeout: float,
) -> CheckResult:
    try:
        completed = subprocess.run(
            argv,
            cwd=workspace,
            env=dict(environment),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as error:
        return CheckResult(kind, passed=False, detail=f"cannot run {argv[0]}: {error}")
    except subprocess.TimeoutExpired:
        return CheckResult(kind, passed=False, detail=f"timed out after {timeout:.0f}s")
    output = (completed.stdout + completed.stderr)[-_OUTPUT_TAIL:]
    return CheckResult(
        kind,
        passed=completed.returncode == 0,
        detail=f"exit {completed.returncode}\n{output}",
    )


def _reply_language(kind: str, reply: str, lang: Language) -> CheckResult:
    prose = _CODE.sub(" ", reply)
    cyrillic = len(_CYRILLIC.findall(prose))
    latin = len(_LATIN.findall(prose))
    if cyrillic + latin == 0:
        return CheckResult(kind, passed=False, detail="the final reply has no letters")
    share = cyrillic / (cyrillic + latin)
    detail = f"Cyrillic share of letters outside code: {share:.2f}"
    match lang:
        case Language.RUSSIAN:
            return CheckResult(kind, passed=share >= _RUSSIAN_MIN_CYRILLIC_SHARE, detail=detail)
        case Language.ENGLISH:
            return CheckResult(kind, passed=share <= _ENGLISH_MAX_CYRILLIC_SHARE, detail=detail)
