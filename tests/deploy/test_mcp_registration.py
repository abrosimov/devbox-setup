"""MCP servers are re-registered only when their registration drifted.

`claude mcp remove` also deletes an HTTP server's OAuth tokens and client
registration from the Keychain, so removing an unchanged server on every run
forces a fresh login each time.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from ansible.plugins.filter.core import FilterModule as CoreFilters
from ansible.plugins.filter.mathstuff import FilterModule as MathFilters
from ansible.plugins.test.core import TestModule as CoreTests
from jinja2 import StrictUndefined
from jinja2.nativetypes import NativeEnvironment

REPO_ROOT = Path(__file__).resolve().parents[2]
TASKS = REPO_ROOT / "roles/devbox/tasks/apply_configs.yml"

PARSE = "Parse registered Claude Code MCP servers"
SELECT = "Select declared MCP servers whose registration differs"
REMOVE = "Remove declared MCP servers before re-registering them (user scope)"
REGISTER = "Register Claude Code MCP servers (user scope)"

type Spec = dict[str, str | list[str] | dict[str, str]]
type Servers = dict[str, Spec]
type Context = dict[str, str | Servers | list[str]]

ATLASSIAN: Spec = {"type": "http", "url": "https://mcp.atlassian.com/v2/mcp"}
DOCKER: Spec = {
    "type": "stdio",
    "command": "docker",
    "args": ["run", "--rm", "-i", "mcp/sequentialthinking"],
    "env": {},
}


def _task_names() -> list[str]:
    return [task["name"] for task in yaml.safe_load(TASKS.read_text(encoding="utf-8"))]


def _task(name: str) -> dict[str, str | dict[str, str]]:
    tasks = yaml.safe_load(TASKS.read_text(encoding="utf-8"))
    return next(task for task in tasks if task["name"] == name)


def _environment() -> NativeEnvironment:
    environment = NativeEnvironment(undefined=StrictUndefined, autoescape=False)
    for filters in (CoreFilters(), MathFilters()):
        for name, function in filters.filters().items():
            environment.filters.setdefault(name, function)
    for name, function in CoreTests().tests().items():
        environment.tests.setdefault(name, function)
    return environment


def _names(template: str, context: Context) -> list[str]:
    rendered = _environment().from_string(template).render(context)
    assert isinstance(rendered, list)
    assert all(isinstance(name, str) for name in rendered)
    return [str(name) for name in rendered]


def _loop(task_name: str) -> str:
    loop = _task(task_name)["loop"]
    assert isinstance(loop, str)
    return loop.strip()


def _plan(declared: Servers, registered: Servers) -> tuple[list[str], list[str]]:
    """Return the names the remove and register tasks would loop over."""
    context: Context = {
        "devbox_mcp_declared": json.dumps(declared),
        "devbox_mcp_registered": registered,
    }
    select_args = _task(SELECT)["ansible.builtin.set_fact"]
    assert isinstance(select_args, dict)
    context["devbox_mcp_changed"] = _names(select_args["devbox_mcp_changed"], context)
    removed = _names(_loop(REMOVE), context)
    register_keys = _loop(REGISTER).removesuffix("}}") + " | map(attribute='key') | list }}"
    return removed, _names(register_keys, context)


def test_unchanged_servers_are_neither_removed_nor_registered() -> None:
    declared: Servers = {"atlassian": ATLASSIAN, "sequentialthinking": DOCKER}

    assert _plan(declared, registered=dict(declared)) == ([], [])


def test_changed_server_is_removed_and_registered_again() -> None:
    declared: Servers = {"atlassian": ATLASSIAN, "sequentialthinking": DOCKER}
    stale: Spec = {**ATLASSIAN, "url": "https://mcp.atlassian.com/v1/sse"}

    assert _plan(declared, registered={"atlassian": stale, "sequentialthinking": DOCKER}) == (
        ["atlassian"],
        ["atlassian"],
    )


@pytest.mark.parametrize("registered", [{}, {"other": DOCKER}])
def test_missing_server_is_registered_without_a_remove(registered: Servers) -> None:
    assert _plan({"atlassian": ATLASSIAN}, registered=registered) == ([], ["atlassian"])


def test_selection_runs_between_reading_and_changing_the_registrations() -> None:
    names = _task_names()

    assert names.index(PARSE) < names.index(SELECT) < names.index(REMOVE) < names.index(REGISTER)


BUILD = "Build declared Claude Code MCP server specs"
PULL = "Pull Docker MCP server images"
DOCKER_INFO = "Check that the Docker daemon answers"
VOLUME_DIRS = "Create the host directories of Docker MCP server volumes"
DEFAULTS = REPO_ROOT / "roles/devbox/defaults/main/claude.yml"

type DockerServer = dict[
    str, str | bool | list[str] | list[dict[str, str]] | list[str | dict[str, str]] | dict[str, str]
]


def _docker_args(
    servers: list[DockerServer], extra_add_hosts: dict[str, list[str]] | None = None
) -> dict[str, list[str]]:
    """Render the build task and return each Docker server's `docker` argv."""
    build_args = _task(BUILD)["ansible.builtin.set_fact"]
    assert isinstance(build_args, dict)
    context = {
        "devbox_mcp_docker_servers": servers,
        "devbox_extra_mcp_docker_add_hosts": extra_add_hosts or {},
        "devbox_mcp_script_servers": [],
        "devbox_mcp_http_servers": [],
        "devbox_extra_mcp_http_servers": [],
    }
    rendered = _environment().from_string(build_args["devbox_mcp_declared"]).render(context)
    specs = json.loads(rendered) if isinstance(rendered, str) else rendered
    assert isinstance(specs, dict)
    return {name: spec["args"] for name, spec in specs.items()}


def test_a_server_without_hosts_or_arguments_keeps_its_argv() -> None:
    server: DockerServer = {
        "name": "sequentialthinking",
        "image": "mcp/sequentialthinking",
        "network": "none",
        "read_only": True,
    }

    assert _docker_args([server]) == {
        "sequentialthinking": [
            "run",
            "--rm",
            "-i",
            "--network=none",
            "--read-only",
            "mcp/sequentialthinking",
        ]
    }


def test_add_hosts_map_a_bare_name_to_the_host_gateway_and_keep_an_explicit_address() -> None:
    server: DockerServer = {
        "name": "browser",
        "image": "example/browser:v1",
        "add_hosts": ["app.test", {"host": "db.test", "ip": "10.0.0.5"}],
    }

    assert _docker_args([server])["browser"] == [
        "run",
        "--rm",
        "-i",
        "--add-host=app.test:host-gateway",
        "--add-host=db.test:10.0.0.5",
        "example/browser:v1",
    ]


def test_profile_add_hosts_are_appended_to_the_servers_own() -> None:
    server: DockerServer = {
        "name": "browser",
        "image": "example/browser:v1",
        "add_hosts": ["a.test"],
    }

    args = _docker_args([server], {"browser": ["b.test"], "other": ["c.test"]})["browser"]

    assert args == [
        "run",
        "--rm",
        "-i",
        "--add-host=a.test:host-gateway",
        "--add-host=b.test:host-gateway",
        "example/browser:v1",
    ]


def test_cmd_args_follow_the_image() -> None:
    server: DockerServer = {
        "name": "browser",
        "image": "example/browser:v1",
        "env": {"K": "v"},
        "cmd_args": ["--isolated", "--flag=x"],
    }

    assert _docker_args([server])["browser"] == [
        "run",
        "--rm",
        "-i",
        "-e",
        "K=v",
        "example/browser:v1",
        "--isolated",
        "--flag=x",
    ]


def test_volumes_bind_a_host_directory_before_the_image() -> None:
    server: DockerServer = {
        "name": "browser",
        "image": "example/browser:v1",
        "volumes": [{"host": "/srv/out", "container": "/home/node/output"}],
        "cmd_args": ["--output-dir=/home/node/output"],
    }

    assert _docker_args([server])["browser"] == [
        "run",
        "--rm",
        "-i",
        "--volume=/srv/out:/home/node/output",
        "example/browser:v1",
        "--output-dir=/home/node/output",
    ]


def test_a_volume_host_path_under_home_is_expanded() -> None:
    server: DockerServer = {
        "name": "browser",
        "image": "example/browser:v1",
        "volumes": [{"host": "~/.cache/out", "container": "/out"}],
    }

    args = _docker_args([server])["browser"]

    assert args[3] == f"--volume={Path.home()}/.cache/out:/out"


def _default_docker_servers() -> list[DockerServer]:
    defaults = yaml.safe_load(DEFAULTS.read_text(encoding="utf-8"))
    servers = defaults["devbox_mcp_docker_servers"]
    assert isinstance(servers, list)
    return servers


def test_playwright_image_is_pinned_and_tolerates_local_certificates() -> None:
    playwright = next(s for s in _default_docker_servers() if s["name"] == "playwright")
    image = playwright["image"]
    assert isinstance(image, str)

    repository, _, tag = image.rpartition(":")
    assert repository == "mcr.microsoft.com/playwright/mcp"
    assert tag.startswith("v")
    assert tag != "latest"
    cmd_args = playwright["cmd_args"]
    assert isinstance(cmd_args, list)
    assert cmd_args[:2] == ["--ignore-https-errors", "--isolated"]


def test_playwright_writes_its_output_files_to_a_host_directory() -> None:
    playwright = next(s for s in _default_docker_servers() if s["name"] == "playwright")
    volumes = playwright["volumes"]
    assert isinstance(volumes, list)

    (volume,) = volumes
    assert isinstance(volume, dict)
    assert volume["host"] == "~/.cache/playwright-mcp-output"
    cmd_args = playwright["cmd_args"]
    assert isinstance(cmd_args, list)
    assert f"--output-dir={volume['container']}" in cmd_args


def test_docker_volume_host_directories_exist_before_registration() -> None:
    names = _task_names()
    create = _task(VOLUME_DIRS)

    rendered = (
        _environment()
        .from_string(str(create["loop"]))
        .render({"devbox_mcp_docker_servers": _default_docker_servers()})
    )

    assert isinstance(rendered, list)
    assert [entry["host"] for entry in rendered] == ["~/.cache/playwright-mcp-output"]
    assert names.index(VOLUME_DIRS) < names.index(REGISTER)


def test_every_docker_server_image_is_pulled_once_the_daemon_answers() -> None:
    names = _task_names()
    pull = _task(PULL)

    rendered = (
        _environment()
        .from_string(str(pull["loop"]))
        .render({"devbox_mcp_docker_servers": _default_docker_servers()})
    )

    assert list(rendered) == [s["image"] for s in _default_docker_servers()]
    assert names.index(DOCKER_INFO) < names.index(PULL) < names.index(REGISTER)
    assert "devbox_docker_info.rc == 0" in pull["when"]
