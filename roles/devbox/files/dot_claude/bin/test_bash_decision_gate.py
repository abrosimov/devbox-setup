from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bash_decision_gate as bdg
from _claude_lib import hooks

# Fixed working directory used in tests; resolves to itself so cwd-relative
# checks (write-escape) treat it as the workspace root.
TEST_CWD = "/Users/test/project"

# A blocked agent never sees the skill, so the message carries a command it can run.
RUNNABLE_INDEX_COMMAND = "go run github.com/abrosimov/ergaleia@latest agent-tools index"
RETIRED_MODULE_PATHS = ("devbox-setup/tools/ai-tools", "mechane/ai-tools")

# Settings.json allow patterns mirroring a representative subset of the real
# global config. Tests exercise both standalone and compound matching.
DEFAULT_ALLOW = [
    "grep *",
    "rg *",
    "cat *",
    "head *",
    "tail *",
    "ls *",
    "ls",
    "wc *",
    "find . *",
    "find .",
    "date",
    "echo *",
    "git status *",
    "git status",
    "git log *",
    "git diff *",
    "git diff",
    "git show *",
    "git commit *",
    "git add *",
    "git push origin *",
    "git -C *",
    "make *",
    "make",
    "mkdir *",
    "touch *",
    "rm *",
    "cp *",
    "mv *",
    "sed *",
    "go test *",
    "go build *",
    "pytest *",
]


@pytest.fixture(autouse=True)
def _stub_current_branch(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pin git branch to a non-protected name so commit/merge rules don't fire
    on the test environment's branch."""
    monkeypatch.setattr(bdg, "_current_branch", lambda: "feature-test")


@pytest.fixture(autouse=True)
def _silence_telemetry(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Redirect telemetry path to tmp_path so tests don't write to real $HOME."""
    out_root = tmp_path / "missed_approvals"

    def _fake_path() -> Path:
        return out_root / "2030" / "01" / "01" / "12.jsonl"

    monkeypatch.setattr(bdg, "_telemetry_path", _fake_path)
    return out_root


def _eval(cmd: str, *, allow: list[str] | None = None, cwd: str = TEST_CWD) -> bdg.Decision:
    return bdg.evaluate(
        cmd,
        cwd,
        allowed_dirs=[],
        settings_allow=allow if allow is not None else DEFAULT_ALLOW,
    )


# ============================================================
# Phase 1 — deny rules (smoke through evaluate)
# ============================================================


def test_rm_rf_outside_safe_denies() -> None:
    d = _eval("rm -rf /var/anywhere")
    assert d.behavior == "deny"
    assert d.rule == "rm-rf"


def test_rm_rf_inside_node_modules_passes_phase1() -> None:
    d = _eval("rm -rf ./node_modules")
    assert d.behavior == "allow"


def test_rm_rf_inside_tmp_passes_phase1() -> None:
    d = _eval("rm -rf /tmp/scratch")
    assert d.behavior == "allow"


def test_force_push_denies() -> None:
    d = _eval("git push --force origin feature-test")
    assert d.behavior == "deny"
    assert d.rule == "force-push"


def test_push_to_protected_denies() -> None:
    d = _eval("git push origin main")
    assert d.behavior == "deny"
    assert d.rule == "push-to-protected"


def test_reset_hard_denies() -> None:
    d = _eval("git reset --hard HEAD~1")
    assert d.behavior == "deny"
    assert d.rule == "git-reset-hard"


def test_commit_amend_denies() -> None:
    d = _eval("git commit --amend")
    assert d.behavior == "deny"
    assert d.rule == "amend"


def test_no_verify_denies() -> None:
    d = _eval('git commit --no-verify -m "fix"')
    assert d.behavior == "deny"
    assert d.rule == "no-verify"


def test_heredoc_denies() -> None:
    d = _eval("cat <<EOF\nhi\nEOF")
    assert d.behavior == "deny"
    assert d.rule == "heredoc"


def test_destructive_sql_denies() -> None:
    d = _eval("psql -c 'DROP TABLE users'")
    assert d.behavior == "deny"
    assert d.rule == "destructive-sql"


def test_commit_on_feature_branch_allows() -> None:
    assert _eval('git commit -m "wip"').behavior == "allow"


def test_push_to_feature_branch_allows() -> None:
    assert _eval("git push origin feature-test").behavior == "allow"


def test_specific_push_rules_still_deny() -> None:
    assert _eval("git push --force origin feature-test").rule == "force-push"
    assert _eval("git push origin main").rule == "push-to-protected"


# ============================================================
# Phase 1 — lint suppression written through the shell
# ============================================================


def test_pyrefly_emitted_comment_matches_a_suppression_token() -> None:
    # Verbatim output of `pyrefly suppress` (1.3.0). The space between `ignore`
    # and the bracket is the whole reason the token is not spelled
    # `pyrefly: ignore[` — this pins that spacing fact.
    emitted = "# pyrefly: ignore [bad-return]"
    assert any(t in emitted for t in bdg.LINT_SUPPRESSION_TOKENS)


def test_echo_pyrefly_ignore_into_file_denies() -> None:
    d = _eval("echo '# pyrefly: ignore [bad-return]' >> src/main.py")
    assert d.behavior == "deny"
    assert d.rule == "lint-suppression-via-bash"


def test_sed_pyrefly_ignore_spaced_bracket_denies() -> None:
    d = _eval("sed -i 's|pass|pass  # pyrefly: ignore [bad-return]|' src/main.py")
    assert d.behavior == "deny"
    assert d.rule == "lint-suppression-via-bash"


def test_sed_pyrefly_ignore_unspaced_bracket_denies() -> None:
    # The form a human hand-writes — the unspaced variant, matching the
    # precedent already set by the two mypy-era spellings in the token list.
    d = _eval("sed -i 's|pass|pass  # pyrefly:ignore[bad-return]|' src/main.py")
    assert d.behavior == "deny"
    assert d.rule == "lint-suppression-via-bash"


def test_pyrefly_blanket_ignore_errors_denies() -> None:
    # File-level blanket; caught by the `pyrefly: ignore` prefix.
    d = _eval("printf '# pyrefly: ignore-errors\\n' > src/generated.py")
    assert d.behavior == "deny"
    assert d.rule == "lint-suppression-via-bash"


def test_grep_for_pyrefly_ignore_allows() -> None:
    # Searching for existing suppressions writes nothing and stays allowed.
    d = _eval("grep -rn 'pyrefly: ignore' src/")
    assert d.behavior == "allow"


def test_pyrefly_check_is_not_a_suppression() -> None:
    # Running the type checker must never trip the suppression rule.
    d = _eval("pyrefly check src/")
    assert d.behavior != "deny"


# ============================================================
# Phase 2(a) — interpreter inline-exec
# ============================================================


@pytest.mark.parametrize(
    "cmd",
    [
        "python -c 'print(1)'",
        "python3 -c 'print(1)'",
        "node -e 'console.log(1)'",
        "ruby -e 'p 1'",
        "perl -e 'print 1'",
        "python -m http.server",
    ],
)
def test_interp_inline_exec_denies(cmd: str) -> None:
    d = _eval(cmd)
    assert d.behavior == "deny"
    assert d.rule == "interp-inline-exec"
    reason = d.reason or ""
    assert "ai/tools/<area>/<slug>/" in reason
    assert "tool.json" in reason
    assert "ai/scripts" not in reason


@pytest.mark.parametrize("cmd", ['eval "$x"', "exec /bin/sh", "source ./script.sh", ". ./x.sh"])
def test_eval_exec_source_denies(cmd: str) -> None:
    d = _eval(cmd)
    assert d.behavior == "deny"
    assert d.rule == "interp-dot-source"


# ============================================================
# Phase 2(b) — shell inline-exec (recursive)
# ============================================================


def test_bash_c_safe_inner_allows() -> None:
    d = _eval("bash -c 'grep foo file'")
    assert d.behavior == "allow"


def test_bash_c_secret_inner_denies() -> None:
    d = _eval("bash -c 'cat /etc/shadow'")
    assert d.behavior == "deny"
    assert d.rule == "secret-path"


def test_bash_c_write_escape_inner_denies() -> None:
    d = _eval("bash -c 'rm /etc/foo'")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


def test_sh_c_safe_inner_allows() -> None:
    d = _eval("sh -c 'ls -la'")
    assert d.behavior == "allow"


def test_xargs_into_python_dash_c_denies() -> None:
    d = _eval("echo hi | xargs python -c 'print(1)'")
    assert d.behavior == "deny"
    assert d.rule == "interp-inline-exec"


def test_xargs_into_safe_sh_c_allows() -> None:
    d = _eval("echo hi | xargs sh -c 'echo {}'")
    # The inner `echo {}` should pass. Outer xargs may or may not be in allow.
    # If not in allow → defer; if defer that's also acceptable for this case.
    assert d.behavior in ("allow", "defer")


# ============================================================
# Phase 2(c) — system-protected paths
# ============================================================


@pytest.mark.parametrize(
    "cmd",
    [
        "cat /etc/shadow",
        "cat /etc/sudoers",
        "cat ~/.ssh/id_rsa",
        "grep root ~/.ssh/config",
        "head ~/.aws/credentials",
        "tail ~/.gnupg/private-keys-v1.d/0123.key",
        "cat ~/.password-store/foo.gpg",
    ],
)
def test_secret_paths_deny(cmd: str) -> None:
    d = _eval(cmd)
    assert d.behavior == "deny"
    assert d.rule == "secret-path"


def test_pem_files_deny() -> None:
    d = _eval("cat ./cert.pem")
    assert d.behavior == "deny"
    assert d.rule == "secret-path"


def test_etc_passwd_is_not_secret() -> None:
    # /etc/passwd is world-readable and not on the denylist.
    d = _eval("cat /etc/passwd")
    assert d.behavior == "allow"


# ============================================================
# Phase 2(d) — audit-dir protection
# ============================================================


def test_rm_in_audit_dir_denies() -> None:
    d = _eval(f"rm ./{bdg.AUDIT_DIR_REL}/old.py")
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_redirect_into_audit_dir_denies() -> None:
    d = _eval(f"echo hi > ./{bdg.AUDIT_DIR_REL}/foo.sh")
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_writing_new_file_to_audit_dir_via_tee_denies() -> None:
    d = _eval(f"echo content | tee ./{bdg.AUDIT_DIR_REL}/x.sh")
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_rm_of_slug_script_in_audit_dir_denies() -> None:
    d = _eval("rm ai/scripts/some-slug/main.py")
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_redirect_into_audit_dir_readme_denies() -> None:
    d = _eval("echo x > ai/scripts/README.md")
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_former_engine_script_dir_is_no_longer_protected() -> None:
    d = _eval("rm .claude/claude_written_scripts/x.py")
    assert d.rule != "audit-dir"


def test_creating_audit_dir_file_via_mkdir_outside_does_not_fire() -> None:
    # mkdir doesn't write a target inside audit dir; create unrelated dir.
    d = _eval("mkdir build")
    assert d.behavior == "allow"


def _repo_with_git_dir(root: Path) -> Path:
    (root / ".git").mkdir()
    cwd = root / "roles" / "devbox"
    cwd.mkdir(parents=True)
    return cwd


def test_audit_dir_is_anchored_at_repository_root_not_cwd(tmp_path: Path) -> None:
    cwd = _repo_with_git_dir(tmp_path)
    d = _eval("rm ../../ai/scripts/x/main.py", cwd=str(cwd))
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_ai_scripts_below_a_subdirectory_is_not_the_audit_dir(tmp_path: Path) -> None:
    cwd = _repo_with_git_dir(tmp_path)
    d = _eval("rm ai/scripts/x/main.py", cwd=str(cwd))
    assert d.rule != "audit-dir"


def test_audit_dir_is_found_when_git_is_a_file(tmp_path: Path) -> None:
    (tmp_path / ".git").write_text("gitdir: /elsewhere\n")
    cwd = tmp_path / "pkg" / "sub"
    cwd.mkdir(parents=True)
    d = _eval(f"echo x > {tmp_path}/ai/scripts/README.md", cwd=str(cwd))
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_audit_dir_uses_nearest_repository_when_repositories_are_nested(
    tmp_path: Path,
) -> None:
    (tmp_path / ".git").mkdir()
    inner = tmp_path / "inner"
    (inner / ".git").mkdir(parents=True)
    cwd = inner / "sub"
    cwd.mkdir()

    inner_target = _eval("rm ../ai/scripts/x.py", cwd=str(cwd))
    assert inner_target.behavior == "deny"
    assert inner_target.rule == "audit-dir"

    outer_target = _eval("rm ../../ai/scripts/x.py", cwd=str(cwd))
    assert outer_target.rule != "audit-dir"


def test_audit_dir_falls_back_to_cwd_without_a_repository(tmp_path: Path) -> None:
    d = _eval("rm ai/scripts/x/main.py", cwd=str(tmp_path))
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_audit_dir_deny_reason_says_scripts_are_frozen_and_points_new_tools_at_ai_tools() -> None:
    d = _eval("rm ai/scripts/some-slug/main.py")
    assert d.rule == "audit-dir"
    reason = d.reason or ""
    assert "ai/scripts/some-slug/main.py" in reason
    assert "frozen" in reason
    assert "Edit/Write" in reason
    assert "ai/tools/<area>/<slug>/" in reason
    assert RUNNABLE_INDEX_COMMAND in reason
    assert not any(path in reason for path in RETIRED_MODULE_PATHS)
    assert "audit trail" not in reason


@pytest.mark.parametrize(
    "cmd",
    [
        "rm ai/tools/area/slug/main.py",
        "rm ./ai/tools/index.json",
        "rm -r ai/tools",
        "rm -r ai/tools/area",
        "rmdir ai/tools/area/slug",
        "echo hi > ai/tools/area/slug/main.py",
        "echo hi >> ai/tools/area/slug/tool.json",
        "echo hi > ai/tools/index.json",
        "echo content | tee ai/tools/area/slug/main.py",
        "sed -i 's/a/b/' ai/tools/area/slug/main.py",
        "mv ai/tools/area/slug/main.py build/main.py",
        "mv build/main.py ai/tools/area/slug/main.py",
        "git rm ai/tools/area/slug/main.py",
        "git mv ai/tools/area/slug/main.py ai/tools/area/other.py",
        "find ai/tools -name '*.pyc' -delete",
        "cp build/main.py ai/tools/area/slug/main.py",
    ],
)
def test_shell_mutation_of_ai_tools_denies(cmd: str) -> None:
    d = _eval(cmd)
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_tools_deny_reason_names_the_path_and_not_the_frozen_scripts_directory() -> None:
    d = _eval("rm ai/tools/area/slug/main.py")
    assert d.rule == "audit-dir"
    reason = d.reason or ""
    assert "ai/tools/area/slug/main.py" in reason
    assert "Edit/Write" in reason
    assert "ai/tools/<area>/<slug>/" in reason
    assert RUNNABLE_INDEX_COMMAND in reason
    assert not any(path in reason for path in RETIRED_MODULE_PATHS)
    assert "tool.json" in reason
    assert "frozen" not in reason
    assert "ai/scripts" not in reason


@pytest.mark.parametrize(
    "cmd",
    [
        "rm ai/toolsx/a.py",
        "rm ai/tool/a.py",
        "echo x > ai/toolsx/a.py",
        "echo x > ai/tool/a.py",
        "mv build/a.py ai/toolsx/a.py",
        "cp build/a.py ai/tool/a.py",
    ],
)
def test_directories_next_to_ai_tools_are_not_the_audit_dir(cmd: str) -> None:
    d = _eval(cmd)
    assert d.rule != "audit-dir"
    assert d.behavior == "allow"


@pytest.mark.parametrize(
    "cmd",
    [
        "mkdir -p ai/tools/area/slug",
        "cat ai/tools/index.json",
        "ls ai/tools",
        "ergaleia agent-tools index",
    ],
)
def test_creating_reading_and_indexing_ai_tools_is_not_an_audit_dir_decision(cmd: str) -> None:
    d = _eval(cmd)
    assert d.rule != "audit-dir"
    assert d.behavior != "deny"


def test_ai_tools_is_anchored_at_repository_root_not_cwd(tmp_path: Path) -> None:
    cwd = _repo_with_git_dir(tmp_path)
    d = _eval("rm ../../ai/tools/x/y.py", cwd=str(cwd))
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


def test_ai_tools_below_a_subdirectory_is_not_the_audit_dir(tmp_path: Path) -> None:
    cwd = _repo_with_git_dir(tmp_path)
    d = _eval("rm ai/tools/x/y.py", cwd=str(cwd))
    assert d.rule != "audit-dir"


def test_ai_tools_uses_nearest_repository_when_repositories_are_nested(
    tmp_path: Path,
) -> None:
    (tmp_path / ".git").mkdir()
    inner = tmp_path / "inner"
    (inner / ".git").mkdir(parents=True)
    cwd = inner / "sub"
    cwd.mkdir()

    inner_target = _eval("rm ../ai/tools/x.py", cwd=str(cwd))
    assert inner_target.behavior == "deny"
    assert inner_target.rule == "audit-dir"

    outer_target = _eval("rm ../../ai/tools/x.py", cwd=str(cwd))
    assert outer_target.rule != "audit-dir"


def test_ai_tools_falls_back_to_cwd_without_a_repository(tmp_path: Path) -> None:
    d = _eval("rm ai/tools/x/main.py", cwd=str(tmp_path))
    assert d.behavior == "deny"
    assert d.rule == "audit-dir"


# ============================================================
# Phase 2(e) — write-escape
# ============================================================


def test_rm_within_cwd_allows() -> None:
    d = _eval("rm file.txt")
    assert d.behavior == "allow"


def test_rm_outside_cwd_denies() -> None:
    d = _eval("rm /etc/foo")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


def test_mkdir_outside_cwd_denies() -> None:
    d = _eval("mkdir /opt/x")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


def test_mkdir_in_tmp_allows() -> None:
    d = _eval("mkdir /tmp/x")
    assert d.behavior == "allow"


def test_sed_inplace_within_cwd_allows() -> None:
    d = _eval("sed -i 's/x/y/' src/main.py")
    assert d.behavior == "allow"


def test_sed_inplace_outside_denies() -> None:
    d = _eval("sed -i 's/x/y/' /etc/hosts")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


def test_find_delete_within_cwd_allows() -> None:
    d = _eval("find . -name '*.tmp' -delete")
    assert d.behavior == "allow"


def test_find_delete_outside_denies() -> None:
    d = _eval("find /etc -delete")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


@pytest.mark.parametrize("argv", [["tar", "-c", "-f"], ["tar", "--create", "--file"]])
def test_write_path_args_tar_trailing_file_flag_returns_empty(argv: list[str]) -> None:
    # Regression: a trailing -f/--file with no following token must not index
    # past the end of argv (IndexError) — it falls through to no write path.
    assert bdg._write_path_args(argv) == []


def test_write_path_args_tar_wellformed_returns_archive() -> None:
    assert bdg._write_path_args(["tar", "-c", "-f", "archive.tar"]) == ["archive.tar"]


def test_redirect_outside_denies() -> None:
    d = _eval("echo hi > /etc/foo")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


def test_redirect_dev_null_allows() -> None:
    d = _eval("grep foo file > /dev/null 2>&1")
    assert d.behavior == "allow"


def test_redirect_in_tmp_allows() -> None:
    d = _eval("ls -la > /tmp/listing.txt")
    assert d.behavior == "allow"


# ============================================================
# cwd shifts
# ============================================================


def test_cd_prefix_shifts_cwd_for_following_commands() -> None:
    # cd /tmp && rm file → effective_cwd for rm = /tmp → write within /tmp ok
    d = _eval("cd /tmp && rm subdir/file")
    assert d.behavior == "allow"


def test_git_dash_c_shifts_cwd_for_that_command() -> None:
    d = _eval("git -C /tmp/other-repo log")
    # log is read — passes (e) regardless of cwd, but must match allow pattern.
    # `git -C *` is in DEFAULT_ALLOW.
    assert d.behavior == "allow"


# ============================================================
# redundant-cd (Shell discipline enforcement)
# ============================================================


def test_redundant_cd_absolute_target_denies() -> None:
    # The exact shape that triggered this rule: `cd <cwd>; <command>`.
    d = _eval(f'cd {TEST_CWD}; echo "=== here ==="')
    assert d.behavior == "deny"
    assert d.rule == "redundant-cd"


def test_redundant_cd_with_trailing_slash_denies() -> None:
    d = _eval(f"cd {TEST_CWD}/ && ls -la")
    assert d.behavior == "deny"
    assert d.rule == "redundant-cd"


def test_redundant_cd_dot_denies() -> None:
    d = _eval("cd . && ls")
    assert d.behavior == "deny"
    assert d.rule == "redundant-cd"


def test_non_redundant_cd_to_other_dir_not_flagged() -> None:
    # cd into a genuinely different directory must not trip redundant-cd.
    d = _eval("cd /tmp && rm subdir/file")
    assert d.behavior == "allow"


def test_cd_into_subdir_not_flagged() -> None:
    d = _eval("cd subdir && ls")
    # Not redundant (target != cwd); ls is allowed, so this passes cleanly.
    assert d.rule != "redundant-cd"


def test_redundant_cd_with_dynamic_target_not_flagged() -> None:
    # Runtime-expanded targets are unresolvable statically → never flagged.
    d = _eval('cd "$PWD" && ls')
    assert d.rule != "redundant-cd"


# ============================================================
# Pipe / list / recursion
# ============================================================


def test_pipe_of_safe_commands_allows() -> None:
    d = _eval("grep foo file | head -20")
    assert d.behavior == "allow"


def test_multi_pipe_allows() -> None:
    d = _eval("cat file | grep foo | sort | uniq -c | head")
    # uniq -c lacks an explicit allow pattern in our minimal set → may defer.
    # Accept allow OR defer (the point is no deny on what's clearly read-only).
    assert d.behavior in ("allow", "defer")


def test_pipe_with_one_unsafe_segment_denies() -> None:
    d = _eval("grep foo file | python -c 'print(1)'")
    assert d.behavior == "deny"
    assert d.rule == "interp-inline-exec"


def test_command_subst_safe_allows() -> None:
    d = _eval('grep "$(date)" log')
    assert d.behavior == "allow"


def test_command_subst_unsafe_inner_denies() -> None:
    d = _eval('grep "$(cat /etc/shadow)" log')
    assert d.behavior == "deny"
    assert d.rule == "secret-path"


def test_process_subst_safe_allows() -> None:
    d = _eval("diff <(cat a) <(cat b)")
    # diff isn't in DEFAULT_ALLOW. Should defer (not deny).
    assert d.behavior in ("allow", "defer")


# ============================================================
# Phase 3 — positive allow / defer
# ============================================================


def test_unknown_command_defers() -> None:
    d = _eval("apt list --installed")
    assert d.behavior == "defer"


def test_safe_command_without_allow_pattern_defers() -> None:
    # 'jq' not in our minimal allow list → defer (not deny).
    d = _eval("jq '.foo' data.json")
    assert d.behavior == "defer"


# ============================================================
# Parse errors → defer
# ============================================================


def test_unterminated_quote_defers() -> None:
    d = _eval("grep 'unterminated file")
    assert d.behavior == "defer"


def test_arithmetic_expansion_defers() -> None:
    # bashlex raises NotImplementedError on $(()).
    d = _eval("echo $((1+2))")
    assert d.behavior == "defer"


def test_empty_command_defers_via_parse_failure() -> None:
    # Empty string short-circuits in main(), not evaluate(); evaluate() with
    # empty input goes through parse and returns defer.
    d = _eval("")
    assert d.behavior == "defer"


# ============================================================
# Telemetry
# ============================================================


def test_deny_writes_telemetry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out = tmp_path / "tele.jsonl"
    monkeypatch.setattr(bdg, "_telemetry_path", lambda: out)
    bdg.log_miss("rm /etc/foo", TEST_CWD, "deny", "write-escape")
    lines = out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert rec["cmd"] == "rm /etc/foo"
    assert rec["reason"] == "deny"
    assert rec["details"] == "write-escape"
    assert rec["cwd"] == TEST_CWD


def test_telemetry_path_shards_by_utc_hour() -> None:
    p = bdg._telemetry_path()
    # state/missed_approvals/YYYY/MM/DD/HH.jsonl
    parts = p.parts
    assert "missed_approvals" in parts
    idx = parts.index("missed_approvals")
    assert len(parts[idx + 1]) == 4  # YYYY
    assert len(parts[idx + 2]) == 2  # MM
    assert len(parts[idx + 3]) == 2  # DD
    assert parts[idx + 4].endswith(".jsonl")
    assert len(parts[idx + 4].removesuffix(".jsonl")) == 2  # HH


def test_telemetry_failure_does_not_raise(monkeypatch: pytest.MonkeyPatch) -> None:
    # Point at a path that can't be created (under /proc on linux, or under a file).
    monkeypatch.setattr(bdg, "_telemetry_path", lambda: Path("/proc/cannot/write/here.jsonl"))
    # Should not raise.
    bdg.log_miss("x", "y", "deny", "z")


def test_telemetry_rotates_when_shard_exceeds_threshold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shard = tmp_path / "12.jsonl"
    # Seed the shard with content larger than the threshold.
    shard.write_bytes(b"x" * (bdg.TELEMETRY_MAX_BYTES + 1))
    monkeypatch.setattr(bdg, "_telemetry_path", lambda: shard)

    bdg.log_miss("newer command", TEST_CWD, "deny", "reason")

    rotated = sorted(tmp_path.glob("12.jsonl.*.old"))
    assert len(rotated) == 1
    # Rotated file preserves the pre-rotation bytes.
    assert rotated[0].stat().st_size == bdg.TELEMETRY_MAX_BYTES + 1
    # The new shard contains only the fresh record.
    lines = shard.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["cmd"] == "newer command"


def test_telemetry_does_not_rotate_below_threshold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shard = tmp_path / "12.jsonl"
    shard.write_text('{"seed": true}\n', encoding="utf-8")
    monkeypatch.setattr(bdg, "_telemetry_path", lambda: shard)

    bdg.log_miss("cmd", TEST_CWD, "deny", None)

    assert list(tmp_path.glob("12.jsonl.*.old")) == []
    # Both the seed line and the new record are present.
    assert len(shard.read_text(encoding="utf-8").strip().splitlines()) == 2


def test_telemetry_prunes_old_rotations(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    shard = tmp_path / "12.jsonl"
    shard.write_bytes(b"x" * (bdg.TELEMETRY_MAX_BYTES + 1))
    # Seed more rotated siblings than the retention limit. Names sort so that
    # smaller stamps are "older" — those get pruned when rotation runs.
    for i in range(bdg.TELEMETRY_MAX_ROTATED + 3):
        (tmp_path / f"12.jsonl.2020010{i}T000000Z.old").write_text("old", encoding="utf-8")
    monkeypatch.setattr(bdg, "_telemetry_path", lambda: shard)

    bdg.log_miss("cmd", TEST_CWD, "deny", None)

    rotated = sorted(tmp_path.glob("12.jsonl.*.old"))
    assert len(rotated) == bdg.TELEMETRY_MAX_ROTATED


# ============================================================
# Main entry point — JSON IO
# ============================================================


def _run_main(
    monkeypatch: pytest.MonkeyPatch,
    payload: dict[str, object],
) -> tuple[int, str, str]:
    stdin = io.StringIO(json.dumps(payload))
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr(sys, "stdin", stdin)
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)
    rc = bdg.main()
    return rc, stdout.getvalue(), stderr.getvalue()


def test_main_non_bash_tool_passes_through(monkeypatch: pytest.MonkeyPatch) -> None:
    rc, stdout, _ = _run_main(monkeypatch, {"tool_name": "Read"})
    assert rc == hooks.ALLOW
    assert stdout == ""


def test_main_empty_command_passes_through(monkeypatch: pytest.MonkeyPatch) -> None:
    rc, stdout, _ = _run_main(
        monkeypatch,
        {"tool_name": "Bash", "tool_input": {"command": ""}},
    )
    assert rc == hooks.ALLOW
    assert stdout == ""


def test_main_safe_command_emits_allow_json(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Stub the settings loaders to provide a known allow set.
    monkeypatch.setattr(bdg, "_load_bash_allow_patterns", lambda: DEFAULT_ALLOW)
    monkeypatch.setattr(bdg, "_load_allowed_dirs", list)
    rc, stdout, _ = _run_main(
        monkeypatch,
        {
            "tool_name": "Bash",
            "tool_input": {"command": "grep foo file | head -20"},
            "cwd": TEST_CWD,
        },
    )
    assert rc == hooks.ALLOW
    payload = json.loads(stdout)
    assert payload["hookSpecificOutput"]["permissionDecision"] == "allow"


def test_main_unsafe_command_emits_deny_json_with_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(bdg, "_load_bash_allow_patterns", lambda: DEFAULT_ALLOW)
    monkeypatch.setattr(bdg, "_load_allowed_dirs", list)
    rc, stdout, stderr = _run_main(
        monkeypatch,
        {
            "tool_name": "Bash",
            "tool_input": {"command": "python -c 'print(1)'"},
            "cwd": TEST_CWD,
        },
    )
    assert rc == hooks.BLOCK
    assert "BLOCKED" in stderr
    payload = json.loads(stdout)
    assert payload["hookSpecificOutput"]["permissionDecision"] == "deny"
    reason = payload["hookSpecificOutput"]["permissionDecisionReason"]
    assert "ai/tools/<area>/<slug>/" in reason
    assert "tool.json" in reason


# ============================================================
# settings.json loaders
# ============================================================


def test_load_bash_allow_patterns_extracts_bash_entries(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    fake_home = tmp_path / "home"
    (fake_home / ".claude").mkdir(parents=True)
    (fake_home / ".claude" / "settings.json").write_text(
        json.dumps(
            {
                "permissions": {
                    "allow": [
                        "Bash(grep *)",
                        "Bash(ls)",
                        "Read",
                        "WebSearch",
                        "mcp__*",
                    ],
                    "deny": ["Bash(rm *)"],
                },
            },
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(fake_home))
    patterns = bdg._load_bash_allow_patterns()
    assert "grep *" in patterns
    assert "ls" in patterns
    assert "Read" not in patterns
    assert "rm *" not in patterns


def test_load_allowed_dirs_returns_list(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    fake_home = tmp_path / "home"
    (fake_home / ".claude").mkdir(parents=True)
    (fake_home / ".claude" / "settings.json").write_text(
        json.dumps(
            {
                "permissions": {
                    "allowedDirectories": ["/Users/me/scratch", "~/Downloads"],
                    "allow": [],
                },
            },
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("HOME", str(fake_home))
    dirs = bdg._load_allowed_dirs()
    assert dirs == ["/Users/me/scratch", "~/Downloads"]


def test_load_allowed_dirs_empty_when_absent(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    assert bdg._load_allowed_dirs() == []


def test_allowed_dirs_extend_writable(
    tmp_path: Path,
) -> None:
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    d = bdg.evaluate(
        "mkdir " + str(scratch / "new"),
        TEST_CWD,
        allowed_dirs=[str(scratch)],
        settings_allow=DEFAULT_ALLOW,
    )
    assert d.behavior == "allow"


# ============================================================
# walk_commands traversal details
# ============================================================


def test_walk_commands_yields_one_segment_per_simple_command() -> None:
    trees, err = bdg.parse_safely("grep foo file")
    assert err is None
    assert trees is not None
    segs = list(bdg.walk_commands(trees[0], Path(TEST_CWD)))
    assert len(segs) == 1


def test_walk_commands_yields_three_for_pipeline() -> None:
    trees, err = bdg.parse_safely("a | b | c")
    assert err is None
    assert trees is not None
    segs = list(bdg.walk_commands(trees[0], Path(TEST_CWD)))
    assert len(segs) == 3


def test_walk_commands_recurses_into_command_substitution() -> None:
    trees, err = bdg.parse_safely('echo "$(date +%Y)"')
    assert err is None
    assert trees is not None
    segs = list(bdg.walk_commands(trees[0], Path(TEST_CWD)))
    argv_heads = [bdg._extract_argv(s)[0] for s, _ in segs if bdg._extract_argv(s)]
    assert "echo" in argv_heads
    assert "date" in argv_heads


def test_walk_commands_cd_shift_applies_to_next_command() -> None:
    trees, err = bdg.parse_safely("cd /opt && rm /opt/foo")
    assert err is None
    assert trees is not None
    segs = list(bdg.walk_commands(trees[0], Path("/start")))
    # First segment (cd) — cwd is the starting cwd
    # Second segment (rm) — cwd shifted to /opt
    assert len(segs) == 2
    _cd_node, cd_cwd = segs[0]
    _rm_node, rm_cwd = segs[1]
    assert str(cd_cwd) == "/start"
    assert str(rm_cwd) == "/opt"


# ============================================================
# ~<unknown user> arguments
# ============================================================

UNKNOWN_USER_ARGS = ["~0", "~nosuchuser-zz9", "~nosuchuser-zz9/sub/file"]


def _run_hook_command(
    monkeypatch: pytest.MonkeyPatch,
    command: str,
) -> tuple[int, str, str]:
    monkeypatch.setattr(bdg, "_load_bash_allow_patterns", lambda: DEFAULT_ALLOW)
    monkeypatch.setattr(bdg, "_load_allowed_dirs", list)
    return _run_main(
        monkeypatch,
        {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": TEST_CWD},
    )


@pytest.mark.parametrize("arg", UNKNOWN_USER_ARGS)
def test_unknown_user_tilde_is_rejected_by_expanduser(arg: str) -> None:
    with pytest.raises(RuntimeError):
        Path(arg).expanduser()


@pytest.mark.parametrize("arg", UNKNOWN_USER_ARGS)
def test_expand_user_arg_unknown_user_returns_arg_unchanged(arg: str) -> None:
    assert bdg._expand_user_arg(arg) == arg


@pytest.mark.parametrize(
    ("arg", "relative"),
    [("~", ""), ("~/", ""), ("~/foo", "foo"), ("~/foo/bar.txt", "foo/bar.txt")],
)
def test_expand_user_arg_home_prefix_expands_under_home(
    arg: str,
    relative: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    assert bdg._expand_user_arg(arg) == str(tmp_path / relative)


@pytest.mark.parametrize("arg", ["foo", "/abs/~0", "./~0", "", "a~b"])
def test_expand_user_arg_without_leading_tilde_returns_arg_unchanged(arg: str) -> None:
    assert bdg._expand_user_arg(arg) == arg


@pytest.mark.parametrize("target", UNKNOWN_USER_ARGS)
def test_resolve_cwd_shift_unknown_user_stays_relative_to_cwd(target: str) -> None:
    assert bdg._resolve_cwd_shift(Path("/x"), target) == (Path("/x") / target).resolve()


def test_resolve_cwd_shift_unknown_user_zero_resolves_below_cwd() -> None:
    assert str(bdg._resolve_cwd_shift(Path("/x"), "~0")) == "/x/~0"


def test_resolve_cwd_shift_home_prefix_resolves_to_home(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    assert bdg._resolve_cwd_shift(Path("/x"), "~/sub") == tmp_path / "sub"


@pytest.mark.parametrize("arg", UNKNOWN_USER_ARGS)
def test_hook_echo_unknown_user_tilde_allows_without_traceback(
    arg: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, stdout, stderr = _run_hook_command(monkeypatch, f"echo {arg}")
    assert rc == hooks.ALLOW
    assert "Traceback" not in stderr
    assert json.loads(stdout)["hookSpecificOutput"]["permissionDecision"] == "allow"


def test_hook_cd_unknown_user_tilde_allows_without_traceback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, stdout, stderr = _run_hook_command(monkeypatch, "cd ~0 && ls")
    assert rc == hooks.ALLOW
    assert "Traceback" not in stderr
    assert json.loads(stdout)["hookSpecificOutput"]["permissionDecision"] == "allow"


def test_hook_git_dash_c_unknown_user_tilde_allows_without_traceback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, stdout, stderr = _run_hook_command(monkeypatch, "git -C ~0 status")
    assert rc == hooks.ALLOW
    assert "Traceback" not in stderr
    assert json.loads(stdout)["hookSpecificOutput"]["permissionDecision"] == "allow"


def test_hook_unknown_user_tilde_secret_file_still_denies(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rc, stdout, stderr = _run_hook_command(monkeypatch, "cat ~nosuchuser-zz9/server.pem")
    assert rc == hooks.BLOCK
    assert "Traceback" not in stderr
    assert "BLOCKED [secret-path]" in stderr
    assert json.loads(stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_cd_unknown_user_tilde_keeps_writes_inside_the_literal_directory() -> None:
    assert _eval("cd ~0 && rm file.txt").behavior == "allow"


def test_cd_unknown_user_tilde_relative_escape_denies_write() -> None:
    d = _eval("cd ~0 && rm ../../outside")
    assert d.behavior == "deny"
    assert d.rule == "write-escape"


# ============================================================
# Cluster mutations: held for the user unless they name the local cluster
# ============================================================

CLUSTER_ALLOW = [*DEFAULT_ALLOW, "kubectl *", "helm *", "k3d *", "oi *", "bash *"]


@pytest.mark.parametrize(
    "cmd",
    [
        "kubectl apply -f deploy.yaml",
        "kubectl -n mlops delete pod web-0",
        "kubectl --context dev patch deploy api -p {}",
        "kubectl scale deploy api --replicas=0",
        "kubectl edit cm settings",
        "kubectl replace -f cm.yaml",
        "kubectl rollout restart deploy/api",
        "kubectl --kubeconfig ~/.kube/dev.yaml apply -f x.yaml",
        "kubectl --kubeconfig ~/.kube/localcluster.yaml --context dev apply -f x.yaml",
        "helm upgrade oicm ./chart -n mlops",
        "helm install x ./chart",
        "helm uninstall oicm -n mlops",
        "helm rollback oicm 3",
        "helm --kube-context dev upgrade oicm ./chart",
        "oi deploy",
        "oi upgrade STAGE=oicm-app",
        "k3d cluster delete localcluster",
        "k3d cluster create other",
        "localcluster/scripts/up.sh",
        "bash ./localcluster/scripts/down.sh",
        "make cleanup",
        "make -C installer prepare-cluster",
        "cd /tmp && kubectl apply -f x.yaml",
        "bash -c 'kubectl delete ns mlops'",
    ],
)
def test_cluster_mutations_ask(cmd: str) -> None:
    d = _eval(cmd, allow=CLUSTER_ALLOW)
    assert d.behavior == "ask", cmd
    assert d.rule == "cluster-mutation"
    assert d.reason is not None
    assert "local" in d.reason


@pytest.mark.parametrize(
    "cmd",
    [
        "kubectl --context k3d-localcluster apply -f x.yaml",
        "kubectl --context=k3d-localcluster -n mlops delete pod web-0",
        "kubectl --kubeconfig ~/.kube/localcluster.yaml rollout restart deploy/api",
        "kubectl --kubeconfig=/w/localcluster/cluster-kubeconfig.yaml scale deploy a --replicas=1",
        "helm --kube-context k3d-localcluster upgrade oicm ./chart",
        "helm upgrade oicm ./chart --kubeconfig ~/.kube/localcluster.yaml -n mlops",
        "make restart",
        "PRUNE=0 make restart",
        "make migrate_local",
        "kubectl get pods -n mlops",
        "kubectl rollout status deploy/api",
        "helm status oicm",
        "helm list -A",
        "k3d cluster list",
        "k3d cluster start localcluster",
        "oi show-hosts",
        "make test",
    ],
)
def test_reads_and_local_cluster_changes_do_not_ask(cmd: str) -> None:
    d = _eval(cmd, allow=CLUSTER_ALLOW)
    assert d.behavior == "allow", (cmd, d)


def test_a_deny_elsewhere_in_the_command_wins_over_the_ask() -> None:
    d = _eval("kubectl apply -f x.yaml && python3 -c 'print(1)'", allow=CLUSTER_ALLOW)
    assert d.behavior == "deny"
    assert d.rule == "interp-inline-exec"


def test_main_emits_ask_for_a_cluster_mutation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bdg, "_load_bash_allow_patterns", lambda: CLUSTER_ALLOW)
    monkeypatch.setattr(bdg, "_load_allowed_dirs", list)
    rc, stdout, _ = _run_main(
        monkeypatch,
        {"tool_name": "Bash", "tool_input": {"command": "helm upgrade oicm ./c"}, "cwd": TEST_CWD},
    )
    assert rc == hooks.ALLOW
    output = json.loads(stdout)["hookSpecificOutput"]
    assert output["permissionDecision"] == "ask"
    assert "cluster-mutation" in output["permissionDecisionReason"]
