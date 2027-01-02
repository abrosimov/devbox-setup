from __future__ import annotations

import json
from typing import TYPE_CHECKING

import gpu_probe as gp
import pytest
from fake_kube import FakeKube, install_profile, recorded

if TYPE_CHECKING:
    from pathlib import Path

NODES = "get nodes -o json"
PODS = "get pods -A --field-selector=status.phase!=Succeeded,status.phase!=Failed -o json"


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


def _kube(nodes: str | Exception | None = None) -> FakeKube:
    return FakeKube(
        kubectl={
            "config view -o json": recorded("config-view.json"),
            NODES: nodes if nodes is not None else recorded("nodes.json"),
            PODS: recorded("pods-all.json"),
        },
    )


def _probe(kube: FakeKube) -> gp.Capacity:
    _, cluster = gp.load_cluster_target("dev")
    return gp.probe(kube, cluster, ("nvidia.com/gpu", "amd.com/gpu"))


def test_free_is_allocatable_minus_requests_on_schedulable_ready_nodes() -> None:
    nvidia = _probe(_kube()).resources["nvidia.com/gpu"]
    assert (nvidia.allocatable, nvidia.requested, nvidia.free) == (8, 7, 1)
    assert nvidia.pending == 2
    assert nvidia.largest_free == 1


def test_cordoned_and_unready_nodes_offer_nothing() -> None:
    capacity = _probe(_kube())
    amd = capacity.resources["amd.com/gpu"]
    assert (amd.allocatable, amd.free) == (0, 0)
    excluded = {node.name: node.excluded for node in capacity.resources["nvidia.com/gpu"].nodes}
    assert excluded == {"gpu-a": None, "gpu-c": "not ready"}
    assert capacity.resources["amd.com/gpu"].nodes[0].excluded == "cordoned"


@pytest.mark.parametrize(("need", "verdict"), [(1, "satisfied"), (2, "short")])
def test_decision_needs_the_gpus_on_one_node(need: int, verdict: str) -> None:
    decision = gp.decide(_probe(_kube()), need, None)
    assert decision.satisfied is (verdict == "satisfied")


def test_decision_for_a_named_resource() -> None:
    assert not gp.decide(_probe(_kube()), 1, "amd.com/gpu").satisfied


def test_cli_writes_a_blocked_line_when_nothing_is_free(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gp, "LiveKube", lambda _cluster: _kube())
    line = tmp_path / "gpu.jsonl"
    code = gp.main(
        [
            "--target",
            "dev",
            "--need",
            "2",
            "--scenario-id",
            "gpu-deploy",
            "--title",
            "GPU deployment",
            "--criterion",
            "A GPU model deploys",
            "--line-out",
            str(line),
        ]
    )
    assert code == gp.BLOCKED_EXIT
    item = json.loads(line.read_text())
    assert item["status"] == "BLOCKED"
    assert item["id"] == "gpu-deploy"
    assert "`2`" in item["reason"]
    assert "pending" in item["reason"]


def test_cli_succeeds_and_writes_no_line_when_enough_is_free(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    monkeypatch.setattr(gp, "LiveKube", lambda _cluster: _kube())
    line = tmp_path / "gpu.jsonl"
    code = gp.main(
        [
            "--target",
            "dev",
            "--scenario-id",
            "gpu-deploy",
            "--title",
            "t",
            "--criterion",
            "c",
            "--line-out",
            str(line),
        ]
    )
    assert code == 0
    assert not line.exists()
    report = json.loads(capsys.readouterr().out)
    assert report["resources"]["nvidia.com/gpu"]["free"] == 1


def test_unreadable_cluster_is_blocked_not_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gp, "LiveKube", lambda _cluster: _kube(gp.KubeError("Unable to connect")))
    line = tmp_path / "gpu.jsonl"
    code = gp.main(
        [
            "--target",
            "dev",
            "--scenario-id",
            "g",
            "--title",
            "t",
            "--criterion",
            "c",
            "--line-out",
            str(line),
        ]
    )
    assert code == gp.BLOCKED_EXIT
    assert "Unable to connect" in json.loads(line.read_text())["reason"]


def test_a_target_without_gpus_is_refused(capsys) -> None:
    assert gp.main(["--target", "local"]) == 2
    assert "gpu" in capsys.readouterr().err


@pytest.mark.parametrize(("value", "count"), [("8", 8), ("0", 0), ("2k", 2000)])
def test_quantities(value: str, count: int) -> None:
    assert gp.quantity(value) == count


def test_a_blocked_decision_names_gpu_resources_the_profile_does_not_list() -> None:
    renamed = json.dumps(
        {
            "items": [
                {
                    "metadata": {"name": "gpu-t4"},
                    "spec": {},
                    "status": {
                        "allocatable": {"cpu": "8", "nvidia.com/t4": "1"},
                        "conditions": [{"type": "Ready", "status": "True"}],
                    },
                },
            ],
        }
    )
    capacity = _probe(_kube(renamed))
    assert capacity.unlisted == ("nvidia.com/t4",)
    decision = gp.decide(capacity, 1, None)
    assert not decision.satisfied
    assert "`nvidia.com/t4`" in decision.text
