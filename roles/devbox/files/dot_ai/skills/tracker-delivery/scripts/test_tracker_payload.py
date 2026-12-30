from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import tracker_payload as tp
from publish_gate import MANIFEST, read_manifest

SKILLS = Path(__file__).parents[2]
PROFILE = SKILLS / "delivery-profile" / "scripts" / "testdata" / "acme.yaml"
EVIDENCE = SKILLS / "verification-report" / "scripts" / "testdata" / "evidence.json"


@pytest.fixture
def delivery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(PROFILE, profiles / "acme.yaml")
    monkeypatch.setenv("DELIVERY_PROFILE_DIR", str(profiles))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.setenv("DELIVERY_GATE_STATE_DIR", str(tmp_path / "gate-state"))
    monkeypatch.delenv("DELIVERY_PROFILE", raising=False)
    ticket = tmp_path / "work" / "acme-notes" / "Projects" / "Releases" / "Release-1.2" / "SHOP-42"
    directory = ticket / "delivery"
    (directory / "evidence").mkdir(parents=True)
    (ticket / "SHOP-42.md").write_text("# note\n", encoding="utf-8")
    shutil.copy(EVIDENCE, directory / "evidence" / "evidence.json")
    (directory / "evidence" / "01-anonymous.png").write_bytes(b"png")
    assert tp.render_report.main(["render", str(directory / "evidence" / "evidence.json"),
                                  "--out-dir", str(directory)]) == 0  # fmt: skip
    return directory


def _approve(delivery: Path, tmp_path: Path) -> None:
    manifest = read_manifest(delivery)
    approvals = tmp_path / "gate-state" / "approvals"
    approvals.mkdir(parents=True, exist_ok=True)
    entry = {
        "ticket": manifest.ticket,
        "approved_at": (datetime.now(UTC) + timedelta(seconds=1)).isoformat(),
        "draft_digest": manifest.draft_digest,
        "session_id": "s1",
        "manifest": str(delivery / MANIFEST),
    }
    (approvals / f"{manifest.ticket}.jsonl").write_text(json.dumps(entry) + "\n", encoding="utf-8")


def test_test_steps_come_from_scenarios_with_action_and_expected(delivery: Path) -> None:
    evidence = tp.render_report.load_evidence(delivery / "evidence" / "evidence.json")
    assert tp.test_steps(evidence) == (
        "1. Action: Call `GET /api/orders` without credentials.\n"
        "   - Expected Result: HTTP `401` with an empty body.\n"
        "2. Action: Call `GET /api/orders` with a valid token.\n"
        "   - Expected Result: HTTP `200` with the orders of the tenant.\n"
    )


@pytest.mark.usefixtures("delivery")
def test_test_steps_need_at_least_one_scenario() -> None:
    data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    for scenario in data["scenarios"]:
        scenario.pop("action", None)
    evidence = tp.render_report.Evidence.model_validate(data)
    with pytest.raises(tp.TrackerError, match="action and expected"):
        tp.test_steps(evidence)


def test_draft_writes_test_steps_and_records_the_manifest(delivery: Path, capsys) -> None:
    assert tp.main(["draft", "SHOP-42", "--session-id", "s1"]) == 0
    assert (delivery / "test-steps.jira.md").read_text(encoding="utf-8").startswith("1. Action:")
    manifest = read_manifest(delivery)
    assert manifest.publish_word == "публикуй"
    assert manifest.session_id == "s1"
    assert manifest.draft_files == ("report.jira.md", "test-steps.jira.md")
    out = capsys.readouterr().out
    assert "**Verification of [SHOP-42]" in out
    assert "публикуй" in out


def test_draft_with_checker_findings_records_nothing(delivery: Path, capsys) -> None:
    report = delivery / "report.jira.md"
    report.write_text(report.read_text(encoding="utf-8") + "\nSee SHOP-43; it fails.\n")
    assert tp.main(["draft", "SHOP-42"]) == 1
    err = capsys.readouterr().err
    assert "unlinked-jira-key" in err
    assert "semicolon" in err
    assert not (delivery / MANIFEST).exists()


def test_draft_without_the_rendered_report_fails(delivery: Path, capsys) -> None:
    (delivery / "report.jira.md").unlink()
    assert tp.main(["draft", "SHOP-42"]) == 2
    assert "render_report.py" in capsys.readouterr().err


def test_dry_run_prints_every_call_without_approval(delivery: Path, capsys) -> None:
    assert tp.main(["draft", "SHOP-42", "--session-id", "s1"]) == 0
    capsys.readouterr()
    assert tp.main(["payloads", "SHOP-42", "--dry-run"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["dry_run"] is True
    assert plan["gate"] == "awaiting"
    tools = [call["tool"] for call in plan["calls"]]
    assert tools == [
        "mcp__atlassian__executeWrite",
        "mcp__atlassian__editJiraIssue",
        "mcp__atlassian__addOrEditJiraIssueComment",
        "mcp__atlassian__transitionJiraIssue",
    ]
    upload, steps, comment, transition = (call["input"] for call in plan["calls"])
    cloud = "00000000-0000-0000-0000-000000000000"
    assert upload == {
        "name": "uploadAttachmentToJiraIssue",
        "cloudId": cloud,
        "inputs": {
            "issueIdOrKey": "SHOP-42",
            "filePath": str(delivery / "evidence" / "01-anonymous.png"),
        },
    }
    assert steps["fields"] == [
        {"id": "customfield_10100", "value": (delivery / "test-steps.jira.md").read_text()},
    ]
    assert comment["commentBody"] == (delivery / "report.jira.md").read_text()
    assert comment["contentFormat"] == "markdown"
    assert transition == {
        "cloudId": cloud,
        "issueIdOrKey": "SHOP-42",
        "targetStatus": {"name": "In Testing"},
    }


@pytest.mark.usefixtures("delivery")
def test_payloads_without_approval_exit_3(capsys) -> None:
    assert tp.main(["draft", "SHOP-42"]) == 0
    capsys.readouterr()
    assert tp.main(["payloads", "SHOP-42"]) == 3
    assert "публикуй" in capsys.readouterr().err


@pytest.mark.usefixtures("delivery")
def test_payloads_before_any_draft_exit_3(capsys) -> None:
    assert tp.main(["payloads", "SHOP-42", "--dry-run"]) == 3
    assert "draft" in capsys.readouterr().err


def test_payloads_after_approval(delivery: Path, tmp_path: Path, capsys) -> None:
    assert tp.main(["draft", "SHOP-42"]) == 0
    _approve(delivery, tmp_path)
    capsys.readouterr()
    assert tp.main(["payloads", "SHOP-42"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["dry_run"] is False
    assert plan["gate"] == "approved"


def test_published_marks_the_manifest(delivery: Path, tmp_path: Path) -> None:
    assert tp.main(["draft", "SHOP-42"]) == 0
    _approve(delivery, tmp_path)
    assert tp.main(["published", "SHOP-42"]) == 0
    assert read_manifest(delivery).published_at is not None


@pytest.mark.usefixtures("delivery")
def test_published_refuses_unapproved_drafts(capsys) -> None:
    assert tp.main(["draft", "SHOP-42"]) == 0
    assert tp.main(["published", "SHOP-42"]) == 3
    assert "approved" in capsys.readouterr().err
