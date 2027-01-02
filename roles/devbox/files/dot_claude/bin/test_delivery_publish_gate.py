from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

BIN_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BIN_DIR))

import delivery_publish_gate as gate

SCRIPT = BIN_DIR / "delivery_publish_gate.py"
LOADER_DIR = BIN_DIR.parents[1] / "dot_ai" / "skills" / "delivery-profile" / "scripts"
ACME = LOADER_DIR / "testdata" / "acme.yaml"
WORD = "публикуй"
SESSION = "session-1"


@pytest.fixture
def env(tmp_path: Path) -> dict[str, str]:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(ACME, profiles / "acme.yaml")
    return {
        "PATH": os.environ.get("PATH", ""),
        "HOME": str(tmp_path / "home"),
        "AION_AUTOPOIESEON": str(tmp_path / "work"),
        "DELIVERY_PROFILE_DIR": str(profiles),
        "DELIVERY_PROFILE_LOADER_DIR": str(LOADER_DIR),
        "DELIVERY_GATE_STATE_DIR": str(tmp_path / "gate-state"),
    }


def _ticket_delivery(env: dict[str, str], key: str = "SHOP-7") -> Path:
    vault = Path(env["AION_AUTOPOIESEON"]) / "acme-notes"
    delivery = vault / "Projects" / "Releases" / "Release-1.2" / "Tasks" / key / "delivery"
    delivery.mkdir(parents=True)
    return delivery


def _draft(
    delivery: Path,
    key: str = "SHOP-7",
    *,
    session_id: str | None = SESSION,
    drafted_at: str = "2026-01-01T10:00:00+00:00",
    published_at: str | None = None,
    comment: str = "Verification passed.\n",
) -> None:
    (delivery / "report.jira.md").write_text(comment, encoding="utf-8")
    (delivery / "test-steps.jira.md").write_text("1. Action: call\n", encoding="utf-8")
    files = ["report.jira.md", "test-steps.jira.md"]
    manifest = {
        "version": 1,
        "ticket": key,
        "publish_word": WORD,
        "session_id": session_id,
        "draft_files": files,
        "draft_digest": gate.drafts_digest(delivery, files),
        "drafted_at": drafted_at,
        "published_at": published_at,
    }
    (delivery / gate.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")


def _run(env: dict[str, str], mode: str, payload: dict) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), mode],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=30,
    )


def _prompt(env: dict[str, str], text: str, session: str = SESSION):
    return _run(env, "prompt", {"session_id": session, "prompt": text})


def _comment(env: dict[str, str], key: str = "SHOP-7", session: str = SESSION):
    return _run(
        env,
        "pretool",
        {
            "session_id": session,
            "tool_name": "mcp__atlassian__addOrEditJiraIssueComment",
            "tool_input": {"cloudId": "x", "issueIdOrKey": key, "commentBody": "hi"},
        },
    )


def _decision(result: subprocess.CompletedProcess[str]) -> str | None:
    assert result.returncode == 0, result.stderr
    if not result.stdout.strip():
        return None
    return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]


def _approvals(env: dict[str, str], key: str = "SHOP-7") -> list[dict]:
    path = Path(env["DELIVERY_GATE_STATE_DIR"]) / "approvals" / f"{key}.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


# --- UserPromptSubmit -------------------------------------------------------------------


def test_exact_publish_word_records_an_approval(env) -> None:
    delivery = _ticket_delivery(env)
    _draft(delivery)
    result = _prompt(env, WORD)
    assert result.returncode == 0, result.stderr
    approvals = _approvals(env)
    assert len(approvals) == 1
    assert approvals[0]["session_id"] == SESSION
    assert (
        approvals[0]["draft_digest"]
        == json.loads((delivery / gate.MANIFEST).read_text())["draft_digest"]
    )
    context = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
    assert "SHOP-7" in context


def test_surrounding_whitespace_is_ignored(env) -> None:
    _draft(_ticket_delivery(env))
    _prompt(env, f"  {WORD}\n")
    assert len(_approvals(env)) == 1


@pytest.mark.parametrize("text", [f"{WORD}!", f"{WORD} пожалуйста", "ok", "Публикуй", ""])
def test_anything_else_records_nothing(env, text) -> None:
    _draft(_ticket_delivery(env))
    result = _prompt(env, text)
    assert result.returncode == 0
    assert result.stdout == ""
    assert _approvals(env) == []


def test_other_session_does_not_approve(env) -> None:
    _draft(_ticket_delivery(env))
    _prompt(env, WORD, session="session-2")
    assert _approvals(env) == []


def test_draft_without_session_is_approved_from_any_session(env) -> None:
    _draft(_ticket_delivery(env), session_id=None)
    _prompt(env, WORD, session="session-2")
    assert len(_approvals(env)) == 1


def test_drafts_edited_after_recording_are_not_approved(env) -> None:
    delivery = _ticket_delivery(env)
    _draft(delivery)
    (delivery / "report.jira.md").write_text("Something else.\n", encoding="utf-8")
    result = _prompt(env, WORD)
    assert _approvals(env) == []
    context = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
    assert "changed" in context


def test_publish_word_without_pending_drafts_says_so(env) -> None:
    result = _prompt(env, WORD)
    assert _approvals(env) == []
    context = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
    assert "no" in context.lower()


def test_repeated_word_does_not_duplicate_the_approval(env) -> None:
    _draft(_ticket_delivery(env))
    _prompt(env, WORD)
    _prompt(env, WORD)
    assert len(_approvals(env)) == 1


# --- PreToolUse -------------------------------------------------------------------------


def test_ticket_without_a_delivery_run_passes(env) -> None:
    _draft(_ticket_delivery(env))
    assert _decision(_comment(env, key="OPS-1")) is None


def test_pending_drafts_without_approval_are_denied(env) -> None:
    _draft(_ticket_delivery(env))
    result = _comment(env)
    assert _decision(result) == "deny"
    reason = json.loads(result.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
    assert WORD in reason
    assert "SHOP-7" in reason


def test_approved_drafts_pass(env) -> None:
    _draft(_ticket_delivery(env))
    _prompt(env, WORD)
    assert _decision(_comment(env)) is None


def test_redrafting_after_approval_needs_a_new_word(env) -> None:
    delivery = _ticket_delivery(env)
    _draft(delivery)
    _prompt(env, WORD)
    _draft(delivery, drafted_at="2026-12-30T11:00:00+00:00", comment="Second version.\n")
    assert _decision(_comment(env)) == "deny"


def test_editing_a_draft_after_approval_is_denied(env) -> None:
    delivery = _ticket_delivery(env)
    _draft(delivery)
    _prompt(env, WORD)
    (delivery / "report.jira.md").write_text("Tampered.\n", encoding="utf-8")
    assert _decision(_comment(env)) == "deny"


def test_approval_with_same_digest_but_older_than_the_draft_is_denied(env) -> None:
    delivery = _ticket_delivery(env)
    _draft(delivery)
    _prompt(env, WORD)
    _draft(delivery, drafted_at="2999-01-01T00:00:00+00:00")
    assert _decision(_comment(env)) == "deny"


@pytest.mark.parametrize(
    ("tool", "tool_input"),
    [
        ("mcp__atlassian__editJiraIssue", {"issueIdOrKey": "SHOP-7", "fields": []}),
        ("mcp__atlassian__transitionJiraIssue", {"issueIdOrKey": "SHOP-7"}),
        (
            "mcp__atlassian__executeWrite",
            {"name": "uploadAttachmentToJiraIssue", "inputs": {"issueIdOrKey": "SHOP-7"}},
        ),
        (
            "mcp__atlassian__transitionJiraIssue",
            {"issueIdOrKey": "https://acme.atlassian.net/browse/SHOP-7"},
        ),
    ],
)
def test_every_gated_write_shape_finds_the_key(env, tool, tool_input) -> None:
    _draft(_ticket_delivery(env))
    result = _run(
        env, "pretool", {"session_id": SESSION, "tool_name": tool, "tool_input": tool_input}
    )
    assert _decision(result) == "deny"


def test_unkeyed_write_is_denied_while_this_session_has_pending_drafts(env) -> None:
    _draft(_ticket_delivery(env))
    payload = {
        "session_id": SESSION,
        "tool_name": "mcp__atlassian__createJiraIssue",
        "tool_input": {"projectKey": "SHOP", "summary": "x", "issueType": "Task"},
    }
    assert _decision(_run(env, "pretool", payload)) == "deny"
    payload["session_id"] = "session-2"
    assert _decision(_run(env, "pretool", payload)) is None


def test_unkeyed_write_passes_once_published(env) -> None:
    _draft(_ticket_delivery(env), published_at="2026-12-30T12:00:00+00:00")
    payload = {
        "session_id": SESSION,
        "tool_name": "mcp__atlassian__createJiraIssue",
        "tool_input": {"projectKey": "SHOP", "summary": "x", "issueType": "Task"},
    }
    assert _decision(_run(env, "pretool", payload)) is None


def test_non_gated_tool_passes(env) -> None:
    _draft(_ticket_delivery(env))
    payload = {
        "session_id": SESSION,
        "tool_name": "mcp__atlassian__getJiraIssue",
        "tool_input": {"issueIdOrKey": "SHOP-7"},
    }
    assert _decision(_run(env, "pretool", payload)) is None


def test_machine_without_profiles_passes(env, tmp_path) -> None:
    env["DELIVERY_PROFILE_DIR"] = str(tmp_path / "absent")
    assert _decision(_comment(env)) is None


def test_invalid_profile_fails_closed(env) -> None:
    Path(env["DELIVERY_PROFILE_DIR"], "acme.yaml").write_text("version: 1\n", encoding="utf-8")
    result = _comment(env)
    assert _decision(result) == "deny"
    assert "profile" in json.loads(result.stdout)["hookSpecificOutput"]["permissionDecisionReason"]


def test_corrupt_manifest_for_the_ticket_fails_closed(env) -> None:
    delivery = _ticket_delivery(env)
    _draft(delivery)
    (delivery / gate.MANIFEST).write_text("{not json", encoding="utf-8")
    assert _decision(_comment(env)) == "deny"


def test_missing_loader_passes(env, tmp_path) -> None:
    env["DELIVERY_PROFILE_LOADER_DIR"] = str(tmp_path / "no-loader")
    env["HOME"] = str(tmp_path / "empty-home")
    _draft(_ticket_delivery(env))
    assert _decision(_comment(env)) is None


def test_garbage_stdin_is_ignored(env) -> None:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "pretool"],
        input="not json",
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=30,
    )
    assert result.returncode == 0
    assert result.stdout == ""


def test_digest_depends_on_names_and_contents(tmp_path) -> None:
    (tmp_path / "a.md").write_text("x", encoding="utf-8")
    (tmp_path / "b.md").write_text("x", encoding="utf-8")
    assert gate.drafts_digest(tmp_path, ["a.md"]) != gate.drafts_digest(tmp_path, ["b.md"])
    assert gate.drafts_digest(tmp_path, ["a.md", "b.md"]) == gate.drafts_digest(
        tmp_path, ["b.md", "a.md"]
    )
