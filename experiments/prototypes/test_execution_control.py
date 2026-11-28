import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path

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
        self.gate = CommunicationGate()

    def test_suppresses_redundant_execution_ack(self):
        msg = Message(MessageClass.USER_EXECUTION, "[EXECUÇÃO DO USUÁRIO]", "Vou começar.")
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_suppresses_progress_without_milestone(self):
        msg = Message(MessageClass.PROGRESS, "[ANDAMENTO]", "Estou analisando.", new_information=True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.SUPPRESS)

    def test_allows_verified_progress_without_conclusion(self):
        msg = Message(MessageClass.PROGRESS, "[ANDAMENTO]", "O contrato foi revisado; agora vou criar testes.", True, False, True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=True).decision, GateDecision.ALLOW)

    def test_rejects_conclusion_language_in_progress(self):
        msg = Message(MessageClass.PROGRESS, "[ANDAMENTO]", "A tarefa foi concluída.", True, False, True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)

    def test_rejects_wrong_title_class(self):
        msg = Message(MessageClass.PROGRESS, "Atualização", "marco", True, False, True)
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)

    def test_requires_real_human_dependency(self):
        msg = Message(MessageClass.HUMAN_INTERVENTION, "[INTERVENÇÃO HUMANA]", "Preciso de algo.")
        self.assertEqual(self.gate.evaluate(msg, next_action_available=False).decision, GateDecision.REJECT)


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
        self.gate = CompletionGate()
        self.valid = dict(
            state=ExecutionState.VERIFYING,
            required_criteria={"C1"}, satisfied_criteria={"C1"},
            required_artifacts={"A1"}, verified_artifacts={"A1"},
            required_tests={"T1"}, passed_tests={"T1"},
            human_blockers=set(), pending_safe_actions=set(), audit_recorded=True,
        )

    def test_all_gates_allow_completion(self):
        self.assertEqual(self.gate.evaluate(**self.valid).decision, GateDecision.ALLOW)

    def test_pending_criterion_blocks_completion(self):
        args = {**self.valid, "satisfied_criteria": set()}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_unrun_test_blocks_completion(self):
        args = {**self.valid, "passed_tests": set()}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_pending_safe_action_blocks_completion(self):
        args = {**self.valid, "pending_safe_actions": {"inspect-next-file"}}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_audit_required(self):
        args = {**self.valid, "audit_recorded": False}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)

    def test_wrong_state_blocks_completion(self):
        args = {**self.valid, "state": ExecutionState.PROTOTYPING}
        self.assertEqual(self.gate.evaluate(**args).decision, GateDecision.REJECT)


if __name__ == "__main__":
    unittest.main()
