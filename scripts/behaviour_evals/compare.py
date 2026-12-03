from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .model import CaseSummary, ReportError
from .parse import parse_report_summaries

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True, slots=True)
class Row:
    key: str
    baseline: CaseSummary | None
    candidate: CaseSummary | None

    @property
    def status(self) -> str:
        if self.candidate is None:
            return "DROP (missing)"
        if self.baseline is None:
            return "new"
        if self.candidate.pass_rate < self.baseline.pass_rate:
            return "DROP"
        if self.candidate.pass_rate > self.baseline.pass_rate:
            return "gain"
        return "same"

    @property
    def dropped(self) -> bool:
        return self.status.startswith("DROP")


def compare_reports(baseline: Path, candidate: Path) -> tuple[Row, ...]:
    before = parse_report_summaries(_read(baseline), str(baseline))
    after = parse_report_summaries(_read(candidate), str(candidate))
    return tuple(
        Row(key=key, baseline=before.get(key), candidate=after.get(key))
        for key in sorted(before.keys() | after.keys())
    )


def render_table(rows: tuple[Row, ...]) -> str:
    header = ("case", "baseline", "candidate", "delta", "status")
    body = [
        (
            row.key,
            _rate(row.baseline),
            _rate(row.candidate),
            _delta(row.baseline, row.candidate),
            row.status,
        )
        for row in rows
    ]
    widths = [max(len(line[column]) for line in [header, *body]) for column in range(len(header))]
    return "\n".join(
        "  ".join(cell.ljust(width) for cell, width in zip(line, widths, strict=True)).rstrip()
        for line in [header, *body]
    )


def _rate(summary: CaseSummary | None) -> str:
    if summary is None:
        return "-"
    return f"{summary.passed}/{summary.total} ({float(summary.pass_rate):.0%})"


def _delta(baseline: CaseSummary | None, candidate: CaseSummary | None) -> str:
    if baseline is None or candidate is None:
        return "-"
    return f"{float(candidate.pass_rate - baseline.pass_rate):+.0%}"


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        message = f"cannot read the report {path}: {error}"
        raise ReportError(message) from error
