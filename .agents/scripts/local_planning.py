#!/usr/bin/env python3
"""Fetch and plan an issue locally, returning a validated CLEAR hand-off."""

from __future__ import annotations

import argparse
import json
import subprocess
import time

from planning_prompt import build_prompt
from run_clear import run_planning


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("issue")
    parser.add_argument("--fallback", action="store_true")
    args = parser.parse_args()
    if not args.issue.isdigit():
        raise ValueError("The issue must be a numeric GitHub issue number")
    current = json.loads(
        subprocess.check_output(
            ["gh", "issue", "view", args.issue, "--json", "body,title,url"],
            text=True,
        )
    )
    run_id = f"local-{time.time_ns()}"
    prompt = build_prompt(
        args.issue,
        current.get("title") or "",
        current.get("body") or "",
        run_id,
        current["url"],
    )
    print(run_planning(args.issue, run_id, prompt, fallback=args.fallback))


if __name__ == "__main__":
    main()
