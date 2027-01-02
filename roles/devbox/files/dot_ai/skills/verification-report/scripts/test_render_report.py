from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
import render_report as rr

if TYPE_CHECKING:
    from types import ModuleType

HERE = Path(__file__).parent
EVIDENCE = HERE / "testdata" / "evidence.json"
CHECKER = HERE.parents[1] / "jira-text" / "scripts" / "check_jira_text.py"


@pytest.fixture(scope="module")
def checker() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_jira_text", CHECKER)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _data() -> dict:
    return json.loads(EVIDENCE.read_text(encoding="utf-8"))


def _evidence(data: dict | None = None) -> rr.Evidence:
    return rr.Evidence.model_validate(data or _data())


def _findings(checker: ModuleType, text: str, *, allow_code_links: bool) -> list:
    return checker.check_text(
        "report.md",
        text,
        whole=True,
        label_patterns=list(checker.DEFAULT_LABEL_PATTERNS),
        allow_code_links=allow_code_links,
        document=False,
    )


# --- schema ----------------------------------------------------------------------------------


def test_fixture_is_valid() -> None:
    evidence = _evidence()
    assert [s.id for s in evidence.scenarios] == [
        "anonymous",
        "listing",
        "metrics",
        "dev-anonymous",
    ]


def test_scenario_must_name_a_known_environment() -> None:
    data = _data()
    data["scenarios"][0]["environment"] = "staging"
    with pytest.raises(ValueError, match="staging"):
        _evidence(data)


def test_scenario_ids_are_unique() -> None:
    data = _data()
    data["scenarios"][1]["id"] = "anonymous"
    with pytest.raises(ValueError, match="anonymous"):
        _evidence(data)


@pytest.mark.parametrize("status", ["PASS", "WARN", "FAIL"])
def test_observed_is_required_for_a_result(status: str) -> None:
    data = _data()
    data["scenarios"][0]["status"] = status
    del data["scenarios"][0]["observed"]
    with pytest.raises(ValueError, match="observed"):
        _evidence(data)


def test_blocked_needs_a_reason() -> None:
    data = _data()
    del data["scenarios"][2]["reason"]
    with pytest.raises(ValueError, match="reason"):
        _evidence(data)


def test_observed_is_at_most_two_sentences() -> None:
    data = _data()
    data["scenarios"][0]["observed"] = "One. Two. Three."
    with pytest.raises(ValueError, match="two sentences"):
        _evidence(data)


def test_periods_inside_code_and_numbers_are_not_sentences() -> None:
    data = _data()
    data["scenarios"][0]["observed"] = "Version `1.2.3` answered in 2.5 s. The log said `done. Ok`."
    _evidence(data)


def test_sha_must_be_hex() -> None:
    data = _data()
    data["environments"][0]["deployed"][0]["sha"] = "main"
    with pytest.raises(ValueError, match="sha"):
        _evidence(data)


def test_unknown_field_is_rejected() -> None:
    data = _data()
    data["scenarios"][0]["colour"] = "green"
    with pytest.raises(ValueError, match="colour"):
        _evidence(data)


# --- MR report -------------------------------------------------------------------------------


def test_mr_report_layout() -> None:
    report = rr.render_mr(_evidence())
    text = report.text
    assert text.startswith("## Verification\n")
    assert "### Before merge on local" in text
    assert "### After merge on dev" in text
    assert "Deployed `orders-api` at `01234567` to local (`kind-acme`) on 2026-12-01." in text
    assert (
        "Deployed `orders-api` at `89abcdef` (`dev-512`) and `web-ui` at `fedcba98` (`dev-77`) "
        "to dev (`dev.example.com`) on 2026-12-02. The deployment ran from the merged main "
        "branch." in text
    )
    assert "**Anonymous call is refused**  \nThe call returned HTTP `401`" in text
    assert "![Anonymous call refused](/uploads/0a1b2c/01-anonymous.png)" in text
    assert "**Listing with a token** (warning)  \n" in text
    assert "**Refusals are counted** (blocked)  \nNot checked: the local cluster" in text
    assert "<details><summary>Raw response</summary>\n\n```http\nHTTP/1.1 401" in text
    assert "<details><summary>helm status</summary>\n\n```\nSTATUS: deployed" in text
    assert "**Not checked**\n\n- Behaviour on the staging environment: staging is outside" in text
    assert report.warnings == []


def test_sections_follow_the_environment_order() -> None:
    text = rr.render_mr(_evidence()).text
    assert text.index("Before merge on local") < text.index("Refusals are counted")
    assert text.index("Refusals are counted") < text.index("After merge on dev")
    assert text.index("After merge on dev") < text.index("Anonymous call on dev")


def test_single_environment_has_no_subheadings() -> None:
    text = rr.render_mr(_evidence(), phase="post-merge").text
    assert text.startswith("## Verification after merge\n")
    assert "###" not in text
    assert "Anonymous call on dev" in text
    assert "Anonymous call is refused" not in text
    assert "Not checked" not in text


def test_screenshot_without_upload_is_a_warning() -> None:
    data = _data()
    del data["scenarios"][0]["artefacts"][0]["mr_url"]
    report = rr.render_mr(_evidence(data))
    assert "01-anonymous.png" not in report.text
    assert report.warnings == [
        "screenshot 01-anonymous.png of scenario anonymous has no mr_url (not uploaded)",
    ]


def test_fail_is_marked() -> None:
    data = _data()
    data["scenarios"][0]["status"] = "FAIL"
    assert "**Anonymous call is refused** (failed)  \n" in rr.render_mr(_evidence(data)).text


def test_mr_report_passes_the_jira_text_checker(checker: ModuleType) -> None:
    text = rr.render_mr(_evidence()).text
    assert _findings(checker, text, allow_code_links=True) == []


# --- Jira report -----------------------------------------------------------------------------


def test_jira_report_layout() -> None:
    text = rr.render_jira(_evidence()).text
    assert text.startswith(
        "**Verification of [SHOP-42](https://acme.atlassian.net/browse/SHOP-42)**\n",
    )
    assert "**Result:** Incomplete" in text
    assert "**1. Anonymous call is refused:** Pass. The call returned HTTP `401`" in text
    assert "**2. Listing with a token:** Pass with a warning. The call returned" in text
    assert "**3. Refusals are counted:** Blocked. Not checked: the local" in text
    assert "empty body in 12 ms. Screenshot attached: `01-anonymous.png`." in text
    assert "<details>" not in text
    assert "HTTP/1.1" not in text


def test_jira_screenshot_without_attachment_is_a_warning() -> None:
    data = _data()
    del data["scenarios"][0]["artefacts"][0]["jira_attachment"]
    report = rr.render_jira(_evidence(data))
    assert "Screenshot attached" not in report.text
    assert report.warnings == [
        "screenshot 01-anonymous.png of scenario anonymous has no jira_attachment (not attached)",
    ]


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        (["PASS"], "Pass"),
        (["PASS", "WARN"], "Pass with warnings"),
        (["PASS", "BLOCKED", "WARN"], "Incomplete"),
        (["PASS", "BLOCKED", "FAIL"], "Fail"),
    ],
)
def test_overall_result(statuses: list[rr.Status], expected: str) -> None:
    assert rr.overall(statuses) == expected


@pytest.mark.parametrize("phase", [None, "pre-merge", "post-merge"])
def test_jira_report_passes_the_jira_text_checker(
    checker: ModuleType, phase: rr.Phase | None
) -> None:
    text = rr.render_jira(_evidence(), phase=phase).text
    assert _findings(checker, text, allow_code_links=False) == []


# --- CLI -------------------------------------------------------------------------------------


def test_cli_render_writes_both_reports(tmp_path: Path, capsys) -> None:
    assert rr.main(["render", str(EVIDENCE), "--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "report.mr.md").read_text(encoding="utf-8").startswith("## Verification\n")
    assert (tmp_path / "report.jira.md").read_text(encoding="utf-8").startswith("**Verification")
    assert "report.mr.md" in capsys.readouterr().out


def test_cli_render_phase_names_the_files(tmp_path: Path) -> None:
    argv = ["render", str(EVIDENCE), "--out-dir", str(tmp_path), "--phase", "post-merge"]
    assert rr.main(argv) == 0
    assert (tmp_path / "report.mr.post-merge.md").is_file()
    assert (tmp_path / "report.jira.post-merge.md").is_file()


def test_cli_strict_fails_on_warnings(tmp_path: Path, capsys) -> None:
    data = _data()
    del data["scenarios"][0]["artefacts"][0]["mr_url"]
    evidence = tmp_path / "evidence.json"
    evidence.write_text(json.dumps(data), encoding="utf-8")
    assert rr.main(["render", str(evidence), "--out-dir", str(tmp_path), "--strict"]) == 1
    assert "no mr_url" in capsys.readouterr().err


def test_cli_validate_reports_the_field(tmp_path: Path, capsys) -> None:
    data = _data()
    del data["scenarios"][2]["reason"]
    evidence = tmp_path / "evidence.json"
    evidence.write_text(json.dumps(data), encoding="utf-8")
    assert rr.main(["validate", str(evidence)]) == 2
    assert "scenarios.2" in capsys.readouterr().err


def test_cli_schema_prints_json_schema(capsys) -> None:
    assert rr.main(["schema"]) == 0
    schema = json.loads(capsys.readouterr().out)
    assert "scenarios" in schema["properties"]
