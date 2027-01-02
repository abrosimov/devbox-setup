#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Check that a target runs the expected images, rolled out and healthy; write evidence.

  rollout_check.py --target T --repo REPO=SHA... [--tag WORKLOAD=TAG]... [--digest WORKLOAD=D]...
                   [--probes port-forward|ingress|none] [--probe-base-url URL]
                   [--restarts-baseline FILE] [--save-restarts FILE]
                   [--environment-id ID] [--out FRAGMENT]

The target (kubeconfig, context, namespace, helm release, workloads per repository) comes from
the delivery profile. The context is checked against the kubeconfig first, and every call is a
read: helm status, kubectl get, and probe GETs through kubectl port-forward (or the target's
public host with --probes ingress). The expected tag of each workload is derived from the commit
by the workload's tag_template (reading the forge through glab when it needs a pipeline);
--tag gives it directly.

Scenarios written, per workload: rollout-<name> (image tag and digest against the expected
ones, rollout finished, pods ready, restarts of the watched container since the baseline) and
probes-<name> (every httpGet probe of the container and the profile's extra probe paths answer
2xx); and helm-<release>. Each id ends in -<environment> (the --environment-id, else the
target's name), so the same check before and after merge are two scenarios of one evidence
file. The fragment goes to --out (or stdout) for evidence_merge.py.

Exit status: 0 when nothing failed, 1 when a scenario failed, 2 on a profile, context or forge
error, 4 when a scenario is blocked and none failed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Final, Literal, Protocol
from urllib.parse import urlsplit

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "verification-report", "mr-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_tags  # noqa: E402  # WHY: the sibling skills' directories join the path first
import render_report  # noqa: E402  # WHY: as above
from build_tags import Expectation, compare_tags  # noqa: E402  # WHY: as above
from evidence_merge import Fragment, ScenarioLine  # noqa: E402  # WHY: as above
from glab_runner import Glab, GlabError  # noqa: E402  # WHY: as above
from kube_models import HelmRelease, KubeWorkload, Pod, PodList  # noqa: E402  # WHY: as above
from kube_target import (  # noqa: E402  # WHY: as above
    ClusterTarget,
    ContextMismatchError,
    IngressProber,
    Kube,
    KubeError,
    LiveKube,
    PortForwardProber,
    check_read_only,
    load_cluster_target,
    split_image,
    verify_context,
)
from profile_load import ProfileError  # noqa: E402  # WHY: as above
from pydantic import TypeAdapter, ValidationError  # noqa: E402  # WHY: as above
from render_report import Deployment, Detail, Environment, NotChecked  # noqa: E402  # WHY: as above

__all__ = ["Expectation", "check_read_only", "render_report"]

FAILED_EXIT: Final[int] = 1
BLOCKED_EXIT: Final[int] = 4
Status = Literal["PASS", "WARN", "FAIL", "BLOCKED"]
RESTARTS: Final[TypeAdapter[dict[str, int]]] = TypeAdapter(dict[str, int])
NOT_ID: Final[re.Pattern[str]] = re.compile(r"[^a-z0-9-]+")


class Prober(Protocol):
    def get(self, pod: str, port: int, path: str) -> int: ...


@dataclass
class CheckResult:
    fragment: Fragment
    restarts: dict[str, int] = field(default_factory=dict)


def scenario_id(prefix: str, name: str) -> str:
    return f"{prefix}-{NOT_ID.sub('-', name.lower()).strip('-')}"


def _line(
    sid: str, title: str, criterion: str, status: Status, text: str, details: list[Detail]
) -> ScenarioLine:
    if status == "BLOCKED":
        return ScenarioLine(
            id=sid,
            title=title,
            criterion=criterion,
            status=status,
            reason=text,
            details=tuple(details),
        )
    return ScenarioLine(
        id=sid,
        title=title,
        criterion=criterion,
        status=status,
        observed=text,
        details=tuple(details),
    )


def helm_scenario(kube: Kube, cluster: ClusterTarget) -> ScenarioLine | None:
    release = cluster.target.release
    if release is None:
        return None
    sid = scenario_id("helm", release)
    title = f"Helm release {release}"
    criterion = f"Helm release `{release}` is deployed"
    try:
        raw = kube.helm(["status", release, "-n", cluster.target.namespace, "-o", "json"])
        status = HelmRelease.model_validate_json(raw)
    except KubeError as err:
        return _line(
            sid, title, criterion, "BLOCKED", f"Helm could not read the release: {err}", []
        )
    when = (status.info.last_deployed or "")[:16].replace("T", " ")
    text = (
        f"Release `{release}` was at revision `{status.version}` with status `{status.info.status}`"
        + (f", deployed at `{when} UTC`." if when else ".")
    )
    chart = status.chart.metadata
    body = (
        f"STATUS: {status.info.status}\nREVISION: {status.version}\n"
        f"CHART: {chart.name}-{chart.version}"
    )
    verdict: Status = "PASS" if status.info.status == "deployed" else "FAIL"
    return _line(sid, title, criterion, verdict, text, [Detail(title="helm status", body=body)])


@dataclass
class WorkloadReading:
    workload: KubeWorkload
    pods: list[Pod]


def read_workload(kube: Kube, cluster: ClusterTarget, expected: Expectation) -> WorkloadReading:
    namespace = cluster.target.namespace
    kind, name = expected.workload.kind, expected.workload.name
    workload = KubeWorkload.model_validate_json(
        kube.kubectl(["get", kind, name, "-n", namespace, "-o", "json"]),
    )
    selector = workload.spec.selector.as_argument()
    pods = PodList.model_validate_json(
        kube.kubectl(["get", "pods", "-n", namespace, "-l", selector, "-o", "json"]),
    )
    live = sorted((pod for pod in pods.items if not pod.terminating), key=lambda p: p.metadata.name)
    return WorkloadReading(workload, live)


def _image_part(expected: Expectation, observed: str | None) -> tuple[str, Status]:
    name = expected.workload.name
    seen = f"`{observed}`" if observed else "an untagged image"
    if expected.tag is None:
        if expected.build_status == "not-found":
            return (
                f"`{name}` ran {seen} (no build of `{expected.sha[:8]}` found, tag not compared)",
                "WARN",
            )
        return f"`{name}` ran {seen} (tag not compared)", "PASS"
    template = expected.workload.tag_template or "{sha}"
    verdict = compare_tags(template, expected.tag, observed or "")
    if verdict == "same":
        return f"`{name}` ran `{expected.tag}`", "PASS"
    if verdict == "newer":
        return f"`{name}` ran {seen}, newer than the expected `{expected.tag}`", "WARN"
    return f"`{name}` ran {seen} instead of `{expected.tag}`", "FAIL"


def _worst(*statuses: Status) -> Status:
    for status in ("FAIL", "BLOCKED", "WARN"):
        if status in statuses:
            return status
    return "PASS"


def rollout_scenario(
    expected: Expectation,
    reading: WorkloadReading,
    baseline: dict[str, int],
    restarts: dict[str, int],
) -> ScenarioLine:
    workload, pods = reading.workload, reading.pods
    container = expected.workload.container
    spec = workload.container(container)
    observed_tag, _ = split_image(spec.image) if spec else (None, None)
    image_text, image_status = _image_part(expected, observed_tag)
    complete, numbers = workload.rollout()
    ready = [pod for pod in pods if pod.ready]
    delta = 0
    lines: list[str] = []
    digests: set[str] = set()
    for pod in pods:
        status = pod.container_status(container)
        if status is None:
            continue
        key = f"{pod.metadata.name}/{container}"
        restarts[key] = status.restart_count
        delta += max(0, status.restart_count - baseline.get(key, 0))
        _, digest = split_image(status.image_id)
        if digest:
            digests.add(digest)
        last = status.last_state.terminated
        ended = f" last={last.reason} exit={last.exit_code}" if last else ""
        lines.append(
            f"{pod.metadata.name} ready={pod.ready} restarts={status.restart_count} "
            f"image={status.image} digest={digest or '-'}{ended}",
        )
    digest_ok = expected.digest is None or digests == {expected.digest}
    pods_ok = bool(pods) and len(ready) == len(pods)
    status = _worst(
        image_status,
        "PASS" if complete and pods_ok and digest_ok else "FAIL",
        "WARN" if delta else "PASS",
    )
    digest_text = "" if digest_ok else ", not the expected digest"
    rollout_text = "complete" if complete else f"incomplete ({numbers})"
    text = (
        f"{image_text}{digest_text}, on {len(ready)} of {len(pods)} ready pods; "
        f"rollout {rollout_text}, {delta} restarts."
    )
    details = [
        Detail(title=f"Rollout of {workload.metadata.name}", body=numbers),
        Detail(title=f"Pods of {workload.metadata.name}", body="\n".join(lines) or "no pods"),
    ]
    return _line(
        scenario_id("rollout", expected.workload.name),
        f"Rollout of {expected.workload.name}",
        f"`{expected.workload.name}` runs the image built from `{expected.sha[:8]}` with every pod "
        "ready and no restarts",
        status,
        text,
        details,
    )


def probe_criterion(name: str) -> str:
    return f"Health endpoints of `{name}` answer 2xx"


def probe_targets(expected: Expectation, workload: KubeWorkload) -> list[tuple[str, int]]:
    spec = workload.container(expected.workload.container)
    found = spec.http_probes() if spec else []
    port = expected.workload.probe_port or (found[0][1] if found else None)
    if port is not None:
        found += [(path, port) for path in expected.workload.probe_paths]
    ordered = list(dict.fromkeys(found))
    rank = {"/startup": 0, "/ready": 1, "/readiness": 1, "/live": 2, "/liveness": 2}
    return sorted(ordered, key=lambda item: rank.get(item[0], 3))


def probe_scenario(
    expected: Expectation, reading: WorkloadReading, prober: Prober
) -> ScenarioLine | NotChecked:
    name = expected.workload.name
    sid, title, criterion = (
        scenario_id("probes", name),
        f"Health endpoints of {name}",
        probe_criterion(name),
    )
    targets = probe_targets(expected, reading.workload)
    if not targets:
        return NotChecked(criterion=criterion, reason="the container declares no HTTP probes")
    pod = next((p.metadata.name for p in reading.pods if p.ready), None)
    if pod is None:
        return _line(sid, title, criterion, "BLOCKED", "No pod was ready to probe.", [])
    answers: list[str] = []
    statuses: list[Status] = []
    errors: list[str] = []
    for path, port in targets:
        try:
            code = prober.get(pod, port, path)
        except KubeError as err:
            errors.append(f"`{path}`: {err}")
            statuses.append("BLOCKED")
            continue
        answers.append(f"`{path}` answered `{code}`")
        statuses.append("PASS" if 200 <= code < 300 else "FAIL")
    status = _worst(*statuses)
    if status == "BLOCKED" and not answers:
        return _line(
            sid,
            title,
            criterion,
            status,
            f"The probes could not be reached: {'; '.join(errors)}",
            [],
        )
    text = f"On `{pod}`, " + ", ".join(answers)
    text += f"; not reached: {'; '.join(errors)}." if errors else "."
    return _line(sid, title, criterion, status, text, [])


def _host(cluster: ClusterTarget) -> str | None:
    app = cluster.target.hosts.get("app")
    if app is None:
        return None
    return urlsplit(app).netloc or app


def environment_for(
    cluster: ClusterTarget,
    expected: list[Expectation],
    refs: dict[str, str | None],
    today: date,
    environment_id: str | None = None,
) -> Environment:
    """The evidence environment: each repository's commit with the tag the target ran."""
    deployed = [
        Deployment(repo=repo, sha=sha, ref=refs.get(repo))
        for repo, sha in dict.fromkeys((item.repo, item.sha) for item in expected)
    ]
    return Environment(
        id=environment_id or cluster.name,
        target=cluster.name,
        host=_host(cluster),
        phase=cluster.target.phase,
        date=today,
        deployed=tuple(deployed),
    )


def check(
    kube: Kube,
    prober: Prober | None,
    cluster: ClusterTarget,
    expected: list[Expectation],
    *,
    today: date,
    baseline: dict[str, int] | None = None,
    environment_id: str | None = None,
) -> CheckResult:
    verify_context(kube, cluster)
    scenarios: list[ScenarioLine] = []
    not_checked: list[NotChecked] = []
    restarts: dict[str, int] = {}
    refs: dict[str, str | None] = {}
    helm = helm_scenario(kube, cluster)
    if helm is not None:
        scenarios.append(helm)
    for item in expected:
        name = item.workload.name
        try:
            reading = read_workload(kube, cluster, item)
        except KubeError as err:
            refs.setdefault(item.repo, item.tag)
            reason = f"The workload could not be read: {err}"
            scenarios.append(
                _line(
                    scenario_id("rollout", name),
                    f"Rollout of {name}",
                    f"`{name}` is rolled out",
                    "BLOCKED",
                    reason,
                    [],
                ),
            )
            if prober is not None:
                not_checked.append(
                    NotChecked(
                        criterion=probe_criterion(name), reason="the workload could not be read"
                    ),
                )
            continue
        spec = reading.workload.container(item.workload.container)
        observed_tag = split_image(spec.image)[0] if spec else None
        refs.setdefault(item.repo, observed_tag or item.tag)
        scenarios.append(rollout_scenario(item, reading, baseline or {}, restarts))
        if prober is None:
            not_checked.append(
                NotChecked(
                    criterion=probe_criterion(name), reason="probes were switched off for this run"
                )
            )
            continue
        probed = probe_scenario(item, reading, prober)
        if isinstance(probed, NotChecked):
            not_checked.append(probed)
        else:
            scenarios.append(probed)
    environment = environment_for(cluster, expected, refs, today, environment_id)
    return CheckResult(
        Fragment(
            environment=environment,
            scenarios=tuple(in_environment(line, environment.id) for line in scenarios),
            not_checked=tuple(not_checked),
        ),
        restarts,
    )


def in_environment(line: ScenarioLine, environment_id: str) -> ScenarioLine:
    """Suffix the id with the environment's, so the same check on two targets keeps both.

    Evidence ids are unique across environments, and evidence_merge replaces a scenario by id:
    without the suffix the post-merge rollout would replace the pre-merge one.
    """
    return line.model_copy(update={"id": scenario_id(line.id, environment_id)})


def parse_pairs(values: list[str] | None, flag: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for value in values or []:
        key, _, item = value.partition("=")
        if not key or not item:
            msg = f"{flag} wants WORKLOAD=VALUE, got {value!r}"
            raise ProfileError(msg)
        found[key] = item
    return found


def exit_status(fragment: Fragment) -> int:
    statuses = {s.status for s in fragment.scenarios}
    if "FAIL" in statuses:
        return FAILED_EXIT
    if "BLOCKED" in statuses:
        return BLOCKED_EXIT
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--target", required=True)
    parser.add_argument("--profile")
    parser.add_argument("--repo", action="append", required=True, metavar="REPO=SHA")
    parser.add_argument("--tag", action="append", metavar="WORKLOAD=TAG")
    parser.add_argument("--digest", action="append", metavar="WORKLOAD=sha256:...")
    parser.add_argument(
        "--probes", choices=("port-forward", "ingress", "none"), default="port-forward"
    )
    parser.add_argument("--probe-base-url")
    parser.add_argument("--restarts-baseline", type=Path)
    parser.add_argument("--save-restarts", type=Path)
    parser.add_argument("--environment-id")
    parser.add_argument("--out", type=Path)
    return parser


def _prober(args: argparse.Namespace, cluster: ClusterTarget) -> Prober | None:
    if args.probes == "none":
        return None
    if args.probes == "ingress":
        base = args.probe_base_url or cluster.target.hosts.get("app")
        if base is None:
            msg = "--probes ingress needs --probe-base-url or hosts.app in the target"
            raise ProfileError(msg)
        return IngressProber(base)
    return PortForwardProber(cluster, cluster.target.namespace)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        profile, cluster = load_cluster_target(args.target, args.profile)
        shas = build_tags.parse_repo_shas(args.repo)
        digests = parse_pairs(args.digest, "--digest")
        expected = [
            item.model_copy(update={"digest": digests.get(item.workload.name)})
            for item in build_tags.expectations(
                profile, args.target, shas, Glab(), parse_pairs(args.tag, "--tag")
            )
        ]
        baseline = (
            RESTARTS.validate_json(args.restarts_baseline.read_bytes())
            if args.restarts_baseline
            else {}
        )
        result = check(
            LiveKube(cluster),
            _prober(args, cluster),
            cluster,
            expected,
            today=datetime.now(UTC).date(),
            baseline=baseline,
            environment_id=args.environment_id,
        )
    except (ProfileError, ContextMismatchError, GlabError, ValidationError, OSError) as err:
        print(err, file=sys.stderr)
        return 2
    except KubeError as err:
        print(f"cannot read target {args.target}: {err}", file=sys.stderr)
        return 2
    payload = result.fragment.model_dump_json(indent=2, exclude_none=True)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    if args.save_restarts:
        args.save_restarts.write_text(
            json.dumps(result.restarts, indent=2) + "\n", encoding="utf-8"
        )
    for scenario in result.fragment.scenarios:
        print(
            f"{scenario.status:<8} {scenario.id}: {scenario.observed or scenario.reason}",
            file=sys.stderr,
        )
    return exit_status(result.fragment)


if __name__ == "__main__":
    raise SystemExit(main())
