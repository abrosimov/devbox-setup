from __future__ import annotations

import contextlib
import hashlib
import json
import os
import tempfile
from pathlib import Path

INBOX_DIR = ".local/state/inbox"
FORMAT_VERSION = 1


def post(
    directory: Path,
    *,
    source: str,
    key: str,
    severity: str,
    title: str,
    body: str,
    log: Path | None,
    now: int,
) -> None:
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{source}\0{key}".encode()).hexdigest()[:16]
    target = directory / f"{source}-{digest}.json"
    first_seen, count = _previous_sighting(target, now)
    document = {
        "version": FORMAT_VERSION,
        "source": source,
        "key": key,
        "severity": severity,
        "title": title,
        "body": body,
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
