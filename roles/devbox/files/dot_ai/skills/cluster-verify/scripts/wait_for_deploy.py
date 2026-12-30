#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Wait until continuous delivery has rolled merged commits out to a target.

  wait_for_deploy.py --target T --repo REPO=SHA... [--tag WORKLOAD=TAG]...
                     [--timeout-minutes N] [--poll-seconds N] [--out FRAGMENT]

After an MR merges, the target's own delivery builds and deploys the merged commit; nothing
here deploys. Each poll reads the forge (glab) for the push pipeline of each commit on the
default branch, renders the expected tag from the workload's tag_template, and reads each
workload (kubectl get): the wait is over when every workload's container runs the expected tag
or a newer build of the same branch and its rollout has finished. The timeout and the poll
interval come from the target's cd_wait in the delivery profile (default 40 minutes, 60 s).

The fragment written to --out (for evidence_merge.py) holds the environment and one scenario,
cd-wait: PASS once deployed, BLOCKED on timeout or a failed pipeline, so the post-merge
verification is recorded as waiting for a retry rather than failed.

Exit status: 0 when deployed, 2 on a profile, context or forge error, 4 on timeout or a failed
pipeline.
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Final, Literal

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "verification-report", "mr-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_tags  # noqa: E402  # WHY: the sibling skills' directories join the path first
from build_tags import Expectation, compare_tags  # noqa: E402  # WHY: as above
from evidence_merge import Fragment, ScenarioLine  # noqa: E402  # WHY: as above
from glab_runner import Glab, GlabError, Runner  # noqa: E402  # WHY: as above
from kube_models import KubeWorkload  # noqa: E402  # WHY: as above
from kube_target import (  # noqa: E402  # WHY: as above
    ClusterTarget,
    ContextMismatchError,
    Kube,
    KubeError,
    LiveKube,
    load_cluster_target,
    split_image,
    verify_context,
)
from profile_load import CdWait, DeliveryProfile, ProfileError  # noqa: E402  # WHY: as above
from pydantic import ValidationError  # noqa: E402  # WHY: as above
from rollout_check import environment_for, parse_pairs  # noqa: E402  # WHY: as above

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = ["ContextMismatchError", "KubeError", "load_cluster_target"]

BLOCKED_EXIT: Final[int] = 4
FAILED_BUILDS: Final[frozenset[str]] = frozenset({"failed", "canceled", "skipped"})
Outcome = Literal["deployed", "timeout", "build-failed"]


@dataclass
class WaitResult:
    status: Outcome
    fragment: Fragment
    elapsed_s: float = 0.0
    observed: dict[str, str | None] = field(default_factory=dict)


def _observe(kube: Kube, cluster: ClusterTarget, item: Expectation) -> tuple[str | None, bool]:
    raw = kube.kubectl(
        [
            "get",
            item.workload.kind,
            item.workload.name,
            "-n",
            cluster.target.namespace,
            "-o",
            "json",
        ],
    )
    workload = KubeWorkload.model_validate_json(raw)
    container = workload.container(item.workload.container)
    tag = split_image(container.image)[0] if container else None
    complete, _ = workload.rollout()
    return tag, complete


def _arrived(item: Expectation, tag: str | None, *, complete: bool) -> bool:
    if item.tag is None or tag is None or not complete:
        return False
    template = item.workload.tag_template or "{sha}"
    return compare_tags(template, item.tag, tag) in {"same", "newer"}


def _minutes(seconds: float) -> str:
    minutes = round(seconds / 60)
    return "1 minute" if minutes == 1 else f"{minutes} minutes"


def _scenario(
    status: Outcome,
    expected: list[Expectation],
    observed: dict[str, str | None],
    elapsed: float,
    timeout_s: float,
    target: str,
) -> ScenarioLine:
    title = f"Deployment to {target}"
    criterion = f"The merged commits are deployed to {target} within {_minutes(timeout_s)}"
    if status == "deployed":
        ran = ", ".join(
            f"`{i.workload.name}` ran `{observed.get(i.workload.name)}`" for i in expected
        )
        text = f"{ran} {_minutes(elapsed)} after the wait started."
        return ScenarioLine(
            id="cd-wait", title=title, criterion=criterion, status="PASS", observed=text
        )
    if status == "build-failed":
        failed = next(i for i in expected if i.build_status in FAILED_BUILDS)
        reason = (
            f"The pipeline of `{failed.sha[:8]}` in `{failed.repo}` ended `{failed.build_status}`, "
            "so no image was built for it."
        )
    else:
        waiting = [
            f"`{i.workload.name}` still ran "
            f"`{observed.get(i.workload.name) or 'nothing readable'}`, "
            f"not `{i.tag or 'a known tag'}`"
            for i in expected
        ]
        reason = f"After {_minutes(elapsed)} {'; '.join(waiting)}; retry the check later."
    return ScenarioLine(
        id="cd-wait", title=title, criterion=criterion, status="BLOCKED", reason=reason
    )


def wait(
    kube: Kube,
    forge: Runner,
    profile: DeliveryProfile,
    cluster: ClusterTarget,
    shas: dict[str, str],
    *,
    timeout_s: float,
    poll_s: float,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    today: date | None = None,
    tags: dict[str, str] | None = None,
) -> WaitResult:
    verify_context(kube, cluster)
    start = clock()
    observed: dict[str, str | None] = {}
    expected: list[Expectation] = []
    while True:
        if not expected or any(i.build_status not in {None, "success"} for i in expected):
            expected = build_tags.expectations(profile, cluster.name, shas, forge, tags)
        elapsed = clock() - start
        outcome: Outcome | None = None
        if any(i.build_status in FAILED_BUILDS for i in expected):
            outcome = "build-failed"
        else:
            arrived = True
            for item in expected:
                try:
                    tag, complete = _observe(kube, cluster, item)
                except KubeError as err:
                    print(f"poll: {item.workload.name}: {err}", file=sys.stderr)
                    arrived = False
                    continue
                observed[item.workload.name] = tag
                arrived = _arrived(item, tag, complete=complete) and arrived
            if arrived:
                outcome = "deployed"
            elif elapsed >= timeout_s:
                outcome = "timeout"
        if outcome is not None:
            refs = {i.repo: observed.get(i.workload.name) or i.tag for i in expected}
            environment = environment_for(
                cluster, expected, refs, today or datetime.now(UTC).date()
            )
            scenario = _scenario(outcome, expected, observed, elapsed, timeout_s, cluster.name)
            return WaitResult(
                outcome, Fragment(environment=environment, scenarios=(scenario,)), elapsed, observed
            )
        state = ", ".join(
            f"{i.workload.name}={observed.get(i.workload.name)} want {i.tag}" for i in expected
        )
        print(f"poll at {_minutes(elapsed)}: {state}", file=sys.stderr)
        # Reached only while elapsed < timeout_s, so the sleep is never zero or negative.
        sleep(min(poll_s, timeout_s - elapsed))


def _check_templates(
    profile: DeliveryProfile, target: str, shas: dict[str, str], tags: dict[str, str]
) -> None:
    for repo in shas:
        for workload in profile.target(target).workloads.get(repo, ()):
            if workload.tag_template is None and workload.name not in tags:
                msg = (
                    f"cannot wait for {workload.name} on {target}: it has no tag_template in the "
                    "profile; pass --tag WORKLOAD=TAG"
                )
                raise ProfileError(msg)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--target", required=True)
    parser.add_argument("--profile")
    parser.add_argument("--repo", action="append", required=True, metavar="REPO=SHA")
    parser.add_argument("--tag", action="append", metavar="WORKLOAD=TAG")
    parser.add_argument("--timeout-minutes", type=int)
    parser.add_argument("--poll-seconds", type=int)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    try:
        profile, cluster = load_cluster_target(args.target, args.profile)
        shas = build_tags.parse_repo_shas(args.repo)
        tags = parse_pairs(args.tag, "--tag")
        _check_templates(profile, args.target, shas, tags)
        config = cluster.target.cd_wait or CdWait()
        result = wait(
            LiveKube(cluster),
            Glab(),
            profile,
            cluster,
            shas,
            timeout_s=(args.timeout_minutes or config.timeout_minutes) * 60,
            poll_s=args.poll_seconds or config.poll_seconds,
            tags=tags,
        )
    except (ProfileError, ContextMismatchError, GlabError, ValidationError) as err:
        print(err, file=sys.stderr)
        return 2
    payload = result.fragment.model_dump_json(indent=2, exclude_none=True)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    for scenario in result.fragment.scenarios:
        print(
            f"{scenario.status:<8} {scenario.id}: {scenario.observed or scenario.reason}",
            file=sys.stderr,
        )
    return 0 if result.status == "deployed" else BLOCKED_EXIT


if __name__ == "__main__":
    raise SystemExit(main())
