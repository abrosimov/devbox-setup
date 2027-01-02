#!/usr/bin/env python3
"""Publish gate of the ticket-delivery pipeline: nothing reaches Jira before the publish word.

Two hook modes, one per event:

  prompt   UserPromptSubmit. When the whole message is a profile's publish word, record an
           approval for every pending set of tracker drafts of this session.
  pretool  PreToolUse on the Atlassian write tools. Deny a write to a ticket that has
           tracker drafts unless an approval newer than the drafts exists and the draft files
           still have the digest that was approved. A write that names no ticket is denied
           while this session has unpublished drafts awaiting approval.

Drafts are announced by a manifest, ``<ticket-dir>/delivery/publish-gate.json``, written by the
tracker-delivery skill. Approvals are written only here, under
``~/.claude/state/delivery/approvals/<KEY>.jsonl`` (``$DELIVERY_GATE_STATE_DIR`` overrides the
root), outside the vault the session can edit, so a session cannot approve its own drafts.
Ticket folders are searched under the ``paths.ticket_search_roots`` of every delivery profile,
read through the delivery-profile skill's loader.

Fail modes: no profile directory or no loader means no delivery runs here, so every write
passes. A profile that does not load, or a manifest that does not parse, denies the write: a
run may be active and its state cannot be read.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Final, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

MANIFEST: Final[str] = "publish-gate.json"
STATE_ENV: Final[str] = "DELIVERY_GATE_STATE_DIR"
LOADER_ENV: Final[str] = "DELIVERY_PROFILE_LOADER_DIR"
GATED_TOOLS: Final[frozenset[str]] = frozenset(
    {
        "mcp__atlassian__addOrEditJiraIssueComment",
        "mcp__atlassian__editJiraIssue",
        "mcp__atlassian__transitionJiraIssue",
        "mcp__atlassian__executeWrite",
        "mcp__atlassian__createJiraIssue",
    },
)
JIRA_KEY: Final[re.Pattern[str]] = re.compile(r"\b([A-Z][A-Z0-9]+-\d+)\b")
MISSING_FILE: Final[bytes] = b"\x00missing\x00"

TicketKey = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9]+-\d+$")]
NonEmpty = Annotated[str, Field(min_length=1)]


class GateError(Exception):
    """Delivery state exists but cannot be read; writes must not pass."""


class ToolInput(BaseModel):
    """The fields of an Atlassian write that can name the ticket; everything else is ignored."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    issue_id_or_key: str | None = Field(default=None, alias="issueIdOrKey")
    issue_key: str | None = Field(default=None, alias="issueKey")
    key: str | None = None
    inputs: ToolInput | None = None

    def ticket(self) -> str | None:
        for value in (self.issue_id_or_key, self.issue_key, self.key):
            match = JIRA_KEY.search(value or "")
            if match:
                return match.group(1)
        return self.inputs.ticket() if self.inputs else None


class HookInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    session_id: str | None = None
    prompt: str | None = None
    tool_name: str | None = None
    tool_input: ToolInput | None = None


class Manifest(BaseModel):
    """Written by the tracker-delivery skill; this module only reads it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    version: Literal[1]
    ticket: TicketKey
    publish_word: NonEmpty
    session_id: str | None
    draft_files: tuple[NonEmpty, ...] = Field(min_length=1)
    draft_digest: NonEmpty
    drafted_at: AwareDatetime
    published_at: AwareDatetime | None = None


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket: TicketKey
    approved_at: AwareDatetime
    draft_digest: NonEmpty
    session_id: str | None
    manifest: str


class Draft:
    """A manifest together with the delivery directory it was found in."""

    def __init__(self, path: Path, manifest: Manifest) -> None:
        self.path = path
        self.manifest = manifest

    @property
    def delivery_dir(self) -> Path:
        return self.path.parent

    def current_digest(self) -> str:
        return drafts_digest(self.delivery_dir, self.manifest.draft_files)

    def unchanged(self) -> bool:
        return self.current_digest() == self.manifest.draft_digest

    def belongs_to(self, session_id: str | None) -> bool:
        return self.manifest.session_id in {None, session_id}

    def approved(self) -> bool:
        if not self.unchanged():
            return False
        return any(
            approval.draft_digest == self.manifest.draft_digest
            and approval.approved_at >= self.manifest.drafted_at
            for approval in read_approvals(self.manifest.ticket)
        )


def drafts_digest(delivery_dir: Path, files: Iterable[str]) -> str:
    """Digest of the draft files' names and contents, independent of their order."""
    digest = hashlib.sha256()
    for name in sorted(files):
        try:
            content = (delivery_dir / name).read_bytes()
        except OSError:
            content = MISSING_FILE
        digest.update(name.encode() + b"\x00" + hashlib.sha256(content).digest())
    return digest.hexdigest()


def read_draft(path: Path) -> Draft:
    try:
        manifest = Manifest.model_validate_json(path.read_bytes())
    except (OSError, ValidationError) as err:
        msg = f"{path}: cannot read the publish-gate manifest: {err}"
        raise GateError(msg) from err
    return Draft(path, manifest)


def state_root() -> Path:
    override = os.environ.get(STATE_ENV)
    if override:
        return Path(override)
    return Path.home() / ".claude" / "state" / "delivery"


def approvals_file(ticket: str) -> Path:
    return state_root() / "approvals" / f"{ticket}.jsonl"


def read_approvals(ticket: str) -> list[Approval]:
    path = approvals_file(ticket)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    except OSError as err:
        msg = f"{path}: cannot read approvals: {err}"
        raise GateError(msg) from err
    approvals: list[Approval] = []
    for line in lines:
        try:
            approvals.append(Approval.model_validate_json(line))
        except ValidationError:
            continue
    return approvals


def record_approval(draft: Draft, session_id: str | None) -> None:
    approval = Approval(
        ticket=draft.manifest.ticket,
        approved_at=datetime.now(UTC),
        draft_digest=draft.manifest.draft_digest,
        session_id=session_id,
        manifest=str(draft.path),
    )
    path = approvals_file(draft.manifest.ticket)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(approval.model_dump_json() + "\n")


class ProfileView(BaseModel):
    model_config = ConfigDict(frozen=True)

    publish_word: str
    search_dirs: tuple[Path, ...]


def _loader_dir() -> Path:
    override = os.environ.get(LOADER_ENV)
    if override:
        return Path(override)
    return Path.home() / ".claude" / "skills" / "delivery-profile" / "scripts"


def load_profiles() -> list[ProfileView]:
    """Every delivery profile on this machine; empty when there is no delivery set-up."""
    loader = _loader_dir()
    if not (loader / "profile_load.py").is_file():
        return []
    sys.path.insert(0, str(loader))
    import profile_load  # noqa: PLC0415  # WHY: the loader is found at run time, in the deployed skill

    directory = profile_load.profile_dir()
    if not directory.is_dir():
        return []
    views: list[ProfileView] = []
    for path in sorted(directory.glob("*.yaml")):
        try:
            profile = profile_load.parse_profile(path)
            views.append(
                ProfileView(
                    publish_word=profile.publish_word,
                    search_dirs=profile.ticket_search_dirs(),
                ),
            )
        except profile_load.ProfileError as err:
            raise GateError(str(err)) from err
    return views


def find_drafts(profiles: Iterable[ProfileView]) -> Iterator[Draft]:
    seen: set[Path] = set()
    for profile in profiles:
        for root in profile.search_dirs:
            if not root.is_dir():
                continue
            for path in sorted(root.rglob(f"delivery/{MANIFEST}")):
                if path not in seen:
                    seen.add(path)
                    yield read_draft(path)


def write_decision(reason: str) -> None:
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        },
    }
    sys.stdout.write(json.dumps(payload, ensure_ascii=False))
    sys.stdout.flush()


def write_prompt_context(message: str) -> None:
    payload = {
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": message},
    }
    sys.stdout.write(json.dumps(payload, ensure_ascii=False))
    sys.stdout.flush()


def deny_reason(draft: Draft) -> str:
    ticket = draft.manifest.ticket
    if not draft.unchanged():
        why = "its draft files changed after they were recorded: re-run the draft step"
    else:
        why = (
            "the user has not approved the current drafts: show them and wait for the exact "
            f"message `{draft.manifest.publish_word}`"
        )
    return (
        f"BLOCKED [delivery-publish-gate]: {ticket} has tracker drafts in {draft.delivery_dir}, "
        f"and {why}. Nothing goes to Jira before that."
    )


def pretool(data: HookInput) -> None:
    if data.tool_name not in GATED_TOOLS:
        return
    ticket = data.tool_input.ticket() if data.tool_input else None
    try:
        profiles = load_profiles()
        drafts = list(find_drafts(profiles))
        if ticket is not None:
            blocking = [d for d in drafts if d.manifest.ticket == ticket and not d.approved()]
        else:
            blocking = [
                d
                for d in drafts
                if d.manifest.published_at is None
                and d.belongs_to(data.session_id)
                and not d.approved()
            ]
    except GateError as err:
        write_decision(
            "BLOCKED [delivery-publish-gate]: delivery state cannot be read, so the write "
            f"cannot be checked: {err}",
        )
        return
    if blocking:
        write_decision(deny_reason(blocking[0]))


def _approve_pending(
    profiles: list[ProfileView],
    word: str,
    session_id: str | None,
) -> tuple[list[str], list[str]]:
    """Approve every pending draft set for ``word``; return the approved and the stale tickets."""
    approved: list[str] = []
    stale: list[str] = []
    for draft in find_drafts(profiles):
        manifest = draft.manifest
        pending = manifest.published_at is None and not draft.approved()
        if manifest.publish_word != word or not draft.belongs_to(session_id) or not pending:
            continue
        if not draft.unchanged():
            stale.append(manifest.ticket)
            continue
        record_approval(draft, session_id)
        approved.append(manifest.ticket)
    return approved, stale


def prompt(data: HookInput) -> None:
    word = (data.prompt or "").strip()
    if not word or any(char.isspace() for char in word):
        return
    try:
        profiles = [p for p in load_profiles() if p.publish_word == word]
        if not profiles:
            return
        approved, stale = _approve_pending(profiles, word, data.session_id)
    except GateError as err:
        write_prompt_context(f"Publish word received, but delivery state cannot be read: {err}")
        return
    lines: list[str] = []
    if approved:
        lines.append(
            f"Publish approval recorded for {', '.join(approved)}: post the drafts as shown."
        )
    if stale:
        lines.append(
            f"Not approved: the drafts of {', '.join(stale)} changed after they were recorded. "
            "Re-run the draft step and show them again.",
        )
    if not lines:
        lines.append("Publish word received, but no tracker drafts are waiting for approval.")
    write_prompt_context(" ".join(lines))


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in {"prompt", "pretool"}:
        sys.stderr.write("usage: delivery_publish_gate.py prompt|pretool < hook-input.json\n")
        return 2
    raw = sys.stdin.read()
    try:
        data = HookInput.model_validate_json(raw)
    except ValidationError:
        return 0
    if argv[1] == "prompt":
        prompt(data)
    else:
        pretool(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
