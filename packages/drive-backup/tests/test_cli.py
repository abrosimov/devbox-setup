from __future__ import annotations

import fcntl
import json
from pathlib import Path

import pytest

from drive_backup import cli

type JsonValue = bool | int | float | str | list[JsonValue] | dict[str, JsonValue] | None
type Entry = dict[str, JsonValue]


@pytest.fixture
def env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "Work"))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.delenv("XDG_STATE_HOME", raising=False)
    return tmp_path


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def _inbox(home: Path) -> Path:
    return home / ".local/state/inbox"


def _entries(home: Path) -> list[Entry]:
    directory = _inbox(home)
    if not directory.is_dir():
        return []
    return [json.loads(path.read_text()) for path in sorted(directory.glob("*.json"))]


def test_check_config_prints_plan(env: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _write(
        env / ".config/drive-backup/config.toml",
        '[[dir]]\nname = "claude"\npath = "~/.claude"\n',
    )
    assert cli.main(["check-config"]) == cli.EXIT_OK
    out = capsys.readouterr().out
    assert f"repo_dir: {env}/Work/drive/base  (missing)" in out
    assert "remote: origin\nbranch: (default branch of the remote)\n" in out
    assert f"- claude: {env}/.claude  (missing)" in out
    assert not _inbox(env).exists()


def test_bad_config_exits_2_and_leaves_a_config_entry(
    env: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["run"]) == cli.EXIT_CONFIG

    assert "config file not found" in capsys.readouterr().err
    (entry,) = _entries(env)
    assert entry["source"] == "drive-backup"
    assert entry["key"] == "config"
    assert entry["severity"] == "critical"
    assert entry["title"] == "drive-backup: bad config"
    assert isinstance(entry["body"], str)
    assert "config file not found" in entry["body"]
    assert entry["log"] is None
    assert entry["count"] == 1


def test_check_config_with_a_bad_config_leaves_no_entry(
    env: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["check-config"]) == cli.EXIT_CONFIG

    assert "config file not found" in capsys.readouterr().err
    assert not _inbox(env).exists()


def test_a_bad_config_reported_twice_is_one_entry_counted_twice(env: Path) -> None:
    cli.main(["run"])
    cli.main(["run"])

    (entry,) = _entries(env)
    assert entry["count"] == 2


def test_run_requires_profile(
    env: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("MNEMOSYNE_PERISTASEOS", raising=False)
    cfg = _write(env / "c.toml", '[[dir]]\nname = "c"\npath = "~/.c"\n')
    assert cli.main(["--config", str(cfg), "run"]) == cli.EXIT_CONFIG
    assert "MNEMOSYNE_PERISTASEOS" in capsys.readouterr().err
    assert not _inbox(env).exists()


def test_run_reports_failure_with_a_critical_entry_carrying_the_error(
    env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MNEMOSYNE_PERISTASEOS", "work")
    cfg = _write(env / "c.toml", '[[dir]]\nname = "c"\npath = "~/.c"\n')

    assert cli.main(["--config", str(cfg), "run"]) == cli.EXIT_FAILED

    (entry,) = _entries(env)
    assert entry["source"] == "drive-backup"
    assert entry["key"] == "run"
    assert entry["severity"] == "critical"
    assert entry["title"] == "drive-backup failed"
    assert isinstance(entry["body"], str)
    assert str(env / "Work/drive/base") in entry["body"]
    assert entry["log"] is None


def test_a_repeated_failed_run_is_one_entry_counted_twice(
    env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MNEMOSYNE_PERISTASEOS", "work")
    cfg = _write(env / "c.toml", '[[dir]]\nname = "c"\npath = "~/.c"\n')

    cli.main(["--config", str(cfg), "run"])
    cli.main(["--config", str(cfg), "run"])

    (entry,) = _entries(env)
    assert entry["count"] == 2


def test_a_run_that_cannot_write_its_entry_keeps_its_exit_code_and_says_why(
    env: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("MNEMOSYNE_PERISTASEOS", "work")
    cfg = _write(env / "c.toml", '[[dir]]\nname = "c"\npath = "~/.c"\n')
    _inbox(env).parent.mkdir(parents=True)
    _inbox(env).write_text("a file where the inbox directory should be")

    code = cli.main(["--config", str(cfg), "run"])

    assert code == cli.EXIT_FAILED
    assert f"drive-backup: inbox entry in {_inbox(env)} failed:" in capsys.readouterr().err


def test_a_bad_config_that_cannot_be_reported_still_exits_2(
    env: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _inbox(env).parent.mkdir(parents=True)
    _inbox(env).write_text("a file where the inbox directory should be")

    code = cli.main(["run"])

    err = capsys.readouterr().err
    assert code == cli.EXIT_CONFIG
    assert "config file not found" in err
    assert f"inbox entry in {_inbox(env)} failed" in err


def test_a_run_that_is_locked_out_leaves_no_entry(
    env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MNEMOSYNE_PERISTASEOS", "work")
    cfg = _write(env / "c.toml", '[[dir]]\nname = "c"\npath = "~/.c"\n')
    lock = env / ".local/state/drive-backup/run.lock"
    lock.parent.mkdir(parents=True)
    with lock.open("a") as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)

        code = cli.main(["--config", str(cfg), "run"])

    assert code == cli.EXIT_LOCKED
    assert not _inbox(env).exists()


def test_the_entry_goes_to_the_inbox_under_the_home_of_the_run(
    env: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = env / "other-home"
    other.mkdir()
    monkeypatch.setenv("HOME", str(other))

    cli.main(["run"])

    assert len(_entries(other)) == 1
    assert not _inbox(env).exists()


def test_run_accepts_legacy_no_defer_option(env: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MNEMOSYNE_PERISTASEOS", "work")
    cfg = _write(env / "c.toml", '[[dir]]\nname = "c"\npath = "~/.c"\n')
    assert cli.main(["--config", str(cfg), "run", "--no-defer"]) == cli.EXIT_FAILED
