"""The writer's side of the publish gate: the draft manifest and the gate status.

The manifest ``<delivery-dir>/publish-gate.json`` names the draft files the user was shown and
their digest. The UserPromptSubmit/PreToolUse hook ``delivery_publish_gate.py`` (deployed to
``~/.claude/bin/``) reads it, records the user's approval outside the vault and blocks Jira
writes until that approval matches the drafts. The model and the digest here must stay equal to
the hook's: ``test_publish_gate.py`` loads the hook and checks both.
"""

from __future__ import annotations

import hashlib
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Final, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

if TYPE_CHECKING:
    from collections.abc import Iterable

MANIFEST: Final[str] = "publish-gate.json"
STATE_ENV: Final[str] = "DELIVERY_GATE_STATE_DIR"
MISSING_FILE: Final[bytes] = b"\x00missing\x00"

GateStatus = Literal["not-drafted", "awaiting", "stale", "approved", "published"]
TicketKey = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9]+-\d+$")]
NonEmpty = Annotated[str, Field(min_length=1)]


class Manifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    version: Literal[1] = 1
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


def _write(delivery_dir: Path, manifest: Manifest) -> None:
    target = delivery_dir / MANIFEST
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)


def read_manifest(delivery_dir: Path) -> Manifest:
    return Manifest.model_validate_json((delivery_dir / MANIFEST).read_bytes())


def record_draft(
    delivery_dir: Path,
    ticket: str,
    publish_word: str,
    files: list[str],
    *,
    session_id: str | None,
) -> Manifest:
    missing = [name for name in files if not (delivery_dir / name).is_file()]
    if missing:
        msg = f"draft files not found in {delivery_dir}: {', '.join(missing)}"
        raise FileNotFoundError(msg)
    manifest = Manifest(
        ticket=ticket,
        publish_word=publish_word,
        session_id=session_id,
        draft_files=tuple(files),
        draft_digest=drafts_digest(delivery_dir, files),
        drafted_at=datetime.now(UTC),
    )
    _write(delivery_dir, manifest)
    return manifest


def mark_published(delivery_dir: Path) -> Manifest:
    manifest = read_manifest(delivery_dir).model_copy(update={"published_at": datetime.now(UTC)})
    _write(delivery_dir, manifest)
    return manifest


def approvals_file(ticket: str) -> Path:
    root = os.environ.get(STATE_ENV)
    base = Path(root) if root else Path.home() / ".claude" / "state" / "delivery"
    return base / "approvals" / f"{ticket}.jsonl"


def read_approvals(ticket: str) -> list[Approval]:
    try:
        lines = approvals_file(ticket).read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    approvals: list[Approval] = []
    for line in lines:
        try:
            approvals.append(Approval.model_validate_json(line))
        except ValidationError:
            continue
    return approvals


def gate_status(delivery_dir: Path) -> GateStatus:
    if not (delivery_dir / MANIFEST).is_file():
        return "not-drafted"
    manifest = read_manifest(delivery_dir)
    if drafts_digest(delivery_dir, manifest.draft_files) != manifest.draft_digest:
        return "stale"
    if manifest.published_at is not None:
        return "published"
    approved = any(
        approval.draft_digest == manifest.draft_digest
        and approval.approved_at >= manifest.drafted_at
        for approval in read_approvals(manifest.ticket)
    )
    return "approved" if approved else "awaiting"
