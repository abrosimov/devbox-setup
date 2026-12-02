"""Deployment contract for ~/.hammerspoon: one entry changes per deploy, whatever the change.

Hammerspoon reloads on any change under ~/.hammerspoon (the ReloadConfiguration Spoon), so the
playbook copies the modules into a release directory named by their content, outside
~/.hammerspoon, and swaps the `modules` symlink onto it in one rename. The tests run the real
task block with ansible against a throwaway dotfiles root.

The SpoonInstall download needs the network. The destination is seeded with a fixture whose
sha256 is the pin the playbook is given, so get_url takes its "already there and matching" path;
the URL it would fetch and the pin are checked statically.
"""

from __future__ import annotations

import copy
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Final, cast

import pytest
import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

type Doc = dict[str, object]
type Snapshot = dict[str, tuple[int, int, str | None]]

ROOT: Final = Path(__file__).resolve().parents[2]
ROLE: Final = ROOT / "roles/devbox"
INSTALL_CONFIGS: Final = ROLE / "tasks/install_configs.yml"
PACKAGES: Final = ROLE / "defaults/main/packages.yml"
HAMMERSPOON: Final = ROLE / "files/.hammerspoon"
BLOCK: Final = "Deploy the Hammerspoon configuration"
INIT_TASK: Final = "Deploy the Hammerspoon init.lua"
DOWNLOAD: Final = "Install SpoonInstall from the pinned commit"
SWAP: Final = "Rename the staged link over the live one"
STAGE: Final = "Stage the next modules link"
SWAP_BLOCK: Final = "Swap the live modules link onto the release"
SPOON_INSTALL: Final = b"-- SpoonInstall fixture\n"
RELEASE_NAME: Final = re.compile(r"[0-9a-f]{16}")

on_macos = pytest.mark.skipif(
    sys.platform != "darwin", reason="the swap uses BSD `mv -h`; the block only runs on Darwin"
)


def _tasks(path: Path) -> list[Doc]:
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return loaded


def _block() -> Doc:
    return next(task for task in _tasks(INSTALL_CONFIGS) if task.get("name") == BLOCK)


def _inner(name: str) -> Doc:
    return next(task for task in cast("list[Doc]", _block()["block"]) if task["name"] == name)


def _spoon_install_pin() -> Doc:
    defaults = yaml.safe_load(PACKAGES.read_text(encoding="utf-8"))
    return cast("Doc", defaults["devbox_packages"]["hammerspoon_spoon_install"])


def _render(template: object, **context: object) -> str:
    env = Environment(
        undefined=StrictUndefined, autoescape=select_autoescape(default_for_string=False)
    )
    return env.from_string(str(template)).render(**context)


def _ansible() -> str:
    sibling = Path(sys.executable).parent / "ansible-playbook"
    return str(sibling) if sibling.exists() else "ansible-playbook"


def _modules_of(directory: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(directory.iterdir()) if path.is_file()}


def _snapshot(directory: Path) -> Snapshot:
    entries: Snapshot = {}
    for current, names, files in os.walk(directory):
        for name in [*names, *files]:
            path = Path(current) / name
            status = path.lstat()
            target = str(path.readlink()) if path.is_symlink() else None
            entries[str(path.relative_to(directory))] = (status.st_ino, status.st_mtime_ns, target)
    return entries


def _changed_entries(before: Snapshot, after: Snapshot) -> set[str]:
    return {key for key in before.keys() | after.keys() if before.get(key) != after.get(key)}


def _statuses(stdout: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    pattern = re.compile(
        r"^TASK \[(?P<name>.+?)\] \*+\n(?P<body>.*?)(?=^TASK \[|^PLAY RECAP|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    for task in pattern.finditer(stdout):
        found[task["name"]] = re.findall(
            r"^(ok|changed|skipping|failed|fatal): \[localhost\]", task["body"], re.MULTILINE
        )
    return found


class Deployment:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.role = ROLE
        self.home = root / "home dir"
        self.hammerspoon = self.home / ".hammerspoon"
        self.link = self.hammerspoon / "modules"
        self.share = Path(os.path.realpath(self.home)) / ".local/share/hammerspoon"
        self.releases = self.share / "modules"
        self.staged = self.share / "modules.next"
        spoon = self.hammerspoon / "Spoons/SpoonInstall.spoon/init.lua"
        spoon.parent.mkdir(parents=True)
        spoon.write_bytes(SPOON_INSTALL)
        self.stdout = ""

    @property
    def modules_source(self) -> Path:
        return self.role / "files/.hammerspoon/modules"

    def own_role(self) -> None:
        self.role = self.root / "role"
        shutil.copytree(HAMMERSPOON, self.role / "files/.hammerspoon")

    def release(self) -> Path:
        assert self.link.is_symlink(), "modules is not a symlink"
        return self.link.readlink()

    def run(self, *, check: bool = False) -> subprocess.CompletedProcess[str]:
        pin = copy.deepcopy(_spoon_install_pin())
        pin["sha256"] = hashlib.sha256(SPOON_INSTALL).hexdigest()
        play = {
            "hosts": "localhost",
            "connection": "local",
            "gather_facts": False,
            "vars": {
                "ansible_python_interpreter": sys.executable,
                "ansible_facts": {"os_family": "Darwin", "env": {"HOME": str(self.home)}},
                "devbox_paths": {"dotfiles_root_dir": str(self.home)},
                "devbox_packages": {"hammerspoon_spoon_install": pin},
                "role_path": str(self.role),
            },
            "tasks": [_block()],
        }
        playbook = self.root / "playbook.yml"
        playbook.write_text(yaml.safe_dump([play]), encoding="utf-8")
        environment = os.environ.copy()
        environment.update(
            {
                "ANSIBLE_LOCAL_TEMP": str(self.root / "ansible-local"),
                "ANSIBLE_REMOTE_TEMP": str(self.root / "ansible-remote"),
                "ANSIBLE_NOCOLOR": "1",
            }
        )
        done = subprocess.run(
            [_ansible(), "-i", "localhost,", str(playbook), *(["--check"] if check else [])],
            capture_output=True,
            text=True,
            timeout=180,
            env=environment,
            cwd=self.root,
            check=False,
        )
        self.stdout = done.stdout + done.stderr
        return done

    def deploy(self) -> dict[str, list[str]]:
        done = self.run()
        assert done.returncode == 0, done.stdout + done.stderr
        return _statuses(done.stdout)

    def recap_changed(self) -> int:
        match = re.search(r"changed=(\d+)", self.stdout)
        assert match, self.stdout
        return int(match.group(1))


@pytest.fixture
def deployment(tmp_path: Path) -> Deployment:
    return Deployment(tmp_path)


class TestRepositoryLayout:
    def test_hammerspoon_is_no_longer_copied_by_the_dotfile_directories_loop(self) -> None:
        loop = next(
            task
            for task in _tasks(INSTALL_CONFIGS)
            if task.get("name") == "Deploy dotfile directories"
        )

        assert ".hammerspoon" not in cast("list[str]", loop["loop"])

    def test_the_removed_files_are_gone_and_the_new_ones_exist(self) -> None:
        assert not (HAMMERSPOON / "modules/reload_watcher.lua").exists()
        assert not (HAMMERSPOON / "Spoons").exists()
        assert (HAMMERSPOON / "modules/main.lua").is_file()
        assert (HAMMERSPOON / "init.lua").is_file()

    def test_the_block_runs_only_on_darwin(self) -> None:
        assert _block()["when"] == "ansible_facts['os_family'] == 'Darwin'"

    def test_init_lua_is_deployed_last_so_the_modules_it_loads_are_already_there(self) -> None:
        names = [str(task["name"]) for task in cast("list[Doc]", _block()["block"])]

        assert names[-1] == INIT_TASK
        assert names.index(INIT_TASK) > names.index(SWAP_BLOCK)

    def test_the_link_is_staged_outside_the_watched_directory(self) -> None:
        block_vars = cast("Doc", _block()["vars"])

        assert ".hammerspoon" not in str(block_vars["devbox_hammerspoon_share_dir"])
        assert str(block_vars["devbox_hammerspoon_next_link"]).startswith(
            "{{ devbox_hammerspoon_share_dir }}/"
        )


class TestSpoonInstallPin:
    def test_the_commit_and_the_checksum_are_full_length_hashes(self) -> None:
        pin = _spoon_install_pin()

        assert re.fullmatch(r"[0-9a-f]{40}", str(pin["commit"]))
        assert re.fullmatch(r"[0-9a-f]{64}", str(pin["sha256"]))

    def test_the_url_names_the_pinned_commit_of_the_pinned_repository(self) -> None:
        pin = _spoon_install_pin()
        get_url = cast("Doc", _inner(DOWNLOAD)["ansible.builtin.get_url"])

        url = _render(get_url["url"], devbox_hammerspoon_spoon_install=pin)

        assert url == (
            f"https://raw.githubusercontent.com/{pin['repository']}/{pin['commit']}"
            "/Source/SpoonInstall.spoon/init.lua"
        )

    def test_the_download_is_verified_against_the_pinned_checksum(self) -> None:
        pin = _spoon_install_pin()
        get_url = cast("Doc", _inner(DOWNLOAD)["ansible.builtin.get_url"])

        checksum = _render(get_url["checksum"], devbox_hammerspoon_spoon_install=pin)

        assert checksum == f"sha256:{pin['sha256']}"


@pytest.mark.integration
@on_macos
class TestDeploy:
    def test_the_first_run_over_a_legacy_modules_directory_ends_with_a_link_to_a_release(
        self, deployment: Deployment
    ) -> None:
        deployment.link.mkdir()
        (deployment.link / "reload_watcher.lua").write_text("-- stale\n", encoding="utf-8")
        (deployment.link / "bar.lua").write_text("-- stale bar\n", encoding="utf-8")
        (deployment.hammerspoon / "init.lua").write_text("-- old init\n", encoding="utf-8")

        deployment.deploy()

        release = deployment.release()
        assert release.parent == deployment.releases
        assert RELEASE_NAME.fullmatch(release.name)
        assert _modules_of(deployment.link) == _modules_of(deployment.modules_source)
        assert "reload_watcher.lua" not in _modules_of(release)
        assert (deployment.hammerspoon / "init.lua").read_bytes() == (
            HAMMERSPOON / "init.lua"
        ).read_bytes()
        assert [path.name for path in deployment.releases.iterdir()] == [release.name]
        assert not os.path.lexists(deployment.staged)

    def test_the_first_run_on_a_machine_without_a_modules_entry_works_too(
        self, deployment: Deployment
    ) -> None:
        deployment.deploy()

        assert _modules_of(deployment.link) == _modules_of(deployment.modules_source)
        assert (deployment.hammerspoon / "Spoons/SpoonInstall.spoon/init.lua").read_bytes() == (
            SPOON_INSTALL
        )

    def test_a_second_identical_run_does_not_swap_the_link(self, deployment: Deployment) -> None:
        deployment.deploy()
        target = deployment.link.readlink()
        inode = deployment.link.lstat().st_ino
        before = _snapshot(deployment.hammerspoon)

        statuses = deployment.deploy()

        assert statuses[STAGE] == ["skipping"]
        assert statuses[SWAP] == ["skipping"]
        assert deployment.link.readlink() == target
        assert deployment.link.lstat().st_ino == inode
        assert _snapshot(deployment.hammerspoon) == before
        assert deployment.recap_changed() == 0

    def test_a_changed_module_set_produces_a_new_release_and_removes_the_old_one(
        self, deployment: Deployment
    ) -> None:
        deployment.own_role()
        deployment.deploy()
        old = deployment.release()
        (deployment.modules_source / "extra.lua").write_text("return {}\n", encoding="utf-8")

        statuses = deployment.deploy()

        new = deployment.release()
        assert new != old
        assert RELEASE_NAME.fullmatch(new.name)
        assert statuses[SWAP] == ["changed"]
        assert not old.exists()
        assert [path.name for path in deployment.releases.iterdir()] == [new.name]
        assert _modules_of(deployment.link) == _modules_of(deployment.modules_source)
        assert "extra.lua" in _modules_of(deployment.link)
        assert not os.path.lexists(deployment.staged)

    def test_a_changed_module_changes_no_other_entry_under_hammerspoon(
        self, deployment: Deployment
    ) -> None:
        deployment.own_role()
        deployment.deploy()
        before = _snapshot(deployment.hammerspoon)
        bar = deployment.modules_source / "bar.lua"
        bar.write_text(bar.read_text(encoding="utf-8") + "\n-- edited\n", encoding="utf-8")

        deployment.deploy()

        assert _changed_entries(before, _snapshot(deployment.hammerspoon)) == {"modules"}

    def test_a_removed_module_gives_a_new_release_without_it(self, deployment: Deployment) -> None:
        deployment.own_role()
        deployment.deploy()
        old = deployment.release()
        (deployment.modules_source / "hyper.lua").unlink()

        deployment.deploy()

        assert deployment.release() != old
        assert "hyper.lua" not in _modules_of(deployment.link)

    def test_a_changed_init_lua_changes_no_other_entry_under_hammerspoon(
        self, deployment: Deployment
    ) -> None:
        deployment.own_role()
        deployment.deploy()
        before = _snapshot(deployment.hammerspoon)
        init = deployment.role / "files/.hammerspoon/init.lua"
        init.write_text(init.read_text(encoding="utf-8") + "\n-- edited\n", encoding="utf-8")

        statuses = deployment.deploy()

        assert _changed_entries(before, _snapshot(deployment.hammerspoon)) == {"init.lua"}
        assert statuses[SWAP] == ["skipping"]

    def test_every_superseded_release_is_removed_and_only_the_current_one_stays(
        self, deployment: Deployment
    ) -> None:
        for name in ("0123456789abcdef", "fedcba9876543210"):
            stale = deployment.releases / name
            stale.mkdir(parents=True)
            (stale / "bar.lua").write_text("-- stale\n", encoding="utf-8")

        deployment.deploy()

        assert [path.name for path in deployment.releases.iterdir()] == [deployment.release().name]

    @pytest.mark.parametrize("kind", ["foreign-directory", "dangling"])
    def test_a_live_link_that_points_elsewhere_is_moved_onto_the_release(
        self, deployment: Deployment, kind: str
    ) -> None:
        foreign = deployment.root / "foreign"
        if kind == "foreign-directory":
            foreign.mkdir()
            (foreign / "keep.lua").write_text("-- not ours\n", encoding="utf-8")
        deployment.link.symlink_to(foreign)

        deployment.deploy()

        assert deployment.release().parent == deployment.releases
        assert _modules_of(deployment.link) == _modules_of(deployment.modules_source)
        if kind == "foreign-directory":
            assert (foreign / "keep.lua").read_text(encoding="utf-8") == "-- not ours\n"

    def test_a_staged_link_left_by_an_interrupted_run_is_replaced_and_not_followed(
        self, deployment: Deployment
    ) -> None:
        interrupted = deployment.root / "interrupted"
        interrupted.mkdir()
        (interrupted / "keep.lua").write_text("-- not ours\n", encoding="utf-8")
        deployment.share.mkdir(parents=True)
        deployment.staged.symlink_to(interrupted)

        deployment.deploy()

        assert not os.path.lexists(deployment.staged)
        assert deployment.release().parent == deployment.releases
        assert [path.name for path in interrupted.iterdir()] == ["keep.lua"]

    def test_the_release_name_depends_on_the_content_and_not_on_the_run(
        self, deployment: Deployment
    ) -> None:
        deployment.own_role()
        deployment.deploy()
        first = deployment.release().name
        extra = deployment.modules_source / "extra.lua"
        extra.write_text("return 1\n", encoding="utf-8")
        deployment.deploy()
        second = deployment.release().name
        extra.unlink()

        deployment.deploy()

        assert first != second
        assert deployment.release().name == first

    def test_a_change_in_a_nested_module_file_produces_a_new_release(
        self, deployment: Deployment
    ) -> None:
        deployment.own_role()
        nested = deployment.modules_source / "widgets/clock.lua"
        nested.parent.mkdir()
        nested.write_text("return 1\n", encoding="utf-8")
        deployment.deploy()
        old = deployment.release()
        nested.write_text("return 2\n", encoding="utf-8")

        deployment.deploy()

        assert deployment.release() != old
        assert (deployment.link / "widgets/clock.lua").read_text(encoding="utf-8") == "return 2\n"

    def test_a_check_run_writes_nothing(self, deployment: Deployment) -> None:
        before = _snapshot(deployment.home)

        done = deployment.run(check=True)

        assert done.returncode == 0, done.stdout + done.stderr
        assert _snapshot(deployment.home) == before
        assert not deployment.share.exists()
