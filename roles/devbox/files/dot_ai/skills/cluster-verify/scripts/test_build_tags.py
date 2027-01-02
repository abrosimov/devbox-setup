from __future__ import annotations

from typing import TYPE_CHECKING

import build_tags as bt
import pytest
from fake_kube import FakeForge, install_profile, recorded_gitlab

if TYPE_CHECKING:
    from pathlib import Path

SHA = "89abcdef0123456789abcdef0123456789abcdef"
PROJECT = "api projects/acme%2Fplatform%2Forders-api"
BY_SHA = f"{PROJECT}/pipelines?sha={SHA}&ref=main&source=push"
MAIN_PAGE = f"{PROJECT}/pipelines?ref=main&source=push&per_page=100&page="


@pytest.fixture(autouse=True)
def _profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    install_profile(tmp_path, monkeypatch)


def test_pipeline_template_resolves_through_the_main_pipeline() -> None:
    forge = FakeForge({BY_SHA: recorded_gitlab("pipelines-by-sha.json")})
    build = bt.find_build(forge, "acme/platform/orders-api", SHA, "main")
    assert build is not None
    assert bt.render_tag("dev-{pipeline_iid}", build) == "dev-512"


def test_sha_templates_need_no_forge_call() -> None:
    build = bt.Build(sha=SHA)
    assert bt.render_tag("{short_sha}", build) == "89abcdef"
    assert bt.render_tag("v-{sha}", build) == f"v-{SHA}"
    assert not bt.needs_pipeline("{short_sha}")
    assert bt.needs_pipeline("dev-{pipeline_iid}")


def test_no_pipeline_yet_is_none() -> None:
    forge = FakeForge({BY_SHA: "[]"})
    assert bt.find_build(forge, "acme/platform/orders-api", SHA, "main") is None


def test_expectations_from_the_profile() -> None:
    forge = FakeForge({BY_SHA: recorded_gitlab("pipelines-by-sha.json")})
    profile, _ = bt.load_target("dev")
    expected = bt.expectations(profile, "dev", {"orders-api": SHA}, forge)
    assert [(e.repo, e.workload.name, e.tag, e.build_status) for e in expected] == [
        ("orders-api", "shop-orders-api", "dev-512", "success"),
    ]


def test_expectation_without_a_template_compares_no_tag() -> None:
    profile, _ = bt.load_target("local")
    expected = bt.expectations(profile, "local", {"orders-api": SHA}, FakeForge({}))
    assert expected[0].tag is None


def test_expectation_waits_for_a_missing_pipeline() -> None:
    profile, _ = bt.load_target("dev")
    expected = bt.expectations(profile, "dev", {"orders-api": SHA}, FakeForge({BY_SHA: "[]"}))
    assert expected[0].tag is None
    assert expected[0].build_status == "not-found"


def test_repo_without_workloads_on_the_target_is_an_error() -> None:
    profile, _ = bt.load_target("dev")
    with pytest.raises(bt.ProfileError, match="web-ui"):
        bt.expectations(profile, "dev", {"web-ui": SHA}, FakeForge({}))


@pytest.mark.parametrize(
    ("observed", "verdict"),
    [("dev-512", "same"), ("dev-513", "newer"), ("dev-511", "older"), ("v1.2", "other")],
)
def test_tag_comparison(observed: str, verdict: str) -> None:
    assert bt.compare_tags("dev-{pipeline_iid}", "dev-512", observed) == verdict


def test_sha_tags_compare_only_equal() -> None:
    assert bt.compare_tags("{short_sha}", "89abcdef", "89abcdef") == "same"
    assert bt.compare_tags("{short_sha}", "89abcdef", "0123abcd") == "other"


def test_reverse_lookup_scans_main_pipelines() -> None:
    forge = FakeForge({f"{MAIN_PAGE}1": recorded_gitlab("pipelines-main.json")})
    found = bt.sha_for_tag(
        forge, "acme/platform/orders-api", "main", "dev-{pipeline_iid}", "dev-513"
    )
    assert found == "fedcba9876543210fedcba9876543210fedcba98"


def test_reverse_lookup_gives_up_after_the_pages() -> None:
    forge = FakeForge(
        {f"{MAIN_PAGE}1": recorded_gitlab("pipelines-main.json"), f"{MAIN_PAGE}2": "[]"}
    )
    found = bt.sha_for_tag(forge, "acme/platform/orders-api", "main", "dev-{pipeline_iid}", "dev-9")
    assert found is None


def test_reverse_lookup_of_a_tag_the_template_cannot_produce() -> None:
    found = bt.sha_for_tag(
        FakeForge({}), "acme/platform/orders-api", "main", "dev-{pipeline_iid}", "v1"
    )
    assert found is None
