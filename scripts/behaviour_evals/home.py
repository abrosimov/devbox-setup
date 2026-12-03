from __future__ import annotations

import getpass
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Final

from ai_config.templating import TemplateError, load_template_variables
from throwaway import ThrowawayHome, assert_throwaway

from .model import AuthenticationError, DeploySettings, JsonValue, SetupError
from .parse import parse_deploy_settings, parse_settings_document

KEYCHAIN_SERVICE: Final = "devbox-claude-eval-token"
_CREDENTIAL_VARIABLES: Final = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")
# Kept although they start with CLAUDE: the first is set by ThrowawayHome to the
# throwaway, the second is the credential when it is passed explicitly.
_KEPT_CLAUDE_VARIABLES: Final = frozenset({"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN"})
# Eval sessions must not reach the operator's OTLP collector or Langfuse: without
# these, Claude Code's OTel export stays off and the Langfuse hook finds no keys.
_TELEMETRY_PREFIXES: Final = ("OTEL_", "CC_LANGFUSE_", "LANGFUSE_")
_TELEMETRY_SWITCHES: Final = frozenset(
    {"CLAUDE_CODE_ENABLE_TELEMETRY", "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA"}
)
_SETTINGS_FILE: Final = ".claude/settings.json"
_HOME_READ_RULE: Final = re.compile(r"Read\(~/(?P<rest>.+)\)")
_DOT_AI: Final = Path("roles/devbox/files/dot_ai")
_DOT_CLAUDE: Final = Path("roles/devbox/files/dot_claude")
_DELEGATION_MARKER: Final = "<!-- delegation-rules -->"
# ai-config resolves keychain bindings through `security` on PATH; the stub keeps
# the reconcile off the operator's Keychain, as tests/live/generation.py does.
_STUB_DIRECTORY: Final = ".local/behaviour-evals-stubs"
_KEYCHAIN_STUB: Final = "#!/bin/sh\nprintf 'behaviour-eval-placeholder\\n'\n"
_AI_CONFIG_TIMEOUT_SECONDS: Final = 300.0
_UV_SYNC_TIMEOUT_SECONDS: Final = 600.0
_UV_CACHE_TIMEOUT_SECONDS: Final = 30.0
# Reading the item may raise a Keychain approval dialog the operator has to answer.
_KEYCHAIN_TIMEOUT_SECONDS: Final = 120.0
_AUTH_STATUS_TIMEOUT_SECONDS: Final = 60.0
_HOW_TO_AUTHENTICATE: Final = (
    "no credential for the eval sessions. Export ANTHROPIC_API_KEY or "
    "CLAUDE_CODE_OAUTH_TOKEN, or run `claude setup-token` once and store the token it "
    f'prints with: security add-generic-password -U -s {KEYCHAIN_SERVICE} -a "$USER" -w'
)


def deploy_template_home(ref_root: Path, profile: str, destination: Path) -> ThrowawayHome:
    home = ThrowawayHome.create(destination)
    settings = _deploy_settings(ref_root, profile)
    home.write(
        ".claude/CLAUDE.md", assemble_root_rules(ref_root, lean=settings.ai_lean), mode=0o644
    )
    for directory in settings.ai_managed_dirs:
        excluded = settings.excluded(directory)
        suffix = "" if directory == "skills" else ".md"
        _copy_directory(
            ref_root / _DOT_AI / directory,
            home.resolve(f".claude/{directory}"),
            skip=frozenset(f"{name}{suffix}" for name in excluded),
        )
    for directory in settings.claude_managed_dirs:
        _copy_directory(
            ref_root / _DOT_CLAUDE / directory,
            home.resolve(f".claude/{directory}"),
            skip=frozenset(),
        )
    environment = _setup_environment(home)
    if home.resolve(".claude/bin/pyproject.toml").is_file():
        _run_setup(
            ["uv", "sync", "--frozen", "--no-dev"],
            cwd=home.resolve(".claude/bin"),
            environment=environment,
            timeout=_UV_SYNC_TIMEOUT_SECONDS,
        )
    _run_setup(
        [
            str(ref_root / "scripts" / "ai-config"),
            "apply",
            "claude",
            "--repo-root",
            str(ref_root),
            "--home",
            str(home.path),
            "--profile",
            profile,
            "--json",
        ],
        cwd=ref_root,
        environment=environment,
        timeout=_AI_CONFIG_TIMEOUT_SECONDS,
    )
    _isolate_settings(home.resolve(_SETTINGS_FILE), Path.home())
    return home


def assemble_root_rules(ref_root: Path, *, lean: bool) -> str:
    # Mirrors the Claude root-rules task in install_configs.yml: Ansible's file
    # lookup strips trailing whitespace, and the literal block adds one newline
    # after each part.
    core = _read(ref_root / _DOT_AI / "USER_AUTHORITY_PROTOCOL.md").rstrip()
    adapter = _read(ref_root / _DOT_CLAUDE / "CLAUDE_ADAPTER.md").rstrip()
    delegation_file = "CLAUDE_DELEGATION_LEAN.md" if lean else "CLAUDE_DELEGATION.md"
    delegation = _read(ref_root / _DOT_CLAUDE / delegation_file).rstrip()
    return f"{core}\n{adapter.replace(_DELEGATION_MARKER, delegation)}\n"


def clone_home(template: ThrowawayHome, destination: Path) -> ThrowawayHome:
    target = assert_throwaway(destination)
    shutil.copytree(template.path, target, symlinks=True)
    return ThrowawayHome.create(target)


def resolve_credentials() -> dict[str, str]:
    for name in _CREDENTIAL_VARIABLES:
        value = os.environ.get(name)
        if value:
            return {name: value}
    security = shutil.which("security")
    if security is None:
        raise AuthenticationError(_HOW_TO_AUTHENTICATE)
    try:
        completed = subprocess.run(
            [
                security,
                "find-generic-password",
                "-s",
                KEYCHAIN_SERVICE,
                "-a",
                getpass.getuser(),
                "-w",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=_KEYCHAIN_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise AuthenticationError(_HOW_TO_AUTHENTICATE) from error
    token = completed.stdout.strip()
    if completed.returncode != 0 or not token:
        raise AuthenticationError(_HOW_TO_AUTHENTICATE)
    return {"CLAUDE_CODE_OAUTH_TOKEN": token}


def session_environment(home: ThrowawayHome, credentials: dict[str, str]) -> dict[str, str]:
    return _isolated_environment(home, credentials)


def check_authentication(claude: str, home: ThrowawayHome, credentials: dict[str, str]) -> None:
    try:
        completed = subprocess.run(
            [claude, "auth", "status"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=_AUTH_STATUS_TIMEOUT_SECONDS,
            cwd=home.path,
            env=session_environment(home, credentials),
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        message = f"`claude auth status` did not answer within {_AUTH_STATUS_TIMEOUT_SECONDS:.0f}s"
        raise AuthenticationError(message) from error
    if completed.returncode != 0:
        message = (
            "Claude Code reports no usable login with the eval credential "
            f"(`claude auth status` exited {completed.returncode}): "
            f"{completed.stdout.strip()} {completed.stderr.strip()}\n{_HOW_TO_AUTHENTICATE}"
        )
        raise AuthenticationError(message)


def _deploy_settings(ref_root: Path, profile: str) -> DeploySettings:
    try:
        variables = load_template_variables(ref_root, profile)
    except TemplateError as error:
        message = f"cannot load the role variables of {ref_root} for profile {profile}: {error}"
        raise SetupError(message) from error
    return parse_deploy_settings(variables, f"{ref_root} (profile {profile})")


def _copy_directory(source: Path, destination: Path, *, skip: frozenset[str]) -> None:
    if not source.is_dir():
        message = f"the ref has no {source}, which the playbook deploys"
        raise SetupError(message)

    def ignore(directory: str, names: list[str]) -> set[str]:
        return set(names) & skip if Path(directory) == source else set()

    shutil.copytree(source, destination, symlinks=True, ignore=ignore, dirs_exist_ok=True)


def _isolated_environment(
    home: ThrowawayHome, extra: dict[str, str], *, search_path: str | None = None
) -> dict[str, str]:
    overrides = {"XDG_CONFIG_HOME": str(home.path / ".config"), **extra}
    if search_path is not None:
        overrides["PATH"] = search_path
    environment = home.environment(**overrides)
    # The parent may itself be a Claude Code session; its session variables and
    # telemetry settings must not leak into the session under test, and a
    # credential reaches only the processes it is passed to explicitly.
    return {
        name: value
        for name, value in environment.items()
        if not _is_telemetry_variable(name)
        and (name not in _CREDENTIAL_VARIABLES or name in extra)
        and (not name.startswith("CLAUDE") or name in _KEPT_CLAUDE_VARIABLES)
    }


def _isolate_settings(settings_path: Path, operator_home: Path) -> None:
    if not settings_path.is_file():
        return
    document = parse_settings_document(_read(settings_path), str(settings_path))
    stripped = _strip_telemetry(document)
    denied = _deny_operator_home_reads(document, operator_home)
    if not (stripped or denied):
        return
    try:
        settings_path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    except OSError as error:
        message = f"cannot write {settings_path}: {error}"
        raise SetupError(message) from error


def _strip_telemetry(document: dict[str, JsonValue]) -> bool:
    # The ref's settings `env` would put the telemetry variables back into the session.
    match document:
        case {"env": dict(env)}:
            document["env"] = {
                name: value for name, value in env.items() if not _is_telemetry_variable(name)
            }
            return True
        case _:
            return False


def _deny_operator_home_reads(document: dict[str, JsonValue], operator_home: Path) -> bool:
    # `~` in the ref's rules resolves to the throwaway HOME, which would leave the
    # operator's real ~/.ssh readable; the `//` prefix makes a rule path absolute.
    match document:
        case {"permissions": {"deny": list(deny)}}:
            pass
        case _:
            return False
    added: list[JsonValue] = []
    for rule in deny:
        match rule:
            case str(text):
                home_rule = _HOME_READ_RULE.fullmatch(text)
            case _:
                home_rule = None
        if home_rule is None:
            continue
        absolute = f"Read(/{operator_home.as_posix()}/{home_rule.group('rest')})"
        if absolute not in deny and absolute not in added:
            added.append(absolute)
    deny.extend(added)
    return bool(added)


def _is_telemetry_variable(name: str) -> bool:
    return name.startswith(_TELEMETRY_PREFIXES) or name in _TELEMETRY_SWITCHES


def _setup_environment(home: ThrowawayHome) -> dict[str, str]:
    stub = home.write(f"{_STUB_DIRECTORY}/security", _KEYCHAIN_STUB, mode=0o755)
    search_path = os.pathsep.join((str(stub.parent), os.environ.get("PATH", "")))
    extra: dict[str, str] = {}
    cache = _operator_uv_cache()
    if cache is not None:
        extra["UV_CACHE_DIR"] = cache
    return _isolated_environment(home, extra, search_path=search_path)


def _operator_uv_cache() -> str | None:
    # Without this, uv under the throwaway HOME would fill an empty cache from the
    # network on every run.
    if "UV_CACHE_DIR" in os.environ:
        return None
    try:
        completed = subprocess.run(
            ["uv", "cache", "dir"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=_UV_CACHE_TIMEOUT_SECONDS,
            check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None
    cache = completed.stdout.strip()
    return cache if completed.returncode == 0 and cache else None


def _run_setup(argv: list[str], *, cwd: Path, environment: dict[str, str], timeout: float) -> None:
    try:
        completed = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=cwd,
            env=environment,
            check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        message = f"{' '.join(argv)} could not complete: {error}"
        raise SetupError(message) from error
    if completed.returncode != 0:
        message = (
            f"{' '.join(argv)} exited {completed.returncode}\n"
            f"stdout: {completed.stdout}\nstderr: {completed.stderr}"
        )
        raise SetupError(message)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        message = f"cannot read {path}: {error}"
        raise SetupError(message) from error
