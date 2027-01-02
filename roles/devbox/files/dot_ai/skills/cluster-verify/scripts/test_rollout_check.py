from __future__ import annotations

import json
from datetime import date
from typing import TYPE_CHECKING

import evidence_merge as em
import pytest
import rollout_check as rc
from fake_kube import FakeKube, FakeProber, install_profile, recorded, recorded_json

if TYPE_CHECKING:
    from pathlib import Path

SHA = "89abcdef0123456789abcdef0123456789abcdef"
DEPLOYMENT = "get deployment shop-orders-api -n shop -o json"
PODS = "get pods -n shop -l app.service=shop-orders-api -o json"
HELM = "status shop -n shop -o json"
TODAY = date(2026, 12, 2)
POD_A = "shop-orders-api-6d9f7c5b8-abcde"


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


def _kube(
    deployment: dict | None = None, pods: dict | None = None, helm: str | None = None
) -> FakeKube:
    return FakeKube(
        kubectl={
            "config view -o json": recorded("config-view.json"),
            DEPLOYMENT: json.dumps(deployment) if deployment else recorded("deployment.json"),
            PODS: json.dumps(pods) if pods else recorded("pods.json"),
        },
        helm={HELM: helm or recorded("helm-status.json")},
    )


def _prober(**answers: int | Exception) -> FakeProber:
    base: dict[str, int | Exception] = {"/live": 200, "/ready": 200, "/startup": 200}
    return FakeProber(base | {f"/{k}": v for k, v in answers.items()})


def _run(kube: FakeKube, prober: FakeProber | None, tag: str | None = "dev-512", **kwargs):
    _, cluster = rc.load_cluster_target("dev")
    workload = cluster.target.workloads["orders-api"][0]
    expected = [rc.Expectation(repo="orders-api", sha=SHA, workload=workload, tag=tag)]
    return rc.check(kube, prober, cluster, expected, today=TODAY, **kwargs)


def _by_id(result) -> dict:
    return {s.id: s for s in result.fragment.scenarios}


def test_healthy_rollout_passes_every_scenario() -> None:
    prober = _prober()
    result = _run(_kube(), prober)
    scenarios = _by_id(result)
    assert {k: s.status for k, s in scenarios.items()} == {
        "helm-shop-dev": "PASS",
        "rollout-shop-orders-api-dev": "PASS",
        "probes-shop-orders-api-dev": "PASS",
    }
    assert "`dev-512`" in scenarios["rollout-shop-orders-api-dev"].observed
    assert "2 of 2" in scenarios["rollout-shop-orders-api-dev"].observed
    assert sorted(path for _, _, path in prober.calls) == ["/live", "/ready", "/startup"]
    assert {port for _, port, _ in prober.calls} == {8081}
    assert {pod for pod, _, _ in prober.calls} == {POD_A}


def test_environment_names_what_was_deployed() -> None:
    env = _run(_kube(), _prober()).fragment.environment
    assert env is not None
    assert env.id == "dev"
    assert env.host == "dev.example.com"
    assert env.phase == "post-merge"
    assert env.date == TODAY
    assert [(d.repo, d.sha, d.ref) for d in env.deployed] == [("orders-api", SHA, "dev-512")]


def test_every_kube_call_is_a_read_and_the_context_is_checked_first() -> None:
    kube = _kube()
    _run(kube, _prober())
    assert kube.calls[0] == ("kubectl", ["config", "view", "-o", "json"])
    for tool, args in kube.calls:
        rc.check_read_only(tool, args)


def test_an_older_image_fails() -> None:
    deployment = recorded_json("deployment.json")
    deployment["spec"]["template"]["spec"]["containers"][0]["image"] = (
        "registry.example.com/acme/orders-api:dev-511"
    )
    scenario = _by_id(_run(_kube(deployment=deployment), _prober()))["rollout-shop-orders-api-dev"]
    assert scenario.status == "FAIL"
    assert "`dev-511`" in scenario.observed
    assert "`dev-512`" in scenario.observed


def test_a_newer_image_warns() -> None:
    deployment = recorded_json("deployment.json")
    pods = recorded_json("pods.json")
    image = "registry.example.com/acme/orders-api:dev-513"
    deployment["spec"]["template"]["spec"]["containers"][0]["image"] = image
    for pod in pods["items"][:2]:
        pod["spec"]["containers"][0]["image"] = image
    result = _run(_kube(deployment=deployment, pods=pods), _prober())
    scenario = _by_id(result)["rollout-shop-orders-api-dev"]
    assert scenario.status == "WARN"
    assert "newer" in scenario.observed
    assert result.fragment.environment is not None
    assert result.fragment.environment.deployed[0].ref == "dev-513"


def test_an_incomplete_rollout_fails() -> None:
    deployment = recorded_json("deployment.json")
    deployment["status"]["updatedReplicas"] = 1
    deployment["status"]["availableReplicas"] = 1
    scenario = _by_id(_run(_kube(deployment=deployment), _prober()))["rollout-shop-orders-api-dev"]
    assert scenario.status == "FAIL"
    assert "rollout" in scenario.observed


def test_an_unready_pod_fails_and_is_not_probed() -> None:
    pods = recorded_json("pods.json")
    pods["items"][0]["status"]["conditions"][0]["status"] = "False"
    pods["items"][0]["status"]["containerStatuses"][0]["ready"] = False
    prober = _prober()
    scenarios = _by_id(_run(_kube(pods=pods), prober))
    assert scenarios["rollout-shop-orders-api-dev"].status == "FAIL"
    assert "1 of 2" in scenarios["rollout-shop-orders-api-dev"].observed
    assert {pod for pod, _, _ in prober.calls} == {"shop-orders-api-6d9f7c5b8-fghij"}


def test_restarts_of_the_watched_container_warn_with_the_reason() -> None:
    pods = recorded_json("pods.json")
    status = pods["items"][1]["status"]["containerStatuses"][0]
    status["restartCount"] = 2
    status["lastState"] = {"terminated": {"reason": "OOMKilled", "exitCode": 137}}
    scenario = _by_id(_run(_kube(pods=pods), _prober()))["rollout-shop-orders-api-dev"]
    assert scenario.status == "WARN"
    assert "2 restarts" in scenario.observed
    assert any("OOMKilled" in d.body for d in scenario.details)


def test_restart_baseline_counts_only_new_restarts() -> None:
    pods = recorded_json("pods.json")
    pods["items"][1]["status"]["containerStatuses"][0]["restartCount"] = 2
    baseline = {"shop-orders-api-6d9f7c5b8-fghij/orders-api": 2}
    result = _run(_kube(pods=pods), _prober(), baseline=baseline)
    assert _by_id(result)["rollout-shop-orders-api-dev"].status == "PASS"
    assert result.restarts["shop-orders-api-6d9f7c5b8-fghij/orders-api"] == 2


def test_a_failing_probe_fails_the_probe_scenario() -> None:
    scenario = _by_id(_run(_kube(), _prober(ready=503)))["probes-shop-orders-api-dev"]
    assert scenario.status == "FAIL"
    assert "`/ready`" in scenario.observed
    assert "`503`" in scenario.observed


def test_an_unreachable_probe_blocks_the_probe_scenario() -> None:
    error = rc.KubeError("port-forward did not start: forbidden")
    scenario = _by_id(_run(_kube(), _prober(live=error)))["probes-shop-orders-api-dev"]
    assert scenario.status == "BLOCKED"
    assert "forbidden" in scenario.reason


def test_probes_off_is_listed_as_not_checked() -> None:
    result = _run(_kube(), None)
    assert "probes-shop-orders-api-dev" not in _by_id(result)
    assert [item.criterion for item in result.fragment.not_checked] == [
        "Health endpoints of `shop-orders-api` answer 2xx",
    ]


def test_an_unreadable_workload_lists_its_probes_as_not_checked() -> None:
    kube = _kube()
    kube.kubectl_answers[DEPLOYMENT] = rc.KubeError("Unable to connect to the server")
    result = _run(kube, _prober())
    assert _by_id(result)["rollout-shop-orders-api-dev"].status == "BLOCKED"
    [item] = result.fragment.not_checked
    assert item.criterion == "Health endpoints of `shop-orders-api` answer 2xx"
    assert "could not be read" in item.reason


def test_a_failed_helm_release_fails() -> None:
    status = recorded_json("helm-status.json")
    status["info"]["status"] = "pending-upgrade"
    scenario = _by_id(_run(_kube(helm=json.dumps(status)), _prober()))["helm-shop-dev"]
    assert scenario.status == "FAIL"
    assert "`pending-upgrade`" in scenario.observed


def test_no_expected_tag_reports_the_running_one() -> None:
    scenario = _by_id(_run(_kube(), _prober(), tag=None))["rollout-shop-orders-api-dev"]
    assert scenario.status == "PASS"
    assert "not compared" in scenario.observed


def test_digest_expectation_is_compared_with_the_pods() -> None:
    _, cluster = rc.load_cluster_target("dev")
    workload = cluster.target.workloads["orders-api"][0]
    wrong = rc.Expectation(
        repo="orders-api",
        sha=SHA,
        workload=workload,
        tag="dev-512",
        digest="sha256:" + "9" * 64,
    )
    result = rc.check(_kube(), _prober(), cluster, [wrong], today=TODAY)
    scenario = _by_id(result)["rollout-shop-orders-api-dev"]
    assert scenario.status == "FAIL"
    assert "digest" in scenario.observed


def test_observed_text_fits_the_report_limit() -> None:
    pods = recorded_json("pods.json")
    pods["items"][0]["status"]["conditions"][0]["status"] = "False"
    deployment = recorded_json("deployment.json")
    deployment["status"]["updatedReplicas"] = 1
    deployment["spec"]["template"]["spec"]["containers"][0]["image"] = "x/orders-api:dev-1"
    result = _run(_kube(deployment=deployment, pods=pods), _prober())
    for scenario in result.fragment.scenarios:
        assert rc.render_report.sentence_count(scenario.observed or "") <= 2


def test_cluster_unreachable_writes_a_blocked_fragment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    kube = FakeKube(
        kubectl={
            "config view -o json": recorded("config-view.json"),
            DEPLOYMENT: rc.KubeError("Unable to connect to the server"),
        },
        helm={HELM: rc.KubeError("cluster unreachable")},
    )
    monkeypatch.setattr(rc, "LiveKube", lambda _cluster: kube)
    out = tmp_path / "fragment.json"
    code = rc.main(
        [
            "--target",
            "dev",
            "--repo",
            f"orders-api={SHA}",
            "--tag",
            "shop-orders-api=dev-512",
            "--probes",
            "none",
            "--out",
            str(out),
        ]
    )
    assert code == rc.BLOCKED_EXIT
    fragment = json.loads(out.read_text())
    assert {s["status"] for s in fragment["scenarios"]} == {"BLOCKED"}
    assert any("Unable to connect" in s["reason"] for s in fragment["scenarios"])


def test_context_mismatch_stops_before_any_other_call(
    monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    view = recorded_json("config-view.json")
    view["contexts"] = [c for c in view["contexts"] if c["name"] != "dev"]
    kube = FakeKube(kubectl={"config view -o json": json.dumps(view)})
    monkeypatch.setattr(rc, "LiveKube", lambda _cluster: kube)
    code = rc.main(
        ["--target", "dev", "--repo", f"orders-api={SHA}", "--tag", "shop-orders-api=dev-512"]
    )
    assert code == 2
    assert len(kube.calls) == 1
    assert "no context 'dev'" in capsys.readouterr().err


def test_cli_writes_a_fragment_the_merge_accepts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rc, "LiveKube", lambda _cluster: _kube())
    monkeypatch.setattr(rc, "PortForwardProber", lambda _c, _ns: _prober())
    out = tmp_path / "fragment.json"
    code = rc.main(
        [
            "--target",
            "dev",
            "--repo",
            f"orders-api={SHA}",
            "--tag",
            "shop-orders-api=dev-512",
            "--out",
            str(out),
        ]
    )
    assert code == 0
    evidence = tmp_path / "evidence.json"
    assert em.main(["add", str(evidence), "--fragment", str(out), "--ticket", "SHOP-42"]) == 0


def test_scenario_ids_carry_the_environment() -> None:
    result = _run(_kube(), _prober(), environment_id="dev")
    assert set(_by_id(result)) == {
        "helm-shop-dev",
        "rollout-shop-orders-api-dev",
        "probes-shop-orders-api-dev",
    }


def test_rollouts_before_and_after_merge_both_survive_the_merge(tmp_path: Path) -> None:
    evidence = tmp_path / "evidence.json"
    for environment in ("local", "dev"):
        result = _run(_kube(), _prober(), environment_id=environment)
        fragment = tmp_path / f"rollout-{environment}.json"
        fragment.write_text(result.fragment.model_dump_json(exclude_none=True), "utf-8")
        argv = ["add", str(evidence), "--fragment", str(fragment), "--ticket", "SHOP-42"]
        assert em.main(argv) == 0
    loaded = em.render_report.load_evidence(evidence)
    rollouts = [(s.id, s.environment) for s in loaded.scenarios if s.id.startswith("rollout-")]
    assert rollouts == [
        ("rollout-shop-orders-api-local", "local"),
        ("rollout-shop-orders-api-dev", "dev"),
    ]
    rendered = em.render_report.render_mr(loaded).text
    assert rendered.count("**Rollout of shop-orders-api**") == 2
