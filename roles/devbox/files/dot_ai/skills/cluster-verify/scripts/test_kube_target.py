from __future__ import annotations

import json
from typing import TYPE_CHECKING

import kube_target as kt
import pytest
from fake_kube import FakeKube, install_profile, recorded

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


def test_cluster_target_pins_kubeconfig_and_context(tmp_path: Path) -> None:
    _, cluster = kt.load_cluster_target("dev")
    kubeconfig = str(tmp_path / "work" / "configurations" / "dev.yaml")
    assert cluster.kubectl_argv(["get", "pods"])[:5] == [
        "kubectl",
        "--kubeconfig",
        kubeconfig,
        "--context",
        "dev",
    ]
    assert cluster.helm_argv(["status", "shop"])[-4:] == [
        "--kubeconfig",
        kubeconfig,
        "--kube-context",
        "dev",
    ]


@pytest.mark.parametrize(
    "args",
    [
        ["get", "pods", "-o", "json"],
        ["describe", "pod", "x"],
        ["logs", "x", "--tail", "50"],
        ["port-forward", "pod/x", ":8081"],
        ["config", "view", "-o", "json"],
        ["auth", "can-i", "get", "pods"],
        ["version", "-o", "json"],
    ],
)
def test_read_only_kubectl_calls_are_allowed(args: list[str]) -> None:
    kt.check_read_only("kubectl", args)


@pytest.mark.parametrize(
    "args",
    [
        ["apply", "-f", "x.yaml"],
        ["delete", "pod", "x"],
        ["patch", "deployment", "x"],
        ["scale", "deployment", "x", "--replicas", "0"],
        ["rollout", "restart", "deployment/x"],
        ["exec", "x", "--", "sh"],
        ["config", "use-context", "prod"],
        ["-n", "x", "delete", "pod", "y"],
        [],
    ],
)
def test_writing_kubectl_calls_are_refused(args: list[str]) -> None:
    with pytest.raises(kt.ReadOnlyViolationError):
        kt.check_read_only("kubectl", args)


def test_helm_reads_pass_and_writes_are_refused() -> None:
    kt.check_read_only("helm", ["status", "shop", "-n", "shop", "-o", "json"])
    kt.check_read_only("helm", ["history", "shop"])
    for verb in ("upgrade", "install", "uninstall", "rollback"):
        with pytest.raises(kt.ReadOnlyViolationError):
            kt.check_read_only("helm", [verb, "shop"])


def test_context_check_returns_the_server() -> None:
    _, cluster = kt.load_cluster_target("dev")
    kube = FakeKube(kubectl={"config view -o json": recorded("config-view.json")})
    assert kt.verify_context(kube, cluster) == "https://dev-api.example.com"


def test_missing_context_is_refused_even_with_a_current_context() -> None:
    _, cluster = kt.load_cluster_target("local")
    kube = FakeKube(kubectl={"config view -o json": recorded("config-view.json")})
    with pytest.raises(kt.ContextMismatchError, match="kind-acme"):
        kt.verify_context(kube, cluster)


def test_server_mismatch_is_refused() -> None:
    _, cluster = kt.load_cluster_target("dev")
    view = json.loads(recorded("config-view.json"))
    view["clusters"][0]["cluster"]["server"] = "https://prod-api.example.com"
    kube = FakeKube(kubectl={"config view -o json": json.dumps(view)})
    with pytest.raises(kt.ContextMismatchError, match="prod-api"):
        kt.verify_context(kube, cluster)


def test_unknown_target_is_a_profile_error() -> None:
    with pytest.raises(kt.ProfileError, match="prod"):
        kt.load_cluster_target("prod")


@pytest.mark.parametrize(
    ("image", "expected"),
    [
        ("registry.example.com/shop/orders-api:dev-512", ("dev-512", None)),
        ("localhost:5001/orders-api:0123abcd", ("0123abcd", None)),
        ("registry.example.com/shop/orders-api", (None, None)),
        (
            "registry.example.com/shop/orders-api:dev-512@sha256:" + "a" * 64,
            ("dev-512", "sha256:" + "a" * 64),
        ),
        (
            "docker-pullable://registry.example.com/x@sha256:" + "b" * 64,
            (None, "sha256:" + "b" * 64),
        ),
    ],
)
def test_image_reference_parsing(image: str, expected: tuple[str | None, str | None]) -> None:
    assert kt.split_image(image) == expected


def test_a_failed_call_is_named_by_its_command(monkeypatch: pytest.MonkeyPatch) -> None:
    _, cluster = kt.load_cluster_target("dev")

    def failing(argv, **_kwargs):
        return kt.subprocess.CompletedProcess(argv, 1, "", "Error: cluster unreachable\n")

    monkeypatch.setattr(kt.subprocess, "run", failing)
    with pytest.raises(kt.KubeError, match=r"^helm status shop -n shop failed: Error: cluster"):
        kt.LiveKube(cluster).helm(["status", "shop", "-n", "shop"])
    with pytest.raises(kt.KubeError, match=r"^kubectl get pods -n shop failed"):
        kt.LiveKube(cluster).kubectl(["get", "pods", "-n", "shop"])


def test_forward_line_gives_the_local_port() -> None:
    assert kt.parse_forward_line("Forwarding from 127.0.0.1:52714 -> 8081\n") == 52714
    assert kt.parse_forward_line("Forwarding from [::1]:52714 -> 8081") is None
    assert kt.parse_forward_line("Handling connection for 52714") is None
