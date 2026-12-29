#!/usr/bin/env python3
"""Authorize and persist validated planning hand-offs through GitHub CLI."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from run_clear import FALLBACK_STATEMENT, envelope, report_warnings, validate, validate_planning_content

START = "<!-- agent:planning:start -->"
END = "<!-- agent:planning:end -->"
RUNNING = "agent-in-progress"
BLOCKED = "agent-blocked"


def should_start(labels: set[str]) -> bool:
    return RUNNING not in labels


def upsert_handoff(body: str, handoff: str) -> str:
    if START in handoff or END in handoff:
        raise ValueError("The hand-off contains a reserved planning marker")
    block = f"{START}\n{handoff.strip()}\n{END}"
    has_start = START in body
    has_end = END in body
    if has_start != has_end:
        raise ValueError("The issue contains an incomplete planning marker pair")
    if has_start:
        before, remainder = body.split(START, 1)
        _, after = remainder.split(END, 1)
        return f"{before}{block}{after}".rstrip() + "\n"
    return f"{body.rstrip()}\n\n{block}\n"


def gh(*args: str) -> str:
    result = subprocess.run(
        ["gh", *args], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "GitHub CLI command failed")
    return result.stdout


def set_output(name: str, value: str) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as stream:
            stream.write(f"{name}={value}\n")


def validate_issue_number(issue: str) -> None:
    if not issue.isascii() or not issue.isdigit() or int(issue) < 1 or str(int(issue)) != issue:
        raise ValueError("The issue must be a canonical positive decimal number")


def issue_view(issue: str) -> dict:
    validate_issue_number(issue)
    current = json.loads(gh("issue", "view", issue, "--json", "body,labels,number,title"))
    current["body"] = current.get("body") or ""
    return current


def authorize() -> None:
    repository = os.environ["GITHUB_REPOSITORY"]
    actor = os.environ["GITHUB_ACTOR"]
    permission = gh(
        "api", f"repos/{repository}/collaborators/{actor}/permission", "--jq", ".permission"
    ).strip()
    if permission not in {"write", "maintain", "admin"}:
        raise PermissionError(f"{actor} has {permission!r} permission; write is required")


def start(issue: str, output_dir: Path) -> None:
    current = issue_view(issue)
    labels = {label["name"] for label in current["labels"]}
    if not should_start(labels):
        set_output("started", "false")
        return
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "issue.json").write_text(json.dumps(current))
    set_output("started", "true")
    args = ["issue", "edit", issue, "--add-label", RUNNING]
    if BLOCKED in labels:
        args.extend(["--remove-label", BLOCKED])
    gh(*args)


def status_message(issue: str, run_url: str, outcome: str) -> str:
    if outcome == "success":
        statements = (
            f"[FACT] The coordinator recorded the planning hand-off. [src:{run_url}]\n"
            f"[FACT] The next stage requires human design approval. [src:issue-{issue}]"
        )
    else:
        statements = (
            f"[FACT] The planning workflow outcome is failure. [src:{run_url}]\n"
            f"[FACT] The issue requires human inspection before another planning attempt. [src:issue-{issue}]"
        )
    header = envelope(
        "delivery-coordinator",
        "repository-maintainers",
        "REPORT",
        f"issue-{issue}-run-{os.environ['GITHUB_RUN_ID']}",
    )
    return (
        f"FROM: {header['FROM']}\n"
        f"TO: {header['TO']}\n"
        f"INTENT: {header['INTENT']}\n"
        f"REF: {header['REF']}\n\n"
        f"{statements}"
    )


def validate_publication(message: str, issue: str, run_id: str, fallback: bool = False):
    expected = envelope(
        "delivery-coordinator",
        "repository-maintainers",
        "REPORT",
        f"issue-{issue}-run-{run_id}",
    )
    required = (FALLBACK_STATEMENT.format(issue=issue),) if fallback else ()
    return validate(message, expected, required)


def publish(issue: str, handoff_file: Path, output_dir: Path, fallback: bool = False) -> None:
    handoff = handoff_file.read_text().strip()
    result = validate_publication(handoff, issue, os.environ["GITHUB_RUN_ID"], fallback)
    if result.verdict != "PASS":
        raise ValueError("Refusing to publish an invalid CLEAR hand-off")
    validate_planning_content(handoff)
    report_warnings(result)
    updated = upsert_handoff(issue_view(issue)["body"], handoff)
    output_dir.mkdir(parents=True, exist_ok=True)
    body_file = output_dir / "updated-issue-body.md"
    body_file.write_text(updated)
    gh("issue", "edit", issue, "--body-file", str(body_file))


def finish(issue: str, run_url: str, outcome: str) -> None:
    validate_issue_number(issue)
    message = status_message(issue, run_url, outcome)
    result = validate_publication(message, issue, os.environ["GITHUB_RUN_ID"])
    if result.verdict != "PASS":
        raise ValueError("Refusing to publish an invalid CLEAR status")
    report_warnings(result)
    args = ["issue", "edit", issue, "--remove-label", RUNNING]
    if outcome == "success":
        args.extend(["--remove-label", BLOCKED])
    else:
        args.extend(["--add-label", BLOCKED])
    gh(*args)
    gh("issue", "comment", issue, "--body", message)


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("authorize")
    start_parser = subparsers.add_parser("start")
    start_parser.add_argument("--issue", required=True)
    start_parser.add_argument("--output-dir", type=Path, required=True)
    publish_parser = subparsers.add_parser("publish")
    publish_parser.add_argument("--issue", required=True)
    publish_parser.add_argument("--handoff-file", type=Path, required=True)
    publish_parser.add_argument("--output-dir", type=Path, required=True)
    publish_parser.add_argument("--fallback", action="store_true")
    finish_parser = subparsers.add_parser("finish")
    finish_parser.add_argument("--issue", required=True)
    finish_parser.add_argument("--run-url", required=True)
    finish_parser.add_argument("--outcome", choices=["success", "failure"], required=True)
    args = parser.parse_args()
    try:
        if args.command == "authorize":
            authorize()
        elif args.command == "start":
            start(args.issue, args.output_dir)
        elif args.command == "publish":
            publish(args.issue, args.handoff_file, args.output_dir, args.fallback)
        else:
            finish(args.issue, args.run_url, args.outcome)
    except (KeyError, OSError, PermissionError, RuntimeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
