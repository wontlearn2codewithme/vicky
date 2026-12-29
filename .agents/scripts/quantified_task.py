#!/usr/bin/env python3
"""Parse and evaluate Quantified Tasks issue-body sections."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

START = "<!-- agent:quantified-task:start -->"
END = "<!-- agent:quantified-task:end -->"
SCORE_FIELDS = ("Impact", "Gravity", "Distance", "Friction", "Relativity")
RATIONALE_FIELDS = ("Gravity rationale", "Relativity rationale")
DEFECT_FIELDS = ("Origin", "Caught")
FIELDS = frozenset((*SCORE_FIELDS, *RATIONALE_FIELDS, *DEFECT_FIELDS))


@dataclass(frozen=True)
class QuantifiedTask:
    impact: int | None
    gravity: int | None
    distance: int | None
    friction: int | None
    relativity: int | None
    gravity_rationale: str
    relativity_rationale: str
    origin: int | None = None
    caught: int | None = None


def _score(label: str, value: str) -> int | None:
    if value == "Triage":
        return None
    if value not in {"1", "2", "3", "4", "5"}:
        raise ValueError(f"{label} must be 1-5 or Triage")
    return int(value)


def _defect_score(label: str, value: str) -> int:
    if value not in {"1", "2", "3", "4", "5"}:
        raise ValueError(f"{label} must be 1-5")
    return int(value)


def parse_quantified_task(body: str, *, bug: bool = False) -> QuantifiedTask:
    if body.count(START) != 1 or body.count(END) != 1 or body.index(START) > body.index(END):
        raise ValueError("Expected exactly one ordered Quantified Tasks marker pair")
    section = body.split(START, 1)[1].split(END, 1)[0]
    values: dict[str, str] = {}
    for line in section.strip().splitlines():
        key, separator, value = line.partition(":")
        if not separator or key not in FIELDS or key in values:
            raise ValueError(f"Invalid Quantified Tasks line: {line!r}")
        values[key] = value.strip()
    required = [*SCORE_FIELDS, *RATIONALE_FIELDS, *(DEFECT_FIELDS if bug else ())]
    missing = [field for field in required if field not in values]
    if missing:
        raise ValueError(f"Missing Quantified Tasks fields: {', '.join(missing)}")
    for field in RATIONALE_FIELDS:
        if not values[field]:
            raise ValueError(f"{field} must explain the selected score")
    origin = _defect_score("Origin", values["Origin"]) if "Origin" in values else None
    caught = _defect_score("Caught", values["Caught"]) if "Caught" in values else None
    if origin is not None and caught is not None and caught < origin:
        raise ValueError("Caught must not precede Origin")
    return QuantifiedTask(
        impact=_score("Impact", values["Impact"]),
        gravity=_score("Gravity", values["Gravity"]),
        distance=_score("Distance", values["Distance"]),
        friction=_score("Friction", values["Friction"]),
        relativity=_score("Relativity", values["Relativity"]),
        gravity_rationale=values["Gravity rationale"],
        relativity_rationale=values["Relativity rationale"],
        origin=origin,
        caught=caught,
    )


def energy_points(task: QuantifiedTask) -> int:
    if task.distance is None or task.friction is None or task.relativity is None:
        raise ValueError("Energy Points require assessed Distance, Friction, and Relativity")
    return (task.distance + task.friction) * task.relativity


def issue_volatility(task: QuantifiedTask) -> int:
    if task.impact is None or task.origin is None or task.caught is None:
        raise ValueError("Issue Volatility requires assessed Impact, Origin, and Caught")
    return (task.caught - task.origin) * task.impact


def evaluate_route(task: QuantifiedTask, *, planning_handoff_approved: bool = False) -> str:
    scores = (task.impact, task.gravity, task.distance, task.friction, task.relativity)
    if any(score is None for score in scores):
        return "not-ready"
    if task.distance == 5:
        return "decompose"
    if task.friction == 5:
        return "spike"
    if task.relativity >= 4:
        return "resolve-unknowns"
    if task.distance <= 2 and task.friction <= 2 and task.relativity <= 2:
        return "direct"
    if planning_handoff_approved:
        return "planned"
    return "plan"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issue_body", type=Path)
    parser.add_argument("--bug", action="store_true")
    parser.add_argument("--planning-handoff-approved", action="store_true")
    args = parser.parse_args(argv)
    try:
        task = parse_quantified_task(args.issue_body.read_text(), bug=args.bug)
        print(f"Route: {evaluate_route(task, planning_handoff_approved=args.planning_handoff_approved)}")
        if None not in (task.distance, task.friction, task.relativity):
            print(f"Energy Points: {energy_points(task)}")
        if args.bug:
            print(f"Issue Volatility: {issue_volatility(task)}")
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
