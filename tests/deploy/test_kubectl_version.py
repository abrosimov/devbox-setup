"""The kubectl release is a profile-level variable, so a profile can stay on an older one.

A profile cannot override one key inside `devbox_packages`, so the pin is
`devbox_kubectl_version` (Renovate bumps its default in core.yml) and
`devbox_packages.kubectl.version` only refers to it. The work profile holds its own,
older release on purpose. The install task's URLs are rendered with Ansible's `Templar`
against each profile's merged variables.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[2]
DEFAULTS_DIR = ROOT / "roles/devbox/defaults/main"
CORE = DEFAULTS_DIR / "core.yml"
PROFILES_DIR = ROOT / "profiles"
INSTALL = ROOT / "roles/devbox/tasks/darwin/install_kubectl.yml"
VARIABLE: Final = "devbox_kubectl_version"
WORK_RELEASE: Final = "1.32.5"

type Json = bool | int | float | str | list[Json] | dict[str, Json] | None
type Doc = dict[str, Json]


def as_map(value: Json) -> Doc:
    assert isinstance(value, dict)
    return value


def as_text(value: Json) -> str:
    assert isinstance(value, str)
    return value


def load(path: Path) -> Doc:
    loaded: Json = yaml.safe_load(path.read_text(encoding="utf-8"))
    return as_map(loaded)


def defaults() -> Doc:
    merged: Doc = {}
    for path in sorted(DEFAULTS_DIR.glob("*.yml")):
        merged.update(load(path))
    return merged


def merged(profile: str) -> Doc:
    variables = {**defaults(), **load(PROFILES_DIR / f"{profile}.yml")}
    pin = as_map(as_map(variables["devbox_packages"])["kubectl"])
    pin["version"] = trust_as_template(as_text(pin["version"]))
    return variables


def render(expression: Json, variables: Doc) -> Json:
    rendered: Json = Templar(loader=DataLoader(), variables=variables).template(
        trust_as_template(as_text(expression))
    )
    return rendered


def pin_of(variables: Doc) -> Doc:
    return as_map(as_map(variables["devbox_packages"])["kubectl"])


def release_of(profile: str) -> str:
    variables = merged(profile)
    return as_text(render(pin_of(variables)["version"], variables))


def download_task() -> Doc:
    loaded: Json = yaml.safe_load(INSTALL.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return as_map(as_map(loaded[0])["ansible.builtin.get_url"])


class TestVariable:
    def test_the_package_pin_only_refers_to_the_profile_level_variable(self) -> None:
        assert pin_of(defaults())["version"] == "{{ devbox_kubectl_version }}"

    def test_the_default_is_a_plain_release_string_in_core(self) -> None:
        default = load(CORE)[VARIABLE]

        assert isinstance(default, str)
        assert re.fullmatch(r"\d+\.\d+\.\d+", default)

    def test_no_other_defaults_file_defines_it(self) -> None:
        owners = [p.name for p in DEFAULTS_DIR.glob("*.yml") if VARIABLE in load(p)]

        assert owners == ["core.yml"]

    def test_the_work_override_is_a_string_so_yaml_does_not_read_it_as_a_number(self) -> None:
        assert load(PROFILES_DIR / "work.yml")[VARIABLE] == WORK_RELEASE


class TestResolution:
    def test_the_personal_profile_installs_the_default_in_core(self) -> None:
        assert VARIABLE not in load(PROFILES_DIR / "personal.yml")
        assert release_of("personal") == load(CORE)[VARIABLE]

    def test_the_work_profile_stays_on_its_own_release(self) -> None:
        assert release_of("work") == WORK_RELEASE

    def test_the_work_release_is_not_the_default(self) -> None:
        assert load(CORE)[VARIABLE] != WORK_RELEASE

    @pytest.mark.parametrize("profile", ["personal", "work"])
    def test_binary_and_checksum_are_fetched_for_the_same_release(self, profile: str) -> None:
        variables = merged(profile)
        release = release_of(profile)
        download = download_task()

        url = render(download["url"], variables)
        checksum = render(download["checksum"], variables)

        assert url == f"https://dl.k8s.io/release/v{release}/bin/darwin/arm64/kubectl"
        assert checksum == f"sha256:{url}.sha256"
