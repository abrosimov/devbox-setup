"""Delivery runs at each point of the pipeline, built on disk for the stage_next tests.

A run is a ``delivery/`` directory with ``state.yaml`` and the files a stage leaves behind.
``RUN_POINTS`` builds them in the order a real run reaches them, each from the one before, so
a test can stop a run anywhere and ask what comes next. The profile is the delivery-profile
reference (``acme``): ``orders-api`` deploys to the writable ``local`` target, ``web-ui`` has no
workload there, ``dev`` is the post-merge target.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Final

import state as st
import yaml

publish_gate = st.publish_gate

if TYPE_CHECKING:
    from collections.abc import Callable

    import pytest

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
PROFILE: Final[Path] = SKILLS / "delivery-profile" / "scripts" / "testdata" / "acme.yaml"
KEY: Final[str] = "EF-9754"
BRANCH: Final[str] = "EF-9754_mig_status"
HEADS: Final[dict[str, str]] = {"orders-api": "a1b2c3d4", "web-ui": "e5f6a7b8"}
T0: Final[datetime] = datetime(2026, 12, 30, 9, 0, tzinfo=UTC)

PLAN: Final[dict] = {
    "repos": ["orders-api", "web-ui"],
    "scenarios": [
        {
            "id": "anonymous-refused",
            "criterion": "An anonymous call answers 401.",
            "method": "api-tool",
            "evidence": "ef-9754-local.jsonl",
        },
        {
            "id": "order-list-column",
            "criterion": "The order list shows the status column.",
            "method": "browser",
        },
        {
            "id": "gpu-order",
            "criterion": "An order on a GPU node is shown.",
            "method": "api-tool",
            "needs": ["gpu"],
        },
    ],
}
PRE_MERGE: Final[tuple[str, ...]] = ("anonymous-refused", "order-list-column")
POST_MERGE: Final[tuple[str, ...]] = ("gpu-order",)


def install_profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(PROFILE, profiles / "acme.yaml")
    monkeypatch.setenv("DELIVERY_PROFILE_DIR", str(profiles))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.setenv("DELIVERY_GATE_STATE_DIR", str(tmp_path / "gate-state"))
    monkeypatch.delenv("DELIVERY_PROFILE", raising=False)


def _write(path: Path, text: str, when: datetime) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    stamp = when.timestamp()
    os.utime(path, (stamp, stamp))


def load(delivery: Path) -> st.RunState:
    return st.load_state(delivery)


def save(delivery: Path, run: st.RunState) -> None:
    st.save_state(delivery, run)


def fresh(delivery: Path) -> None:
    delivery.mkdir(parents=True)
    (delivery / "evidence").mkdir()
    save(delivery, st.RunState(ticket=KEY, profile="acme"))


def planned(delivery: Path) -> None:
    _write(delivery / "plan.md", "# Plan\n", T0)
    _write(delivery / "scenarios.yaml", yaml.safe_dump(PLAN, sort_keys=False), T0)


def plan_approved(delivery: Path) -> None:
    run = load(delivery)
    run.gates.G1 = st.PlanGate(status="approved", at=T0)
    run.stage = "S2"
    save(delivery, run)


def implemented(delivery: Path) -> None:
    run = load(delivery)
    for repo, sha in HEADS.items():
        st.update_repo(run, repo, worktree=f"/work/{repo}/{BRANCH}", branch=BRANCH, head_sha=sha)
    run.stage = "S3"
    save(delivery, run)


def deployed(delivery: Path) -> None:
    run = load(delivery)
    run.deployments["local"] = st.Deployment(repos={"orders-api": HEADS["orders-api"]}, at=T0)
    run.stage = "S4"
    save(delivery, run)


def verified(delivery: Path) -> None:
    evidence = delivery / "evidence"
    _write(evidence / "rollout-local.json", "{}\n", T0 + timedelta(minutes=10))
    _write(evidence / "evidence.json", "{}\n", T0 + timedelta(minutes=20))
    run = load(delivery)
    status: st.ScenarioStatus = "PASS"
    run.scenarios.update(dict.fromkeys(PRE_MERGE, status))
    run.stage = "S5"
    save(delivery, run)


def rendered(delivery: Path) -> None:
    for name in ("report.mr.md", "report.jira.md"):
        _write(delivery / name, "## Verification\n", T0 + timedelta(minutes=30))
    run = load(delivery)
    run.stage = "S6"
    save(delivery, run)


def reviewer_chosen(delivery: Path) -> None:
    run = load(delivery)
    run.gates.G2 = st.ReviewerGate(reviewer="jdoe", at=T0)
    save(delivery, run)


def mrs_open(delivery: Path) -> None:
    run = load(delivery)
    for number, repo in enumerate(HEADS, start=1):
        st.update_repo(run, repo, mr_iid=100 + number, auto_merge="enabled")
    run.stage = "S7"
    save(delivery, run)


def fix_round_one(delivery: Path) -> None:
    """Interrupted in S7: one fix round pushed and counted, the MRs not merged yet."""
    run = load(delivery)
    run.fix_rounds = 1
    save(delivery, run)


def merged(delivery: Path) -> None:
    run = load(delivery)
    for repo in HEADS:
        st.update_repo(run, repo, merged=True)
    run.stage = "S8"
    save(delivery, run)


def post_merge_verified(delivery: Path) -> None:
    evidence = delivery / "evidence"
    _write(evidence / "rollout-dev.json", "{}\n", T0 + timedelta(hours=2))
    _write(evidence / "evidence.json", "{}\n", T0 + timedelta(hours=2))
    run = load(delivery)
    blocked: st.ScenarioStatus = "BLOCKED"
    run.scenarios.update({"cd-wait": "PASS", **dict.fromkeys(POST_MERGE, blocked)})
    save(delivery, run)


def post_merge_posted(delivery: Path) -> None:
    later = T0 + timedelta(hours=3)
    for name in ("report.mr.md", "report.jira.md", "report.mr.post-merge.md"):
        _write(delivery / name, "## Verification\n", later)
    run = load(delivery)
    run.steps["post-merge-posted"] = later
    save(delivery, run)


def drafted(delivery: Path) -> None:
    _write(delivery / "test-steps.jira.md", "1. Call the API.\n", T0 + timedelta(hours=3))
    publish_gate.record_draft(
        delivery, KEY, "публикуй", ["report.jira.md", "test-steps.jira.md"], session_id=None
    )


def publish_word(delivery: Path) -> None:
    """What the publish-gate hook writes when the user sends the publish word."""
    manifest = publish_gate.read_manifest(delivery)
    approvals = publish_gate.approvals_file(KEY)
    approvals.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "ticket": KEY,
        "approved_at": (manifest.drafted_at + timedelta(seconds=1)).isoformat(),
        "draft_digest": manifest.draft_digest,
        "session_id": None,
        "manifest": str(delivery / publish_gate.MANIFEST),
    }
    approvals.write_text(json.dumps(entry) + "\n", encoding="utf-8")


def published(delivery: Path) -> None:
    publish_gate.mark_published(delivery)


def closing(delivery: Path) -> None:
    run = load(delivery)
    run.stage = "S9"
    save(delivery, run)


def closed(delivery: Path) -> None:
    _write(delivery / "next-session.md", "/techne-deliver EF-9754\n", T0 + timedelta(hours=4))
    run = load(delivery)
    run.steps["final-report"] = T0 + timedelta(hours=4)
    save(delivery, run)


RUN_POINTS: Final[tuple[tuple[str, Callable[[Path], None]], ...]] = (
    ("fresh", fresh),
    ("planned", planned),
    ("plan-approved", plan_approved),
    ("implemented", implemented),
    ("deployed", deployed),
    ("verified", verified),
    ("rendered", rendered),
    ("reviewer-chosen", reviewer_chosen),
    ("mrs-open", mrs_open),
    ("fix-round-one", fix_round_one),
    ("merged", merged),
    ("post-merge-verified", post_merge_verified),
    ("post-merge-posted", post_merge_posted),
    ("drafted", drafted),
    ("publish-word", publish_word),
    ("published", published),
    ("closing", closing),
    ("closed", closed),
)
POINT_NAMES: Final[tuple[str, ...]] = tuple(name for name, _ in RUN_POINTS)


def build(delivery: Path, point: str) -> Path:
    """Build the run as it stands at ``point``, replaying every earlier point first."""
    for name, step in RUN_POINTS:
        step(delivery)
        if name == point:
            return delivery
    msg = f"unknown run point {point!r}"
    raise ValueError(msg)
