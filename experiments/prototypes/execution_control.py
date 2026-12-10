"""Experimental execution ledger and deterministic communication/completion gates.

Prototype only: SQLite triggers and a hash chain are tamper-evident safeguards,
not strong immutability against a process that controls the database file.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class MessageClass(str, Enum):
    USER_EXECUTION = "EXECUÇÃO DO USUÁRIO"
    PROGRESS = "ANDAMENTO"
    HUMAN_INTERVENTION = "INTERVENÇÃO HUMANA"
    FINAL = "CONCLUSÃO FINAL"


class ExecutionState(str, Enum):
    RECEIVED = "RECEIVED"
    INSPECTING = "INSPECTING"
    PLANNING = "PLANNING"
    RESEARCHING = "RESEARCHING"
    DESIGNING = "DESIGNING"
    PROTOTYPING = "PROTOTYPING"
    AUDITING = "AUDITING"
    CRITIQUING = "CRITIQUING"
    INTEGRATING = "INTEGRATING"
    VERIFYING = "VERIFYING"
    BLOCKED_HUMAN = "BLOCKED_HUMAN"
    COMPLETED = "COMPLETED"


class GateDecision(str, Enum):
    ALLOW = "ALLOW"
    SUPPRESS = "SUPPRESS"
    REJECT = "REJECT"


@dataclass(frozen=True)
class GateResult:
    decision: GateDecision
    reason: str


@dataclass(frozen=True)
class Message:
    kind: MessageClass
    title: str
    body: str
    verified_milestone: bool = False  # Legacy hint; never sufficient to authorize progress.
    human_action_required: bool = False
    new_information: bool = False
    stage_id: str | None = None
    stage_complete: bool = False
    acceptance_criteria: dict[str, bool] | None = None
    evidence_refs: tuple[str, ...] = ()
    next_action: str | None = None


class ExecutionLedger:
    """SQLite event log with a SHA-256 chain; one event per committed append."""

    def __init__(self, path: str | Path):
        self.path = str(path)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        return db

    @contextmanager
    def _connection(self):
        db = self._connect()
        try:
            yield db
        finally:
            db.close()

    def _initialize(self) -> None:
        with self._connection() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp_ns INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                prev_hash TEXT NOT NULL,
                event_hash TEXT NOT NULL UNIQUE
            )""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS events_no_update
                BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT, 'append-only ledger'); END""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS events_no_delete
                BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT, 'append-only ledger'); END""")

    @staticmethod
    def _canonical(value: Any) -> str:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

    def append(self, event_type: str, payload: dict[str, Any]) -> int:
        if not event_type.strip() or not isinstance(payload, dict):
            raise ValueError("event_type and object payload are required")
        encoded = self._canonical(payload)
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT seq,event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            prev_hash = row["event_hash"] if row else "0" * 64
            timestamp_ns = time.time_ns()
            body = {"timestamp_ns": timestamp_ns, "event_type": event_type, "payload": json.loads(encoded), "prev_hash": prev_hash}
            event_hash = hashlib.sha256(self._canonical(body).encode("utf-8")).hexdigest()
            cur = db.execute(
                "INSERT INTO events(timestamp_ns,event_type,payload,prev_hash,event_hash) VALUES(?,?,?,?,?)",
                (timestamp_ns, event_type, encoded, prev_hash, event_hash),
            )
            db.execute("COMMIT")
            return int(cur.lastrowid)

    def verify(self) -> bool:
        previous = "0" * 64
        with self._connection() as db:
            rows = db.execute("SELECT * FROM events ORDER BY seq").fetchall()
        for row in rows:
            body = {"timestamp_ns": row["timestamp_ns"], "event_type": row["event_type"], "payload": json.loads(row["payload"]), "prev_hash": row["prev_hash"]}
            expected = hashlib.sha256(self._canonical(body).encode("utf-8")).hexdigest()
            if row["prev_hash"] != previous or row["event_hash"] != expected:
                return False
            previous = row["event_hash"]
        return True

    def events(self) -> list[dict[str, Any]]:
        with self._connection() as db:
            rows = db.execute("SELECT seq,timestamp_ns,event_type,payload,prev_hash,event_hash FROM events ORDER BY seq").fetchall()
        return [{**dict(row), "payload": json.loads(row["payload"])} for row in rows]


class CommunicationGate:
    """Structured progress gate with optional append-only decision audit.

    Lexical conclusion checks are defense in depth, not semantic proof.
    """
    CONCLUSION_TERMS = ("concluído", "concluída", "finalizado", "finalizada", "resolvido", "resolvida", "entrega realizada", "finalizei", "finalizamos", "foi entregue", "está pronto", "está pronta")

    def __init__(
        self,
        ledger: ExecutionLedger | None = None,
        evidence_authority: Any = None,
        artifact_root: str | Path | None = None,
    ):
        self.ledger = ledger
        self.evidence_authority = evidence_authority
        self.artifact_root = artifact_root

    def _result(self, message: Message, decision: GateDecision, reason: str) -> GateResult:
        result = GateResult(decision, reason)
        if self.ledger is None:
            return result
        criteria = message.acceptance_criteria if isinstance(message.acceptance_criteria, dict) else {}
        refs = message.evidence_refs if isinstance(message.evidence_refs, (tuple, list)) else ()
        payload = {
            "message_class": message.kind.value if isinstance(message.kind, MessageClass) else str(message.kind),
            "decision": decision.value,
            "reason": reason,
            "title_sha256": hashlib.sha256(str(message.title).encode("utf-8")).hexdigest(),
            "body_sha256": hashlib.sha256(str(message.body).encode("utf-8")).hexdigest(),
            "stage_id": message.stage_id if isinstance(message.stage_id, str) else None,
            "stage_complete": message.stage_complete is True,
            "criterion_ids": sorted(key for key in criteria if isinstance(key, str)),
            "criteria_passed": bool(criteria) and all(value is True for value in criteria.values()),
            "evidence_refs": [ref for ref in refs if isinstance(ref, str)],
            "next_action_sha256": (
                hashlib.sha256(message.next_action.encode("utf-8")).hexdigest()
                if isinstance(message.next_action, str) else None
            ),
        }
        try:
            self.ledger.append("COMMUNICATION_GATE_DECISION", payload)
        except Exception:
            return GateResult(GateDecision.REJECT, "Falha ao registrar decisão do CommunicationGate; emissão bloqueada.")
        return result

    def evaluate(
        self,
        message: Message,
        *,
        next_action_available: bool,
        evidence_receipts: tuple[Any, ...] | list[Any] = (),
        expected_snapshot_id: str | None = None,
    ) -> GateResult:
        if not isinstance(message.kind, MessageClass):
            return self._result(message, GateDecision.REJECT, "Classe de mensagem inválida.")
        if not isinstance(message.title, str):
            return self._result(message, GateDecision.REJECT, "Título ausente ou malformado.")
        if not isinstance(message.body, str) or not message.body.strip():
            return self._result(message, GateDecision.REJECT, "Corpo da mensagem ausente ou malformado.")
        expected_prefix = f"[{message.kind.value}]"
        title = message.title.strip()
        if not title.startswith(expected_prefix):
            return self._result(message, GateDecision.REJECT, "Título não corresponde à classe declarada.")
        other_prefixes = [f"[{kind.value}]" for kind in MessageClass if kind != message.kind]
        if any(prefix in title for prefix in other_prefixes):
            return self._result(message, GateDecision.REJECT, "Título contém classes de mensagem conflitantes.")
        body = message.body.casefold()
        if message.kind == MessageClass.PROGRESS:
            if any(term in body for term in self.CONCLUSION_TERMS):
                return self._result(message, GateDecision.REJECT, "Mensagem de andamento contém linguagem de conclusão.")
            if not isinstance(message.stage_id, str) or not message.stage_id.strip():
                return self._result(message, GateDecision.SUPPRESS, "Etapa não identificada ou malformada.")
            if message.stage_complete is not True:
                return self._result(message, GateDecision.SUPPRESS, "A etapa ainda não foi declarada concluída.")
            criteria = message.acceptance_criteria
            if not isinstance(criteria, dict) or not criteria:
                return self._result(message, GateDecision.SUPPRESS, "Critérios de aceitação ausentes.")
            if any(not isinstance(key, str) or not key.strip() or value is not True
                   for key, value in criteria.items()):
                return self._result(message, GateDecision.SUPPRESS, "Há critérios de aceitação não satisfeitos.")
            if not isinstance(message.evidence_refs, (tuple, list)) or not message.evidence_refs or any(
                not isinstance(ref, str) or not ref.strip() for ref in message.evidence_refs
            ):
                return self._result(message, GateDecision.SUPPRESS, "Referências de evidência ausentes ou malformadas.")
            if not isinstance(message.next_action, str) or not message.next_action.strip():
                return self._result(message, GateDecision.SUPPRESS, "Próxima ação ausente ou malformada.")
            if message.new_information is not True:
                return self._result(message, GateDecision.SUPPRESS, "A mensagem não acrescenta informação útil.")
            if self.evidence_authority is None or not isinstance(expected_snapshot_id, str) or not expected_snapshot_id:
                return self._result(message, GateDecision.SUPPRESS, "Autoridade de evidência e snapshot esperado são obrigatórios.")
            try:
                evidence_check = self.evidence_authority.verify_progress_evidence(
                    evidence_receipts,
                    required_ids=set(message.evidence_refs),
                    expected_snapshot_id=expected_snapshot_id,
                    artifact_root=self.artifact_root,
                )
            except (AttributeError, OSError, TypeError, ValueError):
                return self._result(message, GateDecision.SUPPRESS, "Falha ao verificar evidências vinculadas.")
            if not evidence_check.valid:
                return self._result(
                    message, GateDecision.SUPPRESS,
                    f"Evidência não verificada: {evidence_check.reason}.",
                )
            return self._result(
                message,
                GateDecision.ALLOW,
                "Etapa concluída, critérios satisfeitos, evidências assinadas verificadas no snapshot e próxima ação especificada.",
            )
        if message.kind == MessageClass.HUMAN_INTERVENTION:
            if message.human_action_required is not True:
                return self._result(message, GateDecision.REJECT, "Intervenção humana sem dependência humana demonstrada.")
            return self._result(message, GateDecision.ALLOW, "Ação humana explicitamente necessária.")
        if message.kind == MessageClass.FINAL:
            return self._result(message, GateDecision.REJECT, "Conclusão deve passar pelo CompletionGate.")
        if message.kind == MessageClass.USER_EXECUTION and next_action_available and not message.new_information:
            return self._result(message, GateDecision.SUPPRESS, "Confirmação redundante; execução pode continuar.")
        return self._result(message, GateDecision.ALLOW, "Mensagem operacional necessária ou informativa.")


class CompletionGate:
    """Completion gate that verifies signed test/artifact receipts itself."""

    REQUIRED_STATES = {ExecutionState.VERIFYING}

    def evaluate(
        self,
        *,
        state: ExecutionState,
        required_criteria: set[str],
        criterion_evidence: dict[str, set[str]],
        required_artifacts: set[str],
        required_tests: set[str],
        evidence_receipts: list[Any],
        evidence_authority: Any,
        expected_snapshot_id: str,
        artifact_root: str | Path,
        human_blockers: set[str],
        pending_safe_actions: set[str],
        audit_recorded: bool,
    ) -> GateResult:
        if state not in self.REQUIRED_STATES:
            return GateResult(GateDecision.REJECT, "Estado de execução não permite conclusão.")
        declared_receipts = required_artifacts | required_tests
        referenced_receipts = set().union(*criterion_evidence.values()) if criterion_evidence else set()
        checks = [
            (required_criteria <= criterion_evidence.keys(), "Critérios sem evidência vinculada."),
            (all(criterion_evidence.get(item) for item in required_criteria), "Critérios sem evidência vinculada."),
            (referenced_receipts <= declared_receipts, "Critério referencia recibo não declarado."),
            (not human_blockers, "Há bloqueios humanos não resolvidos."),
            (not pending_safe_actions, "Ainda existem ações seguras e autorizadas pendentes."),
            (audit_recorded, "Auditoria final não registrada."),
        ]
        for passed, reason in checks:
            if not passed:
                return GateResult(GateDecision.REJECT, reason)
        try:
            evidence_check = evidence_authority.verify_completion_evidence(
                evidence_receipts,
                expected_snapshot_id=expected_snapshot_id,
                required_test_ids=required_tests,
                required_artifact_ids=required_artifacts,
                artifact_root=artifact_root,
            )
        except (AttributeError, OSError, TypeError, ValueError) as exc:
            return GateResult(GateDecision.REJECT, f"Falha ao verificar recibos: {type(exc).__name__}.")
        if not evidence_check.valid:
            return GateResult(GateDecision.REJECT, f"Evidência não verificada: {evidence_check.reason}.")
        return GateResult(GateDecision.ALLOW, "Critérios vinculados e todos os recibos assinados verificados.")


class ExecutionStateMachine:
    """Validates lifecycle transitions and records each accepted transition."""
    TRANSITIONS = {
        ExecutionState.RECEIVED: {ExecutionState.INSPECTING},
        ExecutionState.INSPECTING: {ExecutionState.PLANNING},
        ExecutionState.PLANNING: {ExecutionState.RESEARCHING, ExecutionState.DESIGNING},
        ExecutionState.RESEARCHING: {ExecutionState.DESIGNING},
        ExecutionState.DESIGNING: {ExecutionState.PROTOTYPING},
        ExecutionState.PROTOTYPING: {ExecutionState.AUDITING},
        ExecutionState.AUDITING: {ExecutionState.CRITIQUING},
        ExecutionState.CRITIQUING: {ExecutionState.INTEGRATING, ExecutionState.PROTOTYPING},
        ExecutionState.INTEGRATING: {ExecutionState.VERIFYING, ExecutionState.AUDITING},
        ExecutionState.VERIFYING: {ExecutionState.COMPLETED, ExecutionState.PROTOTYPING, ExecutionState.AUDITING},
        ExecutionState.BLOCKED_HUMAN: set(),
        ExecutionState.COMPLETED: set(),
    }

    def __init__(self, ledger: ExecutionLedger):
        self.ledger = ledger
        self.state: ExecutionState | None = None
        self._resume_state: ExecutionState | None = None

    def transition(self, target: ExecutionState, evidence: dict[str, Any] | None = None) -> int:
        if target == ExecutionState.BLOCKED_HUMAN:
            if self.state is None or self.state in {ExecutionState.COMPLETED, ExecutionState.BLOCKED_HUMAN}:
                raise ValueError("cannot enter human-blocked state from current state")
            self._resume_state = self.state
        elif self.state is None:
            if target != ExecutionState.RECEIVED:
                raise ValueError("first state must be RECEIVED")
        elif target not in self.TRANSITIONS[self.state]:
            raise ValueError(f"invalid transition: {self.state.value} -> {target.value}")
        seq = self.ledger.append("STATE_TRANSITION", {
            "from": self.state.value if self.state else None,
            "to": target.value,
            "evidence": evidence or {},
        })
        self.state = target
        return seq

    def resume(self, evidence: dict[str, Any] | None = None) -> int:
        if self.state != ExecutionState.BLOCKED_HUMAN or self._resume_state is None:
            raise ValueError("execution is not waiting for human intervention")
        target = self._resume_state
        seq = self.ledger.append("STATE_TRANSITION", {
            "from": ExecutionState.BLOCKED_HUMAN.value,
            "to": target.value,
            "evidence": evidence or {},
        })
        self.state = target
        self._resume_state = None
        return seq


def record_state(ledger: ExecutionLedger, state: ExecutionState, evidence: dict[str, Any] | None = None) -> int:
    """Low-level event helper; prefer ExecutionStateMachine for validated transitions."""
    return ledger.append("STATE_TRANSITION", {"state": state.value, "evidence": evidence or {}})
