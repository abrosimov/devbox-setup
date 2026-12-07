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
