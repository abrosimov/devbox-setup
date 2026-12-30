"""The scenario-tool template keeps the contract evidence_merge.py reads."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import evidence_merge as em
import pytest

if TYPE_CHECKING:
    from types import ModuleType

TEMPLATE = Path(__file__).parents[1] / "templates" / "scenario-tool"
BASE = "https://app.example.com"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("scenario_tool_template", TEMPLATE / "main.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def tool() -> ModuleType:
    return _load()


BEARER = "a-bearer-token"


def _context(tool: ModuleType, answers: dict[str, tuple[int, str]], token: str | None = BEARER):
    def get(url: str, headers: dict[str, str]):
        path = url.removeprefix(BASE)
        # The anonymous scenario must not send the token; the others must.
        assert ("Authorization" in headers) == (path != "/api/internal/v1/clusters" and bool(token))
        status, body = answers[path]
        return tool.Reply(status, body)

    return tool.Context(BASE, token, Path(), get=get)


def test_lines_validate_against_the_merge_contract(tool: ModuleType, capsys) -> None:
    ctx = _context(
        tool,
        {
            "/api/internal/v1/clusters": (404, ""),
            "/api/v3/workspaces": (200, json.dumps({"items": [{}, {}]})),
        },
    )
    assert tool.main(["--base-url", BASE], ctx=ctx) == 0
    lines = em.read_lines(capsys.readouterr().out)
    assert [(line.id, line.status) for line in lines] == [
        ("anonymous-refused", "PASS"),
        ("workspaces-with-token", "PASS"),
    ]
    assert "`2` workspaces" in (lines[1].observed or "")


def test_a_missing_token_blocks_instead_of_failing(tool: ModuleType, capsys) -> None:
    ctx = _context(tool, {"/api/internal/v1/clusters": (404, "")}, token=None)
    assert tool.main(["--base-url", BASE], ctx=ctx) == tool.BLOCKED_EXIT
    lines = em.read_lines(capsys.readouterr().out)
    assert lines[1].status == "BLOCKED"
    assert "token" in (lines[1].reason or "")


def test_an_unmet_criterion_fails(tool: ModuleType, capsys) -> None:
    ctx = _context(tool, {"/api/internal/v1/clusters": (200, "[]")})
    assert tool.main(["--base-url", BASE, "--only", "anonymous-refused"], ctx=ctx) == 1
    assert em.read_lines(capsys.readouterr().out)[0].status == "FAIL"


def test_dry_run_calls_nothing(tool: ModuleType, capsys) -> None:
    assert tool.main(["--base-url", BASE, "--dry-run"], ctx=_context(tool, {})) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "would run anonymous-refused" in captured.err


def test_the_copyable_test_passes_against_the_template(
    tool: ModuleType, capsys, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "main", tool)
    path = TEMPLATE / "test_main.py.template"
    loader = importlib.machinery.SourceFileLoader("scenario_tool_template_test", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    tests = [name for name in dir(module) if name.startswith("test_")]
    assert len(tests) == 2
    for name in tests:
        getattr(module, name)(capsys)
        capsys.readouterr()


def test_manifest_follows_the_catalogue_fields() -> None:
    manifest = json.loads((TEMPLATE / "tool.json").read_text(encoding="utf-8"))
    required = {"slug", "title", "purpose", "use_when", "status", "language", "run", "test"}
    assert required <= set(manifest)
    assert manifest["language"] == "python"
