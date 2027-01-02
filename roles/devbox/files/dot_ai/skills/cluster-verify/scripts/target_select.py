#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pydantic>=2.10", "pyyaml>=6"]
# ///
"""Choose the target and phase of each verification scenario from what it needs.

  target_select.py PLAN [--profile NAME]

PLAN is the ticket's scenarios file (YAML): ``repos?: [NAME]`` and ``scenarios: [{id, title?,
criterion?, method?, evidence?, needs?, gpus?, phase?}]`` with needs drawn from gpu, real-idp,
multi-node and data, and method from api-tool, browser, integration-tests and cluster-check.
Each scenario goes to the first target that offers every need, pre-merge targets before
post-merge ones and in profile order otherwise; ``phase`` pins it to one phase. A ``gpu`` need
is met by a ``gpu`` target, or by a ``gpu-maybe`` one after gpu_probe.py finds ``gpus``
(default 1) free there.

Prints a JSON list: id, target, phase, gpu_probe, gpus, unmet.

Exit status: 0 when every scenario has a target, 2 on an invalid plan or profile, 3 when a
scenario's needs are met by no target.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Annotated, Final, Literal

SKILLS: Final[Path] = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "delivery-profile" / "scripts"))

import yaml  # noqa: E402  # WHY: the sibling skill's directory joins the path first
from profile_load import DeliveryProfile, Phase, ProfileError, load_profile  # noqa: E402  # WHY: as above
from pydantic import BaseModel, ConfigDict, Field, PositiveInt, ValidationError  # noqa: E402  # WHY: as above

__all__ = ["load_profile"]

UNMET_EXIT: Final[int] = 3
PHASE_ORDER: Final[dict[str, int]] = {"pre-merge": 0, "post-merge": 1}
Need = Literal["gpu", "real-idp", "multi-node", "data"]
Method = Literal["api-tool", "browser", "integration-tests", "cluster-check"]


class PlanError(Exception):
    """The scenarios file cannot be read or does not match the schema."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class PlannedScenario(_Model):
    id: Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]*$")]
    title: str | None = None
    # The acceptance criterion the scenario proves, how it is checked, and the file under
    # delivery/evidence/ its result lands in: the ticket's test plan, read by ticket-delivery.
    criterion: Annotated[str, Field(min_length=1)] | None = None
    method: Method | None = None
    evidence: Annotated[str, Field(min_length=1)] | None = None
    needs: tuple[Need, ...] = ()
    gpus: PositiveInt = 1
    phase: Phase | None = None


class Plan(_Model):
    # The repositories the ticket changes, by their profile names.
    repos: tuple[Annotated[str, Field(min_length=1)], ...] = ()
    scenarios: tuple[PlannedScenario, ...] = Field(min_length=1)


class Placement(_Model):
    id: str
    target: str | None
    phase: Phase | None
    gpu_probe: bool = False
    gpus: int = 0
    unmet: tuple[str, ...] = ()


def load_plan(path: Path) -> Plan:
    try:
        return Plan.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError) as err:
        msg = f"{path}: cannot read: {err}"
        raise PlanError(msg) from err
    except ValidationError as err:
        problems = "; ".join(
            f"{'.'.join(str(p) for p in item['loc'])}: {item['msg']}" for item in err.errors()
        )
        msg = f"{path}: {problems}"
        raise PlanError(msg) from err


def _offers(capabilities: tuple[str, ...], need: Need) -> bool:
    return need in capabilities or (need == "gpu" and "gpu-maybe" in capabilities)


def select(profile: DeliveryProfile, plan: Plan) -> list[Placement]:
    order = sorted(
        enumerate(profile.targets.items()),
        key=lambda item: (PHASE_ORDER[item[1][1].phase], item[0]),
    )
    placed: list[Placement] = []
    for scenario in plan.scenarios:
        candidates = [
            (name, target)
            for _, (name, target) in order
            if scenario.phase is None or target.phase == scenario.phase
        ]
        chosen = next(
            (
                (name, target)
                for name, target in candidates
                if all(_offers(target.capabilities, need) for need in scenario.needs)
            ),
            None,
        )
        if chosen is None:
            where = f"no {scenario.phase} target" if scenario.phase else "no target"
            missing = ", ".join(scenario.needs) or "the scenario"
            placed.append(
                Placement(
                    id=scenario.id,
                    target=None,
                    phase=scenario.phase,
                    unmet=(f"{where} offers {missing}",),
                ),
            )
            continue
        name, target = chosen
        gpu = "gpu" in scenario.needs
        placed.append(
            Placement(
                id=scenario.id,
                target=name,
                phase=target.phase,
                gpu_probe=gpu and "gpu" not in target.capabilities,
                gpus=scenario.gpus if gpu else 0,
            ),
        )
    return placed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("plan", type=Path)
    parser.add_argument("--profile")
    args = parser.parse_args(argv)
    try:
        placed = select(load_profile(args.profile), load_plan(args.plan))
    except (PlanError, ProfileError) as err:
        print(err, file=sys.stderr)
        return 2
    print(json.dumps([item.model_dump(mode="json") for item in placed], indent=2))
    return UNMET_EXIT if any(item.target is None for item in placed) else 0


if __name__ == "__main__":
    raise SystemExit(main())
