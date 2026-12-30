"""A glab stand-in for the tests: recorded GitLab responses for reads, a log of writes."""

from __future__ import annotations

from pathlib import Path

GITLAB = Path(__file__).parent / "testdata" / "gitlab"


def recorded(name: str) -> str:
    return (GITLAB / name).read_text(encoding="utf-8")


class FakeGlab:
    def __init__(self, reads: dict[str, str], writes: dict[str, str] | None = None) -> None:
        self.reads = reads
        self.write_outputs = writes or {}
        self.calls: list[tuple[str, list[str]]] = []

    def read(self, argv: list[str]) -> str:
        self.calls.append(("read", argv))
        key = " ".join(argv)
        if key not in self.reads:
            msg = f"unexpected read: {key}"
            raise AssertionError(msg)
        return self.reads[key]

    def write(self, argv: list[str]) -> str:
        self.calls.append(("write", argv))
        key = " ".join(argv)
        for prefix, output in self.write_outputs.items():
            if key.startswith(prefix):
                return output
        return ""

    def writes(self) -> list[list[str]]:
        return [argv for kind, argv in self.calls if kind == "write"]
