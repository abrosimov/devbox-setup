from __future__ import annotations

import io
import subprocess
import tarfile
from typing import TYPE_CHECKING, Final

from .model import SetupError

if TYPE_CHECKING:
    from pathlib import Path

_GIT_TIMEOUT_SECONDS: Final = 120.0


def resolve_commit(repo_root: Path, ref: str) -> str:
    try:
        completed = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=_GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        message = (
            f"git rev-parse {ref!r} did not finish within {_GIT_TIMEOUT_SECONDS:.0f}s "
            f"in {repo_root}"
        )
        raise SetupError(message) from error
    if completed.returncode != 0:
        message = f"{ref!r} does not name a commit in {repo_root}"
        raise SetupError(message)
    return completed.stdout.strip()


def materialise(repo_root: Path, commit: str, destination: Path) -> Path:
    # git archive rather than a worktree: it needs no write access to .git.
    try:
        completed = subprocess.run(
            ["git", "-C", str(repo_root), "archive", "--format=tar", commit],
            capture_output=True,
            timeout=_GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        message = (
            f"git archive {commit} did not finish within {_GIT_TIMEOUT_SECONDS:.0f}s in {repo_root}"
        )
        raise SetupError(message) from error
    if completed.returncode != 0:
        stderr = completed.stderr.decode(errors="replace")
        message = f"git archive {commit} failed: {stderr}"
        raise SetupError(message)
    destination.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(fileobj=io.BytesIO(completed.stdout), mode="r:") as archive:
            archive.extractall(destination, filter="data")
    except (tarfile.TarError, OSError) as error:
        message = f"cannot unpack the archive of {commit} into {destination}: {error}"
        raise SetupError(message) from error
    return destination
