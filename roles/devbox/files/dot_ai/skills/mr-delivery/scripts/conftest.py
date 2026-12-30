"""The ticket folder and delivery profile shared by the mr-delivery tests."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

SKILLS = Path(__file__).parents[2]
PROFILE = SKILLS / "delivery-profile" / "scripts" / "testdata" / "acme.yaml"


@pytest.fixture
def ticket(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(PROFILE, profiles / "acme.yaml")
    monkeypatch.setenv("DELIVERY_PROFILE_DIR", str(profiles))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.setenv("DELIVERY_GATE_STATE_DIR", str(tmp_path / "gate-state"))
    monkeypatch.delenv("DELIVERY_PROFILE", raising=False)
    folder = tmp_path / "work" / "acme-notes" / "Projects" / "Releases" / "Release-1.2" / "SHOP-42"
    folder.mkdir(parents=True)
    (folder / "SHOP-42.md").write_text("# note\n", encoding="utf-8")
    return folder
