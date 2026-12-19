"""Static contract of the yc-vpn provisioning: personal profile only.

yc-vpn needs the `yc` CLI (the `yandex-cloud-cli` cask), itself (a uv tool
installed from a git requirement) and the WireGuard App Store app. The work
profile and the base defaults install none of them.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parents[2]
PROFILES = ROOT / "profiles"
PERSONAL = PROFILES / "personal.yml"
WORK = PROFILES / "work.yml"
OTHER_PROFILES = [path for path in sorted(PROFILES.glob("*.yml")) if path != PERSONAL]
CORE = ROOT / "roles/devbox/defaults/main/core.yml"
PACKAGES = ROOT / "roles/devbox/defaults/main/packages.yml"
MAIN_DARWIN = ROOT / "roles/devbox/tasks/main_darwin.yml"

CASK = "yandex-cloud-cli"
TOOL = "mechane-yc-vpn"
SPEC = "git+https://github.com/abrosimov/mechane#subdirectory=yc-vpn"
WIREGUARD = 1451685025
APPSTORE_INCLUDE = "darwin/install_from_appstore.yml"
BREW_BLOCK = "Install necessary and secondary Homebrew packages (cleanup deferred)"

Doc = dict


def _load(path: Path) -> Doc:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def _tool_name(entry: str | Doc) -> str:
    return entry["name"] if isinstance(entry, dict) else entry


def test_personal_profile_installs_the_yc_cask() -> None:
    assert CASK in _load(PERSONAL)["devbox_extra_brew_casks"]


def test_personal_profile_installs_yc_vpn_from_the_mechane_git_requirement() -> None:
    tools = _load(PERSONAL)["devbox_extra_uv_tools"]
    (entry,) = [tool for tool in tools if _tool_name(tool) == TOOL]
    assert entry == {"name": TOOL, "spec": SPEC}


def test_personal_profile_installs_wireguard_from_the_app_store() -> None:
    assert WIREGUARD in _load(PERSONAL)["devbox_appstore_apps"]


def test_work_profile_installs_neither_yc_nor_yc_vpn_nor_wireguard() -> None:
    work = _load(WORK)
    assert CASK not in work.get("devbox_extra_brew_casks", [])
    assert TOOL not in [_tool_name(tool) for tool in work.get("devbox_extra_uv_tools", [])]
    assert WIREGUARD not in work.get("devbox_appstore_apps", [])


@pytest.mark.parametrize("profile", OTHER_PROFILES, ids=lambda path: path.name)
def test_no_profile_other_than_personal_mentions_yc_vpn(profile: Path) -> None:
    text = profile.read_text(encoding="utf-8")
    for needle in (CASK, TOOL, "mechane", str(WIREGUARD)):
        assert needle not in text, needle


def test_base_defaults_install_none_of_them() -> None:
    core = _load(CORE)
    packages = _load(PACKAGES)
    assert core["devbox_extra_brew_casks"] == []
    assert core["devbox_extra_uv_tools"] == []
    assert packages["devbox_appstore_apps"] == []
    assert TOOL not in [_tool_name(tool) for tool in packages["devbox_packages"]["uv_tools"]]
    for needle in (CASK, TOOL, str(WIREGUARD)):
        assert needle not in CORE.read_text(encoding="utf-8"), needle
        assert needle not in PACKAGES.read_text(encoding="utf-8"), needle


def test_the_base_install_provides_mas_for_the_app_store_step() -> None:
    assert "mas" in _load(PACKAGES)["devbox_brew_primary"]


def _tasks() -> list[Doc]:
    loaded = yaml.safe_load(MAIN_DARWIN.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return loaded


def _appstore_include() -> Doc:
    includes = [
        task for task in _tasks() if task.get("ansible.builtin.include_tasks") == APPSTORE_INCLUDE
    ]
    assert len(includes) == 1
    return includes[0]


def _runs(task: Doc, **variables: bool) -> bool:
    template = "{{ " + task["when"] + " }}"
    env = Environment(
        undefined=StrictUndefined, autoescape=select_autoescape(default_for_string=False)
    )
    env.filters["bool"] = bool
    return env.from_string(template).render(**variables) == "True"


def test_app_store_include_is_active_in_main_darwin() -> None:
    task = _appstore_include()
    assert task["name"] == "Install Mac AppStore packages"
    assert "when" in task


@pytest.mark.parametrize(
    ("variables", "runs"),
    [({}, True), ({"dev_mode": False}, True), ({"dev_mode": True}, False)],
    ids=["dev_mode-unset", "dev_mode-false", "dev_mode-true"],
)
def test_app_store_include_is_skipped_in_dev_mode_only(
    *, variables: dict[str, bool], runs: bool
) -> None:
    assert _runs(_appstore_include(), **variables) is runs


def test_app_store_include_follows_the_homebrew_install_that_provides_mas() -> None:
    names = [task["name"] for task in _tasks()]
    assert names.index(BREW_BLOCK) < names.index(_appstore_include()["name"])
