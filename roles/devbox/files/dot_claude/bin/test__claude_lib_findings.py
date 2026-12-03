from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _claude_lib import findings


def test_located_lines_cover_ruff_golangci_and_hadolint_shapes(tmp_path: Path) -> None:
    output = (
        "a.py:3:5: F541 f-string without any placeholders\n"
        "pkg/b.go:7:2: Error return value is not checked (errcheck)\n"
        "Dockerfile:4 DL4000 error: MAINTAINER is deprecated\n"
        "Found 1 error.\n"
        "* errcheck: 1\n"
        'level=warning msg="cache: operation not permitted"\n'
    )
    parsed = findings.parse_located_lines(output, tmp_path)
    assert [(item.path.name, item.line) for item in parsed] == [
        ("a.py", 3),
        ("b.go", 7),
        ("Dockerfile", 4),
    ]
    assert parsed[0].message == "F541 f-string without any placeholders"


def test_json_report_covers_eslint_and_dclint_shapes(tmp_path: Path) -> None:
    output = json.dumps(
        [
            {
                "filePath": str(tmp_path / "a.ts"),
                "messages": [{"ruleId": "no-var", "severity": 2, "message": "No var.", "line": 2}],
            },
            {
                "filePath": "compose.yml",
                "messages": [{"rule": "r", "type": "warning", "message": "Quote.", "line": 6}],
            },
        ],
    )
    parsed = findings.parse_json_report(output, tmp_path)
    assert [item.render() for item in parsed] == [
        "a.ts:2: error No var. (no-var)",
        "compose.yml:6: warning Quote. (r)",
    ]


def test_json_report_tolerates_garbage(tmp_path: Path) -> None:
    assert findings.parse_json_report("not json", tmp_path) == []
    assert findings.parse_json_report('{"a": 1}', tmp_path) == []


@pytest.mark.parametrize(
    "output",
    [
        "[]",
        "[1, 2]",
        '[{"filePath": 3, "messages": []}]',
        '[{"filePath": "a.ts", "messages": "oops"}]',
        '[{"filePath": "a.ts"}]',
        '[{"filePath": "a.ts", "messages": [5, null]}]',
        '[{"filePath": "a.ts", "messages": [{"message": "m"}]}]',
        '[{"filePath": "a.ts", "messages": [{"line": 1}]}]',
        '[{"filePath": "a.ts", "messages": [{"line": "1", "message": "m"}]}]',
    ],
)
def test_json_report_skips_entries_that_lack_a_file_a_line_or_a_message(
    tmp_path: Path,
    output: str,
) -> None:
    assert findings.parse_json_report(output, tmp_path) == []


@pytest.mark.parametrize(
    "severity",
    [
        pytest.param([2], id="list"),
        pytest.param({"level": 2}, id="object"),
        pytest.param([], id="empty-list"),
        pytest.param(None, id="null"),
        pytest.param("2", id="string"),
        pytest.param(1.5, id="float"),
    ],
)
def test_json_report_survives_a_severity_that_is_not_a_known_integer(
    tmp_path: Path,
    severity: list[int] | dict[str, int] | str | float | None,
) -> None:
    output = json.dumps(
        [{"filePath": "a.js", "messages": [{"line": 1, "message": "m", "severity": severity}]}],
    )

    parsed = findings.parse_json_report(output, tmp_path)

    assert [(item.path.name, item.line, item.message) for item in parsed] == [("a.js", 1, "m")]


def test_json_report_keeps_the_other_messages_when_one_severity_is_unusable(
    tmp_path: Path,
) -> None:
    output = json.dumps(
        [
            {
                "filePath": "a.js",
                "messages": [
                    {"line": 1, "message": "first", "severity": [2]},
                    {"line": 2, "message": "second", "severity": 2, "ruleId": "no-var"},
                ],
            },
        ],
    )

    parsed = findings.parse_json_report(output, tmp_path)

    assert [item.message for item in parsed] == ["first", "error second (no-var)"]


@pytest.mark.parametrize(
    ("severity", "label"),
    [(1, "warning"), (2, "error"), (3, ""), (0, "")],
)
def test_json_report_names_a_numeric_severity_when_it_is_known(
    tmp_path: Path,
    severity: int,
    label: str,
) -> None:
    output = json.dumps(
        [{"filePath": "a.js", "messages": [{"line": 1, "message": "m", "severity": severity}]}],
    )

    assert findings.parse_json_report(output, tmp_path)[0].message == f"{label} m".strip()


def test_json_report_prefers_the_severity_name_over_the_numeric_level(tmp_path: Path) -> None:
    output = json.dumps(
        [
            {
                "filePath": "a.js",
                "messages": [{"type": "info", "severity": 2, "line": 1, "message": "m"}],
            },
        ],
    )

    assert findings.parse_json_report(output, tmp_path)[0].message == "info m"


def test_on_lines_keeps_only_touched_lines_and_none_keeps_all(tmp_path: Path) -> None:
    items = [findings.Finding(tmp_path / "a.py", line, "m") for line in (1, 2, 3)]
    assert [item.line for item in findings.on_lines(items, frozenset({2}))] == [2]
    assert findings.on_lines(items, None) == items


def test_on_lines_radius_keeps_findings_up_to_the_radius_and_drops_the_next_line(
    tmp_path: Path,
) -> None:
    items = [findings.Finding(tmp_path / "a.py", line, "m") for line in (74, 75, 100, 125, 126)]

    kept = findings.on_lines(items, frozenset({100}), radius=25)

    assert [item.line for item in kept] == [75, 100, 125]


def test_on_lines_radius_measures_from_the_nearest_of_several_touched_lines(
    tmp_path: Path,
) -> None:
    items = [findings.Finding(tmp_path / "a.py", line, "m") for line in (1, 35, 85, 86, 90, 200)]

    kept = findings.on_lines(items, frozenset({10, 60}), radius=25)

    assert [item.line for item in kept] == [1, 35, 85]


def test_on_lines_without_a_radius_still_means_exactly_the_touched_lines(tmp_path: Path) -> None:
    items = [findings.Finding(tmp_path / "a.py", line, "m") for line in (1, 2, 3)]

    assert [item.line for item in findings.on_lines(items, frozenset({2}), radius=0)] == [2]


def test_on_lines_with_an_empty_set_of_touched_lines_keeps_nothing(tmp_path: Path) -> None:
    items = [findings.Finding(tmp_path / "a.py", 1, "m")]

    assert findings.on_lines(items, frozenset(), radius=25) == []


def test_on_lines_none_means_the_whole_file_whatever_the_radius(tmp_path: Path) -> None:
    items = [findings.Finding(tmp_path / "a.py", line, "m") for line in (1, 5000)]

    assert findings.on_lines(items, None, radius=0) == items


def test_is_near_is_symmetric_around_a_changed_line() -> None:
    assert findings.is_near(75, frozenset({100}), 25)
    assert findings.is_near(125, frozenset({100}), 25)
    assert not findings.is_near(74, frozenset({100}), 25)
    assert not findings.is_near(126, frozenset({100}), 25)


def test_is_near_treats_none_as_a_wholly_changed_file() -> None:
    assert findings.is_near(10_000, None, 25)


def test_dedupe_key_survives_line_shift_but_not_a_different_site(tmp_path: Path) -> None:
    path = tmp_path / "a.py"
    before = findings.Finding(path, 2, "F541 f-string").dedupe_key("ruff", ["x", "f'a'"])
    shifted = findings.Finding(path, 3, "F541 f-string").dedupe_key("ruff", ["new", "x", "f'a'"])
    other = findings.Finding(path, 1, "F541 f-string").dedupe_key("ruff", ["f'b'", "x"])
    assert before == shifted
    assert before != other


def test_hadolint_low_severity_lines_are_dropped() -> None:
    output = (
        "Dockerfile:1 DL3006 warning: tag\nDockerfile:2 DL3015 info: x\nDockerfile:3 X style: y"
    )
    assert findings.drop_hadolint_low_severity_lines(output) == "Dockerfile:1 DL3006 warning: tag"
