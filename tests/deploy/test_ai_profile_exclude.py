"""Per-profile exclusion of agents and skills: `devbox_ai_profile_exclude`.

A profile names the shared agents and skills it does not deploy, for every engine and
independent of lean mode: personal drops the pydantic variant of the schema-first skill,
work drops the protobuf one. The Claude and Antigravity syncs turn the names into rsync
excludes, Codex loops over a shorter list, and a removal task clears what an earlier run
deployed. The Jinja of each task is rendered with Ansible's own `Templar`; the removal
tasks and the rsync filters are also run for real.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, cast

import pytest
import yaml
from ai_config import load_template_variables
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template
from behaviour_evals.parse import parse_deploy_settings

if TYPE_CHECKING:
    from collections.abc import Mapping

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
CONFIG_TASKS = ROLE / "tasks/install_configs.yml"
CODEX_TASKS = ROLE / "tasks/install_codex_configs.yml"
AI_DIR = ROLE / "files/dot_ai"
FILETREE_LOOKUP = "query('community.general.filetree', role_path ~ '/local/.claude/' ~ item)"
OVERLAY_ENTRY = "local_entry"
KINDS = ("agents", "commands", "skills")
PROFILES = ("personal", "work")
SCHEMA_FIRST_KEPT = {"personal": "schema-first-protobuf", "work": "schema-first-pydantic"}
SCHEMA_FIRST_DROPPED = {"personal": "schema-first-pydantic", "work": "schema-first-protobuf"}

CLAUDE_SYNC = "Sync shared AI directories (dot_ai) to Claude (one-way, --delete)"
AGY_SYNC = "Sync shared AI directories (dot_ai) to Antigravity (one-way)"
AGY_REMOVE = "Remove agents and skills the profile excludes from Antigravity"
CODEX_INSPECT = "Inspect managed Codex skill destinations"
CODEX_SYNC = "Sync compatible shared skills to Codex"
CODEX_REMOVE = "Remove shared skills the profile excludes from Codex"

AGY_BASE_OPTIONS = [
    "--exclude=.DS_Store",
    "--exclude=__pycache__",
    "--exclude=.venv",
    "--exclude=.hypothesis",
    "--exclude=.pytest_cache",
]

type Tree = dict[str, object]
type Exclusions = dict[str, list[str]]


def load_tasks(path: Path) -> list[Tree]:
    loaded: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return cast("list[Tree]", loaded)


def task_named(path: Path, name: str) -> Tree:
    return next(task for task in load_tasks(path) if task.get("name") == name)


def module_args(task: Tree, module: str) -> Tree:
    return cast("Tree", task[module])


def render(expression: object, **variables: object) -> object:
    assert isinstance(expression, str)
    templar = Templar(loader=DataLoader(), variables=variables)
    return templar.template(trust_as_template(expression))


def string_list(value: object) -> list[str]:
    assert isinstance(value, list)
    return [str(entry) for entry in value]


def real_variables(profile: str) -> Mapping[str, object]:
    return load_template_variables(REPO_ROOT, profile)


def profile_exclusions(profile: str) -> Exclusions:
    return cast("Exclusions", real_variables(profile)["devbox_ai_profile_exclude"])


def lean_exclusions(profile: str) -> Exclusions:
    return cast("Exclusions", real_variables(profile)["devbox_ai_lean_exclude"])


def is_lean(profile: str) -> bool:
    return cast("bool", real_variables(profile)["devbox_ai_lean"])


def claude_options(
    item: str,
    *,
    lean: bool,
    profile_exclude: Exclusions | None,
    lean_exclude: Exclusions | None = None,
    declare_profile_variable: bool = True,
) -> list[str]:
    task = task_named(CONFIG_TASKS, CLAUDE_SYNC)
    expression = module_args(task, "ansible.posix.synchronize")["rsync_opts"]
    assert isinstance(expression, str)
    assert FILETREE_LOOKUP in expression
    expression = expression.replace(FILETREE_LOOKUP, f"[{{'path': '{OVERLAY_ENTRY}'}}]")
    variables: Tree = {
        "item": item,
        "devbox_ai_lean": lean,
        "devbox_ai_lean_exclude": lean_exclude if lean_exclude is not None else {},
    }
    if declare_profile_variable:
        variables["devbox_ai_profile_exclude"] = profile_exclude
    return string_list(render(expression, **variables))


def real_claude_options(profile: str, item: str) -> list[str]:
    return claude_options(
        item,
        lean=is_lean(profile),
        profile_exclude=profile_exclusions(profile),
        lean_exclude=lean_exclusions(profile),
    )


def agy_options(item: str, profile_exclude: Exclusions, **extra: object) -> list[str]:
    task = task_named(CONFIG_TASKS, AGY_SYNC)
    expression = module_args(task, "ansible.posix.synchronize")["rsync_opts"]
    return string_list(
        render(expression, item=item, devbox_ai_profile_exclude=profile_exclude, **extra)
    )


def agy_removals(profile_exclude: Exclusions) -> list[tuple[str, str]]:
    task = task_named(CONFIG_TASKS, AGY_REMOVE)
    pairs = render(task["loop"], devbox_ai_profile_exclude=profile_exclude)
    assert isinstance(pairs, list)
    return [
        (str(cast("Tree", pair[0])["key"]), str(pair[1]))
        for pair in cast("list[list[object]]", pairs)
    ]


def agy_removal_path(kind: str, name: str, root: str) -> str:
    task = task_named(CONFIG_TASKS, AGY_REMOVE)
    path = module_args(task, "ansible.builtin.file")["path"]
    rendered = render(
        path,
        item=[{"key": kind, "value": [name]}, name],
        devbox_paths={"dotfiles_root_dir": root},
    )
    assert isinstance(rendered, str)
    return rendered.strip()


def shared_skills() -> list[str]:
    shared = yaml.safe_load((ROLE / "defaults/main/codex.yml").read_text(encoding="utf-8"))
    return string_list(shared["devbox_codex_shared_skills"])


def codex_loop(task_name: str, profile_exclude: Exclusions) -> list[str]:
    task = task_named(CODEX_TASKS, task_name)
    return string_list(
        render(
            task["loop"],
            devbox_codex_shared_skills=shared_skills(),
            devbox_ai_profile_exclude={"agents": [], "skills": [], **profile_exclude},
        )
    )


def excluded_names(options: list[str]) -> list[str]:
    names: list[str] = []
    for option in options:
        if option.startswith("--exclude=/"):
            name = option.removeprefix("--exclude=/")
            names.append(name.removesuffix("/").removesuffix(".md"))
    return names


def skills_on_disk() -> set[str]:
    return {path.name for path in (AI_DIR / "skills").iterdir() if path.is_dir()}


def schema_first_on_disk() -> set[str]:
    return {name for name in skills_on_disk() if name.startswith("schema-first-")}


class TestProfileData:
    def test_the_default_excludes_nothing(self) -> None:
        core = yaml.safe_load((ROLE / "defaults/main/core.yml").read_text(encoding="utf-8"))

        assert core["devbox_ai_profile_exclude"] == {"agents": [], "skills": []}

    def test_personal_excludes_only_the_pydantic_schema_first_skill(self) -> None:
        assert profile_exclusions("personal") == {
            "agents": [],
            "skills": ["schema-first-pydantic"],
        }

    def test_work_excludes_only_the_protobuf_schema_first_skill(self) -> None:
        assert profile_exclusions("work") == {"agents": [], "skills": ["schema-first-protobuf"]}

    def test_the_two_variants_exist_and_are_the_only_schema_first_skills(self) -> None:
        assert schema_first_on_disk() == {"schema-first-protobuf", "schema-first-pydantic"}

    @pytest.mark.parametrize("profile", PROFILES)
    def test_every_excluded_entry_exists_in_the_shared_tree(self, profile: str) -> None:
        excluded = profile_exclusions(profile)

        for skill in excluded["skills"]:
            assert (AI_DIR / "skills" / skill).is_dir(), skill
        for agent in excluded["agents"]:
            assert (AI_DIR / "agents" / f"{agent}.md").is_file(), agent

    @pytest.mark.parametrize("profile", PROFILES)
    def test_every_excluded_skill_is_one_codex_would_otherwise_receive(self, profile: str) -> None:
        for skill in profile_exclusions(profile)["skills"]:
            assert skill in shared_skills()

    @pytest.mark.parametrize("profile", PROFILES)
    def test_the_lean_choice_of_each_profile_is_untouched(self, profile: str) -> None:
        assert is_lean(profile) is (profile == "work")


class TestClaudeSync:
    @pytest.mark.parametrize("item", KINDS)
    def test_nothing_changes_when_lean_is_off_and_nothing_is_excluded(self, item: str) -> None:
        options = claude_options(item, lean=False, profile_exclude={"agents": [], "skills": []})

        assert options == [f"--filter=P_/{OVERLAY_ENTRY}"]

    @pytest.mark.parametrize("item", KINDS)
    def test_an_undeclared_variable_behaves_as_an_empty_one(self, item: str) -> None:
        options = claude_options(
            item, lean=False, profile_exclude=None, declare_profile_variable=False
        )

        assert options == [f"--filter=P_/{OVERLAY_ENTRY}"]

    def test_personal_excludes_its_skill_and_deletes_it_even_with_lean_off(self) -> None:
        personal = profile_exclusions("personal")

        assert claude_options("skills", lean=False, profile_exclude=personal) == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            "--exclude=/schema-first-pydantic/",
            "--delete-excluded",
        ]

    @pytest.mark.parametrize("item", ["agents", "commands"])
    def test_a_directory_with_nothing_to_exclude_is_left_without_delete_excluded(
        self, item: str
    ) -> None:
        personal = profile_exclusions("personal")

        assert claude_options(item, lean=False, profile_exclude=personal) == [
            f"--filter=P_/{OVERLAY_ENTRY}"
        ]

    def test_work_puts_the_lean_excludes_first_then_its_own_then_deletes_excluded(self) -> None:
        lean_exclude = lean_exclusions("work")

        options = real_claude_options("work", "skills")

        assert options == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            *[f"--exclude=/{name}/" for name in lean_exclude["skills"]],
            "--exclude=/schema-first-protobuf/",
            "--delete-excluded",
        ]

    @pytest.mark.parametrize("item", ["agents", "commands"])
    def test_work_keeps_the_lean_excludes_of_agents_and_commands_untouched(self, item: str) -> None:
        lean_exclude = lean_exclusions("work")

        options = real_claude_options("work", item)

        assert options == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            *[f"--exclude=/{name}.md" for name in lean_exclude[item]],
            "--delete-excluded",
        ]

    def test_lean_names_are_not_excluded_while_lean_is_off(self) -> None:
        lean_exclude = {"skills": ["lean-only-skill"], "agents": ["lean_only_agent"]}

        options = claude_options(
            "skills",
            lean=False,
            profile_exclude={"agents": [], "skills": ["profile-skill"]},
            lean_exclude=lean_exclude,
        )

        assert options == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            "--exclude=/profile-skill/",
            "--delete-excluded",
        ]

    def test_lean_alone_still_excludes_and_deletes(self) -> None:
        options = claude_options(
            "skills",
            lean=True,
            profile_exclude={"agents": [], "skills": []},
            lean_exclude={"skills": ["lean-only-skill"]},
        )

        assert options == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            "--exclude=/lean-only-skill/",
            "--delete-excluded",
        ]

    def test_agents_use_the_markdown_suffix_and_skills_a_trailing_slash(self) -> None:
        profile_exclude = {"agents": ["some_agent"], "skills": ["some-skill"]}

        agents = claude_options("agents", lean=False, profile_exclude=profile_exclude)
        skills = claude_options("skills", lean=False, profile_exclude=profile_exclude)

        assert agents == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            "--exclude=/some_agent.md",
            "--delete-excluded",
        ]
        assert skills == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            "--exclude=/some-skill/",
            "--delete-excluded",
        ]

    def test_overlay_protection_always_comes_before_any_exclude(self) -> None:
        options = claude_options(
            "skills",
            lean=True,
            profile_exclude={"agents": [], "skills": ["profile-skill"]},
            lean_exclude={"skills": ["lean-only-skill"]},
        )

        assert options.index(f"--filter=P_/{OVERLAY_ENTRY}") == 0
        assert options[-1] == "--delete-excluded"

    @pytest.mark.parametrize("profile", PROFILES)
    def test_neither_profile_excludes_the_other_ones_skill(self, profile: str) -> None:
        names = excluded_names(real_claude_options(profile, "skills"))

        assert SCHEMA_FIRST_DROPPED[profile] in names
        assert SCHEMA_FIRST_KEPT[profile] not in names


class TestAntigravitySync:
    @pytest.mark.parametrize("item", KINDS)
    def test_without_exclusions_only_the_housekeeping_excludes_remain(self, item: str) -> None:
        assert agy_options(item, {"agents": [], "skills": []}) == AGY_BASE_OPTIONS

    def test_personal_adds_its_skill_to_the_skills_sync_only(self) -> None:
        personal = profile_exclusions("personal")

        assert agy_options("skills", personal) == [
            *AGY_BASE_OPTIONS,
            "--exclude=/schema-first-pydantic/",
        ]
        assert agy_options("agents", personal) == AGY_BASE_OPTIONS
        assert agy_options("commands", personal) == AGY_BASE_OPTIONS

    def test_work_adds_its_skill_to_the_skills_sync_only(self) -> None:
        work = profile_exclusions("work")

        assert agy_options("skills", work) == [
            *AGY_BASE_OPTIONS,
            "--exclude=/schema-first-protobuf/",
        ]
        assert agy_options("agents", work) == AGY_BASE_OPTIONS

    def test_agents_use_the_markdown_suffix(self) -> None:
        options = agy_options("agents", {"agents": ["some_agent"], "skills": []})

        assert options == [*AGY_BASE_OPTIONS, "--exclude=/some_agent.md"]

    def test_the_sync_has_no_delete_so_it_cannot_remove_anything_itself(self) -> None:
        task = task_named(CONFIG_TASKS, AGY_SYNC)
        arguments = module_args(task, "ansible.posix.synchronize")

        assert not arguments.get("delete", False)
        assert "--delete-excluded" not in agy_options(
            "skills", {"agents": [], "skills": ["schema-first-pydantic"]}
        )

    def test_lean_mode_is_not_applied_to_antigravity(self) -> None:
        options = agy_options(
            "skills",
            {"agents": [], "skills": []},
            devbox_ai_lean=True,
            devbox_ai_lean_exclude={"skills": ["lean-only-skill"]},
        )

        assert options == AGY_BASE_OPTIONS


class TestAntigravityRemoval:
    def test_it_loops_exactly_over_the_excluded_entries(self) -> None:
        excluded = {"agents": ["old_agent", "second_agent"], "skills": ["one", "two"]}

        assert agy_removals(excluded) == [
            ("agents", "old_agent"),
            ("agents", "second_agent"),
            ("skills", "one"),
            ("skills", "two"),
        ]

    @pytest.mark.parametrize(
        ("profile", "expected"),
        [
            ("personal", [("skills", "schema-first-pydantic")]),
            ("work", [("skills", "schema-first-protobuf")]),
        ],
    )
    def test_each_profile_removes_only_the_skill_it_excludes(
        self, profile: str, expected: list[tuple[str, str]]
    ) -> None:
        assert agy_removals(profile_exclusions(profile)) == expected

    def test_no_exclusions_means_no_iteration(self) -> None:
        assert agy_removals({"agents": [], "skills": []}) == []

    def test_a_directory_key_with_no_entries_adds_nothing(self) -> None:
        excluded = {"agents": [], "skills": ["only"], "commands": []}

        assert agy_removals(excluded) == [("skills", "only")]

    def test_a_skill_path_is_the_directory_and_an_agent_path_is_the_markdown_file(self) -> None:
        skill = agy_removal_path("skills", "schema-first-pydantic", "/home/user")
        agent = agy_removal_path("agents", "old_agent", "/home/user")

        assert skill == "/home/user/.gemini/config/skills/schema-first-pydantic"
        assert agent == "/home/user/.gemini/config/agents/old_agent.md"

    def test_the_task_removes_rather_than_creates(self) -> None:
        task = task_named(CONFIG_TASKS, AGY_REMOVE)

        assert module_args(task, "ansible.builtin.file")["state"] == "absent"
        assert task["tags"] == ["configs", "ai", "agy"]

    def test_it_runs_right_after_the_sync_it_compensates_for(self) -> None:
        names = [str(task.get("name")) for task in load_tasks(CONFIG_TASKS)]

        assert names.index(AGY_REMOVE) == names.index(AGY_SYNC) + 1


class TestAProfileThatNamesOnlyAgents:
    """A profile replaces the whole mapping, and the Claude sync already reads each key with a
    default, so a mapping with an `agents` key and no `skills` key is a shape the variable allows.
    """

    ONLY_AGENTS: ClassVar[Exclusions] = {"agents": ["some_agent"]}

    def test_the_claude_sync_still_renders(self) -> None:
        skills = claude_options("skills", lean=False, profile_exclude=self.ONLY_AGENTS)
        agents = claude_options("agents", lean=False, profile_exclude=self.ONLY_AGENTS)

        assert skills == [f"--filter=P_/{OVERLAY_ENTRY}"]
        assert agents == [
            f"--filter=P_/{OVERLAY_ENTRY}",
            "--exclude=/some_agent.md",
            "--delete-excluded",
        ]

    def test_the_antigravity_removal_loop_still_renders(self) -> None:
        assert agy_removals(self.ONLY_AGENTS) == [("agents", "some_agent")]

    @pytest.mark.parametrize(
        ("task_name", "expected"),
        [(CODEX_INSPECT, "all"), (CODEX_SYNC, "all"), (CODEX_REMOVE, "none")],
    )
    def test_the_codex_loops_still_render(self, task_name: str, expected: str) -> None:
        task = task_named(CODEX_TASKS, task_name)

        managed = string_list(
            render(
                task["loop"],
                devbox_codex_shared_skills=shared_skills(),
                devbox_ai_profile_exclude=self.ONLY_AGENTS,
            )
        )

        assert sorted(managed) == (sorted(shared_skills()) if expected == "all" else [])


class TestCodexLoops:
    @pytest.mark.parametrize("task_name", [CODEX_INSPECT, CODEX_SYNC])
    @pytest.mark.parametrize("profile", PROFILES)
    def test_the_managed_skills_are_the_shared_list_without_the_excluded_ones(
        self, task_name: str, profile: str
    ) -> None:
        excluded = profile_exclusions(profile)["skills"]

        managed = codex_loop(task_name, profile_exclusions(profile))

        assert sorted(managed) == sorted(
            skill for skill in shared_skills() if skill not in excluded
        )
        assert SCHEMA_FIRST_KEPT[profile] in managed
        assert SCHEMA_FIRST_DROPPED[profile] not in managed

    @pytest.mark.parametrize("task_name", [CODEX_INSPECT, CODEX_SYNC])
    def test_nothing_excluded_keeps_the_whole_list(self, task_name: str) -> None:
        assert sorted(codex_loop(task_name, {"agents": [], "skills": []})) == sorted(
            shared_skills()
        )

    @pytest.mark.parametrize("profile", PROFILES)
    def test_the_removal_loop_is_exactly_the_excluded_skills_codex_manages(
        self, profile: str
    ) -> None:
        assert codex_loop(CODEX_REMOVE, profile_exclusions(profile)) == [
            SCHEMA_FIRST_DROPPED[profile]
        ]

    def test_the_removal_loop_never_names_a_skill_codex_does_not_manage(self) -> None:
        excluded = {"agents": [], "skills": ["schema-first-pydantic", "not-a-codex-skill"]}

        assert codex_loop(CODEX_REMOVE, excluded) == ["schema-first-pydantic"]

    def test_nothing_excluded_removes_nothing(self) -> None:
        assert codex_loop(CODEX_REMOVE, {"agents": [], "skills": []}) == []

    def test_an_excluded_skill_is_either_synced_or_removed_never_both_never_neither(self) -> None:
        excluded = {"agents": [], "skills": ["schema-first-pydantic", "tla-plus"]}

        synced = set(codex_loop(CODEX_SYNC, excluded))
        removed = set(codex_loop(CODEX_REMOVE, excluded))

        assert synced.isdisjoint(removed)
        assert synced | removed == set(shared_skills())

    def test_the_removal_task_deletes_the_skill_directory_under_the_codex_skills_home(self) -> None:
        task = task_named(CODEX_TASKS, CODEX_REMOVE)
        arguments = module_args(task, "ansible.builtin.file")

        rendered = render(
            arguments["path"],
            devbox_codex_skills_home="/home/user/.agents/skills",
            item="schema-first-pydantic",
        )

        assert arguments["state"] == "absent"
        assert rendered == "/home/user/.agents/skills/schema-first-pydantic"

    def test_the_removal_follows_the_sync_it_compensates_for(self) -> None:
        names = [str(task.get("name")) for task in load_tasks(CODEX_TASKS)]

        assert names.index(CODEX_REMOVE) == names.index(CODEX_SYNC) + 1


class TestEveryProfileDeploysExactlyOneSchemaFirstSkill:
    def claude_skills(self, profile: str) -> set[str]:
        return skills_on_disk() - set(excluded_names(real_claude_options(profile, "skills")))

    def antigravity_skills(self, profile: str) -> set[str]:
        return skills_on_disk() - set(
            excluded_names(agy_options("skills", profile_exclusions(profile)))
        )

    def codex_skills(self, profile: str) -> set[str]:
        return set(codex_loop(CODEX_SYNC, profile_exclusions(profile)))

    @pytest.mark.parametrize("profile", PROFILES)
    def test_claude(self, profile: str) -> None:
        assert self.claude_skills(profile) & schema_first_on_disk() == {SCHEMA_FIRST_KEPT[profile]}

    @pytest.mark.parametrize("profile", PROFILES)
    def test_antigravity(self, profile: str) -> None:
        deployed = self.antigravity_skills(profile) & schema_first_on_disk()

        assert deployed == {SCHEMA_FIRST_KEPT[profile]}

    @pytest.mark.parametrize("profile", PROFILES)
    def test_codex(self, profile: str) -> None:
        assert self.codex_skills(profile) & schema_first_on_disk() == {SCHEMA_FIRST_KEPT[profile]}

    @pytest.mark.parametrize("profile", PROFILES)
    def test_each_engine_leaves_out_the_profile_skills_and_nothing_else_of_its_own(
        self, profile: str
    ) -> None:
        profile_skills = set(profile_exclusions(profile)["skills"])
        lean_skills = set(lean_exclusions(profile)["skills"]) if is_lean(profile) else set()

        assert skills_on_disk() - self.claude_skills(profile) == profile_skills | lean_skills
        assert skills_on_disk() - self.antigravity_skills(profile) == profile_skills
        assert set(shared_skills()) - self.codex_skills(profile) == profile_skills

    @pytest.mark.parametrize("profile", PROFILES)
    @pytest.mark.parametrize("item", KINDS)
    def test_the_claude_sync_and_the_eval_runner_leave_out_the_same_entries(
        self, profile: str, item: str
    ) -> None:
        options = real_claude_options(profile, item)

        settings = parse_deploy_settings(real_variables(profile), profile)

        assert set(excluded_names(options)) == settings.excluded(item)


def rsync_path() -> str:
    path = shutil.which("rsync")
    assert path is not None, "rsync is required to exercise the generated filters"
    return path


@pytest.mark.integration
class TestRsyncFiltersAgainstARealTree:
    @pytest.fixture
    def trees(self, tmp_path: Path) -> tuple[Path, Path]:
        source = tmp_path / "source"
        destination = tmp_path / "destination"
        for skill in ("keep-skill", "schema-first-protobuf", "schema-first-pydantic"):
            (source / skill).mkdir(parents=True)
            (source / skill / "SKILL.md").write_text(skill, encoding="utf-8")
        (destination / "schema-first-pydantic").mkdir(parents=True)
        (destination / "schema-first-pydantic" / "SKILL.md").write_text("old", encoding="utf-8")
        (destination / "schema-first-protobuf").mkdir()
        (destination / "stale-skill").mkdir()
        (destination / OVERLAY_ENTRY).mkdir()
        return source, destination

    def sync(self, source: Path, destination: Path, options: list[str], *, delete: bool) -> None:
        completed = subprocess.run(
            [
                rsync_path(),
                "-a",
                *(["--delete-after"] if delete else []),
                *options,
                f"{source}/",
                f"{destination}/",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        assert completed.returncode == 0, completed.stderr

    def listing(self, destination: Path) -> set[str]:
        return {path.name for path in destination.iterdir()}

    def test_a_profile_exclude_removes_what_an_earlier_run_deployed(
        self, trees: tuple[Path, Path]
    ) -> None:
        source, destination = trees
        options = real_claude_options("personal", "skills")

        self.sync(source, destination, options, delete=True)

        assert self.listing(destination) == {
            "keep-skill",
            "schema-first-protobuf",
            OVERLAY_ENTRY,
        }

    def test_without_delete_excluded_the_stale_copy_would_survive(
        self, trees: tuple[Path, Path]
    ) -> None:
        source, destination = trees
        options = real_claude_options("personal", "skills")

        self.sync(
            source,
            destination,
            [option for option in options if option != "--delete-excluded"],
            delete=True,
        )

        assert "schema-first-pydantic" in self.listing(destination)

    def test_work_removes_the_protobuf_variant_and_keeps_the_pydantic_one(
        self, trees: tuple[Path, Path]
    ) -> None:
        source, destination = trees
        options = claude_options("skills", lean=False, profile_exclude=profile_exclusions("work"))

        self.sync(source, destination, options, delete=True)

        assert "schema-first-protobuf" not in self.listing(destination)
        kept = destination / "schema-first-pydantic" / "SKILL.md"
        assert kept.read_text(encoding="utf-8") == "schema-first-pydantic"

    def test_a_protected_overlay_entry_survives_even_when_it_is_also_excluded(
        self, trees: tuple[Path, Path]
    ) -> None:
        source, destination = trees
        options = claude_options(
            "skills", lean=False, profile_exclude={"agents": [], "skills": [OVERLAY_ENTRY]}
        )

        self.sync(source, destination, options, delete=True)

        assert OVERLAY_ENTRY in self.listing(destination)

    def test_nested_directories_with_an_excluded_name_are_not_touched(
        self, trees: tuple[Path, Path]
    ) -> None:
        source, destination = trees
        nested = source / "keep-skill" / "references" / "schema-first-pydantic"
        nested.mkdir(parents=True)
        (nested / "note.md").write_text("kept", encoding="utf-8")
        options = real_claude_options("personal", "skills")

        self.sync(source, destination, options, delete=True)

        copied = destination / "keep-skill" / "references" / "schema-first-pydantic" / "note.md"
        assert copied.read_text(encoding="utf-8") == "kept"

    def test_the_antigravity_excludes_stop_the_sync_from_copying_the_skill(
        self, trees: tuple[Path, Path]
    ) -> None:
        source, destination = trees
        shutil.rmtree(destination / "schema-first-pydantic")
        options = agy_options("skills", profile_exclusions("personal"))

        self.sync(source, destination, options, delete=False)

        listing = self.listing(destination)
        assert "schema-first-pydantic" not in listing
        assert {"keep-skill", "stale-skill"} <= listing


@pytest.mark.integration
class TestRemovalTasksUnderAnsible:
    def play(
        self, root: Path, task: Tree, variables: Tree, *, check: bool = False
    ) -> subprocess.CompletedProcess[str]:
        playbook = root / "playbook.yml"
        playbook.write_text(
            yaml.safe_dump(
                [
                    {
                        "hosts": "localhost",
                        "connection": "local",
                        "gather_facts": False,
                        "vars": {"ansible_python_interpreter": sys.executable, **variables},
                        "tasks": [task],
                    }
                ]
            ),
            encoding="utf-8",
        )
        environment = os.environ.copy()
        environment.update(
            {
                "ANSIBLE_LOCAL_TEMP": str(root / "ansible-local"),
                "ANSIBLE_REMOTE_TEMP": str(root / "ansible-remote"),
                "ANSIBLE_HOME": str(root / "ansible-home"),
                "ANSIBLE_NOCOLOR": "1",
            }
        )
        return subprocess.run(
            [
                str(Path(sys.executable).parent / "ansible-playbook"),
                "-i",
                "localhost,",
                *(["--check"] if check else []),
                str(playbook),
            ],
            capture_output=True,
            text=True,
            timeout=180,
            env=environment,
            cwd=root,
            check=False,
        )

    def seed_antigravity(self, home: Path) -> None:
        config = home / ".gemini" / "config"
        for skill in ("keep-skill", "schema-first-pydantic", "schema-first-protobuf"):
            (config / "skills" / skill).mkdir(parents=True)
            (config / "skills" / skill / "SKILL.md").write_text(skill, encoding="utf-8")
        for agent in ("keep_agent", "old_agent"):
            (config / "agents").mkdir(parents=True, exist_ok=True)
            (config / "agents" / f"{agent}.md").write_text(agent, encoding="utf-8")

    def antigravity_listing(self, home: Path) -> dict[str, set[str]]:
        config = home / ".gemini" / "config"
        return {
            kind: {path.name for path in (config / kind).iterdir()} for kind in ("skills", "agents")
        }

    def antigravity_variables(self, home: Path, excluded: Exclusions) -> Tree:
        return {
            "devbox_paths": {"dotfiles_root_dir": str(home)},
            "devbox_ai_profile_exclude": excluded,
        }

    def test_antigravity_loses_exactly_the_excluded_entries(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        self.seed_antigravity(home)
        task = task_named(CONFIG_TASKS, AGY_REMOVE)
        excluded = {"agents": ["old_agent"], "skills": ["schema-first-pydantic"]}

        result = self.play(tmp_path, task, self.antigravity_variables(home, excluded))

        assert result.returncode == 0, result.stdout + result.stderr
        assert self.antigravity_listing(home) == {
            "skills": {"keep-skill", "schema-first-protobuf"},
            "agents": {"keep_agent.md"},
        }

    def test_a_second_run_changes_nothing(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        self.seed_antigravity(home)
        task = task_named(CONFIG_TASKS, AGY_REMOVE)
        variables = self.antigravity_variables(
            home, {"agents": [], "skills": ["schema-first-pydantic"]}
        )
        assert self.play(tmp_path, task, variables).returncode == 0

        second = self.play(tmp_path, task, variables)

        assert second.returncode == 0, second.stdout + second.stderr
        assert "changed=0" in second.stdout

    def test_no_exclusions_remove_nothing_and_the_play_still_succeeds(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        self.seed_antigravity(home)
        task = task_named(CONFIG_TASKS, AGY_REMOVE)
        variables = self.antigravity_variables(home, {"agents": [], "skills": []})

        result = self.play(tmp_path, task, variables)

        assert result.returncode == 0, result.stdout + result.stderr
        assert self.antigravity_listing(home)["skills"] == {
            "keep-skill",
            "schema-first-pydantic",
            "schema-first-protobuf",
        }

    def test_a_check_run_removes_nothing(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        self.seed_antigravity(home)
        task = task_named(CONFIG_TASKS, AGY_REMOVE)
        variables = self.antigravity_variables(
            home, {"agents": [], "skills": ["schema-first-pydantic"]}
        )

        result = self.play(tmp_path, task, variables, check=True)

        assert result.returncode == 0, result.stdout + result.stderr
        assert (home / ".gemini/config/skills/schema-first-pydantic").is_dir()

    @pytest.mark.parametrize("profile", PROFILES)
    def test_codex_loses_only_the_skill_its_profile_excludes(
        self, tmp_path: Path, profile: str
    ) -> None:
        skills_home = tmp_path / "agents-skills"
        for skill in (*SCHEMA_FIRST_KEPT.values(), "tla-plus", "user-own-skill"):
            (skills_home / skill).mkdir(parents=True)
        task = task_named(CODEX_TASKS, CODEX_REMOVE)
        variables: Tree = {
            "devbox_codex_skills_home": str(skills_home),
            "devbox_codex_shared_skills": shared_skills(),
            "devbox_ai_profile_exclude": profile_exclusions(profile),
        }

        result = self.play(tmp_path, task, variables)

        assert result.returncode == 0, result.stdout + result.stderr
        assert {path.name for path in skills_home.iterdir()} == {
            SCHEMA_FIRST_KEPT[profile],
            "tla-plus",
            "user-own-skill",
        }

    def test_codex_leaves_a_skill_it_does_not_manage_alone_even_when_excluded(
        self, tmp_path: Path
    ) -> None:
        skills_home = tmp_path / "agents-skills"
        (skills_home / "user-own-skill").mkdir(parents=True)
        task = task_named(CODEX_TASKS, CODEX_REMOVE)
        variables: Tree = {
            "devbox_codex_skills_home": str(skills_home),
            "devbox_codex_shared_skills": shared_skills(),
            "devbox_ai_profile_exclude": {"agents": [], "skills": ["user-own-skill"]},
        }

        result = self.play(tmp_path, task, variables)

        assert result.returncode == 0, result.stdout + result.stderr
        assert (skills_home / "user-own-skill").is_dir()
