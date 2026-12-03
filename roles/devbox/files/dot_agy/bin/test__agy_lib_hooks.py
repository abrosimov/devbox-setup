from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _agy_lib import hooks

if TYPE_CHECKING:
    from collections.abc import Callable


def _printed(monkeypatch: pytest.MonkeyPatch) -> io.StringIO:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    return out


def test_read_hook_input_parses_valid_json(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO('{"tool_name": "Bash", "ok": true}'))
    parsed = hooks.read_hook_input()
    assert parsed == {"tool_name": "Bash", "ok": True}


def test_read_hook_input_returns_empty_on_empty_stdin(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    assert hooks.read_hook_input() == {}


def test_read_hook_input_returns_empty_on_whitespace(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("   \n\t "))
    assert hooks.read_hook_input() == {}


def test_read_hook_input_returns_empty_on_invalid_json(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("not json {"))
    assert hooks.read_hook_input() == {}


def test_read_hook_input_returns_empty_on_non_object_top_level(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("[1, 2, 3]"))
    assert hooks.read_hook_input() == {}


def test_write_additional_context_emits_json(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_additional_context("hello world")
    payload = json.loads(out.getvalue())
    assert payload == {"additionalContext": "hello world"}


def test_write_stop_block_keeps_the_agent_running_with_the_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = _printed(monkeypatch)
    hooks.write_stop_block("fix m.py:3\n- second line → ok")
    assert json.loads(out.getvalue()) == {
        "decision": "continue",
        "reason": "fix m.py:3\n- second line → ok",
    }


def test_write_stop_block_does_not_use_the_claude_block_word_or_the_context_shape(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = _printed(monkeypatch)
    hooks.write_stop_block("reason")
    payload = json.loads(out.getvalue())
    assert payload["decision"] != "block"
    assert "additionalContext" not in payload
    assert "hookSpecificOutput" not in payload


def test_write_stop_allow_lets_the_agent_stop_and_carries_the_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = _printed(monkeypatch)
    hooks.write_stop_allow("2 findings far from your edit")
    assert json.loads(out.getvalue()) == {
        "decision": "allow",
        "reason": "2 findings far from your edit",
    }


def test_write_stop_allow_and_block_differ_only_in_the_decision_word(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    allow_out = _printed(monkeypatch)
    hooks.write_stop_allow("same")
    block_out = _printed(monkeypatch)
    hooks.write_stop_block("same")
    allow = json.loads(allow_out.getvalue())
    block = json.loads(block_out.getvalue())
    assert allow["reason"] == block["reason"]
    assert allow["decision"] != block["decision"]


def test_write_pre_tool_use_allow_emits_an_allow_decision_with_the_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = _printed(monkeypatch)
    hooks.write_pre_tool_use_allow("check this parameter")
    assert json.loads(out.getvalue()) == {"decision": "allow", "reason": "check this parameter"}


def test_write_pre_tool_use_deny_emits_a_deny_decision_with_the_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = _printed(monkeypatch)
    hooks.write_pre_tool_use_deny("BLOCKED: no\nsecond line → ok")
    assert json.loads(out.getvalue()) == {
        "decision": "deny",
        "reason": "BLOCKED: no\nsecond line → ok",
    }


@pytest.mark.parametrize("writer", [hooks.write_pre_tool_use_allow, hooks.write_pre_tool_use_deny])
def test_pre_tool_use_decisions_use_the_flat_shape_not_the_claude_nested_one(
    monkeypatch: pytest.MonkeyPatch,
    writer: Callable[[str], None],
) -> None:
    out = _printed(monkeypatch)
    writer("reason")
    payload = json.loads(out.getvalue())
    assert set(payload) == {"decision", "reason"}


def test_the_removed_pre_tool_use_context_writer_stays_removed() -> None:
    assert not hasattr(hooks, "write_pre_tool_use_context")


def test_write_decision_allow(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_decision("allow")
    payload = json.loads(out.getvalue())
    assert payload == {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
        },
    }


def test_write_decision_deny_with_reason(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_decision("deny", reason="not allowed")
    payload = json.loads(out.getvalue())
    assert payload == {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "not allowed",
        },
    }


def test_write_decision_defer(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_decision("defer")
    payload = json.loads(out.getvalue())
    assert payload == {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "defer",
        },
    }


def test_exit_code_constants() -> None:
    assert hooks.ALLOW == 0
    assert hooks.BLOCK == 2


def test_write_permission_request_decision_allow(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_permission_request_decision("allow")
    payload = json.loads(out.getvalue())
    assert payload == {
        "hookSpecificOutput": {
            "hookEventName": "PermissionRequest",
            "decision": {"behavior": "allow"},
        },
    }


def test_write_permission_request_decision_deny(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_permission_request_decision("deny")
    payload = json.loads(out.getvalue())
    assert payload == {
        "hookSpecificOutput": {
            "hookEventName": "PermissionRequest",
            "decision": {"behavior": "deny"},
        },
    }


def test_write_permission_request_decision_exact_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    hooks.write_permission_request_decision("allow")
    payload = json.loads(out.getvalue())
    # The PermissionRequest shape must use ``decision.behavior`` (nested), NOT
    # the PreToolUse ``permissionDecision`` (flat). Guard against accidental
    # regression to the PreToolUse shape.
    hook_specific = payload["hookSpecificOutput"]
    assert "permissionDecision" not in hook_specific
    assert "decision" in hook_specific
    assert hook_specific["decision"] == {"behavior": "allow"}
    assert hook_specific["hookEventName"] == "PermissionRequest"


def test_write_permission_request_decision_distinct_from_write_decision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pre_out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", pre_out)
    hooks.write_decision("allow")
    pre_payload = json.loads(pre_out.getvalue())

    perm_out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", perm_out)
    hooks.write_permission_request_decision("allow")
    perm_payload = json.loads(perm_out.getvalue())

    assert pre_payload != perm_payload
    assert pre_payload["hookSpecificOutput"].get("permissionDecision") == "allow"
    assert perm_payload["hookSpecificOutput"]["decision"]["behavior"] == "allow"
