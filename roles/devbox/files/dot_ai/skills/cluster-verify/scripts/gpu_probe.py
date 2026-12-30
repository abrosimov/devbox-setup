#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""How many GPUs a target has free right now, before a GPU scenario runs there.

  gpu_probe.py --target T [--need N] [--resource NAME]
               [--scenario-id ID --title T --criterion C --line-out FILE]

Free means allocatable minus requested, per node, counting only nodes that are Ready and not
cordoned; requests are those of every pod not yet finished (a pod's request is the larger of its
containers' sum and its largest init container, as the scheduler counts it, and a missing request
of an extended resource is its limit). Pods waiting without a node are reported as pending
demand. The resources come from the target's gpu_probe in the delivery profile (default
nvidia.com/gpu and amd.com/gpu); a scenario needs N GPUs of one resource on one node.

The capacity is printed as JSON. When not enough is free, or the cluster cannot be read, and
--scenario-id is given, a BLOCKED scenario line is written to --line-out (or stdout) for
evidence_merge.py: the scenario is recorded for a retry, not failed. Reads only.

Exit status: 0 when enough is free, 2 on a profile or context error or a target without GPUs,
4 when not enough is free or the capacity could not be read.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Final

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "verification-report"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from evidence_merge import ScenarioLine  # noqa: E402  # WHY: the sibling skills' directories join the path first
from kube_models import Container, PodList  # noqa: E402  # WHY: as above
from kube_target import (  # noqa: E402  # WHY: as above
    ClusterTarget,
    ContextMismatchError,
    Kube,
    KubeError,
    LiveKube,
    load_cluster_target,
    verify_context,
)
from profile_load import GpuProbe, ProfileError  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, Field, ValidationError  # noqa: E402  # WHY: as above

__all__ = ["load_cluster_target"]

BLOCKED_EXIT: Final[int] = 4
PENDING_FIELD: Final[str] = "--field-selector=status.phase!=Succeeded,status.phase!=Failed"
SUFFIXES: Final[dict[str, int]] = {"": 1, "k": 1000, "M": 1000**2, "G": 1000**3}
QUANTITY: Final[re.Pattern[str]] = re.compile(r"^(\d+)([kMG]?)$")
GPU_VENDOR_PREFIXES: Final[tuple[str, ...]] = ("nvidia.com/", "amd.com/")


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, populate_by_name=True)


class _Taint(_Model):
    key: str = ""
    effect: str = ""


class _NodeSpec(_Model):
    unschedulable: bool = False
    taints: tuple[_Taint, ...] = ()


class _NodeCondition(_Model):
    type: str
    status: str


class _NodeStatus(_Model):
    allocatable: dict[str, str] = Field(default_factory=dict)
    conditions: tuple[_NodeCondition, ...] = ()


class _NodeMeta(_Model):
    name: str


class _Node(_Model):
    metadata: _NodeMeta
    spec: _NodeSpec = _NodeSpec()
    status: _NodeStatus = _NodeStatus()


class _NodeList(_Model):
    items: tuple[_Node, ...] = ()


class NodeCapacity(_Model):
    name: str
    allocatable: int
    requested: int
    free: int
    # Why the node offers nothing: "cordoned" or "not ready"; None when it is usable.
    excluded: str | None = None


class ResourceCapacity(_Model):
    allocatable: int = 0
    requested: int = 0
    free: int = 0
    pending: int = 0
    largest_free: int = 0
    nodes: tuple[NodeCapacity, ...] = ()


class Capacity(_Model):
    target: str
    resources: dict[str, ResourceCapacity]
    # GPU-vendor resources the nodes offer but the probe was not told to count: a device
    # plugin that renames GPUs by model (nvidia.com/t4) leaves nvidia.com/gpu at zero.
    unlisted: tuple[str, ...] = ()


class Decision(_Model):
    satisfied: bool
    text: str


def quantity(value: str) -> int:
    found = QUANTITY.match(value.strip())
    if not found:
        msg = f"not a whole-device quantity: {value!r}"
        raise ValueError(msg)
    return int(found.group(1)) * SUFFIXES[found.group(2)]


def _container_request(container: Container, resource: str) -> int:
    resources = container.resources
    value = resources.requests.get(resource) or resources.limits.get(resource)
    return quantity(value) if value else 0


def pod_request(
    containers: tuple[Container, ...], init: tuple[Container, ...], resource: str
) -> int:
    running = sum(_container_request(c, resource) for c in containers)
    starting = max((_container_request(c, resource) for c in init), default=0)
    return max(running, starting)


def _excluded(node: _Node) -> str | None:
    if node.spec.unschedulable:
        return "cordoned"
    ready = any(c.type == "Ready" and c.status == "True" for c in node.status.conditions)
    return None if ready else "not ready"


def probe(kube: Kube, cluster: ClusterTarget, resources: tuple[str, ...]) -> Capacity:
    verify_context(kube, cluster)
    nodes = _NodeList.model_validate_json(kube.kubectl(["get", "nodes", "-o", "json"]))
    pods = PodList.model_validate_json(
        kube.kubectl(["get", "pods", "-A", PENDING_FIELD, "-o", "json"])
    )
    found: dict[str, ResourceCapacity] = {}
    for resource in resources:
        requested: dict[str, int] = {}
        pending = 0
        for pod in pods.items:
            amount = pod_request(pod.spec.containers, pod.spec.init_containers, resource)
            if pod.spec.node_name is None:
                pending += amount
            else:
                requested[pod.spec.node_name] = requested.get(pod.spec.node_name, 0) + amount
        rows: list[NodeCapacity] = []
        for node in nodes.items:
            allocatable = quantity(node.status.allocatable.get(resource, "0"))
            if allocatable == 0:
                continue
            used = requested.get(node.metadata.name, 0)
            excluded = _excluded(node)
            free = 0 if excluded else max(0, allocatable - used)
            rows.append(
                NodeCapacity(
                    name=node.metadata.name,
                    allocatable=allocatable,
                    requested=used,
                    free=free,
                    excluded=excluded,
                )
            )
        usable = [row for row in rows if row.excluded is None]
        found[resource] = ResourceCapacity(
            allocatable=sum(row.allocatable for row in usable),
            requested=sum(row.requested for row in usable),
            free=sum(row.free for row in usable),
            pending=pending,
            largest_free=max((row.free for row in usable), default=0),
            nodes=tuple(rows),
        )
    offered = {
        name
        for node in nodes.items
        for name, value in node.status.allocatable.items()
        if name.startswith(GPU_VENDOR_PREFIXES) and quantity(value) > 0
    }
    unlisted = tuple(sorted(offered - set(resources)))
    return Capacity(target=cluster.name, resources=found, unlisted=unlisted)


def decide(capacity: Capacity, need: int, resource: str | None) -> Decision:
    names = [resource] if resource else list(capacity.resources)
    for name in names:
        item = capacity.resources.get(name)
        if item is not None and item.largest_free >= need:
            return Decision(
                satisfied=True, text=f"`{name}` has `{item.largest_free}` free on one node"
            )
    parts = []
    for name in names:
        item = capacity.resources.get(name, ResourceCapacity())
        parts.append(
            f"`{name}` had `{item.free}` free of `{item.allocatable}` "
            f"(at most `{item.largest_free}` "
            f"on one node, `{item.pending}` pending)",
        )
    text = (
        f"No node of {capacity.target} had `{need}` GPUs free: {'; '.join(parts)}; "
        "retry when capacity frees up."
    )
    if capacity.unlisted and resource is None:
        offered = ", ".join(f"`{name}`" for name in capacity.unlisted)
        text += f" The nodes also offer {offered}, which gpu_probe.resources does not list."
    return Decision(satisfied=False, text=text)


def _blocked_line(args: argparse.Namespace, reason: str) -> None:
    if args.scenario_id is None:
        return
    line = ScenarioLine(
        id=args.scenario_id,
        title=args.title or args.scenario_id,
        criterion=args.criterion or "GPU scenario",
        status="BLOCKED",
        reason=reason,
    )
    payload = line.model_dump_json(exclude_none=True)
    if args.line_out:
        args.line_out.parent.mkdir(parents=True, exist_ok=True)
        with args.line_out.open("a", encoding="utf-8") as stream:
            stream.write(payload + "\n")
    else:
        print(payload)


def _gpu_target(name: str, profile: str | None) -> ClusterTarget:
    _, cluster = load_cluster_target(name, profile)
    if not {"gpu", "gpu-maybe"} & set(cluster.target.capabilities):
        msg = f"target {name!r} has no gpu or gpu-maybe capability"
        raise ProfileError(msg)
    return cluster


def _positive(value: str) -> int:
    number = int(value)
    if number < 1:
        msg = f"must be at least 1, got {number}"
        raise argparse.ArgumentTypeError(msg)
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--target", required=True)
    parser.add_argument("--profile")
    parser.add_argument("--need", type=_positive, default=1, help="GPUs the scenario needs")
    parser.add_argument("--resource")
    parser.add_argument("--scenario-id")
    parser.add_argument("--title")
    parser.add_argument("--criterion")
    parser.add_argument("--line-out", type=Path)
    args = parser.parse_args(argv)
    try:
        cluster = _gpu_target(args.target, args.profile)
        resources = (cluster.target.gpu_probe or GpuProbe()).resources
        capacity = probe(LiveKube(cluster), cluster, resources)
    except (ProfileError, ContextMismatchError) as err:
        print(err, file=sys.stderr)
        return 2
    except (KubeError, ValidationError, ValueError) as err:
        reason = f"The GPU capacity of {args.target} could not be read: {err}"
        print(reason, file=sys.stderr)
        _blocked_line(args, reason)
        return BLOCKED_EXIT
    print(capacity.model_dump_json(indent=2))
    decision = decide(capacity, args.need, args.resource)
    print(decision.text, file=sys.stderr)
    if decision.satisfied:
        return 0
    _blocked_line(args, decision.text)
    return BLOCKED_EXIT


if __name__ == "__main__":
    raise SystemExit(main())
