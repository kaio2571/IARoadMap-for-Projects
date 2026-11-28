"""Experimental execution ledger and deterministic communication/completion gates.

This is a local prototype, not a production security boundary. SQLite events are
hash-chained and protected against ordinary UPDATE/DELETE through triggers.
"""
from __future__ import annotations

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
    verified_milestone: bool = False
    human_action_required: bool = False
    new_information: bool = False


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

    def _initialize(self) -> None:
        with self._connect() as db:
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
        with self._connect() as db:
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
        with self._connect() as db:
            rows = db.execute("SELECT * FROM events ORDER BY seq").fetchall()
        for row in rows:
            body = {"timestamp_ns": row["timestamp_ns"], "event_type": row["event_type"], "payload": json.loads(row["payload"]), "prev_hash": row["prev_hash"]}
            expected = hashlib.sha256(self._canonical(body).encode("utf-8")).hexdigest()
            if row["prev_hash"] != previous or row["event_hash"] != expected:
                return False
            previous = row["event_hash"]
        return True

    def events(self) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute("SELECT seq,timestamp_ns,event_type,payload,prev_hash,event_hash FROM events ORDER BY seq").fetchall()
        return [{**dict(row), "payload": json.loads(row["payload"])} for row in rows]


class CommunicationGate:
    """Suppresses nonessential updates and rejects class/body mismatches."""
    CONCLUSION_TERMS = ("concluído", "concluída", "finalizado", "finalizada", "resolvido", "resolvida", "entrega realizada")

    def evaluate(self, message: Message, *, next_action_available: bool) -> GateResult:
        expected_prefix = f"[{message.kind.value}]"
        if not message.title.strip().startswith(expected_prefix):
            return GateResult(GateDecision.REJECT, "Título não corresponde à classe declarada.")
        body = message.body.casefold()
        if message.kind == MessageClass.PROGRESS:
            if any(term in body for term in self.CONCLUSION_TERMS):
                return GateResult(GateDecision.REJECT, "Mensagem de andamento contém linguagem de conclusão.")
            if not message.verified_milestone:
                return GateResult(GateDecision.SUPPRESS, "Não existe marco verificável.")
            if not message.new_information:
                return GateResult(GateDecision.SUPPRESS, "A mensagem não acrescenta informação útil.")
            return GateResult(GateDecision.ALLOW, "Marco verificável e informação nova.")
        if message.kind == MessageClass.HUMAN_INTERVENTION:
            if not message.human_action_required:
                return GateResult(GateDecision.REJECT, "Intervenção humana sem dependência humana demonstrada.")
            return GateResult(GateDecision.ALLOW, "Ação humana explicitamente necessária.")
        if message.kind == MessageClass.FINAL:
            return GateResult(GateDecision.REJECT, "Conclusão deve passar pelo CompletionGate.")
        if message.kind == MessageClass.USER_EXECUTION and next_action_available and not message.new_information:
            return GateResult(GateDecision.SUPPRESS, "Confirmação redundante; execução pode continuar.")
        return GateResult(GateDecision.ALLOW, "Mensagem operacional necessária ou informativa.")


class CompletionGate:
    REQUIRED_STATES = {ExecutionState.VERIFYING}

    def evaluate(self, *, state: ExecutionState, required_criteria: set[str], satisfied_criteria: set[str], required_artifacts: set[str], verified_artifacts: set[str], required_tests: set[str], passed_tests: set[str], human_blockers: set[str], pending_safe_actions: set[str], audit_recorded: bool) -> GateResult:
        if state not in self.REQUIRED_STATES:
            return GateResult(GateDecision.REJECT, "Estado de execução não permite conclusão.")
        checks = [
            (required_criteria <= satisfied_criteria, "Critérios de aceitação pendentes."),
            (required_artifacts <= verified_artifacts, "Artefatos obrigatórios ausentes ou não verificados."),
            (required_tests <= passed_tests, "Testes obrigatórios não aprovados."),
            (not human_blockers, "Há bloqueios humanos não resolvidos."),
            (not pending_safe_actions, "Ainda existem ações seguras e autorizadas pendentes."),
            (audit_recorded, "Auditoria final não registrada."),
        ]
        for passed, reason in checks:
            if not passed:
                return GateResult(GateDecision.REJECT, reason)
        return GateResult(GateDecision.ALLOW, "Todos os gates de conclusão foram satisfeitos.")


def record_state(ledger: ExecutionLedger, state: ExecutionState, evidence: dict[str, Any] | None = None) -> int:
    return ledger.append("STATE_TRANSITION", {"state": state.value, "evidence": evidence or {}})
