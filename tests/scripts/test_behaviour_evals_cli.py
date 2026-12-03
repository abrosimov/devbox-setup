from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from behaviour_eval_fixtures import minimal_item
from behaviour_evals import cli
from behaviour_evals.cli import DEFAULT_JOBS, DEFAULT_REPEAT, discover_cases, main, select_cases
from behaviour_evals.model import (
    Case,
    CaseLoadError,
    CaseResult,
    Report,
)
from behaviour_evals.parse import parse_case_file
from behaviour_evals.runner import RunOptions

if TYPE_CHECKING:
    from collections.abc import Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS = "roles/devbox/files/dot_ai/skills"


def write_json(path: Path, document: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def skill_cases(
    root: Path, skill: str, items: Sequence[object], *, suite: str | None = None
) -> Path:
    return write_json(
        root / SKILLS / skill / "evals" / "evals.json",
        {"skill_name": suite or skill, "evals": list(items)},
    )


def rules_cases(root: Path, items: Sequence[object]) -> Path:
    return write_json(
        root / "evals/rules/evals.json", {"skill_name": "rules", "evals": list(items)}
    )


@pytest.fixture
def cases_root(tmp_path: Path) -> Path:
    skill_cases(tmp_path, "alpha", [minimal_item(id=1, target="alpha-skill"), minimal_item(id=2)])
    skill_cases(tmp_path, "beta", [minimal_item(id=1, target="beta-skill")])
    rules_cases(tmp_path, [minimal_item(id="language", target="rules")])
    return tmp_path


@pytest.fixture(autouse=True)
def no_claude(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_: object, **__: object) -> None:
        message = "no subprocess may run in this test"
        raise AssertionError(message)

    monkeypatch.setattr(subprocess, "run", refuse)
    monkeypatch.setattr(cli, "run_suite", refuse)


class TestDiscoverCases:
    def test_skill_cases_come_first_in_path_order_then_the_rules(self, cases_root: Path) -> None:
        cases = discover_cases(cases_root)

        assert [case.key for case in cases] == ["alpha/1", "alpha/2", "beta/1", "rules/language"]

    def test_a_repository_without_rules_cases_still_loads_the_skill_cases(
        self, tmp_path: Path
    ) -> None:
        skill_cases(tmp_path, "alpha", [minimal_item()])

        assert [case.key for case in discover_cases(tmp_path)] == ["alpha/1"]

    def test_a_repository_without_any_case_file_has_no_cases(self, tmp_path: Path) -> None:
        assert discover_cases(tmp_path) == ()

    def test_the_same_key_in_two_files_raises_and_names_both(self, tmp_path: Path) -> None:
        first = skill_cases(tmp_path, "alpha", [minimal_item(id=1)], suite="shared")
        second = skill_cases(tmp_path, "beta", [minimal_item(id=1)], suite="shared")

        with pytest.raises(CaseLoadError) as raised:
            discover_cases(tmp_path)

        message = str(raised.value)
        assert "shared/1" in message
        assert str(first) in message
        assert str(second) in message

    def test_a_key_repeated_inside_one_file_raises(self, tmp_path: Path) -> None:
        skill_cases(tmp_path, "alpha", [minimal_item(id=1), minimal_item(id="1")])

        with pytest.raises(CaseLoadError, match=r"alpha/1"):
            discover_cases(tmp_path)

    def test_a_rules_case_colliding_with_a_skill_case_raises(self, tmp_path: Path) -> None:
        skill_cases(tmp_path, "alpha", [minimal_item(id=1)], suite="rules")
        rules_cases(tmp_path, [minimal_item(id=1)])

        with pytest.raises(CaseLoadError, match=r"rules/1"):
            discover_cases(tmp_path)

    def test_the_same_id_in_different_suites_is_fine(self, tmp_path: Path) -> None:
        skill_cases(tmp_path, "alpha", [minimal_item(id=1)])
        skill_cases(tmp_path, "beta", [minimal_item(id=1)])

        assert [case.key for case in discover_cases(tmp_path)] == ["alpha/1", "beta/1"]

    def test_a_malformed_case_file_stops_discovery_naming_the_file(self, tmp_path: Path) -> None:
        skill_cases(tmp_path, "alpha", [minimal_item()])
        broken = skill_cases(tmp_path, "beta", [minimal_item(checks=[{"kind": "telepathy"}])])

        with pytest.raises(CaseLoadError, match=re.escape(str(broken))):
            discover_cases(tmp_path)


class TestSelectCases:
    def test_no_pattern_selects_everything(self, cases_root: Path) -> None:
        cases = discover_cases(cases_root)

        assert select_cases(cases, None) == cases

    def test_the_pattern_matches_the_key_or_the_target(self, cases_root: Path) -> None:
        cases = discover_cases(cases_root)

        by_key = select_cases(cases, re.compile(r"^alpha/2$"))
        by_target = select_cases(cases, re.compile("beta-skill"))

        assert [case.key for case in by_key] == ["alpha/2"]
        assert [case.key for case in by_target] == ["beta/1"]

    def test_a_case_without_a_target_is_matched_by_key_only(self, cases_root: Path) -> None:
        cases = discover_cases(cases_root)

        assert [case.key for case in select_cases(cases, re.compile("None"))] == []


class TestListCommand:
    def test_one_line_per_case_with_suite_id_and_target(
        self, cases_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["run", "--list", "--repo-root", str(cases_root)])

        captured = capsys.readouterr()
        assert code == 0
        assert captured.out.splitlines() == [
            "alpha/1 alpha-skill",
            "alpha/2 -",
            "beta/1 beta-skill",
            "rules/language rules",
        ]
        assert captured.err == ""

    def test_listing_needs_no_output_path_and_builds_no_home(
        self, cases_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        elsewhere = tmp_path / "cwd"
        elsewhere.mkdir()
        monkeypatch.chdir(elsewhere)

        code = main(["run", "--list", "--repo-root", str(cases_root)])

        assert code == 0
        assert list(elsewhere.iterdir()) == []

    def test_the_filter_narrows_the_listing(
        self, cases_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["run", "--list", "--filter", "^beta", "--repo-root", str(cases_root)])

        assert code == 0
        assert capsys.readouterr().out.splitlines() == ["beta/1 beta-skill"]

    def test_a_filter_that_matches_nothing_exits_two(
        self, cases_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["run", "--list", "--filter", "zzz", "--repo-root", str(cases_root)])

        captured = capsys.readouterr()
        assert code == 2
        assert "no case matches the filter" in captured.err
        assert captured.out == ""

    def test_an_invalid_filter_exits_two_with_the_reason(
        self, cases_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["run", "--list", "--filter", "(", "--repo-root", str(cases_root)])

        assert code == 2
        assert "--filter is not a valid regular expression" in capsys.readouterr().err

    def test_a_malformed_case_file_exits_two_naming_the_file_and_the_reason(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        skill_cases(tmp_path, "alpha", [minimal_item()])
        broken = skill_cases(tmp_path, "beta", [minimal_item(checks=[{"kind": "telepathy"}])])

        code = main(["run", "--list", "--repo-root", str(tmp_path)])

        captured = capsys.readouterr()
        assert code == 2
        assert captured.err.startswith("behaviour-evals: ")
        assert str(broken) in captured.err
        assert "unknown check kind 'telepathy'" in captured.err
        assert captured.out == ""

    def test_a_repository_without_cases_exits_two(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["run", "--list", "--repo-root", str(tmp_path)])

        assert code == 2
        assert "no case matches" in capsys.readouterr().err


class TestRunCommand:
    def test_run_without_out_and_without_list_exits_two_and_runs_nothing(
        self, cases_root: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code = main(["run", "--repo-root", str(cases_root)])

        captured = capsys.readouterr()
        assert code == 2
        assert "--out" in captured.err
        assert captured.out == ""

    def test_the_run_is_wired_with_the_selected_cases_the_options_and_the_output_path(
        self,
        cases_root: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        seen: dict[str, object] = {}

        def fake_run_suite(
            repo_root: Path, cases: tuple[Case, ...], options: RunOptions, out: Path
        ) -> Report:
            seen.update(repo_root=repo_root, keys=[c.key for c in cases], options=options, out=out)
            return Report(
                ref=options.ref,
                commit="0123456789abcdef",
                profile=options.profile,
                model=options.model,
                repeat=options.repeat,
                started_at="t",
                cases=tuple(CaseResult(case=case, runs=()) for case in cases),
            )

        monkeypatch.setattr(cli, "run_suite", fake_run_suite)
        out = tmp_path / "reports" / "r.json"

        code = main(
            [
                "run",
                "--repo-root",
                str(cases_root),
                "--out",
                str(out),
                "--ref",
                "release-1",
                "--profile",
                "work",
                "--model",
                "model-y",
                "--repeat",
                "2",
                "--jobs",
                "4",
                "--timeout",
                "12.5",
                "--filter",
                "^alpha/",
            ]
        )

        captured = capsys.readouterr()
        assert code == 0
        assert seen == {
            "repo_root": cases_root,
            "keys": ["alpha/1", "alpha/2"],
            "options": RunOptions(
                ref="release-1",
                profile="work",
                model="model-y",
                repeat=2,
                jobs=4,
                timeout=12.5,
            ),
            "out": out,
        }
        assert f"report: {out}" in captured.out
        document = json.loads(out.read_text(encoding="utf-8"))
        assert [entry["key"] for entry in document["cases"]] == ["alpha/1", "alpha/2"]

    def test_defaults_apply_when_only_the_output_is_given(
        self, cases_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        seen: list[RunOptions] = []

        def fake_run_suite(
            _repo_root: Path, _cases: tuple[Case, ...], options: RunOptions, _out: Path
        ) -> Report:
            seen.append(options)
            return Report("HEAD", "c", options.profile, options.model, 1, "t", ())

        monkeypatch.setattr(cli, "run_suite", fake_run_suite)

        main(["run", "--repo-root", str(cases_root), "--out", str(tmp_path / "r.json")])

        (options,) = seen
        assert (options.ref, options.repeat, options.jobs) == ("HEAD", DEFAULT_REPEAT, DEFAULT_JOBS)
        assert options.profile == cli.DEFAULT_PROFILE
        assert options.model == cli.DEFAULT_MODEL

    def test_a_setup_failure_in_the_suite_exits_two_with_the_reason(
        self,
        cases_root: Path,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        def failing(*_: object, **__: object) -> Report:
            message = "the claude CLI is not on PATH"
            raise cli.BehaviourEvalError(message)

        monkeypatch.setattr(cli, "run_suite", failing)

        code = main(["run", "--repo-root", str(cases_root), "--out", str(tmp_path / "r.json")])

        assert code == 2
        assert "the claude CLI is not on PATH" in capsys.readouterr().err
        assert not (tmp_path / "r.json").exists()


class TestArguments:
    def test_a_command_is_required(self) -> None:
        with pytest.raises(SystemExit) as raised:
            main([])

        assert raised.value.code == 2

    @pytest.mark.parametrize(
        "arguments",
        [
            ["--repeat", "0"],
            ["--repeat", "-1"],
            ["--repeat", "two"],
            ["--jobs", "0"],
            ["--timeout", "0"],
            ["--timeout", "-5"],
            ["--timeout", "soon"],
        ],
        ids=" ".join,
    )
    def test_non_positive_or_non_numeric_counts_are_refused_before_anything_runs(
        self, arguments: list[str]
    ) -> None:
        with pytest.raises(SystemExit) as raised:
            main(["run", "--out", "r.json", *arguments])

        assert raised.value.code == 2


class TestShippedCases:
    def case_files(self) -> list[Path]:
        return [
            REPO_ROOT / "evals/rules/evals.json",
            *sorted((REPO_ROOT / SKILLS).glob("*/evals/evals.json")),
        ]

    def test_every_shipped_case_file_loads_through_the_loader(self) -> None:
        files = self.case_files()
        assert len(files) > 1

        for path in files:
            try:
                cases = parse_case_file(path)
            except CaseLoadError as error:
                pytest.fail(f"{path.relative_to(REPO_ROOT)}: {error}")
            assert cases, f"{path.relative_to(REPO_ROOT)} holds no case"

    def test_discovery_over_the_repository_finds_no_duplicate_key(self) -> None:
        cases = discover_cases(REPO_ROOT)

        keys = [case.key for case in cases]
        assert len(keys) == len(set(keys))
        assert len(keys) == sum(len(parse_case_file(path)) for path in self.case_files())
