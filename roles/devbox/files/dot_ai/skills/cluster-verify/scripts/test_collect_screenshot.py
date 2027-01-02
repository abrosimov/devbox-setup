from __future__ import annotations

import os
import time
from typing import TYPE_CHECKING

import collect_screenshot as cs

if TYPE_CHECKING:
    from pathlib import Path


def _shot(directory: Path, name: str, age_seconds: float, content: bytes = b"png") -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(content)
    stamp = time.time() - age_seconds
    os.utime(path, (stamp, stamp))
    return path


def test_the_newest_screenshot_is_copied_under_the_evidence_name(tmp_path: Path, capsys) -> None:
    source, evidence = tmp_path / "out", tmp_path / "evidence"
    _shot(source, "page-1.png", 120, b"old")
    _shot(source, "page-2.png", 5, b"new")
    _shot(source, "storage-state-3.json", 1)
    argv = ["03-workspace-list.png", "--into", str(evidence), "--source", str(source)]
    assert cs.main(argv) == 0
    assert (evidence / "03-workspace-list.png").read_bytes() == b"new"
    assert (source / "page-2.png").is_file()
    assert "03-workspace-list.png" in capsys.readouterr().out


def test_the_evidence_name_keeps_the_image_format(tmp_path: Path, capsys) -> None:
    source = tmp_path / "out"
    _shot(source, "page-1.jpeg", 1)
    argv = ["03-list.png", "--into", str(tmp_path / "e"), "--source", str(source)]
    assert cs.main(argv) == 2
    assert ".jpeg" in capsys.readouterr().err


def test_a_stale_screenshot_is_refused(tmp_path: Path, capsys) -> None:
    source = tmp_path / "out"
    _shot(source, "page-1.png", 3600)
    argv = ["03-list.png", "--into", str(tmp_path / "e"), "--source", str(source)]
    assert cs.main(argv) == 2
    assert "minutes" in capsys.readouterr().err


def test_no_screenshot_is_reported(tmp_path: Path, capsys) -> None:
    argv = ["03-list.png", "--into", str(tmp_path / "e"), "--source", str(tmp_path / "none")]
    assert cs.main(argv) == 2
    assert "no screenshot" in capsys.readouterr().err


def test_a_name_with_a_directory_is_refused(tmp_path: Path, capsys) -> None:
    source = tmp_path / "out"
    _shot(source, "page-1.png", 1)
    argv = ["../x.png", "--into", str(tmp_path / "e"), "--source", str(source)]
    assert cs.main(argv) == 2
    assert "file name" in capsys.readouterr().err
