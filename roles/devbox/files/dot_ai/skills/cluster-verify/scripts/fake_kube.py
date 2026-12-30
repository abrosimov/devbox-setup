"""Stand-ins for the cluster-verify tests: recorded kubectl and helm output, a fake prober."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    import pytest

HERE = Path(__file__).parent
KUBE = HERE / "testdata" / "kube"
SKILLS = HERE.parents[1]
PROFILE = SKILLS / "delivery-profile" / "scripts" / "testdata" / "acme.yaml"
type Answer = str | Exception | list[str | Exception]


def recorded(name: str) -> str:
    return (KUBE / name).read_text(encoding="utf-8")


def recorded_json(name: str) -> dict:
    return json.loads(recorded(name))


class FakeKube:
    """Answers kubectl and helm calls from a table keyed by the joined arguments.

    A list answers successive calls of the same command, its last answer repeating.
    """

    def __init__(
        self,
        kubectl: dict[str, Answer] | None = None,
        helm: dict[str, Answer] | None = None,
    ) -> None:
        self.kubectl_answers = kubectl or {}
        self.helm_answers = helm or {}
        self.calls: list[tuple[Literal["kubectl", "helm"], list[str]]] = []

    @staticmethod
    def _answer(table: dict[str, Answer], tool: str, args: list[str]) -> str:
        key = " ".join(args)
        if key not in table:
            msg = f"unexpected {tool} call: {key}"
            raise AssertionError(msg)
        answer = table[key]
        if isinstance(answer, list):
            answer = answer.pop(0) if len(answer) > 1 else answer[0]
        if isinstance(answer, Exception):
            raise answer
        return answer

    def kubectl(self, args: list[str]) -> str:
        self.calls.append(("kubectl", args))
        return self._answer(self.kubectl_answers, "kubectl", args)

    def helm(self, args: list[str]) -> str:
        self.calls.append(("helm", args))
        return self._answer(self.helm_answers, "helm", args)


class FakeForge:
    """A glab stand-in: recorded GitLab answers for reads; any write fails the test."""

    def __init__(self, reads: dict[str, str | list[str]]) -> None:
        # A list answers successive calls of the same read, the last answer repeating.
        self.reads = reads
        self.calls: list[str] = []

    def read(self, argv: list[str]) -> str:
        key = " ".join(argv)
        self.calls.append(key)
        if key not in self.reads:
            msg = f"unexpected glab read: {key}"
            raise AssertionError(msg)
        answer = self.reads[key]
        if isinstance(answer, list):
            return answer.pop(0) if len(answer) > 1 else answer[0]
        return answer

    def write(self, argv: list[str]) -> str:
        msg = f"cluster-verify must not write to the forge: {' '.join(argv)}"
        raise AssertionError(msg)


def recorded_gitlab(name: str) -> str:
    return (HERE / "testdata" / "gitlab" / name).read_text(encoding="utf-8")


class FakeProber:
    """Answers probe GETs by path; records which pod and port were asked."""

    def __init__(self, answers: dict[str, int | Exception]) -> None:
        self.answers = answers
        self.calls: list[tuple[str, int, str]] = []

    def get(self, pod: str, port: int, path: str) -> int:
        self.calls.append((pod, port, path))
        answer = self.answers[path]
        if isinstance(answer, Exception):
            raise answer
        return answer


def install_profile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the reference profile the only one, with the workspace root under ``tmp_path``."""
    profiles = tmp_path / "profiles"
    profiles.mkdir()
    shutil.copy(PROFILE, profiles / "acme.yaml")
    monkeypatch.setenv("DELIVERY_PROFILE_DIR", str(profiles))
    monkeypatch.setenv("AION_AUTOPOIESEON", str(tmp_path / "work"))
    monkeypatch.delenv("DELIVERY_PROFILE", raising=False)
