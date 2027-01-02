"""The manifest this skill writes is the one the publish-gate hook reads: pin that contract."""

from __future__ import annotations

import importlib.util
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from publish_gate import (
    MANIFEST,
    drafts_digest,
    gate_status,
    mark_published,
    read_manifest,
    record_draft,
)

if TYPE_CHECKING:
    from types import ModuleType

HOOK = Path(__file__).parents[4] / "dot_claude" / "bin" / "delivery_publish_gate.py"
FILES = ["report.jira.md", "test-steps.jira.md"]


@pytest.fixture(scope="module")
def hook() -> ModuleType:
    spec = importlib.util.spec_from_file_location("delivery_publish_gate_contract", HOOK)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def delivery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("DELIVERY_GATE_STATE_DIR", str(tmp_path / "gate-state"))
    directory = tmp_path / "SHOP-7" / "delivery"
    directory.mkdir(parents=True)
    (directory / "report.jira.md").write_text("Passed.\n", encoding="utf-8")
    (directory / "test-steps.jira.md").write_text("1. Action: x\n", encoding="utf-8")
    return directory


def _approve(tmp_path: Path, digest: str, when: datetime) -> None:
    approvals = tmp_path / "gate-state" / "approvals"
    approvals.mkdir(parents=True, exist_ok=True)
    entry = {
        "ticket": "SHOP-7",
        "approved_at": when.isoformat(),
        "draft_digest": digest,
        "session_id": "s1",
        "manifest": "x",
    }
    with (approvals / "SHOP-7.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry) + "\n")


def test_the_hook_reads_what_this_skill_writes(delivery: Path, hook: ModuleType) -> None:
    record_draft(delivery, "SHOP-7", "публикуй", FILES, session_id="s1")
    draft = hook.read_draft(delivery / MANIFEST)
    assert draft.manifest.ticket == "SHOP-7"
    assert draft.manifest.session_id == "s1"
    assert draft.unchanged()


def test_digest_matches_the_hook(delivery: Path, hook: ModuleType) -> None:
    assert drafts_digest(delivery, FILES) == hook.drafts_digest(delivery, FILES)
    (delivery / "report.jira.md").unlink()
    assert drafts_digest(delivery, FILES) == hook.drafts_digest(delivery, FILES)


def test_published_manifest_is_still_readable_by_the_hook(delivery: Path, hook) -> None:
    record_draft(delivery, "SHOP-7", "публикуй", FILES, session_id=None)
    mark_published(delivery)
    assert hook.read_draft(delivery / MANIFEST).manifest.published_at is not None


def test_record_draft_refuses_missing_files(delivery: Path) -> None:
    with pytest.raises(FileNotFoundError, match=r"nope\.md"):
        record_draft(delivery, "SHOP-7", "публикуй", ["nope.md"], session_id=None)


def test_status_lifecycle(delivery: Path, tmp_path: Path) -> None:
    assert gate_status(delivery) == "not-drafted"
    manifest = record_draft(delivery, "SHOP-7", "публикуй", FILES, session_id="s1")
    assert gate_status(delivery) == "awaiting"
    _approve(tmp_path, manifest.draft_digest, manifest.drafted_at - timedelta(seconds=1))
    assert gate_status(delivery) == "awaiting"
    _approve(tmp_path, manifest.draft_digest, datetime.now(UTC) + timedelta(seconds=1))
    assert gate_status(delivery) == "approved"
    (delivery / "report.jira.md").write_text("Edited.\n", encoding="utf-8")
    assert gate_status(delivery) == "stale"
    (delivery / "report.jira.md").write_text("Passed.\n", encoding="utf-8")
    mark_published(delivery)
    assert gate_status(delivery) == "published"


def test_redrafting_clears_published(delivery: Path) -> None:
    record_draft(delivery, "SHOP-7", "публикуй", FILES, session_id=None)
    mark_published(delivery)
    record_draft(delivery, "SHOP-7", "публикуй", FILES, session_id=None)
    assert read_manifest(delivery).published_at is None


def test_mark_published_without_a_draft_fails(delivery: Path) -> None:
    with pytest.raises(FileNotFoundError):
        mark_published(delivery)
