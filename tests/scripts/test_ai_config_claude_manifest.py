from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from ai_config import (
    BindingProvider,
    ChangeKind,
    ConfigurationFormat,
    FieldManifest,
    FieldScope,
    ManifestDefinitionError,
    PreferenceValueType,
    ReconciliationPlan,
    RepositoryDocument,
    SemanticScalar,
    SemanticSnapshot,
    build_repository_document,
    load_template_variables,
    plan_reconciliation,
    snapshot_mapping,
    to_plain_value,
)
from ai_config.cli import load_manifest
from ai_config_fixtures import REPO_ROOT, copy_template_variables

MANIFEST_PATH = REPO_ROOT / "roles" / "devbox" / "files" / "dot_claude" / "settings.ai-config.json"
SETTINGS_PATH = REPO_ROOT / "roles" / "devbox" / "files" / "dot_claude" / "settings.json.j2"
FIXTURES_PATH = Path(__file__).parent / "fixtures" / "ai_config" / "claude"

# The trace tags carry the digest of the deployed rules file, which only the
# reconciling machine can supply; the leaf is templated for the same reason the
# profile-dependent ones are.
PROFILE_TEMPLATED_PATHS = {
    ("model",),
    ("env", "CC_LANGFUSE_TRACE_TAGS"),
    ("env", "LANGFUSE_TRACING_ENVIRONMENT"),
    ("env", "LANGFUSE_USER_ID"),
    ("env", "LANGFUSE_HOST"),
    ("env", "LANGFUSE_PUBLIC_KEY"),
    ("env", "LANGFUSE_SECRET_KEY"),
    ("sandbox", "network", "allowedDomains"),
    ("autoMode", "environment"),
    # Lean AI mode (devbox_ai_lean, devbox_superpowers_enabled): pipeline hook entries
    # are dropped per profile, and the Superpowers plugin and its telemetry opt-out
    # exist only where it is enabled. The second plugin path is the unrendered key.
    ("hooks", "PreToolUse"),
    ("env", "SUPERPOWERS_DISABLE_TELEMETRY"),
    ("enabledPlugins", "superpowers@claude-plugins-official"),
    (
        "enabledPlugins",
        "{{ 'superpowers@claude-plugins-official' if devbox_superpowers_enabled else '@omit@' }}",
    ),
}
LANGFUSE_PLUGIN = "langfuse@claude-plugins-official"
KEYCHAIN_DECLARATION = "@keychain@"
LANGFUSE_KEY_PATHS = {("env", "LANGFUSE_PUBLIC_KEY"), ("env", "LANGFUSE_SECRET_KEY")}


def repository_document(profile: str, *, repo_root: Path = REPO_ROOT) -> RepositoryDocument:
    return build_repository_document(
        SETTINGS_PATH.read_bytes(),
        ConfigurationFormat.JSON,
        load_template_variables(repo_root, profile),
    )


class TestClaudeFieldManifest:
    @pytest.fixture
    def manifest(self) -> FieldManifest:
        return load_manifest(MANIFEST_PATH)

    @pytest.fixture
    def plan(self, manifest: FieldManifest) -> ReconciliationPlan:
        return plan_reconciliation(
            base=SemanticSnapshot.from_json_file(FIXTURES_PATH / "base.json"),
            repo=SemanticSnapshot.from_json_file(FIXTURES_PATH / "repo.json"),
            live=SemanticSnapshot.from_json_file(FIXTURES_PATH / "live.json"),
            manifest=manifest,
        )

    def test_current_repository_settings_have_expected_scopes(
        self,
        manifest: FieldManifest,
    ) -> None:
        rendered = repository_document("personal").rendered

        scopes = {
            field.path: manifest.scope_for(field.path) for field in rendered.semantic_fields()
        }

        assert scopes
        assert {path for path, scope in scopes.items() if scope is FieldScope.PREFERENCE} == {
            ("cleanupPeriodDays",)
        }
        assert {
            path for path, scope in scopes.items() if scope is FieldScope.ENVIRONMENT
        } == LANGFUSE_KEY_PATHS
        assert all(
            scope is FieldScope.SHARED
            for path, scope in scopes.items()
            if path != ("cleanupPeriodDays",) and path not in LANGFUSE_KEY_PATHS
        )

    def test_cleanup_period_default_is_ten_years(self, manifest: FieldManifest) -> None:
        rendered = repository_document("personal").rendered
        values = {field.path: to_plain_value(field.value) for field in rendered.semantic_fields()}

        assert values[("cleanupPeriodDays",)] == 3650
        rule = manifest.rule_for(("cleanupPeriodDays",))
        assert rule is not None
        assert rule.scope is FieldScope.PREFERENCE
        assert rule.preference is not None
        assert rule.preference.value_type is PreferenceValueType.INTEGER
        assert rule.preference.minimum == 1

    @pytest.mark.parametrize("local_value", [1, 30, 3650, 7300])
    def test_existing_cleanup_period_is_preserved(
        self,
        manifest: FieldManifest,
        local_value: int,
    ) -> None:
        plan = plan_reconciliation(
            base=SemanticSnapshot.from_value({}),
            repo=SemanticSnapshot.from_value({"cleanupPeriodDays": 3650}),
            live=SemanticSnapshot.from_value({"cleanupPeriodDays": local_value}),
            manifest=manifest,
        )

        change = next(change for change in plan.changes if change.path == ("cleanupPeriodDays",))
        assert change.kind is ChangeKind.PRESERVE_LOCAL
        assert change.scope is FieldScope.PREFERENCE

    def test_missing_cleanup_period_gets_repository_default(self, manifest: FieldManifest) -> None:
        plan = plan_reconciliation(
            base=None,
            repo=SemanticSnapshot.from_value({"cleanupPeriodDays": 3650}),
            live=SemanticSnapshot.from_value({}),
            manifest=manifest,
        )

        change = next(change for change in plan.changes if change.path == ("cleanupPeriodDays",))
        assert change.kind is ChangeKind.APPLY_REPO
        assert change.scope is FieldScope.PREFERENCE

    @pytest.mark.parametrize("value", [True, 1.5, None, [], {}, "", "30", 0, -1])
    @pytest.mark.parametrize("source", ["repository", "live"])
    def test_cleanup_period_rejects_invalid_preference_types(
        self,
        manifest: FieldManifest,
        value: object,
        source: str,
    ) -> None:
        repository_value = value if source == "repository" else 3650
        live_value = value if source == "live" else 3650

        with pytest.raises(ManifestDefinitionError):
            plan_reconciliation(
                base=SemanticSnapshot.from_value({}),
                repo=SemanticSnapshot.from_value({"cleanupPeriodDays": repository_value}),
                live=SemanticSnapshot.from_value({"cleanupPeriodDays": live_value}),
                manifest=manifest,
            )

    @pytest.mark.parametrize(
        ("profile", "expected_environment", "expected_user"),
        [
            ("personal", "personal", "abrosimov.k.a@gmail.com"),
            ("work", "work", "kirill@work"),
        ],
    )
    def test_langfuse_identity_renders_from_the_selected_profile(
        self,
        profile: str,
        expected_environment: str,
        expected_user: str,
    ) -> None:
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        rendered = repository_document(profile).rendered
        values = {field.path: to_plain_value(field.value) for field in rendered.semantic_fields()}

        assert settings["env"]["LANGFUSE_TRACING_ENVIRONMENT"] == "{{ devbox_active_profile }}"
        assert settings["env"]["LANGFUSE_USER_ID"] == "{{ devbox_langfuse_user_id }}"
        assert values[("env", "LANGFUSE_TRACING_ENVIRONMENT")] == expected_environment
        assert values[("env", "LANGFUSE_USER_ID")] == expected_user

    def test_only_the_profile_dependent_settings_are_templated(self) -> None:
        document = repository_document("personal")

        assert document.templated_paths == PROFILE_TEMPLATED_PATHS

    @pytest.mark.parametrize("base_state", ["recorded", "absent"])
    @pytest.mark.parametrize("live_model", ["opus", "claude-sonnet-4-6", "claude-opus-5-5"])
    @pytest.mark.parametrize("profile", ["personal", "work"])
    def test_pinned_model_is_applied_over_any_live_model_without_a_decision(
        self,
        manifest: FieldManifest,
        profile: str,
        live_model: str,
        base_state: str,
    ) -> None:
        path = ("model",)
        document = repository_document(profile)
        rendered = snapshot_mapping(document.rendered)
        pinned = SemanticSnapshot.from_value({"model": "claude-opus-5-5"})

        plan = plan_reconciliation(
            base=pinned if base_state == "recorded" else None,
            repo=document.rendered,
            live=SemanticSnapshot.from_value({"model": live_model}),
            manifest=manifest,
            templated_paths=document.templated_paths,
        )

        change = next(change for change in plan.changes if change.path == path)
        assert rendered["model"] == "claude-opus-5-5"
        assert path in document.templated_paths
        assert change.templated is True
        assert change.scope is FieldScope.SHARED
        if live_model == "claude-opus-5-5":
            assert change.kind is ChangeKind.UNCHANGED
        else:
            assert change.kind is ChangeKind.APPLY_REPO
        assert change.kind not in {
            ChangeKind.CAPTURE_LIVE,
            ChangeKind.CONFLICT,
            ChangeKind.INITIALISATION_REQUIRED,
        }

    def test_personal_renders_langfuse_skill_access(self) -> None:
        rendered = snapshot_mapping(repository_document("personal").rendered)
        environment = rendered["env"]
        sandbox = rendered["sandbox"]
        plugins = rendered["enabledPlugins"]
        assert isinstance(environment, dict)
        assert isinstance(sandbox, dict)
        assert isinstance(plugins, dict)

        assert environment["LANGFUSE_HOST"] == "https://langfuse.abrosimov.tech"
        assert environment["LANGFUSE_PUBLIC_KEY"] == KEYCHAIN_DECLARATION
        assert environment["LANGFUSE_SECRET_KEY"] == KEYCHAIN_DECLARATION
        assert "LANGFUSE_BASE_URL" not in environment
        assert plugins[LANGFUSE_PLUGIN] is True
        assert sandbox["network"]["allowedDomains"][-2:] == [
            "langfuse.abrosimov.tech",
            "langfuse.com",
        ]

    def test_work_enables_the_langfuse_plugin_without_skill_access(self) -> None:
        document = repository_document("work")
        rendered = snapshot_mapping(document.rendered)
        environment = rendered["env"]
        sandbox = rendered["sandbox"]
        plugins = rendered["enabledPlugins"]
        assert isinstance(environment, dict)
        assert isinstance(sandbox, dict)
        assert isinstance(plugins, dict)

        assert {"LANGFUSE_HOST", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"}.isdisjoint(
            environment
        )
        assert plugins[LANGFUSE_PLUGIN] is True
        assert not any("langfuse" in domain for domain in sandbox["network"]["allowedDomains"])
        assert "@omit@" not in json.dumps(rendered)
        assert KEYCHAIN_DECLARATION not in json.dumps(rendered)

    @pytest.mark.parametrize(
        ("profile", "local_owners", "expected_workspace", "expected_owners"),
        [
            (
                "personal",
                None,
                "~/Projects",
                "`github.com/abrosimov`, `github.com/abrosimov-tech`",
            ),
            ("work", None, "~/Work", "`github.com/abrosimov`"),
            (
                "work",
                [{"host": "gitlab.example", "owner": "example-org"}],
                "~/Work",
                "`github.com/abrosimov`, `gitlab.example/example-org`",
            ),
        ],
    )
    def test_auto_mode_renders_from_the_selected_profile(
        self,
        tmp_path: Path,
        profile: str,
        local_owners: list[dict[str, str]] | None,
        expected_workspace: str,
        expected_owners: str,
    ) -> None:
        copy_template_variables(tmp_path)
        if local_owners is not None:
            local = tmp_path / "roles" / "devbox" / "local" / "vars" / f"{profile}.yml"
            local.parent.mkdir(parents=True)
            local.write_text(
                yaml.safe_dump({"devbox_extra_auto_mode_trusted_remote_owners": local_owners}),
                encoding="utf-8",
            )

        rendered = snapshot_mapping(repository_document(profile, repo_root=tmp_path).rendered)
        auto_mode = rendered["autoMode"]
        assert isinstance(auto_mode, dict)
        defaults, workspace, remotes = auto_mode["environment"]

        assert defaults == "$defaults"
        assert f"every git repository under `{expected_workspace}` " in workspace
        assert f"repositories owned by {expected_owners} (including subgroups)" in remotes
        assert rendered["skillOverrides"] == {"auto-mode-setup": "off"}

    @pytest.mark.parametrize("profile", ["personal", "work"])
    @pytest.mark.parametrize("local_domains", [None, ["api.cluster.example:6443", "127.0.0.1:1"]])
    def test_local_sandbox_domains_are_appended_to_the_allowlist(
        self, tmp_path: Path, profile: str, local_domains: list[str] | None
    ) -> None:
        copy_template_variables(tmp_path)
        if local_domains is not None:
            local = tmp_path / "roles" / "devbox" / "local" / "vars" / f"{profile}.yml"
            local.parent.mkdir(parents=True)
            local.write_text(
                yaml.safe_dump({"devbox_extra_sandbox_domains": local_domains}), encoding="utf-8"
            )

        rendered = snapshot_mapping(repository_document(profile, repo_root=tmp_path).rendered)
        sandbox = rendered["sandbox"]
        assert isinstance(sandbox, dict)
        domains = sandbox["network"]["allowedDomains"]

        assert "github.com" in domains
        assert not any(domain.startswith("@splice@") for domain in domains)
        if local_domains is not None:
            assert domains[-len(local_domains) :] == local_domains

    def test_excluded_command_prefixes_match_with_arguments(self) -> None:
        rendered = snapshot_mapping(repository_document("work").rendered)
        sandbox = rendered["sandbox"]
        assert isinstance(sandbox, dict)

        # A pattern without a trailing ` *` matches only the bare command.
        assert {"docker *", "docker-compose *", "k3d *", "git *", "glab *", "gh *"} <= set(
            sandbox["excludedCommands"]
        )
        assert {"docker", "git", "glab", "gh"}.isdisjoint(sandbox["excludedCommands"])

    def test_otel_resource_classification_is_shared(
        self,
        manifest: FieldManifest,
    ) -> None:
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))

        assert settings["env"]["OTEL_RESOURCE_ATTRIBUTES"] == ("otelbox.telemetry.class=llm")
        assert manifest.scope_for(("env", "OTEL_RESOURCE_ATTRIBUTES")) is FieldScope.SHARED

    def test_bindings_resolve_only_keychain_secrets(
        self,
        manifest: FieldManifest,
    ) -> None:
        """Profile values reach the live file by rendering, never by binding.

        A binding materialises its value at apply time and is deliberately not
        written back, so a binding for anything but a secret would make a profile
        value portable again without the templated-path guard noticing.
        """
        bound = [rule for rule in manifest.rules if rule.binding is not None]

        assert {rule.path for rule in bound} == LANGFUSE_KEY_PATHS
        assert all(rule.secret for rule in bound)
        assert all(
            rule.binding is not None and rule.binding.provider is BindingProvider.KEYCHAIN
            for rule in bound
        )

    @pytest.mark.parametrize(
        "path",
        [
            ("model",),
            ("extraKnownMarketplaces", "example-marketplace", "source"),
            ("enabledPlugins", "example-skills@example-marketplace"),
            ("permissions", "allow"),
        ],
    )
    def test_known_portable_live_fields_are_explicitly_shared(
        self,
        manifest: FieldManifest,
        path: tuple[str, ...],
    ) -> None:
        assert manifest.scope_for(path) is FieldScope.SHARED

    def test_dialog_expiry_is_a_local_preference(self, manifest: FieldManifest) -> None:
        plan = plan_reconciliation(
            base=SemanticSnapshot.from_value({}),
            repo=SemanticSnapshot.from_value({}),
            live=SemanticSnapshot.from_value({"dialogExpiry": "10m"}),
            manifest=manifest,
        )

        assert manifest.scope_for(("dialogExpiry",)) is FieldScope.PREFERENCE
        assert len(plan.changes) == 1
        change = plan.changes[0]
        assert change.path == ("dialogExpiry",)
        assert change.kind is ChangeKind.PRESERVE_LOCAL
        assert change.scope is FieldScope.PREFERENCE
        assert isinstance(change.live, SemanticScalar)
        assert change.live.value == "10m"

    @pytest.mark.parametrize(
        "path",
        [
            ("model",),
            ("extraKnownMarketplaces", "example-marketplace", "source"),
            ("enabledPlugins", "example-skills@example-marketplace"),
            ("permissions", "allow"),
        ],
    )
    def test_live_portable_changes_are_capture_live(
        self,
        plan: ReconciliationPlan,
        path: tuple[str, ...],
    ) -> None:
        changes = {change.path: change.kind for change in plan.changes}

        assert changes[path] is ChangeKind.CAPTURE_LIVE

    def test_repository_only_change_is_apply_repo(self, plan: ReconciliationPlan) -> None:
        changes = {change.path: change.kind for change in plan.changes}

        assert changes[("autoMemoryEnabled",)] is ChangeKind.APPLY_REPO

    def test_unclassified_live_field_remains_unknown(self, plan: ReconciliationPlan) -> None:
        changes = {change.path: change.kind for change in plan.changes}

        assert changes[("vendorSessionState", "state")] is ChangeKind.UNKNOWN
