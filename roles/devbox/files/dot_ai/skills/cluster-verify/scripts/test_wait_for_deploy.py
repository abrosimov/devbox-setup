from __future__ import annotations

import json
from datetime import date
from typing import TYPE_CHECKING

import pytest
import wait_for_deploy as wd
from fake_kube import FakeForge, FakeKube, install_profile, recorded, recorded_gitlab, recorded_json

if TYPE_CHECKING:
    from pathlib import Path

SHA = "89abcdef0123456789abcdef0123456789abcdef"
DEPLOYMENT = "get deployment shop-orders-api -n shop -o json"
BY_SHA = f"api projects/acme%2Fplatform%2Forders-api/pipelines?sha={SHA}&ref=main&source=push"
TODAY = date(2026, 12, 2)


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


class Clock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def _deployment(tag: str, *, complete: bool = True) -> str:
    data = recorded_json("deployment.json")
    data["spec"]["template"]["spec"]["containers"][0]["image"] = (
        f"registry.example.com/acme/orders-api:{tag}"
    )
    if not complete:
        data["status"]["updatedReplicas"] = 1
    return json.dumps(data)


def _pipeline(status: str) -> str:
    data = json.loads(recorded_gitlab("pipelines-by-sha.json"))
    data[0]["status"] = status
    return json.dumps(data)


def _wait(
    kube: FakeKube, forge: FakeForge, clock: Clock, timeout_minutes: int = 40
) -> wd.WaitResult:
    profile, cluster = wd.load_cluster_target("dev")
    return wd.wait(
        kube,
        forge,
        profile,
        cluster,
        {"orders-api": SHA},
        timeout_s=timeout_minutes * 60,
        poll_s=60,
        clock=clock.time,
        sleep=clock.sleep,
        today=TODAY,
    )


def _kube(deployments: list[str | Exception]) -> FakeKube:
    return FakeKube(
        kubectl={"config view -o json": recorded("config-view.json"), DEPLOYMENT: deployments}
    )


def test_waits_until_the_expected_image_is_rolled_out() -> None:
    clock = Clock()
    kube = _kube(
        [_deployment("dev-511"), _deployment("dev-512", complete=False), _deployment("dev-512")]
    )
    forge = FakeForge({BY_SHA: [_pipeline("running"), _pipeline("success")]})
    result = _wait(kube, forge, clock)
    assert result.status == "deployed"
    assert clock.sleeps == [60, 60]
    scenario = result.fragment.scenarios[0]
    assert scenario.status == "PASS"
    assert "`dev-512`" in (scenario.observed or "")
    assert "2 minutes" in (scenario.observed or "")


def test_waits_for_the_pipeline_to_appear() -> None:
    clock = Clock()
    kube = _kube([_deployment("dev-512")])
    forge = FakeForge({BY_SHA: ["[]", _pipeline("running")]})
    result = _wait(kube, forge, clock)
    assert result.status == "deployed"
    assert clock.sleeps == [60]


def test_a_newer_build_counts_as_deployed() -> None:
    result = _wait(
        _kube([_deployment("dev-520")]), FakeForge({BY_SHA: _pipeline("success")}), Clock()
    )
    assert result.status == "deployed"
    assert result.fragment.environment is not None
    assert result.fragment.environment.deployed[0].ref == "dev-520"


def test_timeout_is_blocked_and_says_what_ran() -> None:
    clock = Clock()
    result = _wait(
        _kube([_deployment("dev-511")]), FakeForge({BY_SHA: _pipeline("success")}), clock, 5
    )
    assert result.status == "timeout"
    assert clock.now == 300
    scenario = result.fragment.scenarios[0]
    assert scenario.status == "BLOCKED"
    assert "`dev-511`" in (scenario.reason or "")
    assert "`dev-512`" in (scenario.reason or "")


def test_a_failed_pipeline_stops_the_wait_at_once() -> None:
    clock = Clock()
    result = _wait(_kube([_deployment("dev-511")]), FakeForge({BY_SHA: _pipeline("failed")}), clock)
    assert result.status == "build-failed"
    assert clock.sleeps == []
    assert "`failed`" in (result.fragment.scenarios[0].reason or "")


def test_a_transient_kube_error_keeps_polling() -> None:
    clock = Clock()
    kube = _kube([wd.KubeError("i/o timeout"), _deployment("dev-512")])
    result = _wait(kube, FakeForge({BY_SHA: _pipeline("success")}), clock)
    assert result.status == "deployed"


def test_the_context_is_checked_before_polling() -> None:
    view = recorded_json("config-view.json")
    view["clusters"][0]["cluster"]["server"] = "https://elsewhere.example.com"
    kube = FakeKube(kubectl={"config view -o json": json.dumps(view)})
    with pytest.raises(wd.ContextMismatchError):
        _wait(kube, FakeForge({}), Clock())


def test_a_workload_without_a_tag_template_cannot_be_waited_for(capsys) -> None:
    assert wd.main(["--target", "local", "--repo", f"orders-api={SHA}"]) == 2
    assert "tag_template" in capsys.readouterr().err


def test_timeout_comes_from_the_profile(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    seen: dict[str, float] = {}

    def fake_wait(*_args, timeout_s: float, poll_s: float, **_kwargs):
        seen.update(timeout=timeout_s, poll=poll_s)
        return wd.WaitResult("deployed", wd.Fragment())

    monkeypatch.setattr(wd, "wait", fake_wait)
    monkeypatch.setattr(wd, "LiveKube", lambda _cluster: None)
    out = tmp_path / "wait.json"
    assert wd.main(["--target", "dev", "--repo", f"orders-api={SHA}", "--out", str(out)]) == 0
    assert seen == {"timeout": 2400, "poll": 60}
    assert out.exists()
