"""Contract of the Weaver install: pinned by release version, verified against GitHub's digest.

`devbox_packages.weaver` carries the release (`repository`, `version`, `asset`) and no
checksum; install_weaver.yml looks the asset up through resolve_github_release_asset.yml
and downloads exactly the URL and checks exactly the digest that lookup reported. The
tasks' Jinja is rendered with Ansible's own `Templar` against a modelled lookup result.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Final

import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / "roles/devbox/tasks/darwin/install_weaver.yml"
PACKAGES = ROOT / "roles/devbox/defaults/main/packages.yml"
RESOLVER_FILE: Final = "{{ role_path }}/tasks/darwin/resolve_github_release_asset.yml"
HOME: Final = "/Users/tester"
HOME_LOOKUP: Final = "lookup('ansible.builtin.env', 'HOME')"

type Json = bool | int | float | str | list[Json] | dict[str, Json] | None
type Task = dict[str, Json]


def as_map(value: Json) -> Task:
    assert isinstance(value, dict)
    return value


def as_list(value: Json) -> list[Json]:
    assert isinstance(value, list)
    return value


def as_text(value: Json) -> str:
    assert isinstance(value, str)
    return value


def pin() -> Task:
    loaded: Json = yaml.safe_load(PACKAGES.read_text(encoding="utf-8"))
    return as_map(as_map(as_map(loaded)["devbox_packages"])["weaver"])


def tasks() -> list[Task]:
    loaded: Json = yaml.safe_load(INSTALL.read_text(encoding="utf-8"))
    return [as_map(task) for task in as_list(loaded)]


def find(fragment: str) -> Task:
    matches = [task for task in tasks() if fragment in as_text(task["name"])]
    assert len(matches) == 1, f"expected one task named like {fragment!r}, got {len(matches)}"
    return matches[0]


def index(fragment: str) -> int:
    return next(i for i, task in enumerate(tasks()) if fragment in as_text(task["name"]))


def module(task: Task, name: str) -> Task:
    return as_map(task[name])


def argv(task: Task) -> list[Json]:
    return as_list(module(task, "ansible.builtin.command")["argv"])


def render(expression: Json, **variables: Json) -> Json:
    text = as_text(expression).replace(HOME_LOOKUP, repr(HOME))
    rendered: Json = Templar(loader=DataLoader(), variables=variables).template(
        trust_as_template(text)
    )
    return rendered


def lookup_result() -> Task:
    name = f"{as_text(pin()['asset'])}.tar.xz"
    return {
        "name": name,
        "browser_download_url": f"https://downloads.example.test/assets/77/{name}",
        "digest": f"sha256:{hashlib.sha256(b'weaver archive').hexdigest()}",
    }


def facts() -> dict[str, Json]:
    variables: dict[str, Json] = {
        "devbox_packages": {"weaver": pin()},
        "devbox_gh_release_asset": lookup_result(),
    }
    for fact in module(find("resolve paths"), "ansible.builtin.set_fact").items():
        variables[fact[0]] = render(fact[1], **variables)
    return variables


class TestPin:
    def test_the_pin_is_the_release_and_nothing_else(self) -> None:
        assert set(pin()) == {"repository", "version", "asset"}

    def test_the_pin_is_well_formed(self) -> None:
        release = pin()

        assert re.fullmatch(r"[\w.-]+/[\w.-]+", as_text(release["repository"]))
        assert re.fullmatch(r"\d+\.\d+\.\d+", as_text(release["version"]))
        assert re.fullmatch(r"[A-Za-z0-9._-]+", as_text(release["asset"]))

    def test_the_asset_is_the_archive_stem_the_install_adds_its_extension_to(self) -> None:
        assert not as_text(pin()["asset"]).endswith(".tar.xz")

    def test_no_task_reads_a_digest_from_the_pin(self) -> None:
        assert "weaver.sha256" not in json.dumps(tasks())


class TestLookup:
    def test_the_lookup_asks_for_the_pinned_tag_and_the_archive_name(self) -> None:
        include = find("look up the release asset")
        variables = facts()

        asked = {key: render(value, **variables) for key, value in as_map(include["vars"]).items()}

        assert asked == {
            "devbox_gh_release_repository": pin()["repository"],
            "devbox_gh_release_tag": f"v{as_text(pin()['version'])}",
            "devbox_gh_release_asset_name": f"{as_text(pin()['asset'])}.tar.xz",
        }

    def test_the_lookup_includes_the_shared_resolver(self) -> None:
        include = find("look up the release asset")

        assert include["ansible.builtin.include_tasks"] == RESOLVER_FILE

    def test_the_lookup_precedes_the_download_and_follows_the_facts_it_reads(self) -> None:
        assert (
            index("resolve paths")
            < index("look up the release asset")
            < index("Download Weaver")
            < index("unpack the archive")
            < index("link the pinned binary")
        )


class TestDownload:
    def download(self) -> Task:
        return module(find("Download Weaver"), "ansible.builtin.get_url")

    def test_it_fetches_the_url_the_lookup_reported(self) -> None:
        assert render(self.download()["url"], **facts()) == lookup_result()["browser_download_url"]

    def test_it_checks_exactly_the_digest_the_lookup_reported(self) -> None:
        assert render(self.download()["checksum"], **facts()) == lookup_result()["digest"]

    def test_the_archive_lands_in_the_version_directory_under_the_name_that_was_looked_up(
        self,
    ) -> None:
        version = as_text(pin()["version"])
        root = f"{HOME}/.local/share/weaver"

        dest = render(self.download()["dest"], **facts())

        assert dest == f"{root}/{version}/{lookup_result()['name']}"

    def test_the_unpack_reads_the_file_the_download_wrote(self) -> None:
        variables = facts()
        words = [render(word, **variables) for word in argv(find("unpack the archive"))]

        assert words[2] == render(self.download()["dest"], **variables)
        assert words[4] == str(Path(as_text(words[2])).parent)

    def test_the_version_directory_exists_before_the_download(self) -> None:
        assert index("create the version directory") < index("Download Weaver")
