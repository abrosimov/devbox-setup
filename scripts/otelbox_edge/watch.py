from __future__ import annotations

import json
import os
import platform
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, TextIO

from otelbox_edge import inbox
from otelbox_edge.smoke import (
    METRICS_URL,
    LoopbackHttpClient,
    MetricsSnapshot,
    ProbeError,
)

if TYPE_CHECKING:
    from collections.abc import Callable

GIB = 1024**3
MIB = 1024**2
# Below this much free space the WAL can absorb little more of an outage,
# whatever the queues' configured capacity.
FREE_FLOOR_BYTES = 10 * GIB
# A growing WAL is reported when, at its observed rate, the volume fills sooner
# than this; the rate is trusted only once growth was seen for GROWTH_WINDOW.
FILL_HORIZON_SECONDS = 24 * 60 * 60
GROWTH_WINDOW_SECONDS = 15 * 60
WARNING_FILL = 0.5
CRITICAL_FILL = 0.8
STALL_SECONDS = 30 * 60
# A longer gap between runs means the Mac slept, so nothing was observed not draining.
OBSERVATION_GAP_SECONDS = 15 * 60
STATE_PATH = ".local/state/otelbox/watch.json"
# Set by the launchd agent to its StandardOutPath; a run from a shell writes to its terminal.
LOG_ENV = "OTELBOX_EDGE_WATCH_LOG_FILE"
INBOX_SOURCE = "otelbox-edge-watch"
INBOX_TITLES = {
    "queue_fill": "otelbox edge queue is filling",
    "stall": "otelbox edge is not sending",
    "disk": "otelbox edge WAL volume is filling",
}
LEVELS = ("ok", "warning", "critical")
SENT_PREFIXES = {
    "traces": "otelcol_exporter_sent_spans",
    "metrics": "otelcol_exporter_sent_metric_points",
    "logs": "otelcol_exporter_sent_log_records",
    "profiles": "otelcol_exporter_sent_profile_samples",
}
DATA_TYPE_LABEL = re.compile(r'data_type="([^"]*)"')


class MetricsPort(Protocol):
    def get(self, url: str) -> str: ...


@dataclass(frozen=True)
class Alert:
    level: str
    message: str


@dataclass
class Drain:
    sent: int
    since: float


@dataclass
class Backlog:
    """Queued bytes since the WAL last stopped shrinking, and the latest sample."""

    start: float
    since: float
    last: float

    @classmethod
    def parse(cls, document: object) -> Backlog | None:
        if not isinstance(document, dict):
            return None
        start, since, last = (document.get(key) for key in ("start", "since", "last"))
        if not (
            isinstance(start, (int, float))
            and isinstance(since, (int, float))
            and isinstance(last, (int, float))
        ):
            return None
        return cls(float(start), float(since), float(last))


@dataclass
class WatchState:
    last_run: float | None = None
    notified: dict[str, str] = field(default_factory=dict)
    drains: dict[str, Drain] = field(default_factory=dict)
    backlog: Backlog | None = None

    @classmethod
    def load(cls, path: Path) -> WatchState:
        try:
            document: object = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        if not isinstance(document, dict):
            return cls()
        state = cls()
        last_run = document.get("last_run")
        if isinstance(last_run, (int, float)):
            state.last_run = float(last_run)
        notified = document.get("notified")
        if isinstance(notified, dict):
            state.notified = {
                str(condition): level for condition, level in notified.items() if level in LEVELS
            }
        drains = document.get("drains")
        if isinstance(drains, dict):
            for signal, drain in drains.items():
                if not isinstance(drain, dict):
                    continue
                sent = drain.get("sent")
                since = drain.get("since")
                if isinstance(sent, int) and isinstance(since, (int, float)):
                    state.drains[str(signal)] = Drain(sent, float(since))
        state.backlog = Backlog.parse(document.get("backlog"))
        return state

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        document = {
            "last_run": self.last_run,
            "notified": self.notified,
            "drains": {
                signal: {"sent": drain.sent, "since": drain.since}
                for signal, drain in self.drains.items()
            },
            "backlog": None
            if self.backlog is None
            else {
                "start": self.backlog.start,
                "since": self.backlog.since,
                "last": self.backlog.last,
            },
        }
        staging = path.with_name(f".{path.name}.tmp")
        staging.write_text(json.dumps(document, indent=2, sort_keys=True), encoding="utf-8")
        staging.replace(path)


class Watch:
    def __init__(
        self,
        http: MetricsPort,
        *,
        storage_dir: Path,
        state_path: Path,
        inbox_dir: Path,
        log: Path | None,
        clock: Callable[[], float],
        disk_free: Callable[[Path], int | None],
        stdout: TextIO,
        stderr: TextIO,
    ) -> None:
        self.http = http
        self.storage_dir = storage_dir
        self.state_path = state_path
        self.inbox_dir = inbox_dir
        self.log = log
        self.clock = clock
        self.disk_free = disk_free
        self.stdout = stdout
        self.stderr = stderr

    def run(self) -> int:
        try:
            snapshot = MetricsSnapshot.parse(self.http.get(METRICS_URL))
        except ProbeError:
            print(
                "otelbox-edge-watch: metrics :8888 unavailable; nothing checked", file=self.stderr
            )
            return 1
        series = snapshot.queue_series()
        if not series:
            print("otelbox-edge-watch: no finite exporter queue metrics on :8888", file=self.stderr)
            return 1
        now = self.clock()
        state = WatchState.load(self.state_path)
        alerts = {
            "queue_fill": self.queue_fill(series),
            "stall": self.stall(snapshot, series, state, now),
            "disk": self.disk(series, state, now),
        }
        failed = False
        for condition, alert in alerts.items():
            level = "ok" if alert is None else alert.level
            previous = state.notified.get(condition, "ok")
            if alert is not None and LEVELS.index(level) > LEVELS.index(previous):
                # Left unrecorded, so the next run posts it again.
                if not self.post(condition, alert, now):
                    continue
                print(f"otelbox-edge-watch: {level}: {alert.message}", file=self.stdout)
            state.notified[condition] = level
        state.last_run = now
        try:
            state.save(self.state_path)
        except OSError as error:
            print(f"otelbox-edge-watch: cannot save {self.state_path}: {error}", file=self.stderr)
            failed = True
        return 1 if failed else 0

    def queue_fill(self, series: dict[str, tuple[float, float]]) -> Alert | None:
        key, (size, capacity) = max(series.items(), key=lambda item: item[1][0] / item[1][1])
        fill = size / capacity
        if fill < WARNING_FILL:
            return None
        message = (
            f"{signal_of(key) or 'A'} queue is {fill:.0%} full; "
            "the edge refuses telemetry once it is full."
        )
        return Alert("critical" if fill >= CRITICAL_FILL else "warning", message)

    def stall(
        self,
        snapshot: MetricsSnapshot,
        series: dict[str, tuple[float, float]],
        state: WatchState,
        now: float,
    ) -> Alert | None:
        observed = state.last_run is not None and now - state.last_run <= OBSERVATION_GAP_SECONDS
        stalled: list[tuple[str, float]] = []
        for key, (size, _capacity) in series.items():
            signal = signal_of(key)
            prefix = SENT_PREFIXES.get(signal)
            if prefix is None:
                continue
            sent = snapshot.sum_prefix(prefix)
            if sent is None:
                continue
            drain = state.drains.get(signal)
            if size <= 0 or not observed or drain is None or drain.sent != sent:
                state.drains[signal] = Drain(sent, now)
            elif now - drain.since >= STALL_SECONDS:
                stalled.append((signal, now - drain.since))
        if not stalled:
            return None
        signals = ", ".join(signal for signal, _seconds in stalled)
        minutes = round(max(seconds for _signal, seconds in stalled) / 60)
        return Alert(
            "warning",
            f"Nothing sent for {minutes} min while the {signals} queue holds data; "
            "the gateway looks unreachable.",
        )

    def disk(
        self, series: dict[str, tuple[float, float]], state: WatchState, now: float
    ) -> Alert | None:
        # Unused queue capacity is not a risk by itself: whether the profile's
        # queues fit the volume is reported when the playbook deploys them. Here
        # only a volume that is already nearly full, or a WAL growing fast
        # enough to fill it within FILL_HORIZON_SECONDS, is reported.
        queued = sum(size for size, _capacity in series.values())
        growth = self.track_backlog(queued, state, now)
        free = self.disk_free(self.storage_dir)
        if free is None:
            print(
                f"otelbox-edge-watch: cannot read free space for {self.storage_dir}",
                file=self.stderr,
            )
            return None
        if free < FREE_FLOOR_BYTES:
            return Alert(
                "critical",
                f"Only {human_bytes(free)} free on the WAL volume, which holds "
                f"{human_bytes(queued)} of queued telemetry; "
                "the edge cannot buffer an outage much longer.",
            )
        if growth is None or growth <= 0:
            return None
        seconds_left = free / growth
        if seconds_left >= FILL_HORIZON_SECONDS:
            return None
        return Alert(
            "warning",
            f"The WAL holds {human_bytes(queued)} and grows {human_bytes(growth * 3600)}/h; "
            f"at that rate the {human_bytes(free)} free on its volume runs out "
            f"in about {seconds_left / 3600:.0f} h.",
        )

    @staticmethod
    def track_backlog(queued: float, state: WatchState, now: float) -> float | None:
        """Record this sample; return bytes per second of sustained growth, if measured.

        The measurement restarts whenever the WAL shrinks or runs were not
        observed back to back (the Mac slept), so a draining queue or a jump
        across sleep never reads as growth.
        """
        backlog = state.backlog
        observed = state.last_run is not None and now - state.last_run <= OBSERVATION_GAP_SECONDS
        if backlog is None or not observed or queued < backlog.last:
            state.backlog = Backlog(queued, now, queued)
            return None
        backlog.last = queued
        elapsed = now - backlog.since
        if elapsed < GROWTH_WINDOW_SECONDS:
            return None
        return (queued - backlog.start) / elapsed

    def post(self, condition: str, alert: Alert, now: float) -> bool:
        try:
            inbox.post(
                self.inbox_dir,
                source=INBOX_SOURCE,
                key=condition,
                severity=alert.level,
                title=INBOX_TITLES[condition],
                body=alert.message,
                log=self.log,
                now=int(now),
            )
        except OSError as error:
            print(
                f"otelbox-edge-watch: inbox entry failed ({error}): {alert.message}",
                file=self.stderr,
            )
            return False
        return True


def human_bytes(count: float) -> str:
    if count >= GIB:
        return f"{count / GIB:.1f} GiB"
    return f"{count / MIB:.0f} MiB"


def signal_of(series_key: str) -> str:
    match = DATA_TYPE_LABEL.search(series_key)
    return match.group(1) if match else ""


def free_bytes(path: Path) -> int | None:
    try:
        stats = os.statvfs(path)
    except OSError:
        return None
    return stats.f_bavail * stats.f_frsize


def main(
    *,
    platform_name: str | None = None,
    environment: dict[str, str] | None = None,
    http: MetricsPort | None = None,
    disk_free: Callable[[Path], int | None] = free_bytes,
    clock: Callable[[], float] = time.time,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    current_platform = platform.system() if platform_name is None else platform_name
    if current_platform != "Darwin":
        print("otelbox-edge-watch: macOS only.", file=stderr)
        return 0
    env = dict(os.environ if environment is None else environment)
    storage_dir = env.get("OTELBOX_STORAGE_DIR")
    if not storage_dir:
        print("otelbox-edge-watch: OTELBOX_STORAGE_DIR is not set", file=stderr)
        return 2
    log = env.get(LOG_ENV)
    watch = Watch(
        LoopbackHttpClient() if http is None else http,
        storage_dir=Path(storage_dir),
        state_path=Path(env["HOME"]) / STATE_PATH,
        inbox_dir=Path(env["HOME"]) / inbox.INBOX_DIR,
        log=Path(log) if log else None,
        clock=clock,
        disk_free=disk_free,
        stdout=stdout,
        stderr=stderr,
    )
    return watch.run()
