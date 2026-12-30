#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Copy the screenshot the Playwright MCP just took into the run's evidence directory.

  collect_screenshot.py NAME --into DIR [--source DIR] [--max-age SECONDS]

The Playwright MCP runs in a container that is removed when the session ends. It writes a
screenshot taken without a filename to its output directory, which the devbox mounts from
``~/.cache/playwright-mcp-output`` on the host. This copies the newest image there
(``.png``, ``.jpeg``, ``.jpg``, ``.webp``) to ``DIR/NAME``, the name the evidence references.
The source is left in place. An image older than ``--max-age`` (default 600 seconds) is refused,
because it is not the one just taken.

Exit status: 0 copied, 2 nothing to copy or an invalid name.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path
from typing import Final

DEFAULT_SOURCE: Final[Path] = Path("~/.cache/playwright-mcp-output")
IMAGE_SUFFIXES: Final[frozenset[str]] = frozenset({".png", ".jpeg", ".jpg", ".webp"})


class CollectError(Exception):
    """No fitting screenshot, or a name that cannot be used."""


def newest_image(source: Path) -> Path:
    try:
        images = [p for p in source.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES]
    except OSError as err:
        msg = f"no screenshot in {source}: {err.strerror}"
        raise CollectError(msg) from err
    if not images:
        msg = f"no screenshot in {source}: take it without a filename so it lands there"
        raise CollectError(msg)
    return max(images, key=lambda path: path.stat().st_mtime)


def collect(name: str, into: Path, source: Path, max_age: float) -> Path:
    if Path(name).name != name or not name:
        msg = f"{name!r} must be a plain file name such as 03-workspace-list.png"
        raise CollectError(msg)
    image = newest_image(source)
    if image.suffix.lower() != Path(name).suffix.lower():
        msg = f"the newest screenshot {image.name} is {image.suffix}, not the format of {name}"
        raise CollectError(msg)
    age = time.time() - image.stat().st_mtime
    if age > max_age:
        msg = (
            f"the newest screenshot {image.name} is {age / 60:.0f} minutes old: take it again "
            "before collecting it"
        )
        raise CollectError(msg)
    into.mkdir(parents=True, exist_ok=True)
    target = into / name
    shutil.copy2(image, target)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("name")
    parser.add_argument("--into", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--max-age", type=float, default=600.0)
    args = parser.parse_args(argv)
    try:
        target = collect(args.name, args.into, args.source.expanduser(), args.max_age)
    except CollectError as err:
        print(err, file=sys.stderr)
        return 2
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
