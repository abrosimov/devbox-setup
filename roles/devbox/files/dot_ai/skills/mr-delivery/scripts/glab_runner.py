"""How the mr-delivery scripts talk to GitLab: every call goes through ``glab``.

Reads and writes are separate so a dry run can still read (or, offline, read nothing) while it
only prints the writes.
"""

from __future__ import annotations

import shlex
import subprocess
import sys
from typing import Final, Protocol
from urllib.parse import quote

TIMEOUT_SECONDS: Final[int] = 120


class GlabError(Exception):
    """glab failed, timed out or is not installed."""


class OfflineError(GlabError):
    """A read was needed, but the run is offline."""


class Runner(Protocol):
    def read(self, argv: list[str]) -> str: ...

    def write(self, argv: list[str]) -> str: ...


def project(path: str) -> str:
    """The API path segment of a project, ``group/sub/name`` URL-encoded."""
    return "projects/" + quote(path, safe="")


def _run(argv: list[str]) -> str:
    try:
        result = subprocess.run(
            ["glab", *argv],
            capture_output=True,
            text=True,
            check=False,
            timeout=TIMEOUT_SECONDS,
        )
    except FileNotFoundError as err:
        msg = "glab is not installed"
        raise GlabError(msg) from err
    except subprocess.TimeoutExpired as err:
        msg = f"glab {shlex.join(argv)} timed out after {TIMEOUT_SECONDS} s"
        raise GlabError(msg) from err
    if result.returncode != 0:
        msg = f"glab {shlex.join(argv)} failed ({result.returncode}): {result.stderr.strip()}"
        raise GlabError(msg)
    return result.stdout


class Glab:
    """Runs every call."""

    def read(self, argv: list[str]) -> str:
        return _run(argv)

    def write(self, argv: list[str]) -> str:
        return _run(argv)


class DryRun:
    """Prints each write instead of running it; reads run unless offline."""

    def __init__(self, *, offline: bool) -> None:
        self.offline = offline
        self.printed: list[str] = []

    def read(self, argv: list[str]) -> str:
        if self.offline:
            msg = f"offline: not reading glab {shlex.join(argv)}"
            raise OfflineError(msg)
        return _run(argv)

    def write(self, argv: list[str]) -> str:
        line = "glab " + shlex.join(argv)
        self.printed.append(line)
        print(f"[dry-run] {line}", file=sys.stderr)
        return ""
