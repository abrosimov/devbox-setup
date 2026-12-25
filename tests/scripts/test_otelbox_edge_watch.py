from __future__ import annotations

import json
from dataclasses import dataclass, field
from io import StringIO
from typing import TYPE_CHECKING

import pytest
from otelbox_edge import smoke, watch

if TYPE_CHECKING:
    from pathlib import Path

type JsonValue = bool | int | str | list[JsonValue] | dict[str, JsonValue] | None
type Entry = dict[str, JsonValue]

GIB = 1024**3
CAPACITY = 100 * GIB
MINUTE = 60.0
START = 1_000_000
SENT_FAMILIES = {
    "traces": "otelcol_exporter_sent_spans_total",
    "metrics": "otelcol_exporter_sent_metric_points_total",
    "logs": "otelcol_exporter_sent_log_records_total",
}


def exposition(
    queued: dict[str, float] | None = None,
    sent: dict[str, int] | None = None,
) -> str:
    queued = queued or {}
    sent = sent or {}
    lines = ["# HELP otelcol_exporter_queue_size Current size of the retry queue"]
    for signal in ("traces", "metrics", "logs"):
        labels = f'{{data_type="{signal}",exporter="otlp_grpc/gateway"}}'
        lines.append(f"otelcol_exporter_queue_capacity{labels} {CAPACITY}")
        lines.append(f"otelcol_exporter_queue_size{labels} {queued.get(signal, 0)}")
        lines.append(
            f'{SENT_FAMILIES[signal]}{{exporter="otlp_grpc/gateway"}} {sent.get(signal, 0)}'
        )
    return "\n".join(lines) + "\n"


@dataclass
class FakeMetrics:
    content: str | None = None
    urls: list[str] = field(default_factory=list)

    def get(self, url: str) -> str:
        self.urls.append(url)
        if self.content is None:
            raise smoke.ProbeError
        return self.content


@dataclass
class WatchHarness:
    home: Path
    storage_dir: Path
    metrics: FakeMetrics = field(default_factory=FakeMetrics)
    now: float = float(START)
    free: int | None = 10_000 * GIB
    stderr: str = ""
    log_file: str | None = None

    def run(self, content: str | None, *, at_minute: float | None = None) -> int:
        if at_minute is not None:
            self.now = START + at_minute * MINUTE
        self.metrics.content = content
        stdout = StringIO()
        stderr = StringIO()
        environment = {"HOME": str(self.home), "OTELBOX_STORAGE_DIR": str(self.storage_dir)}
        if self.log_file is not None:
            environment[watch.LOG_ENV] = self.log_file
        result = watch.main(
            platform_name="Darwin",
            environment=environment,
            http=self.metrics,
            disk_free=self.disk_free,
            clock=lambda: self.now,
            stdout=stdout,
            stderr=stderr,
        )
        self.stderr = stderr.getvalue()
        return result

    def disk_free(self, path: Path) -> int | None:
        assert path == self.storage_dir
        return self.free

    @property
    def state_path(self) -> Path:
        return self.home / ".local/state/otelbox/watch.json"

    @property
    def inbox_dir(self) -> Path:
        return self.home / ".local/state/inbox"

    def entries(self) -> dict[str, Entry]:
        if not self.inbox_dir.is_dir():
            return {}
        documents: list[Entry] = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(self.inbox_dir.glob("*.json"))
        ]
        return {str(document["key"]): document for document in documents}

    def leftovers(self) -> list[str]:
        if not self.inbox_dir.is_dir():
            return []
        return [path.name for path in self.inbox_dir.iterdir() if path.name.startswith(".")]


@pytest.fixture
def harness(tmp_path: Path) -> WatchHarness:
    return WatchHarness(tmp_path / "home", tmp_path / "home/.local/state/otelbox/edge")


class TestQueueSeries:
    def test_pairs_size_and_capacity_by_label_set(self) -> None:
        snapshot = smoke.MetricsSnapshot.parse(exposition({"traces": 25 * GIB}))

        series = snapshot.queue_series()

        assert series is not None
        assert sorted(series.values()) == [(0, CAPACITY), (0, CAPACITY), (25 * GIB, CAPACITY)]
        assert {watch.signal_of(key) for key in series} == {"traces", "metrics", "logs"}


class TestQueueFill:
    def test_a_queue_below_half_full_is_not_reported(self, harness: WatchHarness) -> None:
        result = harness.run(exposition({"traces": 49 * GIB}, {"traces": 1}))

        assert result == 0
        assert harness.entries() == {}
        assert harness.state_path.is_file()

    def test_half_full_leaves_one_warning_entry_once(self, harness: WatchHarness) -> None:
        harness.run(exposition({"traces": 50 * GIB}, {"traces": 1}), at_minute=0)
        harness.run(exposition({"traces": 60 * GIB}, {"traces": 2}), at_minute=5)

        assert harness.entries() == {
            "queue_fill": {
                "version": 1,
                "source": "otelbox-edge-watch",
                "key": "queue_fill",
                "severity": "warning",
                "title": "otelbox edge queue is filling",
                "body": "traces queue is 50% full; the edge refuses telemetry once it is full.",
                "log": None,
                "first_seen": START,
                "last_seen": START,
                "count": 1,
            }
        }

    def test_escalation_to_critical_replaces_the_entry_and_counts_it(
        self, harness: WatchHarness
    ) -> None:
        harness.run(exposition({"logs": 55 * GIB}, {"logs": 1}), at_minute=0)
        harness.run(exposition({"logs": 85 * GIB}, {"logs": 2}), at_minute=5)
        harness.run(exposition({"logs": 90 * GIB}, {"logs": 3}), at_minute=10)

        entry = harness.entries()["queue_fill"]
        assert entry["severity"] == "critical"
        assert entry["body"] == (
            "logs queue is 85% full; the edge refuses telemetry once it is full."
        )
        assert entry["first_seen"] == START
        assert entry["last_seen"] == START + 5 * 60
        assert entry["count"] == 2

    def test_a_level_that_cleared_is_reported_again_when_it_returns(
        self, harness: WatchHarness
    ) -> None:
        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}), at_minute=0)
        harness.run(exposition({"traces": 10 * GIB}, {"traces": 2}), at_minute=5)
        harness.run(exposition({"traces": 85 * GIB}, {"traces": 3}), at_minute=10)

        entry = harness.entries()["queue_fill"]
        assert entry["count"] == 2
        assert entry["first_seen"] == START
        assert entry["last_seen"] == START + 10 * 60

    def test_a_dismissed_entry_is_not_posted_again_while_the_level_holds(
        self, harness: WatchHarness
    ) -> None:
        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}), at_minute=0)
        for path in harness.inbox_dir.glob("*.json"):
            path.unlink()

        harness.run(exposition({"traces": 86 * GIB}, {"traces": 2}), at_minute=5)

        assert harness.entries() == {}

    def test_each_condition_has_its_own_entry(self, harness: WatchHarness) -> None:
        harness.free = 6 * GIB

        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        assert sorted(harness.entries()) == ["disk", "queue_fill"]


class TestStalledDrain:
    def test_a_non_empty_queue_that_sends_nothing_for_30_minutes_warns(
        self, harness: WatchHarness
    ) -> None:
        stuck = exposition({"traces": GIB}, {"traces": 7})

        for minute in range(0, 30, 5):
            harness.run(stuck, at_minute=minute)
        assert harness.entries() == {}

        harness.run(stuck, at_minute=30)
        harness.run(stuck, at_minute=35)

        entry = harness.entries()["stall"]
        assert (entry["severity"], entry["title"], entry["count"]) == (
            "warning",
            "otelbox edge is not sending",
            1,
        )
        assert entry["body"] == (
            "Nothing sent for 30 min while the traces queue holds data; "
            "the gateway looks unreachable."
        )
        assert entry["last_seen"] == START + 30 * 60

    def test_progress_restarts_the_stall_clock(self, harness: WatchHarness) -> None:
        for step, minute in enumerate(range(0, 60, 5)):
            harness.run(exposition({"traces": GIB}, {"traces": 7 + step // 4}), at_minute=minute)

        assert harness.entries() == {}

    def test_an_empty_queue_never_stalls(self, harness: WatchHarness) -> None:
        for minute in range(0, 65, 5):
            harness.run(exposition({}, {"traces": 7}), at_minute=minute)

        assert harness.entries() == {}

    def test_a_gap_between_runs_restarts_the_stall_clock(self, harness: WatchHarness) -> None:
        stuck = exposition({"metrics": GIB}, {"metrics": 3})

        harness.run(stuck, at_minute=0)
        harness.run(stuck, at_minute=40)
        harness.run(stuck, at_minute=45)

        assert harness.entries() == {}

    def test_drain_resumes_clears_the_warning(self, harness: WatchHarness) -> None:
        stuck = exposition({"traces": GIB}, {"traces": 7})
        for minute in range(0, 35, 5):
            harness.run(stuck, at_minute=minute)
        harness.run(exposition({}, {"traces": 9}), at_minute=35)

        assert json.loads(harness.state_path.read_text(encoding="utf-8"))["notified"]["stall"] == (
            "ok"
        )


class TestVolumeSpace:
    def test_unused_queue_capacity_beyond_free_space_is_quiet(self, harness: WatchHarness) -> None:
        # 3 x 100 GiB of queue capacity against 168 GiB free, with a WAL that is
        # not growing: nothing is at risk, so nothing is reported.
        harness.free = 168 * GIB
        for minute in range(0, 35, 5):
            harness.run(exposition({"traces": 8 * 1024**2}, {"traces": minute}), at_minute=minute)

        assert harness.entries() == {}
        state = json.loads(harness.state_path.read_text(encoding="utf-8"))
        assert state["notified"]["disk"] == "ok"

    def test_free_space_below_the_floor_is_a_critical_entry(self, harness: WatchHarness) -> None:
        harness.free = 6 * GIB

        harness.run(exposition({"traces": 512 * 1024**2}, {"traces": 1}))

        entry = harness.entries()["disk"]
        assert entry["severity"] == "critical"
        assert entry["title"] == "otelbox edge WAL volume is filling"
        assert entry["body"] == (
            "Only 6.0 GiB free on the WAL volume, which holds 512 MiB of queued telemetry; "
            "the edge cannot buffer an outage much longer."
        )
        assert set(harness.entries()) == {"disk"}
        state = json.loads(harness.state_path.read_text(encoding="utf-8"))
        assert state["notified"]["disk"] == "critical"

    def test_growth_that_fills_the_disk_within_a_day_is_a_warning_entry(
        self, harness: WatchHarness
    ) -> None:
        harness.free = 40 * GIB

        for minute, queued in ((0, 0), (5, 1), (10, 1.5), (15, 2)):
            harness.run(exposition({"traces": queued * GIB}), at_minute=minute)

        entry = harness.entries()["disk"]
        assert entry["severity"] == "warning"
        assert entry["count"] == 1
        assert entry["body"] == (
            "The WAL holds 2.0 GiB and grows 8.0 GiB/h; at that rate the 40.0 GiB free "
            "on its volume runs out in about 5 h."
        )

    def test_growth_that_leaves_more_than_a_day_is_quiet(self, harness: WatchHarness) -> None:
        harness.free = 400 * GIB

        for minute, queued in ((0, 0), (5, 1), (10, 1.5), (15, 2)):
            harness.run(exposition({"traces": queued * GIB}), at_minute=minute)

        assert harness.entries() == {}

    def test_growth_seen_for_less_than_the_window_is_quiet(self, harness: WatchHarness) -> None:
        harness.free = 40 * GIB

        harness.run(exposition({}), at_minute=0)
        harness.run(exposition({"traces": 2 * GIB}), at_minute=10)

        assert harness.entries() == {}

    def test_a_shrinking_backlog_restarts_the_measurement(self, harness: WatchHarness) -> None:
        harness.free = 40 * GIB

        harness.run(exposition({"traces": 2 * GIB}), at_minute=0)
        harness.run(exposition({"traces": 3 * GIB}), at_minute=5)
        harness.run(exposition({"traces": GIB}), at_minute=10)
        harness.run(exposition({"traces": GIB + 64 * 1024**2}), at_minute=25)

        assert harness.entries() == {}

    def test_a_gap_between_runs_restarts_the_measurement(self, harness: WatchHarness) -> None:
        harness.free = 40 * GIB

        harness.run(exposition({}), at_minute=0)
        harness.run(exposition({"traces": 8 * GIB}), at_minute=60)

        assert harness.entries() == {}

    def test_growth_that_stops_clears_the_warning(self, harness: WatchHarness) -> None:
        harness.free = 40 * GIB
        for minute, queued in ((0, 0), (5, 1), (10, 1.5), (15, 2)):
            harness.run(exposition({"traces": queued * GIB}), at_minute=minute)

        harness.run(exposition({"traces": GIB}), at_minute=20)

        state = json.loads(harness.state_path.read_text(encoding="utf-8"))
        assert state["notified"]["disk"] == "ok"

    def test_unreadable_free_space_is_reported_not_posted(self, harness: WatchHarness) -> None:
        harness.free = None

        result = harness.run(exposition())

        assert result == 0
        assert harness.entries() == {}
        assert "cannot read free space" in harness.stderr


class TestRunBoundaries:
    def test_unavailable_metrics_check_nothing_and_keep_state(self, harness: WatchHarness) -> None:
        result = harness.run(None)

        assert result == 1
        assert harness.entries() == {}
        assert not harness.state_path.exists()
        assert "metrics :8888 unavailable" in harness.stderr

    def test_metrics_without_queues_check_nothing(self, harness: WatchHarness) -> None:
        result = harness.run("otelcol_process_uptime_seconds_total 5\n")

        assert result == 1
        assert harness.entries() == {}

    def test_an_uneventful_run_creates_no_inbox(self, harness: WatchHarness) -> None:
        harness.run(exposition({"traces": GIB}, {"traces": 1}))

        assert not harness.inbox_dir.exists()

    def test_the_entry_is_written_under_the_home_inbox_privately(
        self, harness: WatchHarness
    ) -> None:
        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        (path,) = harness.inbox_dir.iterdir()
        assert path.name.startswith("otelbox-edge-watch-")
        assert path.stat().st_mode & 0o777 == 0o600
        assert harness.inbox_dir.stat().st_mode & 0o777 == 0o700
        assert harness.leftovers() == []

    def test_the_entry_names_the_launchd_log_the_agent_sets(self, harness: WatchHarness) -> None:
        harness.log_file = "/Users/me/Library/Logs/otelbox-edge-watch.log"

        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        assert watch.LOG_ENV == "OTELBOX_EDGE_WATCH_LOG_FILE"
        assert harness.entries()["queue_fill"]["log"] == (
            "/Users/me/Library/Logs/otelbox-edge-watch.log"
        )

    def test_every_condition_names_the_log(self, harness: WatchHarness) -> None:
        harness.log_file = "/logs/watch.log"
        harness.free = 6 * GIB

        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        entries = harness.entries()
        assert set(entries) == {"queue_fill", "disk"}
        assert {entry["log"] for entry in entries.values()} == {"/logs/watch.log"}

    @pytest.mark.parametrize("log_file", [None, ""], ids=["unset", "empty"])
    def test_a_run_from_a_shell_has_no_log(
        self, harness: WatchHarness, log_file: str | None
    ) -> None:
        harness.log_file = log_file

        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        assert harness.entries()["queue_fill"]["log"] is None

    def test_an_entry_that_cannot_be_written_is_retried_and_the_exit_code_stays_zero(
        self, harness: WatchHarness
    ) -> None:
        harness.inbox_dir.parent.mkdir(parents=True)
        harness.inbox_dir.write_text("a file where the inbox directory should be", encoding="utf-8")

        first = harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}), at_minute=0)
        first_stderr = harness.stderr
        state = json.loads(harness.state_path.read_text(encoding="utf-8"))
        harness.inbox_dir.unlink()
        second = harness.run(exposition({"traces": 85 * GIB}, {"traces": 2}), at_minute=5)

        assert (first, second) == (0, 0)
        assert "inbox entry failed" in first_stderr
        assert "traces queue is 85% full" in first_stderr
        assert state["notified"].get("queue_fill", "ok") == "ok"
        entry = harness.entries()["queue_fill"]
        assert (entry["count"], entry["first_seen"]) == (1, START + 5 * 60)

    def test_an_unwritable_inbox_directory_leaves_no_staging_file_and_keeps_the_exit_code(
        self, harness: WatchHarness
    ) -> None:
        harness.inbox_dir.mkdir(parents=True, mode=0o700)
        harness.inbox_dir.chmod(0o500)
        try:
            result = harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))
        finally:
            harness.inbox_dir.chmod(0o700)

        assert result == 0
        assert "inbox entry failed" in harness.stderr
        assert list(harness.inbox_dir.iterdir()) == []

    def test_a_failed_entry_does_not_hide_the_other_conditions(self, harness: WatchHarness) -> None:
        harness.free = 6 * GIB
        harness.inbox_dir.parent.mkdir(parents=True)
        harness.inbox_dir.write_text("blocked", encoding="utf-8")

        harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        state = json.loads(harness.state_path.read_text(encoding="utf-8"))
        assert harness.stderr.count("inbox entry failed") == 2
        assert state["notified"].get("queue_fill", "ok") == "ok"
        assert state["notified"].get("disk", "ok") == "ok"
        assert state["last_run"] == harness.now

    def test_corrupt_state_is_replaced(self, harness: WatchHarness) -> None:
        harness.state_path.parent.mkdir(parents=True)
        harness.state_path.write_text("{not json", encoding="utf-8")

        result = harness.run(exposition({"traces": 85 * GIB}, {"traces": 1}))

        assert result == 0
        assert set(harness.entries()) == {"queue_fill"}
        state = json.loads(harness.state_path.read_text(encoding="utf-8"))
        assert state["notified"]["queue_fill"] == "critical"

    def test_missing_storage_dir_is_a_configuration_error(self, harness: WatchHarness) -> None:
        stderr = StringIO()

        result = watch.main(
            platform_name="Darwin",
            environment={"HOME": str(harness.home)},
            http=harness.metrics,
            stderr=stderr,
        )

        assert result == 2
        assert "OTELBOX_STORAGE_DIR is not set" in stderr.getvalue()
        assert harness.metrics.urls == []

    def test_other_platforms_do_nothing(self, harness: WatchHarness) -> None:
        result = watch.main(
            platform_name="Linux",
            environment={},
            http=harness.metrics,
            stderr=StringIO(),
        )

        assert result == 0
        assert harness.metrics.urls == []
