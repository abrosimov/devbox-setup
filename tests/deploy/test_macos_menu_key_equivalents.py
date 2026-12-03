"""Cmd+Opt+Ctrl+Shift+M for "Minimize": the two tasks that set and verify it.

`devbox_macos_menu_key_equivalents` is written into NSUserKeyEquivalents with
`defaults write -g ... -dict-add`, which `osx_defaults` cannot do for a dictionary. The
set task is guarded by what `defaults read` already prints, and the verify task reads the
dictionary back and fails the run when a line is missing. Their Jinja is rendered here
with Ansible's own `Templar`, so the argv, the expected lines and both conditions are the
ones a run evaluates.
"""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest
import yaml
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar, trust_as_template

REPO_ROOT = Path(__file__).resolve().parents[2]
TASKS = REPO_ROOT / "roles/devbox/tasks/darwin/configure_macos_defaults.yml"
DEFAULTS = REPO_ROOT / "roles/devbox/defaults/main/macos_defaults.yml"
SET_TASK = "Set macOS menu key equivalents"
VERIFY_TASK = "Verify macOS menu key equivalents read back as written"
READ_TASK = "Read macOS menu key equivalents"

KEYS = "@~^$m"
EXPECTED_LINES = [f'Minimize = "{KEYS}";', f'Minimise = "{KEYS}";']

type Task = dict[str, object]

BOTH = f'{{\n    Minimise = "{KEYS}";\n    Minimize = "{KEYS}";\n}}'
ONLY_MINIMISE = f'{{\n    Minimise = "{KEYS}";\n}}'
ONLY_MINIMIZE = f'{{\n    Minimize = "{KEYS}";\n}}'
OTHER_APPS_ENTRIES = (
    '{\n    "Merge All Windows" = "@$m";\n'
    f'    Minimise = "{KEYS}";\n    Minimize = "{KEYS}";\n    "Select Next Tab" = "^$\\U21e5";\n}}'
)


def tasks() -> list[Task]:
    loaded: object = yaml.safe_load(TASKS.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return cast("list[Task]", loaded)


def task_named(name: str) -> Task:
    return next(task for task in tasks() if task.get("name") == name)


def key_map() -> dict[str, str]:
    defaults: object = yaml.safe_load(DEFAULTS.read_text(encoding="utf-8"))
    assert isinstance(defaults, dict)
    return cast("dict[str, str]", defaults["devbox_macos_menu_key_equivalents"])


def templar(**variables: object) -> Templar:
    return Templar(loader=DataLoader(), variables=variables)


def render(expression: object, **variables: object) -> object:
    assert isinstance(expression, str)
    return templar(**variables).template(trust_as_template(expression))


def condition(expression: object, **variables: object) -> bool:
    assert isinstance(expression, str)
    return templar(**variables).evaluate_conditional(trust_as_template(expression))


def lines_of(task: Task, mapping: dict[str, str] | None = None) -> list[str]:
    task_vars = cast("dict[str, str]", task["vars"])
    rendered = render(
        task_vars["_devbox_menu_key_lines"],
        devbox_macos_menu_key_equivalents=mapping if mapping is not None else key_map(),
    )
    assert isinstance(rendered, list)
    return cast("list[str]", rendered)


def argv_of(mapping: dict[str, str] | None = None) -> list[str]:
    command = cast("Task", task_named(SET_TASK)["ansible.builtin.command"])
    rendered = render(
        command["argv"],
        devbox_macos_menu_key_equivalents=mapping if mapping is not None else key_map(),
    )
    assert isinstance(rendered, list)
    return cast("list[str]", rendered)


def set_runs(stdout: str) -> bool:
    task = task_named(SET_TASK)
    return condition(
        task["when"],
        _devbox_menu_key_lines=lines_of(task),
        devbox_menu_keys_before={"stdout": stdout, "rc": 0},
    )


def verify_fails(stdout: str, *, rc: int = 0) -> bool:
    task = task_named(VERIFY_TASK)
    return condition(
        task["failed_when"],
        _devbox_menu_key_lines=lines_of(task),
        devbox_menu_keys_check={"stdout": stdout, "rc": rc},
    )


class TestKeyMap:
    def test_both_spellings_of_the_title_get_the_same_chord(self) -> None:
        assert key_map() == {"Minimize": KEYS, "Minimise": KEYS}


class TestSetTaskArgv:
    def test_the_argv_is_a_list_that_adds_each_title_with_its_chord(self) -> None:
        assert argv_of() == [
            "defaults",
            "write",
            "-g",
            "NSUserKeyEquivalents",
            "-dict-add",
            "Minimize",
            KEYS,
            "Minimise",
            KEYS,
        ]

    def test_dict_add_keeps_entries_the_repository_does_not_own(self) -> None:
        argv = argv_of()

        assert "-dict-add" in argv
        assert "-dict" not in argv

    def test_the_chord_reaches_the_command_unquoted_and_unsplit(self) -> None:
        argv = argv_of()

        assert argv.count(KEYS) == 2
        assert all("'" not in part and '"' not in part for part in argv)

    def test_titles_and_chords_follow_the_variable(self) -> None:
        argv = argv_of({"Zoom": "@$z", "Move Tab": "^$m"})

        assert argv[5:] == ["Zoom", "@$z", "Move Tab", "^$m"]

    def test_the_task_always_reports_a_change_when_it_runs(self) -> None:
        task = task_named(SET_TASK)

        assert task["changed_when"] is True
        assert task["tags"] == ["macos", "defaults"]


class TestExpectedLines:
    @pytest.mark.parametrize("name", [SET_TASK, VERIFY_TASK])
    def test_both_tasks_expect_the_lines_defaults_read_prints(self, name: str) -> None:
        assert lines_of(task_named(name)) == EXPECTED_LINES

    def test_lines_follow_the_variable(self) -> None:
        mapping = {"Zoom": "@$z", "Tile": "^$t"}

        assert lines_of(task_named(SET_TASK), mapping) == ['Zoom = "@$z";', 'Tile = "^$t";']
        assert lines_of(task_named(VERIFY_TASK), mapping) == ['Zoom = "@$z";', 'Tile = "^$t";']

    def test_the_read_task_never_fails_the_run_and_runs_in_check_mode(self) -> None:
        task = task_named(READ_TASK)

        assert task["register"] == "devbox_menu_keys_before"
        assert task["failed_when"] is False
        assert task["changed_when"] is False
        assert task["check_mode"] is False


class TestSetTaskCondition:
    def test_it_does_not_run_when_both_lines_are_already_there(self) -> None:
        assert set_runs(BOTH) is False

    def test_the_order_of_the_lines_in_the_plist_text_does_not_matter(self) -> None:
        reordered = f'{{\n    Minimize = "{KEYS}";\n    Minimise = "{KEYS}";\n}}'

        assert set_runs(reordered) is False

    def test_entries_of_other_menu_items_do_not_disturb_it(self) -> None:
        assert set_runs(OTHER_APPS_ENTRIES) is False

    @pytest.mark.parametrize(
        "stdout",
        [ONLY_MINIMISE, ONLY_MINIMIZE],
        ids=["minimize-missing", "minimise-missing"],
    )
    def test_it_runs_when_one_of_the_two_lines_is_missing(self, stdout: str) -> None:
        assert set_runs(stdout) is True

    @pytest.mark.parametrize(
        "stdout",
        [
            "",
            "{\n}",
            (
                "The domain/default pair of (kCFPreferencesAnyApplication, NSUserKeyEquivalents)"
                " does not exist"
            ),
        ],
        ids=["empty", "empty-dict", "no-such-key"],
    )
    def test_it_runs_when_nothing_is_set(self, stdout: str) -> None:
        assert set_runs(stdout) is True

    def test_it_runs_when_a_title_carries_a_different_chord(self) -> None:
        stale = f'{{\n    Minimise = "{KEYS}";\n    Minimize = "@$m";\n}}'

        assert set_runs(stale) is True

    def test_the_whole_expression_tolerates_an_unset_stdout(self) -> None:
        task = task_named(SET_TASK)

        assert (
            condition(
                task["when"],
                _devbox_menu_key_lines=lines_of(task),
                devbox_menu_keys_before={"rc": 1},
            )
            is True
        )


class TestVerifyTask:
    def test_it_passes_when_both_lines_read_back(self) -> None:
        assert verify_fails(BOTH) is False
        assert verify_fails(OTHER_APPS_ENTRIES) is False

    @pytest.mark.parametrize(
        "stdout",
        [ONLY_MINIMISE, ONLY_MINIMIZE, "", "{\n}"],
        ids=["minimize-missing", "minimise-missing", "empty", "empty-dict"],
    )
    def test_it_fails_when_a_line_is_missing(self, stdout: str) -> None:
        assert verify_fails(stdout) is True

    def test_it_fails_when_a_title_reads_back_with_another_chord(self) -> None:
        stale = f'{{\n    Minimise = "{KEYS}";\n    Minimize = "@$m";\n}}'

        assert verify_fails(stale) is True

    def test_it_fails_when_the_read_itself_fails_even_if_the_text_looks_right(self) -> None:
        assert verify_fails(BOTH, rc=1) is True

    def test_it_is_skipped_in_check_mode_where_nothing_was_written(self) -> None:
        task = task_named(VERIFY_TASK)

        assert condition(task["when"], ansible_check_mode=False) is True
        assert condition(task["when"], ansible_check_mode=True) is False

    def test_it_reads_the_same_dictionary_the_set_task_writes(self) -> None:
        verify = task_named(VERIFY_TASK)
        command = cast("Task", verify["ansible.builtin.command"])

        assert command == "defaults read -g NSUserKeyEquivalents"
        assert verify["register"] == "devbox_menu_keys_check"
        assert verify["changed_when"] is False
        assert argv_of()[2:5] == ["-g", "NSUserKeyEquivalents", "-dict-add"]
