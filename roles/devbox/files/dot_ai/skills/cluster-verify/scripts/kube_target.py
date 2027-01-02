"""How the cluster-verify scripts reach a cluster: read-only, pinned to the profile's target.

Every kubectl call carries the target's ``--kubeconfig`` and ``--context`` and every helm call
its ``--kubeconfig`` and ``--kube-context``, so the default context of the machine is never
used. Before anything else a script calls :func:`verify_context`: the context must exist in the
kubeconfig and, when the profile names one, point at the expected API server. Only reading verbs
run; anything else raises :class:`ReadOnlyViolationError` before a process starts.
"""

from __future__ import annotations

import contextlib
import os
import re
import selectors
import shlex
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal, Protocol

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "delivery-profile" / "scripts"))

from profile_load import (  # noqa: E402  # WHY: the sibling skill's directory joins the path first
    DeliveryProfile,
    ProfileError,
    Target,
    load_profile,
)
from pydantic import BaseModel, ConfigDict, Field, ValidationError  # noqa: E402  # WHY: as above

if TYPE_CHECKING:
    from collections.abc import Generator

__all__ = ["ProfileError"]

TIMEOUT_SECONDS: Final[int] = 90
REQUEST_TIMEOUT: Final[str] = "--request-timeout=30s"
FORWARD_WAIT_SECONDS: Final[float] = 20.0
HTTP_TIMEOUT_SECONDS: Final[float] = 10.0
KUBECTL_READS: Final[frozenset[str]] = frozenset(
    {"get", "describe", "logs", "port-forward", "version", "top", "api-resources"},
)
KUBECTL_SUBVERBS: Final[dict[str, frozenset[str]]] = {
    "config": frozenset({"view", "get-contexts"}),
    "auth": frozenset({"can-i", "whoami"}),
}
HELM_READS: Final[frozenset[str]] = frozenset({"status", "list", "history", "get", "version"})
FORWARD_LINE: Final[re.Pattern[str]] = re.compile(r"Forwarding from 127\.0\.0\.1:(\d+) -> \d+")
DIGEST: Final[re.Pattern[str]] = re.compile(r"sha256:[0-9a-f]{64}")


class KubeError(Exception):
    """kubectl or helm failed, timed out, is missing, or the cluster cannot be reached."""


class ContextMismatchError(KubeError):
    """The kubeconfig has no such context, or it points at another API server."""


class ReadOnlyViolationError(Exception):
    """A call would change the cluster; cluster-verify never sends one."""


class Kube(Protocol):
    def kubectl(self, args: list[str]) -> str: ...

    def helm(self, args: list[str]) -> str: ...


def check_read_only(tool: Literal["kubectl", "helm"], args: list[str]) -> None:
    """Refuse every call whose verb (the first argument) is not a reading one."""
    verb = args[0] if args else ""
    if tool == "helm":
        allowed = verb in HELM_READS
    elif verb in KUBECTL_SUBVERBS:
        allowed = len(args) > 1 and args[1] in KUBECTL_SUBVERBS[verb]
    else:
        allowed = verb in KUBECTL_READS
    if not allowed:
        msg = f"refused: {tool} {shlex.join(args)} is not a read-only call"
        raise ReadOnlyViolationError(msg)


@dataclass(frozen=True)
class ClusterTarget:
    name: str
    target: Target
    kubeconfig: Path

    def kubectl_argv(self, args: list[str]) -> list[str]:
        return [
            "kubectl",
            "--kubeconfig",
            str(self.kubeconfig),
            "--context",
            self.target.context,
            REQUEST_TIMEOUT,
            *args,
        ]

    def helm_argv(self, args: list[str]) -> list[str]:
        return [
            "helm",
            *args,
            "--kubeconfig",
            str(self.kubeconfig),
            "--kube-context",
            self.target.context,
        ]


def load_cluster_target(
    name: str,
    profile_name: str | None = None,
) -> tuple[DeliveryProfile, ClusterTarget]:
    profile = load_profile(profile_name)
    target = profile.target(name)
    return profile, ClusterTarget(name, target, profile.target_kubeconfig(name))


def _environment() -> dict[str, str]:
    # The explicit --kubeconfig wins anyway; dropping KUBECONFIG keeps a stray value out of
    # plugins that read it themselves.
    return {key: value for key, value in os.environ.items() if key != "KUBECONFIG"}


def _run(argv: list[str], label: str) -> str:
    """Run ``argv``; errors name the call by ``label``, without the pinned target flags."""
    try:
        result = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            check=False,
            timeout=TIMEOUT_SECONDS,
            env=_environment(),
        )
    except FileNotFoundError as err:
        msg = f"{argv[0]} is not installed"
        raise KubeError(msg) from err
    except subprocess.TimeoutExpired as err:
        msg = f"{label} timed out after {TIMEOUT_SECONDS} s"
        raise KubeError(msg) from err
    if result.returncode != 0:
        lines = result.stderr.strip().splitlines()
        msg = f"{label} failed: {lines[-1] if lines else 'no output'}"
        raise KubeError(msg)
    return result.stdout


class LiveKube:
    """Runs read-only kubectl and helm calls against one target."""

    def __init__(self, cluster: ClusterTarget) -> None:
        self.cluster = cluster

    def kubectl(self, args: list[str]) -> str:
        check_read_only("kubectl", args)
        return _run(self.cluster.kubectl_argv(args), f"kubectl {shlex.join(args)}")

    def helm(self, args: list[str]) -> str:
        check_read_only("helm", args)
        return _run(self.cluster.helm_argv(args), f"helm {shlex.join(args)}")


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, populate_by_name=True)


class _ContextRef(_Model):
    cluster: str = ""


class _NamedContext(_Model):
    name: str
    context: _ContextRef = _ContextRef()


class _ClusterRef(_Model):
    server: str = ""


class _NamedCluster(_Model):
    name: str
    cluster: _ClusterRef = _ClusterRef()


class _KubeconfigView(_Model):
    contexts: list[_NamedContext] = Field(default_factory=list)
    clusters: list[_NamedCluster] = Field(default_factory=list)


def verify_context(kube: Kube, cluster: ClusterTarget) -> str:
    """Return the API server of the target's context; refuse a missing or foreign one."""
    try:
        view = _KubeconfigView.model_validate_json(kube.kubectl(["config", "view", "-o", "json"]))
    except ValidationError as err:
        msg = f"{cluster.kubeconfig}: unreadable kubeconfig view: {err.error_count()} errors"
        raise ContextMismatchError(msg) from err
    wanted = cluster.target.context
    context = next((item for item in view.contexts if item.name == wanted), None)
    if context is None:
        known = ", ".join(item.name for item in view.contexts) or "none"
        msg = f"{cluster.kubeconfig} has no context {wanted!r} (has: {known}); not falling back"
        raise ContextMismatchError(msg)
    server = next(
        (item.cluster.server for item in view.clusters if item.name == context.context.cluster),
        "",
    )
    expected = cluster.target.api_server
    if expected is not None and server.rstrip("/") != expected.rstrip("/"):
        msg = f"context {wanted!r} points at {server or 'no server'}, the target expects {expected}"
        raise ContextMismatchError(msg)
    return server


def split_image(image: str) -> tuple[str | None, str | None]:
    """The tag and the digest of an image reference or a pod's imageID, either may be None."""
    found = DIGEST.search(image)
    digest = found.group(0) if found else None
    name = image.split("@", 1)[0]
    last = name.rsplit("/", 1)[-1]
    tag = last.rsplit(":", 1)[1] if ":" in last else None
    return tag, digest


def parse_forward_line(line: str) -> int | None:
    found = FORWARD_LINE.search(line)
    return int(found.group(1)) if found else None


@contextlib.contextmanager
def port_forward(
    cluster: ClusterTarget, namespace: str, pod: str, port: int
) -> Generator[int, None, None]:
    """Forward a free local port to ``pod:port`` for the duration of the block."""
    args = ["port-forward", "-n", namespace, f"pod/{pod}", f":{port}"]
    check_read_only("kubectl", args)
    argv = cluster.kubectl_argv(args)
    try:
        process = subprocess.Popen(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=_environment(),
        )
    except FileNotFoundError as err:
        msg = "kubectl is not installed"
        raise KubeError(msg) from err
    try:
        local = _wait_for_forward(process)
        yield local
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()


def _wait_for_forward(process: subprocess.Popen[str]) -> int:
    stdout = process.stdout
    if stdout is None:
        msg = "port-forward has no output stream"
        raise KubeError(msg)
    with selectors.DefaultSelector() as selector:
        selector.register(stdout, selectors.EVENT_READ)
        if selector.select(timeout=FORWARD_WAIT_SECONDS):
            line = stdout.readline()
            local = parse_forward_line(line)
            if local is not None:
                return local
    error = process.stderr.read() if process.poll() is not None and process.stderr else ""
    msg = f"port-forward did not start: {error.strip() or 'no forwarding line'}"
    raise KubeError(msg)


class PortForwardProber:
    """GETs a path on a pod through ``kubectl port-forward``; answers the HTTP status."""

    def __init__(self, cluster: ClusterTarget, namespace: str) -> None:
        self.cluster = cluster
        self.namespace = namespace

    def get(self, pod: str, port: int, path: str) -> int:
        with port_forward(self.cluster, self.namespace, pod, port) as local:
            return http_status(f"http://127.0.0.1:{local}{path}")


class IngressProber:
    """GETs a path under a public base URL; the pod and port only label the call."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def get(self, pod: str, port: int, path: str) -> int:  # noqa: ARG002  # WHY: the prober protocol passes them; a public URL needs neither
        return http_status(f"{self.base_url}{path}")


def http_status(url: str) -> int:
    if not url.startswith(("http://", "https://")):
        msg = f"refused: {url} is not an http or https URL"
        raise KubeError(msg)
    request = urllib.request.Request(url, method="GET")  # noqa: S310  # WHY: the scheme is checked above
    try:
        with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:  # noqa: S310  # WHY: as above
            return int(response.status)
    except urllib.error.HTTPError as err:
        return err.code
    except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
        msg = f"GET {url} failed: {err}"
        raise KubeError(msg) from err
