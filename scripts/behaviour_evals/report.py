from __future__ import annotations

import json
from collections import Counter
from typing import TYPE_CHECKING, Final

from .model import CaseResult, JsonValue, Report, ReportError, RunResult

if TYPE_CHECKING:
    from pathlib import Path

_TOOL_INPUT_PREVIEW: Final = 300


def write_report(report: Report, path: Path) -> None:
    document = json.dumps(_report(report), indent=2, ensure_ascii=False)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{document}\n", encoding="utf-8")
    except OSError as error:
        message = f"cannot write the report to {path}: {error}"
        raise ReportError(message) from error


def summary_lines(report: Report) -> list[str]:
    lines = [f"{report.ref} ({report.commit[:12]}), profile {report.profile}, model {report.model}"]
    lines.extend(
        f"  {result.passed}/{len(result.runs)}  {result.case.key}"
        + (f"  ({result.errors} errored)" if result.errors else "")
        for result in report.cases
    )
    return lines


def _report(report: Report) -> JsonValue:
    return {
        "ref": report.ref,
        "commit": report.commit,
        "profile": report.profile,
        "model": report.model,
        "repeat": report.repeat,
        "started_at": report.started_at,
        "cases": [_case(result) for result in report.cases],
    }


def _case(result: CaseResult) -> JsonValue:
    case = result.case
    return {
        "key": case.key,
        "suite": case.suite,
        "id": case.id,
        "target": case.target,
        "source": str(case.source),
        "checks": [check.kind for check in case.checks],
        "passed": result.passed,
        "total": len(result.runs),
        "errors": result.errors,
        "pass_rate": float(result.pass_rate),
        "runs": [_run(run) for run in result.runs],
    }


def _run(run: RunResult) -> JsonValue:
    judge: JsonValue = None
    if run.judge is not None:
        judge = {
            "passed": run.judge.passed,
            "error": run.judge.error,
            "raw": run.judge.raw,
            "verdicts": [
                {
                    "expectation": verdict.expectation,
                    "passed": verdict.passed,
                    "evidence": verdict.evidence,
                }
                for verdict in run.judge.verdicts
            ],
        }
    tool_counts: dict[str, JsonValue] = dict(Counter(call.name for call in run.tool_calls))
    return {
        "repeat": run.repeat,
        "passed": run.passed,
        "error": run.error,
        "duration_seconds": round(run.duration_seconds, 1),
        "cost_usd": run.cost_usd,
        "checks": [
            {"kind": check.kind, "passed": check.passed, "detail": check.detail}
            for check in run.checks
        ],
        "judge": judge,
        "tool_call_counts": tool_counts,
        "tool_calls": [
            {
                "name": call.name,
                "subagent": call.in_subagent,
                "input": call.input_json[:_TOOL_INPUT_PREVIEW],
            }
            for call in run.tool_calls
        ],
        "final_reply": run.final_reply,
        "diff_path": str(run.diff_path) if run.diff_path else None,
        "transcript_path": str(run.transcript_path) if run.transcript_path else None,
    }
