#!/usr/bin/env python3
"""Reply in the user's language: a reminder on the prompt and a check at the end of the turn.

  language_guard.py prompt   UserPromptSubmit. Record the share of Cyrillic letters in the
                             prompt in the session's state; when Cyrillic dominates, add a
                             reminder to the model's context to reply in that language.
  language_guard.py stop     Stop. When the user's last prompt that carried enough prose was
                             mostly Cyrillic and the reply's prose is under 30% Cyrillic, block
                             the end of the turn once more, at most MAX_CONSECUTIVE_BLOCKS
                             times in a row (the counter of stop_user_actions_guard.py).
                             SubagentStop is never checked: a subagent reports to the session.

Prose is what remains after removing fenced blocks, block quotes, inline code, URLs, paths and
identifiers (tokens with a slash, digit or underscore), so code, commands and drafts quoted in
another language do not count. Text with fewer than MIN_LETTERS letters left has no language and
changes nothing. Fails open: odd input, an unwritable state or an unknown mode allow silently.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Final

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _claude_lib.session_state import SESSION_ID_RE, SessionState, state_root
from pydantic import BaseModel, ConfigDict, ValidationError
from stop_user_actions_guard import MAX_CONSECUTIVE_BLOCKS, BlockCounter

__all__ = ["MAX_CONSECUTIVE_BLOCKS", "cyrillic_share", "on_prompt", "on_stop"]

SHARE_COUNTER: Final[str] = "prompt_cyrillic_percent"
KNOWN_COUNTER: Final[str] = "prompt_language_known"
COUNTER_DIR: Final[Path] = Path(tempfile.gettempdir()) / "stop_language_guard"
MIN_LETTERS: Final[int] = 8
USER_CYRILLIC_PERCENT: Final[int] = 50
REPLY_MIN_SHARE: Final[float] = 0.30

NOISE: Final[tuple[re.Pattern[str], ...]] = (
    re.compile(r"^ {0,3}(`{3,}|~{3,}).*?(?:^ {0,3}\1[ \t]*$|\Z)", re.DOTALL | re.MULTILINE),
    re.compile(r"^[ \t]*>.*$", re.MULTILINE),
    re.compile(r"`+[^`\n]*`+"),
    re.compile(r"\b[a-zA-Z][a-zA-Z0-9+.-]*://\S+"),
    re.compile(r"\S*[/\\_\d]\S*"),
)
CYRILLIC: Final[re.Pattern[str]] = re.compile(r"[\u0400-\u04FF]")
LATIN: Final[re.Pattern[str]] = re.compile(r"[A-Za-z]")

REMINDER: Final[str] = (
    "The user writes in Russian (Cyrillic script). Write the prose of every reply in Russian; "
    "code, commands, paths, identifiers and quoted drafts for another audience stay as they are."
)
BLOCK_REASON: Final[str] = (
    "Language check failed: the user writes in Russian, but the prose of this reply is "
    "{percent}% Cyrillic. Rewrite the reply's prose in Russian; keep code, commands, paths, "
    "identifiers and quoted drafts as they are (fenced blocks and block quotes are not counted)."
)


class _Input(BaseModel):
    model_config = ConfigDict(extra="ignore")

    session_id: str | None = None
    hook_event_name: str | None = None


class PromptInput(_Input):
    prompt: str


class StopInput(_Input):
    last_assistant_message: str
    stop_hook_active: bool | None = None


def prose(text: str) -> str:
    for pattern in NOISE:
        text = pattern.sub(" ", text)
    return text


def cyrillic_share(text: str) -> float | None:
    """Share of Cyrillic among the letters of the text's prose; None below MIN_LETTERS."""
    remaining = prose(text)
    cyrillic = len(CYRILLIC.findall(remaining))
    total = cyrillic + len(LATIN.findall(remaining))
    if total < MIN_LETTERS:
        return None
    return cyrillic / total


def _session(session_id: str | None, root: Path) -> SessionState | None:
    if session_id is None or not SESSION_ID_RE.match(session_id):
        return None
    return SessionState(root / session_id)


def _log(message: str) -> None:
    sys.stderr.write(f"[language-guard] {message}\n")


def on_prompt(raw: str, root: Path) -> str | None:
    try:
        data = PromptInput.model_validate_json(raw)
    except ValidationError:
        return None
    share = cyrillic_share(data.prompt)
    state = _session(data.session_id, root)
    if share is not None and state is not None:
        state.set_counter(SHARE_COUNTER, round(share * 100))
        state.set_counter(KNOWN_COUNTER, 1)
    if share is None and state is not None and state.counter(KNOWN_COUNTER):
        dominant = state.counter(SHARE_COUNTER) >= USER_CYRILLIC_PERCENT
    else:
        dominant = share is not None and share * 100 >= USER_CYRILLIC_PERCENT
    if not dominant:
        return None
    payload = {
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": REMINDER},
    }
    return json.dumps(payload)


def _wrong_language_share(data: StopInput, state: SessionState) -> float | None:
    """The reply's Cyrillic share when the user writes Cyrillic and the reply does not."""
    if state.counter(SHARE_COUNTER) < USER_CYRILLIC_PERCENT:
        return None
    share = cyrillic_share(data.last_assistant_message)
    return share if share is not None and share < REPLY_MIN_SHARE else None


def on_stop(raw: str, root: Path, counter_dir: Path) -> str | None:
    try:
        data = StopInput.model_validate_json(raw)
    except ValidationError:
        return None
    state = _session(data.session_id, root)
    if data.hook_event_name == "SubagentStop" or state is None or not state.counter(KNOWN_COUNTER):
        return None
    counter = BlockCounter(counter_dir, data.session_id)
    share = _wrong_language_share(data, state)
    if share is None:
        counter.reset()
        return None
    previous = 0 if data.stop_hook_active is False else counter.read()
    if previous >= MAX_CONSECUTIVE_BLOCKS:
        counter.reset()
        _log(f"allowing after {previous} consecutive blocks")
        return None
    if not counter.write(previous + 1):
        return None
    reason = BLOCK_REASON.format(percent=round(share * 100))
    return json.dumps({"decision": "block", "reason": reason})


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else ""
    raw = sys.stdin.read()
    if mode == "prompt":
        output = on_prompt(raw, state_root())
    elif mode == "stop":
        output = on_stop(raw, state_root(), COUNTER_DIR)
    else:
        _log(f"unknown mode {mode!r}, allowing")
        output = None
    if output is not None:
        sys.stdout.write(output)
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
