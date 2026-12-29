import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".agents" / "scripts"))
from quantified_task import (  # noqa: E402
    energy_points,
    evaluate_route,
    issue_volatility,
    main as quantified_task_main,
    parse_quantified_task,
)


def task_body(**overrides: str) -> str:
    values = {
        "Impact": "3",
        "Gravity": "3",
        "Distance": "2",
        "Friction": "3",
        "Relativity": "2",
        "Gravity rationale": "Useful for the next release when capacity permits.",
        "Relativity rationale": "The parser seam is known; two integration cases remain.",
    }
    values.update(overrides)
    section = "\n".join(f"{key}: {value}" for key, value in values.items())
    return f"Issue context\n<!-- agent:quantified-task:start -->\n{section}\n<!-- agent:quantified-task:end -->\n"


class QuantifiedTaskTests(unittest.TestCase):
    def test_parses_scores_and_calculates_documented_energy_example(self):
        task = parse_quantified_task(task_body())

        self.assertEqual(task.impact, 3)
        self.assertEqual(task.gravity, 3)
        self.assertEqual(energy_points(task), 10)

    def test_requires_gravity_and_relativity_rationales(self):
        for field in ("Gravity rationale", "Relativity rationale"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                parse_quantified_task(task_body(**{field: ""}))

    def test_triage_scores_are_not_treated_as_low_scores(self):
        for field in ("Impact", "Gravity", "Distance", "Friction", "Relativity"):
            with self.subTest(field=field):
                task = parse_quantified_task(task_body(**{field: "Triage"}))
                self.assertEqual(evaluate_route(task), "not-ready")

        task = parse_quantified_task(task_body(Distance="Triage"))
        with self.assertRaisesRegex(ValueError, "Energy Points require"):
            energy_points(task)

    def test_energy_total_does_not_override_component_caps(self):
        direct = parse_quantified_task(task_body(Friction="2"))
        misleading = parse_quantified_task(task_body(Distance="4", Friction="4", Relativity="1"))
        uncertain = parse_quantified_task(task_body(Distance="1", Friction="1", Relativity="4"))

        self.assertEqual(energy_points(misleading), 8)
        self.assertEqual(energy_points(uncertain), 8)
        self.assertEqual(evaluate_route(direct), "direct")
        self.assertEqual(evaluate_route(misleading), "plan")
        self.assertEqual(evaluate_route(uncertain), "resolve-unknowns")

    def test_planned_route_requires_handoff_and_respects_stop_cases(self):
        cases = (
            ({"Friction": "2"}, True, "direct"),
            ({"Distance": "3"}, False, "plan"),
            ({"Distance": "3"}, True, "planned"),
            ({"Distance": "2", "Friction": "2", "Relativity": "3"}, False, "plan"),
            ({"Distance": "4"}, False, "plan"),
            ({"Friction": "3"}, False, "plan"),
            ({"Friction": "4"}, False, "plan"),
            ({"Distance": "4", "Friction": "4", "Relativity": "3"}, True, "planned"),
            ({"Distance": "5"}, True, "decompose"),
            ({"Distance": "3", "Friction": "5"}, True, "spike"),
            ({"Distance": "3", "Relativity": "4"}, True, "resolve-unknowns"),
            ({"Distance": "3", "Relativity": "5"}, True, "resolve-unknowns"),
        )
        for overrides, handoff_approved, expected in cases:
            with self.subTest(overrides=overrides, handoff_approved=handoff_approved):
                task = parse_quantified_task(task_body(**overrides))
                self.assertEqual(
                    evaluate_route(task, planning_handoff_approved=handoff_approved),
                    expected,
                )

    def test_bug_requires_origin_and_caught_for_volatility(self):
        with self.assertRaisesRegex(ValueError, "Origin, Caught"):
            parse_quantified_task(task_body(), bug=True)

        task = parse_quantified_task(task_body(Origin="2", Caught="4"), bug=True)
        self.assertEqual(issue_volatility(task), 6)

        same_phase = parse_quantified_task(task_body(Origin="2", Caught="2"), bug=True)
        self.assertEqual(issue_volatility(same_phase), 0)

        with self.assertRaisesRegex(ValueError, "Caught must not precede Origin"):
            parse_quantified_task(task_body(Origin="5", Caught="1"), bug=True)

    def test_requires_marker_pair_and_every_required_field(self):
        with self.assertRaisesRegex(ValueError, "marker pair"):
            parse_quantified_task("No Quantified Tasks section")

        reversed_markers = task_body().replace(
            "<!-- agent:quantified-task:start -->", "START"
        ).replace("<!-- agent:quantified-task:end -->", "END")
        reversed_markers = reversed_markers.replace("START", "<!-- agent:quantified-task:end -->").replace(
            "END", "<!-- agent:quantified-task:start -->"
        )
        with self.assertRaisesRegex(ValueError, "ordered.*marker pair"):
            parse_quantified_task(reversed_markers)

        fields = (
            "Impact",
            "Gravity",
            "Distance",
            "Friction",
            "Relativity",
            "Gravity rationale",
            "Relativity rationale",
        )
        for field in fields:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                body = "\n".join(
                    line for line in task_body().splitlines() if not line.startswith(f"{field}:")
                )
                parse_quantified_task(body)

    def test_rejects_malformed_scores_and_duplicate_lines(self):
        cases = (
            ({"Distance": "0"}, False),
            ({"Friction": "6"}, False),
            ({"Relativity": "1.5"}, False),
            ({"Origin": "Triage", "Caught": "5"}, True),
        )
        for overrides, bug in cases:
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                parse_quantified_task(task_body(**overrides), bug=bug)

        duplicate = task_body().replace("Impact: 3", "Impact: 3\nImpact: 4")
        with self.assertRaisesRegex(ValueError, "Invalid Quantified Tasks line"):
            parse_quantified_task(duplicate)

    def test_cli_reports_route_and_energy_points(self):
        with tempfile.TemporaryDirectory() as directory:
            issue = Path(directory) / "issue.md"
            issue.write_text(task_body(Friction="2", Relativity="1"))
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = quantified_task_main([str(issue)])

        self.assertEqual(result, 0)
        self.assertIn("Route: direct", output.getvalue())
        self.assertIn("Energy Points: 4", output.getvalue())


if __name__ == "__main__":
    unittest.main()
