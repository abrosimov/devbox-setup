from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import state as st
import yaml

SKILLS = Path(__file__).parents[2]
PROFILE = SKILLS / "delivery-profile" / "scripts" / "testdata" / "acme.yaml"


@pytest.fixture
def ticket(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(PROFILE, profiles / "acme.yaml")
    monkeypatch.setenv("DELIVERY_PROFILE_DIR", str(profiles))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.setenv("DELIVERY_GATE_STATE_DIR", str(tmp_path / "gate-state"))
    monkeypatch.delenv("DELIVERY_PROFILE", raising=False)
    releases = tmp_path / "work" / "acme-notes" / "Projects" / "Releases" / "Release-1.2"
    folder = releases / "SHOP-7"
    folder.mkdir(parents=True)
    (folder / "SHOP-7.md").write_text("# note\n", encoding="utf-8")
    (releases / "SHOP-8.md").write_text("# single file\n", encoding="utf-8")
    return folder


def _state(ticket: Path) -> dict:
    return yaml.safe_load((ticket / "delivery" / "state.yaml").read_text(encoding="utf-8"))


def _show(capsys) -> dict:
    assert st.main(["show", "SHOP-7"]) == 0
    return json.loads(capsys.readouterr().out)


def test_init_creates_the_run(ticket: Path, capsys) -> None:
    assert st.main(["init", "SHOP-7"]) == 0
    data = _state(ticket)
    assert data["ticket"] == "SHOP-7"
    assert data["profile"] == "acme"
    assert data["stage"] == "S1"
    assert data["gates"]["G1"]["status"] == "pending"
    assert (ticket / "delivery" / "evidence").is_dir()
    assert "S1" in capsys.readouterr().out


def test_init_is_idempotent(ticket: Path) -> None:
    assert st.main(["init", "SHOP-7"]) == 0
    st.main(["gate", "SHOP-7", "G1", "--approve"])
    st.main(["advance", "SHOP-7", "--to", "S2"])
    assert st.main(["init", "SHOP-7"]) == 0
    assert _state(ticket)["stage"] == "S2"


@pytest.mark.usefixtures("ticket")
def test_init_refuses_a_single_file_note(capsys) -> None:
    assert st.main(["init", "SHOP-8"]) == 3
    assert "convert SHOP-8 --yes" in capsys.readouterr().err


@pytest.mark.usefixtures("ticket")
def test_advance_one_stage_at_a_time(capsys) -> None:
    st.main(["init", "SHOP-7"])
    st.main(["gate", "SHOP-7", "G1", "--approve"])
    assert st.main(["advance", "SHOP-7", "--to", "S3"]) == 3
    assert "S2" in capsys.readouterr().err
    assert st.main(["advance", "SHOP-7", "--to", "S2"]) == 0


def test_g1_guards_implementation(ticket: Path, capsys) -> None:
    st.main(["init", "SHOP-7"])
    capsys.readouterr()
    assert st.main(["advance", "SHOP-7", "--to", "S2"]) == 3
    assert "G1" in capsys.readouterr().err
    assert _state(ticket)["stage"] == "S1"
    assert st.main(["gate", "SHOP-7", "G1", "--approve", "--note", "plan v2"]) == 0
    assert st.main(["advance", "SHOP-7", "--to", "S2"]) == 0
    assert _state(ticket)["gates"]["G1"]["note"] == "plan v2"


def _walk_to(stage: str) -> None:
    st.main(["init", "SHOP-7"])
    st.main(["gate", "SHOP-7", "G1", "--approve"])
    for target in st.STAGE_IDS[1 : st.STAGE_IDS.index(stage) + 1]:
        if target == "S7":
            st.main(["gate", "SHOP-7", "G2", "--reviewer", "jdoe"])
        assert st.main(["advance", "SHOP-7", "--to", target]) == 0, target


def test_g2_guards_the_review_loop(ticket: Path, capsys) -> None:
    _walk_to("S6")
    capsys.readouterr()
    assert st.main(["advance", "SHOP-7", "--to", "S7"]) == 3
    assert "G2" in capsys.readouterr().err
    assert st.main(["gate", "SHOP-7", "G2", "--reviewer", "jdoe"]) == 0
    assert st.main(["advance", "SHOP-7", "--to", "S7"]) == 0
    assert _state(ticket)["gates"]["G2"]["reviewer"] == "jdoe"


def test_advancing_to_the_current_stage_changes_nothing(ticket: Path) -> None:
    _walk_to("S3")
    before = (ticket / "delivery" / "state.yaml").read_bytes()
    assert st.main(["advance", "SHOP-7", "--to", "S3"]) == 0
    assert (ticket / "delivery" / "state.yaml").read_bytes() == before


def test_an_earlier_stage_is_not_reached_by_advance(ticket: Path, capsys) -> None:
    _walk_to("S4")
    capsys.readouterr()
    assert st.main(["advance", "SHOP-7", "--to", "S2"]) == 3
    assert "set-stage" in capsys.readouterr().err
    assert _state(ticket)["stage"] == "S4"


def test_repeating_a_gate_keeps_the_first_record(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["gate", "SHOP-7", "G1", "--approve", "--note", "first"]) == 0
    assert st.main(["gate", "SHOP-7", "G2", "--reviewer", "jdoe"]) == 0
    before = (ticket / "delivery" / "state.yaml").read_bytes()
    assert st.main(["gate", "SHOP-7", "G1", "--approve"]) == 0
    assert st.main(["gate", "SHOP-7", "G2", "--reviewer", "jdoe"]) == 0
    assert (ticket / "delivery" / "state.yaml").read_bytes() == before


def test_a_new_reviewer_replaces_the_old_one(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    st.main(["gate", "SHOP-7", "G2", "--reviewer", "jdoe"])
    assert st.main(["gate", "SHOP-7", "G2", "--reviewer", "asmith"]) == 0
    assert _state(ticket)["gates"]["G2"]["reviewer"] == "asmith"


def test_deployments_record_the_commits_per_target(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["deployed", "SHOP-7", "local", "orders-api=abc1234", "web-ui=def5678"]) == 0
    assert st.main(["deployed", "SHOP-7", "local", "orders-api=abc9999"]) == 0
    deployed = _state(ticket)["deployments"]["local"]
    assert deployed["repos"] == {"orders-api": "abc9999", "web-ui": "def5678"}


@pytest.mark.usefixtures("ticket")
def test_a_deployment_names_a_known_target_and_repo(capsys) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["deployed", "SHOP-7", "moon", "orders-api=abc1234"]) == 2
    assert "moon" in capsys.readouterr().err
    assert st.main(["deployed", "SHOP-7", "local", "ghost=abc1234"]) == 2
    assert "ghost" in capsys.readouterr().err
    assert st.main(["deployed", "SHOP-7", "local", "orders-api"]) == 2
    assert "REPO=SHA" in capsys.readouterr().err


def test_steps_are_recorded_once(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["step", "SHOP-7", "post-merge-posted"]) == 0
    first = _state(ticket)["steps"]["post-merge-posted"]
    assert st.main(["step", "SHOP-7", "post-merge-posted"]) == 0
    assert _state(ticket)["steps"]["post-merge-posted"] == first


@pytest.mark.usefixtures("ticket")
def test_an_unknown_step_is_refused(capsys) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["step", "SHOP-7", "lunch"]) == 2
    assert "lunch" in capsys.readouterr().err


def test_record_scenarios_merges_into_the_state(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    st.main(["scenario", "SHOP-7", "a", "FAIL"])
    delivery = ticket / "delivery"
    assert st.record_scenarios(delivery, {"a": "PASS", "b": "BLOCKED"}) is True
    assert _state(ticket)["scenarios"] == {"a": "PASS", "b": "BLOCKED"}


def test_record_scenarios_without_a_run_does_nothing(tmp_path: Path) -> None:
    assert st.record_scenarios(tmp_path, {"a": "PASS"}) is False
    assert not (tmp_path / "state.yaml").exists()


@pytest.mark.usefixtures("ticket")
def test_g3_guards_closing(capsys) -> None:
    _walk_to("S8")
    capsys.readouterr()
    assert st.main(["advance", "SHOP-7", "--to", "S9"]) == 3
    assert "G3" in capsys.readouterr().err


@pytest.mark.usefixtures("ticket")
def test_g3_is_set_by_the_hook_only(capsys) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["gate", "SHOP-7", "G3", "--approve"]) == 2
    assert "publish word" in capsys.readouterr().err


def test_show_reports_g3_from_the_publish_gate(ticket: Path, tmp_path: Path, capsys) -> None:
    st.main(["init", "SHOP-7"])
    capsys.readouterr()
    assert _show(capsys)["gates"]["G3"] == "not-drafted"
    delivery = ticket / "delivery"
    (delivery / "report.jira.md").write_text("x\n", encoding="utf-8")
    st.publish_gate.record_draft(
        delivery, "SHOP-7", "публикуй", ["report.jira.md"], session_id=None
    )
    assert _show(capsys)["gates"]["G3"] == "awaiting"
    manifest = st.publish_gate.read_manifest(delivery)
    approvals = tmp_path / "gate-state" / "approvals"
    approvals.mkdir(parents=True)
    entry = {
        "ticket": "SHOP-7",
        "approved_at": (datetime.now(UTC) + timedelta(seconds=1)).isoformat(),
        "draft_digest": manifest.draft_digest,
        "session_id": None,
        "manifest": "x",
    }
    (approvals / "SHOP-7.jsonl").write_text(json.dumps(entry) + "\n", encoding="utf-8")
    assert _show(capsys)["gates"]["G3"] == "approved"


def test_set_stage_goes_back_with_a_reason(ticket: Path) -> None:
    _walk_to("S4")
    assert st.main(["set-stage", "SHOP-7", "S2", "--reason", "plan changed"]) == 0
    data = _state(ticket)
    assert data["stage"] == "S2"
    assert data["history"][-1]["note"] == "plan changed"


@pytest.mark.usefixtures("ticket")
def test_set_stage_cannot_skip_forward() -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["set-stage", "SHOP-7", "S5", "--reason", "x"]) == 3


def test_repo_records_are_merged(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["repo", "SHOP-7", "orders-api", "--branch", "SHOP-7_fix"]) == 0
    assert st.main(["repo", "SHOP-7", "orders-api", "--mr-iid", "12", "--head-sha", "abc1234"]) == 0
    repo = _state(ticket)["repos"]["orders-api"]
    assert repo["branch"] == "SHOP-7_fix"
    assert repo["mr_iid"] == 12
    assert repo["head_sha"] == "abc1234"


@pytest.mark.usefixtures("ticket")
def test_repo_must_be_in_the_profile(capsys) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["repo", "SHOP-7", "ghost", "--branch", "x"]) == 2
    assert "ghost" in capsys.readouterr().err


def test_fix_rounds_stop_at_the_profile_limit(ticket: Path, capsys) -> None:
    st.main(["init", "SHOP-7"])
    for expected in (1, 2, 3):
        assert st.main(["fix-round", "SHOP-7"]) == 0
        assert _state(ticket)["fix_rounds"] == expected
    capsys.readouterr()
    assert st.main(["fix-round", "SHOP-7"]) == 3
    assert "3" in capsys.readouterr().err
    assert _state(ticket)["fix_rounds"] == 3


def test_scenario_results(ticket: Path) -> None:
    st.main(["init", "SHOP-7"])
    assert st.main(["scenario", "SHOP-7", "anonymous", "PASS"]) == 0
    assert _state(ticket)["scenarios"] == {"anonymous": "PASS"}


def test_corrupt_state_is_reported(ticket: Path, capsys) -> None:
    st.main(["init", "SHOP-7"])
    (ticket / "delivery" / "state.yaml").write_text("stage: S99\n", encoding="utf-8")
    assert st.main(["show", "SHOP-7"]) == 2
    assert "state.yaml" in capsys.readouterr().err
