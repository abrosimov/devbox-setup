from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import language_guard as guard
from _claude_lib.session_state import SessionState

BIN_DIR = Path(__file__).resolve().parent
FENCE = "```"
# Russian text lives in a data file so this source stays ASCII (ruff RUF001).
RU = json.loads((BIN_DIR / "testdata" / "language_guard_ru.json").read_text(encoding="utf-8"))
ENGLISH_REPLY = "Done: the parser is fixed and every test passes. The MR is next, then the review."


@pytest.fixture
def roots(tmp_path: Path) -> tuple[Path, Path]:
    return tmp_path / "sessions", tmp_path / "counters"


def _raw(**fields: str | bool) -> str:
    return json.dumps(fields)


def _prompt(text: str, roots: tuple[Path, Path], session: str = "s1") -> str | None:
    raw = _raw(hook_event_name="UserPromptSubmit", session_id=session, prompt=text)
    return guard.on_prompt(raw, roots[0])


def _stop(
    message: str,
    roots: tuple[Path, Path],
    *,
    event: str = "Stop",
    active: bool = True,
) -> str | None:
    raw = _raw(
        hook_event_name=event,
        session_id="s1",
        last_assistant_message=message,
        stop_hook_active=active,
    )
    return guard.on_stop(raw, roots[0], roots[1])


class TestShare:
    def test_russian_prose_is_cyrillic(self) -> None:
        share = guard.cyrillic_share(RU["reply"])
        assert share is not None
        assert share > 0.9

    def test_code_paths_and_urls_do_not_count(self) -> None:
        assert guard.cyrillic_share(RU["prompt_with_code"]) == 1.0

    def test_fenced_blocks_and_quotes_do_not_count(self) -> None:
        text = f"{RU['reply']}\n\n{FENCE}\n{ENGLISH_REPLY * 5}\n{FENCE}\n\n> {ENGLISH_REPLY * 5}\n"
        share = guard.cyrillic_share(text)
        assert share is not None
        assert share > 0.9

    def test_too_few_letters_have_no_share(self) -> None:
        assert guard.cyrillic_share("ok") is None
        assert guard.cyrillic_share(RU["short"]) is None
        assert guard.cyrillic_share("/techne-deliver EF-9754") is None


class TestPrompt:
    def test_a_russian_prompt_gets_a_reminder(self, roots: tuple[Path, Path]) -> None:
        output = _prompt(RU["prompt"], roots)
        assert output is not None
        context = json.loads(output)["hookSpecificOutput"]
        assert context["hookEventName"] == "UserPromptSubmit"
        assert "Russian" in context["additionalContext"]

    def test_an_english_prompt_gets_none(self, roots: tuple[Path, Path]) -> None:
        assert _prompt("Please fix the failing parser test and run the suite.", roots) is None

    def test_the_share_is_recorded_per_session(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        state = SessionState(roots[0] / "s1")
        assert state.counter(guard.SHARE_COUNTER) >= 90
        assert state.counter(guard.KNOWN_COUNTER) == 1

    def test_a_short_prompt_keeps_the_language_of_the_last_one(
        self, roots: tuple[Path, Path]
    ) -> None:
        _prompt(RU["prompt"], roots)
        assert _prompt("/techne-deliver EF-9754", roots) is not None
        assert SessionState(roots[0] / "s1").counter(guard.SHARE_COUNTER) >= 90

    def test_an_invalid_session_id_records_nothing(self, roots: tuple[Path, Path]) -> None:
        assert _prompt(RU["prompt"], roots, session="../x") is not None
        assert not roots[0].exists()


class TestStop:
    def test_an_english_reply_to_a_russian_user_is_blocked(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        output = _stop(ENGLISH_REPLY, roots)
        assert output is not None
        decoded = json.loads(output)
        assert decoded["decision"] == "block"
        assert "Russian" in decoded["reason"]

    def test_a_russian_reply_passes(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        assert _stop(RU["reply"], roots) is None
        assert _stop(RU["reply_mixed"], roots) is None

    def test_a_reply_that_is_mostly_code_passes(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        reply = f"{RU['short']}\n\n{FENCE}python\n{ENGLISH_REPLY}\n{FENCE}\n"
        assert _stop(reply, roots) is None

    def test_an_english_user_gets_any_reply(self, roots: tuple[Path, Path]) -> None:
        _prompt("Please fix the failing parser test and run the suite.", roots)
        assert _stop(ENGLISH_REPLY, roots) is None

    def test_without_a_recorded_prompt_nothing_is_blocked(self, roots: tuple[Path, Path]) -> None:
        assert _stop(ENGLISH_REPLY, roots) is None

    def test_subagent_stops_are_not_checked(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        assert _stop(ENGLISH_REPLY, roots, event="SubagentStop") is None

    def test_blocks_are_capped_then_the_reply_passes(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        for _ in range(guard.MAX_CONSECUTIVE_BLOCKS):
            assert _stop(ENGLISH_REPLY, roots) is not None
        assert _stop(ENGLISH_REPLY, roots) is None

    def test_a_fresh_stop_chain_starts_the_count_again(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        for _ in range(guard.MAX_CONSECUTIVE_BLOCKS):
            _stop(ENGLISH_REPLY, roots)
        assert _stop(ENGLISH_REPLY, roots, active=False) is not None

    def test_a_passing_reply_resets_the_count(self, roots: tuple[Path, Path]) -> None:
        _prompt(RU["prompt"], roots)
        _stop(ENGLISH_REPLY, roots)
        _stop(ENGLISH_REPLY, roots)
        assert _stop(RU["reply"], roots) is None
        assert _stop(ENGLISH_REPLY, roots) is not None


@pytest.mark.parametrize(
    ("mode", "payload"),
    [
        ("prompt", "not json"),
        ("stop", "[]"),
        ("stop", json.dumps({"session_id": "s1"})),
        ("other", "{}"),
    ],
)
def test_the_hook_fails_open_on_odd_input(mode: str, payload: str, tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(BIN_DIR / "language_guard.py"), mode],
        input=payload,
        capture_output=True,
        text=True,
        check=False,
        env={"HOME": str(tmp_path), "TMPDIR": str(tmp_path)},
    )
    assert result.returncode == 0
    assert result.stdout == ""
