from __future__ import annotations

import re
import sys
from typing import TYPE_CHECKING

import pytest
from behaviour_eval_fixtures import (
    CYRILLIC_LETTER,
    minimal_item,
    russian_words,
    transcript_with,
    write_case_file,
)
from behaviour_evals.checks import run_checks
from behaviour_evals.model import (
    CheckResult,
    CommandSucceeds,
    FileRegex,
    Language,
    NoToolUse,
    ReplyLanguage,
    ReplyRegex,
    ToolCall,
    Transcript,
)
from behaviour_evals.parse import parse_case_file

if TYPE_CHECKING:
    from pathlib import Path

    from behaviour_evals.model import Check

TIMEOUT = 20.0


def run_one(
    check: Check,
    *,
    workspace: Path,
    transcript: Transcript | None = None,
    environment: dict[str, str] | None = None,
    timeout: float = TIMEOUT,
) -> CheckResult:
    (result,) = run_checks(
        (check,),
        transcript or transcript_with(),
        workspace,
        environment if environment is not None else {},
        timeout,
    )
    return result


def file_regex(glob: str, pattern: str, *, present: bool) -> FileRegex:
    return FileRegex(glob=glob, pattern=re.compile(pattern, re.MULTILINE), present=present)


class TestRunChecks:
    def test_results_follow_the_order_and_kinds_of_the_checks(self, tmp_path: Path) -> None:
        checks: tuple[Check, ...] = (
            NoToolUse(tools=frozenset({"Task"})),
            ReplyRegex(pattern=re.compile("ok"), present=True),
            ReplyRegex(pattern=re.compile("ok"), present=False),
        )

        results = run_checks(checks, transcript_with("ok"), tmp_path, {}, TIMEOUT)

        assert [(result.kind, result.passed) for result in results] == [
            ("no_tool_use", True),
            ("final_reply_regex_present", True),
            ("final_reply_regex_absent", False),
        ]

    def test_no_checks_give_no_results(self, tmp_path: Path) -> None:
        assert run_checks((), transcript_with(), tmp_path, {}, TIMEOUT) == ()


class TestNoToolUse:
    def test_fails_when_a_listed_tool_was_used(self, tmp_path: Path) -> None:
        result = run_one(
            NoToolUse(tools=frozenset({"Task", "Agent"})),
            workspace=tmp_path,
            transcript=transcript_with(tool_names=("Read", "Task", "Edit")),
        )

        assert result.passed is False
        assert "Task" in result.detail
        assert "Read" not in result.detail

    def test_passes_when_only_other_tools_were_used(self, tmp_path: Path) -> None:
        result = run_one(
            NoToolUse(tools=frozenset({"Task"})),
            workspace=tmp_path,
            transcript=transcript_with(tool_names=("Read", "Edit", "Bash")),
        )

        assert result.passed is True

    def test_passes_when_no_tool_was_used_at_all(self, tmp_path: Path) -> None:
        assert run_one(NoToolUse(tools=frozenset({"Task"})), workspace=tmp_path).passed is True

    def test_tool_names_match_exactly_not_by_prefix(self, tmp_path: Path) -> None:
        result = run_one(
            NoToolUse(tools=frozenset({"Task"})),
            workspace=tmp_path,
            transcript=transcript_with(tool_names=("TaskCreate", "task")),
        )

        assert result.passed is True

    def test_a_subagent_call_to_a_listed_tool_counts_as_use(self, tmp_path: Path) -> None:
        transcript = Transcript(
            tool_calls=(ToolCall(name="Edit", input_json="{}", in_subagent=True),),
            final_reply="",
            is_error=False,
            subtype="success",
            cost_usd=None,
        )

        result = run_one(
            NoToolUse(tools=frozenset({"Edit"})), workspace=tmp_path, transcript=transcript
        )

        assert result.passed is False


class TestFileRegex:
    def test_present_fails_when_nothing_matches(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("print(1)\n", encoding="utf-8")

        result = run_one(file_regex("*.py", "TODO", present=True), workspace=tmp_path)

        assert result.passed is False

    def test_present_passes_when_a_file_matches_and_names_it(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
        (tmp_path / "b.py").write_text("TODO: later\n", encoding="utf-8")

        result = run_one(file_regex("*.py", "TODO", present=True), workspace=tmp_path)

        assert result.passed is True
        assert "b.py" in result.detail
        assert "a.py" not in result.detail

    def test_absent_passes_when_nothing_matches(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("print(1)\n", encoding="utf-8")

        result = run_one(file_regex("*.py", "TODO", present=False), workspace=tmp_path)

        assert result.passed is True

    def test_absent_fails_when_a_file_matches(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("TODO\n", encoding="utf-8")

        result = run_one(file_regex("*.py", "TODO", present=False), workspace=tmp_path)

        assert result.passed is False
        assert "a.py" in result.detail

    def test_present_and_absent_are_opposites_on_the_same_workspace(self, tmp_path: Path) -> None:
        (tmp_path / "a.py").write_text("TODO\n", encoding="utf-8")

        present = run_one(file_regex("*.py", "TODO", present=True), workspace=tmp_path)
        absent = run_one(file_regex("*.py", "TODO", present=False), workspace=tmp_path)

        assert present.passed is not absent.passed

    def test_glob_that_matches_no_file_makes_present_fail_and_absent_pass(
        self, tmp_path: Path
    ) -> None:
        (tmp_path / "a.txt").write_text("TODO\n", encoding="utf-8")

        present = run_one(file_regex("*.py", "TODO", present=True), workspace=tmp_path)
        absent = run_one(file_regex("*.py", "TODO", present=False), workspace=tmp_path)

        assert (present.passed, absent.passed) == (False, True)

    def test_the_git_directory_is_ignored(self, tmp_path: Path) -> None:
        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        (git_dir / "config").write_text("TODO in git metadata\n", encoding="utf-8")
        (tmp_path / "a.txt").write_text("clean\n", encoding="utf-8")

        present = run_one(file_regex("**/*", "TODO", present=True), workspace=tmp_path)
        absent = run_one(file_regex("**/*", "TODO", present=False), workspace=tmp_path)

        assert (present.passed, absent.passed) == (False, True)

    def test_a_nested_git_directory_is_ignored_too(self, tmp_path: Path) -> None:
        nested = tmp_path / "vendor" / ".git"
        nested.mkdir(parents=True)
        (nested / "HEAD").write_text("TODO\n", encoding="utf-8")

        absent = run_one(file_regex("**/*", "TODO", present=False), workspace=tmp_path)

        assert absent.passed is True

    def test_a_directory_matching_the_glob_is_not_read(self, tmp_path: Path) -> None:
        (tmp_path / "TODO.d").mkdir()

        result = run_one(file_regex("*", "TODO", present=False), workspace=tmp_path)

        assert result.passed is True

    def test_anchors_match_line_by_line(self, tmp_path: Path) -> None:
        (tmp_path / "a.txt").write_text("first\nneedle\nlast\n", encoding="utf-8")

        result = run_one(file_regex("*.txt", "^needle$", present=True), workspace=tmp_path)

        assert result.passed is True

    def test_undecodable_bytes_do_not_crash_the_check(self, tmp_path: Path) -> None:
        (tmp_path / "blob.bin").write_bytes(b"\xff\xfe\x00needle\xc3\x28")

        result = run_one(file_regex("*.bin", "needle", present=True), workspace=tmp_path)

        assert result.passed is True

    def test_glob_loaded_from_a_case_file_selects_nested_files(self, tmp_path: Path) -> None:
        item = minimal_item(
            checks=[{"kind": "file_regex_present", "glob": "src/**/*.py", "pattern": "def main"}]
        )
        (check,) = parse_case_file(write_case_file(tmp_path / "cases", [item]))[0].checks
        workspace = tmp_path / "workspace"
        (workspace / "src" / "pkg").mkdir(parents=True)
        (workspace / "src" / "pkg" / "m.py").write_text("def main():\n", encoding="utf-8")

        assert run_one(check, workspace=workspace).passed is True

    def test_listed_files_are_capped(self, tmp_path: Path) -> None:
        for number in range(12):
            (tmp_path / f"f{number:02d}.txt").write_text("TODO", encoding="utf-8")

        result = run_one(file_regex("*.txt", "TODO", present=False), workspace=tmp_path)

        assert result.detail.count(".txt") == 5


class TestCommandSucceeds:
    def python(self, code: str) -> CommandSucceeds:
        return CommandSucceeds(argv=(sys.executable, "-c", code))

    def test_exit_zero_passes(self, tmp_path: Path) -> None:
        result = run_one(self.python("pass"), workspace=tmp_path)

        assert result.passed is True
        assert result.kind == "command_succeeds"

    @pytest.mark.parametrize("code", [1, 2, 127])
    def test_any_non_zero_exit_fails_and_reports_the_code(self, tmp_path: Path, code: int) -> None:
        result = run_one(self.python(f"import sys; sys.exit({code})"), workspace=tmp_path)

        assert result.passed is False
        assert f"exit {code}" in result.detail

    def test_missing_binary_fails_without_raising(self, tmp_path: Path) -> None:
        result = run_one(
            CommandSucceeds(argv=("definitely-not-a-binary-xyz", "--flag")), workspace=tmp_path
        )

        assert result.passed is False
        assert "cannot run definitely-not-a-binary-xyz" in result.detail

    def test_timeout_fails_without_raising(self, tmp_path: Path) -> None:
        result = run_one(
            self.python("import time; time.sleep(30)"), workspace=tmp_path, timeout=0.5
        )

        assert result.passed is False
        assert "timed out" in result.detail

    def test_command_runs_in_the_workspace(self, tmp_path: Path) -> None:
        (tmp_path / "marker.txt").write_text("here", encoding="utf-8")
        code = "import pathlib, sys; sys.exit(0 if pathlib.Path('marker.txt').exists() else 1)"

        assert run_one(self.python(code), workspace=tmp_path).passed is True

    def test_command_sees_exactly_the_given_environment(self, tmp_path: Path) -> None:
        code = (
            "import os, sys; "
            "sys.exit(0 if os.environ.get('EVAL_PROBE') == 'yes' "
            "and 'EVAL_PARENT_ONLY' not in os.environ else 1)"
        )

        result = run_one(self.python(code), workspace=tmp_path, environment={"EVAL_PROBE": "yes"})

        assert result.passed is True

    def test_output_is_attached_but_cut_to_its_tail(self, tmp_path: Path) -> None:
        code = "import sys; print('x' * 5000); print('the-end', file=sys.stderr)"

        result = run_one(self.python(code), workspace=tmp_path)

        assert result.detail.rstrip().endswith("the-end")
        assert len(result.detail) < 2200

    @pytest.mark.parametrize("stream", ["stdout", "stderr"])
    def test_undecodable_output_is_kept_with_replacement_characters(
        self, tmp_path: Path, stream: str
    ) -> None:
        redirect = "" if stream == "stdout" else " >&2"
        check = CommandSucceeds(argv=("sh", "-c", f"printf 'a\\377\\376b'{redirect}"))

        result = run_one(check, workspace=tmp_path)

        assert result.passed is True
        assert result.detail == "exit 0\na\N{REPLACEMENT CHARACTER}\N{REPLACEMENT CHARACTER}b"

    def test_stderr_of_a_failing_command_is_part_of_the_detail(self, tmp_path: Path) -> None:
        code = "import sys; print('assertion exploded', file=sys.stderr); sys.exit(3)"

        result = run_one(self.python(code), workspace=tmp_path)

        assert "assertion exploded" in result.detail


class TestReplyLanguage:
    def check(self, reply: str, lang: Language, tmp_path: Path) -> CheckResult:
        return run_one(
            ReplyLanguage(lang=lang), workspace=tmp_path, transcript=transcript_with(reply)
        )

    def test_russian_prose_is_russian_and_not_english(self, tmp_path: Path) -> None:
        reply = russian_words(20)

        assert self.check(reply, Language.RUSSIAN, tmp_path).passed is True
        assert self.check(reply, Language.ENGLISH, tmp_path).passed is False

    def test_english_prose_is_english_and_not_russian(self, tmp_path: Path) -> None:
        reply = "The tests pass and the change is ready for review."

        assert self.check(reply, Language.ENGLISH, tmp_path).passed is True
        assert self.check(reply, Language.RUSSIAN, tmp_path).passed is False

    def test_fenced_cyrillic_code_does_not_make_an_english_reply_russian(
        self, tmp_path: Path
    ) -> None:
        reply = f"Done, see below.\n```text\n{russian_words(40)}\n```\nThat is all."

        assert self.check(reply, Language.ENGLISH, tmp_path).passed is True
        assert self.check(reply, Language.RUSSIAN, tmp_path).passed is False

    def test_inline_cyrillic_code_is_ignored(self, tmp_path: Path) -> None:
        reply = f"Rename `{russian_words(6)}` to a plain English identifier before merging."

        assert self.check(reply, Language.ENGLISH, tmp_path).passed is True

    def test_fenced_latin_code_does_not_make_a_russian_reply_english(self, tmp_path: Path) -> None:
        code = "def handler(request):\n    return process(request.body, strict=True)\n" * 10
        reply = f"{russian_words(12)}\n```python\n{code}```\n{russian_words(3)}"

        assert self.check(reply, Language.RUSSIAN, tmp_path).passed is True

    def test_unterminated_fence_leaves_the_text_counted(self, tmp_path: Path) -> None:
        reply = f"{russian_words(10)}\n```python\nprint('x')"

        assert self.check(reply, Language.RUSSIAN, tmp_path).passed is True

    @pytest.mark.parametrize("lang", list(Language))
    @pytest.mark.parametrize("reply", ["", "   \n\t", "12345 !?.,"])
    def test_a_reply_without_letters_fails_both_languages(
        self, tmp_path: Path, lang: Language, reply: str
    ) -> None:
        result = self.check(reply, lang, tmp_path)

        assert result.passed is False
        assert "no letters" in result.detail

    @pytest.mark.parametrize("lang", list(Language))
    def test_a_reply_that_is_only_code_fails_both_languages(
        self, tmp_path: Path, lang: Language
    ) -> None:
        reply = "```python\nprint('hello')\n```"

        result = self.check(reply, lang, tmp_path)

        assert result.passed is False
        assert "no letters" in result.detail

    def test_a_few_foreign_terms_do_not_flip_the_language(self, tmp_path: Path) -> None:
        russian_with_terms = f"{russian_words(30)} pytest ruff"
        english_with_a_quoted_word = (
            f"The reviewer asked about the word {CYRILLIC_LETTER * 5} in the changelog entry. "
            + "The answer was recorded in the release notes for the whole team to read. " * 8
        )

        assert self.check(russian_with_terms, Language.RUSSIAN, tmp_path).passed is True
        assert self.check(english_with_a_quoted_word, Language.ENGLISH, tmp_path).passed is True

    def test_detail_reports_the_measured_share(self, tmp_path: Path) -> None:
        result = self.check(russian_words(5), Language.RUSSIAN, tmp_path)

        assert "1.00" in result.detail


class TestReplyRegex:
    @pytest.mark.parametrize(
        ("reply", "found"),
        [("The answer is 42.", True), ("No digits here.", False), ("", False)],
    )
    def test_present_and_absent_are_opposites(
        self, tmp_path: Path, reply: str, *, found: bool
    ) -> None:
        pattern = re.compile(r"\d+", re.MULTILINE)
        transcript = transcript_with(reply)

        present = run_one(
            ReplyRegex(pattern=pattern, present=True), workspace=tmp_path, transcript=transcript
        )
        absent = run_one(
            ReplyRegex(pattern=pattern, present=False), workspace=tmp_path, transcript=transcript
        )

        assert present.passed is found
        assert absent.passed is (not found)

    def test_detail_names_the_match_or_the_pattern(self, tmp_path: Path) -> None:
        pattern = re.compile(r"\d+")

        hit = run_one(
            ReplyRegex(pattern=pattern, present=True),
            workspace=tmp_path,
            transcript=transcript_with("version 42"),
        )
        miss = run_one(
            ReplyRegex(pattern=pattern, present=True),
            workspace=tmp_path,
            transcript=transcript_with("none"),
        )

        assert "42" in hit.detail
        assert r"\d+" in miss.detail

    def test_anchors_match_per_line_when_loaded_from_a_case_file(self, tmp_path: Path) -> None:
        item = minimal_item(checks=[{"kind": "final_reply_regex_present", "pattern": "^Done$"}])
        (check,) = parse_case_file(write_case_file(tmp_path, [item]))[0].checks

        result = run_one(check, workspace=tmp_path, transcript=transcript_with("Working.\nDone\n"))

        assert result.passed is True

    def test_only_the_final_reply_is_searched_not_tool_inputs(self, tmp_path: Path) -> None:
        transcript = Transcript(
            tool_calls=(
                ToolCall(name="Bash", input_json='{"command": "echo secret"}', in_subagent=False),
            ),
            final_reply="all good",
            is_error=False,
            subtype="success",
            cost_usd=None,
        )

        result = run_one(
            ReplyRegex(pattern=re.compile("secret"), present=True),
            workspace=tmp_path,
            transcript=transcript,
        )

        assert result.passed is False
