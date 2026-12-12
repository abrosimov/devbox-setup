"""Contract of resolve_github_release_asset.yml, the lookup of one GitHub release asset.

Weaver and Rift pin only the release version; the archive's sha256 is the `digest` GitHub
reports for the asset, read here at install time. The tasks' Jinja (the release endpoint,
the branch conditions, the asset selection, the digest assertion) is evaluated with
Ansible's own `Templar`, so the `match` test, `from_json`, native results and `is defined`
behave as in a run. A register of a skipped task is modelled as Ansible stores it, so a
branch that reads the result of the lookup that did not run fails here.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[2]
RESOLVER = ROOT / "roles/devbox/tasks/darwin/resolve_github_release_asset.yml"

type Json = bool | int | float | str | list[Json] | dict[str, Json] | None
type Task = dict[str, Json]


@dataclass(frozen=True)
class Absent:
    """A key the release listing does not carry at all."""


ABSENT: Final = Absent()

REPO: Final = "acme/widget"
TAG: Final = "v1.2.3"
NAME: Final = "widget-aarch64-apple-darwin.tar.xz"
HEX: Final = hashlib.sha256(b"widget archive").hexdigest()
DIGEST: Final = f"sha256:{HEX}"
INCLUDE_VARS: Final[dict[str, Json]] = {
    "devbox_gh_release_repository": REPO,
    "devbox_gh_release_tag": TAG,
    "devbox_gh_release_asset_name": NAME,
}
SKIPPED: Final[Task] = {
    "changed": False,
    "skipped": True,
    "skip_reason": "Conditional result was False",
}


def as_map(value: Json) -> Task:
    assert isinstance(value, dict)
    return value


def as_list(value: Json) -> list[Json]:
    assert isinstance(value, list)
    return value


def as_text(value: Json) -> str:
    assert isinstance(value, str)
    return value


def tasks() -> list[Task]:
    loaded: Json = yaml.safe_load(RESOLVER.read_text(encoding="utf-8"))
    return [as_map(task) for task in as_list(loaded)]


def find(fragment: str) -> Task:
    matches = [task for task in tasks() if fragment in as_text(task["name"])]
    assert len(matches) == 1, f"expected one task named like {fragment!r}, got {len(matches)}"
    return matches[0]


def module(task: Task, name: str) -> Task:
    return as_map(task[name])


def render(expression: Json, **variables: Json) -> Json:
    rendered: Json = Templar(loader=DataLoader(), variables=variables).template(
        trust_as_template(as_text(expression))
    )
    return rendered


def holds(expression: Json, **variables: Json) -> bool:
    return Templar(loader=DataLoader(), variables=variables).evaluate_conditional(
        trust_as_template(as_text(expression))
    )


def asset(
    name: str = NAME, *, digest: str | Absent | None = DIGEST, url: str | None = None
) -> Task:
    entry: Task = {"name": name, "browser_download_url": url or f"https://example.test/{name}"}
    if not isinstance(digest, Absent):
        entry["digest"] = digest
    return entry


def release(*assets: Task) -> Task:
    listing: list[Json] = [*assets]
    return {"tag_name": TAG, "assets": listing}


def select(
    *, rc: int, via_gh: Task | None = None, via_api: Task | None = None, name: str = NAME
) -> Json:
    variables: dict[str, Json] = {
        **INCLUDE_VARS,
        "devbox_gh_release_asset_name": name,
        "devbox_gh_release_auth": {"rc": rc},
        "devbox_gh_release_via_gh": {"stdout": json.dumps(via_gh)} if rc == 0 else SKIPPED,
        "devbox_gh_release_via_api": {"json": via_api} if rc != 0 else SKIPPED,
    }
    facts = module(find("select"), "ansible.builtin.set_fact")
    return render(facts["devbox_gh_release_asset"], **variables)


def guard_passes(selected: Json) -> bool:
    guard = module(find("require a sha256 digest"), "ansible.builtin.assert")
    return all(
        holds(condition, devbox_gh_release_asset=selected) for condition in as_list(guard["that"])
    )


def download_url(selected: Json) -> Json:
    return as_map(selected)["browser_download_url"]


class TestLookup:
    def test_the_probe_asks_gh_about_its_active_github_com_login(self) -> None:
        argv = module(find("check gh authentication"), "ansible.builtin.command")["argv"]

        assert argv == ["gh", "auth", "status", "--active", "--hostname", "github.com"]

    def test_a_machine_with_no_login_degrades_instead_of_failing_the_run(self) -> None:
        probe = find("check gh authentication")

        assert probe["register"] == "devbox_gh_release_auth"
        assert probe["failed_when"] is False
        assert probe["changed_when"] is False
        assert probe["check_mode"] is False
        assert probe["no_log"] is True

    def test_the_authenticated_read_asks_gh_api_for_the_tag_endpoint(self) -> None:
        argv = as_list(module(find("read via gh"), "ansible.builtin.command")["argv"])

        assert [render(word, **INCLUDE_VARS) for word in argv] == [
            "gh",
            "api",
            f"repos/{REPO}/releases/tags/{TAG}",
        ]

    def test_the_anonymous_read_asks_the_public_api_for_the_same_release(self) -> None:
        request = module(find("read anonymously"), "ansible.builtin.uri")

        assert render(request["url"], **INCLUDE_VARS) == (
            f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}"
        )
        assert request["headers"] == {"Accept": "application/vnd.github+json"}

    @pytest.mark.parametrize("rc", [0, 1, 2, 4, 127])
    def test_exactly_one_read_runs_whatever_the_probe_returned(self, rc: int) -> None:
        via_gh = holds(find("read via gh")["when"], devbox_gh_release_auth={"rc": rc})
        anonymously = holds(find("read anonymously")["when"], devbox_gh_release_auth={"rc": rc})

        assert via_gh is (rc == 0)
        assert anonymously is (rc != 0)

    def test_both_reads_run_in_check_mode_and_never_report_a_change(self) -> None:
        for fragment in ("read via gh", "read anonymously"):
            task = find(fragment)
            assert task["check_mode"] is False, fragment
            assert task["changed_when"] is False, fragment

    def test_the_reads_register_distinct_results(self) -> None:
        assert find("read via gh")["register"] != find("read anonymously")["register"]

    def test_every_task_name_renders_from_the_include_vars_alone(self) -> None:
        names = [render(task["name"], **INCLUDE_VARS) for task in tasks()]

        assert all(isinstance(name, str) and "{{" not in name for name in names)
        assert any(REPO in as_text(name) and TAG in as_text(name) for name in names)

    def test_probe_reads_selection_and_guard_run_in_that_order(self) -> None:
        names = [as_text(task["name"]) for task in tasks()]
        order = [
            next(i for i, name in enumerate(names) if fragment in name)
            for fragment in (
                "check gh authentication",
                "read via gh",
                "read anonymously",
                "select",
                "require a sha256 digest",
            )
        ]

        assert order == sorted(order)
        assert len(set(order)) == len(order)


class TestAssetSelection:
    def test_the_fact_is_the_one_every_consumer_reads(self) -> None:
        facts = module(find("select"), "ansible.builtin.set_fact")

        assert set(facts) == {"devbox_gh_release_asset"}

    def test_the_selection_is_not_gated_so_it_runs_after_either_read(self) -> None:
        assert "when" not in find("select")

    def test_an_authenticated_probe_takes_the_asset_from_the_gh_output(self) -> None:
        selected = select(rc=0, via_gh=release(asset(url="https://example.test/from-gh")))

        assert download_url(selected) == "https://example.test/from-gh"

    @pytest.mark.parametrize("rc", [1, 4])
    def test_a_failed_probe_takes_the_asset_from_the_anonymous_reply(self, rc: int) -> None:
        selected = select(rc=rc, via_api=release(asset(url="https://example.test/from-api")))

        assert download_url(selected) == "https://example.test/from-api"

    @pytest.mark.parametrize("rc", [0, 1])
    def test_the_asset_is_picked_by_its_whole_name_among_lookalikes(self, rc: int) -> None:
        listing = release(
            asset(f"{NAME}.sha256", url="https://example.test/checksum"),
            asset(f"v2-{NAME}", url="https://example.test/prefixed"),
            asset(NAME.replace("aarch64", "x86_64"), url="https://example.test/intel"),
            asset(url="https://example.test/wanted"),
            asset("widget-source.tar.gz", url="https://example.test/source"),
        )

        selected = select(rc=rc, via_gh=listing, via_api=listing)

        assert download_url(selected) == "https://example.test/wanted"

    @pytest.mark.parametrize("rc", [0, 1])
    @pytest.mark.parametrize(
        "assets",
        [[], [asset("other.tar.xz")], [asset(f"{NAME}.sha256")]],
        ids=["no-assets", "other-asset", "only-a-lookalike"],
    )
    def test_a_release_without_the_asset_selects_nothing(self, rc: int, assets: list[Task]) -> None:
        listing = release(*assets)

        assert select(rc=rc, via_gh=listing, via_api=listing) == {}


class TestDigestGuard:
    def test_a_well_formed_digest_passes(self) -> None:
        assert guard_passes(select(rc=0, via_gh=release(asset())))

    @pytest.mark.parametrize(
        "digest",
        [
            ABSENT,
            None,
            "",
            f"sha256:{HEX[:-1]}",
            f"sha256:{HEX}0",
            f"sha256:{HEX.upper()}",
            f"sha256:{'g' * 64}",
            f"sha256:{HEX}\n",
            f" sha256:{HEX}",
            HEX,
            f"sha512:{HEX}",
            f"SHA256:{HEX}",
            "sha256:",
        ],
        ids=[
            "absent",
            "null",
            "empty",
            "short",
            "long",
            "uppercase",
            "non-hex",
            "trailing-newline",
            "leading-space",
            "no-algorithm",
            "other-algorithm",
            "uppercase-algorithm",
            "empty-hex",
        ],
    )
    @pytest.mark.parametrize("rc", [0, 1])
    def test_a_missing_or_malformed_digest_is_refused(
        self, rc: int, digest: str | Absent | None
    ) -> None:
        listing = release(asset(digest=digest))

        assert not guard_passes(select(rc=rc, via_gh=listing, via_api=listing))

    @pytest.mark.filterwarnings("error::DeprecationWarning")
    def test_the_digest_pattern_holds_no_escape_sequence_the_template_lexer_deprecates(
        self,
    ) -> None:
        assert guard_passes(select(rc=0, via_gh=release(asset())))

    def test_an_asset_without_a_download_url_is_refused(self) -> None:
        entry = asset()
        del entry["browser_download_url"]

        assert not guard_passes(select(rc=0, via_gh=release(entry)))

    def test_a_release_without_the_asset_is_refused(self) -> None:
        assert not guard_passes(select(rc=0, via_gh=release()))

    def test_the_failure_names_the_release_and_the_asset(self) -> None:
        guard = module(find("require a sha256 digest"), "ansible.builtin.assert")

        message = as_text(render(guard["fail_msg"], **INCLUDE_VARS))

        assert f"{REPO}@{TAG}" in message
        assert NAME in message

    def test_the_guard_cannot_be_skipped_or_ignored(self) -> None:
        guard = find("require a sha256 digest")

        assert not {"when", "ignore_errors", "failed_when"} & set(guard)
