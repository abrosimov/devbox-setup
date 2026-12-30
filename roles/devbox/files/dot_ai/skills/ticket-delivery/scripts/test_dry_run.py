"""A dry run of ``/techne-deliver EF-9754``: one run walked point by point through the CLI.

Run with ``-s`` to see the decision a session resuming at each point would get.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
import run_fixtures as rf
import stage_next as sn

if TYPE_CHECKING:
    from pathlib import Path

WALK = (
    ("fresh", "S1 run intake"),
    ("planned", "S1 gate approve-plan G1"),
    ("plan-approved", "S2 run implement"),
    ("implemented", "S3 run deploy"),
    ("deployed", "S4 run verify-pre-merge"),
    ("verified", "S5 run render"),
    ("rendered", "S6 gate choose-reviewer G2"),
    ("reviewer-chosen", "S6 run open-mrs"),
    ("mrs-open", "S7 run feedback-round"),
    ("fix-round-one", "S7 run feedback-round"),
    ("merged", "S8 run verify-post-merge"),
    ("post-merge-verified", "S8 run render-post-merge"),
    ("post-merge-posted", "S8 gate tracker-draft G3"),
    ("drafted", "S8 gate await-publish-word G3"),
    ("publish-word", "S8 run tracker-publish"),
    ("published", "S8 run advance"),
    ("closing", "S9 run final-report"),
    ("closed", "S9 done accept"),
)


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rf.install_profile(tmp_path, monkeypatch)


def test_dry_run_of_ef_9754(tmp_path: Path, capsys) -> None:
    delivery = tmp_path / "EF-9754" / "delivery"
    seen: list[str] = []
    lines: list[str] = []
    steps = dict(rf.RUN_POINTS)
    for point, _ in WALK:
        steps[point](delivery)
        capsys.readouterr()
        assert sn.main(["EF-9754", "--delivery-dir", str(delivery)]) == 0
        decision = json.loads(capsys.readouterr().out)
        summary = " ".join(
            part
            for part in (
                decision["stage"],
                decision["kind"],
                decision["action"],
                decision.get("gate"),
            )
            if part
        )
        seen.append(summary)
        about = f" [{', '.join(decision['items'])}]" if decision.get("items") else ""
        target = f" -> {decision['advance_to']}" if decision.get("advance_to") else ""
        lines.append(f"{point:20} {summary}{target}{about}")
    with capsys.disabled():
        print("\n/techne-deliver EF-9754, dry run over fixture states:")
        print("\n".join(lines))
    assert seen == [expected for _, expected in WALK]
