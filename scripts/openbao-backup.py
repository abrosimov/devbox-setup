#!/usr/bin/python3
"""Run the server repository's OpenBao backup once and log its outcome.

Run daily by the `local.openbao-backup` LaunchAgent. The backup itself (snapshot,
download, verification, retention) is `task providers:openbao:backup` in the server
repository's checkout; this script only reads the checkout and the inventory host from
the local config, runs that task with a time limit and appends its output and result
to the log. A Mac without the config does nothing.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, TextIO

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

TASK = "task"
BACKUP_TASK = "providers:openbao:backup"
TASKFILE = "Taskfile.yml"
# The playbook's longest single wait is the 120 s snapshot request; the rest is a
# few dozen SSH round trips and, after a lock change, a `uv` environment sync.
RUN_TIMEOUT_SECONDS = 900
TERMINATE_GRACE_SECONDS = 10
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_CONFIG = 2
LOG_MAX_BYTES = 1_048_576
CONFIG_KEYS = frozenset({"checkout", "inventory_host"})
INVENTORY_HOST = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")

DEFAULT_CONFIG = "~/.config/openbao-backup/config.json"
DEFAULT_LOG = "~/Library/Logs/openbao-backup.log"


class ConfigError(Exception):
    pass


class ConfigMissingError(ConfigError):
    pass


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


class Runner(Protocol):
    def run(self, argv: Sequence[str], *, cwd: Path, output: TextIO, timeout: float) -> int: ...


class SubprocessRunner:
    def run(self, argv: Sequence[str], *, cwd: Path, output: TextIO, timeout: float) -> int:
        # A session of its own, so a timeout stops ansible-playbook and ssh too,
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
        except subprocess.TimeoutExpired:
            _stop_session(process)
            raise


def _stop_session(process: subprocess.Popen[bytes]) -> None:
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=TERMINATE_GRACE_SECONDS)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
    except ProcessLookupError:
        process.wait()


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


def _absolute_path(value: str) -> Path | None:
    try:
        path = Path(value).expanduser()
    except RuntimeError:  # ~user for a user that does not exist
        return None
    return path if path.is_absolute() else None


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
    except FileNotFoundError:
        return Outcome(EXIT_FAILED, f"{TASK} not found on PATH ({os.environ.get('PATH', '')})")
    except OSError as error:
        return Outcome(EXIT_FAILED, f"cannot start {TASK}: {error.strerror or error}")
    if code == 0:
        return Outcome(EXIT_OK, "backup ok (exit code 0)")
    return Outcome(EXIT_FAILED, f"backup failed (exit code {code})")


def rotate_log(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if path.stat().st_size > LOG_MAX_BYTES:
            path.replace(path.with_name(path.name + ".1"))
    except FileNotFoundError:
        pass


def _timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _parse_arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Back up the remote OpenBao server with the server repository's task."
    )
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--log", default=DEFAULT_LOG)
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
    clock: Callable[[], str] = _timestamp,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    arguments = _parse_arguments(argv)
    config_path = Path(arguments.config).expanduser()
    log_path = Path(arguments.log).expanduser()
    try:
        config = load_config(config_path)
        if arguments.check_config:
            require_checkout(config)
    except ConfigError as error:
        if arguments.check_config:
            print(f"openbao-backup: {error}", file=stderr)
            return EXIT_CONFIG
        rotate_log(log_path)
        with log_path.open("a", encoding="utf-8") as log:
            log.write(f"{clock()} openbao-backup: {error}\n")
        return EXIT_OK if isinstance(error, ConfigMissingError) else EXIT_CONFIG
    if arguments.check_config:
        print(
            f"openbao-backup: config ok ({config.inventory_host} from {config.checkout})",
            file=stdout,
        )
        return EXIT_OK
    prefix = f"openbao-backup {config.inventory_host}"
    rotate_log(log_path)
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"{clock()} {prefix}: start {' '.join(config.command)} in {config.checkout}\n")
        outcome = back_up(config, log, SubprocessRunner() if runner is None else runner)
        log.write(f"{clock()} {prefix}: {outcome.message}\n")
    return outcome.code


if __name__ == "__main__":
    raise SystemExit(main())
