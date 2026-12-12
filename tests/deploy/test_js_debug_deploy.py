"""Contract of the js-debug install: pinned by release version, verified against GitHub's digest.

`devbox_packages.js_debug` carries the release (`repository`, `version`) and no checksum
and no asset name; install_js_debug.yml derives the asset `js-debug-dap-v<version>.tar.gz`,
looks it up through resolve_github_release_asset.yml and downloads exactly the URL and
checks exactly the digest that lookup reported. The tasks' Jinja is rendered with
Ansible's own `Templar` against a modelled lookup result. The path the Neovim config runs
has to be the file the install unpacks and links.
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
INSTALL = ROOT / "roles/devbox/tasks/darwin/install_js_debug.yml"
MAIN_DARWIN = ROOT / "roles/devbox/tasks/main_darwin.yml"
PACKAGES = ROOT / "roles/devbox/defaults/main/packages.yml"
PLUGINS = ROOT / "roles/devbox/files/.config/nvim/lua/plugins.lua"
RESOLVER_FILE: Final = "{{ role_path }}/tasks/darwin/resolve_github_release_asset.yml"
HOME: Final = "/Users/tester"
HOME_LOOKUP: Final = "lookup('ansible.builtin.env', 'HOME')"
SERVER: Final = "js-debug/src/dapDebugServer.js"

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
    return as_map(as_map(as_map(loaded)["devbox_packages"])["js_debug"])


def version() -> str:
    return as_text(pin()["version"])


def asset_name() -> str:
    return f"js-debug-dap-v{version()}.tar.gz"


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
    name = asset_name()
    return {
        "name": name,
        "browser_download_url": f"https://downloads.example.test/assets/77/{name}",
        "digest": f"sha256:{hashlib.sha256(b'js-debug archive').hexdigest()}",
    }


def facts() -> dict[str, Json]:
    variables: dict[str, Json] = {
        "devbox_packages": {"js_debug": pin()},
        "devbox_gh_release_asset": lookup_result(),
    }
    for fact in module(find("resolve paths"), "ansible.builtin.set_fact").items():
        variables[fact[0]] = render(fact[1], **variables)
    return variables


def download_dest() -> str:
    return as_text(
        render(module(find("Download js-debug"), "ansible.builtin.get_url")["dest"], **facts())
    )


def creates() -> str:
    return as_text(
        render(module(find("unpack the archive"), "ansible.builtin.command")["creates"], **facts())
    )


def link() -> Task:
    return module(find("point current"), "ansible.builtin.file")


def neovim_server_path() -> str:
    text = PLUGINS.read_text(encoding="utf-8")
    found = re.findall(r'vim\.fn\.expand\(\s*"(~/[^"]*dapDebugServer\.js)"\s*\)', text)
    assert len(found) == 1, f"expected one dapDebugServer.js path in plugins.lua, got {found}"
    return found[0].replace("~", HOME, 1)


class TestPin:
    def test_the_pin_is_the_release_and_nothing_else(self) -> None:
        assert set(pin()) == {"repository", "version"}

    def test_the_pin_is_well_formed(self) -> None:
        release = pin()

        assert as_text(release["repository"]) == "microsoft/vscode-js-debug"
        assert re.fullmatch(r"\d+\.\d+\.\d+", as_text(release["version"]))

    def test_no_task_reads_a_digest_from_the_pin(self) -> None:
        assert "js_debug.sha256" not in json.dumps(tasks())


class TestLookup:
    def test_the_lookup_asks_for_the_pinned_tag_and_the_derived_archive_name(self) -> None:
        include = find("look up the release asset")
        variables = facts()

        asked = {key: render(value, **variables) for key, value in as_map(include["vars"]).items()}

        assert asked == {
            "devbox_gh_release_repository": pin()["repository"],
            "devbox_gh_release_tag": f"v{version()}",
            "devbox_gh_release_asset_name": asset_name(),
        }

    def test_the_lookup_includes_the_shared_resolver(self) -> None:
        include = find("look up the release asset")

        assert include["ansible.builtin.include_tasks"] == RESOLVER_FILE

    def test_the_lookup_precedes_the_download_and_follows_the_facts_it_reads(self) -> None:
        assert (
            index("resolve paths")
            < index("look up the release asset")
            < index("Download js-debug")
            < index("unpack the archive")
            < index("point current")
        )


class TestDownload:
    def download(self) -> Task:
        return module(find("Download js-debug"), "ansible.builtin.get_url")

    def test_it_fetches_the_url_the_lookup_reported(self) -> None:
        assert render(self.download()["url"], **facts()) == lookup_result()["browser_download_url"]

    def test_it_checks_exactly_the_digest_the_lookup_reported(self) -> None:
        assert render(self.download()["checksum"], **facts()) == lookup_result()["digest"]

    def test_the_archive_lands_in_the_version_directory_under_the_name_that_was_looked_up(
        self,
    ) -> None:
        root = f"{HOME}/.local/share/js-debug"

        assert download_dest() == f"{root}/{version()}/{lookup_result()['name']}"

    def test_the_unpack_reads_the_file_the_download_wrote_into_the_version_directory(self) -> None:
        variables = facts()
        words = [render(word, **variables) for word in argv(find("unpack the archive"))]

        assert words[0] == "/usr/bin/tar"
        assert words[2] == download_dest()
        assert words[4] == str(Path(download_dest()).parent)

    def test_the_version_directory_exists_before_the_download(self) -> None:
        assert index("create the version directory") < index("Download js-debug")


class TestServerPath:
    def test_the_unpack_is_skipped_only_once_the_dap_server_is_in_the_version_directory(
        self,
    ) -> None:
        assert creates() == f"{HOME}/.local/share/js-debug/{version()}/{SERVER}"

    def test_the_layout_assertion_checks_the_same_file_the_unpack_creates(self) -> None:
        stat = module(find("require the DAP server"), "ansible.builtin.stat")

        assert render(stat["path"], **facts()) == creates()

    def test_the_layout_assertion_is_skipped_only_in_check_mode(self) -> None:
        assertion = find("fail when the release layout changed")

        assert assertion["when"] == "not ansible_check_mode"
        assert module(assertion, "ansible.builtin.assert")["that"] == (
            "devbox_js_debug_server.stat.exists"
        )

    def test_current_links_to_the_pinned_version_directory(self) -> None:
        variables = facts()

        assert link()["state"] == "link"
        assert render(link()["src"], **variables) == f"{HOME}/.local/share/js-debug/{version()}"
        assert render(link()["dest"], **variables) == f"{HOME}/.local/share/js-debug/current"

    def test_the_path_neovim_runs_is_the_server_the_install_creates_seen_through_current(
        self,
    ) -> None:
        variables = facts()
        through_link = f"{render(link()['dest'], **variables)}/{SERVER}"
        through_version = f"{render(link()['src'], **variables)}/{SERVER}"

        assert neovim_server_path() == through_link
        assert creates() == through_version


class TestMainDarwin:
    def test_the_install_is_included_in_the_darwin_flow_without_a_condition(self) -> None:
        loaded: Json = yaml.safe_load(MAIN_DARWIN.read_text(encoding="utf-8"))
        entries = [
            as_map(entry)
            for entry in as_list(loaded)
            if as_map(entry).get("ansible.builtin.include_tasks") == "darwin/install_js_debug.yml"
        ]

        assert len(entries) == 1
        assert "when" not in entries[0]


class TestNeovimConfig:
    def lua(self) -> str:
        return PLUGINS.read_text(encoding="utf-8")

    def test_the_source_build_of_the_adapter_is_gone(self) -> None:
        text = self.lua()

        assert "microsoft/vscode-js-debug" not in text
        assert "dap-vscode-js" not in text
        assert "gulp" not in text

    def test_both_adapters_run_the_server_with_node_and_the_chosen_port(self) -> None:
        text = self.lua()

        assert 'ipairs({ "pwa-node", "pwa-chrome" })' in text
        assert re.search(r'command = "node",\s*args = \{ js_debug_server, "\$\{port\}" \}', text)
        assert 'port = "${port}"' in text

    def test_the_adapters_are_registered_only_when_the_server_file_is_readable(self) -> None:
        text = self.lua()
        guard = text.index("vim.fn.filereadable(js_debug_server) == 1")

        assert guard < text.index("dap.adapters[adapter]")
        assert guard < text.index("dap.configurations[lang]")
