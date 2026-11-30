"""Lean AI mode: what the work profile deploys to Claude Code instead of the full set.

The mode is one variable (`devbox_ai_lean`) read in three places: the rsync of
agents/skills/commands, the delegation section of ~/.claude/CLAUDE.md and the hooks block
of settings.json. These tests pin each of them for both values, so a profile cannot end up
with the lean rules but the full hooks, or the reverse.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import cast

import pytest
import yaml
from ai_config import (
    ConfigurationFormat,
    build_repository_document,
    load_template_variables,
    snapshot_mapping,
)
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
TASKS = ROLE / "tasks/install_configs.yml"
CLAUDE_DIR = ROLE / "files/dot_claude"
AI_DIR = ROLE / "files/dot_ai"
SETTINGS = CLAUDE_DIR / "settings.json.j2"
PLACEHOLDER = "<!-- delegation-rules -->"
PIPELINE_HOOKS = (
    "pre_edit_file_ownership_guard.py",
    "pre_plan_code_guard.py",
    "pre_write_completion_gate.py",
)
FILTETREE_LOOKUP = "query('community.general.filetree', role_path ~ '/local/.claude/' ~ item)"

type Tree = dict[str, object]


def defaults() -> Tree:
    return cast("Tree", yaml.safe_load((ROLE / "defaults/main/core.yml").read_text("utf-8")))


def exclusions() -> dict[str, list[str]]:
    return cast("dict[str, list[str]]", defaults()["devbox_ai_lean_exclude"])


def deployed_name(kind: str, entry: str) -> str:
    return f"{entry}/" if kind == "skills" else f"{entry}.md"


def render_settings(profile: str, tmp_path: Path, *, lean: bool) -> Tree:
    claude = tmp_path / ".claude"
    claude.mkdir(exist_ok=True)
    (claude / "CLAUDE.md").write_text("rules\n", encoding="utf-8")
    variables = dict(load_template_variables(REPO_ROOT, profile, home=tmp_path))
    variables["devbox_ai_lean"] = lean
    document = build_repository_document(SETTINGS.read_bytes(), ConfigurationFormat.JSON, variables)
    return cast("Tree", snapshot_mapping(document.rendered))


def hook_commands(settings: Tree) -> list[str]:
    events = cast("dict[str, list[dict[str, list[dict[str, str]]]]]", settings["hooks"])
    return [
        hook["command"]
        for entries in events.values()
        for entry in entries
        for hook in entry["hooks"]
    ]


def sync_options(item: str, *, lean: bool) -> list[str]:
    """The `rsync_opts` expression of the Claude dot_ai sync, rendered by Ansible itself.

    The collection that provides `filetree` is not installed in the test environment, and
    its result (the entries a local overlay places in the directory) is not what is under
    test, so the lookup is replaced with one overlay entry.
    """
    tasks = cast("list[Tree]", yaml.safe_load(TASKS.read_text("utf-8")))
    task = next(
        t
        for t in tasks
        if str(t.get("name", "")).startswith("Sync shared AI directories (dot_ai) to Claude")
    )
    expression = cast("Tree", task["ansible.posix.synchronize"])["rsync_opts"]
    assert isinstance(expression, str)
    assert FILTETREE_LOOKUP in expression
    expression = expression.replace(FILTETREE_LOOKUP, "[{'path': 'local_entry'}]")
    variables = {
        "item": item,
        "devbox_ai_lean": lean,
        "devbox_ai_lean_exclude": exclusions(),
    }
    rendered = Templar(loader=DataLoader(), variables=variables).template(
        trust_as_template(expression)
    )
    assert isinstance(rendered, list)
    return [str(option) for option in rendered]


class TestExclusionLists:
    @pytest.mark.parametrize("kind", ["agents", "commands", "skills"])
    def test_every_excluded_entry_exists(self, kind: str) -> None:
        for entry in exclusions()[kind]:
            path = AI_DIR / kind / (entry if kind == "skills" else f"{entry}.md")
            assert path.exists(), f"{kind}/{entry} is excluded but does not exist"

    @pytest.mark.parametrize("kind", ["agents", "commands", "skills"])
    def test_lists_are_sorted_and_unique(self, kind: str) -> None:
        entries = exclusions()[kind]

        assert entries == sorted(set(entries))

    def test_lean_rules_name_nothing_that_is_not_deployed(self) -> None:
        """The lean rules tell the model which agents and skills to use."""
        text = (CLAUDE_DIR / "CLAUDE_DELEGATION_LEAN.md").read_text("utf-8")
        referenced = set(re.findall(r"`([a-z][a-z0-9-]*)`", text)) | set(
            re.findall(r"/(techne-[a-z-]+)", text)
        )
        removed: set[str] = set(exclusions()["commands"]) | set(exclusions()["skills"])
        for entry in exclusions()["agents"]:
            frontmatter = (AI_DIR / "agents" / f"{entry}.md").read_text("utf-8")
            match = re.search(r"^name:\s*(\S+)", frontmatter, re.MULTILINE)
            assert match is not None
            removed.add(match.group(1))

        assert referenced & removed == set()


class TestRootRules:
    def test_adapter_carries_one_placeholder_and_no_delegation_rules(self) -> None:
        adapter = (CLAUDE_DIR / "CLAUDE_ADAPTER.md").read_text("utf-8")

        assert adapter.count(PLACEHOLDER) == 1
        assert "Changes go through the agent" not in adapter

    def test_full_and_lean_sections_are_the_only_two_fillings(self) -> None:
        full = (CLAUDE_DIR / "CLAUDE_DELEGATION.md").read_text("utf-8")
        lean = (CLAUDE_DIR / "CLAUDE_DELEGATION_LEAN.md").read_text("utf-8")

        assert full.startswith("## Changes go through the agent that owns them")
        assert lean.startswith("## Working without the agent pipeline")
        assert "/techne-implement" not in lean

    def test_task_picks_the_section_by_the_lean_switch(self) -> None:
        task_text = TASKS.read_text("utf-8")

        assert (
            "'CLAUDE_DELEGATION_LEAN.md' if devbox_ai_lean else 'CLAUDE_DELEGATION.md'" in task_text
        )
        # The assembly test of the codex assets reads the adapter path from this task.
        assert task_text.index("USER_AUTHORITY_PROTOCOL.md") < task_text.index("CLAUDE_ADAPTER.md")


class TestSync:
    @pytest.mark.parametrize("item", ["agents", "commands", "skills"])
    def test_full_mode_only_protects_overlay_entries(self, item: str) -> None:
        assert sync_options(item, lean=False) == ["--filter=P_/local_entry"]

    @pytest.mark.parametrize("item", ["agents", "commands", "skills"])
    def test_lean_mode_protects_first_then_excludes_and_deletes_them(self, item: str) -> None:
        options = sync_options(item, lean=True)
        excludes = [f"--exclude=/{deployed_name(item, entry)}" for entry in exclusions()[item]]

        assert options == ["--filter=P_/local_entry", *excludes, "--delete-excluded"]


class TestSettings:
    @pytest.mark.parametrize("lean", [True, False])
    def test_pipeline_hooks_run_only_in_full_mode(self, tmp_path: Path, *, lean: bool) -> None:
        commands = hook_commands(render_settings("work", tmp_path, lean=lean))

        for script in PIPELINE_HOOKS:
            assert any(command.endswith(script) for command in commands) is (not lean)

    def test_guards_that_are_not_pipeline_specific_stay_in_lean_mode(self, tmp_path: Path) -> None:
        commands = " ".join(hook_commands(render_settings("work", tmp_path, lean=True)))

        for script in (
            "bash_decision_gate.py",
            "pre_write_existing_guard.py",
            "langfuse_trace_hook.py",
        ):
            assert script in commands

    @pytest.mark.parametrize("lean", [True, False])
    def test_the_item_marker_never_reaches_a_rendered_file(
        self, tmp_path: Path, *, lean: bool
    ) -> None:
        rendered = json.dumps(render_settings("work", tmp_path, lean=lean))

        assert "_when" not in rendered
        assert "@omit" not in rendered

    def test_lean_mode_removes_exactly_the_pipeline_hooks(self, tmp_path: Path) -> None:
        full = hook_commands(render_settings("work", tmp_path, lean=False))
        lean = hook_commands(render_settings("work", tmp_path, lean=True))
        removed = [command for command in full if command not in lean]

        assert sorted(command.rsplit("/", 1)[-1] for command in removed) == sorted(
            [
                "pre_edit_file_ownership_guard.py",
                "pre_plan_code_guard.py",
                "pre_plan_code_guard.py",
                "pre_plan_code_guard.py",
                "pre_write_completion_gate.py",
            ]
        )
        assert [command for command in full if command in lean] == lean


class TestProfiles:
    def test_work_is_lean_with_superpowers_and_telemetry_off_for_it(self, tmp_path: Path) -> None:
        variables = load_template_variables(REPO_ROOT, "work")
        settings = render_settings("work", tmp_path, lean=True)
        env = cast("dict[str, str]", settings["env"])
        plugins = cast("dict[str, bool]", settings["enabledPlugins"])

        assert variables["devbox_ai_lean"] is True
        assert variables["devbox_superpowers_enabled"] is True
        assert {"name": "superpowers", "marketplace": "claude-plugins-official"} in cast(
            "list[dict[str, str]]", variables["devbox_extra_claude_plugins"]
        )
        assert plugins["superpowers@claude-plugins-official"] is True
        assert env["SUPERPOWERS_DISABLE_TELEMETRY"] == "1"

    def test_personal_keeps_the_full_set_without_superpowers(self, tmp_path: Path) -> None:
        variables = load_template_variables(REPO_ROOT, "personal")
        settings = render_settings("personal", tmp_path, lean=False)

        assert variables["devbox_ai_lean"] is False
        assert variables["devbox_superpowers_enabled"] is False
        assert "superpowers@claude-plugins-official" not in cast(
            "dict[str, bool]", settings["enabledPlugins"]
        )
        assert "SUPERPOWERS_DISABLE_TELEMETRY" not in cast("dict[str, str]", settings["env"])

    def test_work_telemetry_still_goes_to_the_local_edge(self, tmp_path: Path) -> None:
        """Lean mode must not touch the edge wiring; only Langfuse skill access is per profile."""
        env = cast("dict[str, str]", render_settings("work", tmp_path, lean=True)["env"])

        assert env["OTEL_EXPORTER_OTLP_ENDPOINT"] == "http://localhost:4317"
        assert env["CC_LANGFUSE_BASE_URL"] == "http://127.0.0.1:14318"
