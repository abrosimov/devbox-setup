from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Iterable

LOCATED_LINE_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?P<path>[^\s:][^:]*):(?P<line>\d+)(?::\d+)?:?\s+(?P<message>\S.*)$",
)
HADOLINT_LOW_SEVERITY_RE: Final[re.Pattern[str]] = re.compile(r"^\S+ (?:info|style): ")
JSON_SEVERITY_NAMES: Final[dict[int, str]] = {1: "warning", 2: "error"}


@dataclass(frozen=True)
class Finding:
    path: Path
    line: int
    message: str


def resolve(raw: str, cwd: Path) -> Path:
    candidate = Path(raw)
    return (candidate if candidate.is_absolute() else cwd / candidate).resolve()


def parse_with(pattern: re.Pattern[str], output: str, cwd: Path) -> list[Finding]:
    found: list[Finding] = []
    for line in output.splitlines():
        match = pattern.match(line.strip())
        if match is None:
            continue
        found.append(
            Finding(
                path=resolve(match.group("path"), cwd),
                line=int(match.group("line")),
                message=match.group("message").strip(),
            ),
        )
    return found


def parse_located_lines(output: str, cwd: Path) -> list[Finding]:
    return parse_with(LOCATED_LINE_RE, output, cwd)


def _severity(name: str | None, level: int | None) -> str:
    if name:
        return name
    return JSON_SEVERITY_NAMES.get(level, "") if level is not None else ""


def parse_json_report(output: str, cwd: Path) -> list[Finding]:
    try:
        data: object = json.loads(output)
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    found: list[Finding] = []
    for file_entry in data:
        if not isinstance(file_entry, dict):
            continue
        match file_entry.get("filePath"), file_entry.get("messages"):
            case str() as raw_path, list() as messages:
                path = resolve(raw_path, cwd)
            case _:
                continue
        for message in messages:
            if not isinstance(message, dict):
                continue
            match message.get("line"), message.get("message"):
                case int() as line, str() as text:
                    pass
                case _:
                    continue
            name = message.get("type")
            level = message.get("severity")
            rule = message.get("ruleId") or message.get("rule")
            parts = [
                _severity(
                    name if isinstance(name, str) else None,
                    level if isinstance(level, int) else None,
                ),
                text,
                f"({rule})" if isinstance(rule, str) else "",
            ]
            found.append(
                Finding(path=path, line=line, message=" ".join(part for part in parts if part)),
            )
    return found


def drop_hadolint_low_severity(findings: Iterable[Finding]) -> list[Finding]:
    return [item for item in findings if not HADOLINT_LOW_SEVERITY_RE.match(item.message)]


def is_near(line: int, lines: frozenset[int] | None, radius: int) -> bool:
    if lines is None:
        return True
    return any(abs(line - changed) <= radius for changed in lines)
