"""Deployment contract for the EN-Prog and RU-Prog keyboard layouts (Prog.bundle)."""

from __future__ import annotations

import plistlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Final

import pytest
import yaml
from ansible.plugins.filter.core import FilterModule as CoreFilters
from ansible.plugins.filter.mathstuff import FilterModule as MathFilters
from jinja2 import StrictUndefined
from jinja2.nativetypes import NativeEnvironment

type Yaml = bool | int | float | str | list[Yaml] | dict[str, Yaml] | None

ROOT: Final = Path(__file__).resolve().parents[2]
ROLE: Final = ROOT / "roles/devbox"
TASKS: Final = ROLE / "tasks/darwin/configure_keyboard_layouts.yml"
CORE_DEFAULTS: Final = ROLE / "defaults/main/core.yml"
BUNDLE: Final = ROLE / "files/Library/Keyboard Layouts/Prog.bundle"
INFO_PLIST: Final = BUNDLE / "Contents/Info.plist"
RESOURCES: Final = BUNDLE / "Contents/Resources"
KITTY_CONF: Final = ROLE / "files/.config/kitty/kitty.conf"

ENABLE_TASK: Final = (
    "Keyboard layouts — enable EN-Prog and RU-Prog, disable the layouts they replace"
)
VERIFY_TASK: Final = "Keyboard layouts — verify that EN-Prog and RU-Prog type what they should"
MECHANE: Final = "/opt/homebrew/bin/mechane-keylayout"
HOME: Final = "/Users/ci"
LAYOUTS: Final = ("EN-Prog", "RU-Prog")
OPTION_KEYS: Final = "anyOption"
SHIFT_OPTION_KEYS: Final = "anyShift anyOption"
LEFT_BRACKET_KEY_CODE: Final = "33"


def _tasks() -> list[dict[str, Yaml]]:
    loaded = yaml.safe_load(TASKS.read_text(encoding="utf-8"))
    assert isinstance(loaded, list)
    return loaded


def _task(name: str) -> dict[str, Yaml]:
    return next(task for task in _tasks() if task["name"] == name)


def _command(name: str) -> dict[str, Yaml]:
    command = _task(name)["ansible.builtin.command"]
    assert isinstance(command, dict)
    return command


def _environment() -> NativeEnvironment:
    environment = NativeEnvironment(undefined=StrictUndefined, autoescape=False)
    for filters in (CoreFilters(), MathFilters()):
        for name, function in filters.filters().items():
            environment.filters.setdefault(name, function)
    return environment


def _evaluate(expression: str, **context: Yaml) -> Yaml:
    return _environment().from_string("{{ " + expression + " }}").render(**context)


def _replaced_by_default() -> list[str]:
    defaults = yaml.safe_load(CORE_DEFAULTS.read_text(encoding="utf-8"))
    replaced = defaults["devbox_keyboard_layouts_replaced"]
    assert isinstance(replaced, list)
    return replaced


def _enable_argv(replaced: list[str]) -> list[str]:
    template = _command(ENABLE_TASK)["argv"]
    assert isinstance(template, str)
    argv = (
        _environment()
        .from_string(template)
        .render(
            ansible_facts={"env": {"HOME": HOME}},
            devbox_keyboard_layouts_replaced=replaced,
        )
    )
    assert isinstance(argv, list)
    return argv


def test_enable_argv_installs_the_bundle_and_disables_the_replaced_layouts() -> None:
    assert _enable_argv(_replaced_by_default()) == [
        MECHANE,
        "enable",
        "--bundle",
        f"{HOME}/Library/Keyboard Layouts/Prog.bundle",
        "--disable",
        "com.apple.keylayout.ABC",
        "--disable",
        "com.apple.keylayout.RussianWin",
    ]


def test_enable_argv_without_replaced_layouts_has_no_disable() -> None:
    assert _enable_argv([]) == [
        MECHANE,
        "enable",
        "--bundle",
        f"{HOME}/Library/Keyboard Layouts/Prog.bundle",
    ]


def test_enable_argv_pairs_each_replaced_layout_with_its_own_disable() -> None:
    argv = _enable_argv(["com.apple.keylayout.ABC"])

    assert argv[-2:] == ["--disable", "com.apple.keylayout.ABC"]
    assert argv.count("--disable") == 1


def test_enable_argv_keeps_the_bundle_path_with_its_space_as_one_argument() -> None:
    argv = _enable_argv(_replaced_by_default())

    assert argv[argv.index("--bundle") + 1] == f"{HOME}/Library/Keyboard Layouts/Prog.bundle"


def test_the_default_replaced_layouts_are_the_ones_the_prog_layouts_derive_from() -> None:
    assert _replaced_by_default() == ["com.apple.keylayout.ABC", "com.apple.keylayout.RussianWin"]


@pytest.mark.parametrize(
    ("stdout", "changed"),
    [("changed", True), ("unchanged", False), ("", False), ("Changed", False)],
)
def test_enable_task_reports_changed_only_when_stdout_is_changed(
    stdout: str, *, changed: bool
) -> None:
    expression = _task(ENABLE_TASK)["changed_when"]
    assert isinstance(expression, str)

    result = _evaluate(expression, devbox_keyboard_layouts_enable={"stdout": stdout})

    assert result is changed


def test_enable_task_registers_the_variable_its_changed_when_reads() -> None:
    task = _task(ENABLE_TASK)

    assert task["register"] == "devbox_keyboard_layouts_enable"
    assert "devbox_keyboard_layouts_enable" in str(task["changed_when"])


@pytest.mark.parametrize(("check_mode", "runs"), [(True, False), (False, True)])
def test_verify_task_does_not_run_in_check_mode(*, check_mode: bool, runs: bool) -> None:
    condition = _task(VERIFY_TASK)["when"]
    assert isinstance(condition, str)

    assert _evaluate(condition, ansible_check_mode=check_mode) is runs


def test_verify_task_never_reports_changed_and_runs_mechane_verify() -> None:
    task = _task(VERIFY_TASK)

    assert task["changed_when"] is False
    assert _command(VERIFY_TASK)["argv"] == [MECHANE, "verify"]


def test_verify_runs_after_the_layouts_are_enabled() -> None:
    names = [task["name"] for task in _tasks()]

    assert names.index(ENABLE_TASK) < names.index(VERIFY_TASK)


def _declared_names() -> set[str]:
    info = plistlib.loads(INFO_PLIST.read_bytes())
    return {key.removeprefix("KLInfo_") for key in info if key.startswith("KLInfo_")}


def _keylayout_text(name: str) -> str:
    return (RESOURCES / f"{name}.keylayout").read_text(encoding="utf-8")


def _parse_keylayout(name: str) -> ET.Element:
    # Expat is an XML 1.0 parser and rejects the control-character references
    # XML 1.1 allows; they only occur in outputs this test does not read.
    text = re.sub(
        r"&#x(?:00)?(?:0[0-8BCEF]|1[0-9A-F]);",
        "\ufffd",
        _keylayout_text(name),
        flags=re.IGNORECASE,
    )
    return ET.fromstring(text.split("\n", 1)[1])  # noqa: S314  # WHY: repository-owned file


def _option_output(root: ET.Element, modifier_keys: str, key_code: str) -> str:
    [select] = [
        select
        for select in root.iter("keyMapSelect")
        if any(modifier.get("keys") == modifier_keys for modifier in select.iter("modifier"))
    ]
    [key_map] = [km for km in root.iter("keyMap") if km.get("index") == select.get("mapIndex")]
    [key] = [key for key in key_map.iter("key") if key.get("code") == key_code]
    output = key.get("output")
    assert output is not None
    return output


def test_the_bundle_declares_exactly_the_en_and_ru_layouts() -> None:
    assert _declared_names() == set(LAYOUTS)
    assert sorted(path.name for path in RESOURCES.glob("*.keylayout")) == sorted(
        f"{name}.keylayout" for name in LAYOUTS
    )


@pytest.mark.parametrize("name", LAYOUTS)
def test_keylayout_is_xml_1_1_and_its_keyboard_name_matches_its_klinfo_entry(name: str) -> None:
    assert _keylayout_text(name).startswith('<?xml version="1.1" encoding="UTF-8"?>')
    assert _parse_keylayout(name).get("name") == name
    assert name in _declared_names()


@pytest.mark.parametrize("name", LAYOUTS)
def test_option_types_a_left_bracket_on_the_bracket_key(name: str) -> None:
    assert _option_output(_parse_keylayout(name), OPTION_KEYS, LEFT_BRACKET_KEY_CODE) == "["


@pytest.mark.parametrize("name", LAYOUTS)
def test_shift_option_types_a_left_brace_on_the_bracket_key(name: str) -> None:
    assert _option_output(_parse_keylayout(name), SHIFT_OPTION_KEYS, LEFT_BRACKET_KEY_CODE) == "{"


def test_each_layout_keeps_its_own_language_without_modifiers() -> None:
    plain = {
        name: _option_output(_parse_keylayout(name), "", LEFT_BRACKET_KEY_CODE) for name in LAYOUTS
    }

    assert plain == {"EN-Prog": "[", "RU-Prog": "\u0445"}


def test_kitty_keeps_only_left_option_as_alt_and_sets_it_once() -> None:
    lines = [
        line.split()
        for line in KITTY_CONF.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("macos_option_as_alt")
    ]

    assert lines == [["macos_option_as_alt", "left"]]
