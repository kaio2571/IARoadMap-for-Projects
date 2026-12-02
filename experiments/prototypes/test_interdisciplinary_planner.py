"""Contract and adversarial tests for the DISS Phase 4 planner."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import unittest

from domain_resolver import ResolutionStatus
from interdisciplinary_planner import (
    AcceptanceCriterion,
    DelegationEvidence,
    GraphStatus,
    IntegrationCriterion,
    InterfaceContract,
    InterdisciplinaryPlanner,
    PlanRequest,
    PlanningError,
    RequirementConflict,
    RequirementSpec,
    WorkPackage,
)

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


def make_resolution(status=ResolutionStatus.MULTI_DOMAIN):
    return SimpleNamespace(
        intent="implement",
        primary_domain_id="software_engineering",
        secondary_domain_ids=("hardware_embedded",),
        subdomain_ids=(),
        status=status,
        taxonomy_version="1.0.0",
        domain_resolution_id="resolution-001",
        task_id="task-001",
    )


def make_bundle(**overrides):
    values = {
        "bundle_id": "bundle-001",
        "manifest_hash": "a" * 64,
        "status": "READY",
        "task_id": "task-001",
        "workspace_id": "workspace-001",
        "snapshot_id": "snapshot-001",
        "taxonomy_version": "1.0.0",
        "primary_domain_id": "software_engineering",
        "secondary_domain_ids": ("hardware_embedded",),
        "estimated_input_tokens": 400,
        "available_context_tokens": 1000,
        "expires_at": (NOW + timedelta(hours=1)).isoformat(),
        "limitations": (),
        "uncertainties": (),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_requirements():
    return (
        RequirementSpec(
            "REQ-SW", "Implement the host-side service", "software_engineering", "HIGH",
            (AcceptanceCriterion("AC-SW", "Service passes integration contract tests", "automated_test"),),
        ),
        RequirementSpec(
            "REQ-HW", "Support the target hardware interface", "hardware_embedded", "HIGH",
            (AcceptanceCriterion("AC-HW", "Hardware interface conformance verified", "bench_test"),),
        ),
    )


def make_packages():
    return (
        WorkPackage(
            "WP-SW", "Implement service", "Build the host-side service.",
            ("software_engineering",), ("REQ-SW",), deliverables=("service_artifact",),
        ),
        WorkPackage(
            "WP-HW", "Implement hardware adapter", "Build and verify the hardware adapter.",
            ("hardware_embedded",), ("REQ-HW",), depends_on_package_ids=("WP-SW",),
            deliverables=("adapter_artifact",),
        ),
    )


def make_request(**overrides):
    values = {
        "task_id": "task-001",
        "task": "Build a host service integrated with a hardware adapter.",
        "resolution": make_resolution(),
        "context_bundle": make_bundle(),
        "requirements": make_requirements(),
        "work_packages": make_packages(),
        "interfaces": (
            InterfaceContract(
                "IF-SW-HW", "WP-SW", "WP-HW", "software_engineering",
                "hardware_embedded", "Versioned host-to-device interface contract",
                "1.0.0", "AC-HW",
            ),
        ),
        "conflicts": (),
        "integration_criteria": (
            IntegrationCriterion(
                "INT-DELIVERY", "End-to-end service and hardware path works",
                "system_test", ("REQ-SW", "REQ-HW"),
            ),
        ),
        "workspace_id": "workspace-001",
        "snapshot_id": "snapshot-001",
        "allow_provisional": False,
        "now": NOW,
    }
    values.update(overrides)
    return PlanRequest(**values)


class InterdisciplinaryPlannerTests(unittest.TestCase):
    def setUp(self):
        self.planner = InterdisciplinaryPlanner()

    def test_builds_traceable_multidomain_dag(self):
        graph = self.planner.plan(make_request())
        self.assertEqual(graph.status, GraphStatus.READY.value)
        self.assertEqual(len(graph.nodes), 5)  # two work, two domain checks, one integration check
        self.assertEqual({item.domain_id for item in graph.requirement_traceability}, {
            "software_engineering", "hardware_embedded"
        })
        self.assertTrue(all(item.work_node_ids and item.verification_node_ids for item in graph.requirement_traceability))
        self.assertEqual(
            {item.requirement_id for item in graph.requirement_traceability},
            {"REQ-SW", "REQ-HW"},
        )
        self.assertFalse(graph.may_execute)
        self.assertFalse(graph.delegation_authorized)

    def test_integration_verification_depends_on_every_domain_verification(self):
        graph = self.planner.plan(make_request())
        integration = next(item for item in graph.nodes if item.kind == "INTEGRATION_VERIFICATION")
        domain_checks = {item.node_id for item in graph.nodes if item.kind == "DOMAIN_VERIFICATION"}
        self.assertEqual(set(integration.depends_on), domain_checks)
        self.assertTrue(domain_checks.issubset(set(graph.topological_order[:graph.topological_order.index(integration.node_id)])))

    def test_interface_contract_creates_producer_before_consumer_edge(self):
        graph = self.planner.plan(make_request())
        edge = next(item for item in graph.edges if item.interface_id == "IF-SW-HW")
        package_nodes = {item.package_id: item.node_id for item in graph.nodes if item.kind == "DOMAIN_WORK"}
        self.assertEqual(edge.source_node_id, package_nodes["WP-SW"])
        self.assertEqual(edge.target_node_id, package_nodes["WP-HW"])
        self.assertEqual(edge.reason, "VERSIONED_CROSS_DOMAIN_INTERFACE")

    def test_one_multidomain_work_package_is_not_artificially_split(self):
        package = WorkPackage(
            "WP-COMBINED", "Implement combined adapter",
            "Keep the cohesive implementation under one executor.",
            ("software_engineering", "hardware_embedded"), ("REQ-SW", "REQ-HW"),
        )
        graph = self.planner.plan(make_request(
            work_packages=(package,),
            interfaces=(),
        ))
        work_nodes = [item for item in graph.nodes if item.kind == "DOMAIN_WORK"]
        self.assertEqual(len(work_nodes), 1)
        self.assertEqual(set(work_nodes[0].domain_ids), {"software_engineering", "hardware_embedded"})

    def test_domain_verification_is_generated_per_package_and_domain(self):
        graph = self.planner.plan(make_request())
        checks = [item for item in graph.nodes if item.kind == "DOMAIN_VERIFICATION"]
        self.assertEqual(
            {(item.package_id, item.domain_ids[0]) for item in checks},
            {("WP-SW", "software_engineering"), ("WP-HW", "hardware_embedded")},
        )

    def test_unresolved_domain_ambiguity_blocks_plan(self):
        request = make_request(resolution=make_resolution(ResolutionStatus.NEEDS_CLARIFICATION))
        graph = self.planner.plan(request)
        self.assertEqual(graph.status, GraphStatus.BLOCKED_DOMAIN_RESOLUTION.value)
        self.assertEqual(graph.nodes, ())
        self.assertFalse(graph.may_execute)

    def test_provisional_resolution_requires_explicit_opt_in(self):
        request = make_request(resolution=make_resolution(ResolutionStatus.PROVISIONAL))
        blocked = self.planner.plan(request)
        self.assertEqual(blocked.status, GraphStatus.BLOCKED_DOMAIN_RESOLUTION.value)
        allowed = self.planner.plan(PlanRequest(**{
            **request.__dict__, "allow_provisional": True,
        }))
        self.assertEqual(allowed.status, GraphStatus.READY_WITH_UNCERTAINTY.value)
        self.assertTrue(any("provisional" in item.lower() for item in allowed.limitations))

    def test_out_of_taxonomy_does_not_fall_back_to_known_domain(self):
        graph = self.planner.plan(make_request(
            resolution=make_resolution(ResolutionStatus.OUT_OF_TAXONOMY),
        ))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_DOMAIN_RESOLUTION.value)
        self.assertEqual(graph.nodes, ())

    def test_missing_bundle_blocks_plan(self):
        graph = self.planner.plan(make_request(context_bundle=None))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)

    def test_expired_context_bundle_blocks_plan(self):
        bundle = make_bundle(expires_at=(NOW - timedelta(seconds=1)).isoformat())
        graph = self.planner.plan(make_request(context_bundle=bundle))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)
        self.assertTrue(any("expired" in item.lower() for item in graph.blockers))

    def test_workspace_and_snapshot_mismatch_block_plan(self):
        graph = self.planner.plan(make_request(workspace_id="other-workspace"))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)
        self.assertTrue(any("workspace" in item.lower() for item in graph.blockers))
        graph = self.planner.plan(make_request(snapshot_id="other-snapshot"))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)

    def test_task_and_taxonomy_pins_must_match_context(self):
        graph = self.planner.plan(make_request(context_bundle=make_bundle(task_id="other-task")))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)
        graph = self.planner.plan(make_request(context_bundle=make_bundle(taxonomy_version="2.0.0")))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)

    def test_context_budget_must_be_consistent(self):
        graph = self.planner.plan(make_request(
            context_bundle=make_bundle(estimated_input_tokens=1001, available_context_tokens=1000),
        ))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONTEXT.value)

    def test_secondary_domain_without_requirement_is_blocked(self):
        requirements = (make_requirements()[0],)
        package = WorkPackage("WP-SW", "Implement service", "Service.", ("software_engineering",), ("REQ-SW",))
        graph = self.planner.plan(make_request(
            requirements=requirements,
            work_packages=(package,),
            interfaces=(),
            integration_criteria=(),
        ))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_TRACEABILITY.value)
        self.assertTrue(any("hardware_embedded" in item for item in graph.blockers))

    def test_every_cross_domain_requirement_must_reach_integration_criteria(self):
        graph = self.planner.plan(make_request(
            integration_criteria=(
                IntegrationCriterion("INT-PARTIAL", "Only host is checked", "system_test", ("REQ-SW",)),
            ),
        ))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_TRACEABILITY.value)
        self.assertTrue(any("REQ-HW" in item for item in graph.blockers))

    def test_cross_domain_plan_requires_integration_criteria_even_with_one_package(self):
        package = WorkPackage(
            "WP-COMBINED", "Combined", "Cohesive cross-domain work.",
            ("software_engineering", "hardware_embedded"), ("REQ-SW", "REQ-HW"),
        )
        graph = self.planner.plan(make_request(
            work_packages=(package,), interfaces=(), integration_criteria=(),
        ))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_TRACEABILITY.value)

    def test_unresolved_conflict_blocks_without_silent_resolution(self):
        conflict = RequirementConflict(
            "CONFLICT-1", ("REQ-SW", "REQ-HW"),
            "Latency target conflicts with thermal envelope.",
        )
        graph = self.planner.plan(make_request(conflicts=(conflict,)))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_CONFLICT.value)
        self.assertEqual(graph.unresolved_conflicts, ("CONFLICT-1",))
        self.assertEqual(graph.nodes, ())

    def test_explicit_conflict_decision_is_preserved(self):
        conflict = RequirementConflict(
            "CONFLICT-1", ("REQ-SW", "REQ-HW"),
            "Latency target conflicts with thermal envelope.",
            "RESOLVED", "Prioritize thermal safety; defer peak latency.",
            "user-decision-17", ("evidence-thermal-01",),
        )
        graph = self.planner.plan(make_request(conflicts=(conflict,)))
        self.assertEqual(graph.status, GraphStatus.READY.value)
        self.assertEqual(graph.resolved_conflicts, ("CONFLICT-1",))

    def test_resolved_conflict_requires_decision_reference_and_rationale(self):
        conflict = RequirementConflict(
            "CONFLICT-1", ("REQ-SW", "REQ-HW"), "Conflict", "RESOLVED", "", "",
        )
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(conflicts=(conflict,)))

    def test_dependency_cycle_is_rejected(self):
        packages = (
            WorkPackage("WP-SW", "SW", "SW.", ("software_engineering",), ("REQ-SW",), ("WP-HW",)),
            WorkPackage("WP-HW", "HW", "HW.", ("hardware_embedded",), ("REQ-HW",), ("WP-SW",)),
        )
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(work_packages=packages, interfaces=()))

    def test_unknown_package_dependency_is_rejected(self):
        packages = (
            WorkPackage("WP-SW", "SW", "SW.", ("software_engineering",), ("REQ-SW",), ("MISSING",)),
            make_packages()[1],
        )
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(work_packages=packages))

    def test_interface_domain_mismatch_is_rejected(self):
        interface = InterfaceContract(
            "IF-BAD", "WP-SW", "WP-HW", "hardware_embedded", "software_engineering",
            "Invalid direction", "1.0.0", "AC-HW",
        )
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(interfaces=(interface,)))

    def test_interface_requires_versioned_contract_and_target_verification(self):
        interface = InterfaceContract(
            "IF-NO-VERSION", "WP-SW", "WP-HW", "software_engineering", "hardware_embedded",
            "", "", "UNKNOWN-CRITERION",
        )
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(interfaces=(interface,)))

    def test_delegation_defaults_to_one_executor(self):
        graph = self.planner.plan(make_request())
        self.assertTrue(all(item.status == "SINGLE_EXECUTOR_DEFAULT" for item in graph.delegation_assessments))
        self.assertTrue(all(not item.delegation_candidate for item in graph.nodes if item.kind == "DOMAIN_WORK"))

    def test_delegation_candidate_requires_independence_context_contract_and_positive_benefit(self):
        evidence = DelegationEvidence(
            True, True, True, 12.0, 3.0, "validated minutes saved",
            ("benchmark-11", "isolation-review-2"),
        )
        package = WorkPackage(
            "WP-SW", "Implement service", "Service.", ("software_engineering",),
            ("REQ-SW",), delegation_evidence=evidence,
        )
        graph = self.planner.plan(make_request(work_packages=(package, make_packages()[1])))
        assessment = next(item for item in graph.delegation_assessments if item.package_id == "WP-SW")
        work_node = next(item for item in graph.nodes if item.package_id == "WP-SW" and item.kind == "DOMAIN_WORK")
        self.assertTrue(assessment.eligible_as_candidate)
        self.assertEqual(assessment.status, "DELEGATION_CANDIDATE_NOT_AUTHORIZED")
        self.assertTrue(work_node.delegation_candidate)
        self.assertEqual(work_node.executor_mode, "SINGLE_EXECUTOR")
        self.assertFalse(graph.delegation_authorized)

    def test_delegation_is_not_eligible_when_overhead_exceeds_benefit(self):
        evidence = DelegationEvidence(
            True, True, True, 2.0, 5.0, "CPU-minutes",
            ("benchmark-11",),
        )
        package = WorkPackage(
            "WP-SW", "Implement service", "Service.", ("software_engineering",),
            ("REQ-SW",), delegation_evidence=evidence,
        )
        graph = self.planner.plan(make_request(work_packages=(package, make_packages()[1])))
        assessment = next(item for item in graph.delegation_assessments if item.package_id == "WP-SW")
        self.assertFalse(assessment.eligible_as_candidate)
        self.assertEqual(assessment.status, "SINGLE_EXECUTOR_REQUIRED")

    def test_incomplete_requirement_traceability_blocks_plan(self):
        packages = (make_packages()[0],)
        graph = self.planner.plan(make_request(work_packages=packages))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_TRACEABILITY.value)
        self.assertTrue(any("REQ-HW" in item for item in graph.blockers))

    def test_duplicate_requirement_ids_are_rejected(self):
        requirements = make_requirements() + (make_requirements()[0],)
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(requirements=requirements))

    def test_acceptance_criterion_ids_must_be_globally_unique(self):
        requirements = (
            RequirementSpec("REQ-SW", "SW", "software_engineering", "HIGH",
                (AcceptanceCriterion("DUP", "One", "test"),)),
            RequirementSpec("REQ-HW", "HW", "hardware_embedded", "HIGH",
                (AcceptanceCriterion("DUP", "Two", "test"),)),
        )
        with self.assertRaises(PlanningError):
            self.planner.plan(make_request(requirements=requirements))

    def test_planning_result_is_reproducible_for_identical_inputs(self):
        first = self.planner.plan(make_request())
        second = self.planner.plan(make_request())
        self.assertEqual(first.graph_id, second.graph_id)
        self.assertEqual(first.topological_order, second.topological_order)

    def test_unsupported_policy_block_is_never_overridden(self):
        graph = self.planner.plan(make_request(
            resolution=make_resolution(ResolutionStatus.BLOCKED_POLICY),
            allow_provisional=True,
        ))
        self.assertEqual(graph.status, GraphStatus.BLOCKED_DOMAIN_RESOLUTION.value)


if __name__ == "__main__":
    unittest.main()
