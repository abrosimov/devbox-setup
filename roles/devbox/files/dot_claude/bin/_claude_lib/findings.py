from __future__ import annotations

import hashlib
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

    def render(self) -> str:
        return f"{self.path.name}:{self.line}: {self.message}"

    def dedupe_key(self, tool: str, source_lines: list[str]) -> str:
        # Keyed on the flagged source text rather than the line number, so a
        # finding that only moved because lines above it changed stays the same.
        index = self.line - 1
        source = source_lines[index].strip() if 0 <= index < len(source_lines) else ""
        material = "\0".join((tool, str(self.path), self.message, source))
        return "lint:" + hashlib.sha256(material.encode("utf-8")).hexdigest()


def _resolve(raw: str, cwd: Path) -> Path:
    candidate = Path(raw)
    return (candidate if candidate.is_absolute() else cwd / candidate).resolve()


def parse_located_lines(output: str, cwd: Path) -> list[Finding]:
    found: list[Finding] = []
    for line in output.splitlines():
        match = LOCATED_LINE_RE.match(line.strip())
        if match is None:
            continue
        found.append(
            Finding(
                path=_resolve(match.group("path"), cwd),
                line=int(match.group("line")),
                message=match.group("message").strip(),
            ),
        )
    return found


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
                path = _resolve(raw_path, cwd)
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


def drop_hadolint_low_severity_lines(output: str) -> str:
    kept: list[str] = []
    for line in output.splitlines():
        match = LOCATED_LINE_RE.match(line.strip())
        if match and HADOLINT_LOW_SEVERITY_RE.match(match.group("message")):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def for_file(findings: Iterable[Finding], target: Path) -> list[Finding]:
    resolved = target.resolve()
    return [item for item in findings if item.path == resolved]


def is_near(line: int, lines: frozenset[int] | None, radius: int) -> bool:
    if lines is None:
        return True
    return any(abs(line - changed) <= radius for changed in lines)


def on_lines(
    findings: Iterable[Finding],
    lines: frozenset[int] | None,
    *,
    radius: int = 0,
) -> list[Finding]:
    return [item for item in findings if is_near(item.line, lines, radius)]
