from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from behaviour_evals.cli import main
from behaviour_evals.compare import compare_reports, render_table
from behaviour_evals.model import (
    Case,
    CaseResult,
    CheckResult,
    Report,
    ReportError,
    RunResult,
)
from behaviour_evals.report import summary_lines, write_report

if TYPE_CHECKING:
    from collections.abc import Mapping


def write_summaries(path: Path, counts: Mapping[str, tuple[int, int]]) -> Path:
    cases = [
        {"key": key, "passed": passed, "total": total} for key, (passed, total) in counts.items()
    ]
    path.write_text(json.dumps({"cases": cases}), encoding="utf-8")
    return path


def statuses(
    baseline: Mapping[str, tuple[int, int]],
    candidate: Mapping[str, tuple[int, int]],
    tmp_path: Path,
) -> dict[str, str]:
    rows = compare_reports(
        write_summaries(tmp_path / "base.json", baseline),
        write_summaries(tmp_path / "cand.json", candidate),
    )
    return {row.key: row.status for row in rows}


def case(key: str) -> Case:
    suite, case_id = key.split("/")
    return Case(
        suite=suite,
        id=case_id,
        prompt="p",
        expected_output="e",
        expectations=(),
        target=None,
        files=(),
        checks=(),
        source=Path("evals.json"),
    )


def run(repeat: int, *, passed: bool, error: str | None = None) -> RunResult:
    return RunResult(
        repeat=repeat,
        error=error,
        checks=(CheckResult(kind="reply_language", passed=passed, detail=""),),
        judge=None,
        tool_calls=(),
        final_reply="reply",
        diff_path=None,
        transcript_path=None,
        duration_seconds=1.0,
        cost_usd=None,
    )


class TestStatuses:
    def test_lower_candidate_rate_is_a_drop(self, tmp_path: Path) -> None:
        result = statuses({"s/1": (3, 3)}, {"s/1": (2, 3)}, tmp_path)

        assert result == {"s/1": "DROP"}

    def test_key_missing_from_the_candidate_is_a_drop(self, tmp_path: Path) -> None:
        result = statuses({"s/1": (3, 3), "s/2": (0, 3)}, {"s/1": (3, 3)}, tmp_path)

        assert result["s/2"] == "DROP (missing)"

    def test_key_only_in_the_candidate_is_new(self, tmp_path: Path) -> None:
        result = statuses({"s/1": (1, 1)}, {"s/1": (1, 1), "s/9": (0, 3)}, tmp_path)

        assert result["s/9"] == "new"

    def test_equal_rate_is_same_and_higher_is_a_gain(self, tmp_path: Path) -> None:
        result = statuses(
            {"s/same": (1, 2), "s/gain": (1, 3)}, {"s/same": (1, 2), "s/gain": (2, 3)}, tmp_path
        )

        assert result == {"s/gain": "gain", "s/same": "same"}

    def test_rates_are_compared_as_fractions_not_counts(self, tmp_path: Path) -> None:
        result = statuses(
            {"s/equal": (1, 2), "s/fewer": (2, 3), "s/more": (1, 3)},
            {"s/equal": (2, 4), "s/fewer": (1, 2), "s/more": (2, 4)},
            tmp_path,
        )

        assert result == {"s/equal": "same", "s/fewer": "DROP", "s/more": "gain"}

    def test_losing_every_pass_is_a_drop_to_zero(self, tmp_path: Path) -> None:
        assert statuses({"s/1": (1, 1)}, {"s/1": (0, 1)}, tmp_path) == {"s/1": "DROP"}

    def test_rows_are_sorted_by_key(self, tmp_path: Path) -> None:
        rows = compare_reports(
            write_summaries(tmp_path / "b.json", {"z/1": (1, 1), "a/2": (1, 1)}),
            write_summaries(tmp_path / "c.json", {"m/1": (1, 1), "a/1": (1, 1)}),
        )

        assert [row.key for row in rows] == ["a/1", "a/2", "m/1", "z/1"]

    def test_only_drops_count_as_dropped(self, tmp_path: Path) -> None:
        rows = compare_reports(
            write_summaries(
                tmp_path / "b.json", {"a/1": (1, 2), "b/1": (1, 2), "c/1": (1, 2), "d/1": (1, 2)}
            ),
            write_summaries(
                tmp_path / "c.json", {"a/1": (0, 2), "b/1": (2, 2), "c/1": (1, 2), "e/1": (1, 2)}
            ),
        )

        assert {row.key for row in rows if row.dropped} == {"a/1", "d/1"}

    def test_unreadable_report_is_a_report_error_naming_the_path(self, tmp_path: Path) -> None:
        good = write_summaries(tmp_path / "good.json", {"s/1": (1, 1)})
        missing = tmp_path / "absent.json"

        with pytest.raises(ReportError, match=r"absent\.json"):
            compare_reports(missing, good)
        with pytest.raises(ReportError, match=r"absent\.json"):
            compare_reports(good, missing)

    def test_invalid_candidate_report_is_rejected(self, tmp_path: Path) -> None:
        good = write_summaries(tmp_path / "good.json", {"s/1": (1, 1)})
        bad = write_summaries(tmp_path / "bad.json", {"s/1": (5, 1)})

        with pytest.raises(ReportError, match=r"bad\.json"):
            compare_reports(good, bad)


class TestRenderTable:
    def test_each_row_shows_both_rates_the_delta_and_the_status(self, tmp_path: Path) -> None:
        rows = compare_reports(
            write_summaries(tmp_path / "b.json", {"s/1": (3, 3), "s/2": (1, 4)}),
            write_summaries(tmp_path / "c.json", {"s/1": (2, 3), "s/3": (0, 2)}),
        )

        lines = render_table(rows).splitlines()

        assert lines[0].split() == ["case", "baseline", "candidate", "delta", "status"]
        by_key = {line.split()[0]: line for line in lines[1:]}
        assert "3/3 (100%)" in by_key["s/1"]
        assert "2/3 (67%)" in by_key["s/1"]
        assert "-33%" in by_key["s/1"]
        assert by_key["s/1"].rstrip().endswith("DROP")
        assert by_key["s/2"].rstrip().endswith("DROP (missing)")
        assert by_key["s/3"].rstrip().endswith("new")

    def test_columns_are_aligned(self, tmp_path: Path) -> None:
        rows = compare_reports(
            write_summaries(tmp_path / "b.json", {"a/1": (1, 1), "a-long-suite/12": (1, 1)}),
            write_summaries(tmp_path / "c.json", {"a/1": (1, 1), "a-long-suite/12": (1, 1)}),
        )

        lines = render_table(rows).splitlines()

        starts = {line.index("1/1") for line in lines[1:]}
        assert len(starts) == 1


class TestCompareCommand:
    def compare(
        self,
        tmp_path: Path,
        baseline: Mapping[str, tuple[int, int]],
        candidate: Mapping[str, tuple[int, int]],
    ) -> int:
        return main(
            [
                "compare",
                "--baseline",
                str(write_summaries(tmp_path / "base.json", baseline)),
                "--candidate",
                str(write_summaries(tmp_path / "cand.json", candidate)),
            ]
        )

    def test_any_drop_exits_one_and_names_the_dropped_cases(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = self.compare(
            tmp_path, {"s/1": (3, 3), "s/2": (3, 3)}, {"s/1": (3, 3), "s/2": (1, 3)}
        )

        captured = capsys.readouterr()
        assert code == 1
        assert "s/2" in captured.err
        assert "1 case(s) dropped" in captured.err
        assert "DROP" in captured.out

    def test_a_missing_case_alone_exits_one(self, tmp_path: Path) -> None:
        assert self.compare(tmp_path, {"s/1": (1, 1), "s/2": (0, 1)}, {"s/1": (1, 1)}) == 1

    def test_no_drop_exits_zero_even_with_gains_and_new_cases(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = self.compare(
            tmp_path, {"s/1": (1, 3), "s/2": (2, 2)}, {"s/1": (3, 3), "s/2": (2, 2), "s/3": (0, 1)}
        )

        captured = capsys.readouterr()
        assert code == 0
        assert captured.err == ""
        assert "gain" in captured.out
        assert "new" in captured.out

    def test_identical_reports_exit_zero(self, tmp_path: Path) -> None:
        assert self.compare(tmp_path, {"s/1": (1, 2)}, {"s/1": (1, 2)}) == 0

    def test_unreadable_report_exits_two_with_the_reason_on_stderr(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        good = write_summaries(tmp_path / "good.json", {"s/1": (1, 1)})

        code = main(
            ["compare", "--baseline", str(tmp_path / "gone.json"), "--candidate", str(good)]
        )

        captured = capsys.readouterr()
        assert code == 2
        assert "gone.json" in captured.err
        assert captured.out == ""

    def test_malformed_report_exits_two(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        good = write_summaries(tmp_path / "good.json", {"s/1": (1, 1)})
        bad = tmp_path / "bad.json"
        bad.write_text("{not json", encoding="utf-8")

        code = main(["compare", "--baseline", str(good), "--candidate", str(bad)])

        assert code == 2
        assert "bad.json" in capsys.readouterr().err

    def test_both_reports_are_required(self) -> None:
        with pytest.raises(SystemExit) as raised:
            main(["compare", "--baseline", "only-one.json"])

        assert raised.value.code == 2


class TestWrittenReportsFeedTheComparison:
    def report(self, results: dict[str, list[bool]]) -> Report:
        return Report(
            ref="HEAD",
            commit="0123456789abcdef",
            profile="personal",
            model="m",
            repeat=3,
            started_at="2026-01-01T00:00:00+00:00",
            cases=tuple(
                CaseResult(
                    case=case(key),
                    runs=tuple(run(number, passed=ok) for number, ok in enumerate(outcomes, 1)),
                )
                for key, outcomes in results.items()
            ),
        )

    def test_a_written_report_round_trips_through_the_comparison(self, tmp_path: Path) -> None:
        baseline = tmp_path / "out" / "base.json"
        candidate = tmp_path / "out" / "cand.json"
        write_report(
            self.report({"s/1": [True, True, True], "s/2": [True, False, False]}), baseline
        )
        write_report(
            self.report({"s/1": [True, True, False], "s/2": [True, True, False]}), candidate
        )

        rows = compare_reports(baseline, candidate)

        assert {row.key: row.status for row in rows} == {"s/1": "DROP", "s/2": "gain"}

    def test_report_counts_passes_per_case_and_errors_are_not_passes(self, tmp_path: Path) -> None:
        errored = RunResult(
            repeat=3,
            error="timed out after 5s",
            checks=(),
            judge=None,
            tool_calls=(),
            final_reply="",
            diff_path=None,
            transcript_path=None,
            duration_seconds=1.0,
            cost_usd=None,
        )
        result = CaseResult(
            case=case("s/1"), runs=(run(1, passed=True), run(2, passed=False), errored)
        )
        report = Report(
            ref="HEAD",
            commit="0123456789abcdef",
            profile="personal",
            model="m",
            repeat=3,
            started_at="t",
            cases=(result,),
        )
        path = tmp_path / "r.json"

        write_report(report, path)

        entry = json.loads(path.read_text(encoding="utf-8"))["cases"][0]
        assert (entry["key"], entry["passed"], entry["total"], entry["errors"]) == ("s/1", 1, 3, 1)
        assert summary_lines(report)[1:] == ["  1/3  s/1  (1 errored)"]

    def test_unwritable_report_destination_is_a_report_error(self, tmp_path: Path) -> None:
        blocker = tmp_path / "file"
        blocker.write_text("x", encoding="utf-8")

        with pytest.raises(ReportError, match="cannot write the report"):
            write_report(self.report({"s/1": [True]}), blocker / "r.json")
