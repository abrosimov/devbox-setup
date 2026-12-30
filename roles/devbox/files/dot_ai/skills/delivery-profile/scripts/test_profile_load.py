from __future__ import annotations

import json
import shutil
from pathlib import Path

import profile_load as pl
import pytest
import yaml

HERE = Path(__file__).parent
ACME = HERE / "testdata" / "acme.yaml"
pytestmark = pytest.mark.usefixtures("profiles")


@pytest.fixture
def profiles(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    directory = tmp_path / "profiles"
    directory.mkdir()
    shutil.copy(ACME, directory / "acme.yaml")
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.setenv(pl.DIR_ENV, str(directory))
    monkeypatch.delenv(pl.NAME_ENV, raising=False)
    return directory


def _acme_data() -> dict:
    return yaml.safe_load(ACME.read_text(encoding="utf-8"))


def _write(directory: Path, name: str, data: dict) -> Path:
    path = directory / f"{name}.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return path


def test_reference_profile_is_valid() -> None:
    profile = pl.load_profile()
    assert profile.name == "acme"
    assert profile.publish_word == "публикуй"
    assert profile.tracker.fields.test_steps == "customfield_10100"
    assert profile.forge.reviewer.default == "jdoe"


def test_paths_expand_the_workspace_root(tmp_path: Path) -> None:
    profile = pl.load_profile("acme")
    work = tmp_path / "work"
    assert profile.vault_path() == work / "acme-notes"
    assert profile.base_checkout("orders-api") == work / "orders-api" / "base"
    assert profile.worktree("orders-api", "SHOP-1_fix") == work / "orders-api" / "SHOP-1_fix"
    assert profile.ticket_search_dirs() == (work / "acme-notes" / "Projects" / "Releases",)


def test_unset_workspace_root_is_an_error(monkeypatch) -> None:
    monkeypatch.delenv("AION_AUTOPOIESEON")
    profile = pl.load_profile()
    with pytest.raises(pl.ProfileError, match="AION_AUTOPOIESEON"):
        profile.vault_path()


def test_name_comes_from_the_environment(profiles: Path, monkeypatch) -> None:
    other = _acme_data() | {"name": "other"}
    _write(profiles, "other", other)
    monkeypatch.setenv(pl.NAME_ENV, "other")
    assert pl.load_profile().name == "other"


def test_two_profiles_without_a_name_is_an_error(profiles: Path) -> None:
    _write(profiles, "other", _acme_data() | {"name": "other"})
    with pytest.raises(pl.ProfileError, match="acme, other"):
        pl.load_profile()


def test_missing_profile_names_the_directory(profiles: Path) -> None:
    with pytest.raises(pl.ProfileError, match=str(profiles)):
        pl.load_profile("nope")


def test_name_must_match_file_name(profiles: Path) -> None:
    _write(profiles, "acme", _acme_data() | {"name": "other"})
    with pytest.raises(pl.ProfileError, match="name"):
        pl.load_profile("acme")


def test_unknown_field_is_rejected(profiles: Path) -> None:
    _write(profiles, "acme", _acme_data() | {"surprise": 1})
    with pytest.raises(pl.ProfileError, match="surprise"):
        pl.load_profile()


def test_merge_after_must_name_a_known_repo(profiles: Path) -> None:
    data = _acme_data()
    data["repos"]["web-ui"]["merge_after"] = ["ghost"]
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="ghost"):
        pl.load_profile()


def test_merge_after_cycle_is_rejected(profiles: Path) -> None:
    data = _acme_data()
    data["repos"]["orders-api"]["merge_after"] = ["installer"]
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="cycle"):
        pl.load_profile()


def test_publish_transition_must_exist(profiles: Path) -> None:
    data = _acme_data()
    data["tracker"]["publish_transition"] = "done"
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="publish_transition"):
        pl.load_profile()


def test_bad_bot_pattern_is_rejected(profiles: Path) -> None:
    data = _acme_data()
    data["forge"]["review_bot"]["login_pattern"] = "("
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="login_pattern"):
        pl.load_profile()


def test_blank_publish_word_is_rejected(profiles: Path) -> None:
    _write(profiles, "acme", _acme_data() | {"publish_word": "  "})
    with pytest.raises(pl.ProfileError, match="publish_word"):
        pl.load_profile()


@pytest.mark.parametrize(
    ("subset", "expected"),
    [
        (
            ["installer", "orders-api", "charts", "web-ui"],
            ["orders-api", "web-ui", "charts", "installer"],
        ),
        (["installer", "orders-api"], ["orders-api", "installer"]),
        (["web-ui"], ["web-ui"]),
    ],
)
def test_merge_order_follows_the_edges(subset, expected) -> None:
    assert pl.load_profile().merge_order(subset) == expected


def test_merge_order_is_transitive_through_absent_repos() -> None:
    # installer -> charts -> web-ui: with charts absent, installer still follows web-ui.
    assert pl.load_profile().merge_order(["installer", "web-ui"]) == ["web-ui", "installer"]


def test_merge_order_rejects_unknown_repo() -> None:
    with pytest.raises(pl.ProfileError, match="ghost"):
        pl.load_profile().merge_order(["ghost"])


def test_review_bot_matching() -> None:
    bot = pl.load_profile().forge.review_bot
    assert bot.matches("project_42_bot_0123abcd")
    assert bot.matches("project_7_bot_ffee")
    assert not bot.matches("jdoe")


def test_cli_get_prints_scalars_and_objects(capsys) -> None:
    assert pl.main(["get", "tracker.fields.test_steps"]) == 0
    assert capsys.readouterr().out == "customfield_10100\n"
    assert pl.main(["get", "repos.web-ui"]) == 0
    assert json.loads(capsys.readouterr().out)["merge_after"] == ["orders-api"]


def test_cli_get_resolves_paths(tmp_path: Path, capsys) -> None:
    assert pl.main(["get", "paths.vault"]) == 0
    assert capsys.readouterr().out.strip() == str(tmp_path / "work" / "acme-notes")


def test_cli_unknown_key_exits_2(capsys) -> None:
    assert pl.main(["get", "tracker.nope"]) == 2
    assert "tracker.nope" in capsys.readouterr().err


def test_cli_validate_reports_errors(tmp_path: Path, capsys) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("version: 1\nname: bad\n", encoding="utf-8")
    assert pl.main(["validate", str(bad)]) == 2
    assert "language" in capsys.readouterr().err


def test_cli_validate_accepts_the_reference() -> None:
    assert pl.main(["validate", str(ACME)]) == 0


def test_cli_merge_order(capsys) -> None:
    assert pl.main(["merge-order", "installer", "orders-api"]) == 0
    assert capsys.readouterr().out.split() == ["orders-api", "installer"]


def test_targets_hold_local_and_dev() -> None:
    targets = pl.load_profile().targets
    assert targets["local"].phase == "pre-merge"
    assert targets["local"].capabilities == ()
    assert targets["dev"].access == "read-only"
    assert targets["dev"].cd_wait is not None
    assert targets["dev"].cd_wait.timeout_minutes == 40
    workload = targets["dev"].workloads["orders-api"][0]
    assert workload.container == "orders-api"
    assert workload.tag_template == "dev-{pipeline_iid}"


def test_target_kubeconfig_expands(tmp_path: Path) -> None:
    profile = pl.load_profile()
    assert profile.target_kubeconfig("dev") == tmp_path / "work" / "configurations" / "dev.yaml"


def test_cli_get_expands_a_target_kubeconfig(tmp_path: Path, capsys) -> None:
    assert pl.main(["get", "targets.dev.kubeconfig"]) == 0
    expected = tmp_path / "work" / "configurations" / "dev.yaml"
    assert capsys.readouterr().out.strip() == str(expected)


def test_unknown_target_is_an_error() -> None:
    with pytest.raises(pl.ProfileError, match="staging"):
        pl.load_profile().target("staging")


def test_target_workloads_must_name_known_repos(profiles: Path) -> None:
    data = _acme_data()
    data["targets"]["dev"]["workloads"]["ghost"] = [{"name": "ghost", "container": "ghost"}]
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="ghost"):
        pl.load_profile()


def test_read_only_target_carries_no_deploy_commands(profiles: Path) -> None:
    data = _acme_data()
    data["targets"]["dev"]["deploy"] = {"backend": "make restart"}
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="read-only"):
        pl.load_profile()


def test_gpu_maybe_needs_a_gpu_probe(profiles: Path) -> None:
    data = _acme_data()
    del data["targets"]["dev"]["gpu_probe"]
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="gpu_probe"):
        pl.load_profile()


def test_unknown_capability_is_rejected(profiles: Path) -> None:
    data = _acme_data()
    data["targets"]["local"]["capabilities"] = ["quantum"]
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="capabilities"):
        pl.load_profile()


def test_a_writable_target_names_its_deploy_skill() -> None:
    profile = pl.load_profile()
    assert profile.target("local").deploy_skill == "acme-local-deploy"
    assert profile.target("dev").deploy_skill is None
    assert profile.recipes_skill == "acme-verify-recipes"


def test_read_only_target_names_no_deploy_skill(profiles: Path) -> None:
    data = _acme_data()
    data["targets"]["dev"]["deploy_skill"] = "acme-local-deploy"
    _write(profiles, "acme", data)
    with pytest.raises(pl.ProfileError, match="read-only"):
        pl.load_profile()
