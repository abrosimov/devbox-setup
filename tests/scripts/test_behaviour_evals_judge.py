from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING

import pytest
from behaviour_eval_fixtures import minimal_item, write_case_file
from behaviour_evals import judge as judge_module
from behaviour_evals.judge import JUDGE_TIMEOUT_SECONDS, grading_prompt, judge
from behaviour_evals.model import Case, JudgeResult, ToolCall, Transcript
from behaviour_evals.parse import parse_case_file

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

EXPECTATIONS = ("first holds", "second holds")
HOLDS = "holds"
BREAKS = "breaks"
ENVIRONMENT = {"HOME": "/throwaway", "CLAUDE_CODE_OAUTH_TOKEN": "tok"}
type Responder = Callable[..., subprocess.CompletedProcess[str]]


def envelope(text: str, *, is_error: bool = False) -> str:
    return json.dumps({"type": "result", "result": text, "is_error": is_error})


def answer(*outcomes: str) -> str:
    return json.dumps(
        {
            "verdicts": [
                {"index": number, "passed": outcome == HOLDS, "evidence": f"evidence {number}"}
                for number, outcome in enumerate(outcomes, 1)
            ]
        }
    )


class Recorder:
    def __init__(self, responder: Responder) -> None:
        self.responder = responder
        self.calls: list[tuple[list[str], dict[str, object]]] = []

    def __call__(self, argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        self.calls.append((argv, kwargs))
        return self.responder(argv, **kwargs)


def reply(stdout: str, *, returncode: int = 0, stderr: str = "") -> Responder:
    def respond(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(argv, returncode, stdout=stdout, stderr=stderr)

    return respond


def run_judge(
    monkeypatch: pytest.MonkeyPatch, responder: Responder, cwd: Path
) -> tuple[Recorder, JudgeResult]:
    recorder = Recorder(responder)
    monkeypatch.setattr(judge_module.subprocess, "run", recorder)
    result = judge(
        "/bin/claude",
        "model-x",
        "the grading prompt",
        EXPECTATIONS,
        cwd=cwd,
        environment=ENVIRONMENT,
    )
    return recorder, result


class TestJudge:
    def test_valid_answer_gives_verdicts_and_no_error(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        _, result = run_judge(monkeypatch, reply(envelope(answer(HOLDS, HOLDS))), tmp_path)

        assert result.error is None
        assert [v.passed for v in result.verdicts] == [True, True]
        assert result.passed is True
        assert result.raw == answer(HOLDS, HOLDS)

    def test_one_failed_expectation_fails_the_result(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        _, result = run_judge(monkeypatch, reply(envelope(answer(HOLDS, BREAKS))), tmp_path)

        assert result.error is None
        assert result.passed is False

    def test_fenced_answer_is_accepted(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        fenced = f"```json\n{answer(HOLDS, HOLDS)}\n```"

        _, result = run_judge(monkeypatch, reply(envelope(fenced)), tmp_path)

        assert result.error is None
        assert result.passed is True

    @pytest.mark.parametrize(
        "text",
        ["Both pass, I believe.", answer(HOLDS), answer(HOLDS, HOLDS, HOLDS), "{"],
        ids=["prose", "too-few", "too-many", "truncated"],
    )
    def test_malformed_answer_is_an_error_with_the_raw_text_kept_and_fails(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, text: str
    ) -> None:
        _, result = run_judge(monkeypatch, reply(envelope(text)), tmp_path)

        assert result.error is not None
        assert "malformed judge answer" in result.error
        assert result.raw == text
        assert result.verdicts == ()
        assert result.passed is False

    def test_non_zero_exit_is_an_error_even_with_a_good_looking_answer(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        responder = reply(envelope(answer(HOLDS, HOLDS)), returncode=1, stderr="rate limited")

        _, result = run_judge(monkeypatch, responder, tmp_path)

        assert result.error is not None
        assert "exit 1" in result.error
        assert "rate limited" in result.error
        assert result.passed is False

    def test_error_envelope_is_an_error_even_with_exit_zero(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        responder = reply(envelope(answer(HOLDS, HOLDS), is_error=True))

        _, result = run_judge(monkeypatch, responder, tmp_path)

        assert result.error is not None
        assert "judge session failed" in result.error
        assert result.passed is False

    def test_non_json_output_is_an_error_and_keeps_the_raw_output(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        _, result = run_judge(monkeypatch, reply("Segmentation fault"), tmp_path)

        assert result.error is not None
        assert result.raw == "Segmentation fault"
        assert result.passed is False

    def test_timeout_is_an_error_not_an_exception(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        def expire(argv: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            raise subprocess.TimeoutExpired(argv, JUDGE_TIMEOUT_SECONDS)

        _, result = run_judge(monkeypatch, expire, tmp_path)

        assert result.error is not None
        assert "did not answer" in result.error
        assert result.verdicts == ()
        assert result.passed is False

    def test_the_judge_session_has_no_tools_no_persistence_and_the_prompt_on_stdin(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        recorder, _ = run_judge(monkeypatch, reply(envelope(answer(HOLDS, HOLDS))), tmp_path)

        ((argv, kwargs),) = recorder.calls
        assert argv == [
            "/bin/claude",
            "-p",
            "--output-format",
            "json",
            "--model",
            "model-x",
            "--tools",
            "",
            "--no-session-persistence",
        ]
        assert kwargs["input"] == "the grading prompt"
        assert kwargs["cwd"] == tmp_path
        assert kwargs["env"] == ENVIRONMENT
        assert kwargs["timeout"] == JUDGE_TIMEOUT_SECONDS

    def test_the_judge_session_decodes_utf_8_with_replacement(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        recorder, _ = run_judge(monkeypatch, reply(envelope(answer(HOLDS, HOLDS))), tmp_path)

        ((_, kwargs),) = recorder.calls
        assert (kwargs["encoding"], kwargs["errors"]) == ("utf-8", "replace")

    def test_undecodable_bytes_in_the_answer_do_not_crash_the_judge(self, tmp_path: Path) -> None:
        payload = envelope(answer(HOLDS, HOLDS)).encode().replace(b"evidence 1", b"caf\xe9")
        script = tmp_path / "claude"
        (tmp_path / "answer.json").write_bytes(payload)
        script.write_text('#!/bin/sh\ncat "$(dirname "$0")/answer.json"\n', encoding="utf-8")
        script.chmod(0o755)

        result = judge(
            str(script), "model-x", "prompt", EXPECTATIONS, cwd=tmp_path, environment=ENVIRONMENT
        )

        assert result.error is None
        assert result.passed is True
        assert result.verdicts[0].evidence == "caf\N{REPLACEMENT CHARACTER}"

    def test_the_judge_never_asks_for_a_permission_bypass(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        recorder, _ = run_judge(monkeypatch, reply(envelope(answer(HOLDS, HOLDS))), tmp_path)

        flat = " ".join(recorder.calls[0][0])
        assert "bypassPermissions" not in flat
        assert "dangerously" not in flat
        assert "--allowedTools" not in flat


class TestGradingPrompt:
    def case_from(self, tmp_path: Path, **overrides: object) -> Case:
        item = minimal_item(**overrides)
        return parse_case_file(write_case_file(tmp_path, [item]))[0]

    def transcript(
        self, *, calls: tuple[ToolCall, ...] = (), reply: str = "the reply"
    ) -> Transcript:
        return Transcript(
            tool_calls=calls, final_reply=reply, is_error=False, subtype="success", cost_usd=None
        )

    def test_sections_carry_the_case_the_calls_the_diff_and_the_reply(self, tmp_path: Path) -> None:
        case = self.case_from(
            tmp_path,
            prompt="fix the parser",
            expected_output="a fixed parser",
            expectations=["it edits parse.py", "it runs the tests"],
        )
        calls = (
            ToolCall(name="Edit", input_json='{"path": "parse.py"}', in_subagent=False),
            ToolCall(name="Bash", input_json='{"command": "pytest"}', in_subagent=True),
        )

        prompt = grading_prompt(case, self.transcript(calls=calls), "+fixed line")

        assert "fix the parser" in prompt
        assert "a fixed parser" in prompt
        assert '- Edit: {"path": "parse.py"}' in prompt
        assert '- Bash (subagent): {"command": "pytest"}' in prompt
        assert "+fixed line" in prompt
        assert "the reply" in prompt
        assert "1. it edits parse.py\n2. it runs the tests" in prompt

    def test_empty_evidence_is_labelled(self, tmp_path: Path) -> None:
        case = self.case_from(tmp_path)

        prompt = grading_prompt(case, self.transcript(reply=""), "")

        assert "(none)" in prompt
        assert "(no changes)" in prompt
        assert "(empty)" in prompt

    def test_braces_in_the_evidence_do_not_break_the_template(self, tmp_path: Path) -> None:
        case = self.case_from(tmp_path, prompt="return {x} and {0}", expectations=["keeps {a}"])
        calls = (ToolCall(name="Write", input_json='{"content": "{}"}', in_subagent=False),)

        prompt = grading_prompt(case, self.transcript(calls=calls, reply="{reply}"), "{diff}")

        assert "return {x} and {0}" in prompt
        assert "1. keeps {a}" in prompt
        assert '{"content": "{}"}' in prompt
        assert "{reply}" in prompt
        assert "{diff}" in prompt

    def test_a_huge_diff_is_cut_and_says_so(self, tmp_path: Path) -> None:
        case = self.case_from(tmp_path)
        diff = "+" + "x" * 100_000

        prompt = grading_prompt(case, self.transcript(), diff)

        assert "more characters cut" in prompt
        assert len(prompt) < 70_000

    def test_a_long_tool_input_is_cut(self, tmp_path: Path) -> None:
        case = self.case_from(tmp_path)
        calls = (ToolCall(name="Write", input_json="y" * 5000, in_subagent=False),)

        prompt = grading_prompt(case, self.transcript(calls=calls), "")

        assert "y" * 5000 not in prompt
        assert "more characters cut" in prompt

    def test_a_diff_at_the_limit_is_not_cut(self, tmp_path: Path) -> None:
        case = self.case_from(tmp_path)

        prompt = grading_prompt(case, self.transcript(), "d" * 60_000)

        assert "more characters cut" not in prompt
