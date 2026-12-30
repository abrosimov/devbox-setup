#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Leave a delivery run ready for the next session.

  render KEY [--delivery-dir DIR]          write <delivery>/next-session.md: the command that
                                           resumes the run, where it stands and what comes next
  next-step KEY (--text T | --text-file F) replace the ``## Next step`` section of the ticket
                                           note (appended when the note has none)

The prompt is rendered from the run state and ``stage_next.py``'s decision, so rendering twice
gives the same file. The note's section text is the session's, in the profile's chat language.

Exit status: 0 on success, 2 on a profile, ticket, state or input error.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Final

sys.path.insert(0, str(Path(__file__).resolve().parent))

import stage_next as sn
import state as st
from profile_load import DeliveryProfile, ProfileError, load_profile
from pydantic import ValidationError
from ticket_dir import TicketDirError, find_ticket

NEXT_STEP: Final[str] = "Next step"
HEADING: Final[re.Pattern[str]] = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


class InputError(Exception):
    """The command line gives nothing usable."""


def _gates(run: st.RunState, delivery: Path) -> list[str]:
    g1 = run.gates.G1
    g2 = run.gates.G2
    return [
        f"- G1: plan {g1.status}",
        f"- G2: reviewer `{g2.reviewer}`" if g2.reviewer else "- G2: reviewer not chosen",
        f"- G3: tracker drafts {st.publish_gate.gate_status(delivery)}",
    ]


def _repos(run: st.RunState) -> list[str]:
    lines: list[str] = []
    for name, repo in run.repos.items():
        parts = [f"branch `{repo.branch}`" if repo.branch else "no branch"]
        if repo.head_sha:
            parts.append(f"head `{repo.head_sha[:8]}`")
        if repo.mr_url or repo.mr_iid:
            parts.append(f"MR {repo.mr_url or f'!{repo.mr_iid}'}")
        if repo.merged:
            parts.append("merged")
        elif repo.auto_merge:
            parts.append(f"auto-merge {repo.auto_merge}")
        lines.append(f"- {name}: {', '.join(parts)}")
    return lines or ["- none recorded yet"]


def _scenarios(run: st.RunState) -> list[str]:
    if not run.scenarios:
        return ["- no results yet"]
    lines: list[str] = []
    for status in ("PASS", "WARN", "FAIL", "BLOCKED"):
        ids = sorted(sid for sid, seen in run.scenarios.items() if seen == status)
        if ids:
            lines.append(f"- {status}: {', '.join(f'`{sid}`' for sid in ids)}")
    return lines


def render(profile: DeliveryProfile, run: st.RunState, delivery: Path) -> str:
    action = sn.decide(profile, run, delivery)
    lines = [
        f"# Resume the delivery of {run.ticket}",
        "",
        (
            f"Run `/techne-deliver {run.ticket}` in a new session. It reads the run state from "
            f"`{delivery}` and continues from the stage below."
        ),
        "",
        "## Where the run stands",
        "",
        f"- Stage: {run.stage}, {st.STAGES[run.stage]}",
        f"- Next: `{action.action}` ({action.kind}): {action.detail}",
    ]
    if action.items:
        lines.append(f"- About: {', '.join(f'`{item}`' for item in action.items)}")
    lines += ["", "## Gates", "", *_gates(run, delivery)]
    lines += ["", "## Repositories", "", *_repos(run)]
    lines += ["", "## Scenario results", "", *_scenarios(run)]
    lines += ["", f"Fix rounds used: {run.fix_rounds} of {profile.forge.max_fix_rounds}.", ""]
    return "\n".join(lines)


def replace_section(text: str, title: str, body: str) -> str:
    """Put ``body`` under the level-2 heading ``title``, replacing what the section held."""
    lines = text.splitlines()
    start = next(
        (
            index
            for index, line in enumerate(lines)
            if (match := HEADING.match(line))
            and len(match.group(1)) == 2
            and match.group(2) == title
        ),
        None,
    )
    section = [f"## {title}", "", *body.strip().splitlines()]
    if start is None:
        kept = text.rstrip("\n")
        return f"{kept}\n\n" + "\n".join(section) + "\n" if kept else "\n".join(section) + "\n"
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if (match := HEADING.match(lines[index])) and len(match.group(1)) <= 2
        ),
        len(lines),
    )
    after = lines[end:]
    merged = [*lines[:start], *section, *([""] if after else []), *after]
    return "\n".join(merged) + "\n"


def write_next_step(profile: DeliveryProfile, key: str, body: str) -> Path:
    note = find_ticket(profile, key).note
    if note is None:
        msg = f"{key} has no note to update"
        raise InputError(msg)
    note.write_text(replace_section(note.read_text(encoding="utf-8"), NEXT_STEP, body), "utf-8")
    return note


def _text(args: argparse.Namespace) -> str:
    text = Path(args.text_file).read_text(encoding="utf-8") if args.text_file else args.text
    if not text or not text.strip():
        msg = "the next step is empty: pass --text or --text-file with the text"
        raise InputError(msg)
    return text


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--profile")
    sub = parser.add_subparsers(dest="command", required=True)
    prompt = sub.add_parser("render")
    prompt.add_argument("key")
    prompt.add_argument("--delivery-dir", type=Path)
    step = sub.add_parser("next-step")
    step.add_argument("key")
    source = step.add_mutually_exclusive_group(required=True)
    source.add_argument("--text")
    source.add_argument("--text-file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        profile = load_profile(args.profile)
        if args.command == "render":
            delivery = args.delivery_dir or st.delivery_dir(profile, args.key)
            run = st.load_state(delivery)
            target = delivery / sn.NEXT_SESSION
            target.write_text(render(profile, run, delivery), encoding="utf-8")
            print(target)
            return 0
        print(write_next_step(profile, args.key, _text(args)))
    except (
        ProfileError,
        TicketDirError,
        st.StateError,
        ValidationError,
        InputError,
        OSError,
    ) as err:
        print(err, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
