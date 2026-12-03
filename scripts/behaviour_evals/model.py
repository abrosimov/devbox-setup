from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import re
    from pathlib import Path

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None


class BehaviourEvalError(RuntimeError):
    pass


class CaseLoadError(BehaviourEvalError):
    pass


class SetupError(BehaviourEvalError):
    pass


class AuthenticationError(BehaviourEvalError):
    pass


class ReportError(BehaviourEvalError):
    pass


class JudgeAnswerError(BehaviourEvalError):
    pass


class Language(StrEnum):
    ENGLISH = "en"
    RUSSIAN = "ru"


@dataclass(frozen=True, slots=True)
class NoToolUse:
    tools: frozenset[str]

    @property
    def kind(self) -> str:
        return "no_tool_use"


@dataclass(frozen=True, slots=True)
class FileRegex:
    glob: str
    pattern: re.Pattern[str]
    present: bool

    @property
    def kind(self) -> str:
        return "file_regex_present" if self.present else "file_regex_absent"


@dataclass(frozen=True, slots=True)
class CommandSucceeds:
    argv: tuple[str, ...]

    @property
    def kind(self) -> str:
        return "command_succeeds"


@dataclass(frozen=True, slots=True)
class ReplyLanguage:
    lang: Language

    @property
    def kind(self) -> str:
        return "reply_language"


@dataclass(frozen=True, slots=True)
class ReplyRegex:
    pattern: re.Pattern[str]
    present: bool

    @property
    def kind(self) -> str:
        return "final_reply_regex_present" if self.present else "final_reply_regex_absent"


type Check = NoToolUse | FileRegex | CommandSucceeds | ReplyLanguage | ReplyRegex


@dataclass(frozen=True, slots=True)
class WorkspaceFile:
    relative_path: str
    content: bytes


@dataclass(frozen=True, slots=True)
class Case:
    suite: str
    id: str
    prompt: str
    expected_output: str
    expectations: tuple[str, ...]
    target: str | None
    files: tuple[WorkspaceFile, ...]
    checks: tuple[Check, ...]
    source: Path

    @property
    def key(self) -> str:
        return f"{self.suite}/{self.id}"


@dataclass(frozen=True, slots=True)
class ToolCall:
    name: str
    input_json: str
    in_subagent: bool


@dataclass(frozen=True, slots=True)
class Transcript:
    tool_calls: tuple[ToolCall, ...]
    final_reply: str
    is_error: bool
    subtype: str
    cost_usd: float | None


@dataclass(frozen=True, slots=True)
class ResultEnvelope:
    text: str
    is_error: bool


@dataclass(frozen=True, slots=True)
class CheckResult:
    kind: str
    passed: bool
    detail: str


@dataclass(frozen=True, slots=True)
class Verdict:
    expectation: str
    passed: bool
    evidence: str


@dataclass(frozen=True, slots=True)
class JudgeResult:
    verdicts: tuple[Verdict, ...]
    error: str | None
    raw: str

    @property
    def passed(self) -> bool:
        return self.error is None and all(verdict.passed for verdict in self.verdicts)


@dataclass(frozen=True, slots=True)
class RunResult:
    repeat: int
    error: str | None
    checks: tuple[CheckResult, ...]
    judge: JudgeResult | None
    tool_calls: tuple[ToolCall, ...]
    final_reply: str
    diff_path: Path | None
    transcript_path: Path | None
    duration_seconds: float
    cost_usd: float | None

    @property
    def passed(self) -> bool:
        return (
            self.error is None
            and all(check.passed for check in self.checks)
            and (self.judge is None or self.judge.passed)
        )


@dataclass(frozen=True, slots=True)
class CaseResult:
    case: Case
    runs: tuple[RunResult, ...]

    @property
    def passed(self) -> int:
        return sum(1 for run in self.runs if run.passed)

    @property
    def errors(self) -> int:
        return sum(1 for run in self.runs if run.error is not None)

    @property
    def pass_rate(self) -> Fraction:
        return Fraction(self.passed, len(self.runs)) if self.runs else Fraction(0)


@dataclass(frozen=True, slots=True)
class Report:
    ref: str
    commit: str
    profile: str
    model: str
    repeat: int
    started_at: str
    cases: tuple[CaseResult, ...]


@dataclass(frozen=True, slots=True)
class CaseSummary:
    key: str
    passed: int
    total: int

    @property
    def pass_rate(self) -> Fraction:
        return Fraction(self.passed, self.total) if self.total else Fraction(0)


@dataclass(frozen=True, slots=True)
class DeploySettings:
    ai_lean: bool
    lean_exclude: dict[str, frozenset[str]]
    profile_exclude: dict[str, frozenset[str]]
    ai_managed_dirs: tuple[str, ...]
    claude_managed_dirs: tuple[str, ...]

    def excluded(self, directory: str) -> frozenset[str]:
        lean = self.lean_exclude.get(directory, frozenset()) if self.ai_lean else frozenset()
        return lean | self.profile_exclude.get(directory, frozenset())
