from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
import run_fixtures as rf
import stage_next as sn
import state as st
import yaml
from profile_load import load_profile

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rf.install_profile(tmp_path, monkeypatch)


def _at(tmp_path: Path, point: str) -> Path:
    return rf.build(tmp_path / "EF-9754" / "delivery", point)


def _decide(delivery: Path) -> sn.NextAction:
    return sn.decide(load_profile(), st.load_state(delivery), delivery)


def _edit(delivery: Path, **changes: str | int) -> None:
    run = st.load_state(delivery)
    st.save_state(delivery, run.model_copy(update=changes))


# Each point of a run, and what a session resuming there does next.
EXPECTED = {
    "fresh": ("S1", "run", "intake", None),
    "planned": ("S1", "gate", "approve-plan", "G1"),
    "plan-approved": ("S2", "run", "implement", None),
    "implemented": ("S3", "run", "deploy", None),
    "deployed": ("S4", "run", "verify-pre-merge", None),
    "verified": ("S5", "run", "render", None),
    "rendered": ("S6", "gate", "choose-reviewer", "G2"),
    "reviewer-chosen": ("S6", "run", "open-mrs", None),
    "mrs-open": ("S7", "run", "feedback-round", None),
    "fix-round-one": ("S7", "run", "feedback-round", None),
    "merged": ("S8", "run", "verify-post-merge", None),
    "post-merge-verified": ("S8", "run", "render-post-merge", None),
    "post-merge-posted": ("S8", "gate", "tracker-draft", "G3"),
    "drafted": ("S8", "gate", "await-publish-word", "G3"),
    "publish-word": ("S8", "run", "tracker-publish", None),
    "published": ("S8", "run", "advance", None),
    "closing": ("S9", "run", "final-report", None),
    "closed": ("S9", "done", "accept", None),
}


def test_every_run_point_has_an_expectation() -> None:
    assert tuple(EXPECTED) == rf.POINT_NAMES


@pytest.mark.parametrize("point", rf.POINT_NAMES)
def test_the_next_action_at_each_point(tmp_path: Path, point: str) -> None:
    action = _decide(_at(tmp_path, point))
    assert (action.stage, action.kind, action.action, action.gate) == EXPECTED[point]


@pytest.mark.parametrize(
    ("point", "stage", "target"),
    [
        ("plan-approved", "S1", "S2"),
        ("implemented", "S2", "S3"),
        ("deployed", "S3", "S4"),
        ("verified", "S4", "S5"),
        ("rendered", "S5", "S6"),
        ("mrs-open", "S6", "S7"),
        ("merged", "S7", "S8"),
        ("published", "S8", "S9"),
    ],
)
def test_a_finished_stage_advances(tmp_path: Path, point: str, stage: str, target: str) -> None:
    delivery = _at(tmp_path, point)
    _edit(delivery, stage=stage)
    action = _decide(delivery)
    assert (action.kind, action.action, action.advance_to) == ("run", "advance", target)


@pytest.mark.parametrize("point", rf.POINT_NAMES)
def test_no_decision_advances_through_a_closed_gate(tmp_path: Path, point: str) -> None:
    delivery = _at(tmp_path, point)
    run = st.load_state(delivery)
    action = _decide(delivery)
    if action.advance_to is not None:
        assert st.gate_blocking(run, delivery, action.advance_to) is None
        assert st.advance(run, delivery, action.advance_to).stage == action.advance_to


def test_the_plan_gate_holds_until_the_user_approves(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "planned")
    run = st.load_state(delivery)
    with pytest.raises(st.RefusedError, match="G1"):
        st.advance(run, delivery, "S2")


def test_the_reviewer_gate_holds_after_the_reports(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "rendered")
    run = st.load_state(delivery)
    with pytest.raises(st.RefusedError, match="G2"):
        st.advance(run, delivery, "S7")


def test_drafts_without_the_publish_word_block_the_tracker(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "drafted")
    action = _decide(delivery)
    assert (action.kind, action.gate) == ("gate", "G3")
    with pytest.raises(st.RefusedError, match="G3"):
        st.advance(st.load_state(delivery), delivery, "S9")


def test_drafts_edited_after_the_publish_word_need_a_new_draft(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "publish-word")
    (delivery / "test-steps.jira.md").write_text("1. Something else.\n", encoding="utf-8")
    action = _decide(delivery)
    assert (action.kind, action.action, action.gate) == ("gate", "tracker-draft", "G3")


def test_a_run_interrupted_mid_review_resumes_with_the_next_round(tmp_path: Path) -> None:
    action = _decide(_at(tmp_path, "fix-round-one"))
    assert "Fix round 2 of 3" in action.detail
    assert action.skill == "mr-delivery"
    assert action.items == ("orders-api", "web-ui")


def test_a_partly_merged_run_reviews_only_the_open_mr(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "fix-round-one")
    run = st.load_state(delivery)
    st.update_repo(run, "orders-api", merged=True)
    st.save_state(delivery, run)
    assert _decide(delivery).items == ("web-ui",)


def test_the_fix_round_limit_turns_into_a_wait(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "fix-round-one")
    _edit(delivery, fix_rounds=3)
    action = _decide(delivery)
    assert (action.kind, action.action) == ("wait", "fix-limit-reached")


def test_a_deferred_auto_merge_is_turned_on_after_its_predecessor(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "mrs-open")
    run = st.load_state(delivery)
    st.update_repo(run, "orders-api", merged=True)
    st.update_repo(run, "web-ui", auto_merge="deferred")
    st.save_state(delivery, run)
    action = _decide(delivery)
    assert (action.action, action.items) == ("enable-auto-merge", ("web-ui",))


def test_the_tracker_waits_for_every_merge(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "merged")
    run = st.load_state(delivery)
    st.update_repo(run, "web-ui", merged=False)
    st.save_state(delivery, run)
    action = _decide(delivery)
    assert (action.kind, action.action, action.items) == ("wait", "await-merge", ("web-ui",))


def test_post_merge_verification_waits_for_cd_and_the_dev_scenarios(tmp_path: Path) -> None:
    action = _decide(_at(tmp_path, "merged"))
    assert action.items == ("cd-wait", "evidence/rollout-dev.json", "gpu-order")
    assert action.skill == "cluster-verify"


def test_the_deploy_uses_the_skill_the_profile_names(tmp_path: Path) -> None:
    action = _decide(_at(tmp_path, "implemented"))
    assert action.skill == "acme-local-deploy"
    assert action.items == ("local: orders-api=a1b2c3d4",)


def test_a_new_head_after_deploying_needs_a_new_deploy(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "deployed")
    run = st.load_state(delivery)
    st.update_repo(run, "orders-api", head_sha="99999999")
    run.stage = "S3"
    st.save_state(delivery, run)
    assert _decide(delivery).items == ("local: orders-api=99999999",)


def test_a_target_without_a_deploy_skill_blocks_the_deploy(tmp_path: Path) -> None:
    profiles = tmp_path / "profiles" / "acme.yaml"
    data = yaml.safe_load(profiles.read_text(encoding="utf-8"))
    del data["targets"]["local"]["deploy_skill"]
    profiles.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    action = _decide(_at(tmp_path, "implemented"))
    assert (action.kind, action.action) == ("blocked", "no-deploy-skill")


def test_verification_names_the_workplace_recipes(tmp_path: Path) -> None:
    action = _decide(_at(tmp_path, "deployed"))
    assert "acme-verify-recipes" in action.detail
    assert action.items == ("evidence/rollout-local.json", "anonymous-refused", "order-list-column")


def test_a_failed_criterion_sends_the_run_back_to_implementation(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "verified")
    run = st.load_state(delivery)
    run.scenarios["anonymous-refused"] = "FAIL"
    run.stage = "S4"
    st.save_state(delivery, run)
    action = _decide(delivery)
    assert (action.kind, action.action, action.items) == (
        "blocked",
        "fix-failures",
        ("anonymous-refused",),
    )


def test_a_blocked_scenario_does_not_stop_the_run(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "verified")
    run = st.load_state(delivery)
    run.scenarios["order-list-column"] = "BLOCKED"
    run.stage = "S4"
    st.save_state(delivery, run)
    assert _decide(delivery).action == "advance"


def test_reports_older_than_the_evidence_are_rendered_again(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "rendered")
    _edit(delivery, stage="S5")
    (delivery / "evidence" / "evidence.json").write_text("{}\n", encoding="utf-8")
    assert _decide(delivery).action == "render"


def test_different_branches_block_the_implementation(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "implemented")
    run = st.load_state(delivery)
    st.update_repo(run, "web-ui", branch="other_branch")
    run.stage = "S2"
    st.save_state(delivery, run)
    action = _decide(delivery)
    assert (action.kind, action.action) == ("blocked", "branch-mismatch")


def test_a_plan_with_an_unknown_repository_is_blocked(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "planned")
    plan = yaml.safe_load((delivery / "scenarios.yaml").read_text(encoding="utf-8"))
    plan["repos"] = ["orders-api", "ghost"]
    (delivery / "scenarios.yaml").write_text(yaml.safe_dump(plan), encoding="utf-8")
    action = _decide(delivery)
    assert (action.kind, action.action, action.items) == ("blocked", "fix-plan", ("ghost",))


def test_an_invalid_plan_is_blocked(tmp_path: Path) -> None:
    delivery = _at(tmp_path, "planned")
    (delivery / "scenarios.yaml").write_text("scenarios: []\n", encoding="utf-8")
    action = _decide(delivery)
    assert (action.kind, action.action) == ("blocked", "fix-plan")


def test_the_scenarios_template_is_a_valid_test_plan() -> None:
    template = rf.SKILLS / "ticket-delivery" / "templates" / "scenarios.yaml"
    plan = sn.target_select.load_plan(template)
    assert plan.repos == ("example-service",)
    assert {scenario.method for scenario in plan.scenarios} == {"api-tool", "browser"}


def _snapshot(root: Path) -> dict[str, tuple[bytes, float]]:
    return {
        str(path.relative_to(root)): (path.read_bytes(), path.stat().st_mtime)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


@pytest.mark.parametrize("point", rf.POINT_NAMES)
def test_deciding_is_repeatable_and_writes_nothing(tmp_path: Path, point: str) -> None:
    delivery = _at(tmp_path, point)
    before = _snapshot(tmp_path)
    assert _decide(delivery) == _decide(delivery)
    assert _snapshot(tmp_path) == before


def test_cli_prints_the_decision_for_a_delivery_dir(tmp_path: Path, capsys) -> None:
    delivery = _at(tmp_path, "fix-round-one")
    assert sn.main(["EF-9754", "--delivery-dir", str(delivery)]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert (printed["stage"], printed["action"]) == ("S7", "feedback-round")
    assert "gate" not in printed


def test_cli_refuses_another_tickets_run(tmp_path: Path, capsys) -> None:
    delivery = _at(tmp_path, "fresh")
    assert sn.main(["EF-1", "--delivery-dir", str(delivery)]) == 2
    assert "EF-9754" in capsys.readouterr().err
