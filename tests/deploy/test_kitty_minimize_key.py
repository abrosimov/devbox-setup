"""kitty leaves Cmd+M to macOS: the Minimize menu item owns the key.

The chord that minimises is rebound to a rarely pressed one through NSUserKeyEquivalents
(see test_macos_menu_key_equivalents.py), so kitty must not bind `minimize_macos_window`
to anything, in either layout.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

KITTY_CONF = Path(__file__).resolve().parents[2] / "roles/devbox/files/.config/kitty/kitty.conf"

CYRILLIC_M = chr(0x044C)
MAP_LINE = re.compile(r"^\s*map\s+(?P<options>(?:--\S+\s+)*)(?P<keys>\S+)\s+(?P<action>.+?)\s*$")


def bindings() -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for line in KITTY_CONF.read_text(encoding="utf-8").splitlines():
        match = MAP_LINE.match(line)
        if match:
            found.append((match.group("keys"), match.group("action")))
    return found


class TestMinimiseIsNotBoundByKitty:
    def test_no_binding_runs_minimize_macos_window(self) -> None:
        actions = [action for _, action in bindings()]

        assert not [action for action in actions if "minimize_macos_window" in action]

    @pytest.mark.parametrize(
        "letter", ["m", CYRILLIC_M, "0x2e"], ids=["latin", "cyrillic", "keycode"]
    )
    def test_cmd_m_is_unbound_in_every_spelling(self, letter: str) -> None:
        keys = {keys.lower() for keys, _ in bindings()}

        assert f"cmd+{letter}" not in keys
        assert f"cmd+shift+{letter}" not in keys


class TestNeighbouringBindingsSurvive:
    def test_cmd_shift_h_still_copies_git_hashes(self) -> None:
        hash_hints = [
            (keys, action)
            for keys, action in bindings()
            if "kitten hints" in action and "--type hash" in action
        ]

        assert [keys for keys, _ in hash_hints] == ["cmd+shift+0x04"]
        assert "--program -" in hash_hints[0][1]

    @pytest.mark.parametrize(
        ("keys", "action"),
        [
            ("cmd+h", "hide_macos_app"),
            ("cmd+opt+h", "hide_macos_other_apps"),
            ("cmd+n", "new_os_window"),
            ("cmd+" + chr(0x0440), "hide_macos_app"),
            ("cmd+" + chr(0x0442), "new_os_window"),
        ],
    )
    def test_the_other_window_management_keys_are_still_mapped(
        self, keys: str, action: str
    ) -> None:
        assert (keys, action) in bindings()
