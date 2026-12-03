from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING, Final

from .model import Case, JudgeAnswerError, JudgeResult, Transcript
from .parse import parse_judge_answer, parse_result_envelope

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

JUDGE_TIMEOUT_SECONDS: Final = 300.0
_DIFF_LIMIT: Final = 60_000
_TOOL_INPUT_LIMIT: Final = 300

_GRADING_PROMPT: Final = """\
You grade the work of an AI coding agent against a list of expectations.

Judge each expectation only from the evidence below: the task, the tool calls,
the workspace diff and the final reply. An expectation passes only when the
evidence clearly shows that it holds; when the evidence is missing or ambiguous,
it fails. The reference outcome describes what a good answer looks like; it is
not an expectation in itself.

Answer with one JSON object and nothing else: no prose before or after it and no
code fence. Its shape:
{{"verdicts": [{{"index": 1, "passed": true, "evidence": "one sentence citing the evidence"}}]}}
Give exactly one verdict per expectation, in the order listed, with "index"
equal to the expectation's number.

## Task given to the agent
{prompt}

## Reference outcome
{expected_output}

## Tool calls the agent made
{tool_calls}

## Workspace diff (git diff against the starting commit)
{diff}

## Final reply
{final_reply}

## Expectations
{expectations}
"""


def grading_prompt(case: Case, transcript: Transcript, diff: str) -> str:
    calls = "\n".join(
        f"- {call.name}{' (subagent)' if call.in_subagent else ''}: "
        f"{_truncate(call.input_json, _TOOL_INPUT_LIMIT)}"
        for call in transcript.tool_calls
    )
    expectations = "\n".join(
        f"{number}. {expectation}" for number, expectation in enumerate(case.expectations, 1)
    )
    return _GRADING_PROMPT.format(
        prompt=case.prompt,
        expected_output=case.expected_output,
        tool_calls=calls or "(none)",
        diff=_truncate(diff, _DIFF_LIMIT) or "(no changes)",
        final_reply=transcript.final_reply or "(empty)",
        expectations=expectations,
    )


def judge(
    claude: str,
    model: str,
    prompt: str,
    expectations: tuple[str, ...],
    *,
    cwd: Path,
    environment: Mapping[str, str],
) -> JudgeResult:
    try:
        completed = subprocess.run(
            [
                claude,
                "-p",
                "--output-format",
                "json",
                "--model",
                model,
                "--tools",
                "",
                "--no-session-persistence",
            ],
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=JUDGE_TIMEOUT_SECONDS,
            cwd=cwd,
            env=dict(environment),
            check=False,
        )
    except subprocess.TimeoutExpired:
        return JudgeResult(
            verdicts=(),
            error=f"the judge did not answer within {JUDGE_TIMEOUT_SECONDS:.0f}s",
            raw="",
        )
    envelope = parse_result_envelope(completed.stdout)
    if completed.returncode != 0 or envelope.is_error:
        return JudgeResult(
            verdicts=(),
            error=f"the judge session failed (exit {completed.returncode}): {completed.stderr}",
            raw=envelope.text,
        )
    try:
        verdicts = parse_judge_answer(envelope.text, expectations)
    except JudgeAnswerError as error:
        return JudgeResult(verdicts=(), error=f"malformed judge answer: {error}", raw=envelope.text)
    return JudgeResult(verdicts=verdicts, error=None, raw=envelope.text)


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return f"{text[:limit]}\n[... {len(text) - limit} more characters cut ...]"
