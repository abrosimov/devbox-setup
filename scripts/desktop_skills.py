#!/usr/bin/env python3
"""Build the Claude Desktop (claude.ai) skill packages: one zip per skill, for upload by hand.

  desktop_skills.py check [--source DIR]
  desktop_skills.py build [--source DIR] [--out DIR]

A Desktop skill is a folder under ``roles/devbox/files/desktop_skills/<name>/`` holding a
``SKILL.md`` whose frontmatter has only ``name`` and ``description``, plus Markdown references.
It is uploaded as a zip whose root is the skill folder. The checks follow the upload rules:
``name`` lowercase letters, digits and hyphens, at most 64 characters, without the reserved
words, equal to the folder name; ``description`` non-empty, at most 1024 characters, without XML
tags. Beyond those rules these skills carry no scripts (they format text and need no tool the
Desktop sandbox may lack), and the ``SKILL.md`` stays under 500 lines.

The zips are deterministic (sorted entries, fixed timestamps) and go to ``build/desktop-skills/``
by default, which Git ignores. Exit status: 0 done, 1 a skill has problems (nothing is written).
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from typing import Final

import yaml

SOURCE: Final[Path] = Path("roles/devbox/files/desktop_skills")
OUT: Final[Path] = Path("build/desktop-skills")
NAME_RE: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9-]{1,64}$")
XML_TAG_RE: Final[re.Pattern[str]] = re.compile(r"<[A-Za-z/!?][^>]*>")
RESERVED: Final[tuple[str, ...]] = ("anthropic", "claude")
ALLOWED_KEYS: Final[frozenset[str]] = frozenset({"name", "description"})
ALLOWED_SUFFIXES: Final[frozenset[str]] = frozenset({".md"})
MAX_DESCRIPTION: Final[int] = 1024
MAX_LINES: Final[int] = 500
FIXED_TIME: Final[tuple[int, int, int, int, int, int]] = (2026, 1, 1, 0, 0, 0)
FRONTMATTER_RE: Final[re.Pattern[str]] = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def find_skills(source: Path) -> list[Path]:
    return sorted(path for path in source.iterdir() if path.is_dir())


def _frontmatter(text: str) -> tuple[dict[str, str] | None, str | None]:
    match = FRONTMATTER_RE.match(text)
    if match is None:
        return None, "SKILL.md must start with a YAML frontmatter between --- lines"
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as err:
        return None, f"the frontmatter is not YAML: {err}"
    if not isinstance(data, dict) or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in data.items()
    ):
        return None, "the frontmatter must map names to text"
    return {str(key): str(value) for key, value in data.items()}, None


def _name_problems(name: str, folder: str) -> list[str]:
    problems: list[str] = []
    if not NAME_RE.match(name):
        problems.append(f"name {name!r} must be 1-64 lowercase letters, digits and hyphens")
    if any(word in name for word in RESERVED):
        problems.append(f"name {name!r} contains a reserved word ({', '.join(RESERVED)})")
    if name != folder:
        problems.append(f"name {name!r} must equal the folder name {folder!r}")
    return problems


def _description_problems(description: str) -> list[str]:
    problems: list[str] = []
    if not description.strip():
        problems.append("description is empty")
    if len(description) > MAX_DESCRIPTION:
        problems.append(f"description has {len(description)} characters, at most 1024 allowed")
    if XML_TAG_RE.search(description):
        problems.append("description must not contain XML tags")
    return problems


def check(skill: Path) -> list[str]:
    """Every reason the folder cannot be uploaded as a Desktop skill; empty when it can."""
    manifest = skill / "SKILL.md"
    if not manifest.is_file():
        return [f"{skill.name}: SKILL.md is missing"]
    text = manifest.read_text(encoding="utf-8")
    data, error = _frontmatter(text)
    if data is None:
        return [f"{skill.name}: {error}"]
    problems: list[str] = []
    extra = sorted(set(data) - ALLOWED_KEYS)
    if extra:
        problems.append(f"frontmatter may hold only name and description, not {', '.join(extra)}")
    problems += _name_problems(data.get("name", ""), skill.name)
    problems += _description_problems(data.get("description", ""))
    if len(text.splitlines()) > MAX_LINES:
        problems.append(f"SKILL.md has {len(text.splitlines())} lines, keep it under 500")
    for path in sorted(skill.rglob("*")):
        if path.is_file() and path.suffix not in ALLOWED_SUFFIXES:
            problems.append(f"{path.relative_to(skill)}: only Markdown files belong in the package")
    return [f"{skill.name}: {problem}" for problem in problems]


def build(skill: Path, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{skill.name}.zip"
    files = sorted(path for path in skill.rglob("*") if path.is_file())
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            name = f"{skill.name}/{path.relative_to(skill).as_posix()}"
            entry = zipfile.ZipInfo(name, FIXED_TIME)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, path.read_bytes())
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("command", choices=("check", "build"))
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    skills = find_skills(args.source)
    problems = [problem for skill in skills for problem in check(skill)]
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    for skill in skills:
        if args.command == "build":
            print(build(skill, args.out))
        else:
            print(f"{skill.name}: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
