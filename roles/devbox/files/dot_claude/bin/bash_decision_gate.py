#!/usr/bin/env python3
"""bash_decision_gate — unified PreToolUse hook for Bash tool calls.

Replaces ``pre_bash_safety_gate.py`` (deny rules) and
``permission_auto_approve.py`` (allow signal) with a single hook driven
by bashlex AST analysis.

Three phases:

  Phase 1 — DENY rules (ported from safety_gate)
      First-match-wins table of categorical denials: rm-rf outside safe
      paths, force-push, push to protected branches, amend, --no-verify,
      reset --hard, clean -f, wholesale checkout/restore, destructive
      SQL, lint-suppression via bash writers, heredocs.

  Phase 2 — Structural ALLOW analysis (bashlex AST)
      For every CommandNode reachable in the tree (including those
      nested in command substitutions, process substitutions, and the
      argument of ``bash -c`` recursively parsed), five checks:
        (a) interpreter inline-exec (python -c, eval, ...) → deny
            with hint pointing at ai/tools/<area>/<slug>/ and its tool.json
        (b) shell inline-exec (bash -c) → recursive bashlex.parse on
            the inner script; inner failures propagate
        (c) system-protected path (~/.ssh, /etc/shadow, *.pem) → deny
        (d) audit-dir protection — deleting/moving/overwriting
            <repository root>/ai/tools/** or the frozen
            <repository root>/ai/scripts/** → deny
        (e) write-escape — known write commands targeting paths outside
            (effective_cwd, allowed_dirs, /tmp, $TMPDIR) → deny
        (f) redundant-cd — leading ``cd <path>`` whose resolved target is
            already effective_cwd → deny (Shell discipline)
        (g) cluster-mutation — kubectl apply/delete/patch/scale/edit/replace and
            rollout restart, helm upgrade/install/uninstall/rollback, oi
            deploy/upgrade, k3d cluster create/delete, the installer's
            localcluster up.sh/down.sh, make cleanup/prepare-cluster → ask,
            unless kubectl/helm name the local cluster (--context
            k3d-localcluster, or a localcluster --kubeconfig). A deny in any
            other segment still wins over the ask.
      effective_cwd tracks ``cd <path> &&`` and ``git -C <path>`` shifts.

  Phase 3 — Positive allow signal
      Every command segment must match a Bash(…) pattern from
      ~/.claude/settings.json ``permissions.allow``. Built-ins (cd, true,
      test, ...) skip this check. If all segments match → allow; else
      → defer (Claude Code's matcher handles).

Telemetry: every non-allow outcome (deny / defer / parse failure) appends
a JSONL record to ~/.claude/state/missed_approvals/YYYY/MM/DD/HH.jsonl
(UTC sharded). Consumed by the techne-fewer-permission-prompts skill.
"""

from __future__ import annotations

import contextlib
import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bashlex
import bashlex.errors
import branch_name_guard
from _claude_lib import env, hooks

# ============================================================
# CONSTANTS — Phase 1 (ported from safety_gate)
# ============================================================

SAFE_RM_BASENAMES: Final[frozenset[str]] = frozenset(
    {
        "node_modules",
        ".venv",
        "venv",
        "dist",
        "build",
        "target",
        ".next",
        ".cache",
        ".pytest_cache",
        "__pycache__",
        ".pyrefly_cache",
        ".ruff_cache",
        ".tox",
        ".parcel-cache",
        "coverage",
        "htmlcov",
        ".turbo",
        ".vite",
    },
)

LINT_SUPPRESSION_TOKENS: Final[tuple[str, ...]] = (
    "noqa",
    "nolint",
    "ts-ignore",
    "ts-expect-error",
    "eslint-disable",
    "type: ignore",
    "type:ignore",
    # pyrefly's own writer emits `# pyrefly: ignore [bad-return]` — with a space
    # before the bracket — so a token spelled `pyrefly: ignore[` would never
    # match what the tool actually produces. Both spacings are carried for the
    # same reason `type: ignore` carries both: one is what the tool writes, the
    # other is what a human hand-writes. The prefix also covers the file-level
    # blanket `# pyrefly: ignore-errors`.
    "pyrefly: ignore",
    "pyrefly:ignore",
    "SuppressWarnings",
)

FILE_WRITER_TOKENS: Final[tuple[str, ...]] = (
    "sed",
    "echo",
    "printf",
    "cat",
    "tee",
    "perl",
    "python",
    "ruby",
    "awk",
)

SQL_TOOL_NAMES: Final[frozenset[str]] = frozenset(
    {"psql", "mysql", "mariadb", "sqlite3", "cockroach"},
)
SQL_EXEC_FLAGS: Final[frozenset[str]] = frozenset({"-c", "-e", "--command", "--execute"})
SQL_DESTRUCTIVE_RE: Final[re.Pattern[str]] = re.compile(
    r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE(\s+TABLE)?)\b",
    re.IGNORECASE,
)

# git's own global options (those accepted before the subcommand) that consume
# the next argv element — needed to find the real subcommand in `git -C /repo stash`.
GIT_GLOBAL_VALUE_OPTS: Final[frozenset[str]] = frozenset(
    {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"},
)

# `<section>.autostash` in a `git -c key[=value]` payload. A bare key means true.
GIT_AUTOSTASH_CONFIG_RE: Final[re.Pattern[str]] = re.compile(
    r"(?:^|\.)autostash(?:=(?P<value>.*))?$",
    re.IGNORECASE,
)
GIT_CONFIG_TRUE_VALUES: Final[frozenset[str]] = frozenset({"true", "1", "yes", "on"})


# ============================================================
# CONSTANTS — Phase 2 (AST analysis)
# ============================================================

INTERP_INLINE_BIN: Final[frozenset[str]] = frozenset(
    {"python", "python3", "node", "ruby", "perl"},
)
INTERP_INLINE_FLAGS: Final[frozenset[str]] = frozenset({"-c", "-e", "-m"})
SHELL_INLINE_BIN: Final[frozenset[str]] = frozenset({"bash", "sh", "zsh", "fish"})
DOT_SOURCE: Final[frozenset[str]] = frozenset({"eval", "exec", "source", "."})

# Glob patterns matched against any positional argument literal.
# fnmatch — case-sensitive; sufficient for the conventional secret locations.
SECRET_GLOBS: Final[tuple[str, ...]] = (
    "~/.ssh",
    "~/.ssh/*",
    "~/.ssh/**",
    "~/.aws",
    "~/.aws/*",
    "~/.aws/**",
    "~/.gnupg",
    "~/.gnupg/*",
    "~/.gnupg/**",
    "~/.password-store",
    "~/.password-store/*",
    "~/.password-store/**",
    "~/.config/op",
    "~/.config/op/*",
    "~/.config/op/**",
    "/etc/shadow",
    "/etc/sudoers",
    "/etc/sudoers.d/*",
    "/etc/master.passwd",
    "*.pem",
    "*.key",
    "**/*.pem",
    "**/*.key",
)

AUDIT_DIR_REL: Final[str] = "ai/scripts"
TOOLS_DIR_REL: Final[str] = "ai/tools"

# Commands whose argv targets are paths and which mutate the filesystem.
# Conservative: known writes only; unknown commands skip (e) and fall through
# to the positive-allow phase.
WRITE_COMMANDS: Final[frozenset[str]] = frozenset(
    {
        "rm",
        "rmdir",
        "unlink",
        "shred",
        "mv",
        "cp",
        "install",
        "mkdir",
        "touch",
        "chmod",
        "chown",
        "chgrp",
        "chflags",
        "ln",
        "link",
        "tee",
        "patch",
        "dd",
        "rsync",
    },
)

# Commands whose write behaviour depends on flags — special-cased.
AMBIGUOUS_COMMANDS: Final[frozenset[str]] = frozenset(
    {"sed", "awk", "find", "tar", "unzip", "gzip", "git"},
)

GIT_WRITE_SUBCMDS: Final[frozenset[str]] = frozenset(
    {
        "add",
        "commit",
        "rm",
        "mv",
        "checkout",
        "switch",
        "restore",
        "stash",
        "push",
        "pull",
        "fetch",
        "merge",
        "rebase",
        "reset",
        "revert",
        "cherry-pick",
        "apply",
        "am",
        "clean",
        "gc",
        "prune",
        "init",
        "clone",
        "tag",
    },
)

# Shell built-ins / pure-syntactic / always-safe — skip positive-allow check.
BUILTIN_SAFE: Final[frozenset[str]] = frozenset(
    {"cd", "true", "false", "test", "[", ":", "pwd", "echo", "printf"},
)

# Redirect target whitelist — always-writable destinations.
ALWAYS_WRITABLE_PREFIXES: Final[tuple[str, ...]] = (
    "/dev/null",
    "/dev/stderr",
    "/dev/stdout",
)


# ============================================================
# TYPES
# ============================================================


@dataclass(frozen=True)
class Decision:
    behavior: Literal["allow", "deny", "ask", "defer"]
    reason: str | None = None
    rule: str | None = None


ALLOW_DECISION: Final[Decision] = Decision("allow")
DEFER_DECISION: Final[Decision] = Decision("defer")


@dataclass(frozen=True)
class _Phase1LegacyDecision:
    """Legacy Decision shape (pre-unification) — kept so the ported
    ``test_pre_bash_safety_gate.py`` suite continues to compile against the
    same helpers. Production code uses :class:`Decision` instead.
    """

    blocked: bool
    rule_name: str | None = None
    message: str | None = None


@dataclass(frozen=True)
class Ctx:
    cmd: str
    argv: list[str]


# ============================================================
# Phase 1 helpers (ported verbatim from safety_gate)
# ============================================================


def _tool(argv: list[str]) -> str:
    return Path(argv[0]).name if argv else ""


def _current_branch() -> str:
    try:
        out = subprocess.check_output(
            ["git", "branch", "--show-current"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        )
        return out.strip()
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def _project_root_from_cwd() -> Path | None:
    try:
        cwd = Path.cwd().resolve()
    except (OSError, RuntimeError):
        return None
    for ancestor in (cwd, *cwd.parents):
        if (ancestor / ".git").is_dir():
            return ancestor
    return None


def _is_within_project_tmp(path: str) -> bool:
    project_root = _project_root_from_cwd()
    if project_root is None:
        return False
    try:
        p = Path(path)
        if not p.is_absolute():
            p = project_root / p
        abs_path = p.resolve(strict=False)
        safe_root = (project_root / "tmp").resolve(strict=False)
    except (OSError, RuntimeError):
        return False
    if abs_path == safe_root:
        return False
    try:
        abs_path.relative_to(safe_root)
    except ValueError:
        return False
    return True


def _is_safe_rm_path(path: str) -> bool:
    if path.startswith(("$TMPDIR", "${TMPDIR}", "$TMP", "${TMP}")):
        return True
    # The literal is the path being classified, not a path this process writes
    # to: recognising the system temp directory by name is the whole job of the
    # check, so there is nothing to parameterise away.
    if path.startswith("/tmp/") or path.rstrip("/") == "/tmp":  # noqa: S108 -- subject of the check
        return True
    tmpdir = os.environ.get("TMPDIR", "")
    if tmpdir:
        try:
            abs_path = str(Path(path).absolute())
            abs_tmp = str(Path(tmpdir).absolute()).rstrip("/")
            if abs_path == abs_tmp or abs_path.startswith(abs_tmp + "/"):
                return True
        except (ValueError, OSError):
            pass
    if _is_within_project_tmp(path):
        return True
    parts = path.replace("\\", "/").strip("/").split("/")
    return any(p in SAFE_RM_BASENAMES for p in parts)


def _protected_branches() -> frozenset[str]:
    raw = os.environ.get("CC_PROTECTED_BRANCHES", "main,master")
    return frozenset(b.strip() for b in raw.split(",") if b.strip())


def _refspec_target(refspec: str) -> str:
    target = refspec.split(":", 1)[1] if ":" in refspec else refspec
    target = target.removeprefix("+")
    if target.startswith("refs/heads/"):
        return target[len("refs/heads/") :]
    if target.startswith("refs/remotes/"):
        parts = target.split("/", 3)
        if len(parts) == 4:
            return parts[3]
    return target


def _matches_protected(branch: str, patterns: frozenset[str]) -> bool:
    if not branch:
        return False
    return any(fnmatch.fnmatchcase(branch, p) for p in patterns)


def _push_positionals(argv: list[str]) -> list[str]:
    return [a for a in argv[2:] if not a.startswith("-")]


def _parse_rm_args(argv: list[str]) -> tuple[bool, bool, list[str]]:
    has_recursive = False
    has_force = False
    paths: list[str] = []
    for arg in argv:
        if arg == "--":
            continue
        if arg == "--recursive":
            has_recursive = True
        elif arg == "--force":
            has_force = True
        elif arg.startswith("-") and not arg.startswith("--"):
            if "r" in arg or "R" in arg:
                has_recursive = True
            if "f" in arg:
                has_force = True
        else:
            paths.append(arg)
    return has_recursive, has_force, paths


# ============================================================
# Phase 1 rules
# ============================================================


def rule_heredoc(ctx: Ctx) -> str | None:
    if "<<" in ctx.cmd:
        return (
            "Use the Write tool to create files or Edit to modify them. "
            "Do not use Bash heredocs (<<). Write/Edit are auto-approved in "
            "acceptEdits mode and produce cleaner diffs."
        )
    return None


def rule_commit_on_main(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 2
        and ctx.argv[1] == "commit"
        and _matches_protected(_current_branch(), _protected_branches())
    ):
        return "Cannot commit on a protected branch. Create a feature branch from it first."
    return None


def rule_merge_on_main(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 2
        and ctx.argv[1] == "merge"
        and _matches_protected(_current_branch(), _protected_branches())
    ):
        return "Cannot merge into a protected branch. Use a feature branch instead."
    return None


def rule_rebase_on_protected(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 2
        and ctx.argv[1] == "rebase"
        and _matches_protected(_current_branch(), _protected_branches())
    ):
        return "Cannot rebase a protected branch. Rebase only your own feature branch."
    return None


# `--force-with-lease` is allowed: it refuses to overwrite commits it has not
# seen, and rule_push_to_protected still stops it reaching main/master, so it
# only ever rewrites the agent's own feature branch after a rebase.
def rule_force_push(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "git" or len(ctx.argv) < 2 or ctx.argv[1] != "push":
        return None
    msg = (
        "Force push is not allowed. After a rebase of your own feature branch use "
        "--force-with-lease; otherwise push normally or ask the user."
    )
    for arg in ctx.argv[2:]:
        if arg == "-f":
            return msg
        if arg == "--force" or arg.startswith("--force="):
            return msg
        if arg.startswith("--"):
            continue
        if arg.startswith("+") or ":+" in arg:
            return msg
    return None


def rule_push_mirror_all(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "git" or len(ctx.argv) < 2 or ctx.argv[1] != "push":
        return None
    for arg in ctx.argv[2:]:
        if arg in {"--mirror", "--all", "--tags"}:
            return (
                "git push --mirror/--all/--tags is not allowed (pushes many refs). "
                "Push specific branches instead."
            )
    return None


def rule_push_delete_branch(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "git" or len(ctx.argv) < 2 or ctx.argv[1] != "push":
        return None
    msg = (
        "Branch deletion via git push is not allowed. Ask the user before deleting remote branches."
    )
    for arg in ctx.argv[2:]:
        if arg == "--delete":
            return msg
        if arg.startswith(":") and len(arg) > 1:
            return msg
    return None


def rule_push_to_protected(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "git" or len(ctx.argv) < 2 or ctx.argv[1] != "push":
        return None
    positionals = _push_positionals(ctx.argv)
    # Without a refspec git pushes the current branch, so that is the target.
    refspecs = positionals[1:] or ["HEAD"]
    protected = _protected_branches()
    for refspec in refspecs:
        target = _refspec_target(refspec)
        if target == "HEAD":
            target = _current_branch()
        if _matches_protected(target, protected):
            return (
                f"Cannot push to protected branch '{target}'. "
                "Use a feature branch and open a PR/MR."
            )
    return None


def rule_amend(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 2
        and ctx.argv[1] == "commit"
        and "--amend" in ctx.argv
    ):
        return "Amending commits is not allowed. Create a new commit instead."
    return None


def rule_no_verify(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 2
        and ctx.argv[1] == "commit"
        and "--no-verify" in ctx.argv
    ):
        return "--no-verify is not allowed. Fix pre-commit hook issues instead of bypassing."
    return None


def rule_lint_suppression_via_bash(ctx: Ctx) -> str | None:
    if not any(t in ctx.cmd for t in LINT_SUPPRESSION_TOKENS):
        return None
    if any(t in ctx.cmd for t in FILE_WRITER_TOKENS):
        return (
            "Detected Bash command that writes lint suppression directives to files. "
            "Use the Edit tool instead, and fix the underlying issue rather than suppressing it."
        )
    return None


def rule_rm_rf(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "rm":
        return None
    has_recursive, has_force, paths = _parse_rm_args(ctx.argv[1:])
    if not (has_recursive and has_force) or not paths:
        return None
    unsafe = [p for p in paths if not _is_safe_rm_path(p)]
    if unsafe:
        return (
            f"rm -rf outside known-safe paths is not allowed. "
            f"Unsafe targets: {' '.join(unsafe)}. "
            "State the path and ask the user before proceeding."
        )
    return None


def rule_git_reset_hard(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 2
        and ctx.argv[1] == "reset"
        and "--hard" in ctx.argv
    ):
        return "git reset --hard destroys uncommitted work. Ask the user before running."
    return None


def rule_git_clean(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "git" or len(ctx.argv) < 2 or ctx.argv[1] != "clean":
        return None
    for arg in ctx.argv[2:]:
        if arg == "--force":
            return "git clean --force destroys untracked work. Ask the user before running."
        if arg.startswith("-") and not arg.startswith("--") and "f" in arg:
            return "git clean -f destroys untracked work. Ask the user before running."
    return None


def rule_wholesale_checkout_restore(ctx: Ctx) -> str | None:
    if _tool(ctx.argv) != "git" or len(ctx.argv) < 2:
        return None
    if ctx.argv[1] == "checkout" and len(ctx.argv) >= 3 and ctx.argv[-1] == ".":
        return (
            "Wholesale `git checkout .` discards local edits. Restore named files or ask the user."
        )
    if ctx.argv[1] == "restore" and len(ctx.argv) >= 3 and ctx.argv[-1] == ".":
        return (
            "Wholesale `git restore .` discards local edits. Restore named files or ask the user."
        )
    return None


def rule_branch_force_delete(ctx: Ctx) -> str | None:
    if (
        _tool(ctx.argv) == "git"
        and len(ctx.argv) >= 3
        and ctx.argv[1] == "branch"
        and "-D" in ctx.argv
    ):
        return "git branch -D force-deletes unmerged branches. Use -d, or ask the user."
    return None


def rule_branch_name_slash(ctx: Ctx) -> str | None:
    # Branch names are flat (PROJ-123_short_description); "feat/x"-style prefixes
    # are denied for every agent. The parser lives in branch_name_guard.py so the
    # Codex hook enforces the identical rule; it reads ctx.cmd, not ctx.argv,
    # because it splits chains (`&&`, `;`) and `sh -c` payloads itself.
    name = branch_name_guard.slashed_branch(ctx.cmd)
    return branch_name_guard.reason(name) if name else None


def _git_subcommand(argv: list[str]) -> str | None:
    """First non-option token after ``git``, skipping git's global options.

    ``git -C /repo -c foo.bar=1 stash push`` → ``stash``.
    """
    i = 1
    while i < len(argv):
        arg = argv[i]
        if arg in GIT_GLOBAL_VALUE_OPTS:
            i += 2
            continue
        if arg.startswith("-"):
            i += 1
            continue
        return arg
    return None


def _git_config_payloads(argv: list[str]) -> Iterator[str]:
    """Values passed via ``git -c <key>[=<value>]`` in either spelling."""
    for i, arg in enumerate(argv):
        if arg == "-c" and i + 1 < len(argv):
            yield argv[i + 1]
        elif arg.startswith("-c") and not arg.startswith("--") and len(arg) > 2:
            yield arg[2:]


def rule_git_stash(ctx: Ctx) -> str | None:
    # Hard deny, every form — including read-only `git stash list`. Stashes hide
    # work in a place nobody reviews: an agent that stashes to "clean the tree"
    # routinely never pops it, and the next branch switch buries it for good.
    # `--autostash` on rebase/merge/pull is the same hazard wearing a flag.
    if _tool(ctx.argv) != "git":
        return None
    msg = (
        "git stash is denied in every form (including list/show and "
        "--autostash). Stashed work goes unreviewed and gets lost. Commit to a "
        "WIP commit or a scratch branch instead, or ask the user."
    )
    if _git_subcommand(ctx.argv) == "stash":
        return msg
    if "--autostash" in ctx.argv[1:]:
        return msg
    for payload in _git_config_payloads(ctx.argv[1:]):
        m = GIT_AUTOSTASH_CONFIG_RE.search(payload)
        if m is None:
            continue
        value = m.group("value")
        if value is None or value.strip().lower() in GIT_CONFIG_TRUE_VALUES:
            return msg
    return None


def rule_destructive_sql(ctx: Ctx) -> str | None:
    tool = _tool(ctx.argv)
    if tool not in SQL_TOOL_NAMES:
        return None
    for i, arg in enumerate(ctx.argv[1:], start=1):
        sql_payload: str | None = None
        if arg in SQL_EXEC_FLAGS and i + 1 < len(ctx.argv):
            sql_payload = ctx.argv[i + 1]
        elif arg.startswith(("--command=", "--execute=")):
            sql_payload = arg.split("=", 1)[1]
        if sql_payload and SQL_DESTRUCTIVE_RE.search(sql_payload):
            return f"Destructive SQL detected in {tool}. Confirm with the user before running."
    return None


RuleFn = Callable[[Ctx], str | None]

PHASE1_RULES: Final[list[tuple[str, RuleFn]]] = [
    ("heredoc", rule_heredoc),
    # Before the branch-scoped git rules: `git merge --autostash` on main must
    # report the stash hazard, not the (also true) "cannot merge into main".
    ("git-stash", rule_git_stash),
    ("commit-on-main", rule_commit_on_main),
    ("merge-on-main", rule_merge_on_main),
    ("rebase-on-protected", rule_rebase_on_protected),
    ("force-push", rule_force_push),
    ("push-mirror-all", rule_push_mirror_all),
    ("push-delete-branch", rule_push_delete_branch),
    ("push-to-protected", rule_push_to_protected),
    ("amend", rule_amend),
    ("no-verify", rule_no_verify),
    ("lint-suppression-via-bash", rule_lint_suppression_via_bash),
    ("rm-rf", rule_rm_rf),
    ("git-reset-hard", rule_git_reset_hard),
    ("git-clean", rule_git_clean),
    ("wholesale-checkout-restore", rule_wholesale_checkout_restore),
    ("branch-force-delete", rule_branch_force_delete),
    ("branch-name-slash", rule_branch_name_slash),
    ("destructive-sql", rule_destructive_sql),
]


def phase1_check(cmd: str) -> Decision:
    try:
        argv = shlex.split(cmd, comments=False, posix=True)
    except ValueError:
        argv = []
    ctx = Ctx(cmd=cmd, argv=argv)
    for name, rule in PHASE1_RULES:
        msg = rule(ctx)
        if msg:
            return Decision(
                behavior="deny",
                reason=f"BLOCKED [{name}]: {msg}",
                rule=name,
            )
    return DEFER_DECISION


def evaluate_phase1_legacy(cmd: str) -> _Phase1LegacyDecision:
    """Phase-1-only evaluation in the pre-unification Decision shape.

    Exists so the ~110 existing safety_gate rule tests still run unchanged
    against the new module — they only need an import-site swap. New code
    should call :func:`phase1_check` or the top-level :func:`evaluate`.
    """
    d = phase1_check(cmd)
    if d.behavior == "deny":
        msg = d.reason or ""
        prefix = f"BLOCKED [{d.rule}]: "
        msg = msg.removeprefix(prefix)
        return _Phase1LegacyDecision(blocked=True, rule_name=d.rule, message=msg)
    return _Phase1LegacyDecision(blocked=False)


# ============================================================
# Phase 2 — AST analysis
# ============================================================


_NEW_TOOL_HINT: Final[str] = (
    "A new tool goes in ai/tools/<area>/<slug>/ at the repository root, or "
    "ai/tools/probes/<yyyy-mm>/<slug>/ for a one-off probe, with its tool.json "
    "manifest; then regenerate the catalogue ai/tools/index.json with "
    "`go run github.com/abrosimov/ergaleia@latest agent-tools index` "
    "instead of editing it."
)

_INTERP_DENY_REASON: Final[str] = (
    "Inline execution via an interpreter (-c/-e/-m) or eval/exec/source is not "
    f"allowed. Write the code as a tool and run it by path. {_NEW_TOOL_HINT} "
    "Change an existing tool with the Edit/Write tools."
)

_SENSITIVE_PATH_DENY_REASON: Final[str] = (
    "Path '{path}' содержит секреты (~/.ssh, ~/.aws, ~/.gnupg, *.pem, *.key, "
    "/etc/shadow, /etc/sudoers). Чтение и запись запрещены."
)

_SCRIPTS_DENY_REASON: Final[str] = (
    "Path '{path}' is inside ai/scripts/, which is frozen: it keeps its existing "
    "scripts and takes no new ones, and deleting, moving or overwriting them from "
    "the shell is not allowed. Change a script there with the Edit/Write tools. "
    f"{_NEW_TOOL_HINT}"
)

_TOOLS_DENY_REASON: Final[str] = (
    "Path '{path}' is inside ai/tools/, the committed home of agent-written tools; "
    "deleting, moving or overwriting it from the shell is not allowed. Change a "
    f"tool there with the Edit/Write tools. {_NEW_TOOL_HINT}"
)

_WRITE_ESCAPE_REASON: Final[str] = (
    "Write/delete target '{path}' за пределами workspace (effective_cwd={cwd}). "
    "Используй Edit-tool для файлов в workspace, добавь каталог через /add-dir, "
    "или cd в нужный каталог перед операцией."
)

_REDUNDANT_CD_REASON: Final[str] = (
    "Redundant `cd {path}` — the shell is already in that directory "
    "(effective_cwd={cwd}). Drop the `cd` prefix and run the command directly. "
    "To operate elsewhere use a path flag (`git -C <path>`, `make -C <path>`, "
    "`pytest --rootdir <path>`) or an absolute path; for sustained work in "
    "another directory add it to the session with `/add-dir <path>`."
)


def parse_safely(cmd: str) -> tuple[list[object] | None, str | None]:
    """Parse cmd with bashlex; return (trees, error_reason).

    On any parse failure (empty, comment, ParsingError, NotImplementedError,
    or unexpected None/str results from bashlex internals), returns
    (None, reason_str). Never raises.
    """
    try:
        trees = bashlex.parse(cmd)
    except bashlex.errors.ParsingError as e:
        return None, f"parse_error:{e}"
    except NotImplementedError as e:
        return None, f"not_implemented:{e}"
    except Exception as e:  # noqa: BLE001  # bashlex throws bare exceptions
        return None, f"unknown_error:{type(e).__name__}:{e}"
    if not trees:
        return None, "empty_parse"
    for t in trees:
        if not hasattr(t, "kind") or getattr(t, "kind", None) is None:
            return None, "invalid_parse_result"
    return trees, None


def _node_kind(node: object) -> str:
    return getattr(node, "kind", "") or ""


def _extract_argv(cmd_node: object) -> list[str]:
    """Words only — drop assignments and redirects."""
    return [
        p.word
        for p in getattr(cmd_node, "parts", [])
        if _node_kind(p) == "word" and hasattr(p, "word")
    ]


def _extract_redirects(cmd_node: object) -> list[object]:
    return [p for p in getattr(cmd_node, "parts", []) if _node_kind(p) == "redirect"]


def _nested_substitutions(word_node: object) -> Iterator[object]:
    """Yield commandsubstitution / processsubstitution nodes within a word."""
    for p in getattr(word_node, "parts", []) or []:
        if _node_kind(p) in {"commandsubstitution", "processsubstitution"}:
            yield p


def _resolve_cwd_shift(current: Path, target_str: str) -> Path:
    """Compute new effective_cwd after `cd <target_str>`."""
    p = Path(_expand_user_arg(target_str))
    if p.is_absolute():
        return p
    return (current / p).resolve()


def walk_commands(
    node: object,
    eff_cwd: Path,
    depth: int = 0,
) -> Iterator[tuple[object, Path]]:
    """Yield every reachable CommandNode with its effective_cwd.

    Tracks:
    - leading ``cd <path> &&`` in a list — subsequent commands shift cwd
    - nested substitutions inside word parts — recurse via .command
    - subshells and brace groups (compound) — descend with current cwd
    - bashlex returns a forest; each tree handled independently

    Note: ``git -C <path>`` is not handled here — it's per-command and
    applied at use site (see _effective_cwd_for).
    """
    if depth > 8:
        return
    kind = _node_kind(node)

    if kind == "command":
        yield node, eff_cwd
        for part in getattr(node, "parts", []):
            for sub in _nested_substitutions(part):
                inner = getattr(sub, "command", None)
                if inner is not None:
                    yield from walk_commands(inner, eff_cwd, depth + 1)
        for r in _extract_redirects(node):
            output = getattr(r, "output", None)
            if output is not None and not isinstance(output, int):
                for sub in _nested_substitutions(output):
                    inner = getattr(sub, "command", None)
                    if inner is not None:
                        yield from walk_commands(inner, eff_cwd, depth + 1)
        return

    if kind == "pipeline":
        for p in getattr(node, "parts", []):
            if _node_kind(p) == "command":
                yield from walk_commands(p, eff_cwd, depth + 1)
        return

    if kind in {"list", "compound"}:
        current = eff_cwd
        cd_pending: str | None = None
        for p in getattr(node, "parts", []):
            pkind = _node_kind(p)
            if pkind == "command":
                argv = _extract_argv(p)
                if argv and argv[0] == "cd" and len(argv) >= 2:
                    cd_pending = argv[1]
                    yield p, current
                else:
                    yield p, current
                    for part in getattr(p, "parts", []):
                        for sub in _nested_substitutions(part):
                            inner = getattr(sub, "command", None)
                            if inner is not None:
                                yield from walk_commands(inner, current, depth + 1)
            elif pkind == "operator":
                op = getattr(p, "op", "")
                if op in {"&&", ";"} and cd_pending is not None:
                    current = _resolve_cwd_shift(current, cd_pending)
                cd_pending = None
            elif pkind in {"compound", "list"}:
                yield from walk_commands(p, current, depth + 1)


def _effective_cwd_for(argv: list[str], base: Path) -> Path:
    """Apply per-command cwd shifts: ``git -C <path>``."""
    if not argv or argv[0] != "git":
        return base
    for i, a in enumerate(argv[1:], start=1):
        if a == "-C" and i + 1 < len(argv):
            return _resolve_cwd_shift(base, argv[i + 1])
    return base


# ----- (a) interpreter inline-exec -----


def check_interp_inline_exec(argv: list[str]) -> Decision | None:
    if not argv:
        return None
    head = argv[0]
    if head in DOT_SOURCE:
        return Decision(behavior="deny", reason=_INTERP_DENY_REASON, rule="interp-dot-source")
    if head in INTERP_INLINE_BIN:
        for a in argv[1:]:
            if a in INTERP_INLINE_FLAGS:
                return Decision(
                    behavior="deny",
                    reason=_INTERP_DENY_REASON,
                    rule="interp-inline-exec",
                )
            if a.startswith(("--command", "--exec")):
                return Decision(
                    behavior="deny",
                    reason=_INTERP_DENY_REASON,
                    rule="interp-inline-exec",
                )
    return None


# ----- (b) shell inline-exec — recursive -----


def _shell_c_payload(argv: list[str]) -> str | None:
    """Return the argument to ``-c`` for bash/sh/zsh/fish, or None."""
    for i, a in enumerate(argv[1:], start=1):
        if a == "-c" and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith("-") and not a.startswith("--") and a.endswith("c") and i + 1 < len(argv):
            return argv[i + 1]
    return None


def _xargs_inner_argv(argv: list[str]) -> list[str] | None:
    """For ``xargs <cmd> [args...]`` return [<cmd>, *args] for analysis."""
    if not argv or argv[0] != "xargs":
        return None
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in {"-I", "-J", "-L", "-n", "-P", "-e", "-E", "-d", "-s"} and i + 1 < len(argv):
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        return argv[i:]
    return None


def check_shell_inline_exec(
    argv: list[str],
    eff_cwd: Path,
    settings_allow: list[str],
    audit_dirs: tuple[AuditDir, ...],
    extra_writable: tuple[Path, ...],
    depth: int = 0,
) -> Decision | None:
    """Recurse into the script body of ``bash -c '...'`` (and equivalent).

    Returns deny propagated from inner; None to let outer continue.
    """
    if depth > 4:
        return Decision(
            behavior="deny",
            reason="Inline-exec nesting too deep.",
            rule="recursion-limit",
        )
    head = argv[0] if argv else ""
    inner_script: str | None = None
    if head in SHELL_INLINE_BIN:
        inner_script = _shell_c_payload(argv)
    elif head == "xargs":
        inner = _xargs_inner_argv(argv)
        if inner and inner[0] in SHELL_INLINE_BIN:
            inner_script = _shell_c_payload(inner)
        elif inner and inner[0] in INTERP_INLINE_BIN:
            # xargs into python/node/ruby with -c/-e/-m → deny
            d = check_interp_inline_exec(inner)
            if d:
                return d
    if inner_script is None:
        return None

    trees, err = parse_safely(inner_script)
    if trees is None:
        return Decision(
            behavior="deny",
            reason=(
                f"Inner shell script для `{head} -c` не парсится ({err}). "
                "Запиши скрипт в файл и запусти по пути."
            ),
            rule="shell-inline-unparseable",
        )
    held: Decision | None = None
    for tree in trees:
        for cmd_node, cwd in walk_commands(tree, eff_cwd):
            inner_argv = _extract_argv(cmd_node)
            if not inner_argv:
                continue
            d = _analyze_segment(
                cmd_node,
                inner_argv,
                cwd,
                settings_allow,
                audit_dirs,
                extra_writable,
                depth + 1,
            )
            if d is not None and d.behavior == "deny":
                return d
            if d is not None and d.behavior == "ask" and held is None:
                held = d
    return held


# ----- (c) secret-path check -----


def _expand_user_arg(arg: str) -> str:
    if not arg.startswith("~"):
        return arg
    try:
        return str(Path(arg).expanduser())
    except RuntimeError:  # ~<unknown user>: keep the literal so it is still checked
        return arg


def check_secret_path(argv: list[str]) -> Decision | None:
    for arg in argv[1:]:
        if not arg or arg.startswith("-"):
            continue
        candidates = {arg, _expand_user_arg(arg)}
        for cand in candidates:
            for pattern in SECRET_GLOBS:
                expanded = str(Path(pattern).expanduser())
                if fnmatch.fnmatchcase(cand, pattern) or fnmatch.fnmatchcase(cand, expanded):
                    return Decision(
                        behavior="deny",
                        reason=_SENSITIVE_PATH_DENY_REASON.format(path=arg),
                        rule="secret-path",
                    )
    return None


# ----- (d) audit-dir protection -----


def _resolve_arg_path(arg: str, eff_cwd: Path) -> Path:
    raw = _expand_user_arg(arg)
    p = Path(raw)
    if not p.is_absolute():
        p = eff_cwd / p
    try:
        return p.resolve(strict=False)
    except (OSError, RuntimeError):
        return p


def _within(path: Path, ancestor: Path) -> bool:
    try:
        path.relative_to(ancestor)
    except ValueError:
        return False
    else:
        return True


@dataclass(frozen=True, slots=True)
class AuditDir:
    root: Path
    deny_reason: str


def _repository_root(eff_cwd: Path) -> Path:
    for ancestor in (eff_cwd, *eff_cwd.parents):
        try:
            # .exists(), not .is_dir(): .git is a file in worktrees and submodules.
            is_repo_root = (ancestor / ".git").exists()
        except OSError:
            is_repo_root = False
        if is_repo_root:
            return ancestor
    return eff_cwd


def _audit_dirs(eff_cwd: Path) -> tuple[AuditDir, ...]:
    repo_root = _repository_root(eff_cwd)
    return (
        AuditDir((repo_root / AUDIT_DIR_REL).resolve(strict=False), _SCRIPTS_DENY_REASON),
        AuditDir((repo_root / TOOLS_DIR_REL).resolve(strict=False), _TOOLS_DENY_REASON),
    )


def check_audit_dir(
    cmd_node: object,
    argv: list[str],
    eff_cwd: Path,
    audit_dirs: tuple[AuditDir, ...],
) -> Decision | None:
    if not argv:
        return None
    head = argv[0]
    targets: list[str] = []

    if head in {"rm", "rmdir", "unlink", "shred", "mv"}:
        targets = [a for a in argv[1:] if not a.startswith("-")]
    elif head == "cp":
        positionals = [a for a in argv[1:] if not a.startswith("-")]
        targets = positionals
    elif head == "find":
        if any(f in argv[1:] for f in ("-delete", "-exec", "-execdir", "-ok")):
            i = 1
            while i < len(argv) and not argv[i].startswith("-"):
                targets.append(argv[i])
                i += 1
    elif head == "sed":
        if any(a in {"-i", "--in-place"} or a.startswith("-i") for a in argv[1:]):
            targets = [a for a in argv[1:] if not a.startswith("-")][1:]
    elif head == "git" and len(argv) >= 2 and argv[1] in {"rm", "mv"}:
        targets = [a for a in argv[2:] if not a.startswith("-")]
    elif head == "tee":
        targets = [a for a in argv[1:] if not a.startswith("-")]

    for r in _extract_redirects(cmd_node):
        rtype = getattr(r, "type", "")
        if rtype not in {">", ">>", "&>", ">|"}:
            continue
        output = getattr(r, "output", None)
        if output is None or isinstance(output, int):
            continue
        target_word = getattr(output, "word", None)
        if isinstance(target_word, str):
            targets.append(target_word)

    for t in targets:
        if not t or t.startswith("-"):
            continue
        resolved = _resolve_arg_path(t, eff_cwd)
        for audit_dir in audit_dirs:
            if _within(resolved, audit_dir.root):
                return Decision(
                    behavior="deny",
                    reason=audit_dir.deny_reason.format(path=t),
                    rule="audit-dir",
                )
    return None


# ----- (e) write-escape check -----


def _is_write_command(argv: list[str]) -> bool:
    if not argv:
        return False
    head = argv[0]
    if head in WRITE_COMMANDS:
        return True
    if head in AMBIGUOUS_COMMANDS:
        if head == "sed":
            return any(a in {"-i", "--in-place"} or a.startswith("-i") for a in argv[1:])
        if head == "awk":
            return any(a in {"-i", "--in-place"} or "system(" in a for a in argv[1:])
        if head == "find":
            return any(f in argv[1:] for f in ("-delete", "-exec", "-execdir", "-ok"))
        if head == "tar":
            return any(
                ("c" in a or "x" in a) and a.startswith("-") and not a.startswith("--")
                for a in argv[1:]
            ) or any(
                a in {"--create", "--extract", "--append", "--update", "--delete"} for a in argv[1:]
            )
        if head == "unzip":
            return not any(a in {"-l", "-v", "-t"} for a in argv[1:])
        if head == "gzip":
            return not any(a in {"-l", "--list", "-t", "--test"} for a in argv[1:])
        if head == "git":
            if len(argv) < 2:
                return False
            return argv[1] in GIT_WRITE_SUBCMDS
    return False


def _is_writable_target(target: str, eff_cwd: Path, extra: tuple[Path, ...]) -> bool:
    if not target:
        return True
    for prefix in ALWAYS_WRITABLE_PREFIXES:
        if target == prefix or target.startswith(prefix + "/"):
            return True
    resolved = _resolve_arg_path(target, eff_cwd)
    if _within(resolved, eff_cwd) or resolved == eff_cwd:
        return True
    return any(_within(resolved, w) or resolved == w for w in extra)


def _write_path_args(argv: list[str]) -> list[str]:
    """Positional args that are paths for the write classification of this cmd."""
    if not argv:
        return []
    head = argv[0]
    positionals = [a for a in argv[1:] if not a.startswith("-") and a != "--"]

    if head in {"rm", "rmdir", "unlink", "shred", "mv", "cp", "tee", "install", "rsync"}:
        return positionals
    if head in {"mkdir", "touch", "ln", "link"}:
        return positionals
    if head in {"chmod", "chown", "chgrp", "chflags"}:
        return positionals[1:]
    if head == "find":
        starts: list[str] = []
        for a in argv[1:]:
            if a.startswith("-"):
                break
            starts.append(a)
        return starts
    if head == "sed":
        return positionals[1:]
    if head == "awk":
        return positionals[1:]
    if head == "tar":
        for i, a in enumerate(argv[1:], start=1):
            if a in {"-f", "--file"} and i + 1 < len(argv):
                return [argv[i + 1]]
            if a.startswith("--file="):
                return [a.split("=", 1)[1]]
        return []
    if head == "patch":
        return positionals
    if head == "git" and len(argv) >= 2:
        sub = argv[1]
        if sub in {"add", "rm", "mv", "checkout", "restore", "switch"}:
            return [a for a in argv[2:] if not a.startswith("-") and a != "--"]
        return []
    return []


def check_write_escape(
    cmd_node: object,
    argv: list[str],
    eff_cwd: Path,
    extra_writable: tuple[Path, ...],
) -> Decision | None:
    seg_cwd = _effective_cwd_for(argv, eff_cwd)

    # Redirect targets are checked unconditionally — `echo hi > /etc/foo`
    # is a write even though echo itself is not in WRITE_COMMANDS.
    for r in _extract_redirects(cmd_node):
        rtype = getattr(r, "type", "")
        if rtype not in {">", ">>", "&>", ">|"}:
            continue
        output = getattr(r, "output", None)
        if output is None or isinstance(output, int):
            continue
        target_word = getattr(output, "word", "")
        if isinstance(target_word, str) and not _is_writable_target(
            target_word,
            seg_cwd,
            extra_writable,
        ):
            return Decision(
                behavior="deny",
                reason=_WRITE_ESCAPE_REASON.format(path=target_word, cwd=str(seg_cwd)),
                rule="write-escape",
            )

    # argv positional targets — only meaningful for known write commands.
    if not _is_write_command(argv):
        return None
    for arg in _write_path_args(argv):
        if not _is_writable_target(arg, seg_cwd, extra_writable):
            return Decision(
                behavior="deny",
                reason=_WRITE_ESCAPE_REASON.format(path=arg, cwd=str(seg_cwd)),
                rule="write-escape",
            )
    return None


# ----- (f) redundant-cd check -----

# Chars that mean the target is expanded by the shell at runtime — we cannot
# resolve it statically, so we never flag it (avoids false positives on
# `cd "$PWD"`, `cd $(git rev-parse --show-toplevel)`, globbed targets).
_CD_DYNAMIC_CHARS: Final[str] = "$*?`"


def check_redundant_cd(argv: list[str], eff_cwd: Path) -> Decision | None:
    """Deny a leading ``cd <path>`` whose target is the current directory.

    A ``cd`` into the directory the shell is already in adds nothing and
    obscures intent (User Authority Protocol — Shell discipline: applies even
    when ``<path>`` equals the current directory). Blocking forces the model to
    reissue without the noise. Genuine directory changes (resolved target !=
    eff_cwd) and runtime-expanded targets pass untouched.
    """
    if len(argv) < 2 or argv[0] != "cd":
        return None
    target = argv[1]
    if target.startswith("-"):  # `cd -`, option flags — not a literal path
        return None
    if any(c in target for c in _CD_DYNAMIC_CHARS):
        return None
    if _resolve_arg_path(target, eff_cwd) != eff_cwd:
        return None
    return Decision(
        behavior="deny",
        reason=_REDUNDANT_CD_REASON.format(path=target, cwd=str(eff_cwd)),
        rule="redundant-cd",
    )


# ----- (g) cluster mutation -----

# Commands that change a cluster or the platform on it. They are held for the user
# (`ask`) unless the command names the local k3d cluster explicitly, because the
# machine's current kube context may point at a shared cluster.
KUBECTL_MUTATIONS: Final[frozenset[str]] = frozenset(
    {"apply", "delete", "patch", "scale", "edit", "replace"},
)
HELM_MUTATIONS: Final[frozenset[str]] = frozenset(
    {"upgrade", "install", "uninstall", "rollback", "delete", "del", "un"},
)
OI_MUTATIONS: Final[frozenset[str]] = frozenset({"deploy", "upgrade"})
K3D_CLUSTER_MUTATIONS: Final[frozenset[str]] = frozenset({"delete", "create"})
MAKE_MUTATIONS: Final[frozenset[str]] = frozenset({"cleanup", "prepare-cluster"})
LOCALCLUSTER_SCRIPTS: Final[tuple[str, ...]] = (
    "localcluster/scripts/up.sh",
    "localcluster/scripts/down.sh",
)
LOCAL_CONTEXT: Final[str] = "k3d-localcluster"
# Global options of kubectl and helm that take the next word as their value.
KUBE_VALUE_OPTS: Final[frozenset[str]] = frozenset(
    {
        "-n",
        "--namespace",
        "--context",
        "--kube-context",
        "--kubeconfig",
        "-s",
        "--server",
        "--cluster",
        "--user",
        "--token",
        "--as",
        "--request-timeout",
    },
)
_CLUSTER_ASK_REASON: Final[str] = (
    "HELD [cluster-mutation]: `{what}` changes a cluster, and the command does not name the "
    "local cluster. Confirm the target with the user, or name the local cluster explicitly "
    "(`--context k3d-localcluster`, or a localcluster kubeconfig with --kubeconfig)."
)


def _option_values(argv: list[str], names: tuple[str, ...]) -> list[str]:
    values: list[str] = []
    for i, arg in enumerate(argv):
        for name in names:
            if arg == name and i + 1 < len(argv):
                values.append(argv[i + 1])
            elif arg.startswith(f"{name}="):
                values.append(arg.split("=", 1)[1])
    return values


def _positionals(argv: list[str]) -> list[str]:
    words: list[str] = []
    skip = False
    for arg in argv[1:]:
        if skip:
            skip = False
            continue
        if arg in KUBE_VALUE_OPTS:
            skip = True
            continue
        if arg.startswith("-"):
            continue
        words.append(arg)
    return words


def _names_local_cluster(argv: list[str], context_opt: str) -> bool:
    contexts = _option_values(argv, (context_opt,))
    if contexts:
        return all(context == LOCAL_CONTEXT for context in contexts)
    kubeconfigs = _option_values(argv, ("--kubeconfig",))
    return bool(kubeconfigs) and all("localcluster" in path for path in kubeconfigs)


def _cluster_mutation(argv: list[str]) -> str | None:
    """The mutating verb of a cluster command, or None when it reads or targets local."""
    tool = _tool(argv)
    words = _positionals(argv)
    verb = words[0] if words else ""
    if tool == "kubectl":
        mutating = verb in KUBECTL_MUTATIONS or words[:2] == ["rollout", "restart"]
        if mutating and not _names_local_cluster(argv, "--context"):
            return " ".join(["kubectl", *words[:2]]) if verb == "rollout" else f"kubectl {verb}"
    elif tool == "helm":
        if verb in HELM_MUTATIONS and not _names_local_cluster(argv, "--kube-context"):
            return f"helm {verb}"
    elif tool == "oi":
        if verb in OI_MUTATIONS:
            return f"oi {verb}"
    elif tool == "k3d":
        if verb == "cluster" and len(words) > 1 and words[1] in K3D_CLUSTER_MUTATIONS:
            return f"k3d cluster {words[1]}"
    elif tool == "make":
        targets = [w for w in _make_targets(argv) if w in MAKE_MUTATIONS]
        if targets:
            return f"make {targets[0]}"
    run = argv[1] if tool in SHELL_INLINE_BIN and len(argv) > 1 else (argv[0] if argv else "")
    script = run.removeprefix("./")
    if any(script.endswith(name) for name in LOCALCLUSTER_SCRIPTS):
        return script
    return None


def _make_targets(argv: list[str]) -> list[str]:
    targets: list[str] = []
    skip = False
    for arg in argv[1:]:
        if skip:
            skip = False
            continue
        if arg in {"-C", "-f", "--directory", "--file", "--makefile", "-j", "-I"}:
            skip = True
            continue
        if arg.startswith("-") or "=" in arg:
            continue
        targets.append(arg)
    return targets


def check_cluster_mutation(argv: list[str]) -> Decision | None:
    what = _cluster_mutation(argv)
    if what is None:
        return None
    return Decision(
        behavior="ask",
        reason=_CLUSTER_ASK_REASON.format(what=what),
        rule="cluster-mutation",
    )


# ----- Phase 2 driver -----


def _analyze_segment(
    cmd_node: object,
    argv: list[str],
    eff_cwd: Path,
    settings_allow: list[str],
    audit_dirs: tuple[AuditDir, ...],
    extra_writable: tuple[Path, ...],
    depth: int = 0,
) -> Decision | None:
    """Apply structural checks to a single CommandNode segment."""
    d = check_redundant_cd(argv, eff_cwd)
    if d is not None:
        return d
    d = check_interp_inline_exec(argv)
    if d is not None:
        return d
    d = check_shell_inline_exec(
        argv,
        eff_cwd,
        settings_allow,
        audit_dirs,
        extra_writable,
        depth,
    )
    if d is not None:
        return d
    d = check_secret_path(argv)
    if d is not None:
        return d
    d = check_audit_dir(cmd_node, argv, eff_cwd, audit_dirs)
    if d is not None:
        return d
    d = check_write_escape(cmd_node, argv, eff_cwd, extra_writable)
    if d is not None:
        return d
    # Last, and an `ask` rather than a deny: the callers keep looking for a deny in the
    # remaining segments before they return it.
    return check_cluster_mutation(argv)


# ============================================================
# Phase 3 — positive allow match against settings.json
# ============================================================


def _quote_arg(a: str) -> str:
    """Re-emit an argv token so it matches settings.json Bash() patterns."""
    if not a:
        return "''"
    if all(c.isalnum() or c in "@%+=:,./-_" for c in a):
        return a
    return shlex.quote(a)


def _segment_strings(argv: list[str]) -> list[str]:
    """Render argv into candidate strings for fnmatch against allow patterns.

    Produces both raw-joined and shlex-quoted variants because settings.json
    patterns are written for the raw form.
    """
    if not argv:
        return []
    raw = " ".join(argv)
    quoted = " ".join(_quote_arg(a) for a in argv)
    return [raw, quoted] if raw != quoted else [raw]


def _matches_any_allow(argv: list[str], patterns: list[str]) -> bool:
    if not argv:
        return True
    if argv[0] in BUILTIN_SAFE:
        return True
    # Shell wrappers `bash -c '...'` (and equivalents) — Phase 2 has already
    # recursively verified the inner script via check_shell_inline_exec.
    # If Phase 2 didn't deny, treat the wrapper as approved.
    if argv[0] in SHELL_INLINE_BIN and "-c" in argv[1:]:
        return True
    for seg_str in _segment_strings(argv):
        for pat in patterns:
            if fnmatch.fnmatchcase(seg_str, pat):
                return True
    return False


def _load_bash_allow_patterns() -> list[str]:
    """Read ~/.claude/settings.json permissions.allow, extract Bash(...) bodies."""
    settings_path = Path.home() / ".claude" / "settings.json"
    try:
        text = settings_path.read_text(encoding="utf-8")
    except OSError:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    allow = data.get("permissions", {}).get("allow", [])
    return [
        entry[5:-1]
        for entry in allow
        if isinstance(entry, str) and entry.startswith("Bash(") and entry.endswith(")")
    ]


def _load_allowed_dirs() -> list[str]:
    settings_path = Path.home() / ".claude" / "settings.json"
    try:
        data = json.loads(settings_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    val = data.get("permissions", {}).get("allowedDirectories", [])
    if isinstance(val, list):
        return [v for v in val if isinstance(v, str)]
    return []


def _writable_paths(allowed_dirs: list[str]) -> tuple[Path, ...]:
    out: list[Path] = []
    for d in allowed_dirs:
        try:
            out.append(Path(d).expanduser().resolve())
        except (OSError, RuntimeError):
            continue
    tmp_env = os.environ.get("TMPDIR")
    if tmp_env:
        with contextlib.suppress(OSError, RuntimeError):
            out.append(Path(tmp_env).resolve())
    # /tmp on macOS is a symlink to /private/tmp. Resolve so that
    # _within() comparisons against resolved target paths match. The literal
    # names a directory the gate must recognise as writable regardless of
    # TMPDIR, so it cannot come from the environment.
    try:
        out.append(Path("/tmp").resolve())  # noqa: S108 -- subject of the check
    except (OSError, RuntimeError):
        out.append(Path("/tmp"))  # noqa: S108 -- subject of the check
    return tuple(out)


# ============================================================
# Telemetry
# ============================================================


def _telemetry_path() -> Path:
    now = datetime.now(UTC)
    return (
        Path.home()
        / ".claude"
        / "state"
        / "missed_approvals"
        / f"{now.year:04d}"
        / f"{now.month:02d}"
        / f"{now.day:02d}"
        / f"{now.hour:02d}.jsonl"
    )


# Size threshold above which the current shard is rotated aside. Per-hour
# partitioning already caps most growth; this is a safety net for pathological
# hours (e.g. a runaway agent) that would otherwise let a single file grow
# without bound.
TELEMETRY_MAX_BYTES: Final[int] = 1 * 1024 * 1024  # 1 MiB
TELEMETRY_MAX_ROTATED: Final[int] = 5


def _rotate_telemetry(path: Path) -> None:
    """Rename the shard aside and prune old rotations. Best-effort."""
    try:
        size = path.stat().st_size
    except OSError:
        return
    if size < TELEMETRY_MAX_BYTES:
        return
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    rotated = path.with_name(f"{path.name}.{stamp}.old")
    try:
        path.replace(rotated)
    except OSError:
        return
    # Prune older rotations, keeping the most recent TELEMETRY_MAX_ROTATED.
    try:
        siblings = sorted(
            path.parent.glob(f"{path.name}.*.old"),
            key=lambda p: p.name,
            reverse=True,
        )
    except OSError:
        return
    for old in siblings[TELEMETRY_MAX_ROTATED:]:
        try:
            old.unlink()
        except OSError:
            continue


def log_miss(
    cmd: str,
    cwd: str,
    reason: str,
    details: str | None = None,
) -> None:
    """Best-effort append to hourly telemetry shard. Never raises."""
    try:
        path = _telemetry_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            _rotate_telemetry(path)
        record: dict[str, str] = {
            "ts": datetime.now(UTC).isoformat(),
            "cwd": cwd,
            "cmd": cmd,
            "reason": reason,
        }
        if details:
            record["details"] = details
        line = json.dumps(record, ensure_ascii=False)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:  # noqa: BLE001, S110  # telemetry MUST NOT break the hook
        pass


# ============================================================
# Top-level evaluation
# ============================================================


def evaluate(
    cmd: str,
    cwd: str,
    allowed_dirs: list[str],
    settings_allow: list[str],
) -> Decision:
    # Phase 1 — deny rules
    p1 = phase1_check(cmd)
    if p1.behavior == "deny":
        return p1

    # Phase 2 — AST analysis
    trees, err = parse_safely(cmd)
    if trees is None:
        log_miss(cmd, cwd, "parse_failure", err)
        return DEFER_DECISION

    eff_cwd = Path(cwd).resolve()
    audit_dirs = _audit_dirs(eff_cwd)
    extra_writable = _writable_paths(allowed_dirs)

    segments: list[tuple[object, Path]] = []
    held: Decision | None = None
    for tree in trees:
        for node, scwd in walk_commands(tree, eff_cwd):
            argv = _extract_argv(node)
            if not argv:
                continue
            segments.append((node, scwd))
            d = _analyze_segment(
                node,
                argv,
                scwd,
                settings_allow,
                audit_dirs,
                extra_writable,
            )
            if d is not None and d.behavior == "ask":
                held = held or d
            elif d is not None:
                return d
    if held is not None:
        return held

    # Phase 3 — positive allow against settings.json
    for node, _ in segments:
        argv = _extract_argv(node)
        if not _matches_any_allow(argv, settings_allow):
            return DEFER_DECISION
    return ALLOW_DECISION


def main() -> int:
    env.setup()
    data = hooks.read_hook_input()
    if not data:
        return hooks.ALLOW
    tool_name = data.get("tool_name") or data.get("toolName")
    if tool_name not in {"Bash", "run_command"}:
        return hooks.ALLOW
    tool_input = data.get("tool_input") or data.get("input") or {}
    if not isinstance(tool_input, dict):
        return hooks.ALLOW
    cmd = tool_input.get("command") or tool_input.get("CommandLine", "")
    if not isinstance(cmd, str) or not cmd.strip():
        return hooks.ALLOW
    cwd_value = data.get("cwd", str(Path.cwd()))
    cwd = cwd_value if isinstance(cwd_value, str) else str(Path.cwd())

    allowed_dirs = _load_allowed_dirs()
    settings_allow = _load_bash_allow_patterns()

    decision = evaluate(cmd, cwd, allowed_dirs, settings_allow)

    if decision.behavior == "deny":
        log_miss(cmd, cwd, "deny", decision.rule)
        sys.stderr.write(f"BLOCKED [{decision.rule}]: {decision.reason}\n")
        hooks.write_decision("deny", reason=decision.reason)
        return hooks.BLOCK
    if decision.behavior == "allow":
        hooks.write_decision("allow")
        return hooks.ALLOW
    if decision.behavior == "ask":
        log_miss(cmd, cwd, "ask", decision.rule)
        hooks.write_decision("ask", reason=decision.reason)
        return hooks.ALLOW

    # defer — silent fall-through; log for telemetry
    log_miss(cmd, cwd, "defer", "no_allow_match_or_unknown")
    return hooks.ALLOW


if __name__ == "__main__":
    sys.exit(main())
