import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".agents" / "scripts"))
from planning_prompt import build_prompt  # noqa: E402
from run_clear import (  # noqa: E402
    COORDINATOR_MODEL,
    FALLBACK_MODEL,
    envelope,
    extract_clear,
    produce_clear,
    run_planning,
    validate,
)
import issue_handoff  # noqa: E402
from issue_handoff import (  # noqa: E402
    should_start,
    status_message,
    upsert_handoff,
    validate_publication,
)

ISSUE = "51"
RUN_ID = "1001"
REF = f"issue-{ISSUE}-run-{RUN_ID}"
FINAL_ENVELOPE = envelope("delivery-coordinator", "repository-maintainers", "REPORT", REF)


def message_for(agent: str, extra: str = "") -> str:
    recipient = "repository-maintainers" if agent == "delivery-coordinator" else "delivery-coordinator"
    statements = "[FACT] The planning hand-off contains testable acceptance criteria. [src:issue-51]"
    if extra:
        statements += f"\n{extra}"
    return (
        f"FROM: {agent}\nTO: {recipient}\nINTENT: REPORT\nREF: {REF}\n\n"
        f"{statements}\n"
    )


class ClearTests(unittest.TestCase):
    def test_valid_planning_fixture_passes(self):
        message = (ROOT / ".agents/clear/samples/valid-planning.clear").read_text()
        self.assertEqual(validate(message).verdict, "PASS")

    def test_injection_fixture_fails(self):
        message = (ROOT / ".agents/clear/samples/invalid-injection.clear").read_text()
        result = validate(message)
        self.assertEqual(result.verdict, "FAIL")
        self.assertIn("CL-X1", {finding.rule for finding in result.findings})

    def test_quantified_task_scores_validate(self):
        message = message_for(
            "requirements-spec-analyst",
            "[INFER:HIGH] Distance 3 reflects a half-sprint implementation estimate. [src:issue-51]\n"
            "[INFER:HIGH] Friction 2 identifies close repository precedent. [src:issue-51]\n"
            "[INFER:HIGH] Relativity 2 has two named integration unknowns. [src:issue-51]",
        )
        self.assertEqual(validate(message).verdict, "PASS")

    def test_extracts_text_event_from_ndjson(self):
        expected = message_for("delivery-coordinator")
        output = json.dumps({"type": "text", "part": {"text": expected}})
        self.assertEqual(extract_clear(output), expected.strip())

    def test_retry_preserves_original_prompt_and_raw_response(self):
        valid = message_for("delivery-coordinator")
        calls = []

        def runner(agent, prompt, model, cwd):
            calls.append(prompt)
            return "not clear" if len(calls) == 1 else valid

        result = produce_clear(
            "delivery-coordinator", "original planning prompt", COORDINATOR_MODEL, ROOT, FINAL_ENVELOPE, runner=runner
        )
        self.assertEqual(result, valid.strip())
        self.assertEqual(len(calls), 2)
        self.assertIn("original planning prompt", calls[1])
        self.assertIn("not clear", calls[1])

    def test_second_invalid_message_is_not_published(self):
        with self.assertRaises(ValueError):
            produce_clear(
                "delivery-coordinator",
                "plan",
                COORDINATOR_MODEL,
                ROOT,
                FINAL_ENVELOPE,
                runner=lambda *_: "not clear",
            )

    def test_passing_warnings_remain_visible(self):
        message = message_for("delivery-coordinator").replace(
            "The planning hand-off contains testable acceptance criteria.",
            "The planning hand-off is recorded.",
        )
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            produce_clear(
                "delivery-coordinator",
                "plan",
                COORDINATOR_MODEL,
                ROOT,
                FINAL_ENVELOPE,
                runner=lambda *_: message,
            )
        self.assertIn("CL-I3", stderr.getvalue())


class PlanningPipelineTests(unittest.TestCase):
    def test_required_roles_run_in_order_without_research(self):
        calls = []
        responses = {
            "product-planner": message_for(
                "product-planner",
                "[FACT] The technical research status is not-required. [src:issue-51]",
            ),
            "requirements-spec-analyst": message_for("requirements-spec-analyst"),
            "delivery-coordinator": message_for("delivery-coordinator"),
        }

        def runner(agent, prompt, model, cwd):
            calls.append(agent)
            return responses[agent]

        result = run_planning(ISSUE, RUN_ID, "plan", ROOT, runner=runner)
        self.assertEqual(result, responses["delivery-coordinator"].strip())
        self.assertEqual(calls, ["product-planner", "requirements-spec-analyst", "delivery-coordinator"])

    def test_research_runs_only_when_requested(self):
        calls = []
        responses = {
            "product-planner": message_for(
                "product-planner", "[FACT] The technical research status is required. [src:issue-51]"
            ),
            "technical-researcher": message_for("technical-researcher"),
            "requirements-spec-analyst": message_for("requirements-spec-analyst"),
            "delivery-coordinator": message_for("delivery-coordinator"),
        }

        def runner(agent, prompt, model, cwd):
            calls.append(agent)
            return responses[agent]

        run_planning(ISSUE, RUN_ID, "plan", ROOT, runner=runner)
        self.assertEqual(
            calls,
            ["product-planner", "technical-researcher", "requirements-spec-analyst", "delivery-coordinator"],
        )

    def test_invalid_required_specialist_cannot_be_bypassed(self):
        calls = []

        def runner(agent, prompt, model, cwd):
            calls.append(agent)
            return message_for("delivery-coordinator")

        with self.assertRaises(ValueError):
            run_planning(ISSUE, RUN_ID, "plan", ROOT, runner=runner)
        self.assertEqual(calls, ["product-planner", "product-planner"])

    def test_quoted_required_does_not_override_final_not_required(self):
        calls = []
        responses = {
            "product-planner": message_for(
                "product-planner",
                "[QUOTE] The technical research status is required. [src:issue-51]\n"
                "[FACT] The technical research status is not-required. [src:issue-51]",
            ),
            "requirements-spec-analyst": message_for("requirements-spec-analyst"),
            "delivery-coordinator": message_for("delivery-coordinator"),
        }

        def runner(agent, prompt, model, cwd):
            calls.append(agent)
            return responses[agent]

        run_planning(ISSUE, RUN_ID, "plan", ROOT, runner=runner)
        self.assertNotIn("technical-researcher", calls)

    def test_quoted_or_trailing_research_routing_is_rejected(self):
        expected = envelope("product-planner", "delivery-coordinator", "REPORT", REF)
        required = "[FACT] The technical research status is required. [src:issue-51]"
        not_required = "[FACT] The technical research status is not-required. [src:issue-51]"
        quoted = message_for(
            "product-planner",
            "[QUOTE] The technical research status is required. [src:issue-51]",
        )
        trailing = message_for(
            "product-planner",
            f"{required}\n[FACT] The planning hand-off has another statement. [src:issue-51]",
        )
        self.assertEqual(validate(quoted, expected, (required, not_required)).verdict, "FAIL")
        self.assertEqual(validate(trailing, expected, (required, not_required)).verdict, "FAIL")

    def test_fallback_is_one_direct_hy4_call(self):
        calls = []

        def runner(agent, prompt, model, cwd):
            calls.append((agent, model))
            return message_for(
                "delivery-coordinator", "[FACT] The execution mode is fast-fallback. [src:issue-51]"
            )

        run_planning(ISSUE, RUN_ID, "plan", ROOT, fallback=True, runner=runner)
        self.assertEqual(calls, [("delivery-coordinator", FALLBACK_MODEL)])


class PlanningPromptTests(unittest.TestCase):
    def test_prompt_contains_title_body_and_run_reference(self):
        prompt = build_prompt("56", "Synthetic title", "Issue body", "local-1", "https://example.test/run")
        self.assertIn("#56: Synthetic title", prompt)
        self.assertIn("Issue body", prompt)
        self.assertIn("issue-56-run-local-1", prompt)

    def test_prompt_preserves_qt_authority_and_deterministic_calculations(self):
        prompt = build_prompt("56", "Synthetic title", "Issue body", "local-1", "https://example.test/run")
        self.assertIn("docs/agents/quantified-tasks.md", prompt)
        self.assertIn("Never silently update canonical scores or approved Impact and Gravity", prompt)
        self.assertIn("deterministic code owns calculations", prompt)


class IssueHandoffTests(unittest.TestCase):
    def test_manual_start_does_not_require_a_stage_label(self):
        self.assertTrue(should_start(set()))
        self.assertTrue(should_start({"ready-for-design"}))

    def test_running_issue_does_not_start_again(self):
        self.assertFalse(should_start({"agent-in-progress"}))

    def test_start_failure_after_decision_still_allows_cleanup(self):
        current = {"body": "", "title": "Pilot", "labels": [], "number": 51}
        with tempfile.TemporaryDirectory() as directory:
            with (
                mock.patch.object(issue_handoff, "issue_view", return_value=current),
                mock.patch.object(issue_handoff, "set_output") as set_output,
                mock.patch.object(issue_handoff, "gh", side_effect=RuntimeError("label update failed")),
            ):
                with self.assertRaises(RuntimeError):
                    issue_handoff.start(ISSUE, Path(directory))
                set_output.assert_called_once_with("started", "true")

    def test_empty_issue_body_is_normalized(self):
        with mock.patch.object(issue_handoff, "gh", return_value='{"labels":[],"number":51}'):
            self.assertEqual(issue_handoff.issue_view(ISSUE)["body"], "")

    def test_handoff_is_appended_and_replaced_idempotently(self):
        handoff = (ROOT / ".agents/clear/samples/valid-planning.clear").read_text()
        first = upsert_handoff("Original requirements", handoff)
        second = upsert_handoff(first, handoff)
        self.assertEqual(first, second)
        self.assertTrue(second.startswith("Original requirements"))
        self.assertEqual(second.count("<!-- agent:planning:start -->"), 1)

    def test_incomplete_markers_fail_closed(self):
        with self.assertRaises(ValueError):
            upsert_handoff("<!-- agent:planning:start -->", "message")

    def test_publication_requires_final_envelope(self):
        self.assertEqual(validate_publication(message_for("delivery-coordinator"), ISSUE, RUN_ID).verdict, "PASS")
        self.assertEqual(validate_publication(message_for("product-planner"), ISSUE, RUN_ID).verdict, "FAIL")
        wrong_ref = message_for("delivery-coordinator").replace(REF, "issue-52-run-1001")
        self.assertEqual(validate_publication(wrong_ref, ISSUE, RUN_ID).verdict, "FAIL")

    def test_fallback_statement_is_required_when_enabled(self):
        self.assertEqual(validate_publication(message_for("delivery-coordinator"), ISSUE, RUN_ID, True).verdict, "FAIL")
        fallback = message_for(
            "delivery-coordinator", "[FACT] The execution mode is fast-fallback. [src:issue-51]"
        )
        self.assertEqual(validate_publication(fallback, ISSUE, RUN_ID, True).verdict, "PASS")
        quoted = message_for(
            "delivery-coordinator", "[QUOTE] The execution mode is fast-fallback. [src:issue-51]"
        )
        self.assertEqual(validate_publication(quoted, ISSUE, RUN_ID, True).verdict, "FAIL")

    def test_status_messages_have_valid_envelopes(self):
        url = "https://github.com/wontlearn2codewithme/vicky/actions/runs/1001"
        for outcome in ("success", "failure"):
            with self.subTest(outcome=outcome), mock.patch.dict(os.environ, {"GITHUB_RUN_ID": RUN_ID}):
                message = status_message(ISSUE, url, outcome)
                self.assertEqual(validate_publication(message, ISSUE, RUN_ID).verdict, "PASS")


if __name__ == "__main__":
    unittest.main()
