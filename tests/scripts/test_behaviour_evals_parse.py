from __future__ import annotations

import json
from typing import TYPE_CHECKING, ClassVar

import pytest
from behaviour_eval_fixtures import (
    assistant_line,
    minimal_item,
    result_line,
    text_block,
    tool_use,
    write_case_file,
)
from behaviour_evals.model import (
    CaseLoadError,
    CommandSucceeds,
    DeploySettings,
    FileRegex,
    JudgeAnswerError,
    Language,
    NoToolUse,
    ReplyLanguage,
    ReplyRegex,
    ReportError,
    SetupError,
)
from behaviour_evals.parse import (
    CHECK_KINDS,
    parse_case_file,
    parse_deploy_settings,
    parse_judge_answer,
    parse_report_summaries,
    parse_result_envelope,
    parse_transcript,
)

if TYPE_CHECKING:
    from pathlib import Path

    from behaviour_evals.model import Check

EXPECTATIONS = ("first holds", "second holds")


def verdicts_json(*entries: dict[str, object]) -> str:
    return json.dumps({"verdicts": list(entries)})


def verdict(index: int, *, passed: bool = True, evidence: str = "seen") -> dict[str, object]:
    return {"index": index, "passed": passed, "evidence": evidence}


class TestParseCaseFile:
    def test_minimal_item_loads_with_no_checks_files_or_target(self, tmp_path: Path) -> None:
        path = write_case_file(tmp_path, [minimal_item()], suite="demo-suite")

        (case,) = parse_case_file(path)

        assert case.suite == "demo-suite"
        assert case.id == "1"
        assert case.key == "demo-suite/1"
        assert case.prompt == "do the task"
        assert case.expected_output == "the task is done"
        assert case.expectations == ("the task is done",)
        assert case.checks == ()
        assert case.files == ()
        assert case.target is None
        assert case.source == path

    @pytest.mark.parametrize(("raw_id", "expected"), [(0, "0"), (7, "7"), ("a-b", "a-b")])
    def test_integer_and_string_ids_become_strings(
        self, tmp_path: Path, raw_id: object, expected: str
    ) -> None:
        path = write_case_file(tmp_path, [minimal_item(id=raw_id)])

        assert parse_case_file(path)[0].id == expected

    @pytest.mark.parametrize("raw_id", [True, False])
    def test_boolean_id_is_rejected(self, tmp_path: Path, raw_id: object) -> None:
        path = write_case_file(tmp_path, [minimal_item(id=raw_id)])

        with pytest.raises(CaseLoadError):
            parse_case_file(path)

    @pytest.mark.parametrize("missing", ["id", "prompt", "expected_output", "expectations"])
    def test_item_without_a_required_field_is_rejected(self, tmp_path: Path, missing: str) -> None:
        item = minimal_item()
        del item[missing]
        path = write_case_file(tmp_path, [item])

        with pytest.raises(CaseLoadError, match=missing):
            parse_case_file(path)

    def test_non_string_expectation_is_rejected(self, tmp_path: Path) -> None:
        path = write_case_file(tmp_path, [minimal_item(expectations=["ok", 3])])

        with pytest.raises(CaseLoadError):
            parse_case_file(path)

    @pytest.mark.parametrize("target", [3, ["a"], True])
    def test_non_string_target_is_rejected(self, tmp_path: Path, target: object) -> None:
        path = write_case_file(tmp_path, [minimal_item(target=target)])

        with pytest.raises(CaseLoadError, match="target"):
            parse_case_file(path)

    def test_target_is_kept(self, tmp_path: Path) -> None:
        path = write_case_file(tmp_path, [minimal_item(target="code-comments")])

        assert parse_case_file(path)[0].target == "code-comments"

    def test_unreadable_file_names_the_path(self, tmp_path: Path) -> None:
        missing = tmp_path / "nope" / "evals" / "evals.json"

        with pytest.raises(CaseLoadError, match="nope"):
            parse_case_file(missing)

    @pytest.mark.parametrize(
        "text",
        [
            "not json",
            "[]",
            '{"skill_name": "x"}',
            '{"evals": []}',
            '{"skill_name": 3, "evals": []}',
            '{"skill_name": "x", "evals": {}}',
        ],
    )
    def test_malformed_document_is_rejected_with_the_path(self, tmp_path: Path, text: str) -> None:
        path = tmp_path / "evals.json"
        path.write_text(text, encoding="utf-8")

        with pytest.raises(CaseLoadError, match=r"evals\.json"):
            parse_case_file(path)


class TestChecksParsing:
    def checks_for(self, tmp_path: Path, checks: list[object]) -> tuple[Check, ...]:
        path = write_case_file(tmp_path, [minimal_item(checks=checks)])
        return parse_case_file(path)[0].checks

    def test_every_check_kind_loads_into_its_own_type(self, tmp_path: Path) -> None:
        checks = self.checks_for(
            tmp_path,
            [
                {"kind": "no_tool_use", "tools": ["Task", "Agent"]},
                {"kind": "file_regex_present", "glob": "*.py", "pattern": "x"},
                {"kind": "file_regex_absent", "glob": "src/**/*.go", "pattern": "y"},
                {"kind": "command_succeeds", "argv": ["pytest", "-q"]},
                {"kind": "reply_language", "lang": "ru"},
                {"kind": "final_reply_regex_present", "pattern": "a"},
                {"kind": "final_reply_regex_absent", "pattern": "b"},
            ],
        )

        assert [type(check) for check in checks] == [
            NoToolUse,
            FileRegex,
            FileRegex,
            CommandSucceeds,
            ReplyLanguage,
            ReplyRegex,
            ReplyRegex,
        ]
        assert [check.kind for check in checks] == [
            "no_tool_use",
            "file_regex_present",
            "file_regex_absent",
            "command_succeeds",
            "reply_language",
            "final_reply_regex_present",
            "final_reply_regex_absent",
        ]

    def test_parameters_survive_loading(self, tmp_path: Path) -> None:
        no_tool, regex, command, language = self.checks_for(
            tmp_path,
            [
                {"kind": "no_tool_use", "tools": ["Task", "Task", "Agent"]},
                {"kind": "file_regex_absent", "glob": "docs/*.md", "pattern": "^TODO$"},
                {"kind": "command_succeeds", "argv": ["pytest", "-q"]},
                {"kind": "reply_language", "lang": "en"},
            ],
        )

        assert no_tool == NoToolUse(tools=frozenset({"Task", "Agent"}))
        assert isinstance(regex, FileRegex)
        assert (regex.glob, regex.present) == ("docs/*.md", False)
        assert regex.pattern.search("a\nTODO\nb") is not None
        assert command == CommandSucceeds(argv=("pytest", "-q"))
        assert language == ReplyLanguage(lang=Language.ENGLISH)

    def test_unknown_check_kind_names_the_known_kinds(self, tmp_path: Path) -> None:
        path = write_case_file(tmp_path, [minimal_item(checks=[{"kind": "telepathy"}])])

        with pytest.raises(CaseLoadError) as raised:
            parse_case_file(path)

        message = str(raised.value)
        assert "unknown check kind 'telepathy'" in message
        for kind in CHECK_KINDS:
            assert kind in message

    @pytest.mark.parametrize(
        "check",
        [
            {"kind": "no_tool_use"},
            {"kind": "no_tool_use", "tools": []},
            {"kind": "file_regex_present", "glob": "*.py"},
            {"kind": "file_regex_absent", "pattern": "x"},
            {"kind": "file_regex_present", "glob": 3, "pattern": "x"},
            {"kind": "command_succeeds"},
            {"kind": "command_succeeds", "argv": []},
            {"kind": "command_succeeds", "argv": "pytest"},
            {"kind": "reply_language"},
            {"kind": "reply_language", "lang": 3},
            {"kind": "final_reply_regex_present"},
            {"kind": "final_reply_regex_absent", "pattern": 5},
        ],
        ids=json.dumps,
    )
    def test_known_kind_with_missing_or_mistyped_parameters_is_malformed(
        self, tmp_path: Path, check: dict[str, object]
    ) -> None:
        path = write_case_file(tmp_path, [minimal_item(checks=[check])])

        with pytest.raises(CaseLoadError, match="malformed parameters"):
            parse_case_file(path)

    @pytest.mark.parametrize(
        "check",
        [
            {"kind": "no_tool_use", "tools": ["Task", 3]},
            {"kind": "command_succeeds", "argv": ["pytest", 3]},
        ],
        ids=["tools", "argv"],
    )
    def test_non_string_list_entries_are_rejected(
        self, tmp_path: Path, check: dict[str, object]
    ) -> None:
        path = write_case_file(tmp_path, [minimal_item(checks=[check])])

        with pytest.raises(CaseLoadError, match="every entry must be a string"):
            parse_case_file(path)

    @pytest.mark.parametrize(
        "check",
        [
            {"kind": "file_regex_present", "glob": "*.py", "pattern": "("},
            {"kind": "file_regex_absent", "glob": "*.py", "pattern": "[a-"},
            {"kind": "final_reply_regex_present", "pattern": "*oops"},
            {"kind": "final_reply_regex_absent", "pattern": "(?P<x"},
        ],
        ids=["unclosed-group", "unclosed-class", "nothing-to-repeat", "unterminated-name"],
    )
    def test_invalid_regular_expression_is_rejected(
        self, tmp_path: Path, check: dict[str, object]
    ) -> None:
        path = write_case_file(tmp_path, [minimal_item(checks=[check])])

        with pytest.raises(CaseLoadError, match="invalid regular expression"):
            parse_case_file(path)

    def test_unsupported_language_names_the_supported_ones(self, tmp_path: Path) -> None:
        path = write_case_file(
            tmp_path, [minimal_item(checks=[{"kind": "reply_language", "lang": "de"}])]
        )

        with pytest.raises(CaseLoadError, match="supported: en, ru"):
            parse_case_file(path)

    @pytest.mark.parametrize("check", ["no_tool_use", 3, None, {"tools": ["a"]}, ["kind"]])
    def test_check_that_is_not_an_object_with_a_kind_is_rejected(
        self, tmp_path: Path, check: object
    ) -> None:
        path = write_case_file(tmp_path, [minimal_item(checks=[check])])

        with pytest.raises(CaseLoadError, match="kind"):
            parse_case_file(path)

    def test_checks_that_are_not_an_array_are_rejected(self, tmp_path: Path) -> None:
        path = write_case_file(tmp_path, [minimal_item(checks={"kind": "no_tool_use"})])

        with pytest.raises(CaseLoadError, match="checks"):
            parse_case_file(path)

    @pytest.mark.parametrize(
        "glob",
        [
            "../outside/*.py",
            "a/../../b",
            "/etc/*",
            "",
            ".git/config",
            ".git/**",
            "**/.GIT/*",
            "src/.Git/**",
        ],
    )
    def test_glob_that_escapes_the_workspace_is_rejected(self, tmp_path: Path, glob: str) -> None:
        check = {"kind": "file_regex_present", "glob": glob, "pattern": "x"}
        path = write_case_file(tmp_path, [minimal_item(checks=[check])])

        with pytest.raises(CaseLoadError, match="relative path inside the workspace"):
            parse_case_file(path)

    @pytest.mark.parametrize("glob", ["**/.gitignore", ".github/**", "src/.gitkeep", "**/*.py"])
    def test_glob_that_merely_starts_with_git_is_accepted(self, tmp_path: Path, glob: str) -> None:
        check = {"kind": "file_regex_present", "glob": glob, "pattern": "x"}
        path = write_case_file(tmp_path, [minimal_item(checks=[check])])

        (case,) = parse_case_file(path)

        assert [check.kind for check in case.checks] == ["file_regex_present"]


class TestWorkspaceFiles:
    @pytest.mark.parametrize(
        "relative",
        [
            "../secret",
            "a/../../secret",
            "/etc/passwd",
            "",
            ".git/config",
            ".GIT/config",
            ".Git/hooks/pre-commit",
            "sub/.git/x",
        ],
    )
    def test_fixture_path_outside_the_workspace_is_rejected(
        self, tmp_path: Path, relative: str
    ) -> None:
        item = minimal_item(fixture={"files": {relative: "content"}})
        path = write_case_file(tmp_path, [item])

        with pytest.raises(CaseLoadError, match="relative path inside the workspace"):
            parse_case_file(path)

    @pytest.mark.parametrize(
        "relative", [".gitignore", ".github/workflows/ci.yml", "src/.gitkeep", "git/config"]
    )
    def test_fixture_path_that_merely_starts_with_git_is_accepted(
        self, tmp_path: Path, relative: str
    ) -> None:
        item = minimal_item(fixture={"files": {relative: "content"}})
        path = write_case_file(tmp_path, [item])

        (case,) = parse_case_file(path)

        assert [file.relative_path for file in case.files] == [relative]

    @pytest.mark.parametrize(
        "relative",
        ["../secret.txt", "a/../../secret.txt", "/etc/passwd", ".git/config", "src/.gIt/a"],
    )
    def test_input_file_path_outside_the_skill_is_rejected(
        self, tmp_path: Path, relative: str
    ) -> None:
        (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
        path = write_case_file(tmp_path, [minimal_item(files=[relative])])

        with pytest.raises(CaseLoadError, match="relative path inside the workspace"):
            parse_case_file(path)

    @pytest.mark.parametrize(
        "fixture",
        [
            {"files": {"a.txt": "x"}, "extra": {}},
            {"dirs": {"a": "x"}},
            {"file": {"a.txt": "x"}},
            {},
            [],
            "a.txt",
        ],
        ids=["extra-key", "dirs-only", "singular", "empty", "array", "string"],
    )
    def test_fixture_with_any_key_other_than_files_is_rejected(
        self, tmp_path: Path, fixture: object
    ) -> None:
        path = write_case_file(tmp_path, [minimal_item(fixture=fixture)])

        with pytest.raises(CaseLoadError, match="fixture"):
            parse_case_file(path)

    @pytest.mark.parametrize("content", [3, None, ["a"], {"a": "b"}])
    def test_fixture_file_content_must_be_a_string(self, tmp_path: Path, content: object) -> None:
        path = write_case_file(tmp_path, [minimal_item(fixture={"files": {"a.txt": content}})])

        with pytest.raises(CaseLoadError, match="must hold a string"):
            parse_case_file(path)

    def test_fixture_files_become_workspace_files(self, tmp_path: Path) -> None:
        item = minimal_item(fixture={"files": {"src/a.py": "print(1)\n", "b.txt": ""}})
        path = write_case_file(tmp_path, [item])

        (case,) = parse_case_file(path)

        assert {file.relative_path: file.content for file in case.files} == {
            "src/a.py": b"print(1)\n",
            "b.txt": b"",
        }

    def test_input_files_resolve_against_the_directory_holding_evals(self, tmp_path: Path) -> None:
        skill = tmp_path / "skill-a"
        (skill / "inputs").mkdir(parents=True)
        (skill / "inputs" / "data.bin").write_bytes(b"\x00\x01payload")
        path = write_case_file(tmp_path, [minimal_item(files=["inputs/data.bin"])], skill="skill-a")

        (case,) = parse_case_file(path)

        assert [(file.relative_path, file.content) for file in case.files] == [
            ("inputs/data.bin", b"\x00\x01payload")
        ]

    def test_missing_input_file_is_a_load_error_naming_it(self, tmp_path: Path) -> None:
        path = write_case_file(tmp_path, [minimal_item(files=["inputs/gone.txt"])])

        with pytest.raises(CaseLoadError, match=r"cannot read input file .*gone\.txt"):
            parse_case_file(path)

    def test_input_file_that_is_a_directory_is_a_load_error(self, tmp_path: Path) -> None:
        (tmp_path / "demo" / "inputs").mkdir(parents=True)
        path = write_case_file(tmp_path, [minimal_item(files=["inputs"])])

        with pytest.raises(CaseLoadError, match="cannot read input file"):
            parse_case_file(path)

    @pytest.mark.parametrize("files", ["a.txt", {"a": "b"}, 3])
    def test_files_that_are_not_an_array_are_rejected(self, tmp_path: Path, files: object) -> None:
        path = write_case_file(tmp_path, [minimal_item(files=files)])

        with pytest.raises(CaseLoadError, match="'files' must be an array"):
            parse_case_file(path)

    def test_files_and_fixture_are_merged_in_that_order(self, tmp_path: Path) -> None:
        (tmp_path / "demo" / "in").mkdir(parents=True)
        (tmp_path / "demo" / "in" / "one.txt").write_text("1", encoding="utf-8")
        item = minimal_item(files=["in/one.txt"], fixture={"files": {"two.txt": "2"}})
        path = write_case_file(tmp_path, [item])

        (case,) = parse_case_file(path)

        assert [file.relative_path for file in case.files] == ["in/one.txt", "two.txt"]


class TestParseTranscript:
    def test_tool_use_blocks_become_tool_calls_with_sorted_input(self) -> None:
        stream = "\n".join(
            [
                assistant_line(tool_use("Edit", path="a.py", content="é")),
                assistant_line(tool_use("Bash", command="ls"), tool_use("Read", file="x")),
                result_line(is_error=False, result="done", subtype="success"),
            ]
        )

        transcript = parse_transcript(stream)

        assert [call.name for call in transcript.tool_calls] == ["Edit", "Bash", "Read"]
        assert transcript.tool_calls[0].input_json == '{"content": "é", "path": "a.py"}'
        assert not any(call.in_subagent for call in transcript.tool_calls)

    def test_parent_tool_use_id_marks_subagent_calls(self) -> None:
        stream = "\n".join(
            [
                assistant_line(tool_use("Task", prompt="p")),
                assistant_line(tool_use("Edit", path="a"), parent="toolu_1"),
                assistant_line(tool_use("Bash", command="ls"), parent=None),
                result_line(is_error=False, result="ok", subtype="success"),
            ]
        )

        transcript = parse_transcript(stream)

        assert [(call.name, call.in_subagent) for call in transcript.tool_calls] == [
            ("Task", False),
            ("Edit", True),
            ("Bash", False),
        ]

    def test_non_json_and_blank_lines_are_skipped(self) -> None:
        stream = "\n".join(
            [
                "warning: not json at all",
                "",
                "   ",
                "{truncated",
                "[1, 2]",
                "42",
                "null",
                assistant_line(tool_use("Read", file="x")),
                "Traceback (most recent call last):",
                result_line(is_error=False, result="fine", subtype="success"),
            ]
        )

        transcript = parse_transcript(stream)

        assert [call.name for call in transcript.tool_calls] == ["Read"]
        assert transcript.final_reply == "fine"
        assert transcript.is_error is False

    def test_missing_result_event_is_an_error_with_the_last_top_level_text(self) -> None:
        stream = "\n".join(
            [
                assistant_line(text_block("first thought")),
                assistant_line(text_block("last top-level words")),
                assistant_line(text_block("subagent chatter"), parent="toolu_9"),
            ]
        )

        transcript = parse_transcript(stream)

        assert transcript.is_error is True
        assert transcript.subtype == "no-result-event"
        assert transcript.final_reply == "last top-level words"
        assert transcript.cost_usd is None

    def test_empty_stream_is_an_error_with_an_empty_reply(self) -> None:
        transcript = parse_transcript("")

        assert (transcript.is_error, transcript.subtype) == (True, "no-result-event")
        assert transcript.final_reply == ""
        assert transcript.tool_calls == ()

    def test_result_event_supplies_reply_subtype_and_cost(self) -> None:
        stream = result_line(
            is_error=False, result="the reply", subtype="success", total_cost_usd=0.0421
        )

        transcript = parse_transcript(stream)

        assert transcript.final_reply == "the reply"
        assert transcript.is_error is False
        assert transcript.subtype == "success"
        assert transcript.cost_usd == pytest.approx(0.0421)

    def test_result_text_wins_over_streamed_text(self) -> None:
        stream = "\n".join(
            [
                assistant_line(text_block("streamed")),
                result_line(is_error=False, result="from result", subtype="success"),
            ]
        )

        assert parse_transcript(stream).final_reply == "from result"

    def test_result_without_text_falls_back_to_the_last_top_level_text(self) -> None:
        stream = "\n".join(
            [
                assistant_line(text_block("streamed")),
                result_line(is_error=False, result=None, subtype="success"),
            ]
        )

        assert parse_transcript(stream).final_reply == "streamed"

    @pytest.mark.parametrize("cost", [True, False])
    def test_boolean_cost_is_ignored(self, cost: object) -> None:
        stream = result_line(is_error=False, result="ok", subtype="success", total_cost_usd=cost)

        assert parse_transcript(stream).cost_usd is None

    @pytest.mark.parametrize(("cost", "expected"), [(3, 3.0), (0, 0.0), (0.5, 0.5)])
    def test_numeric_cost_is_read_as_float(self, cost: object, expected: float) -> None:
        stream = result_line(is_error=False, result="ok", subtype="success", total_cost_usd=cost)

        parsed = parse_transcript(stream).cost_usd

        assert parsed == expected
        assert isinstance(parsed, float)

    @pytest.mark.parametrize("cost", ["0.5", None, [1], {"a": 1}])
    def test_non_numeric_cost_is_ignored(self, cost: object) -> None:
        stream = result_line(is_error=False, result="ok", subtype="success", total_cost_usd=cost)

        assert parse_transcript(stream).cost_usd is None

    @pytest.mark.parametrize(
        "fields", [{"is_error": True}, {}, {"is_error": "false"}, {"is_error": 0}]
    )
    def test_anything_but_an_explicit_false_is_an_error(self, fields: dict[str, object]) -> None:
        stream = result_line(result="x", subtype="success", **fields)

        assert parse_transcript(stream).is_error is True

    def test_missing_subtype_is_unknown(self) -> None:
        assert parse_transcript(result_line(is_error=False, result="x")).subtype == "unknown"

    def test_unusual_message_shapes_do_not_crash(self) -> None:
        stream = "\n".join(
            [
                json.dumps({"type": "assistant", "message": {"content": "just a string"}}),
                json.dumps({"type": "assistant", "message": "text"}),
                json.dumps({"type": "assistant"}),
                json.dumps(
                    {
                        "type": "assistant",
                        "message": {"content": [{"type": "tool_use"}, 3, {"type": "text"}]},
                    }
                ),
                result_line(is_error=False, result="ok", subtype="success"),
            ]
        )

        transcript = parse_transcript(stream)

        assert transcript.tool_calls == ()
        assert transcript.final_reply == "ok"


class TestParseResultEnvelope:
    def test_valid_envelope(self) -> None:
        envelope = parse_result_envelope(
            json.dumps({"type": "result", "result": "answer", "is_error": False})
        )

        assert (envelope.text, envelope.is_error) == ("answer", False)

    def test_error_envelope(self) -> None:
        envelope = parse_result_envelope(
            json.dumps({"type": "result", "result": "boom", "is_error": True})
        )

        assert (envelope.text, envelope.is_error) == ("boom", True)

    @pytest.mark.parametrize(
        "stdout",
        [
            "plain text",
            "",
            json.dumps({"type": "result", "result": "x"}),
            json.dumps({"type": "other", "result": "x", "is_error": False}),
            json.dumps({"type": "result", "result": 3, "is_error": False}),
            json.dumps({"type": "result", "result": "x", "is_error": "no"}),
            "[]",
        ],
    )
    def test_anything_else_is_an_error_carrying_the_raw_output(self, stdout: str) -> None:
        envelope = parse_result_envelope(stdout)

        assert (envelope.text, envelope.is_error) == (stdout, True)


class TestParseJudgeAnswer:
    def test_valid_answer_pairs_each_verdict_with_its_expectation(self) -> None:
        answer = verdicts_json(verdict(1, passed=True, evidence="a"), verdict(2, passed=False))

        parsed = parse_judge_answer(answer, EXPECTATIONS)

        assert [(v.expectation, v.passed) for v in parsed] == [
            ("first holds", True),
            ("second holds", False),
        ]
        assert parsed[0].evidence == "a"

    @pytest.mark.parametrize("fence", ["```json\n{body}\n```", "```\n{body}\n```"])
    def test_fenced_answer_parses(self, fence: str) -> None:
        body = verdicts_json(verdict(1), verdict(2))

        parsed = parse_judge_answer(fence.format(body=body), EXPECTATIONS)

        assert len(parsed) == 2

    def test_surrounding_whitespace_is_ignored(self) -> None:
        body = verdicts_json(verdict(1), verdict(2))

        assert len(parse_judge_answer(f"\n\n  {body}  \n", EXPECTATIONS)) == 2

    @pytest.mark.parametrize("count", [0, 1, 3])
    def test_wrong_verdict_count_is_rejected(self, count: int) -> None:
        answer = verdicts_json(*[verdict(number) for number in range(1, count + 1)])

        with pytest.raises(JudgeAnswerError, match="expected 2 verdicts"):
            parse_judge_answer(answer, EXPECTATIONS)

    @pytest.mark.parametrize("first_index", [0, 2, 3, -1, 1.5, "1", None])
    def test_wrong_index_is_rejected(self, first_index: object) -> None:
        answer = verdicts_json({"index": first_index, "passed": True, "evidence": "e"}, verdict(2))

        with pytest.raises(JudgeAnswerError, match="verdict 1"):
            parse_judge_answer(answer, EXPECTATIONS)

    def test_swapped_order_is_rejected(self) -> None:
        with pytest.raises(JudgeAnswerError):
            parse_judge_answer(verdicts_json(verdict(2), verdict(1)), EXPECTATIONS)

    @pytest.mark.parametrize("passed", ["true", "yes", 1, 0, None, [True]])
    def test_non_boolean_passed_is_rejected(self, passed: object) -> None:
        answer = verdicts_json({"index": 1, "passed": passed, "evidence": "e"}, verdict(2))

        with pytest.raises(JudgeAnswerError, match="verdict 1"):
            parse_judge_answer(answer, EXPECTATIONS)

    @pytest.mark.parametrize("evidence", [None, 3, ["x"]])
    def test_non_string_evidence_is_rejected(self, evidence: object) -> None:
        answer = verdicts_json(verdict(1), {"index": 2, "passed": True, "evidence": evidence})

        with pytest.raises(JudgeAnswerError, match="verdict 2"):
            parse_judge_answer(answer, EXPECTATIONS)

    def test_boolean_index_is_not_accepted_as_a_number(self) -> None:
        answer = verdicts_json({"index": True, "passed": True, "evidence": "e"}, verdict(2))

        with pytest.raises(JudgeAnswerError):
            parse_judge_answer(answer, EXPECTATIONS)

    @pytest.mark.parametrize(
        "text",
        [
            "I think both pass.",
            "",
            "[]",
            '{"results": []}',
            '{"verdicts": {}}',
            "```json\nnot json\n```",
            '```json\n{"verdicts": []}',
        ],
    )
    def test_answer_that_is_not_the_expected_object_is_rejected(self, text: str) -> None:
        with pytest.raises(JudgeAnswerError):
            parse_judge_answer(text, EXPECTATIONS)

    def test_no_expectations_accept_an_empty_verdict_list(self) -> None:
        assert parse_judge_answer(verdicts_json(), ()) == ()


class TestParseReportSummaries:
    def report(self, *cases: dict[str, object]) -> str:
        return json.dumps({"cases": list(cases)})

    def test_valid_report_is_keyed_by_case(self) -> None:
        text = self.report(
            {"key": "a/1", "passed": 2, "total": 3}, {"key": "b/1", "passed": 0, "total": 3}
        )

        summaries = parse_report_summaries(text, "r.json")

        assert set(summaries) == {"a/1", "b/1"}
        assert (summaries["a/1"].passed, summaries["a/1"].total) == (2, 3)

    def test_passed_above_total_is_rejected(self) -> None:
        with pytest.raises(ReportError, match=r"r\.json"):
            parse_report_summaries(self.report({"key": "a/1", "passed": 4, "total": 3}), "r.json")

    def test_negative_passed_is_rejected(self) -> None:
        with pytest.raises(ReportError):
            parse_report_summaries(self.report({"key": "a/1", "passed": -1, "total": 3}), "r")

    @pytest.mark.parametrize(("passed", "total"), [(True, 2), (1, True), (False, 0), (True, True)])
    def test_boolean_counts_are_rejected(self, passed: object, total: object) -> None:
        with pytest.raises(ReportError):
            parse_report_summaries(
                self.report({"key": "a/1", "passed": passed, "total": total}), "r"
            )

    @pytest.mark.parametrize("passed", [1.0, "1", None])
    def test_non_integer_counts_are_rejected(self, passed: object) -> None:
        with pytest.raises(ReportError):
            parse_report_summaries(self.report({"key": "a/1", "passed": passed, "total": 3}), "r")

    def test_duplicate_keys_are_rejected(self) -> None:
        text = self.report(
            {"key": "a/1", "passed": 1, "total": 3}, {"key": "a/1", "passed": 2, "total": 3}
        )

        with pytest.raises(ReportError, match=r"duplicate case a/1"):
            parse_report_summaries(text, "r.json")

    @pytest.mark.parametrize(
        "text",
        ["not json", "[]", "{}", '{"cases": {}}', '{"cases": [3]}', '{"cases": [{"key": "a"}]}'],
    )
    def test_malformed_report_is_rejected(self, text: str) -> None:
        with pytest.raises(ReportError, match=r"r\.json"):
            parse_report_summaries(text, "r.json")


class TestParseDeploySettings:
    BASE: ClassVar[dict[str, object]] = {
        "devbox_ai_managed_dirs": ["agents", "commands", "skills"],
        "devbox_claude_managed_dirs": ["bin", "schemas"],
    }

    def settings(self, **variables: object) -> DeploySettings:
        return parse_deploy_settings({**self.BASE, **variables}, "ref (profile x)")

    def test_managed_directories_are_read(self) -> None:
        parsed = self.settings()

        assert parsed.ai_managed_dirs == ("agents", "commands", "skills")
        assert parsed.claude_managed_dirs == ("bin", "schemas")

    @pytest.mark.parametrize("name", ["devbox_ai_managed_dirs", "devbox_claude_managed_dirs"])
    def test_missing_managed_directories_are_a_setup_error(self, name: str) -> None:
        variables = {key: value for key, value in self.BASE.items() if key != name}

        with pytest.raises(SetupError, match=name):
            parse_deploy_settings(variables, "ref")

    @pytest.mark.parametrize("lean", ["true", 1, 0, None, "yes", [True]])
    def test_non_boolean_lean_flag_is_rejected(self, lean: object) -> None:
        with pytest.raises(SetupError, match="devbox_ai_lean"):
            self.settings(devbox_ai_lean=lean)

    def test_lean_flag_defaults_to_off_for_an_older_ref(self) -> None:
        assert self.settings().ai_lean is False

    @pytest.mark.parametrize("name", ["devbox_ai_lean_exclude", "devbox_ai_profile_exclude"])
    @pytest.mark.parametrize(
        "value",
        [
            {"skills": ["ok", 3]},
            {"skills": "abc"},
            {"skills": None},
            {"skills": [["x"]]},
            {1: ["a"]},
        ],
        ids=["int-entry", "string-not-list", "none", "nested-list", "non-string-key"],
    )
    def test_non_string_entries_are_rejected(self, name: str, value: object) -> None:
        with pytest.raises(SetupError, match=name):
            self.settings(**{name: value})

    @pytest.mark.parametrize("name", ["devbox_ai_lean_exclude", "devbox_ai_profile_exclude"])
    @pytest.mark.parametrize("value", [["skills"], "skills", 3, None])
    def test_non_mapping_exclusions_are_rejected(self, name: str, value: object) -> None:
        with pytest.raises(SetupError, match=name):
            self.settings(**{name: value})

    def test_without_profile_exclusions_nothing_is_excluded_for_any_directory(self) -> None:
        parsed = self.settings(devbox_ai_lean=True)

        assert parsed.profile_exclude == {}
        assert parsed.excluded("skills") == frozenset()
        assert parsed.excluded("agents") == frozenset()

    @pytest.mark.parametrize("lean", [True, False])
    def test_profile_exclusion_applies_whatever_the_lean_flag_says(self, *, lean: bool) -> None:
        parsed = self.settings(
            devbox_ai_lean=lean, devbox_ai_profile_exclude={"skills": ["schema-first-x"]}
        )

        assert parsed.excluded("skills") == {"schema-first-x"}
        assert parsed.excluded("agents") == frozenset()

    def test_lean_names_are_not_excluded_while_lean_is_off(self) -> None:
        parsed = self.settings(
            devbox_ai_lean=False,
            devbox_ai_lean_exclude={"skills": ["lean-skill"], "agents": ["lean_agent"]},
        )

        assert parsed.lean_exclude["skills"] == {"lean-skill"}
        assert parsed.excluded("skills") == frozenset()
        assert parsed.excluded("agents") == frozenset()

    def test_lean_names_are_excluded_when_lean_is_on(self) -> None:
        parsed = self.settings(
            devbox_ai_lean=True, devbox_ai_lean_exclude={"skills": ["lean-skill"]}
        )

        assert parsed.excluded("skills") == {"lean-skill"}

    def test_lean_and_profile_exclusions_are_united(self) -> None:
        parsed = self.settings(
            devbox_ai_lean=True,
            devbox_ai_lean_exclude={"skills": ["lean-skill", "shared"], "agents": ["lean_agent"]},
            devbox_ai_profile_exclude={"skills": ["profile-skill", "shared"], "agents": []},
        )

        assert parsed.excluded("skills") == {"lean-skill", "profile-skill", "shared"}
        assert parsed.excluded("agents") == {"lean_agent"}
        assert parsed.excluded("commands") == frozenset()
