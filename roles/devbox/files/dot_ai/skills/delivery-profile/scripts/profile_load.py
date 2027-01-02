#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Load and validate a delivery profile: one YAML file per workplace.

A profile holds what the delivery skills must not guess: the languages, the publish word, where
the vault and the checkouts live, the forge and tracker settings, the repositories with their
merge order, and the cluster targets. Profiles live in ``~/.config/delivery/profiles/<name>.yaml``
(``$DELIVERY_PROFILE_DIR`` overrides the directory). The profile is the one named by
``--profile``, else by ``$DELIVERY_PROFILE``, else the only file in the directory.

  show                 print the whole profile as JSON, paths unexpanded
  get KEY.PATH         print one value: a scalar as text, an object as JSON;
                       paths.vault, paths.projects_root, paths.ticket_search_roots and
                       targets.NAME.kubeconfig are expanded
  merge-order REPO...  print the repositories in merge order, one per line
  validate FILE        check a profile file without installing it

Exit status: 0 on success, 2 on a missing, ambiguous or invalid profile or an unknown key.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Annotated, Final, Literal

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    ValidationError,
    field_validator,
    model_validator,
)

type Json = str | int | float | bool | list[Json] | dict[str, Json] | None

DIR_ENV: Final[str] = "DELIVERY_PROFILE_DIR"
NAME_ENV: Final[str] = "DELIVERY_PROFILE"
DEFAULT_DIR: Final[Path] = Path("~/.config/delivery/profiles")
UNEXPANDED_VAR = re.compile(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)")
JIRA_KEY_PROJECT = re.compile(r"^[A-Z][A-Z0-9]+$")

NonEmpty = Annotated[str, Field(min_length=1)]


class ProfileError(Exception):
    """A profile that cannot be found, chosen or parsed."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Language(_Model):
    chat: NonEmpty
    artefacts: NonEmpty


class Paths(_Model):
    projects_root: NonEmpty
    vault: NonEmpty
    ticket_search_roots: tuple[NonEmpty, ...] = Field(min_length=1)
    base_checkout: NonEmpty = "{projects_root}/{repo}/base"
    worktree: NonEmpty = "{projects_root}/{repo}/{branch}"


class Reviewer(_Model):
    ask: Literal[True] = True
    default: NonEmpty
    default_name: NonEmpty


class ReviewBot(_Model):
    logins: tuple[NonEmpty, ...] = ()
    login_pattern: str | None = None

    @field_validator("login_pattern")
    @classmethod
    def _compiles(cls, value: str | None) -> str | None:
        if value is not None:
            try:
                re.compile(value)
            except re.error as err:
                msg = f"login_pattern is not a valid regular expression: {err}"
                raise ValueError(msg) from err
        return value

    def matches(self, login: str) -> bool:
        if login in self.logins:
            return True
        return self.login_pattern is not None and re.search(self.login_pattern, login) is not None


class Forge(_Model):
    kind: Literal["gitlab"]
    cli: Literal["glab"]
    host: NonEmpty
    assignee: NonEmpty = "@me"
    reviewer: Reviewer
    auto_merge: bool
    merge_dependencies: bool
    review_bot: ReviewBot
    max_fix_rounds: PositiveInt = 3


class TrackerFields(_Model):
    test_steps: NonEmpty


class Transition(_Model):
    status: NonEmpty
    name: NonEmpty


class Tracker(_Model):
    kind: Literal["jira"]
    site: NonEmpty
    cloud_id: NonEmpty
    projects: tuple[NonEmpty, ...] = Field(min_length=1)
    fields: TrackerFields
    transitions: dict[NonEmpty, Transition] = Field(min_length=1)
    publish_transition: NonEmpty

    @field_validator("projects")
    @classmethod
    def _project_keys(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        bad = [key for key in value if not JIRA_KEY_PROJECT.match(key)]
        if bad:
            msg = f"not Jira project keys: {', '.join(bad)}"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _publish_transition_known(self) -> Tracker:
        if self.publish_transition not in self.transitions:
            known = ", ".join(sorted(self.transitions))
            msg = f"publish_transition {self.publish_transition!r} is not one of: {known}"
            raise ValueError(msg)
        return self

    def browse_url(self, key: str) -> str:
        return f"https://{self.site}/browse/{key}"


class Repo(_Model):
    forge_path: NonEmpty
    default_branch: NonEmpty = "main"
    merge_after: tuple[NonEmpty, ...] = ()


Phase = Literal["pre-merge", "post-merge"]
# What a verification scenario may need from a cluster. `gpu-maybe` means the cluster has GPU
# nodes whose free capacity must be probed before a GPU scenario runs.
Capability = Literal["gpu", "gpu-maybe", "real-idp", "multi-node", "data"]


class Workload(_Model):
    """A workload a repository's image runs as on a target, and how its image is tagged."""

    kind: Literal["deployment", "statefulset", "daemonset"] = "deployment"
    name: NonEmpty
    container: NonEmpty
    # Placeholders: {pipeline_iid}, {pipeline_id}, {sha}, {short_sha}. None: the tag is not
    # derived from the commit, and the deployed tag is reported without being compared.
    tag_template: NonEmpty | None = None
    probe_port: Annotated[int, Field(ge=1, le=65535)] | None = None
    probe_paths: tuple[NonEmpty, ...] = ()


class CdWait(_Model):
    timeout_minutes: PositiveInt = 40
    poll_seconds: PositiveInt = 60


class GpuProbe(_Model):
    resources: tuple[NonEmpty, ...] = Field(("nvidia.com/gpu", "amd.com/gpu"), min_length=1)


class Target(_Model):
    """A cluster that changes are verified on, before or after merge."""

    description: NonEmpty
    phase: Phase
    access: Literal["read-write", "read-only"]
    kubeconfig: NonEmpty
    context: NonEmpty
    api_server: NonEmpty | None = None
    namespace: NonEmpty
    release: NonEmpty | None = None
    registry: NonEmpty | None = None
    hosts: dict[NonEmpty, NonEmpty] = {}
    capabilities: tuple[Capability, ...] = ()
    workloads: dict[NonEmpty, tuple[Workload, ...]] = {}
    cd_wait: CdWait | None = None
    gpu_probe: GpuProbe | None = None
    # The skill that deploys a writable target, named here so the delivery run needs no
    # workplace knowledge; it reads `deploy` below.
    deploy_skill: NonEmpty | None = None
    # Commands the deploy skill of a writable target runs, by name; read by that skill only.
    deploy: dict[NonEmpty, str] = {}

    @model_validator(mode="after")
    def _consistent(self) -> Target:
        if self.access == "read-only" and (self.deploy or self.deploy_skill):
            msg = "a read-only target carries no deploy commands or deploy skill"
            raise ValueError(msg)
        if "gpu-maybe" in self.capabilities and self.gpu_probe is None:
            msg = "capability gpu-maybe needs a gpu_probe section"
            raise ValueError(msg)
        return self


class DeliveryProfile(_Model):
    version: Literal[1]
    name: NonEmpty
    language: Language
    publish_word: NonEmpty
    # The workplace's own skill with the recipes for its clusters (tokens, integration tests),
    # read by the delivery run so the generic skills stay free of workplace names.
    recipes_skill: NonEmpty | None = None
    paths: Paths
    forge: Forge
    tracker: Tracker
    repos: dict[NonEmpty, Repo] = Field(min_length=1)
    targets: dict[NonEmpty, Target] = {}

    @field_validator("publish_word")
    @classmethod
    def _word_not_blank(cls, value: str) -> str:
        if not value.strip() or value != value.strip():
            msg = "publish_word must be a single word without surrounding spaces"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _merge_graph(self) -> DeliveryProfile:
        for name, repo in self.repos.items():
            unknown = [dep for dep in repo.merge_after if dep not in self.repos]
            if unknown:
                msg = f"repos.{name}.merge_after names unknown repos: {', '.join(unknown)}"
                raise ValueError(msg)
        _topological(self.repos, list(self.repos))
        for name, target in self.targets.items():
            unknown = [repo for repo in target.workloads if repo not in self.repos]
            if unknown:
                msg = f"targets.{name}.workloads names unknown repos: {', '.join(unknown)}"
                raise ValueError(msg)
        return self

    def _expand(self, template: str) -> Path:
        expanded = os.path.expandvars(template)
        missing = UNEXPANDED_VAR.search(expanded)
        if missing:
            msg = f"environment variable {missing.group(1)} is not set (needed by {template!r})"
            raise ProfileError(msg)
        return Path(expanded).expanduser()

    def projects_root(self) -> Path:
        return self._expand(self.paths.projects_root)

    def vault_path(self) -> Path:
        return self._expand(self.paths.vault)

    def ticket_search_dirs(self) -> tuple[Path, ...]:
        vault = self.vault_path()
        return tuple(vault / root for root in self.paths.ticket_search_roots)

    def base_checkout(self, repo: str) -> Path:
        self.repo(repo)
        root = str(self.projects_root())
        return Path(self.paths.base_checkout.format(projects_root=root, repo=repo))

    def worktree(self, repo: str, branch: str) -> Path:
        self.repo(repo)
        root = str(self.projects_root())
        return Path(self.paths.worktree.format(projects_root=root, repo=repo, branch=branch))

    def repo(self, name: str) -> Repo:
        try:
            return self.repos[name]
        except KeyError:
            msg = f"repo {name!r} is not in profile {self.name!r}"
            raise ProfileError(msg) from None

    def target(self, name: str) -> Target:
        try:
            return self.targets[name]
        except KeyError:
            known = ", ".join(sorted(self.targets)) or "none"
            msg = f"target {name!r} is not in profile {self.name!r} (known: {known})"
            raise ProfileError(msg) from None

    def target_kubeconfig(self, name: str) -> Path:
        return self._expand(self.target(name).kubeconfig)

    def merge_order(self, names: list[str]) -> list[str]:
        for name in names:
            self.repo(name)
        return _topological(self.repos, names)


def _ancestors(repos: dict[str, Repo], name: str, trail: tuple[str, ...]) -> set[str]:
    if name in trail:
        cycle = " -> ".join((*trail[trail.index(name) :], name))
        msg = f"merge_after cycle: {cycle}"
        raise ValueError(msg)
    found: set[str] = set()
    for dep in repos[name].merge_after:
        found.add(dep)
        found |= _ancestors(repos, dep, (*trail, name))
    return found


def _topological(repos: dict[str, Repo], names: list[str]) -> list[str]:
    """Order ``names`` so each follows every repo it must merge after, directly or transitively.

    Ties keep the order of the ``repos`` mapping, so the result is deterministic.
    """
    wanted = list(dict.fromkeys(names))
    before = {name: _ancestors(repos, name, ()) & set(wanted) for name in wanted}
    position = {name: index for index, name in enumerate(repos)}
    ordered: list[str] = []
    remaining = set(wanted)
    while remaining:
        ready = sorted(
            (name for name in remaining if not (before[name] & remaining)),
            key=position.__getitem__,
        )
        ordered.append(ready[0])
        remaining.discard(ready[0])
    return ordered


def _format_error(source: Path, err: ValidationError) -> str:
    lines = [f"{source}: invalid delivery profile"]
    for item in err.errors():
        location = ".".join(str(part) for part in item["loc"]) or "(top level)"
        lines.append(f"  {location}: {item['msg']}")
    return "\n".join(lines)


def parse_profile(path: Path) -> DeliveryProfile:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as err:
        msg = f"{path}: cannot read profile: {err}"
        raise ProfileError(msg) from err
    try:
        profile = DeliveryProfile.model_validate(raw)
    except ValidationError as err:
        raise ProfileError(_format_error(path, err)) from err
    if profile.name != path.stem:
        msg = f"{path}: name {profile.name!r} does not match the file name {path.stem!r}"
        raise ProfileError(msg)
    return profile


def profile_dir() -> Path:
    return Path(os.environ.get(DIR_ENV) or DEFAULT_DIR).expanduser()


def load_profile(name: str | None = None, directory: Path | None = None) -> DeliveryProfile:
    folder = directory or profile_dir()
    chosen = name or os.environ.get(NAME_ENV)
    if chosen:
        path = folder / f"{chosen}.yaml"
        if not path.is_file():
            msg = f"no delivery profile {chosen!r} in {folder}"
            raise ProfileError(msg)
        return parse_profile(path)
    candidates = sorted(folder.glob("*.yaml")) if folder.is_dir() else []
    if not candidates:
        msg = f"no delivery profile in {folder}"
        raise ProfileError(msg)
    if len(candidates) > 1:
        names = ", ".join(path.stem for path in candidates)
        msg = f"several delivery profiles in {folder} ({names}): pass --profile or set {NAME_ENV}"
        raise ProfileError(msg)
    return parse_profile(candidates[0])


def get_value(profile: DeliveryProfile, dotted: str) -> Json:
    if dotted == "paths.vault":
        return str(profile.vault_path())
    if dotted == "paths.projects_root":
        return str(profile.projects_root())
    if dotted == "paths.ticket_search_roots":
        return [str(path) for path in profile.ticket_search_dirs()]
    parts = dotted.split(".")
    if len(parts) == 3 and parts[0] == "targets" and parts[2] == "kubeconfig":
        return str(profile.target_kubeconfig(parts[1]))
    node: Json = profile.model_dump(mode="json")
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            msg = f"no key {dotted!r} in profile {profile.name!r}"
            raise ProfileError(msg)
        node = node[part]
    return node


def _print_value(value: Json) -> None:
    if isinstance(value, dict | list):
        print(json.dumps(value, ensure_ascii=False, indent=2))
    else:
        print(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--profile", help=f"profile name (default: ${NAME_ENV} or the only one)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("show")
    get = sub.add_parser("get")
    get.add_argument("key")
    order = sub.add_parser("merge-order")
    order.add_argument("repos", nargs="+")
    validate = sub.add_parser("validate")
    validate.add_argument("file", type=Path)
    args = parser.parse_args(argv)

    try:
        if args.command == "validate":
            parse_profile(args.file)
            print(f"{args.file}: valid")
            return 0
        profile = load_profile(args.profile)
        if args.command == "show":
            _print_value(profile.model_dump(mode="json"))
        elif args.command == "get":
            _print_value(get_value(profile, args.key))
        else:
            for name in profile.merge_order(args.repos):
                print(name)
    except ProfileError as err:
        print(err, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
