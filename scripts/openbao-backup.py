#!/usr/bin/python3
"""Run the server repository's OpenBao backup once and log its outcome.

Run daily by the `local.openbao-backup` LaunchAgent. The backup itself (snapshot,
download, verification, retention) is `task sys:providers:openbao:backup` in the server
repository's checkout; this script only reads the checkout and the inventory host from
the local config, runs that task with a time limit and appends its output and result
to the log. A Mac without the config does nothing.

A failed run, an invalid config, a log that cannot be opened, an unexpected error and
every finding about the automation secret ID status that the server repository's backup
writes next to the snapshots also leave an entry in the inbox (~/.local/state/inbox/,
format in README.md, section "Inbox").
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, TextIO

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from types import FrameType

TASK = "task"
BACKUP_TASK = "sys:providers:openbao:backup"
TASKFILE = "Taskfile.yml"
# go-task's exit code when the named task, or a task it calls, does not exist.
TASK_NOT_FOUND_EXIT = 200
# Ample for one snapshot plus a `uv` environment sync; a hung run must not block the
# next day's.
RUN_TIMEOUT_SECONDS = 900
TERMINATE_GRACE_SECONDS = 10
SESSION_POLL_SECONDS = 0.1
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_CONFIG = 2
LOG_MAX_BYTES = 1_048_576
CONFIG_KEYS = frozenset({"checkout", "inventory_host"})
INVENTORY_HOST = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")

ROTATE_AUTOMATION_TASK = "sys:providers:openbao:rotate-automation-secret-id"
RECONCILE_POLICY_TASK = "sys:providers:openbao:reconcile-automation-policy"
AUTOMATION_STATUS_FILE = "automation-secret-id.json"
SECRET_ID_WARN_DAYS = 14
SECRET_ID_STATUS_MAX_AGE_DAYS = 3
SECRET_ID_LOOKUPS = frozenset({"ok", "forbidden"})
UTC_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
# Not datetime.UTC, which needs Python 3.11: the system interpreter is Python 3.9.
UTC = timezone(timedelta(0))

INBOX_DIR = ".local/state/inbox"
INBOX_SOURCE = "openbao-backup"
INBOX_FORMAT_VERSION = 1
SEVERITY_WARNING = "warning"
SEVERITY_CRITICAL = "critical"

DEFAULT_CONFIG = "~/.config/openbao-backup/config.json"
DEFAULT_LOG = "~/Library/Logs/openbao-backup.log"
DEFAULT_BACKUPS = "~/Backups/openbao"


class ConfigError(Exception):
    pass


class ConfigMissingError(ConfigError):
    pass


class SecretIdStatusError(Exception):
    pass


class SecretIdStatusMissingError(SecretIdStatusError):
    pass


class InboxError(Exception):
    pass


class StoppedBySignalError(Exception):
    def __init__(self, signal_name: str) -> None:
        super().__init__(signal_name)
        self.signal_name = signal_name


@dataclass(frozen=True)
class Config:
    checkout: Path
    inventory_host: str

    @property
    def command(self) -> list[str]:
        return [TASK, BACKUP_TASK, f"HOST={self.inventory_host}"]


@dataclass(frozen=True)
class Outcome:
    code: int
    message: str


@dataclass(frozen=True)
class SecretIdStatus:
    checked_at: datetime
    lookup_forbidden: bool
    expires_at: datetime | None


@dataclass(frozen=True)
class Finding:
    message: str
    detail: str = ""
    key: str = ""
    severity: str = SEVERITY_WARNING
    post: bool = True

    @property
    def log_text(self) -> str:
        return f"{self.message} {self.detail}" if self.detail else self.message


@dataclass(frozen=True)
class Report:
    key: str
    severity: str
    title: str
    body: str


class Runner(Protocol):
    def run(self, argv: Sequence[str], *, cwd: Path, output: TextIO, timeout: float) -> int: ...


class Inbox(Protocol):
    def post(self, report: Report) -> None: ...


class InboxDirectory:
    def __init__(
        self, directory: Path, *, log: Path | None, clock: Callable[[], float] = time.time
    ) -> None:
        self.__directory = directory
        self.__log = log
        self.__clock = clock

    def post(self, report: Report) -> None:
        try:
            _write_inbox_entry(self.__directory, report, self.__log, int(self.__clock()))
        except OSError as error:
            reason = f"cannot write an entry in {self.__directory}: {error.strerror or error}"
            raise InboxError(reason) from error


def _write_inbox_entry(directory: Path, report: Report, log: Path | None, now: int) -> None:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{INBOX_SOURCE}\0{report.key}".encode()).hexdigest()[:16]
    target = directory / f"{INBOX_SOURCE}-{digest}.json"
    first_seen, count = _previous_sighting(target, now)
    document = {
        "version": INBOX_FORMAT_VERSION,
        "source": INBOX_SOURCE,
        "key": report.key,
        "severity": report.severity,
        "title": report.title,
        "body": report.body,
        "log": None if log is None else str(log),
        "first_seen": first_seen,
        "last_seen": now,
        "count": count,
    }
    # mkstemp creates the file 0600; the leading dot keeps the bar from reading it half-written.
    descriptor, staging_name = tempfile.mkstemp(prefix=".", suffix=".tmp", dir=directory)
    staging = Path(staging_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(document, stream, indent=2)
            stream.write("\n")
        staging.replace(target)
    except BaseException:
        with contextlib.suppress(OSError):
            staging.unlink(missing_ok=True)
        raise


def _previous_sighting(path: Path, now: int) -> tuple[int, int]:
    try:
        document: object = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, RecursionError, ValueError):
        return now, 1
    if not isinstance(document, dict):
        return now, 1
    first_seen = document.get("first_seen")
    count = document.get("count")
    if (
        isinstance(first_seen, int)
        and not isinstance(first_seen, bool)
        and isinstance(count, int)
        and not isinstance(count, bool)
        and count >= 1
    ):
        return first_seen, count + 1
    return now, 1


class SubprocessRunner:
    def run(self, argv: Sequence[str], *, cwd: Path, output: TextIO, timeout: float) -> int:
        # launchd stops the agent with SIGTERM to this process only; the handler turns it
        # into an exception, so the task's session is stopped as on a timeout.
        previous = signal.signal(signal.SIGTERM, _raise_stopped)
        try:
            # A session of its own, so a stop reaches ansible-playbook and ssh too,
            # not only `task`.
            process = subprocess.Popen(
                list(argv),
                cwd=cwd,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                return process.wait(timeout=timeout)
            except BaseException:
                signal.signal(signal.SIGTERM, signal.SIG_IGN)
                _stop_session(process)
                raise
        finally:
            signal.signal(signal.SIGTERM, previous)


def _raise_stopped(signum: int, _frame: FrameType | None) -> None:
    signal.signal(signum, signal.SIG_IGN)
    raise StoppedBySignalError(signal.Signals(signum).name)


def _stop_session(process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + TERMINATE_GRACE_SECONDS
    _signal_session(process.pid, signal.SIGTERM)
    with contextlib.suppress(subprocess.TimeoutExpired):
        process.wait(timeout=TERMINATE_GRACE_SECONDS)
    # The leader may exit while another member of its session ignores SIGTERM.
    while time.monotonic() < deadline and _signal_session(process.pid, 0):
        time.sleep(SESSION_POLL_SECONDS)
    _signal_session(process.pid, signal.SIGKILL)
    process.wait()


def _signal_session(session_id: int, signum: int) -> bool:
    try:
        os.killpg(session_id, signum)
    # macOS answers EPERM, not ESRCH, when every member left is an unreaped zombie.
    except (ProcessLookupError, PermissionError):
        return False
    return True


def load_config(path: Path) -> Config:
    try:
        document: object = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        message = f"not configured: no {path}"
        raise ConfigMissingError(message) from error
    except OSError as error:
        message = f"cannot read {path}: {error.strerror or error}"
        raise ConfigError(message) from error
    except ValueError as error:
        message = f"{path} is not valid JSON: {error}"
        raise ConfigError(message) from error
    message = ""
    if not isinstance(document, dict):
        message = f"{path} must hold a JSON object"
        raise ConfigError(message)
    unknown = sorted(str(key) for key in document if key not in CONFIG_KEYS)
    checkout = document.get("checkout")
    checkout_path = _absolute_path(checkout) if isinstance(checkout, str) else None
    inventory_host = document.get("inventory_host")
    # inventory_host reaches argv as HOST=<value>; the pattern keeps it one plain word.
    if unknown:
        message = f"{path}: unknown keys {', '.join(unknown)}"
    elif checkout_path is None:
        message = f"{path}: checkout must be the absolute path of the server repository"
    elif not isinstance(inventory_host, str) or not INVENTORY_HOST.fullmatch(inventory_host):
        message = f"{path}: inventory_host must be the server's inventory host name"
    else:
        return Config(checkout=checkout_path, inventory_host=inventory_host)
    raise ConfigError(message)


def _expand_user(value: str) -> Path | None:
    try:
        return Path(value).expanduser()
    except RuntimeError:  # ~user for a user that does not exist
        return None


def _absolute_path(value: str) -> Path | None:
    path = _expand_user(value)
    return path if path is not None and path.is_absolute() else None


def require_checkout(config: Config) -> None:
    if not (config.checkout / TASKFILE).is_file():
        message = f"checkout {config.checkout} has no {TASKFILE}"
        raise ConfigError(message)


def back_up(config: Config, log: TextIO, runner: Runner) -> Outcome:
    try:
        require_checkout(config)
    except ConfigError as error:
        return Outcome(EXIT_FAILED, str(error))
    log.flush()
    try:
        code = runner.run(
            config.command, cwd=config.checkout, output=log, timeout=RUN_TIMEOUT_SECONDS
        )
    except subprocess.TimeoutExpired:
        return Outcome(EXIT_FAILED, f"timed out after {RUN_TIMEOUT_SECONDS} s; task stopped")
    except StoppedBySignalError as error:
        return Outcome(EXIT_FAILED, f"stopped by signal {error.signal_name}; task stopped")
    except FileNotFoundError:
        return Outcome(EXIT_FAILED, f"{TASK} not found on PATH ({os.environ.get('PATH', '')})")
    except OSError as error:
        return Outcome(EXIT_FAILED, f"cannot start {TASK}: {error.strerror or error}")
    return _task_outcome(config, code)


def _task_outcome(config: Config, code: int) -> Outcome:
    if code == 0:
        return Outcome(EXIT_OK, "backup ok (exit code 0)")
    if code == TASK_NOT_FOUND_EXIT:
        return Outcome(
            EXIT_FAILED,
            f"backup failed (exit code {code}): {TASK} has no {BACKUP_TASK} or a task it calls"
            f' in {config.checkout}; if it was renamed, find the new name with "{TASK} --list-all"'
            " there, set it in scripts/openbao-backup.py of devbox-setup and run"
            ' "make openbao-backup-push"',
        )
    return Outcome(EXIT_FAILED, f"backup failed (exit code {code})")


def load_secret_id_status(path: Path) -> SecretIdStatus:
    try:
        document: object = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        message = f"no {path}"
        raise SecretIdStatusMissingError(message) from error
    except OSError as error:
        message = f"cannot read {path}: {error.strerror or error}"
        raise SecretIdStatusError(message) from error
    except ValueError as error:
        message = f"{path} is not valid JSON: {error}"
        raise SecretIdStatusError(message) from error
    if not isinstance(document, dict):
        message = f"{path} must hold a JSON object"
        raise SecretIdStatusError(message)
    lookup = document.get("lookup")
    if not isinstance(lookup, str) or lookup not in SECRET_ID_LOOKUPS:
        message = f"{path}: lookup must be one of {', '.join(sorted(SECRET_ID_LOOKUPS))}"
        raise SecretIdStatusError(message)
    if "expires_at" not in document:
        message = f"{path}: expires_at is missing"
        raise SecretIdStatusError(message)
    expires_at = document["expires_at"]
    return SecretIdStatus(
        checked_at=_parse_utc(path, "checked_at", document.get("checked_at")),
        lookup_forbidden=lookup == "forbidden",
        expires_at=None if expires_at is None else _parse_utc(path, "expires_at", expires_at),
    )


def _parse_utc(path: Path, key: str, value: object) -> datetime:
    if isinstance(value, str):
        with contextlib.suppress(ValueError):
            return datetime.strptime(value, UTC_FORMAT).replace(tzinfo=UTC)
    message = f"{path}: {key} must be a UTC time such as 2026-01-31T12:00:00Z"
    raise SecretIdStatusError(message)


def assess_secret_id(status: SecretIdStatus, config: Config, now: datetime) -> list[Finding]:
    host = config.inventory_host
    subject = f"Automation secret ID of {host}"
    status_key = f"secret-id-status:{host}"
    # One entry for the secret ID itself, replaced as it moves from expiring to expired.
    secret_key = f"secret-id:{host}"
    findings: list[Finding] = []
    if now - status.checked_at > timedelta(days=SECRET_ID_STATUS_MAX_AGE_DAYS):
        findings.append(
            Finding(
                f"Secret ID status of {host} is over {SECRET_ID_STATUS_MAX_AGE_DAYS} days old: "
                "look for the failed runs in the log.",
                f"It was last checked at {status.checked_at:{UTC_FORMAT}}: "
                "the backups have not been checking it.",
                key=status_key,
            )
        )
    # Each step takes its own break-glass token. Every step names HOST: the server
    # repository's tasks otherwise default to another server.
    reconcile = (f"{RECONCILE_POLICY_TASK} HOST={host}",)
    rotate = (f"{ROTATE_AUTOMATION_TASK} HOST={host}",)
    if status.lookup_forbidden:
        findings.append(
            Finding(
                f"Backup of {host} may not look up its secret ID: reconcile the policy.",
                _remedy(config, reconcile),
                key=secret_key,
            )
        )
    elif status.expires_at is None:
        # Reconcile first: it pins the role's secret_id_ttl, so the rotated ID expires.
        findings.append(
            Finding(
                f"{subject} never expires: reconcile the policy, then rotate it.",
                _remedy(config, reconcile + rotate),
                key=secret_key,
            )
        )
    else:
        left = status.expires_at - now
        expiry = f"It expires at {status.expires_at:{UTC_FORMAT}}. {_remedy(config, rotate)}"
        if left <= timedelta(0):
            findings.append(
                Finding(
                    f"{subject} has expired: rotate it.",
                    expiry,
                    key=secret_key,
                    severity=SEVERITY_CRITICAL,
                )
            )
        elif left <= timedelta(days=SECRET_ID_WARN_DAYS):
            findings.append(
                Finding(f"{subject} expires {_in_days(left)}: rotate it.", expiry, key=secret_key)
            )
    return findings


def _remedy(config: Config, tasks: Sequence[str]) -> str:
    steps = ", then ".join(f'"{TASK} {task}"' for task in tasks)
    return f"In {config.checkout} run {steps}."


def _in_days(left: timedelta) -> str:
    if left.days == 0:
        return "in less than a day"
    return f"in {left.days} day" if left.days == 1 else f"in {left.days} days"


def secret_id_findings(path: Path, config: Config, now: datetime) -> list[Finding]:
    try:
        status = load_secret_id_status(path)
    except SecretIdStatusMissingError as error:
        return [Finding(f"secret ID status not checked: {error}", post=False)]
    except SecretIdStatusError as error:
        host = config.inventory_host
        return [
            Finding(
                f"Secret ID status of {host} is unusable.",
                str(error),
                key=f"secret-id-status:{host}",
            )
        ]
    return assess_secret_id(status, config, now)


def rotate_log(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if path.stat().st_size > LOG_MAX_BYTES:
            path.replace(path.with_name(path.name + ".1"))
    except FileNotFoundError:
        pass


def _timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _log_line(log: TextIO, clock: Callable[[], str], prefix: str, message: str) -> None:
    log.write(f"{clock()} {prefix}: {message}\n")


def _post(inbox: Inbox, report: Report, log: TextIO, clock: Callable[[], str], prefix: str) -> None:
    try:
        inbox.post(report)
    except InboxError as error:
        _log_line(log, clock, prefix, f"inbox entry failed: {error}")


def _parse_arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Back up the remote OpenBao server with the server repository's task."
    )
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--log", default=DEFAULT_LOG)
    parser.add_argument(
        "--backups",
        default=DEFAULT_BACKUPS,
        help="directory the server repository's backup writes one sub-directory per host into",
    )
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="validate the config and the checkout and exit without running the backup",
    )
    return parser.parse_args(argv)


def main(
    argv: Sequence[str] | None = None,
    *,
    runner: Runner | None = None,
    inbox: Inbox | None = None,
    clock: Callable[[], str] = _timestamp,
    utc_now: Callable[[], datetime] = _utc_now,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    arguments = _parse_arguments(argv)
    if inbox is None:
        inbox = InboxDirectory(Path.home() / INBOX_DIR, log=_expand_user(arguments.log))
    try:
        return _run(arguments, runner, inbox, clock, utc_now, stdout, stderr)
    except Exception as error:
        # Re-raised, so the interpreter still prints the traceback to stderr, the agent's log.
        try:
            log = _expand_user(arguments.log) or arguments.log
            message = f"OpenBao backup crashed: {type(error).__name__}: {error}. See {log}."
            report = Report("crash", SEVERITY_CRITICAL, "OpenBao backup crashed", message)
            _report_on_stderr(report, inbox, stderr)
        except Exception as failure:  # noqa: BLE001  # WHY: the report must not replace the crash
            print(f"openbao-backup: inbox entry failed: {failure}", file=stderr)
        raise


def _run(
    arguments: argparse.Namespace,
    runner: Runner | None,
    inbox: Inbox,
    clock: Callable[[], str],
    utc_now: Callable[[], datetime],
    stdout: TextIO,
    stderr: TextIO,
) -> int:
    values = (arguments.config, arguments.log, arguments.backups)
    config_path, log_path, backups_path = (_expand_user(value) for value in values)
    if config_path is None or log_path is None or backups_path is None:
        unexpanded = next(value for value in values if _expand_user(value) is None)
        print(f"openbao-backup: cannot expand {unexpanded}: no such user", file=stderr)
        return EXIT_CONFIG
    try:
        config = load_config(config_path)
        if arguments.check_config:
            require_checkout(config)
    except ConfigError as error:
        if arguments.check_config:
            print(f"openbao-backup: {error}", file=stderr)
            return EXIT_CONFIG
        return _report_config_error(error, log_path, inbox, clock, stderr)
    if arguments.check_config:
        print(
            f"openbao-backup: config ok ({config.inventory_host} from {config.checkout})",
            file=stdout,
        )
        return EXIT_OK
    host = config.inventory_host
    prefix = f"openbao-backup {host}"
    status_path = backups_path / host / AUTOMATION_STATUS_FILE
    try:
        log = _open_log(log_path)
    except OSError as error:
        title = f"OpenBao backup of {host} did not run"
        message = _unwritable_log_message(title, log_path, error)
        report = Report(_backup_key(host), SEVERITY_CRITICAL, title, message)
        return _report_on_stderr(report, inbox, stderr)
    with log:
        _log_line(log, clock, prefix, f"start {' '.join(config.command)} in {config.checkout}")
        outcome = back_up(config, log, SubprocessRunner() if runner is None else runner)
        _log_line(log, clock, prefix, outcome.message)
        findings = secret_id_findings(status_path, config, utc_now())
        for finding in findings:
            _log_line(log, clock, prefix, finding.log_text)
        for report in _reports(config, outcome, findings, log_path):
            _post(inbox, report, log, clock, prefix)
    return outcome.code


def _backup_key(host: str) -> str:
    return f"backup:{host}"


def _open_log(path: Path) -> TextIO:
    rotate_log(path)
    return path.open("a", encoding="utf-8")


def _report_config_error(
    error: ConfigError,
    log_path: Path,
    inbox: Inbox,
    clock: Callable[[], str],
    stderr: TextIO,
) -> int:
    missing = isinstance(error, ConfigMissingError)
    try:
        log = _open_log(log_path)
    except OSError as log_error:
        if missing:
            # A Mac without the config stays silent, even when its log is unwritable.
            reason = log_error.strerror or log_error
            print(f"openbao-backup: cannot write the log {log_path}: {reason}", file=stderr)
            return EXIT_FAILED
        context = f"OpenBao backup config is invalid: {error}"
        message = _unwritable_log_message(context, log_path, log_error)
        return _report_on_stderr(_config_report(message), inbox, stderr)
    with log:
        _log_line(log, clock, "openbao-backup", str(error))
        if missing:
            return EXIT_OK
        message = f"The OpenBao backup config is invalid: {error}. See {log_path}."
        _post(inbox, _config_report(message), log, clock, "openbao-backup")
    return EXIT_CONFIG


def _config_report(message: str) -> Report:
    return Report("config", SEVERITY_CRITICAL, "OpenBao backup config is invalid", message)


def _unwritable_log_message(context: str, log_path: Path, error: OSError) -> str:
    return f"{context}; cannot write the log {log_path}: {error.strerror or error}."


def _report_on_stderr(report: Report, inbox: Inbox, stderr: TextIO) -> int:
    print(f"openbao-backup: {report.body}", file=stderr)
    try:
        inbox.post(report)
    except InboxError as error:
        print(f"openbao-backup: inbox entry failed: {error}", file=stderr)
    return EXIT_FAILED


def _reports(
    config: Config, outcome: Outcome, findings: Sequence[Finding], log_path: Path
) -> list[Report]:
    see_log = f"See {log_path}."
    reports = [
        Report(finding.key, finding.severity, finding.message, f"{finding.log_text} {see_log}")
        for finding in findings
        if finding.post
    ]
    if outcome.code != EXIT_OK:
        host = config.inventory_host
        failure = f"OpenBao backup of {host}: {outcome.message}."
        title = f"OpenBao backup of {host} failed"
        reports.insert(
            0, Report(_backup_key(host), SEVERITY_CRITICAL, title, f"{failure} {see_log}")
        )
    return reports


if __name__ == "__main__":
    raise SystemExit(main())
