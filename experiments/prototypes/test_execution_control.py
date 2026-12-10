import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path

from evidence_authority import EvidenceAuthority, TestObservation
from execution_control import (
    CommunicationGate, CompletionGate, ExecutionLedger, ExecutionState,
    ExecutionStateMachine, GateDecision, Message, MessageClass,
)


class LedgerTests(unittest.TestCase):
    def test_append_verify_and_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = ExecutionLedger(Path(d) / "ledger.sqlite")
            ledger.append("STATE", {"state": "RECEIVED"})
            ledger.append("STATE", {"state": "INSPECTING"})
            self.assertTrue(ledger.verify())
            self.assertEqual(len(ledger.events()), 2)

    def test_update_and_delete_are_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = ExecutionLedger(Path(d) / "ledger.sqlite")
            ledger.append("NOTE", {"x": 1})
            db = sqlite3.connect(ledger.path)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE events SET event_type='tampered'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM events")
            db.close()

    def test_hash_chain_detects_tampering_after_trigger_removal(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = ExecutionLedger(Path(d) / "ledger.sqlite")
            ledger.append("NOTE", {"x": 1})
            db = sqlite3.connect(ledger.path)
            db.execute("DROP TRIGGER events_no_update")
            db.execute("UPDATE events SET payload='{}'")
            db.commit()
            db.close()
            self.assertFalse(ledger.verify())

    def test_reopen_preserves_verified_history(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ledger.sqlite"
            ExecutionLedger(path).append("NOTE", {"persisted": True})
            reopened = ExecutionLedger(path)
            self.assertTrue(reopened.verify())
            self.assertEqual(reopened.events()[0]["payload"], {"persisted": True})

    def test_concurrent_appends_preserve_hash_chain(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = ExecutionLedger(Path(d) / "ledger.sqlite")
            errors = []
            def append_item(index):
                try:
                    ledger.append("CONCURRENT", {"index": index})
                except Exception as exc:
                    errors.append(exc)
            threads = [threading.Thread(target=append_item, args=(i,)) for i in range(8)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            self.assertEqual(errors, [])
            self.assertEqual(len(ledger.events()), 8)
            self.assertTrue(ledger.verify())


class CommunicationGateTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = "snapshot-sha256:progress-test"
        self.authority = EvidenceAuthority(b"p" * 32)
        now = time.time_ns()
        self.progress_receipt = self.authority.issue_test_receipt(
            TestObservation(
                ("/usr/bin/python3", "-m", "unittest"), 0,
                b"progress evidence", b"", now, now + 1, "test-runner",
            ),
            self.snapshot,
        )
        self.gate = CommunicationGate(evidence_authority=self.authority)

    def test_suppresses_redundant_execution_ack(self):
        msg = Message(MessageClass.USER_EXECUTION, "[EXECUÇÃO DO USUÁRIO]", "Vou começar.")
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_suppresses_progress_without_milestone(self):
        msg = Message(MessageClass.PROGRESS, "[ANDAMENTO]", "Estou analisando.", new_information=True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_allows_progress_only_with_completed_stage_and_evidence(self):
        msg = Message(
            MessageClass.PROGRESS,
            "[ANDAMENTO]",
            "A revisão do contrato passou pelos critérios definidos; agora vou integrar o gate.",
            verified_milestone=True,
            new_information=True,
            stage_id="contract-review",
            stage_complete=True,
            acceptance_criteria={"all_sections_reviewed": True, "invariants_preserved": True},
            evidence_refs=(self.progress_receipt.evidence_id,),
            next_action="Integrar o contrato ao CommunicationGate.",
        )
        result = self.gate.evaluate(
            msg, next_action_available=True,
            evidence_receipts=[self.progress_receipt],
            expected_snapshot_id=self.snapshot,
        )
        self.assertEqual(result.decision, GateDecision.ALLOW, result.reason)

    def test_progress_rejects_missing_signed_receipt(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada; próxima ação definida.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True},
            evidence_refs=("missing-receipt",), next_action="Executar testes.",
        )
        result = self.gate.evaluate(
            msg, next_action_available=True, evidence_receipts=[],
            expected_snapshot_id=self.snapshot,
        )
        self.assertEqual(result.decision, GateDecision.SUPPRESS)
        self.assertIn("missing evidence", result.reason)

    def test_progress_rejects_snapshot_mismatch(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada; próxima ação definida.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True},
            evidence_refs=(self.progress_receipt.evidence_id,), next_action="Executar testes.",
        )
        result = self.gate.evaluate(
            msg, next_action_available=True,
            evidence_receipts=[self.progress_receipt],
            expected_snapshot_id="different-snapshot",
        )
        self.assertEqual(result.decision, GateDecision.SUPPRESS)
        self.assertIn("snapshot mismatch", result.reason)

    def test_progress_requires_evidence_authority(self):
        gate = CommunicationGate()
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada; próxima ação definida.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True},
            evidence_refs=(self.progress_receipt.evidence_id,), next_action="Executar testes.",
        )
        result = gate.evaluate(
            msg, next_action_available=True,
            evidence_receipts=[self.progress_receipt],
            expected_snapshot_id=self.snapshot,
        )
        self.assertEqual(result.decision, GateDecision.SUPPRESS)

    def test_legacy_milestone_flag_is_not_sufficient(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Um marco foi observado.",
            verified_milestone=True, new_information=True,
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_requires_completed_stage(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "A análise parcial identificou um risco.",
            new_information=True, stage_id="analysis", stage_complete=False,
            acceptance_criteria={"reviewed": True}, evidence_refs=("report:1",),
            next_action="Continuar a análise.",
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_requires_all_acceptance_criteria(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "A etapa foi revisada.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True, "approved": False},
            evidence_refs=("report:1",), next_action="Executar testes.",
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_requires_evidence_references(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "A etapa foi revisada.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True},
            next_action="Executar testes.",
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_requires_next_action(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "A etapa foi revisada.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True}, evidence_refs=("report:1",),
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_requires_boolean_true_for_stage_completion(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada.",
            new_information=True, stage_id="review", stage_complete=1,
            acceptance_criteria={"reviewed": True}, evidence_refs=("report:1",),
            next_action="Executar testes.",
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_gate_rejects_empty_message_body(self):
        msg = Message(MessageClass.USER_EXECUTION, "[EXECUÇÃO DO USUÁRIO]", " ")
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)

    def test_progress_rejects_malformed_stage_id(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada.",
            new_information=True, stage_id=42, stage_complete=True,
            acceptance_criteria={"reviewed": True}, evidence_refs=("report:1",),
            next_action="Executar testes.",
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_rejects_string_instead_of_evidence_collection(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True}, evidence_refs="report:1",
            next_action="Executar testes.",
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_progress_rejects_malformed_next_action(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa revisada.",
            new_information=True, stage_id="review", stage_complete=True,
            acceptance_criteria={"reviewed": True}, evidence_refs=("report:1",),
            next_action=123,
        )
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_rejects_conclusion_language_in_progress(self):
        msg = Message(MessageClass.PROGRESS, "[ANDAMENTO]", "A tarefa foi concluída.", True, False, True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)

    def test_records_gate_decisions_in_append_only_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = ExecutionLedger(Path(d) / "ledger.sqlite")
            gate = CommunicationGate(ledger=ledger, evidence_authority=self.authority)
            msg = Message(
                MessageClass.PROGRESS, "[ANDAMENTO]", "Etapa validada; próxima ação definida.",
                new_information=True, stage_id="review", stage_complete=True,
                acceptance_criteria={"reviewed": True},
                evidence_refs=(self.progress_receipt.evidence_id,),
                next_action="Executar integração.",
            )
            result = gate.evaluate(
                msg, next_action_available=True,
                evidence_receipts=[self.progress_receipt],
                expected_snapshot_id=self.snapshot,
            )
            self.assertEqual(result.decision, GateDecision.ALLOW, result.reason)
            events = ledger.events()
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["event_type"], "COMMUNICATION_GATE_DECISION")
            self.assertEqual(events[0]["payload"]["decision"], "ALLOW")
            self.assertNotIn("body", events[0]["payload"])
            self.assertTrue(ledger.verify())

    def test_ledger_failure_fails_closed(self):
        class BrokenLedger:
            def append(self, event_type, payload):
                raise OSError("disk unavailable")

        gate = CommunicationGate(ledger=BrokenLedger())
        msg = Message(MessageClass.USER_EXECUTION, "[EXECUÇÃO DO USUÁRIO]", "Executar tarefa.")
        result = gate.evaluate(msg, next_action_available=False)
        self.assertEqual(result.decision, GateDecision.REJECT)
        self.assertIn("registrar", result.reason)

    def test_rejects_wrong_title_class(self):
        msg = Message(MessageClass.PROGRESS, "Atualização", "marco", True, False, True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)

    def test_requires_real_human_dependency(self):
        msg = Message(MessageClass.HUMAN_INTERVENTION, "[INTERVENÇÃO HUMANA]", "Preciso de algo.")
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)

    def test_rejects_conflicting_class_in_title(self):
        msg = Message(
            MessageClass.PROGRESS,
            "[ANDAMENTO] [CONCLUSÃO FINAL]",
            "Marco validado; próxima etapa em execução.",
            True, False, True,
        )
        self.assertEqual(
            self.gate.evaluate(msg, next_action_available=False).decision,
            GateDecision.REJECT,
        )

    def test_rejects_unlisted_conclusion_phrase_in_progress(self):
        msg = Message(
            MessageClass.PROGRESS, "[ANDAMENTO]",
            "Finalizei a implementação.", True, False, True,
        )
        self.assertEqual(
            self.gate.evaluate(msg, next_action_available=False).decision,
            GateDecision.REJECT,
        )


class StateMachineTests(unittest.TestCase):
    def test_happy_path_and_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = ExecutionLedger(Path(d) / "ledger.sqlite")
            machine = ExecutionStateMachine(ledger)
            for state in [ExecutionState.RECEIVED, ExecutionState.INSPECTING,
                          ExecutionState.PLANNING, ExecutionState.DESIGNING,
                          ExecutionState.PROTOTYPING, ExecutionState.AUDITING,
                          ExecutionState.CRITIQUING, ExecutionState.INTEGRATING,
                          ExecutionState.VERIFYING]:
                machine.transition(state)
            self.assertEqual(machine.state, ExecutionState.VERIFYING)
            self.assertTrue(ledger.verify())

    def test_rejects_skipped_state(self):
        with tempfile.TemporaryDirectory() as d:
            machine = ExecutionStateMachine(ExecutionLedger(Path(d) / "ledger.sqlite"))
            with self.assertRaises(ValueError):
                machine.transition(ExecutionState.DESIGNING)

    def test_human_block_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            machine = ExecutionStateMachine(ExecutionLedger(Path(d) / "ledger.sqlite"))
            machine.transition(ExecutionState.RECEIVED)
            machine.transition(ExecutionState.INSPECTING)
            machine.transition(ExecutionState.BLOCKED_HUMAN, {"reason": "credential"})
            machine.resume({"resolved": True})
            self.assertEqual(machine.state, ExecutionState.INSPECTING)

    def test_completed_state_is_terminal(self):
        with tempfile.TemporaryDirectory() as d:
            machine = ExecutionStateMachine(ExecutionLedger(Path(d) / "ledger.sqlite"))
            for state in [ExecutionState.RECEIVED, ExecutionState.INSPECTING,
                          ExecutionState.PLANNING, ExecutionState.DESIGNING,
                          ExecutionState.PROTOTYPING, ExecutionState.AUDITING,
                          ExecutionState.CRITIQUING, ExecutionState.INTEGRATING,
                          ExecutionState.VERIFYING, ExecutionState.COMPLETED]:
                machine.transition(state)
            with self.assertRaises(ValueError):
                machine.transition(ExecutionState.INSPECTING)


class CompletionGateTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.artifact_root = self.root / "artifacts"
        self.artifact_root.mkdir()
        self.artifact_path = self.artifact_root / "result.txt"
        self.artifact_path.write_text("validated artifact", encoding="utf-8")
        self.snapshot = "snapshot-sha256:abc123"
        self.authority = EvidenceAuthority(b"e" * 32)
        self.artifact_receipt = self.authority.issue_artifact_receipt(
            self.artifact_root, "result.txt", self.snapshot
        )
        now = time.time_ns()
        self.test_receipt = self.authority.issue_test_receipt(
            TestObservation(
                ("/usr/bin/python3", "-m", "unittest"), 0,
                b"Ran tests: OK", b"", now, now + 100, "isolated-runner",
            ),
            self.snapshot,
        )
        self.gate = CompletionGate()
        self.valid = dict(
            state=ExecutionState.VERIFYING,
            required_criteria={"C1"},
            criterion_evidence={"C1": {self.artifact_receipt.evidence_id, self.test_receipt.evidence_id}},
            required_artifacts={self.artifact_receipt.evidence_id},
            required_tests={self.test_receipt.evidence_id},
            evidence_receipts=[self.artifact_receipt, self.test_receipt],
            evidence_authority=self.authority,
            expected_snapshot_id=self.snapshot,
            artifact_root=self.artifact_root,
            human_blockers=set(), pending_safe_actions=set(), audit_recorded=True,
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def test_all_gates_allow_completion_with_verified_receipts(self):
        self.assertEqual(self.gate.evaluate(**self.valid).decision, GateDecision.ALLOW)

    def test_pending_criterion_blocks_completion(self):
        args = {**self.valid, "criterion_evidence": {}}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_failed_test_receipt_blocks_completion(self):
        now = time.time_ns()
        failed = self.authority.issue_test_receipt(
            TestObservation(("/usr/bin/python3", "-m", "unittest"), 1, b"FAIL", b"trace", now, now + 1, "runner"),
            self.snapshot,
        )
        args = {
            **self.valid,
            "required_tests": {failed.evidence_id},
            "evidence_receipts": [self.artifact_receipt, failed],
            "criterion_evidence": {"C1": {self.artifact_receipt.evidence_id, failed.evidence_id}},
        }
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_tampered_receipt_blocks_completion(self):
        from dataclasses import replace
        forged = replace(
            self.test_receipt,
            payload={**self.test_receipt.payload, "exit_code": 0, "runner_id": "forged"},
        )
        args = {**self.valid, "evidence_receipts": [self.artifact_receipt, forged]}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_snapshot_mismatch_blocks_completion(self):
        args = {**self.valid, "expected_snapshot_id": "different-snapshot"}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_modified_artifact_blocks_completion(self):
        self.artifact_path.write_text("modified", encoding="utf-8")
        self.assertEqual(self.gate.evaluate(**self.valid).decision, GateDecision.REJECT)

    def test_pending_safe_action_blocks_completion(self):
        args = {**self.valid, "pending_safe_actions": {"inspect-next-file"}}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_audit_required(self):
        args = {**self.valid, "audit_recorded": False}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_wrong_state_blocks_completion(self):
        args = {**self.valid, "state": ExecutionState.PROTOTYPING}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_criterion_cannot_reference_undeclared_receipt(self):
        args = {**self.valid, "criterion_evidence": {"C1": {"unverified-id"}}}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)


if __name__ == "__main__":
    unittest.main()
