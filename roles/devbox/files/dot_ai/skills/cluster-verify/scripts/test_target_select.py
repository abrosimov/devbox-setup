from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
import target_select as ts
from fake_kube import install_profile

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


def _plan(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "scenarios.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def _select(tmp_path: Path, text: str) -> list[ts.Placement]:
    plan = ts.load_plan(_plan(tmp_path, text))
    return ts.select(ts.load_profile(), plan)


def test_no_needs_run_before_merge_on_local(tmp_path: Path) -> None:
    placed = _select(tmp_path, "scenarios:\n  - id: anonymous\n")
    assert [(p.id, p.target, p.phase, p.gpu_probe) for p in placed] == [
        ("anonymous", "local", "pre-merge", False),
    ]


@pytest.mark.parametrize("need", ["real-idp", "multi-node", "data"])
def test_needs_local_lacks_go_to_dev_after_merge(tmp_path: Path, need: str) -> None:
    placed = _select(tmp_path, f"scenarios:\n  - id: s\n    needs: [{need}]\n")
    assert (placed[0].target, placed[0].phase) == ("dev", "post-merge")


def test_gpu_on_a_gpu_maybe_target_needs_a_probe(tmp_path: Path) -> None:
    placed = _select(tmp_path, "scenarios:\n  - id: g\n    needs: [gpu]\n    gpus: 2\n")
    assert (placed[0].target, placed[0].gpu_probe, placed[0].gpus) == ("dev", True, 2)


def test_a_phase_pin_is_respected(tmp_path: Path) -> None:
    placed = _select(tmp_path, "scenarios:\n  - id: s\n    phase: post-merge\n")
    assert placed[0].target == "dev"


def test_unmet_needs_are_reported(tmp_path: Path) -> None:
    placed = _select(tmp_path, "scenarios:\n  - id: s\n    needs: [data]\n    phase: pre-merge\n")
    assert placed[0].target is None
    assert placed[0].unmet == ("no pre-merge target offers data",)


def test_unknown_need_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ts.PlanError, match="needs"):
        ts.load_plan(_plan(tmp_path, "scenarios:\n  - id: s\n    needs: [quantum]\n"))


def test_cli_prints_json_and_exits_3_on_unmet(tmp_path: Path, capsys) -> None:
    plan = _plan(
        tmp_path, "scenarios:\n  - id: a\n  - id: b\n    needs: [data]\n    phase: pre-merge\n"
    )
    assert ts.main([str(plan)]) == 3
    rows = json.loads(capsys.readouterr().out)
    assert [row["target"] for row in rows] == ["local", None]


PLAN_WITH_TEST_PLAN = """\
repos: [orders-api, web-ui]
scenarios:
  - id: anonymous-refused
    title: Anonymous call is refused
    criterion: An anonymous call to the orders API answers 401.
    method: api-tool
    evidence: shop-7-local.jsonl
  - id: order-list-page
    criterion: The order list shows the new column.
    method: browser
"""


def test_the_ticket_test_plan_fields_are_kept(tmp_path: Path) -> None:
    plan = ts.load_plan(_plan(tmp_path, PLAN_WITH_TEST_PLAN))
    assert plan.repos == ("orders-api", "web-ui")
    first, second = plan.scenarios
    assert (first.method, first.evidence) == ("api-tool", "shop-7-local.jsonl")
    assert first.criterion == "An anonymous call to the orders API answers 401."
    assert (second.method, second.evidence) == ("browser", None)


def test_an_unknown_method_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ts.PlanError, match="method"):
        ts.load_plan(_plan(tmp_path, "scenarios:\n  - id: s\n    method: telepathy\n"))
