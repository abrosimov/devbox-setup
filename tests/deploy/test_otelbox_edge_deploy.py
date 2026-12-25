"""Static contract between the otelbox edge profile, its playbook and its LaunchAgent.

Three artefacts have to agree on the same environment variables: the deployed
edge.yaml, the `validate` preflight in install_otelbox_edge.yml, and the plist that
launchd renders. Behavioural coverage of the wrapper and the endpoint contract lives
in tests/scripts/test_otelbox_edge_*.py.
"""

from __future__ import annotations

import ast
import plistlib
import re
import stat
from pathlib import Path
from typing import Any, Final

import pytest
import yaml
from jinja2 import Environment, StrictUndefined, Template

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE = REPO_ROOT / "roles/devbox"
EDGE_YAML = ROLE / "files/.config/otelbox/edge/edge.yaml"
TASKS = ROLE / "tasks/darwin/install_otelbox_edge.yml"
PLIST_TEMPLATE = ROLE / "templates/darwin/Library/LaunchAgents/local.otelbox-edge.plist.j2"
PACKAGES = ROLE / "defaults/main/packages.yml"
CORE = ROLE / "defaults/main/core.yml"
PROFILES_DIR = REPO_ROOT / "profiles"
CERT_CHECKER = REPO_ROOT / "scripts/otelbox-edge-cert-check.py"
HOOK_EXPORTER = ROLE / "files/dot_claude/bin/vendor/durable_otel_exporter.py"

MIB: Final = 1024 * 1024
# Declared by setup_lab's otelbox_gateway ingress limit (gRPC 256 MiB, HTTP body 268435456).
GATEWAY_INGRESS_BYTES: Final = 268_435_456

_edge: dict[str, Any] = yaml.safe_load(EDGE_YAML.read_text(encoding="utf-8"))
_tasks: list[dict[str, Any]] = yaml.safe_load(TASKS.read_text(encoding="utf-8"))
_otelbox_defaults: dict[str, Any] = yaml.safe_load(PACKAGES.read_text(encoding="utf-8"))[
    "devbox_packages"
]["otelbox_edge"]

_GATEWAY_TLS: dict[str, Any] = _edge["exporters"]["otlp_grpc/gateway"]["tls"]

_SIZING_CONSTANTS: Final = (
    "devbox_bytes_per_kib",
    "devbox_bytes_per_gib",
    "devbox_otelbox_edge_queue_gib_per_hour",
    "devbox_otelbox_edge_signal_queues",
    "devbox_otelbox_edge_storage_percent_of_queue",
    "devbox_otelbox_edge_self_queue_bytes",
)
_core_defaults = yaml.safe_load(CORE.read_text(encoding="utf-8"))
# The role defaults the sizing expressions read, as Ansible supplies them.
_sizing: dict[str, int] = {name: int(_core_defaults[name]) for name in _SIZING_CONSTANTS}


def _task(name_suffix: str) -> dict[str, Any]:
    return next(t for t in _tasks if t["name"].endswith(name_suffix))


def _validate_environment(outage_hours: int = 72) -> dict[str, str]:
    environment = _task("validate the pinned profile before cleanup")["environment"]
    return {
        key: Template(str(value), undefined=StrictUndefined)
        .render(
            _sizing,
            devbox_otelbox_edge_outage_hours=outage_hours,
            devbox_langfuse_user_id="someone",
        )
        .strip()
        for key, value in environment.items()
    }


def _outage_hours(profile: str | None) -> int:
    hours = yaml.safe_load(CORE.read_text(encoding="utf-8"))["devbox_otelbox_edge_outage_hours"]
    if profile is not None:
        overrides = yaml.safe_load((PROFILES_DIR / f"{profile}.yml").read_text(encoding="utf-8"))
        hours = overrides.get("devbox_otelbox_edge_outage_hours", hours)
    return int(hours)


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        # The `:-` empty default is the load-bearing part: it is what makes a machine
        # without a certificate offer none, exactly as it did before mTLS support.
        ("cert_file", "${env:OTELBOX_UPSTREAM_TLS_CERT_FILE:-}"),
        ("key_file", "${env:OTELBOX_UPSTREAM_TLS_KEY_FILE:-}"),
        ("reload_interval", "${env:OTELBOX_UPSTREAM_TLS_RELOAD_INTERVAL:-1h}"),
    ],
)
def test_gateway_tls_expansions(key: str, expected: str) -> None:
    assert _GATEWAY_TLS[key] == expected


def test_gateway_compression_defaults_to_zstd() -> None:
    exporter = _edge["exporters"]["otlp_grpc/gateway"]
    assert exporter["compression"] == "${env:OTELBOX_UPSTREAM_COMPRESSION:-zstd}"


def test_gateway_tls_stays_verified() -> None:
    assert _GATEWAY_TLS["insecure"] is False


def test_gateway_retries_server_errors() -> None:
    # Without it the 2.x exporters drop an admitted record on one HTTP 5xx or
    # gRPC Internal/Unknown answer instead of retrying it on the backoff.
    exporter = _edge["exporters"]["otlp_grpc/gateway"]
    assert exporter["retry_on_failure"]["enabled"] is True
    assert exporter["retry_on_server_error"] == {"enabled": True}


def _hook_max_batch_bytes() -> int:
    # Parsed, not imported: the exporter's OpenTelemetry deps live in the hook tree's venv.
    module = ast.parse(HOOK_EXPORTER.read_text(encoding="utf-8"))
    value = next(
        ast.literal_eval(node.value)
        for node in module.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name) and target.id == "MAX_BATCH_BYTES"
            for target in node.targets
        )
    )
    assert isinstance(value, int)
    return value


_RECEIVER_HTTP_LIMITS: dict[str, int] = {
    name: receiver["protocols"]["http"]["max_request_body_size"]
    for name, receiver in _edge["receivers"].items()
    if "http" in receiver.get("protocols", {})
}
_RECEIVER_GRPC_LIMIT_MIB = _edge["receivers"]["otlp"]["protocols"]["grpc"]["max_recv_msg_size_mib"]
_EXPORTER_BATCH_MAX = _edge["exporters"]["otlp_grpc/gateway"]["sending_queue"]["batch"]["max_size"]


def test_ladder_covers_every_http_receiver() -> None:
    assert set(_RECEIVER_HTTP_LIMITS) == {"otlp", "otlp/langfuse_plugins"}


def test_hook_batch_fits_every_edge_receiver() -> None:
    hook_batch = _hook_max_batch_bytes()

    assert all(hook_batch < limit for limit in _RECEIVER_HTTP_LIMITS.values())


def test_grpc_receiver_limit_is_whole_mib_equal_to_the_http_limit() -> None:
    assert isinstance(_RECEIVER_GRPC_LIMIT_MIB, int)
    assert _RECEIVER_HTTP_LIMITS["otlp"] == _RECEIVER_GRPC_LIMIT_MIB * MIB


def test_every_receiver_limit_fits_one_exporter_batch() -> None:
    receiver_limits = [*_RECEIVER_HTTP_LIMITS.values(), _RECEIVER_GRPC_LIMIT_MIB * MIB]

    assert all(limit <= _EXPORTER_BATCH_MAX for limit in receiver_limits)


def test_exporter_batch_fits_the_gateway_ingress() -> None:
    assert _EXPORTER_BATCH_MAX < GATEWAY_INGRESS_BYTES


_GATEWAY_EXPORTER: dict[str, Any] = _edge["exporters"]["otlp_grpc/gateway"]
_STORAGE_CAP_EXPANSION = _edge["extensions"]["file_storage/gateway"]["max_size"]
_QUEUE_SIZE_EXPANSION = _GATEWAY_EXPORTER["sending_queue"]["queue_size"]
# The otelcol-otelbox timeout rule: zstd shrinks a batch at least 4x, and the slowest
# supported uplink is a 1 Mbit/s tether.
ZSTD_MIN_RATIO: Final = 4
SLOWEST_UPLINK_BYTES_PER_SECOND: Final = 125_000


def _caps(source: dict[str, Any]) -> tuple[int, int]:
    storage = _ENV_DEFAULT.fullmatch(_STORAGE_CAP_EXPANSION)
    queue = _ENV_DEFAULT.fullmatch(_QUEUE_SIZE_EXPANSION)
    assert storage is not None
    assert queue is not None
    return int(source[storage["name"]]), int(source[queue["name"]])


def _profile_default_caps() -> dict[str, str]:
    return {
        match["name"]: match["default"]
        for match in map(_ENV_DEFAULT.fullmatch, (_STORAGE_CAP_EXPANSION, _QUEUE_SIZE_EXPANSION))
        if match is not None
    }


@pytest.mark.parametrize(
    "source",
    [
        pytest.param(lambda: _render_plist("zstd"), id="launch-agent"),
        pytest.param(_validate_environment, id="validate"),
        pytest.param(_profile_default_caps, id="profile-default"),
    ],
)
def test_storage_cap_is_at_least_one_and_a_half_queues(source) -> None:
    storage, queue = _caps(source())

    assert 2 * storage >= 3 * queue


@pytest.mark.parametrize("hours", [28, 72])
def test_queue_and_storage_caps_agree_between_launch_agent_and_validate(hours: int) -> None:
    validate = _validate_environment(hours)

    assert _caps(_render_plist("zstd", outage_hours=hours)) == _caps(validate)


@pytest.mark.parametrize(("profile", "hours"), [(None, 72), ("personal", 72), ("work", 28)])
def test_each_profile_sizes_the_edge_for_its_outage(profile: str | None, hours: int) -> None:
    assert _outage_hours(profile) == hours


@pytest.mark.parametrize("hours", [28, 72])
def test_launch_agent_queue_holds_the_outage_at_2_gib_per_hour(hours: int) -> None:
    storage, queue = _caps(_render_plist("zstd", outage_hours=hours))

    assert queue == hours * 2 * 1024 * MIB
    assert storage == queue * 3 // 2


def test_exporter_timeout_lets_the_largest_compressed_batch_cross_the_slowest_uplink() -> None:
    timeout = _GATEWAY_EXPORTER["timeout"]
    assert re.fullmatch(r"\d+s", timeout)
    crossing = _EXPORTER_BATCH_MAX / ZSTD_MIN_RATIO / SLOWEST_UPLINK_BYTES_PER_SECOND

    assert int(timeout[:-1]) >= 3 * crossing


def test_full_queue_refuses_instead_of_blocking() -> None:
    assert _GATEWAY_EXPORTER["sending_queue"]["block_on_overflow"] is False


def test_redaction_keeps_token_usage_counts() -> None:
    # The `token` key pattern would otherwise mask Langfuse's usage counts.
    ignored = _edge["processors"]["redaction/secrets"]["ignored_keys"]
    assert {"llm.token_count.prompt", "llm.token_count.completion", "llm.token_count.total"} <= set(
        ignored
    )
    assert all("." in key and "*" not in key for key in ignored)


def test_self_metrics_report_storage_volume_space() -> None:
    # The only volume-space signal for a macOS edge, whose WAL can fill the disk.
    assert "host_metrics/storage" in _edge["service"]["pipelines"]["metrics/self"]["receivers"]
    scraper = _edge["receivers"]["host_metrics/storage"]["scrapers"]["filesystem"]
    assert scraper["metrics"]["system.filesystem.utilization"]["enabled"] is True


def test_langfuse_plugin_receiver_is_loopback_only_and_trace_only() -> None:
    receiver = _edge["receivers"]["otlp/langfuse_plugins"]

    assert set(receiver["protocols"]) == {"http"}
    assert receiver["protocols"]["http"]["endpoint"] == "127.0.0.1:14318"
    assert receiver["protocols"]["http"]["traces_url_path"] == ("/api/public/otel/v1/traces")


def test_langfuse_plugin_pipeline_classifies_only_its_own_traces() -> None:
    processor = _edge["processors"]["resource/langfuse_plugins"]
    pipelines = _edge["service"]["pipelines"]

    assert processor["attributes"] == [
        {
            "key": "otelbox.telemetry.class",
            "value": "llm",
            "action": "upsert",
        }
    ]
    assert "resource/langfuse_plugins" not in pipelines["traces"]["processors"]
    assert pipelines["traces/langfuse_plugins"] == {
        "receivers": ["otlp/langfuse_plugins"],
        "processors": [
            "memory_limiter",
            "resource_detection",
            "resource/langfuse_plugins",
            "redaction/secrets",
        ],
        "exporters": ["otlp_grpc/gateway"],
    }


def test_native_traces_are_stamped_for_langfuse_before_redaction() -> None:
    assert _edge["service"]["pipelines"]["traces"]["processors"] == [
        "memory_limiter",
        "resource_detection",
        "transform/langfuse_native",
        "redaction/secrets",
    ]


def test_langfuse_plugin_traces_keep_the_user_and_tags_their_sdk_states() -> None:
    processors = _edge["service"]["pipelines"]["traces/langfuse_plugins"]["processors"]

    assert "transform/langfuse_native" not in processors


def test_resource_detection_takes_the_host_name_from_the_os_only() -> None:
    detection = _edge["processors"]["resource_detection"]

    assert "system" in detection["detectors"]
    assert detection["system"]["hostname_sources"] == ["os"]


_NATIVE_STATEMENTS: list[str] = _edge["processors"]["transform/langfuse_native"]["trace_statements"]
_NATIVE_STAMP = re.compile(
    r'set\(span\.attributes\["(?P<key>[^"]+)"\], "[^"]*"\) where (?P<where>.+)'
)


def test_native_traces_take_the_langfuse_user_from_the_launch_agent() -> None:
    assert _NATIVE_STATEMENTS == [
        (
            'set(span.attributes["langfuse.user.id"], "${env:OTELBOX_LANGFUSE_USER_ID:-unknown}")'
            ' where resource.attributes["otelbox.telemetry.class"] == "llm"'
            ' and span.attributes["langfuse.user.id"] == nil'
        ),
        (
            'set(span.attributes["langfuse.trace.tags"], '
            '"${env:OTELBOX_LANGFUSE_NATIVE_TAGS:-otel-native}")'
            ' where resource.attributes["otelbox.telemetry.class"] == "llm"'
            ' and span.attributes["langfuse.trace.tags"] == nil'
        ),
    ]
    assert "OTELBOX_LANGFUSE_USER_ID" in _render_plist("zstd")


@pytest.mark.parametrize("statement", _NATIVE_STATEMENTS)
def test_native_stamps_touch_only_llm_spans_that_state_nothing(statement: str) -> None:
    (llm_class,) = _edge["processors"]["resource/langfuse_plugins"]["attributes"]
    stamp = _NATIVE_STAMP.fullmatch(statement)

    assert stamp is not None
    assert stamp["where"] == (
        f'resource.attributes["{llm_class["key"]}"] == "{llm_class["value"]}"'
        f' and span.attributes["{stamp["key"]}"] == nil'
    )


def _client_pair(present: tuple[str, ...]) -> dict[str, Any]:
    return {
        "results": [
            {"item": name, "stat": {"exists": name in present}}
            for name in ("client.crt", "client.key")
        ]
    }


_HALF_PAIR_TASK = _task("refuse half a client certificate pair")
_HALF_PAIR_CLAUSE = next(c for c in _HALF_PAIR_TASK["when"] if "selectattr" in c)


@pytest.mark.parametrize(
    ("present", "expected"),
    [
        (("client.crt", "client.key"), "False"),
        ((), "False"),
        (("client.crt",), "True"),
        (("client.key",), "True"),
    ],
)
def test_half_a_certificate_pair_fails_the_run(present: tuple[str, ...], expected: str) -> None:
    rendered = Template("{{ " + _HALF_PAIR_CLAUSE + " }}", undefined=StrictUndefined).render(
        devbox_otelbox_edge_client_pair=_client_pair(present)
    )
    assert rendered == expected


def test_half_a_certificate_pair_task_is_a_fail() -> None:
    assert "ansible.builtin.fail" in _HALF_PAIR_TASK
    assert "client.crt and client.key" in _HALF_PAIR_TASK["ansible.builtin.fail"]["msg"]


def test_complete_certificate_pair_is_validated_before_cleanup() -> None:
    validation = _task("validate the optional client certificate pair")
    validation_index = _tasks.index(validation)
    destructive_indices = [
        index
        for index, task in enumerate(_tasks)
        if "stop " in task["name"] or "WAL" in task["name"]
    ]

    argv = validation["ansible.builtin.command"]["argv"]
    assert argv[:2] == [
        "{{ ansible_playbook_python }}",
        "{{ role_path }}/../../scripts/otelbox-edge-cert-check.py",
    ]
    assert argv[2:] == [
        "{{ devbox_otelbox_edge_conf }}/client/client.crt",
        "{{ devbox_otelbox_edge_conf }}/client/client.key",
    ]
    assert destructive_indices
    assert all(validation_index < index for index in destructive_indices)
    assert validation["check_mode"] is False


def test_certificate_checker_is_executable() -> None:
    assert CERT_CHECKER.stat().st_mode & stat.S_IXUSR


def _render_boolean(expression: str, **context: object) -> str:
    environment = Environment(undefined=StrictUndefined, autoescape=True)
    environment.tests["match"] = lambda value, pattern: re.match(pattern, value) is not None
    return environment.from_string(expression).render(**context)


@pytest.mark.parametrize(
    ("exists", "returncode", "version", "compatible", "incompatible"),
    [
        (1, 0, "otelcol-otelbox version 2.1.0", "True", "False"),
        (1, 0, "otelcol-otelbox version 2.2.0", "True", "False"),
        (1, 0, "otelcol-otelbox version 2.3.0", "True", "False"),
        (1, 0, "otelcol-otelbox version 1.9.0", "False", "True"),
        (1, 0, "unexpected output", "False", "False"),
        (1, 1, "", "False", "False"),
        (0, 1, "", "False", "False"),
    ],
)
def test_existing_wal_compatibility_is_classified_explicitly(
    exists: int,
    returncode: int,
    version: str,
    compatible: str,
    incompatible: str,
) -> None:
    facts = _task("classify the current managed binary")["ansible.builtin.set_fact"]
    context = {
        "devbox_otelbox_edge_existing_bin_stat": {"stat": {"exists": bool(exists)}},
        "devbox_otelbox_edge_existing_version": {
            "rc": returncode,
            "stdout": version,
        },
        "devbox_packages": {"otelbox_edge": {"version": _otelbox_defaults["version"]}},
    }

    assert (
        _render_boolean(facts["devbox_otelbox_edge_existing_is_compatible_v2"], **context)
        == compatible
    )
    assert (
        _render_boolean(
            facts["devbox_otelbox_edge_existing_is_explicitly_incompatible"],
            **context,
        )
        == incompatible
    )


def test_wal_cleanup_requires_explicit_incompatibility() -> None:
    cleanup = _task("discard WAL from an incompatible managed collector")

    assert cleanup["when"][-1] == ("devbox_otelbox_edge_existing_is_explicitly_incompatible | bool")


def test_preflight_gate_ignores_the_client_certificate() -> None:
    # REGRESSION GUARD. devbox_otelbox_edge_preflight_ready gates the entire install —
    # binary, profile, wrapper, plist, legacy cleanup. Folding certificate presence
    # into it would turn a missing optional certificate into a kill-switch for the
    # whole collector, so the expression must not mention it at all.
    expression = _task("decide whether preflight can run")["ansible.builtin.set_fact"][
        "devbox_otelbox_edge_preflight_ready"
    ].lower()
    for token in ("client", "cert", "tls", "crt"):
        assert token not in expression


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        # Empty on purpose: the absent-certificate case is the one `validate` must cover.
        ("OTELBOX_UPSTREAM_TLS_CERT_FILE", ""),
        ("OTELBOX_UPSTREAM_TLS_KEY_FILE", ""),
        ("OTELBOX_UPSTREAM_TLS_RELOAD_INTERVAL", "1h"),
        ("OTELBOX_UPSTREAM_COMPRESSION", "zstd"),
    ],
)
def test_profile_validate_environment(key: str, expected: str) -> None:
    environment = _task("validate the pinned profile before cleanup")["environment"]
    assert key in environment
    assert environment[key] == expected


def _render_plist(
    compression: str, user_id: str = "someone@example.com", outage_hours: int = 72
) -> dict[str, Any]:
    rendered = Template(
        PLIST_TEMPLATE.read_text(encoding="utf-8"), undefined=StrictUndefined
    ).render(
        _sizing,
        ansible_facts={"env": {"HOME": "/Users/tester"}},
        devbox_packages={"otelbox_edge": {"upstream_compression": compression}},
        devbox_active_profile="personal",
        devbox_langfuse_user_id=user_id,
        devbox_otelbox_edge_outage_hours=outage_hours,
    )
    return plistlib.loads(rendered.encode("utf-8"))["EnvironmentVariables"]


@pytest.mark.parametrize("user_id", ["abrosimov.k.a@gmail.com", "R&D <tools>"])
def test_plist_renders_the_langfuse_user_from_the_variable(user_id: str) -> None:
    assert _render_plist("zstd", user_id)["OTELBOX_LANGFUSE_USER_ID"] == user_id


@pytest.mark.parametrize("user_id", ["abrosimov.k.a@gmail.com", "R&D <tools>"])
def test_profile_validate_sees_the_langfuse_user_the_launch_agent_passes(user_id: str) -> None:
    environment = _task("validate the pinned profile before cleanup")["environment"]
    rendered = Template(environment["OTELBOX_LANGFUSE_USER_ID"], undefined=StrictUndefined).render(
        devbox_langfuse_user_id=user_id
    )

    assert rendered == _render_plist("zstd", user_id)["OTELBOX_LANGFUSE_USER_ID"]


_ENV_DEFAULT = re.compile(r"\$\{env:(?P<name>\w+):-(?P<default>[^}]*)\}")


@pytest.mark.parametrize("field", ["limit_mib", "spike_limit_mib"])
def test_memory_limiter_agrees_across_profile_launch_agent_and_validate(field: str) -> None:
    expansion = _ENV_DEFAULT.fullmatch(_edge["processors"]["memory_limiter"][field])
    validate = _task("validate the pinned profile before cleanup")["environment"]

    assert expansion is not None
    assert validate[expansion["name"]] == expansion["default"]
    assert _render_plist("zstd")[expansion["name"]] == expansion["default"]


def test_plist_renders_compression_from_the_variable() -> None:
    assert _render_plist("gzip")["OTELBOX_UPSTREAM_COMPRESSION"] == "gzip"


def test_plist_compression_matches_the_role_default() -> None:
    default = _otelbox_defaults["upstream_compression"]
    assert _render_plist(default)["OTELBOX_UPSTREAM_COMPRESSION"] == default


WATCH_PLIST_TEMPLATE = (
    ROLE / "templates/darwin/Library/LaunchAgents/local.otelbox-edge-watch.plist.j2"
)
WATCH_ENTRY_POINT = REPO_ROOT / "scripts/otelbox-edge-watch.py"
_WATCH_DIR = "/Users/tester/.local/share/otelbox-edge-watch"


def _render_watch_plist() -> dict[str, Any]:
    rendered = Template(
        WATCH_PLIST_TEMPLATE.read_text(encoding="utf-8"), undefined=StrictUndefined
    ).render(
        ansible_facts={"env": {"HOME": "/Users/tester"}},
        devbox_otelbox_edge_watch_dir=_WATCH_DIR,
    )
    return plistlib.loads(rendered.encode("utf-8"))


def _block(name_suffix: str) -> dict[str, Any]:
    return next(t for t in _tasks if t["name"].endswith(name_suffix) and "block" in t)


def test_watch_reads_free_space_on_the_volume_the_edge_writes_its_wal_to() -> None:
    assert (
        _render_watch_plist()["EnvironmentVariables"]["OTELBOX_STORAGE_DIR"]
        == _render_plist("zstd")["OTELBOX_STORAGE_DIR"]
    )


def test_the_log_the_watch_names_in_its_inbox_entries_is_the_one_launchd_writes() -> None:
    plist = _render_watch_plist()

    named = plist["EnvironmentVariables"]["OTELBOX_EDGE_WATCH_LOG_FILE"]

    assert named == "/Users/tester/Library/Logs/otelbox-edge-watch.log"
    assert plist["StandardOutPath"] == named
    assert plist["StandardErrorPath"] == named


def test_watch_runs_the_deployed_entry_point_every_five_minutes() -> None:
    plist = _render_watch_plist()
    install = _block("OpenTelemetry edge watch — install and schedule")["block"]
    entry_point = next(t for t in install if t["name"].endswith("deploy the entry point"))

    assert plist["ProgramArguments"] == ["/usr/bin/python3", f"{_WATCH_DIR}/otelbox-edge-watch.py"]
    assert plist["StartInterval"] == 300
    assert entry_point["ansible.builtin.copy"]["dest"] == (
        "{{ devbox_otelbox_edge_watch_dir }}/otelbox-edge-watch.py"
    )
    assert WATCH_ENTRY_POINT.stat().st_mode & stat.S_IXUSR


def test_watch_is_installed_under_the_collector_gate() -> None:
    collector = _task("bootstrap LaunchAgent")["when"]
    install = _block("OpenTelemetry edge watch — install and schedule")["when"]

    assert install == collector[:2]
    assert install == [
        "devbox_packages.otelbox_edge.enabled | default(true)",
        "devbox_otelbox_edge_ready | bool",
    ]


def test_watch_is_removed_when_the_edge_is_disabled() -> None:
    teardown = _block("OpenTelemetry edge watch — tear down (edge disabled)")
    removal = next(t for t in teardown["block"] if "ansible.builtin.file" in t)

    assert teardown["when"] == "not (devbox_packages.otelbox_edge.enabled | default(true))"
    assert removal["loop"] == [
        "{{ devbox_otelbox_edge_watch_plist }}",
        "{{ devbox_otelbox_edge_watch_dir }}",
    ]


_DF_HEADER = "Filesystem 1024-blocks Used Available Capacity Mounted on"
_VOLUME_PROBE = "read free space on the WAL volume"
_VOLUME_REPORT = "report queues the WAL volume cannot hold"


def _volume_report(outage_hours: int, free_bytes: int) -> tuple[bool, str]:
    """Render the report task as Ansible would: its vars, its `when`, its message."""
    report = _task(_VOLUME_REPORT)
    df_line = f"/dev/disk3s5 482344960 282066944 {free_bytes // 1024} 62% /System/Volumes/Data"
    task_vars: dict[str, int | str] = dict(_sizing)

    def render(text: str) -> str:
        return Template(text, undefined=StrictUndefined).render(
            task_vars,
            devbox_otelbox_edge_outage_hours=outage_hours,
            devbox_active_profile="work",
            devbox_otelbox_edge_volume={"rc": 0, "stdout_lines": [_DF_HEADER, df_line]},
        )

    for name, expression in report["vars"].items():
        task_vars[name] = render(str(expression))
    conditions = [c for c in report["when"] if "otelbox_edge.enabled" not in c]
    fires = all(render(f"{{{{ ({condition}) }}}}") == "True" for condition in conditions)
    return fires, render(str(report["ansible.builtin.debug"]["msg"])).strip()


def test_volume_probe_reads_the_wal_directory_without_changing_anything() -> None:
    probe = _task(_VOLUME_PROBE)

    assert probe["ansible.builtin.command"]["argv"] == [
        "/bin/df",
        "-Pk",
        "{{ devbox_otelbox_edge_home }}/.local/state/otelbox/edge",
    ]
    assert probe["changed_when"] is False
    assert probe["failed_when"] is False
    assert probe["check_mode"] is False
    assert probe["when"] == "devbox_packages.otelbox_edge.enabled | default(true)"


def test_queues_larger_than_the_free_space_are_reported_at_deploy() -> None:
    # 28 h: 3 x 56 GiB plus the 512 MiB self-metrics queue = 168.5 GiB.
    fires, message = _volume_report(28, 168 * 1024**3)

    assert fires
    assert message == (
        "otelbox edge: during a 28-hour gateway outage the queues may grow to 168.5 GiB, "
        "but only 168.0 GiB is free on the WAL volume. Lower "
        "devbox_otelbox_edge_outage_hours in profiles/work.yml (each hour claims 6 GiB) "
        "or free disk space."
    )


def test_queues_that_fit_the_free_space_are_not_reported() -> None:
    fires, _message = _volume_report(28, 200 * 1024**3)

    assert not fires


def test_self_queue_constant_matches_the_profile_default() -> None:
    queue_size = _edge["exporters"]["otlp_grpc/gateway_self"]["sending_queue"]["queue_size"]

    assert queue_size == (
        f"${{env:OTELBOX_SELF_QUEUE_SIZE_BYTES:-{_sizing['devbox_otelbox_edge_self_queue_bytes']}}}"
    )


def test_one_queue_per_signal_pipeline_of_the_gateway_exporter() -> None:
    signals = {
        name.split("/")[0]
        for name, pipeline in _edge["service"]["pipelines"].items()
        if "otlp_grpc/gateway" in pipeline["exporters"]
    }

    assert len(signals) == _sizing["devbox_otelbox_edge_signal_queues"]


def test_unreadable_free_space_is_not_reported() -> None:
    assert "devbox_otelbox_edge_volume.rc == 0" in _task(_VOLUME_REPORT)["when"]
