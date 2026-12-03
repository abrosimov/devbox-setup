"""Builders shared by the behaviour-eval runner tests."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, TypedDict

from behaviour_evals.model import ToolCall, Transcript

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# Only the script of the letters matters to the checks, so they come from a code point.
CYRILLIC_LETTER = chr(0x0436)


class RunKwargs(TypedDict, total=False):
    cwd: Path | str
    env: Mapping[str, str]
    input: str
    stdin: int
    capture_output: bool
    text: bool
    encoding: str
    errors: str
    timeout: float
    check: bool


def russian_words(count: int) -> str:
    return " ".join(CYRILLIC_LETTER * 5 for _ in range(count))


def minimal_item(**overrides: object) -> dict[str, object]:
    item: dict[str, object] = {
        "id": 1,
        "prompt": "do the task",
        "expected_output": "the task is done",
        "expectations": ["the task is done"],
    }
    item.update(overrides)
    return item


def write_case_file(
    root: Path, items: list[object], *, suite: str = "demo", skill: str = "demo"
) -> Path:
    path = root / skill / "evals" / "evals.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"skill_name": suite, "evals": items}), encoding="utf-8")
    return path


def transcript_with(reply: str = "", tool_names: tuple[str, ...] = ()) -> Transcript:
    return Transcript(
        tool_calls=tuple(
            ToolCall(name=name, input_json="{}", in_subagent=False) for name in tool_names
        ),
        final_reply=reply,
        is_error=False,
        subtype="success",
        cost_usd=None,
    )


def assistant_line(*blocks: dict[str, object], parent: str | None = None) -> str:
    return json.dumps(
        {
            "type": "assistant",
            "message": {"content": list(blocks)},
            "parent_tool_use_id": parent,
        }
    )


def tool_use(name: str, **arguments: object) -> dict[str, object]:
    return {"type": "tool_use", "name": name, "input": arguments}


def text_block(text: str) -> dict[str, object]:
    return {"type": "text", "text": text}


def result_line(**fields: object) -> str:
    return json.dumps({"type": "result", **fields})
