"""Entries in the user's inbox (``~/.local/state/inbox/``); a scheduled job has no terminal.

The format is the contract with the readers (devbox-setup README, "Inbox").
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal

INBOX_DIR = ".local/state/inbox"
# Set by the launchd agent to its StandardOutPath; a run from a shell writes to its terminal.
LOG_ENV = "DRIVE_BACKUP_LOG_FILE"
SOURCE = "drive-backup"
FORMAT_VERSION = 1

type Severity = Literal["info", "warning", "critical"]
type JsonValue = bool | int | float | str | Sequence[JsonValue] | Mapping[str, JsonValue] | None


def default_dir(env: Mapping[str, str]) -> Path:
    return Path(env.get("HOME", "~")).expanduser() / INBOX_DIR


def log_path(env: Mapping[str, str]) -> Path | None:
    log = env.get(LOG_ENV)
    return Path(log) if log else None


def post(
    directory: Path,
    *,
    key: str,
    severity: Severity,
    title: str,
    body: str,
    log: Path | None,
    now: int,
) -> None:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{SOURCE}\0{key}".encode()).hexdigest()[:16]
    target = directory / f"{SOURCE}-{digest}.json"
    first_seen, count = _previous_sighting(target, now)
    document: dict[str, JsonValue] = {
        "version": FORMAT_VERSION,
        "source": SOURCE,
        "key": key,
        "severity": severity,
        "title": title,
        "body": body,
        "log": None if log is None else str(log),
        "first_seen": first_seen,
        "last_seen": now,
        "count": count,
    }
    # mkstemp creates the file 0600; the leading dot keeps readers from seeing it half-written.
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
        document: JsonValue = json.loads(path.read_text(encoding="utf-8"))
    except OSError, RecursionError, ValueError:
        return now, 1
    match document:
        case {"first_seen": int(first_seen), "count": int(count)} if (
            count >= 1 and not isinstance(first_seen, bool) and not isinstance(count, bool)
        ):
            return first_seen, count + 1
        case _:
            return now, 1
