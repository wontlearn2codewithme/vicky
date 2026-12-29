#!/usr/bin/env python3
"""Run planning agents and publish only their validated CLEAR hand-offs."""

from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
CLEAR_DIR = ROOT / ".agents" / "clear"
_spec = importlib.util.spec_from_file_location("clear_check", CLEAR_DIR / "clear_check.py")
assert _spec and _spec.loader
clear_check = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = clear_check
_spec.loader.exec_module(clear_check)
VOCABULARY = clear_check.load_vocabulary(str(CLEAR_DIR / "vicky.yaml"))

COORDINATOR_MODEL = "opencode-go/qwen4-max#high"
FALLBACK_MODEL = "opencode-go/hy4-flash"
FALLBACK_STATEMENT = "[FACT] The execution mode is fast-fallback. [src:issue-{issue}]"
ROLE_MODELS = {
    "product-planner": "opencode-go/kimi-k3.1-pro#high",
    "requirements-spec-analyst": "opencode-go/kimi-k3.1-pro#high",
    "technical-researcher": "opencode-go/hy4-flash",
}


def extract_assistant_text(output: str) -> str:
    """Extract text events from NDJSON, or accept plain CLI output."""
    texts = []
    for line in output.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "text":
            part = event.get("part", {})
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                texts.append(part["text"])
    return "".join(texts) if texts else output


def extract_clear(output: str) -> str:
    """Select the last apparent CLEAR message without interpreting its content."""
    text = extract_assistant_text(output).strip()
    starts = [match.start() for match in re.finditer(r"(?m)^FROM:", text)]
    if not starts:
        return ""
    return text[starts[-1] :].strip()


def envelope(sender: str, recipient: str, intent: str, ref: str) -> dict[str, str]:
    return {"FROM": sender, "TO": recipient, "INTENT": intent, "REF": ref}


def validate(message: str, expected: dict[str, str] | None = None, required_one_of: tuple[str, ...] = ()):
    result = clear_check.check_message(message, VOCABULARY, "vicky")
    for field, value in (expected or {}).items():
        if result.message.header.get(field) != value:
            result.findings.append(
                clear_check.Finding(
                    rule="WF-ENVELOPE",
                    severity=clear_check.ERROR,
                    where="header",
                    message=f"{field} must be {value!r}.",
                )
            )
            result.errors += 1
            result.verdict = "FAIL"
            result.score = 0
    if required_one_of:
        statements = result.message.statements
        matches = [
            statement
            for statement in statements
            if statement.type == "FACT" and statement.raw.strip() in required_one_of
        ]
        if len(matches) != 1 or not statements or matches[0].index != len(statements):
            result.findings.append(
                clear_check.Finding(
                    rule="WF-CONTENT",
                    severity=clear_check.ERROR,
                    where="message",
                    message="Exactly one required FACT statement must be the final statement.",
                )
            )
            result.errors += 1
            result.verdict = "FAIL"
            result.score = 0
    return result


def report_warnings(result) -> None:
    if result.verdict == "PASS" and result.warnings:
        print(clear_check.format_report(result), file=sys.stderr)


def validate_planning_content(message: str) -> None:
    statements = [
        statement.body.casefold()
        for statement in clear_check.parse_message(message).statements
        if statement.type in {"FACT", "INFER"}
    ]
    required = {
        "user needs": r"^user needs?\s*:\s*(.*)$",
        "requirements": r"^requirements?\s*:\s*(.*)$",
        "user stories": r"^user stor(?:y|ies)\s*:\s*(.*)$",
        "acceptance criteria": r"^acceptance criteria\s*:\s*(.*)$",
        "edge cases": r"^edge cases?\s*:\s*(.*)$",
    }
    missing = []
    for label, pattern in required.items():
        contents = [match.group(1) for statement in statements if (match := re.match(pattern, statement))]
        if not any(
            len(re.findall(r"[a-z0-9]+", content)) >= 3
            and not re.match(r"(?:no|none)\b[^.]*\b(?:included|documented|provided|covered)\b", content)
            for content in contents
        ):
            missing.append(label)
    if missing:
        raise ValueError(f"Missing planning content: {', '.join(missing)}")


def run_opencode(agent: str, prompt: str, model: str, cwd: Path) -> str:
    env = os.environ.copy()
    for name in (
        "GH_TOKEN",
        "GITHUB_TOKEN",
        "GITHUB_PERSONAL_ACCESS_TOKEN",
        "GH_ENTERPRISE_TOKEN",
        "GITHUB_ENTERPRISE_TOKEN",
        "ACTIONS_ID_TOKEN_REQUEST_TOKEN",
        "ACTIONS_ID_TOKEN_REQUEST_URL",
    ):
        env.pop(name, None)
    result = subprocess.run(
        [
            "opencode",
            "run",
            "--standalone",
            "--format",
            "json",
            "--agent",
            agent,
            "--model",
            model,
            prompt,
        ],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        diagnostics = result.stderr.strip() or result.stdout.strip() or "no diagnostics"
        raise RuntimeError(f"{agent} failed with exit code {result.returncode}: {diagnostics[-2000:]}")
    return result.stdout


Runner = Callable[[str, str, str, Path], str]


def _statement_key(statement) -> tuple[str | None, str]:
    body = re.sub(r"\s+", " ", statement.body.strip()).casefold()
    return statement.type, body


def _source_repair_rank(statement) -> int:
    if not statement.sources:
        return 2
    return int(any(not clear_check.SRC_OK_RE.fullmatch(source) for source in statement.sources))


def _sources_preserved(original, repaired) -> bool:
    original_sources = Counter(original.sources)
    repaired_sources = Counter(repaired.sources)
    if _source_repair_rank(original) == 0:
        return repaired_sources == original_sources
    if not original.sources:
        return len(repaired.sources) <= 1
    return len(repaired.sources) == len(original.sources) and all(
        repaired_sources[source] >= count
        for source, count in original_sources.items()
        if clear_check.SRC_OK_RE.fullmatch(source)
    )


def _retry_preserves_statements(first: str, second: str) -> bool:
    original = clear_check.parse_message(first).statements
    remaining = list(clear_check.parse_message(second).statements)
    if Counter(map(_statement_key, original)) != Counter(map(_statement_key, remaining)):
        return False
    for statement in sorted(original, key=_source_repair_rank):
        for index, candidate in enumerate(remaining):
            if _statement_key(statement) == _statement_key(candidate) and _sources_preserved(statement, candidate):
                remaining.pop(index)
                break
        else:
            return False
    return not remaining


def produce_clear(
    agent: str,
    prompt: str,
    model: str,
    cwd: Path,
    expected: dict[str, str],
    required_one_of: tuple[str, ...] = (),
    runner: Runner = run_opencode,
) -> str:
    """Return a passing message, allowing one formatting-only retry."""
    print(f"Running {agent} with {model}", file=sys.stderr)
    raw = runner(agent, prompt, model, cwd)
    raw_text = extract_assistant_text(raw).strip()
    first = extract_clear(raw)
    result = validate(first, expected, required_one_of)
    if result.verdict == "PASS":
        print(f"Validated {agent}", file=sys.stderr)
        report_warnings(result)
        return first

    repair_prompt = (
        "Rewrite only the formatting of the supplied assistant response as valid CLEAR. "
        "Preserve every statement body, type, and valid citation. Repair confidence, malformed or missing source markers, "
        "and ordering only as required. "
        "Return only the corrected CLEAR message with no Markdown fence. "
        "Use the repository's Vicky vocabulary and satisfy the expected envelope and checker findings.\n\n"
        f"Expected envelope: {expected}\n"
        f"Required statements, one of: {required_one_of}\n"
        f"Checker findings:\n{clear_check.format_report(result)}\n\n"
        f"Original prompt:\n{prompt}\n\n"
        f"Original assistant response:\n{raw_text}"
    )
    second = extract_clear(runner(agent, repair_prompt, model, cwd))
    second_result = validate(second, expected, required_one_of)
    if second_result.verdict == "PASS":
        if not _retry_preserves_statements(first, second):
            raise ValueError("The formatting retry changed statement content")
        print(f"Validated {agent} after formatting retry", file=sys.stderr)
        report_warnings(second_result)
        return second
    raise ValueError(clear_check.format_report(second_result))


def run_planning(
    issue: str,
    run_id: str,
    base_prompt: str,
    cwd: Path = ROOT,
    fallback: bool = False,
    runner: Runner = run_opencode,
) -> str:
    ref = f"issue-{issue}-run-{run_id}"
    coordinator_envelope = envelope("delivery-coordinator", "repository-maintainers", "REPORT", ref)
    if fallback:
        statement = FALLBACK_STATEMENT.format(issue=issue)
        prompt = (
            f"{base_prompt}\n\nAct as the Fast fallback and perform every planning task yourself without subagents. "
            f"Include this exact statement: {statement}"
        )
        message = produce_clear(
            "fast-fallback",
            prompt,
            FALLBACK_MODEL,
            cwd,
            coordinator_envelope,
            (statement,),
            runner,
        )
        validate_planning_content(message)
        return message

    required = f"[FACT] The technical research status is required. [src:issue-{issue}]"
    not_required = f"[FACT] The technical research status is not-required. [src:issue-{issue}]"
    product = produce_clear(
        "product-planner",
        f"{base_prompt}\n\nProduce only the Product planner hand-off. End with exactly one of these research routing statements:\n{required}\n{not_required}",
        ROLE_MODELS["product-planner"],
        cwd,
        envelope("product-planner", "delivery-coordinator", "REPORT", ref),
        (required, not_required),
        runner,
    )
    research = ""
    product_statements = clear_check.parse_message(product).statements
    final_routing = product_statements[-1].raw.strip()
    if final_routing == required:
        research = produce_clear(
            "technical-researcher",
            f"{base_prompt}\n\nResearch only the repository, dependency, or integration questions raised by this Product planner hand-off:\n{product}",
            ROLE_MODELS["technical-researcher"],
            cwd,
            envelope("technical-researcher", "delivery-coordinator", "REPORT", ref),
            runner=runner,
        )

    requirements = produce_clear(
        "requirements-spec-analyst",
        f"{base_prompt}\n\nConvert these validated inputs into the Requirements/spec analyst hand-off.\n\nProduct direction:\n{product}\n\nResearch:\n{research or 'Not requested.'}",
        ROLE_MODELS["requirements-spec-analyst"],
        cwd,
        envelope("requirements-spec-analyst", "delivery-coordinator", "REPORT", ref),
        runner=runner,
    )
    message = produce_clear(
        "delivery-coordinator",
        f"{base_prompt}\n\nConsolidate these validated specialist hand-offs into the final planning report. Do not invoke more agents.\n\nProduct direction:\n{product}\n\nResearch:\n{research or 'Not requested.'}\n\nRequirements:\n{requirements}",
        COORDINATOR_MODEL,
        cwd,
        coordinator_envelope,
        runner=runner,
    )
    validate_planning_content(message)
    return message


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--prompt-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fallback", action="store_true")
    args = parser.parse_args()
    try:
        message = run_planning(
            args.issue,
            args.run_id,
            args.prompt_file.read_text(),
            fallback=args.fallback,
        )
    except (OSError, RuntimeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(message + "\n")
    print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
