from pathlib import Path
import sys
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".agents" / "scripts"))
from run_clear import ROLE_MODELS  # noqa: E402
EXPECTED_MODELS = {
    "product-planner": "opencode-go/kimi-k3.1-pro#high",
    "requirements-spec-analyst": "opencode-go/kimi-k3.1-pro#high",
    "technical-researcher": "opencode-go/hy4-flash",
}


class AgentDefinitionTests(unittest.TestCase):
    def test_planning_agents_have_expected_models_and_modes(self):
        self.assertEqual(ROLE_MODELS, EXPECTED_MODELS)
        for name, model in EXPECTED_MODELS.items():
            with self.subTest(agent=name):
                path = ROOT / ".opencode" / "agents" / f"{name}.md"
                frontmatter = yaml.safe_load(path.read_text().split("---", 2)[1])
                self.assertEqual(frontmatter["model"], model)
                self.assertEqual(frontmatter["mode"], "all")
                self.assertTrue(frontmatter["description"])

    def test_planning_agents_cannot_edit_or_launch_subagents(self):
        for name in EXPECTED_MODELS:
            with self.subTest(agent=name):
                path = ROOT / ".opencode" / "agents" / f"{name}.md"
                frontmatter = yaml.safe_load(path.read_text().split("---", 2)[1])
                denied = {
                    (rule["action"], rule["resource"])
                    for rule in frontmatter["permissions"]
                    if rule["effect"] == "deny"
                }
                self.assertIn(("edit", "*"), denied)
                self.assertIn(("subagent", "*"), denied)
                self.assertIn(("external_directory", "*"), denied)

    def test_specialists_are_deny_by_default_with_secret_and_external_denies(self):
        for name in EXPECTED_MODELS:
            with self.subTest(agent=name):
                path = ROOT / ".opencode" / "agents" / f"{name}.md"
                permissions = yaml.safe_load(path.read_text().split("---", 2)[1])["permissions"]
                self.assertEqual(permissions[0], {"action": "*", "resource": "*", "effect": "deny"})
                denied = {
                    (rule["action"], rule["resource"])
                    for rule in permissions
                    if rule["effect"] == "deny"
                }
                self.assertIn(("read", "*.env"), denied)
                self.assertIn(("read", "*.env.*"), denied)
                self.assertIn(("external_directory", "*"), denied)
                allowed = {
                    (rule["action"], rule["resource"])
                    for rule in permissions
                    if rule["effect"] == "allow"
                }
                self.assertLessEqual(
                    allowed,
                    {
                        ("read", "*"),
                        ("read", "*.env.example"),
                        ("glob", "*"),
                        ("webfetch", "*"),
                    },
                )
                self.assertNotIn(("grep", "*"), allowed)
                if name == "technical-researcher":
                    self.assertIn(("webfetch", "*"), allowed)
                else:
                    self.assertNotIn(("webfetch", "*"), allowed)

    def test_local_planning_uses_a_direct_script_without_shell_expansion(self):
        script = ROOT / ".agents" / "scripts" / "local_planning.py"
        self.assertTrue(script.is_file())
        self.assertIn("validate_issue_number(args.issue)", script.read_text())
        self.assertFalse((ROOT / ".opencode" / "commands" / "deliver.md").exists())

    def test_planning_workflow_requires_manual_dispatch(self):
        text = (ROOT / ".github/workflows/agent-planning.yml").read_text()
        self.assertNotIn("github.event.issue.number", text)
        workflow = yaml.safe_load(text)
        triggers = workflow.get("on", workflow.get(True))
        self.assertIn("workflow_dispatch", triggers)
        self.assertNotIn("issues", triggers)

    def test_no_planning_agent_has_a_shell_allowance(self):
        for name in [*EXPECTED_MODELS, "delivery-coordinator"]:
            with self.subTest(agent=name):
                path = ROOT / ".opencode" / "agents" / f"{name}.md"
                frontmatter = yaml.safe_load(path.read_text().split("---", 2)[1])
                shell_rules = [rule for rule in frontmatter["permissions"] if rule["action"] == "shell"]
                self.assertTrue(shell_rules)
                self.assertTrue(all(rule["effect"] == "deny" for rule in shell_rules))

    def test_fast_fallback_is_read_only_and_cannot_delegate(self):
        path = ROOT / ".opencode" / "agents" / "fast-fallback.md"
        frontmatter = yaml.safe_load(path.read_text().split("---", 2)[1])
        self.assertEqual(frontmatter["model"], "opencode-go/hy4-flash")
        permissions = frontmatter["permissions"]
        self.assertEqual(permissions[0], {"action": "*", "resource": "*", "effect": "deny"})
        self.assertFalse(
            any(rule["action"] == "subagent" and rule["effect"] == "allow" for rule in permissions)
        )
        self.assertFalse(any(rule["action"] == "shell" and rule["effect"] == "allow" for rule in permissions))
        self.assertFalse(any(rule["action"] == "edit" and rule["effect"] == "allow" for rule in permissions))
        self.assertFalse(any(rule["action"] == "grep" and rule["effect"] == "allow" for rule in permissions))

    def test_all_planning_roles_read_quantified_task_instructions(self):
        for name in [*EXPECTED_MODELS, "delivery-coordinator", "fast-fallback"]:
            with self.subTest(agent=name):
                text = (ROOT / ".opencode" / "agents" / f"{name}.md").read_text()
                self.assertIn("docs/agents/quantified-tasks.md", text)

    def test_coordinator_is_deny_by_default_with_only_planning_subagents(self):
        path = ROOT / ".opencode" / "agents" / "delivery-coordinator.md"
        frontmatter = yaml.safe_load(path.read_text().split("---", 2)[1])
        self.assertEqual(frontmatter["model"], "opencode-go/qwen4-max#high")
        self.assertEqual(frontmatter["mode"], "primary")
        permissions = frontmatter["permissions"]
        self.assertEqual(permissions[0], {"action": "*", "resource": "*", "effect": "deny"})
        denied = {
            (rule["action"], rule["resource"])
            for rule in permissions
            if rule["effect"] == "deny"
        }
        self.assertIn(("read", "*.env"), denied)
        self.assertIn(("read", "*.env.*"), denied)
        self.assertIn(("external_directory", "*"), denied)
        self.assertFalse(any(rule["action"] == "grep" and rule["effect"] == "allow" for rule in permissions))
        allowed_subagents = {
            rule["resource"]
            for rule in permissions
            if rule["action"] == "subagent" and rule["effect"] == "allow"
        }
        self.assertEqual(
            allowed_subagents,
            {"product-planner", "requirements-spec-analyst", "technical-researcher"},
        )
        self.assertNotIn(("edit", "*", "allow"), {
            (rule["action"], rule["resource"], rule["effect"]) for rule in permissions
        })


if __name__ == "__main__":
    unittest.main()
