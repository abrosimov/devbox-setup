"""Renovate tracks the Weaver, Rift, js-debug and kubectl versions through regex custom managers.

Each pin stays a bare version in one YAML line, and the manager's `matchStrings` has to
find exactly that line, in exactly its own block, in exactly its own file. The regexes
are Renovate's JavaScript syntax; the only dialect difference these use is the named
group, `(?<name>` here and `(?P<name>` in Python. renovate.json5 is read by a small
reader of the JSON5 subset the file uses (comments, bare keys, trailing commas), because
no JSON5 parser is a dependency of the repository.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

import pytest
import yaml

if TYPE_CHECKING:
    from collections.abc import Callable

ROOT = Path(__file__).resolve().parents[2]
RENOVATE = ROOT / "renovate.json5"
PACKAGES = ROOT / "roles/devbox/defaults/main/packages.yml"
CORE = ROOT / "roles/devbox/defaults/main/core.yml"
WORK_PROFILE = ROOT / "profiles/work.yml"
GROUP: Final = "currentValue"

type Json = bool | int | float | str | list[Json] | dict[str, Json] | None
type Doc = dict[str, Json]

_TOKEN: Final = re.compile(
    r'"(?:[^"\\]|\\.)*"|//[^\n]*|/\*.*?\*/|[A-Za-z_$][\w$]*|\s+|.', re.DOTALL
)
_BARE_KEY: Final = re.compile(r"[A-Za-z_$][\w$]*")


def as_map(value: Json) -> Doc:
    assert isinstance(value, dict)
    return value


def as_list(value: Json) -> list[Json]:
    assert isinstance(value, list)
    return value


def as_text(value: Json) -> str:
    assert isinstance(value, str)
    return value


def load_json5(text: str) -> Json:
    pieces = [
        piece
        for piece in (match.group() for match in _TOKEN.finditer(text))
        if not piece.isspace() and not piece.startswith(("//", "/*"))
    ]
    out: list[str] = []
    for position, piece in enumerate(pieces):
        following = pieces[position + 1] if position + 1 < len(pieces) else ""
        if _BARE_KEY.fullmatch(piece) and following == ":":
            out.append(json.dumps(piece))
        elif piece == "," and following in {"}", "]"}:
            continue
        else:
            out.append(piece)
    loaded: Json = json.loads("".join(out))
    return loaded


def config() -> Doc:
    return as_map(load_json5(RENOVATE.read_text(encoding="utf-8")))


def yaml_doc(path: Path) -> Doc:
    loaded: Json = yaml.safe_load(path.read_text(encoding="utf-8"))
    return as_map(loaded)


def python_regex(javascript: str) -> re.Pattern[str]:
    return re.compile(re.sub(r"\(\?<(?![=!])", "(?P<", javascript))


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def managers() -> list[Doc]:
    return [as_map(entry) for entry in as_list(config()["customManagers"])]


def package_rules() -> list[Doc]:
    return [as_map(entry) for entry in as_list(config()["packageRules"])]


def pinned_version(key: str) -> str:
    return as_text(as_map(as_map(yaml_doc(PACKAGES)["devbox_packages"])[key])["version"])


@dataclass(frozen=True)
class Pin:
    package: str
    file: Path
    version: Callable[[], str]


PINS: Final = [
    Pin("open-telemetry/weaver", PACKAGES, lambda: pinned_version("weaver")),
    Pin("acsandmann/rift", PACKAGES, lambda: pinned_version("rift")),
    Pin("microsoft/vscode-js-debug", PACKAGES, lambda: pinned_version("js_debug")),
    Pin(
        "kubernetes/kubernetes",
        CORE,
        lambda: as_text(yaml_doc(CORE)["devbox_kubectl_version"]),
    ),
]
IDS: Final = ["weaver", "rift", "js-debug", "kubectl"]
BLOCK_PACKAGES: Final = {
    "weaver": "open-telemetry/weaver",
    "rift": "acsandmann/rift",
    "js_debug": "microsoft/vscode-js-debug",
}


def manager_for(package: str) -> Doc:
    found = [m for m in managers() if m.get("packageNameTemplate") == package]
    assert len(found) == 1, f"expected one manager for {package}, got {len(found)}"
    return found[0]


def patterns(manager: Doc) -> list[re.Pattern[str]]:
    return [python_regex(as_text(entry)) for entry in as_list(manager["matchStrings"])]


class TestJson5Reader:
    def test_comments_bare_keys_and_trailing_commas_are_read_and_strings_are_left_alone(
        self,
    ) -> None:
        text = """
        {
          // a comment with "quotes", and a trailing comma after it,
          key: "https://example.test/a,}", /* block, } */
          list: [1, 2,],
          $ref: {nested: true,},
        }
        """

        assert load_json5(text) == {
            "key": "https://example.test/a,}",
            "list": [1, 2],
            "$ref": {"nested": True},
        }

    def test_the_repository_file_is_read(self) -> None:
        assert "customManagers" in config()


class TestCustomManagers:
    @pytest.mark.parametrize("pin", PINS, ids=IDS)
    def test_the_package_has_one_regex_manager_on_github_releases(self, pin: Pin) -> None:
        manager = manager_for(pin.package)

        assert manager["customType"] == "regex"
        assert manager["datasourceTemplate"] == "github-releases"

    @pytest.mark.parametrize("pin", PINS, ids=IDS)
    def test_the_manager_reads_its_own_file_and_no_other(self, pin: Pin) -> None:
        manager = manager_for(pin.package)
        file_patterns = [
            python_regex(as_text(p).strip("/")) for p in as_list(manager["managerFilePatterns"])
        ]
        others = [relative(p.file) for p in PINS if p.file != pin.file]
        others.append(relative(WORK_PROFILE))

        assert len(file_patterns) == 1
        assert file_patterns[0].search(relative(pin.file))
        assert not any(file_patterns[0].search(path) for path in others)

    @pytest.mark.parametrize("pin", PINS, ids=IDS)
    def test_exactly_one_line_of_the_current_file_matches_and_it_holds_the_pinned_version(
        self, pin: Pin
    ) -> None:
        text = pin.file.read_text(encoding="utf-8")
        [pattern] = patterns(manager_for(pin.package))

        found = [match.group(GROUP) for match in pattern.finditer(text)]

        assert found == [pin.version()]

    @pytest.mark.parametrize("key", list(BLOCK_PACKAGES))
    def test_a_block_without_a_version_does_not_borrow_the_next_blocks(self, key: str) -> None:
        package = BLOCK_PACKAGES[key]
        text = (
            "\ndevbox_packages:\n"
            f"  {key}:\n"
            '    repository: "owner/name"\n'
            "\n"
            "  other:\n"
            '    version: "9.9.9"\n'
        )
        [pattern] = patterns(manager_for(package))

        assert pattern.search(text) is None

    @pytest.mark.parametrize("key", list(BLOCK_PACKAGES))
    def test_the_version_of_the_preceding_block_is_not_taken(self, key: str) -> None:
        package = BLOCK_PACKAGES[key]
        text = (
            "\ndevbox_packages:\n"
            "  before:\n"
            '    version: "1.1.1"\n'
            f"  {key}:\n"
            '    repository: "owner/name"\n'
        )
        [pattern] = patterns(manager_for(package))

        assert pattern.search(text) is None

    @pytest.mark.parametrize("key", list(BLOCK_PACKAGES))
    @pytest.mark.parametrize(
        "header",
        ["  {key}_extra:\n", "    {key}:\n", "  # {key}:\n", "  {key}: {{}}\n"],
        ids=["longer-key", "nested-deeper", "commented-out", "inline-mapping"],
    )
    def test_only_the_top_level_block_of_that_name_is_a_pin(self, key: str, header: str) -> None:
        package = BLOCK_PACKAGES[key]
        text = f'\ndevbox_packages:\n{header.format(key=key)}    version: "5.5.5"\n'
        [pattern] = patterns(manager_for(package))

        assert pattern.search(text) is None

    def test_the_first_version_line_of_the_block_wins_over_a_later_one(self) -> None:
        text = (
            "\ndevbox_packages:\n"
            "  weaver:\n"
            '    repository: "owner/name"\n'
            '    version: "2.0.0"\n'
            '    asset: "x"\n'
            '    version: "3.0.0"\n'
        )
        [pattern] = patterns(manager_for("open-telemetry/weaver"))

        assert [m.group(GROUP) for m in pattern.finditer(text)] == ["2.0.0"]

    @pytest.mark.parametrize(
        "line",
        [
            '  devbox_kubectl_version: "1.1.1"\n',
            '# devbox_kubectl_version: "1.1.1"\n',
            "devbox_kubectl_version: 1.1.1\n",
            'devbox_kubectl_versions: "1.1.1"\n',
        ],
        ids=["indented", "commented-out", "unquoted", "longer-name"],
    )
    def test_only_the_quoted_top_level_kubectl_variable_is_a_pin(self, line: str) -> None:
        [pattern] = patterns(manager_for("kubernetes/kubernetes"))

        assert pattern.search(f"\n{line}") is None


class TestVersionPrefixRule:
    @staticmethod
    def rule() -> Doc:
        packages = {pin.package for pin in PINS}
        found = [
            rule
            for rule in package_rules()
            if packages & set(as_list(rule.get("matchPackageNames", [])))
        ]
        assert len(found) == 1
        return found[0]

    def test_it_covers_exactly_the_tracked_packages(self) -> None:
        names = set(as_list(self.rule()["matchPackageNames"]))

        assert names == {pin.package for pin in PINS}

    @pytest.mark.parametrize("pin", PINS, ids=IDS)
    def test_the_tag_loses_its_v_and_equals_the_stored_version(self, pin: Pin) -> None:
        extract = python_regex(as_text(self.rule()["extractVersion"]))

        match = extract.match(f"v{pin.version()}")

        assert match is not None
        assert match.group("version") == pin.version()

    @pytest.mark.parametrize("tag", ["0.29.0", "release-1.2.3", "V1.2.3"])
    def test_a_tag_without_the_v_prefix_is_not_a_release(self, tag: str) -> None:
        extract = python_regex(as_text(self.rule()["extractVersion"]))

        assert extract.match(tag) is None

    def test_the_otelbox_policy_does_not_apply_to_them(self) -> None:
        policy = next(rule for rule in package_rules() if rule.get("automerge") is False)

        assert not {pin.package for pin in PINS} & set(as_list(policy["matchPackageNames"]))

    def test_the_rule_adds_no_policy_of_its_own(self) -> None:
        assert set(self.rule()) == {"matchPackageNames", "extractVersion"}

    @pytest.mark.parametrize("pin", PINS, ids=IDS)
    def test_every_tracked_package_is_in_the_rule(self, pin: Pin) -> None:
        assert pin.package in as_list(self.rule()["matchPackageNames"])
