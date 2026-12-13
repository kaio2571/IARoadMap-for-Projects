"""Contract and integration tests for the experimental Agent Skills runtime facade."""
from __future__ import annotations

import unittest

from agent_skills_runtime import AgentSkillsRuntime
from interdisciplinary_planner import (
    AcceptanceCriterion,
    PlanRequest,
    RequirementSpec,
    WorkPackage,
)

TASK = "Corrija o espaçamento do menu lateral em meu site."


class AgentSkillsRuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = AgentSkillsRuntime()

    def prepare(self, **overrides):
        values = {
            "task": TASK,
            "workspace_id": "runtime-tests",
            "snapshot_id": "snapshot-runtime-tests",
            "input_window_tokens": 8192,
            "reserved_tokens": 1024,
            "skills_budget_tokens": 2048,
            "model_capabilities": ("text",),
            "supported_host_capabilities": ("research.search",),
        }
        values.update(overrides)
        return self.runtime.prepare(**values)

    def test_diss_selects_and_hash_verifies_task_skills(self):
        result = self.prepare()
        names = {item.metadata.name for item in result.skills_bundle.loaded_skills}
        self.assertEqual(result.resolution.primary_domain_id, "frontend")
        self.assertIn("frontend-engineering", names)
        self.assertLessEqual(len(names), 4)
        self.assertIn("[UNTRUSTED AGENT SKILL CONTEXT]", result.context_text)
        self.assertTrue(result.context_digest)
        self.assertFalse(result.may_execute)

    def test_host_capability_is_not_inferred_or_granted(self):
        result = self.prepare(supported_host_capabilities=())
        self.assertEqual(result.skills_bundle.loaded_skills, ())
        self.assertTrue(result.skills_bundle.rejected)
        self.assertTrue(all(
            item["reason"] == "HOST_CAPABILITY_NOT_SUPPORTED_OR_UNKNOWN"
            for item in result.skills_bundle.rejected
        ))
        self.assertFalse(result.may_execute)

    def test_whole_skill_files_are_omitted_on_budget_limit(self):
        result = self.prepare(skills_budget_tokens=1)
        self.assertEqual(result.skills_bundle.loaded_skills, ())
        self.assertTrue(result.skills_bundle.omitted_names)
        self.assertEqual(result.skills_bundle.status, "BUDGET_LIMITED")
        self.assertNotIn("## Workflow", result.skills_bundle.content)

    def test_ambiguous_diss_resolution_blocks_skill_activation(self):
        result = self.prepare(
            task="Quero decidir entre frontend e backend; ainda não sei qual camada precisa mudar."
        )
        self.assertEqual(result.resolution.status.value, "NEEDS_CLARIFICATION")
        self.assertEqual(result.skills_bundle.loaded_skills, ())
        self.assertEqual(result.status, "BLOCKED")
        self.assertFalse(result.may_execute)

    def test_task_planner_receives_pinned_bundle_and_skill_assignments(self):
        task_id = "task-runtime-frontend-001"
        request = PlanRequest(
            task_id=task_id,
            task=TASK,
            resolution=None,
            context_bundle=None,
            requirements=(
                RequirementSpec(
                    "REQ-UI",
                    "Correct the sidebar spacing.",
                    "frontend",
                    "HIGH",
                    (AcceptanceCriterion(
                        "AC-UI",
                        "The sidebar spacing matches the accepted layout.",
                        "browser_visual_test",
                    ),),
                ),
            ),
            work_packages=(
                WorkPackage(
                    "WP-UI",
                    "Correct sidebar spacing",
                    "Adjust the existing sidebar spacing without changing unrelated layout.",
                    ("frontend",),
                    ("REQ-UI",),
                    deliverables=("ui_patch",),
                ),
            ),
            workspace_id="runtime-tests",
            snapshot_id="snapshot-runtime-tests",
        )
        result = self.prepare(task_id=task_id, plan_request=request)
        self.assertIsNotNone(result.task_graph)
        self.assertTrue(result.task_graph.status.startswith("READY"))
        self.assertFalse(result.task_graph.may_execute)
        self.assertEqual(result.task_graph.workspace_id, "runtime-tests")
        self.assertEqual(result.task_graph.snapshot_id, "snapshot-runtime-tests")
        assignment = next(
            item for item in result.package_skill_assignments if item.package_id == "WP-UI"
        )
        self.assertIn("frontend-engineering", assignment.skill_names)
        self.assertFalse(result.may_execute)

    def test_provisional_resolution_requires_explicit_opt_in(self):
        task = "Preciso lidar com um layout."
        blocked = self.prepare(task=task)
        allowed = self.prepare(task=task, allow_provisional=True)
        self.assertEqual(blocked.resolution.status.value, "PROVISIONAL")
        self.assertEqual(blocked.skills_bundle.loaded_skills, ())
        self.assertTrue(allowed.skills_bundle.loaded_skills)
        self.assertFalse(blocked.may_execute)
        self.assertFalse(allowed.may_execute)

    def test_context_window_reservations_are_enforced(self):
        with self.assertRaises(ValueError):
            self.prepare(input_window_tokens=1024, reserved_tokens=1024)
        with self.assertRaises(ValueError):
            self.prepare(input_window_tokens=1024, reserved_tokens=100, skills_budget_tokens=924)

    def test_plan_request_task_mismatch_is_rejected(self):
        request = PlanRequest(
            task_id="mismatch",
            task="a different task",
            resolution=None,
            context_bundle=None,
            requirements=(),
            work_packages=(),
        )
        with self.assertRaises(ValueError):
            self.prepare(plan_request=request)


if __name__ == "__main__":
    unittest.main()
