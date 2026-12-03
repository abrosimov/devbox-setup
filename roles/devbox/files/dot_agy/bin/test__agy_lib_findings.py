from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _agy_lib import findings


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


def test_relative_paths_are_resolved_against_the_given_directory(tmp_path: Path) -> None:
    parsed = findings.parse_located_lines("pkg/b.go:7:2: issue", tmp_path)

    assert parsed[0].path == (tmp_path / "pkg" / "b.go").resolve()


def test_absolute_paths_are_kept(tmp_path: Path) -> None:
    absolute = tmp_path / "x" / "a.py"

    parsed = findings.parse_located_lines(f"{absolute}:1:1: issue", Path("/elsewhere"))

    assert parsed[0].path == absolute.resolve()


def test_parse_with_uses_the_pattern_it_is_given(tmp_path: Path) -> None:
    pattern = re.compile(r"^(?P<path>\S+) @(?P<line>\d+) (?P<message>.+)$")

    parsed = findings.parse_with(pattern, "a.py @9 something broke\nnoise", tmp_path)

    assert parsed == [
        findings.Finding(path=(tmp_path / "a.py").resolve(), line=9, message="something broke"),
    ]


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

    assert [(item.path.name, item.line, item.message) for item in parsed] == [
        ("a.ts", 2, "error No var. (no-var)"),
        ("compose.yml", 6, "warning Quote. (r)"),
    ]


@pytest.mark.parametrize(
    ("severity", "label"),
    [(1, "warning"), (2, "error"), (3, ""), (0, "")],
)
def test_numeric_severity_is_named_when_it_is_known(
    tmp_path: Path,
    severity: int,
    label: str,
) -> None:
    output = json.dumps(
        [{"filePath": "a.ts", "messages": [{"severity": severity, "message": "m", "line": 1}]}],
    )

    parsed = findings.parse_json_report(output, tmp_path)

    assert parsed[0].message == f"{label} m".strip()


def test_severity_name_wins_over_the_numeric_level(tmp_path: Path) -> None:
    output = json.dumps(
        [
            {
                "filePath": "a.ts",
                "messages": [{"type": "info", "severity": 2, "message": "m", "line": 1}],
            },
        ],
    )

    assert findings.parse_json_report(output, tmp_path)[0].message == "info m"


@pytest.mark.parametrize(
    "output",
    [
        "not json",
        '{"a": 1}',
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
def test_json_report_tolerates_garbage(tmp_path: Path, output: str) -> None:
    assert findings.parse_json_report(output, tmp_path) == []


def test_json_report_survives_unusable_severity_values(tmp_path: Path) -> None:
    output = json.dumps(
        [
            {
                "filePath": "a.ts",
                "messages": [
                    {"severity": [2], "type": ["x"], "ruleId": 5, "message": "m", "line": 1},
                ],
            },
        ],
    )

    assert [item.message for item in findings.parse_json_report(output, tmp_path)] == ["m"]


def test_hadolint_low_severity_findings_are_dropped_and_others_kept(tmp_path: Path) -> None:
    parsed = findings.parse_located_lines(
        "Dockerfile:1 DL3006 warning: tag\n"
        "Dockerfile:2 DL3015 info: x\n"
        "Dockerfile:3 X style: y\n"
        "Dockerfile:4 DL3000 error: z\n",
        tmp_path,
    )

    kept = findings.drop_hadolint_low_severity(parsed)

    assert [item.line for item in kept] == [1, 4]


def test_is_near_is_symmetric_around_a_changed_line() -> None:
    assert findings.is_near(75, frozenset({100}), 25)
    assert findings.is_near(100, frozenset({100}), 25)
    assert findings.is_near(125, frozenset({100}), 25)
    assert not findings.is_near(74, frozenset({100}), 25)
    assert not findings.is_near(126, frozenset({100}), 25)


def test_is_near_measures_from_the_nearest_of_several_changed_lines() -> None:
    changed = frozenset({10, 60})

    assert findings.is_near(35, changed, 25)
    assert findings.is_near(85, changed, 25)
    assert not findings.is_near(86, changed, 25)


def test_is_near_with_no_changed_lines_is_never_near() -> None:
    assert not findings.is_near(1, frozenset(), 25)


def test_is_near_treats_none_as_a_wholly_changed_file() -> None:
    assert findings.is_near(10_000, None, 25)


def test_is_near_with_radius_zero_means_exactly_the_changed_lines() -> None:
    assert findings.is_near(5, frozenset({5}), 0)
    assert not findings.is_near(6, frozenset({5}), 0)
