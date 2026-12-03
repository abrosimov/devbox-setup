from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NoReturn, Unpack

import pytest
from behaviour_evals.model import SetupError
from behaviour_evals.refs import materialise, resolve_commit

if TYPE_CHECKING:
    from pathlib import Path

    from behaviour_eval_fixtures import RunKwargs

REAL_RUN = subprocess.run
GIT_LIMIT_SECONDS = 120


def git(repo: Path, *arguments: str) -> str:
    finished = REAL_RUN(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@localhost",
            "-c",
            "commit.gpgsign=false",
            *arguments,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return finished.stdout.strip()


@dataclass
class HangingGit:
    timeouts: list[float | None] = field(default_factory=list)
    expired: list[subprocess.TimeoutExpired] = field(default_factory=list)

    def __call__(self, argv: list[str], **kwargs: Unpack[RunKwargs]) -> NoReturn:
        self.timeouts.append(kwargs.get("timeout"))
        expired = subprocess.TimeoutExpired(argv, GIT_LIMIT_SECONDS)
        self.expired.append(expired)
        raise expired


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    (root / "tracked.txt").write_text("committed content\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "initial")
    return root


class TestResolveCommit:
    def test_a_ref_resolves_to_the_commit_it_names(self, repo: Path) -> None:
        assert resolve_commit(repo, "HEAD") == git(repo, "rev-parse", "HEAD")
        assert resolve_commit(repo, "main") == git(repo, "rev-parse", "HEAD")

    def test_a_ref_that_names_no_commit_is_a_setup_error(self, repo: Path) -> None:
        with pytest.raises(SetupError, match="'no-such-ref' does not name a commit"):
            resolve_commit(repo, "no-such-ref")

    def test_a_git_that_never_answers_is_a_setup_error_naming_the_ref_and_the_repository(
        self, repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        hanging = HangingGit()
        monkeypatch.setattr(subprocess, "run", hanging)

        with pytest.raises(SetupError) as raised:
            resolve_commit(repo, "HEAD")

        message = str(raised.value)
        assert "git rev-parse 'HEAD' did not finish within 120s" in message
        assert str(repo) in message
        assert "does not name a commit" not in message
        assert raised.value.__cause__ is hanging.expired[0]
        assert hanging.timeouts == [float(GIT_LIMIT_SECONDS)]


class TestMaterialise:
    def test_the_commit_is_unpacked_into_the_destination(self, repo: Path, tmp_path: Path) -> None:
        commit = git(repo, "rev-parse", "HEAD")
        (repo / "tracked.txt").write_text("uncommitted edit\n", encoding="utf-8")

        destination = materialise(repo, commit, tmp_path / "ref")

        assert destination == tmp_path / "ref"
        assert (destination / "tracked.txt").read_text(encoding="utf-8") == "committed content\n"

    def test_an_unknown_commit_is_a_setup_error_and_the_destination_is_not_created(
        self, repo: Path, tmp_path: Path
    ) -> None:
        unknown = "0" * 40

        with pytest.raises(SetupError, match=f"git archive {unknown} failed"):
            materialise(repo, unknown, tmp_path / "ref")

        assert not (tmp_path / "ref").exists()

    def test_a_git_that_never_answers_is_a_setup_error_and_the_destination_is_not_created(
        self, repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        commit = git(repo, "rev-parse", "HEAD")
        hanging = HangingGit()
        monkeypatch.setattr(subprocess, "run", hanging)

        with pytest.raises(SetupError) as raised:
            materialise(repo, commit, tmp_path / "ref")

        message = str(raised.value)
        assert f"git archive {commit} did not finish within 120s" in message
        assert str(repo) in message
        assert f"git archive {commit} failed" not in message
        assert raised.value.__cause__ is hanging.expired[0]
        assert hanging.timeouts == [float(GIT_LIMIT_SECONDS)]
        assert not (tmp_path / "ref").exists()
