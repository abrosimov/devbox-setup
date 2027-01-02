from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import ticket_dir as td

PROFILE = Path(__file__).parents[2] / "delivery-profile" / "scripts" / "testdata" / "acme.yaml"


@pytest.fixture
def vault(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(PROFILE, profiles / "acme.yaml")
    monkeypatch.setenv("DELIVERY_PROFILE_DIR", str(profiles))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.delenv("DELIVERY_PROFILE", raising=False)
    root = tmp_path / "work" / "acme-notes"
    tasks = root / "Projects" / "Releases" / "Release-1.2" / "Tasks"
    (tasks / "SHOP-7").mkdir(parents=True)
    (tasks / "SHOP-7" / "SHOP-7.md").write_text("# folder note\n", encoding="utf-8")
    (tasks / "SHOP-7" / "SHOP-7 plan.md").write_text("plan\n", encoding="utf-8")
    (tasks / "SHOP-8.md").write_text("# file note\n", encoding="utf-8")
    (tasks / "SHOP-8 backport plan.md").write_text("companion\n", encoding="utf-8")
    (tasks / "SHOP-80.md").write_text("# another ticket\n", encoding="utf-8")
    bugs = root / "Projects" / "Releases" / "Release-1.3" / "Bugs"
    bugs.mkdir(parents=True)
    (bugs / "SHOP-9.md").write_text("one\n", encoding="utf-8")
    (tasks / "SHOP-9.md").write_text("two\n", encoding="utf-8")
    trash = root / "Projects" / "Releases" / ".trash"
    trash.mkdir()
    (trash / "SHOP-10.md").write_text("deleted\n", encoding="utf-8")
    outside = root / "Projects" / "Programming"
    outside.mkdir(parents=True)
    (outside / "SHOP-11.md").write_text("outside the search roots\n", encoding="utf-8")
    return root


def _tasks(vault: Path) -> Path:
    return vault / "Projects" / "Releases" / "Release-1.2" / "Tasks"


def test_folder_layout(vault: Path) -> None:
    found = td.find_ticket(td.load_profile(), "SHOP-7")
    assert found.layout == "folder"
    assert found.note == _tasks(vault) / "SHOP-7" / "SHOP-7.md"
    assert found.ticket_dir == _tasks(vault) / "SHOP-7"
    assert found.delivery_dir() == _tasks(vault) / "SHOP-7" / "delivery"


def test_file_layout_lists_companions(vault: Path) -> None:
    found = td.find_ticket(td.load_profile(), "SHOP-8")
    assert found.layout == "file"
    assert found.note == _tasks(vault) / "SHOP-8.md"
    assert found.ticket_dir is None
    assert found.companions == (_tasks(vault) / "SHOP-8 backport plan.md",)
    with pytest.raises(td.TicketDirError, match="single file"):
        found.delivery_dir()


@pytest.mark.usefixtures("vault")
def test_missing_ticket() -> None:
    found = td.find_ticket(td.load_profile(), "SHOP-1")
    assert found.layout == "missing"
    assert found.note is None


@pytest.mark.usefixtures("vault")
@pytest.mark.parametrize("key", ["SHOP-10", "SHOP-11"])
def test_hidden_and_outside_notes_are_not_found(key: str) -> None:
    assert td.find_ticket(td.load_profile(), key).layout == "missing"


@pytest.mark.usefixtures("vault")
def test_duplicate_notes_are_an_error() -> None:
    with pytest.raises(td.TicketDirError, match="SHOP-9"):
        td.find_ticket(td.load_profile(), "SHOP-9")


@pytest.mark.usefixtures("vault")
def test_key_must_belong_to_a_profile_project() -> None:
    with pytest.raises(td.TicketDirError, match="WEB-1"):
        td.find_ticket(td.load_profile(), "WEB-1")


def test_convert_moves_the_note_and_its_companions(vault: Path) -> None:
    profile = td.load_profile()
    converted = td.convert(td.find_ticket(profile, "SHOP-8"))
    folder = _tasks(vault) / "SHOP-8"
    assert converted.layout == "folder"
    assert converted.note == folder / "SHOP-8.md"
    assert (folder / "SHOP-8 backport plan.md").read_text(encoding="utf-8") == "companion\n"
    assert not (_tasks(vault) / "SHOP-8.md").exists()
    assert (_tasks(vault) / "SHOP-80.md").exists()
    assert td.find_ticket(profile, "SHOP-8").layout == "folder"


@pytest.mark.usefixtures("vault")
def test_convert_refuses_a_folder_note() -> None:
    with pytest.raises(td.TicketDirError, match="already"):
        td.convert(td.find_ticket(td.load_profile(), "SHOP-7"))


def test_cli_find_prints_json(vault: Path, capsys) -> None:
    assert td.main(["find", "SHOP-8"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["layout"] == "file"
    assert out["companions"] == [str(_tasks(vault) / "SHOP-8 backport plan.md")]


def test_cli_convert_needs_yes(vault: Path, capsys) -> None:
    assert td.main(["convert", "SHOP-8"]) == 2
    assert "--yes" in capsys.readouterr().err
    assert (_tasks(vault) / "SHOP-8.md").exists()
    assert td.main(["convert", "SHOP-8", "--yes"]) == 0


@pytest.mark.usefixtures("vault")
def test_cli_duplicate_exits_2(capsys) -> None:
    assert td.main(["find", "SHOP-9"]) == 2
    assert "SHOP-9" in capsys.readouterr().err
