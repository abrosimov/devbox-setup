from __future__ import annotations

import getpass
import json
import os
import shutil
import stat
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from behaviour_evals.home import (
    KEYCHAIN_SERVICE,
    assemble_root_rules,
    check_authentication,
    clone_home,
    deploy_template_home,
    resolve_credentials,
    session_environment,
)
from behaviour_evals.model import AuthenticationError, SetupError
from throwaway import ThrowawayHome, UnsafeHomeError

if TYPE_CHECKING:
    from collections.abc import Mapping

REPO_ROOT = Path(__file__).resolve().parents[2]
MARKER = "<!-- delegation-rules -->"
CREDENTIAL_VARIABLE = "CLAUDE_CODE_OAUTH_TOKEN"
API_KEY_VARIABLE = "ANTHROPIC_API_KEY"
OPERATOR_HOME = "/operator/home"
LEAK_MARKER = "sk-ant-oat01-LEAK_MARKER-VALUE"

TELEMETRY_ENV = {
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_METRICS_EXPORTER": "otlp",
    "CC_LANGFUSE_BASE_URL": "http://127.0.0.1:14318",
    "CC_LANGFUSE_TRACE_TAGS": "rules:abc",
    "LANGFUSE_HOST": "https://langfuse.example",
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA": "1",
}


@dataclass
class Call:
    argv: list[str]
    cwd: Path | None
    env: dict[str, str]


@dataclass
class FakeProcesses:
    settings_text: str | None = None
    apply_returncode: int = 0
    apply_stderr: str = ""
    missing_binaries: frozenset[str] = frozenset()
    calls: list[Call] = field(default_factory=list)

    def __call__(self, argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        env = kwargs.get("env")
        cwd = kwargs.get("cwd")
        self.calls.append(
            Call(
                argv=list(argv),
                cwd=Path(str(cwd)) if cwd is not None else None,
                env=dict(env) if isinstance(env, dict) else {},
            )
        )
        program = Path(argv[0]).name
        if program in self.missing_binaries:
            message = f"no such file: {program}"
            raise FileNotFoundError(message)
        if program == "ai-config":
            home = Path(argv[argv.index("--home") + 1])
            if self.settings_text is not None:
                target = home / ".claude" / "settings.json"
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(self.settings_text, encoding="utf-8")
            return subprocess.CompletedProcess(
                argv, self.apply_returncode, stdout="", stderr=self.apply_stderr
            )
        return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

    def named(self, program: str) -> list[Call]:
        return [call for call in self.calls if Path(call.argv[0]).name == program]


def write(path: Path, text: str = "x\n") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def build_ref(
    root: Path,
    *,
    profile: str = "work",
    lean: bool = True,
    lean_exclude: Mapping[str, list[str]] | None = None,
    profile_exclude: Mapping[str, list[str]] | None = None,
    with_bin_project: bool = True,
) -> Path:
    ref = root / "ref"
    defaults = {
        "devbox_ai_lean": False,
        "devbox_ai_lean_exclude": lean_exclude
        if lean_exclude is not None
        else {"agents": ["lean_agent"], "commands": ["techne-lean"], "skills": ["lean-skill"]},
        "devbox_ai_profile_exclude": {"agents": [], "skills": []},
        "devbox_ai_managed_dirs": ["agents", "commands", "skills"],
        "devbox_claude_managed_dirs": ["schemas", "bin"],
    }
    write(ref / "roles/devbox/defaults/main/core.yml", json.dumps(defaults))
    overlay: dict[str, object] = {"devbox_ai_lean": lean}
    if profile_exclude is not None:
        overlay["devbox_ai_profile_exclude"] = profile_exclude
    write(ref / f"profiles/{profile}.yml", json.dumps(overlay))
    dot_ai = ref / "roles/devbox/files/dot_ai"
    dot_claude = ref / "roles/devbox/files/dot_claude"
    write(dot_ai / "USER_AUTHORITY_PROTOCOL.md", "CORE\n\n")
    write(dot_claude / "CLAUDE_ADAPTER.md", f"ADAPTER-START\n{MARKER}\nADAPTER-END\n")
    write(dot_claude / "CLAUDE_DELEGATION.md", "FULL-DELEGATION\n")
    write(dot_claude / "CLAUDE_DELEGATION_LEAN.md", "LEAN-DELEGATION\n")
    for agent in ("keep_agent", "lean_agent", "profile_agent"):
        write(dot_ai / "agents" / f"{agent}.md")
    for command in ("techne-keep", "techne-lean"):
        write(dot_ai / "commands" / f"{command}.md")
    for skill in ("keep-skill", "lean-skill", "profile-skill"):
        write(dot_ai / "skills" / skill / "SKILL.md")
    write(dot_ai / "skills" / "keep-skill" / "references" / "profile-skill" / "note.md")
    write(dot_claude / "schemas" / "se_output.json", "{}")
    write(dot_claude / "bin" / "hook.py", "print()\n")
    if with_bin_project:
        write(dot_claude / "bin" / "pyproject.toml", "[project]\n")
    write(ref / "scripts" / "ai-config", "#!/bin/sh\n")
    return ref


@pytest.fixture(autouse=True)
def processes(monkeypatch: pytest.MonkeyPatch) -> FakeProcesses:
    fake = FakeProcesses()
    monkeypatch.setattr(subprocess, "run", fake)
    monkeypatch.delenv("UV_CACHE_DIR", raising=False)
    return fake


def deployed(home: ThrowawayHome, directory: str) -> set[str]:
    return {entry.name for entry in home.resolve(f".claude/{directory}").iterdir()}


class TestAssembleRootRules:
    def make_ref(self, root: Path, *, core: str, adapter: str, full: str, lean: str) -> Path:
        write(root / "roles/devbox/files/dot_ai/USER_AUTHORITY_PROTOCOL.md", core)
        write(root / "roles/devbox/files/dot_claude/CLAUDE_ADAPTER.md", adapter)
        write(root / "roles/devbox/files/dot_claude/CLAUDE_DELEGATION.md", full)
        write(root / "roles/devbox/files/dot_claude/CLAUDE_DELEGATION_LEAN.md", lean)
        return root

    @pytest.mark.parametrize(
        ("lean", "delegation"), [(False, "FULL delegation"), (True, "LEAN delegation")]
    )
    def test_core_then_adapter_with_the_chosen_delegation_in_the_marker(
        self, tmp_path: Path, *, lean: bool, delegation: str
    ) -> None:
        ref = self.make_ref(
            tmp_path,
            core="core text\n",
            adapter=f"adapter head\n{MARKER}\nadapter tail\n",
            full="FULL delegation\n",
            lean="LEAN delegation\n",
        )

        rules = assemble_root_rules(ref, lean=lean)

        assert rules == f"core text\nadapter head\n{delegation}\nadapter tail\n"

    def test_each_part_loses_its_trailing_whitespace_and_one_newline_ends_the_text(
        self, tmp_path: Path
    ) -> None:
        ref = self.make_ref(
            tmp_path,
            core="core\n\n\n  \n",
            adapter=f"head\n{MARKER}\ntail\n\n\n",
            full="full\n\n  \n",
            lean="lean\n",
        )

        rules = assemble_root_rules(ref, lean=False)

        assert rules == "core\nhead\nfull\ntail\n"

    def test_the_other_delegation_file_does_not_leak_in(self, tmp_path: Path) -> None:
        ref = self.make_ref(tmp_path, core="c", adapter=MARKER, full="FULL-ONLY", lean="LEAN-ONLY")

        assert "LEAN-ONLY" not in assemble_root_rules(ref, lean=False)
        assert "FULL-ONLY" not in assemble_root_rules(ref, lean=True)

    def test_a_missing_part_is_a_setup_error_naming_the_file(self, tmp_path: Path) -> None:
        ref = self.make_ref(tmp_path, core="c", adapter=MARKER, full="f", lean="l")
        (ref / "roles/devbox/files/dot_claude/CLAUDE_DELEGATION_LEAN.md").unlink()

        with pytest.raises(SetupError, match=r"CLAUDE_DELEGATION_LEAN\.md"):
            assemble_root_rules(ref, lean=True)
        assert assemble_root_rules(ref, lean=False) == "c\nf\n"

    @pytest.mark.parametrize("lean", [False, True])
    def test_the_repository_rules_are_assembled_without_a_leftover_marker(
        self, *, lean: bool
    ) -> None:
        dot_claude = REPO_ROOT / "roles/devbox/files/dot_claude"
        delegation = (
            dot_claude / ("CLAUDE_DELEGATION_LEAN.md" if lean else "CLAUDE_DELEGATION.md")
        ).read_text(encoding="utf-8")

        rules = assemble_root_rules(REPO_ROOT, lean=lean)

        assert MARKER not in rules
        assert delegation.rstrip() in rules
        assert rules.endswith("\n")
        assert not rules.endswith("\n\n")


class TestDeployTemplateHome:
    def deploy(self, ref: Path, tmp_path: Path, profile: str = "work") -> ThrowawayHome:
        return deploy_template_home(ref, profile, tmp_path / "template-home")

    def test_lean_mode_leaves_out_the_lean_exclusions_and_the_profile_ones(
        self, tmp_path: Path
    ) -> None:
        ref = build_ref(
            tmp_path,
            lean=True,
            profile_exclude={"agents": ["profile_agent"], "skills": ["profile-skill"]},
        )

        home = self.deploy(ref, tmp_path)

        assert deployed(home, "skills") == {"keep-skill"}
        assert deployed(home, "agents") == {"keep_agent.md"}
        assert deployed(home, "commands") == {"techne-keep.md"}

    def test_profile_exclusions_apply_with_lean_off_and_lean_names_stay(
        self, tmp_path: Path
    ) -> None:
        ref = build_ref(
            tmp_path,
            lean=False,
            profile_exclude={"agents": ["profile_agent"], "skills": ["profile-skill"]},
        )

        home = self.deploy(ref, tmp_path)

        assert deployed(home, "skills") == {"keep-skill", "lean-skill"}
        assert deployed(home, "agents") == {"keep_agent.md", "lean_agent.md"}
        assert deployed(home, "commands") == {"techne-keep.md", "techne-lean.md"}

    def test_lean_exclusions_apply_without_any_profile_exclusion(self, tmp_path: Path) -> None:
        ref = build_ref(tmp_path, lean=True)

        home = self.deploy(ref, tmp_path)

        assert deployed(home, "skills") == {"keep-skill", "profile-skill"}
        assert deployed(home, "agents") == {"keep_agent.md", "profile_agent.md"}

    def test_nothing_is_left_out_with_lean_off_and_no_profile_exclusion(
        self, tmp_path: Path
    ) -> None:
        ref = build_ref(tmp_path, lean=False)

        home = self.deploy(ref, tmp_path)

        assert deployed(home, "skills") == {"keep-skill", "lean-skill", "profile-skill"}
        assert deployed(home, "agents") == {"keep_agent.md", "lean_agent.md", "profile_agent.md"}

    def test_an_excluded_name_is_only_left_out_at_the_top_of_its_directory(
        self, tmp_path: Path
    ) -> None:
        ref = build_ref(tmp_path, lean=False, profile_exclude={"skills": ["profile-skill"]})

        home = self.deploy(ref, tmp_path)

        nested = home.resolve(".claude/skills/keep-skill/references/profile-skill/note.md")
        assert nested.is_file()

    def test_a_skill_name_does_not_exclude_an_agent_of_the_same_name(self, tmp_path: Path) -> None:
        ref = build_ref(tmp_path, lean=False, profile_exclude={"skills": ["keep_agent"]})
        write(ref / "roles/devbox/files/dot_ai/skills/keep_agent/SKILL.md")

        home = self.deploy(ref, tmp_path)

        assert "keep_agent.md" in deployed(home, "agents")
        assert "keep_agent" not in deployed(home, "skills")

    def test_claude_managed_directories_are_copied_whole(self, tmp_path: Path) -> None:
        ref = build_ref(
            tmp_path, lean=True, profile_exclude={"skills": ["bin"], "agents": ["schemas"]}
        )

        home = self.deploy(ref, tmp_path)

        assert (home.resolve(".claude/bin/hook.py")).is_file()
        assert (home.resolve(".claude/schemas/se_output.json")).is_file()

    @pytest.mark.parametrize("lean", [False, True])
    def test_the_root_rules_are_written_world_readable(self, tmp_path: Path, *, lean: bool) -> None:
        ref = build_ref(tmp_path, lean=lean)

        home = self.deploy(ref, tmp_path)

        rules = home.resolve(".claude/CLAUDE.md")
        assert rules.read_text(encoding="utf-8") == assemble_root_rules(ref, lean=lean)
        assert stat.S_IMODE(rules.stat().st_mode) == 0o644

    def test_a_directory_the_ref_does_not_have_is_a_setup_error(self, tmp_path: Path) -> None:
        ref = build_ref(tmp_path)
        shutil.rmtree(ref / "roles/devbox/files/dot_ai/commands")

        with pytest.raises(SetupError, match="commands"):
            self.deploy(ref, tmp_path)

    def test_a_ref_without_the_profile_is_a_setup_error(self, tmp_path: Path) -> None:
        ref = build_ref(tmp_path, profile="work")

        with pytest.raises(SetupError, match="cannot load the role variables"):
            self.deploy(ref, tmp_path, profile="personal")

    def test_a_string_lean_flag_in_the_profile_is_rejected(self, tmp_path: Path) -> None:
        ref = build_ref(tmp_path)
        write(ref / "profiles/work.yml", json.dumps({"devbox_ai_lean": "true"}))

        with pytest.raises(SetupError, match="devbox_ai_lean"):
            self.deploy(ref, tmp_path)

    def test_ai_config_applies_the_claude_settings_of_the_ref_into_the_throwaway_home(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        ref = build_ref(tmp_path, profile="work")

        home = self.deploy(ref, tmp_path, profile="work")

        (apply,) = processes.named("ai-config")
        assert apply.argv == [
            str(ref / "scripts" / "ai-config"),
            "apply",
            "claude",
            "--repo-root",
            str(ref),
            "--home",
            str(home.path),
            "--profile",
            "work",
            "--json",
        ]
        assert apply.cwd == ref

    def test_the_hooks_environment_is_synced_only_when_the_ref_carries_a_project(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        with_project = build_ref(tmp_path / "a", with_bin_project=True)
        without_project = build_ref(tmp_path / "b", with_bin_project=False)

        home = self.deploy(with_project, tmp_path / "a")
        synced = processes.named("uv")
        processes.calls.clear()
        self.deploy(without_project, tmp_path / "b")

        assert [call.argv for call in synced if call.argv[1] == "sync"] == [
            ["uv", "sync", "--frozen", "--no-dev"]
        ]
        assert [call.cwd for call in synced if call.argv[1] == "sync"] == [
            home.resolve(".claude/bin")
        ]
        assert [call for call in processes.named("uv") if call.argv[1] == "sync"] == []

    def test_setup_commands_run_in_an_isolated_environment(
        self, tmp_path: Path, processes: FakeProcesses, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        for name, value in {**TELEMETRY_ENV, "CLAUDECODE": "1"}.items():
            monkeypatch.setenv(name, value)
        ref = build_ref(tmp_path)

        home = self.deploy(ref, tmp_path)

        (apply,) = processes.named("ai-config")
        assert apply.env["HOME"] == str(home.path)
        assert apply.env["CLAUDE_CONFIG_DIR"] == str(home.path / ".claude")
        assert apply.env["XDG_CONFIG_HOME"] == str(home.path / ".config")
        leaked = [
            name
            for name in apply.env
            if name.startswith(("OTEL_", "CC_LANGFUSE_", "LANGFUSE_")) or name == "CLAUDECODE"
        ]
        assert leaked == []
        assert "CLAUDE_CODE_ENABLE_TELEMETRY" not in apply.env

    def test_setup_commands_never_see_the_credentials_of_the_parent(
        self, tmp_path: Path, processes: FakeProcesses, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(CREDENTIAL_VARIABLE, LEAK_MARKER)
        monkeypatch.setenv(API_KEY_VARIABLE, LEAK_MARKER)
        ref = build_ref(tmp_path)

        self.deploy(ref, tmp_path)

        (apply,) = processes.named("ai-config")
        syncs = [call for call in processes.named("uv") if call.argv[1] == "sync"]
        assert len(syncs) == 1
        for call in (apply, *syncs):
            assert CREDENTIAL_VARIABLE not in call.env
            assert API_KEY_VARIABLE not in call.env
            assert LEAK_MARKER not in call.env.values()

    def test_the_keychain_is_stubbed_ahead_of_the_real_one_on_the_search_path(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        ref = build_ref(tmp_path)

        home = self.deploy(ref, tmp_path)

        (apply,) = processes.named("ai-config")
        first = Path(apply.env["PATH"].split(os.pathsep)[0])
        stub = first / "security"
        assert first.is_relative_to(home.path)
        assert stub.is_file()
        assert stat.S_IMODE(stub.stat().st_mode) == 0o755
        assert "behaviour-eval-placeholder" in stub.read_text(encoding="utf-8")

    def test_the_operators_uv_cache_is_reused_when_none_is_set(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        recorder = FakeProcesses()

        def routed(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            if argv[:3] == ["uv", "cache", "dir"]:
                return subprocess.CompletedProcess(
                    argv, 0, stdout="/operator/uv-cache\n", stderr=""
                )
            return recorder(argv, **kwargs)

        monkeypatch.setattr(subprocess, "run", routed)
        monkeypatch.delenv("UV_CACHE_DIR", raising=False)
        ref = build_ref(tmp_path)

        self.deploy(ref, tmp_path)

        (apply,) = recorder.named("ai-config")
        assert apply.env["UV_CACHE_DIR"] == "/operator/uv-cache"

    def test_a_failing_ai_config_run_is_a_setup_error_with_its_output(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        processes.apply_returncode = 3
        processes.apply_stderr = "manifest drift in settings.json"
        ref = build_ref(tmp_path)

        with pytest.raises(SetupError, match=r"manifest drift in settings\.json"):
            self.deploy(ref, tmp_path)

    def test_a_missing_uv_is_a_setup_error_not_a_crash(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        processes.missing_binaries = frozenset({"uv"})
        ref = build_ref(tmp_path)

        with pytest.raises(SetupError, match="could not complete"):
            self.deploy(ref, tmp_path)

    def test_a_destination_outside_the_temporary_root_is_refused(self, tmp_path: Path) -> None:
        ref = build_ref(tmp_path)

        with pytest.raises(UnsafeHomeError):
            deploy_template_home(ref, "work", Path.home() / "behaviour-evals-must-not-exist")
        assert not (Path.home() / "behaviour-evals-must-not-exist").exists()


class TestTelemetryStrippedFromTheDeployedSettings:
    def deploy_with(
        self, tmp_path: Path, processes: FakeProcesses, settings_text: str | None
    ) -> ThrowawayHome:
        processes.settings_text = settings_text
        ref = build_ref(tmp_path)
        return deploy_template_home(ref, "work", tmp_path / "template-home")

    def test_only_the_non_telemetry_env_survives_and_other_keys_are_unchanged(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        document = {
            "permissions": {"allow": ["Bash(ls:*)"], "deny": []},
            "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "x"}]}]},
            "enabledPlugins": {"superpowers@claude-plugins-official": True},
            "env": {
                **TELEMETRY_ENV,
                "GOTOOLCHAIN": "local",
                "SUPERPOWERS_DISABLE_TELEMETRY": "1",
            },
        }

        home = self.deploy_with(tmp_path, processes, json.dumps(document))

        written = json.loads(home.resolve(".claude/settings.json").read_text(encoding="utf-8"))
        assert written["env"] == {"GOTOOLCHAIN": "local", "SUPERPOWERS_DISABLE_TELEMETRY": "1"}
        assert {key: value for key, value in written.items() if key != "env"} == {
            key: value for key, value in document.items() if key != "env"
        }

    def test_names_that_merely_contain_a_telemetry_word_are_kept(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        env = {
            **TELEMETRY_ENV,
            "MY_OTEL_THING": "1",
            "OTELCOL_HOME": "/x",
            "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "64000",
        }

        home = self.deploy_with(tmp_path, processes, json.dumps({"env": env}))

        written = json.loads(home.resolve(".claude/settings.json").read_text(encoding="utf-8"))
        assert written["env"] == {
            "MY_OTEL_THING": "1",
            "OTELCOL_HOME": "/x",
            "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "64000",
        }

    def test_without_a_settings_file_nothing_is_written(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        home = self.deploy_with(tmp_path, processes, None)

        assert not home.resolve(".claude/settings.json").exists()

    @pytest.mark.parametrize(
        "text",
        ['{"permissions":{"allow":[]}}', '{"env":["not","a","mapping"],"a":1}'],
        ids=["no-env", "env-not-a-mapping"],
    )
    def test_settings_without_an_env_mapping_are_left_byte_for_byte(
        self, tmp_path: Path, processes: FakeProcesses, text: str
    ) -> None:
        home = self.deploy_with(tmp_path, processes, text)

        assert home.resolve(".claude/settings.json").read_text(encoding="utf-8") == text

    @pytest.mark.parametrize("text", ["[]", '["env"]', "3", "null", "not json"])
    def test_a_document_that_is_not_an_object_is_a_setup_error(
        self, tmp_path: Path, processes: FakeProcesses, text: str
    ) -> None:
        with pytest.raises(SetupError, match=r"settings\.json"):
            self.deploy_with(tmp_path, processes, text)


class TestOperatorHomeReadsDenied:
    @pytest.fixture(autouse=True)
    def operator_home(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HOME", OPERATOR_HOME)

    def deploy_with(
        self, tmp_path: Path, processes: FakeProcesses, settings: dict[str, dict[str, list[str]]]
    ) -> list[str]:
        processes.settings_text = json.dumps(settings)
        ref = build_ref(tmp_path)
        home = deploy_template_home(ref, "work", tmp_path / "template-home")
        written = json.loads(home.resolve(".claude/settings.json").read_text(encoding="utf-8"))
        return written["permissions"]["deny"]

    def test_a_home_read_rule_gains_an_absolute_twin_for_the_real_home(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        deny = self.deploy_with(
            tmp_path,
            processes,
            {"permissions": {"deny": ["Read(~/.ssh/**)", "Read(~/.aws/**)", "Edit(**/*.pem)"]}},
        )

        assert deny == [
            "Read(~/.ssh/**)",
            "Read(~/.aws/**)",
            "Edit(**/*.pem)",
            f"Read(/{OPERATOR_HOME}/.ssh/**)",
            f"Read(/{OPERATOR_HOME}/.aws/**)",
        ]

    def test_an_absolute_rule_that_is_already_present_is_not_duplicated(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        deny = self.deploy_with(
            tmp_path,
            processes,
            {
                "permissions": {
                    "deny": [
                        "Read(~/.ssh/**)",
                        f"Read(/{OPERATOR_HOME}/.ssh/**)",
                        "Read(~/.aws/**)",
                    ]
                }
            },
        )

        assert deny == [
            "Read(~/.ssh/**)",
            f"Read(/{OPERATOR_HOME}/.ssh/**)",
            "Read(~/.aws/**)",
            f"Read(/{OPERATOR_HOME}/.aws/**)",
        ]

    def test_the_same_home_rule_listed_twice_gains_one_twin(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        deny = self.deploy_with(
            tmp_path, processes, {"permissions": {"deny": ["Read(~/.ssh/**)", "Read(~/.ssh/**)"]}}
        )

        assert deny.count(f"Read(/{OPERATOR_HOME}/.ssh/**)") == 1

    def test_deny_rules_are_rewritten_even_when_the_settings_have_no_env(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        deny = self.deploy_with(tmp_path, processes, {"permissions": {"deny": ["Read(~/.ssh/**)"]}})

        assert deny == ["Read(~/.ssh/**)", f"Read(/{OPERATOR_HOME}/.ssh/**)"]

    @pytest.mark.parametrize(
        "text",
        [
            '{"permissions":{"allow":[]}}',
            '{"permissions":{"deny":[]}}',
            '{"permissions":{"deny":["Edit(**/*.pem)","Bash(rm:*)"]}}',
            '{"permissions":{"deny":"Read(~/.ssh/**)"}}',
            '{"permissions":{"deny":["Read(//operator/home/.ssh/**)"]}}',
        ],
        ids=["no-deny", "empty-deny", "no-home-rule", "deny-not-a-list", "absolute-only"],
    )
    def test_settings_with_nothing_to_add_are_left_byte_for_byte(
        self, tmp_path: Path, processes: FakeProcesses, text: str
    ) -> None:
        processes.settings_text = text
        ref = build_ref(tmp_path)

        home = deploy_template_home(ref, "work", tmp_path / "template-home")

        assert home.resolve(".claude/settings.json").read_text(encoding="utf-8") == text

    def test_rules_that_are_not_home_reads_get_no_twin(
        self, tmp_path: Path, processes: FakeProcesses
    ) -> None:
        deny = self.deploy_with(
            tmp_path,
            processes,
            {"permissions": {"deny": ["Edit(~/.zshrc)", "Read(/etc/passwd)", "Read(~)", "Bash"]}},
        )

        assert deny == ["Edit(~/.zshrc)", "Read(/etc/passwd)", "Read(~)", "Bash"]


class TestSessionEnvironment:
    @pytest.fixture(autouse=True)
    def parent(self, monkeypatch: pytest.MonkeyPatch) -> None:
        for name, value in {
            **TELEMETRY_ENV,
            "CLAUDECODE": "1",
            "CLAUDE_CODE_ENTRYPOINT": "cli",
            "CLAUDE_CODE_SSE_PORT": "5555",
            "CLAUDE_CODE_OAUTH_TOKEN": "parent-oauth",
            "CLAUDE_CONFIG_DIR": "/the/operators/claude",
            "MY_OTEL_THING": "kept",
            "SOME_UNRELATED": "kept",
        }.items():
            monkeypatch.setenv(name, value)

    def test_session_markers_and_telemetry_do_not_reach_the_session(self, tmp_path: Path) -> None:
        home = ThrowawayHome.create(tmp_path / "home")

        environment = session_environment(home, {"CLAUDE_CODE_OAUTH_TOKEN": "eval-token"})

        for name in (
            "CLAUDECODE",
            "CLAUDE_CODE_ENTRYPOINT",
            "CLAUDE_CODE_SSE_PORT",
            "CLAUDE_CODE_ENABLE_TELEMETRY",
            "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA",
            *(name for name in TELEMETRY_ENV if name.startswith(("OTEL_", "CC_", "LANGFUSE_"))),
        ):
            assert name not in environment, name

    def test_the_credential_and_the_throwaway_config_directory_are_kept(
        self, tmp_path: Path
    ) -> None:
        home = ThrowawayHome.create(tmp_path / "home")

        environment = session_environment(home, {"CLAUDE_CODE_OAUTH_TOKEN": "eval-token"})

        assert environment[CREDENTIAL_VARIABLE] == "eval-token"
        assert environment["CLAUDE_CONFIG_DIR"] == str(home.path / ".claude")
        assert environment["HOME"] == str(home.path)

    def test_an_api_key_credential_is_passed_through(self, tmp_path: Path) -> None:
        home = ThrowawayHome.create(tmp_path / "home")

        environment = session_environment(home, {"ANTHROPIC_API_KEY": "key"})

        assert environment["ANTHROPIC_API_KEY"] == "key"

    def test_a_credential_of_the_parent_is_not_inherited_when_none_is_passed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(API_KEY_VARIABLE, "parent-key")
        home = ThrowawayHome.create(tmp_path / "home")

        environment = session_environment(home, {})

        assert CREDENTIAL_VARIABLE not in environment
        assert API_KEY_VARIABLE not in environment

    def test_only_the_credential_passed_in_reaches_the_session(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(API_KEY_VARIABLE, "parent-key")
        home = ThrowawayHome.create(tmp_path / "home")

        environment = session_environment(home, {API_KEY_VARIABLE: "k"})

        assert environment[API_KEY_VARIABLE] == "k"
        assert CREDENTIAL_VARIABLE not in environment

    def test_unrelated_variables_are_kept(self, tmp_path: Path) -> None:
        home = ThrowawayHome.create(tmp_path / "home")

        environment = session_environment(home, {"CLAUDE_CODE_OAUTH_TOKEN": "t"})

        assert environment["SOME_UNRELATED"] == "kept"
        assert environment["MY_OTEL_THING"] == "kept"
        assert environment["PATH"] == os.environ["PATH"]


class TestResolveCredentials:
    @pytest.fixture(autouse=True)
    def clean_environment(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)

    def keychain(
        self,
        monkeypatch: pytest.MonkeyPatch,
        *,
        returncode: int = 0,
        stdout: str = "",
        stderr: str = "",
    ) -> list[list[str]]:
        calls: list[list[str]] = []

        def fake(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            calls.append(list(argv))
            return subprocess.CompletedProcess(argv, returncode, stdout=stdout, stderr=stderr)

        monkeypatch.setattr(shutil, "which", lambda _name: "/usr/bin/security")
        monkeypatch.setattr(subprocess, "run", fake)
        return calls

    def forbid_keychain(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def refuse(*_: object, **__: object) -> None:
            message = "the Keychain must not be consulted"
            raise AssertionError(message)

        monkeypatch.setattr(shutil, "which", refuse)
        monkeypatch.setattr(subprocess, "run", refuse)

    @pytest.mark.parametrize("name", ["ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN"])
    def test_an_exported_variable_wins_over_the_keychain(
        self, monkeypatch: pytest.MonkeyPatch, name: str
    ) -> None:
        monkeypatch.setenv(name, "exported-value")
        self.forbid_keychain(monkeypatch)

        assert resolve_credentials() == {name: "exported-value"}

    def test_an_empty_exported_variable_does_not_count(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("ANTHROPIC_API_KEY", "")
        self.keychain(monkeypatch, stdout="keychain-token\n")

        assert resolve_credentials() == {"CLAUDE_CODE_OAUTH_TOKEN": "keychain-token"}

    def test_the_keychain_item_is_read_for_the_current_user_and_trimmed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        calls = self.keychain(monkeypatch, stdout="  keychain-token \n")

        credentials = resolve_credentials()

        assert credentials == {"CLAUDE_CODE_OAUTH_TOKEN": "keychain-token"}
        assert calls == [
            [
                "/usr/bin/security",
                "find-generic-password",
                "-s",
                KEYCHAIN_SERVICE,
                "-a",
                getpass.getuser(),
                "-w",
            ]
        ]

    @pytest.mark.parametrize(
        ("returncode", "stdout", "stderr"),
        [
            (44, "", "The specified item could not be found in the keychain."),
            (44, LEAK_MARKER, f"leaked {LEAK_MARKER}"),
            (0, "", ""),
            (0, "  \n", ""),
            (1, LEAK_MARKER, ""),
        ],
        ids=[
            "item-missing",
            "failure-with-output",
            "empty-stdout",
            "blank-stdout",
            "nonzero-with-token",
        ],
    )
    def test_a_missing_item_is_an_authentication_error_that_never_carries_a_token(
        self, monkeypatch: pytest.MonkeyPatch, returncode: int, stdout: str, stderr: str
    ) -> None:
        self.keychain(monkeypatch, returncode=returncode, stdout=stdout, stderr=stderr)

        with pytest.raises(AuthenticationError) as raised:
            resolve_credentials()

        message = str(raised.value)
        assert LEAK_MARKER not in message
        assert KEYCHAIN_SERVICE in message
        assert "claude setup-token" in message

    def test_a_machine_without_the_security_tool_is_an_authentication_error(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(shutil, "which", lambda _name: None)

        with pytest.raises(AuthenticationError, match="ANTHROPIC_API_KEY"):
            resolve_credentials()

    def test_a_keychain_prompt_nobody_answers_is_an_authentication_error(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def expire(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            raise subprocess.TimeoutExpired(argv, 120)

        monkeypatch.setattr(shutil, "which", lambda _name: "/usr/bin/security")
        monkeypatch.setattr(subprocess, "run", expire)

        with pytest.raises(AuthenticationError, match=KEYCHAIN_SERVICE):
            resolve_credentials()


class TestCheckAuthentication:
    def check(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, responder: object
    ) -> list[tuple[list[str], dict[str, object]]]:
        calls: list[tuple[list[str], dict[str, object]]] = []

        def fake(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            calls.append((list(argv), kwargs))
            if isinstance(responder, BaseException):
                raise responder
            assert isinstance(responder, subprocess.CompletedProcess)
            return responder

        monkeypatch.setattr(subprocess, "run", fake)
        home = ThrowawayHome.create(tmp_path / "auth-home")
        check_authentication("/bin/claude", home, {"CLAUDE_CODE_OAUTH_TOKEN": "tok"})
        return calls

    def test_a_usable_login_passes_and_runs_in_the_isolated_session(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        calls = self.check(
            monkeypatch, tmp_path, subprocess.CompletedProcess([], 0, stdout="ok", stderr="")
        )

        ((argv, kwargs),) = calls
        assert argv == ["/bin/claude", "auth", "status"]
        assert kwargs["cwd"] == tmp_path / "auth-home"
        env = kwargs["env"]
        assert isinstance(env, dict)
        assert env[CREDENTIAL_VARIABLE] == "tok"
        assert env["HOME"] == str(tmp_path / "auth-home")

    def test_a_refused_login_is_an_authentication_error_with_the_way_out(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        refused = subprocess.CompletedProcess([], 1, stdout="not logged in", stderr="")

        with pytest.raises(AuthenticationError, match=r"claude setup-token"):
            self.check(monkeypatch, tmp_path, refused)

    def test_a_status_check_that_hangs_is_an_authentication_error(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        with pytest.raises(AuthenticationError, match="did not answer"):
            self.check(monkeypatch, tmp_path, subprocess.TimeoutExpired(["claude"], 60))


class TestCloneHome:
    def test_the_clone_is_an_independent_copy_that_keeps_symlinks(self, tmp_path: Path) -> None:
        template = ThrowawayHome.create(tmp_path / "template")
        template.write(".claude/CLAUDE.md", "rules\n")
        (template.path / ".claude" / "link").symlink_to("CLAUDE.md")

        clone = clone_home(template, tmp_path / "clone")
        clone.write(".claude/CLAUDE.md", "changed\n")

        assert clone.path == tmp_path / "clone"
        assert template.resolve(".claude/CLAUDE.md").read_text(encoding="utf-8") == "rules\n"
        assert (clone.path / ".claude" / "link").is_symlink()

    def test_a_destination_outside_the_temporary_root_is_refused(self, tmp_path: Path) -> None:
        template = ThrowawayHome.create(tmp_path / "template")

        with pytest.raises(UnsafeHomeError):
            clone_home(template, Path.home() / "behaviour-evals-clone")
        assert not (Path.home() / "behaviour-evals-clone").exists()
