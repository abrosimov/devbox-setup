#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Find the vault note of a ticket, and turn a single-file note into a ticket folder.

The note is found, never computed: every Markdown file under the profile's
``paths.ticket_search_roots`` whose name is exactly ``<KEY>.md`` is a candidate, hidden
directories (``.trash``, ``.obsidian``) are skipped, and two candidates are an error because
Obsidian resolves ``[[KEY]]`` by file name. A note inside a directory named after the key is a
ticket folder, which holds the delivery run state under ``delivery/``. A note that is a single
file keeps its companions (``<KEY> plan.md`` and the like) beside it.

  find KEY             print the location as JSON (layout: folder, file or missing)
  delivery-dir KEY     print the delivery directory of a ticket folder
  convert KEY --yes    move a single-file note and its companions into <KEY>/

Exit status: 0 on success, 2 on a profile error, a duplicate note, a key outside the profile's
projects, or a refused conversion, 3 when the ticket has no note.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "delivery-profile" / "scripts"))

from profile_load import (  # WHY: the sibling skill's directory joins the path first
    DeliveryProfile,
    ProfileError,
    load_profile,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

KEY_RE: Final[re.Pattern[str]] = re.compile(r"^([A-Z][A-Z0-9]+)-\d+$")
NO_NOTE_EXIT: Final[int] = 3

__all__ = ["TicketDirError", "TicketLocation", "convert", "find_ticket", "load_profile"]


class TicketDirError(Exception):
    """The ticket's note cannot be located unambiguously or moved."""


@dataclass(frozen=True)
class TicketLocation:
    key: str
    layout: Literal["folder", "file", "missing"]
    note: Path | None
    ticket_dir: Path | None
    companions: tuple[Path, ...]

    def delivery_dir(self) -> Path:
        if self.ticket_dir is None:
            if self.layout == "file":
                msg = (
                    f"{self.key}: the note {self.note} is a single file. Ask the user once, then "
                    f"run `ticket_dir.py convert {self.key} --yes` to make it a ticket folder."
                )
            else:
                msg = f"{self.key}: no note found under the ticket search roots"
            raise TicketDirError(msg)
        return self.ticket_dir / "delivery"

    def as_json(self) -> dict[str, str | list[str] | None]:
        return {
            "key": self.key,
            "layout": self.layout,
            "note": str(self.note) if self.note else None,
            "ticket_dir": str(self.ticket_dir) if self.ticket_dir else None,
            "delivery_dir": str(self.ticket_dir / "delivery") if self.ticket_dir else None,
            "companions": [str(path) for path in self.companions],
        }


def _markdown(root: Path) -> Iterator[Path]:
    for path in root.rglob("*.md"):
        if not any(part.startswith(".") for part in path.relative_to(root).parts):
            yield path


def _is_companion(path: Path, key: str) -> bool:
    stem = path.stem
    return stem.startswith(key) and len(stem) > len(key) and not stem[len(key)].isdigit()


def find_ticket(profile: DeliveryProfile, key: str) -> TicketLocation:
    match = KEY_RE.match(key)
    if not match or match.group(1) not in profile.tracker.projects:
        projects = ", ".join(profile.tracker.projects)
        msg = f"{key} is not a key of the profile's projects ({projects})"
        raise TicketDirError(msg)
    notes = sorted(
        path
        for root in profile.ticket_search_dirs()
        if root.is_dir()
        for path in _markdown(root)
        if path.stem == key
    )
    if len(notes) > 1:
        listed = ", ".join(str(path) for path in notes)
        msg = f"{key} has more than one note ({listed}): resolve the duplicate first"
        raise TicketDirError(msg)
    if not notes:
        return TicketLocation(key, "missing", None, None, ())
    note = notes[0]
    siblings = tuple(
        sorted(p for p in note.parent.glob("*.md") if p != note and _is_companion(p, key)),
    )
    if note.parent.name == key:
        return TicketLocation(key, "folder", note, note.parent, siblings)
    return TicketLocation(key, "file", note, None, siblings)


def convert(location: TicketLocation) -> TicketLocation:
    if location.layout != "file" or location.note is None:
        msg = f"{location.key}: the note is already a folder or does not exist ({location.layout})"
        raise TicketDirError(msg)
    folder = location.note.parent / location.key
    if folder.exists():
        msg = f"{location.key}: {folder} already exists, so the note cannot move there"
        raise TicketDirError(msg)
    folder.mkdir()
    moved = [path.rename(folder / path.name) for path in (location.note, *location.companions)]
    return TicketLocation(location.key, "folder", moved[0], folder, tuple(moved[1:]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", help="delivery profile name")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("find", "delivery-dir", "convert"):
        command = sub.add_parser(name)
        command.add_argument("key")
        if name == "convert":
            command.add_argument("--yes", action="store_true", help="the user agreed to the move")
    args = parser.parse_args(argv)

    try:
        location = find_ticket(load_profile(args.profile), args.key)
        if args.command == "find":
            print(json.dumps(location.as_json(), ensure_ascii=False, indent=2))
            return 0 if location.layout != "missing" else NO_NOTE_EXIT
        if args.command == "delivery-dir":
            print(location.delivery_dir())
            return 0
        if not args.yes:
            print(
                "convert moves the note: ask the user once, then pass --yes",
                file=sys.stderr,
            )
            return 2
        print(json.dumps(convert(location).as_json(), ensure_ascii=False, indent=2))
    except (ProfileError, TicketDirError) as err:
        print(err, file=sys.stderr)
        return NO_NOTE_EXIT if "no note found" in str(err) else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
