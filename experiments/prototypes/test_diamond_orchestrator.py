from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from interdisciplinary_planner import (
    AcceptanceCriterion,
    IntegrationCriterion,
    InterdisciplinaryPlanner,
    PlanRequest,
    RequirementSpec,
    WorkPackage,
)

from diamond_orchestrator import (
    CheckResult,
    ConflictResolution,
    DiamondError,
    DiamondOrchestrator,
    GateCheck,
    GateReport,
    GateVerdict,
    IndependentVerification,
    REQUIRED_GATES,
    WorkerClaim,
    WorkerFinding,
    WorkerResult,
)
from execution_control import ExecutionLedger


TASK_ID = "diamond-task-001"
SNAPSHOT_ID = "git:abc123"
CONTEXT_ID = "context-bundle-001"
ARTIFACT_DIGEST = "a" * 64


def make_graph(**overrides):
    nodes = (
        SimpleNamespace(node_id="work-1", kind="DOMAIN_WORK", package_id="wp-1"),
        SimpleNamespace(node_id="verify-1", kind="DOMAIN_VERIFICATION", package_id="wp-1"),
        SimpleNamespace(node_id="work-2", kind="DOMAIN_WORK", package_id="wp-2"),
        SimpleNamespace(node_id="verify-2", kind="DOMAIN_VERIFICATION", package_id="wp-2"),
        SimpleNamespace(node_id="integration", kind="INTEGRATION_VERIFICATION", package_id=None),
    )
    edges = (
        SimpleNamespace(source_node_id="work-1", target_node_id="verify-1"),
        SimpleNamespace(source_node_id="work-2", target_node_id="verify-2"),
        SimpleNamespace(source_node_id="verify-1", target_node_id="integration"),
        SimpleNamespace(source_node_id="verify-2", target_node_id="integration"),
    )
    graph = {
        "graph_id": "taskgraph-001",
        "task_id": TASK_ID,
        "status": "READY",
        "nodes": nodes,
        "edges": edges,
        "topological_order": ("work-1", "work-2", "verify-1", "verify-2", "integration"),
        "context_bundle_id": CONTEXT_ID,
        "snapshot_id": SNAPSHOT_ID,
        "may_execute": False,
        "delegation_authorized": False,
    }
    graph.update(overrides)
    return graph


def make_worker(
    worker_id,
    package_id,
    *,
    status="COMPLETED",
    claims=(),
    findings=(),
    snapshot=SNAPSHOT_ID,
    context=CONTEXT_ID,
):
    return WorkerResult(
        worker_id=worker_id,
        task_id=TASK_ID,
        work_package_id=package_id,
        input_snapshot_id=snapshot,
        context_bundle_id=context,
        status=status,
        claims=tuple(claims),
        findings=tuple(findings),
        artifact_refs=(f"artifact:{worker_id}",),
        limitations=(),
    )


def make_gate_report(gate_id, *, verdict="PASS", report_id=None, review_round="INDEPENDENT",
                     snapshot=SNAPSHOT_ID, digest=ARTIFACT_DIGEST):
    is_pass = verdict == "PASS"
    checks = (
        GateCheck(
            check_id=f"{gate_id}.check-1",
            result=CheckResult.PASS.value if is_pass else CheckResult.FAIL.value,
            finding="Critério de revisão avaliado.",
            severity="info" if is_pass else "high",
            evidence_refs=("evidence:review-1",),
            requirement_ids=("REQ-001",),
        ),
    )
    return GateReport(
        schema_version="0.1.0",
        report_id=report_id or f"report:{gate_id}:{review_round}",
        gate_id=gate_id,
        agent_profile_version="0.1.0",
        task_id=TASK_ID,
        artifact_snapshot_id=snapshot,
        artifact_digest=digest,
        review_round=review_round,
        scope=("architecture/diamond-agent-orchestration.md",),
        verdict=verdict,
        checks=checks,
        blocking_findings=("Falha material encontrada.",) if verdict == "FAIL" else (),
        residual_risks=(),
        required_actions=(),
        limitations=("Revisão não executada.",) if verdict == "INCONCLUSIVE" else (),
        created_at=datetime.now(timezone.utc).isoformat(),
    )


def make_real_planner_graph():
    now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    resolution = SimpleNamespace(
        intent="implement",
        primary_domain_id="software_engineering",
        secondary_domain_ids=("hardware_embedded",),
        status="MULTI_DOMAIN",
        taxonomy_version="1.0.0",
        domain_resolution_id="resolution-real-001",
        task_id="task-001",
    )
    bundle = SimpleNamespace(
        bundle_id="bundle-real-001",
        manifest_hash="b" * 64,
        status="READY",
        task_id="task-001",
        workspace_id="workspace-real",
        snapshot_id="snapshot-real",
        taxonomy_version="1.0.0",
        primary_domain_id="software_engineering",
        secondary_domain_ids=("hardware_embedded",),
        estimated_input_tokens=200,
        available_context_tokens=2048,
        expires_at=(now + timedelta(hours=1)).isoformat(),
        limitations=(),
        uncertainties=(),
    )
    requirements = (
        RequirementSpec(
            "REQ-SW", "Implement the service", "software_engineering", "HIGH",
            (AcceptanceCriterion("AC-SW", "Service contract tests pass", "automated_test"),),
        ),
        RequirementSpec(
            "REQ-HW", "Implement the hardware adapter", "hardware_embedded", "HIGH",
            (AcceptanceCriterion("AC-HW", "Adapter conformance passes", "bench_test"),),
        ),
    )
    packages = (
        WorkPackage(
            "WP-SW", "Service", "Implement the host service.",
            ("software_engineering",), ("REQ-SW",), deliverables=("service",),
        ),
        WorkPackage(
            "WP-HW", "Hardware adapter", "Implement the hardware adapter.",
            ("hardware_embedded",), ("REQ-HW",),
            depends_on_package_ids=("WP-SW",), deliverables=("adapter",),
        ),
    )
    request = PlanRequest(
        task_id="task-001",
        task="Build a service and hardware adapter.",
        resolution=resolution,
        context_bundle=bundle,
        requirements=requirements,
        work_packages=packages,
        integration_criteria=(
            IntegrationCriterion(
                "INT-001", "End-to-end service and adapter pass", "system_test",
                ("REQ-SW", "REQ-HW"),
            ),
        ),
        workspace_id="workspace-real",
        snapshot_id="snapshot-real",
        allow_provisional=False,
        now=now,
    )
    return InterdisciplinaryPlanner().plan(request)


class DiamondPlannerIntegrationTests(unittest.TestCase):
    def test_consumes_real_interdisciplinary_planner_graph_and_preserves_contracts(self):
        graph = make_real_planner_graph()
        self.assertEqual(graph.status, "READY")
        self.assertFalse(graph.may_execute)
        self.assertFalse(graph.delegation_authorized)
        orchestrator = DiamondOrchestrator(graph, artifact_digest=ARTIFACT_DIGEST)

        packets = orchestrator.build_review_packets(("architecture/diamond-agent-orchestration.md",))
        self.assertEqual(tuple(packet.gate_id for packet in packets), REQUIRED_GATES)
        self.assertTrue(all(packet.task_id == graph.task_id for packet in packets))
        self.assertTrue(all(packet.snapshot_id == graph.snapshot_id for packet in packets))

        orchestrator.record_worker_result(WorkerResult(
            "real-worker-sw", graph.task_id, "WP-SW", graph.snapshot_id,
            graph.context_bundle_id, "COMPLETED",
        ))
        orchestrator.record_worker_result(WorkerResult(
            "real-worker-hw", graph.task_id, "WP-HW", graph.snapshot_id,
            graph.context_bundle_id, "COMPLETED",
        ))
        confrontation = orchestrator.confront()
        self.assertEqual(set(confrontation.covered_work_packages), {"WP-SW", "WP-HW"})
        self.assertEqual(confrontation.missing_work_packages, ())
        proposal = orchestrator.converge()
        self.assertEqual(proposal.status, "READY_FOR_INDEPENDENT_VERIFICATION")
        self.assertFalse(proposal.may_execute)
        self.assertFalse(proposal.delegation_authorized)


class DiamondGraphValidationTests(unittest.TestCase):
    def test_accepts_existing_non_executable_task_graph_contract(self):
        orchestrator = DiamondOrchestrator(make_graph(), artifact_digest=ARTIFACT_DIGEST)
        self.assertEqual(orchestrator.task_id, TASK_ID)
        self.assertEqual(orchestrator.phase.value, "PLANNED")

    def test_rejects_graph_that_can_execute_or_authorize_delegation(self):
        with self.assertRaises(DiamondError):
            DiamondOrchestrator(make_graph(may_execute=True), artifact_digest=ARTIFACT_DIGEST)
        with self.assertRaises(DiamondError):
            DiamondOrchestrator(make_graph(delegation_authorized=True), artifact_digest=ARTIFACT_DIGEST)

    def test_rejects_unknown_or_blocked_graph_status(self):
        with self.assertRaises(DiamondError):
            DiamondOrchestrator(make_graph(status="BLOCKED_CONFLICT"), artifact_digest=ARTIFACT_DIGEST)

    def test_rejects_invalid_topological_order_and_cycle(self):
        with self.assertRaises(DiamondError):
            DiamondOrchestrator(
                make_graph(topological_order=("verify-1", "work-1", "work-2", "verify-2", "integration")),
                artifact_digest=ARTIFACT_DIGEST,
            )
        cyclic_edges = (
            SimpleNamespace(source_node_id="work-1", target_node_id="verify-1"),
            SimpleNamespace(source_node_id="verify-1", target_node_id="work-1"),
        )
        with self.assertRaises(DiamondError):
            DiamondOrchestrator(make_graph(edges=cyclic_edges), artifact_digest=ARTIFACT_DIGEST)

    def test_rejects_graph_without_work_packages(self):
        nodes = (SimpleNamespace(node_id="verify", kind="INTEGRATION_VERIFICATION", package_id=None),)
        with self.assertRaises(DiamondError):
            DiamondOrchestrator(
                make_graph(nodes=nodes, edges=(), topological_order=("verify",)),
                artifact_digest=ARTIFACT_DIGEST,
            )


class DiamondWorkerAndConvergenceTests(unittest.TestCase):
    def setUp(self):
        self.orchestrator = DiamondOrchestrator(make_graph(), artifact_digest=ARTIFACT_DIGEST)

    def test_rejects_worker_result_for_wrong_task_snapshot_context_or_package(self):
        with self.assertRaises(DiamondError):
            self.orchestrator.record_worker_result(
                WorkerResult("w1", "wrong-task", "wp-1", SNAPSHOT_ID, CONTEXT_ID, "COMPLETED")
            )
        with self.assertRaises(DiamondError):
            self.orchestrator.record_worker_result(
                make_worker("w1", "wp-1", snapshot="git:stale")
            )
        with self.assertRaises(DiamondError):
            self.orchestrator.record_worker_result(
                make_worker("w1", "wp-1", context="stale-context")
            )
        with self.assertRaises(DiamondError):
            self.orchestrator.record_worker_result(make_worker("w1", "unknown-package"))

    def test_rejects_duplicate_worker_ids_and_invalid_claim_stances(self):
        self.orchestrator.record_worker_result(make_worker("w1", "wp-1"))
        with self.assertRaises(DiamondError):
            self.orchestrator.record_worker_result(make_worker("w1", "wp-2"))
        bad = make_worker(
            "w2", "wp-2",
            claims=(WorkerClaim("c1", "runtime", "Runtime works", "MAYBE"),),
        )
        with self.assertRaises(DiamondError):
            self.orchestrator.record_worker_result(bad)

    def test_confrontation_deduplicates_claims_and_preserves_contradictions(self):
        self.orchestrator.record_worker_result(make_worker(
            "w1", "wp-1",
            claims=(
                WorkerClaim("c1", "scheduler.capacity", "Two parallel generations fit.", "SUPPORTS", ("evidence:1",)),
                WorkerClaim("c2", "scheduler.capacity", "Two parallel generations fit.", "SUPPORTS", ()),
            ),
            findings=(WorkerFinding("f1", "medium", "Queue starvation is possible.", ("evidence:f1",)),),
        ))
        self.orchestrator.record_worker_result(make_worker(
            "w2", "wp-2",
            claims=(
                WorkerClaim("c3", "scheduler.capacity", "Two parallel generations do not fit.", "CONTRADICTS", ("evidence:2",)),
            ),
            findings=(WorkerFinding("f2", "medium", "Queue starvation is possible.", ("evidence:f2",)),),
        ))
        report = self.orchestrator.confront()
        self.assertEqual(len(report.duplicate_claim_groups), 1)
        self.assertEqual(set(report.duplicate_claim_groups[0]), {"c1", "c2"})
        self.assertEqual(len(report.conflicts), 1)
        self.assertEqual(report.conflicts[0].subject_key, "scheduler.capacity")
        self.assertEqual(report.unsupported_claim_ids, ("c2",))
        self.assertEqual(len(report.findings), 1)
        self.assertEqual(set(report.findings[0].evidence_refs), {"evidence:f1", "evidence:f2"})

    def test_convergence_blocks_missing_work_packages_and_noncompleted_workers(self):
        self.orchestrator.record_worker_result(make_worker("w1", "wp-1", status="PARTIAL"))
        report = self.orchestrator.confront()
        self.assertEqual(report.missing_work_packages, ("wp-2",))
        proposal = self.orchestrator.converge()
        self.assertEqual(proposal.status, "BLOCKED_WORK_COVERAGE")
        self.assertFalse(proposal.may_execute)

    def test_convergence_does_not_choose_conflicting_claim_by_majority(self):
        self.orchestrator.record_worker_result(make_worker(
            "w1", "wp-1",
            claims=(WorkerClaim("c1", "backend.contract", "Contract A", "SUPPORTS", ("ev:a",)),),
        ))
        self.orchestrator.record_worker_result(make_worker(
            "w2", "wp-2",
            claims=(WorkerClaim("c2", "backend.contract", "Contract B", "CONTRADICTS", ("ev:b",)),),
        ))
        proposal = self.orchestrator.converge()
        self.assertEqual(proposal.status, "BLOCKED_CONFLICT")
        self.assertEqual(proposal.unresolved_conflicts, ("backend.contract",))

    def test_conflict_requires_explicit_authority_and_decision_reference(self):
        self.orchestrator.record_worker_result(make_worker(
            "w1", "wp-1",
            claims=(WorkerClaim("c1", "backend.contract", "Contract A", "SUPPORTS", ("ev:a",)),),
        ))
        self.orchestrator.record_worker_result(make_worker(
            "w2", "wp-2",
            claims=(WorkerClaim("c2", "backend.contract", "Contract B", "CONTRADICTS", ("ev:b",)),),
        ))
        with self.assertRaises(DiamondError):
            self.orchestrator.converge((
                ConflictResolution("backend.contract", "c1", "decision:001", "MODEL"),
            ))
        proposal = self.orchestrator.converge((
            ConflictResolution("backend.contract", "c1", "decision:human-001", "HUMAN"),
        ))
        self.assertEqual(proposal.status, "READY_FOR_INDEPENDENT_VERIFICATION")
        self.assertEqual(proposal.claims[0].resolution_status, "RESOLUTION_RECORDED_NOT_REVERIFIED")
        self.assertFalse(proposal.delegation_authorized)

    def test_rejects_conflict_resolution_for_wrong_claim_or_unknown_subject(self):
        self.orchestrator.record_worker_result(make_worker(
            "w1", "wp-1",
            claims=(WorkerClaim("c1", "contract", "Option A", "SUPPORTS", ("ev:a",)),),
        ))
        self.orchestrator.record_worker_result(make_worker(
            "w2", "wp-2",
            claims=(WorkerClaim("c2", "contract", "Option B", "CONTRADICTS", ("ev:b",)),),
        ))
        with self.assertRaises(DiamondError):
            self.orchestrator.converge((
                ConflictResolution("contract", "missing", "decision:001", "HUMAN"),
            ))
        with self.assertRaises(DiamondError):
            self.orchestrator.converge((
                ConflictResolution("not-a-conflict", "c1", "decision:001", "HUMAN"),
            ))


class DiamondGateTests(unittest.TestCase):
    def setUp(self):
        self.orchestrator = DiamondOrchestrator(make_graph(), artifact_digest=ARTIFACT_DIGEST)

    def test_builds_five_independent_review_packets_on_same_snapshot(self):
        packets = self.orchestrator.build_review_packets(("architecture/diamond-agent-orchestration.md",))
        self.assertEqual(tuple(packet.gate_id for packet in packets), REQUIRED_GATES)
        self.assertEqual({packet.snapshot_id for packet in packets}, {SNAPSHOT_ID})
        self.assertEqual({packet.artifact_digest for packet in packets}, {ARTIFACT_DIGEST})
        self.assertTrue(all(packet.skill_ids and packet.review_instructions for packet in packets))

    def test_gate_summary_is_incomplete_until_all_five_reports_arrive(self):
        self.orchestrator.submit_gate_report(make_gate_report(REQUIRED_GATES[0]))
        summary = self.orchestrator.gate_summary()
        self.assertEqual(summary.status, "INCOMPLETE")
        self.assertEqual(len(summary.missing_gate_ids), 4)

    def test_all_five_pass_yield_pass(self):
        for gate_id in REQUIRED_GATES:
            self.orchestrator.submit_gate_report(make_gate_report(gate_id))
        self.assertEqual(self.orchestrator.gate_summary().status, "PASS")

    def test_one_fail_cannot_be_overridden_by_four_passes(self):
        for gate_id in REQUIRED_GATES:
            verdict = "FAIL" if gate_id == "gate.security" else "PASS"
            self.orchestrator.submit_gate_report(make_gate_report(gate_id, verdict=verdict))
        summary = self.orchestrator.gate_summary()
        self.assertEqual(summary.status, "FAIL")
        self.assertEqual(summary.blocking_gate_ids, ("gate.security",))

    def test_inconclusive_gate_blocks_aggregate_pass(self):
        for gate_id in REQUIRED_GATES:
            verdict = "INCONCLUSIVE" if gate_id == "gate.performance" else "PASS"
            self.orchestrator.submit_gate_report(make_gate_report(gate_id, verdict=verdict))
        self.assertEqual(self.orchestrator.gate_summary().status, "INCONCLUSIVE")

    def test_refinement_gate_cannot_override_security_failure(self):
        for gate_id in REQUIRED_GATES:
            verdict = "FAIL" if gate_id == "gate.security" else "PASS"
            self.orchestrator.submit_gate_report(make_gate_report(gate_id, verdict=verdict))
        self.assertEqual(self.orchestrator.gate_summary().status, "FAIL")

    def test_rejects_report_for_other_snapshot_or_digest(self):
        with self.assertRaises(DiamondError):
            self.orchestrator.submit_gate_report(
                make_gate_report("gate.security", snapshot="git:stale")
            )
        with self.assertRaises(DiamondError):
            self.orchestrator.submit_gate_report(
                make_gate_report("gate.security", digest="b" * 64)
            )

    def test_pass_report_requires_evidence_for_each_passing_check(self):
        report = make_gate_report("gate.security")
        broken = GateReport(
            **{
                **report.__dict__,
                "checks": (GateCheck("SEC-01", "PASS", "No evidence", evidence_refs=()),),
            }
        )
        with self.assertRaises(DiamondError):
            self.orchestrator.submit_gate_report(broken)

    def test_recheck_supersedes_current_gate_but_preserves_history(self):
        self.orchestrator.submit_gate_report(
            make_gate_report("gate.security", verdict="FAIL", report_id="security-first")
        )
        self.orchestrator.submit_gate_report(
            make_gate_report("gate.security", verdict="PASS", report_id="security-recheck", review_round="RECHECK")
        )
        self.assertEqual(len(self.orchestrator.gate_history), 2)
        self.assertEqual(self.orchestrator.gate_summary().verdicts[0], ("gate.security", "PASS"))


class DiamondDeliveryAndLedgerTests(unittest.TestCase):
    def setUp(self):
        self.orchestrator = DiamondOrchestrator(make_graph(), artifact_digest=ARTIFACT_DIGEST)
        self.orchestrator.record_worker_result(make_worker("w1", "wp-1"))
        self.orchestrator.record_worker_result(make_worker("w2", "wp-2"))
        self.orchestrator.converge()

    def approve_all_gates(self):
        for gate_id in REQUIRED_GATES:
            self.orchestrator.submit_gate_report(make_gate_report(gate_id))

    def test_accept_requires_all_gates_and_independent_verification(self):
        verification = IndependentVerification(
            "verification-001", TASK_ID, SNAPSHOT_ID, "PASS", ("evidence:verification",)
        )
        with self.assertRaises(DiamondError):
            self.orchestrator.accept(verification)
        self.approve_all_gates()
        manifest = self.orchestrator.accept(verification)
        self.assertEqual(manifest.status, "ACCEPTED")
        self.assertFalse(manifest.may_execute)
        self.assertEqual(self.orchestrator.phase.value, "ACCEPTED")

    def test_accept_rejects_wrong_snapshot_or_empty_evidence(self):
        self.approve_all_gates()
        with self.assertRaises(DiamondError):
            self.orchestrator.accept(
                IndependentVerification("v1", TASK_ID, "git:other", "PASS", ("ev:1",))
            )
        with self.assertRaises(DiamondError):
            self.orchestrator.accept(
                IndependentVerification("v2", TASK_ID, SNAPSHOT_ID, "PASS", ())
            )

    def test_execution_ledger_records_diamond_events_and_verifies_hash_chain(self):
        with TemporaryDirectory() as folder:
            ledger = ExecutionLedger(Path(folder) / "diamond.sqlite")
            orchestrator = DiamondOrchestrator(make_graph(), artifact_digest=ARTIFACT_DIGEST, ledger=ledger)
            orchestrator.record_worker_result(make_worker("ledger-w1", "wp-1"))
            orchestrator.record_worker_result(make_worker("ledger-w2", "wp-2"))
            orchestrator.converge()
            for gate_id in REQUIRED_GATES:
                orchestrator.submit_gate_report(make_gate_report(gate_id))
            orchestrator.accept(
                IndependentVerification("ledger-verification", TASK_ID, SNAPSHOT_ID, "PASS", ("ev:ledger",))
            )
            self.assertTrue(ledger.verify())
            event_types = [event["event_type"] for event in ledger.events()]
            self.assertIn("DIAMOND_PLAN_ACCEPTED", event_types)
            self.assertIn("DIAMOND_WORKER_RESULT_RECORDED", event_types)
            self.assertIn("DIAMOND_CONVERGENCE_PROPOSED", event_types)
            self.assertIn("DIAMOND_GATE_REPORT_RECORDED", event_types)
            self.assertIn("DIAMOND_OUTPUT_ACCEPTED", event_types)

    def test_ledger_failure_prevents_worker_result_from_being_committed_in_memory(self):
        class BrokenLedger:
            def append(self, event_type, payload):
                raise OSError("ledger unavailable")

        orchestrator = DiamondOrchestrator(make_graph(), artifact_digest=ARTIFACT_DIGEST)
        orchestrator.ledger = BrokenLedger()
        with self.assertRaises(DiamondError):
            orchestrator.record_worker_result(make_worker("w1", "wp-1"))
        self.assertEqual(orchestrator.worker_results, ())


if __name__ == "__main__":
    unittest.main()
