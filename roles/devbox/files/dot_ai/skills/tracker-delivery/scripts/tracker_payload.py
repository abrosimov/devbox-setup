#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Draft the tracker update of a delivery run and print the Jira calls that publish it.

  draft KEY [--session-id ID]   write <delivery>/test-steps.jira.md from the evidence, check it and
                                <delivery>/report.jira.md with the jira-text checker, record both in
                                the publish-gate manifest and print them for the user
  payloads KEY [--dry-run]      print the Atlassian MCP calls as JSON: screenshot uploads, the Test
                                Steps field, the verification comment and the transition. Without
                                --dry-run the drafts must carry the user's approval
  published KEY                 mark the approved drafts as published

The script never calls Jira: the session makes the calls it prints. The publish-gate hook denies
those calls until the user has answered the shown drafts with the profile's publish word.

Exit status: 0 on success, 1 when the checker finds a problem in a draft, 2 on a missing profile,
ticket folder, evidence or report, 3 when the drafts are not recorded or not approved.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Final, TypedDict

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "verification-report", "ticket-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))

import render_report  # noqa: E402  # WHY: the sibling skills' directories join the path first
from profile_load import DeliveryProfile, ProfileError, load_profile  # noqa: E402  # WHY: as above
from publish_gate import gate_status, mark_published, record_draft  # noqa: E402  # WHY: as above
from pydantic import ValidationError  # noqa: E402  # WHY: kept with the imports above
from ticket_dir import TicketDirError, find_ticket  # noqa: E402  # WHY: as above

if TYPE_CHECKING:
    from types import ModuleType

CHECKER: Final[Path] = SKILLS / "jira-text" / "scripts" / "check_jira_text.py"
REPORT: Final[str] = "report.jira.md"
STEPS: Final[str] = "test-steps.jira.md"
EVIDENCE: Final[Path] = Path("evidence") / "evidence.json"
NOT_APPROVED_EXIT: Final[int] = 3


class TrackerError(Exception):
    """The run is missing something the tracker update needs."""


class NotApprovedError(TrackerError):
    """The drafts are not recorded, or the user has not approved them."""


class Call(TypedDict):
    tool: str
    input: dict[str, str | dict[str, str] | list[dict[str, str]]]
    note: str


def _checker() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_jira_text", CHECKER)
    if spec is None or spec.loader is None:
        msg = f"cannot load the jira-text checker from {CHECKER}"
        raise TrackerError(msg)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_steps(evidence: render_report.Evidence) -> str:
    steps = [s for s in evidence.scenarios if s.action and s.expected]
    if not steps:
        msg = "no scenario has both action and expected, so there are no Test Steps to draft"
        raise TrackerError(msg)
    lines: list[str] = []
    for number, scenario in enumerate(steps, start=1):
        lines += [
            f"{number}. Action: {scenario.action}",
            f"   - Expected Result: {scenario.expected}",
        ]
    return "\n".join(lines) + "\n"


def _delivery_dir(profile: DeliveryProfile, key: str) -> Path:
    return find_ticket(profile, key).delivery_dir()


def _require(path: Path, hint: str) -> Path:
    if not path.is_file():
        msg = f"{path} does not exist: {hint}"
        raise TrackerError(msg)
    return path


def draft(profile: DeliveryProfile, key: str, session_id: str | None) -> int:
    delivery = _delivery_dir(profile, key)
    evidence_path = _require(delivery / EVIDENCE, "write the evidence first")
    report = _require(
        delivery / REPORT,
        "render it with the verification-report skill's render_report.py",
    )
    evidence = render_report.load_evidence(evidence_path)
    (delivery / STEPS).write_text(test_steps(evidence), encoding="utf-8")

    checker = _checker()
    findings = []
    for path in (report, delivery / STEPS):
        findings += checker.check_text(
            str(path),
            path.read_text(encoding="utf-8"),
            whole=True,
            label_patterns=list(checker.DEFAULT_LABEL_PATTERNS),
            allow_code_links=False,
            document=False,
        )
    if findings:
        for finding in findings:
            print(finding.render(), file=sys.stderr)
        print("fix the drafts and run draft again; nothing was recorded", file=sys.stderr)
        return 1

    record_draft(delivery, key, profile.publish_word, [REPORT, STEPS], session_id=session_id)
    for name in (STEPS, REPORT):
        print(f"===== {name} =====")
        print((delivery / name).read_text(encoding="utf-8"))
    print(
        f"Drafts recorded for {key}. Show them to the user; they are published only after the "
        f"user answers with exactly `{profile.publish_word}`.",
    )
    return 0


def build_calls(profile: DeliveryProfile, key: str, delivery: Path) -> list[Call]:
    evidence = render_report.load_evidence(delivery / EVIDENCE)
    tracker = profile.tracker
    screenshots = [
        artefact
        for scenario in evidence.scenarios
        for artefact in scenario.artefacts
        if artefact.kind == "screenshot" and artefact.jira_attachment
    ]
    calls: list[Call] = [
        {
            "tool": "mcp__atlassian__executeWrite",
            "input": {
                "name": "uploadAttachmentToJiraIssue",
                "cloudId": tracker.cloud_id,
                "inputs": {
                    "issueIdOrKey": key,
                    "filePath": str((delivery / "evidence" / artefact.path).resolve()),
                },
            },
            "note": "Phase 1 returns an uploadCommand: run it, then call again with the fileId "
            "it prints instead of filePath.",
        }
        for artefact in screenshots
    ]
    transition = tracker.transitions[tracker.publish_transition]
    calls += [
        {
            "tool": "mcp__atlassian__editJiraIssue",
            "input": {
                "cloudId": tracker.cloud_id,
                "issueIdOrKey": key,
                "fields": [
                    {
                        "id": tracker.fields.test_steps,
                        "value": (delivery / STEPS).read_text(encoding="utf-8"),
                    },
                ],
            },
            "note": "Sets the Test Steps field.",
        },
        {
            "tool": "mcp__atlassian__addOrEditJiraIssueComment",
            "input": {
                "cloudId": tracker.cloud_id,
                "issueIdOrKey": key,
                "commentBody": (delivery / REPORT).read_text(encoding="utf-8"),
                "contentFormat": "markdown",
            },
            "note": "Posts the verification comment.",
        },
        {
            "tool": "mcp__atlassian__transitionJiraIssue",
            "input": {
                "cloudId": tracker.cloud_id,
                "issueIdOrKey": key,
                "targetStatus": {"name": transition.status},
            },
            "note": f"Moves the ticket to {transition.status} (transition {transition.name!r}).",
        },
    ]
    return calls


def payloads(profile: DeliveryProfile, key: str, *, dry_run: bool) -> int:
    delivery = _delivery_dir(profile, key)
    status = gate_status(delivery)
    if status == "not-drafted":
        msg = f"{key}: no drafts are recorded: run `tracker_payload.py draft {key}` first"
        raise NotApprovedError(msg)
    if not dry_run and status not in {"approved", "published"}:
        msg = (
            f"{key}: the drafts are {status}. Show them and wait for the user's exact "
            f"`{profile.publish_word}`, or pass --dry-run to only look at the calls."
        )
        raise NotApprovedError(msg)
    plan = {
        "ticket": key,
        "dry_run": dry_run,
        "gate": status,
        "calls": build_calls(profile, key, delivery),
    }
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


def published(profile: DeliveryProfile, key: str) -> int:
    delivery = _delivery_dir(profile, key)
    status = gate_status(delivery)
    if status not in {"approved", "published"}:
        msg = f"{key}: the drafts are {status}, not approved, so they cannot have been published"
        raise NotApprovedError(msg)
    mark_published(delivery)
    print(f"{key}: drafts marked as published")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", help="delivery profile name")
    sub = parser.add_subparsers(dest="command", required=True)
    draft_cmd = sub.add_parser("draft")
    draft_cmd.add_argument("key")
    draft_cmd.add_argument("--session-id", help="the session the user approves from")
    payloads_cmd = sub.add_parser("payloads")
    payloads_cmd.add_argument("key")
    payloads_cmd.add_argument("--dry-run", action="store_true")
    published_cmd = sub.add_parser("published")
    published_cmd.add_argument("key")
    args = parser.parse_args(argv)

    try:
        profile = load_profile(args.profile)
        if args.command == "draft":
            return draft(profile, args.key, args.session_id or None)
        if args.command == "payloads":
            return payloads(profile, args.key, dry_run=args.dry_run)
        return published(profile, args.key)
    except NotApprovedError as err:
        print(err, file=sys.stderr)
        return NOT_APPROVED_EXIT
    except (ProfileError, TicketDirError, TrackerError, ValidationError, OSError) as err:
        print(err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
