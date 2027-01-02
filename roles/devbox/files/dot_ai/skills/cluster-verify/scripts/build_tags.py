#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Which image tag a commit is deployed as on a target, and which commit a deployed tag is.

  tag --target T --repo REPO=SHA...   print the expected tag of each workload, one per line
  sha --target T --repo REPO --tag TAG
                                      print the commit a deployed tag was built from

A workload's ``tag_template`` in the delivery profile says how its images are tagged:
``{sha}`` and ``{short_sha}`` come from the commit itself; ``{pipeline_iid}`` and
``{pipeline_id}`` come from the push pipeline of the commit on the repository's default branch,
read through glab (reads only). A workload without a template has no expected tag.

Exit status: 0 on success, 2 on a profile or glab error, 4 when no pipeline or commit is found.
"""

from __future__ import annotations

import argparse
import re
import string
import sys
from pathlib import Path
from typing import Final, Literal

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
for _sibling in ("delivery-profile", "mr-delivery"):
    sys.path.insert(0, str(SKILLS / _sibling / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from glab_runner import Glab, GlabError, Runner, project  # noqa: E402  # WHY: the sibling skills' directories join the path first
from kube_target import ClusterTarget, load_cluster_target  # noqa: E402  # WHY: as above
from profile_load import DeliveryProfile, ProfileError, Workload  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError  # noqa: E402  # WHY: as above

__all__ = ["GlabError", "ProfileError"]

PIPELINE_FIELDS: Final[frozenset[str]] = frozenset({"pipeline_iid", "pipeline_id"})
NUMBER_FIELDS: Final[frozenset[str]] = PIPELINE_FIELDS
SHORT_SHA: Final[int] = 8
REVERSE_PAGES: Final[int] = 5
NOT_FOUND_EXIT: Final[int] = 4
Comparison = Literal["same", "newer", "older", "other"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)


class Build(_Model):
    sha: str
    pipeline_id: int | None = None
    pipeline_iid: int | None = None
    status: str | None = None


class _Pipeline(_Model):
    id: int
    iid: int
    sha: str
    status: str


class _Commit(_Model):
    id: str


PIPELINES: Final[TypeAdapter[list[_Pipeline]]] = TypeAdapter(list[_Pipeline])


class Expectation(_Model):
    """What a workload on the target should run once a repository's commit is deployed."""

    repo: str
    sha: str
    workload: Workload
    tag: str | None
    # A digest the pods' image must have, when one is known (sha256:...).
    digest: str | None = None
    # The pipeline's status when the tag needs one; "not-found" before it exists.
    build_status: str | None = None


def load_target(name: str) -> tuple[DeliveryProfile, ClusterTarget]:
    return load_cluster_target(name)


def _fields(template: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(template) if name}


def needs_pipeline(template: str) -> bool:
    return bool(_fields(template) & PIPELINE_FIELDS)


def render_tag(template: str, build: Build) -> str:
    return template.format(
        sha=build.sha,
        short_sha=build.sha[:SHORT_SHA],
        pipeline_id=build.pipeline_id,
        pipeline_iid=build.pipeline_iid,
    )


def find_build(runner: Runner, forge_path: str, sha: str, ref: str) -> Build | None:
    """The newest push pipeline of ``sha`` on ``ref``, or None when there is none yet."""
    query = f"{project(forge_path)}/pipelines?sha={sha}&ref={ref}&source=push"
    pipelines = PIPELINES.validate_json(runner.read(["api", query]))
    if not pipelines:
        return None
    newest = max(pipelines, key=lambda item: item.id)
    return Build(sha=sha, pipeline_id=newest.id, pipeline_iid=newest.iid, status=newest.status)


def expectations(
    profile: DeliveryProfile,
    target_name: str,
    shas: dict[str, str],
    runner: Runner,
    tags: dict[str, str] | None = None,
) -> list[Expectation]:
    """What each workload of the repositories should run; ``tags`` overrides by workload name."""
    target = profile.target(target_name)
    given = tags or {}
    found: list[Expectation] = []
    for repo, sha in shas.items():
        workloads = target.workloads.get(repo)
        if not workloads:
            msg = f"target {target_name!r} lists no workloads for repo {repo!r}"
            raise ProfileError(msg)
        config = profile.repo(repo)
        build: Build | None = Build(sha=sha)
        status: str | None = None
        if any(
            w.name not in given and w.tag_template and needs_pipeline(w.tag_template)
            for w in workloads
        ):
            build = find_build(runner, config.forge_path, sha, config.default_branch)
            status = build.status if build else "not-found"
        for workload in workloads:
            template = workload.tag_template
            tag = given.get(workload.name) or (
                render_tag(template, build) if template and build else None
            )
            found.append(
                Expectation(
                    repo=repo,
                    sha=sha,
                    workload=workload,
                    tag=tag,
                    build_status=None if workload.name in given else status,
                ),
            )
    return found


def _pattern(template: str) -> re.Pattern[str]:
    parts: list[str] = []
    for literal, name, _, _ in string.Formatter().parse(template):
        parts.append(re.escape(literal))
        if name in NUMBER_FIELDS:
            parts.append(rf"(?P<{name}>\d+)")
        elif name == "short_sha":
            parts.append(rf"(?P<short_sha>[0-9a-f]{{{SHORT_SHA}}})")
        elif name == "sha":
            parts.append(r"(?P<sha>[0-9a-f]{40})")
    return re.compile("^" + "".join(parts) + "$")


def compare_tags(template: str, expected: str, observed: str) -> Comparison:
    """``newer`` only for pipeline-numbered tags.

    A later push pipeline on the default branch builds a descendant of the commit, so its image
    contains the change.
    """
    if expected == observed:
        return "same"
    pattern = _pattern(template)
    want, seen = pattern.match(expected), pattern.match(observed)
    if not want or not seen:
        return "other"
    numbers = [name for name in pattern.groupindex if name in NUMBER_FIELDS]
    if not numbers:
        return "other"
    name = numbers[0]
    return "newer" if int(seen.group(name)) > int(want.group(name)) else "older"


def sha_for_tag(runner: Runner, forge_path: str, ref: str, template: str, tag: str) -> str | None:
    match = _pattern(template).match(tag)
    if not match:
        return None
    values = match.groupdict()
    if "sha" in values:
        return values["sha"]
    if "short_sha" in values:
        reply = runner.read(
            ["api", f"{project(forge_path)}/repository/commits/{values['short_sha']}"]
        )
        return _Commit.model_validate_json(reply).id
    if "pipeline_iid" in values:
        wanted = int(values["pipeline_iid"])
        for page in range(1, REVERSE_PAGES + 1):
            query = (
                f"{project(forge_path)}/pipelines?ref={ref}&source=push&per_page=100&page={page}"
            )
            pipelines = PIPELINES.validate_json(runner.read(["api", query]))
            hit = next((item.sha for item in pipelines if item.iid == wanted), None)
            if hit or not pipelines or min(item.iid for item in pipelines) < wanted:
                return hit
    return None


def parse_repo_shas(pairs: list[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    for pair in pairs:
        repo, _, sha = pair.partition("=")
        if not repo or not re.fullmatch(r"[0-9a-f]{7,40}", sha):
            msg = f"--repo wants REPO=SHA with a hexadecimal SHA, got {pair!r}"
            raise ProfileError(msg)
        found[repo] = sha
    return found


def _reverse(
    profile: DeliveryProfile,
    target: str,
    repo: str,
    tag: str,
    runner: Runner,
) -> str | None:
    workloads = profile.target(target).workloads.get(repo, ())
    template = next((w.tag_template for w in workloads if w.tag_template), None)
    if template is None:
        msg = f"target {target!r} has no tag_template for repo {repo!r}"
        raise ProfileError(msg)
    config = profile.repo(repo)
    return sha_for_tag(runner, config.forge_path, config.default_branch, template, tag)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)
    tag = sub.add_parser("tag")
    tag.add_argument("--target", required=True)
    tag.add_argument("--repo", action="append", required=True, metavar="REPO=SHA")
    sha = sub.add_parser("sha")
    sha.add_argument("--target", required=True)
    sha.add_argument("--repo", required=True)
    sha.add_argument("--tag", required=True)
    args = parser.parse_args(argv)
    runner = Glab()
    try:
        profile, _ = load_target(args.target)
        if args.command == "tag":
            found = expectations(profile, args.target, parse_repo_shas(args.repo), runner)
            for item in found:
                tag_text, status = item.tag or "-", item.build_status or "-"
                print(f"{item.repo}\t{item.workload.name}\t{tag_text}\t{status}")
            return NOT_FOUND_EXIT if any(item.build_status == "not-found" for item in found) else 0
        commit = _reverse(profile, args.target, args.repo, args.tag, runner)
    except (ProfileError, GlabError, ValidationError) as err:
        print(err, file=sys.stderr)
        return 2
    if commit is None:
        print(f"no commit found for tag {args.tag}", file=sys.stderr)
        return NOT_FOUND_EXIT
    print(commit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
