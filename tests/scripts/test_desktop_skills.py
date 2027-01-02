from __future__ import annotations

import zipfile
from pathlib import Path

import desktop_skills as ds
import pytest

REPO = Path(__file__).resolve().parents[2]

GOOD = """---
name: example-text
description: >
  Formats pasted notes into a report. Use when asked to write one up.
---

# Example

Body.
"""


def _skill(root: Path, name: str = "example-text", text: str = GOOD) -> Path:
    directory = root / name
    directory.mkdir(parents=True)
    (directory / "SKILL.md").write_text(text, encoding="utf-8")
    return directory


def test_the_repository_skills_are_valid() -> None:
    skills = ds.find_skills(REPO / ds.SOURCE)
    assert [skill.name for skill in skills] == ["verification-report-text"]
    for skill in skills:
        assert ds.check(skill) == []


def test_a_build_zips_the_folder_at_the_root(tmp_path: Path) -> None:
    source = tmp_path / "src"
    skill = _skill(source)
    (skill / "references").mkdir()
    (skill / "references" / "style.md").write_text("# Style\n", encoding="utf-8")
    assert ds.main(["build", "--source", str(source), "--out", str(tmp_path / "out")]) == 0
    with zipfile.ZipFile(tmp_path / "out" / "example-text.zip") as archive:
        assert archive.namelist() == [
            "example-text/SKILL.md",
            "example-text/references/style.md",
        ]


def test_two_builds_give_the_same_bytes(tmp_path: Path) -> None:
    source = tmp_path / "src"
    _skill(source)
    ds.main(["build", "--source", str(source), "--out", str(tmp_path / "a")])
    ds.main(["build", "--source", str(source), "--out", str(tmp_path / "b")])
    first = (tmp_path / "a" / "example-text.zip").read_bytes()
    assert first == (tmp_path / "b" / "example-text.zip").read_bytes()


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        (GOOD.replace("name: example-text", "name: other-text"), "folder"),
        (GOOD.replace("name: example-text", "name: Example_Text"), "lowercase"),
        (GOOD.replace("---\n\n#", "allowed-tools: Bash\n---\n\n#"), "allowed-tools"),
        (GOOD.replace("Formats", "Formats <b>"), "XML"),
        (GOOD.replace("  Formats pasted", "  " + "x" * 1100), "1024"),
        ("# No frontmatter\n", "frontmatter"),
    ],
)
def test_problems_are_reported(tmp_path: Path, text: str, problem: str) -> None:
    skill = _skill(tmp_path, text=text)
    found = ds.check(skill)
    assert any(problem in item for item in found), found


def test_a_reserved_word_in_the_name_is_refused(tmp_path: Path) -> None:
    skill = _skill(tmp_path, name="claude-text", text=GOOD.replace("example-text", "claude-text"))
    assert any("reserved" in item for item in ds.check(skill))


def test_scripts_are_refused(tmp_path: Path) -> None:
    skill = _skill(tmp_path)
    (skill / "run.py").write_text("print(1)\n", encoding="utf-8")
    assert any("run.py" in item for item in ds.check(skill))


def test_a_long_body_is_refused(tmp_path: Path) -> None:
    skill = _skill(tmp_path, text=GOOD + "line\n" * 600)
    assert any("500" in item for item in ds.check(skill))


def test_a_build_with_problems_writes_nothing(tmp_path: Path, capsys) -> None:
    source = tmp_path / "src"
    _skill(source, text="# No frontmatter\n")
    assert ds.main(["build", "--source", str(source), "--out", str(tmp_path / "out")]) == 1
    assert not (tmp_path / "out").exists()
    assert "frontmatter" in capsys.readouterr().err
