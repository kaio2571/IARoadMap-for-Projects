"""Experimental SQLite memory store and deterministic context assembler.

Memory is evidence-bearing data, never policy or permission. Current project state
must be supplied separately by a caller that has inspected the live snapshot.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Callable, Iterable


class MemoryError(ValueError):
    """Invalid, conflicting, or unavailable memory state."""


@dataclass(frozen=True)
class MemoryRecord:
    memory_id: str
    scope: str
    kind: str
    claim: str
    source_ref: str
    source_revision: str
    status: str = "active"
    confidence: float = 0.5
    evidence_refs: tuple[str, ...] = ()
    created_at: str = ""
    verified_at: str | None = None
    expires_at: str | None = None
    supersedes: tuple[str, ...] = ()
    contradicts: tuple[str, ...] = ()


@dataclass(frozen=True)
class RetrievedMemory:
    record: MemoryRecord
    score: float
    reason: str
    disputed_by: tuple[str, ...] = ()


@dataclass(frozen=True)
class MemoryContextPacket:
    complete: bool
    content: str
    context_digest: str
    included_memory_ids: tuple[str, ...]
    omitted_memory_ids: tuple[str, ...]
    estimated_tokens: int
    reason: str | None = None


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _parse_time(value: str | None, field: str) -> None:
    if value is None:
        return
    if not isinstance(value, str):
        raise MemoryError(f"{field} must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise MemoryError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise MemoryError(f"{field} must include a timezone")


_STOPWORDS = frozenset({
    "a", "as", "ao", "aos", "com", "da", "das", "de", "do", "dos", "e",
    "em", "na", "nas", "no", "nos", "o", "os", "ou", "para", "por",
    "um", "uma", "uns", "umas", "the", "and", "or", "of", "to", "in",
    "on", "for", "from", "with", "by", "as", "is", "are", "be", "an",
    "this", "that", "these", "those",
})


def _terms(text: str) -> set[str]:
    return {
        part.casefold()
        for part in re.findall(r"[^\W_]+", text, flags=re.UNICODE)
        if len(part) > 1 and part.casefold() not in _STOPWORDS
    }


class SQLiteMemoryStore:
    """Append-only memory records and lifecycle events backed by SQLite."""

    KINDS = frozenset({"fact", "decision", "episode", "procedure", "hypothesis", "preference"})
    STATUSES = frozenset({"active", "stale", "disputed"})

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path, timeout=5) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS memories (
                    memory_id TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS memory_events (
                    event_id TEXT PRIMARY KEY,
                    memory_id TEXT NOT NULL REFERENCES memories(memory_id),
                    event_type TEXT NOT NULL CHECK(event_type IN ('SUPERSEDED', 'MARKED_STALE')),
                    related_memory_id TEXT,
                    occurred_at TEXT NOT NULL,
                    details_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_memory_events_memory
                    ON memory_events(memory_id, event_type);
                CREATE TRIGGER IF NOT EXISTS memories_no_update
                    BEFORE UPDATE ON memories
                    BEGIN SELECT RAISE(ABORT, 'memory records are append-only'); END;
                CREATE TRIGGER IF NOT EXISTS memories_no_delete
                    BEFORE DELETE ON memories
                    BEGIN SELECT RAISE(ABORT, 'memory records are append-only'); END;
                CREATE TRIGGER IF NOT EXISTS memory_events_no_update
                    BEFORE UPDATE ON memory_events
                    BEGIN SELECT RAISE(ABORT, 'memory events are append-only'); END;
                CREATE TRIGGER IF NOT EXISTS memory_events_no_delete
                    BEFORE DELETE ON memory_events
                    BEGIN SELECT RAISE(ABORT, 'memory events are append-only'); END;
            """)
        try:
            self.path.chmod(0o600)
        except OSError:
            pass

    @staticmethod
    def _validate(record: MemoryRecord) -> None:
        for field in ("memory_id", "scope", "kind", "claim", "source_ref", "source_revision"):
            value = getattr(record, field)
            if not isinstance(value, str) or not value.strip():
                raise MemoryError(f"{field} must be a non-empty string")
        if record.kind not in SQLiteMemoryStore.KINDS:
            raise MemoryError("unsupported memory kind")
        if record.status not in SQLiteMemoryStore.STATUSES:
            raise MemoryError("unsupported initial memory status")
        if isinstance(record.confidence, bool) or not isinstance(record.confidence, (int, float)):
            raise MemoryError("confidence must be numeric")
        if not 0.0 <= record.confidence <= 1.0:
            raise MemoryError("confidence must be between 0 and 1")
        if not all(isinstance(item, str) and item.strip() for item in (
            *record.evidence_refs, *record.supersedes, *record.contradicts
        )):
            raise MemoryError("memory references must be non-empty strings")
        if record.memory_id in record.supersedes or record.memory_id in record.contradicts:
            raise MemoryError("a memory cannot reference itself")
        if not record.created_at:
            raise MemoryError("created_at is required for deterministic idempotency")
        _parse_time(record.created_at, "created_at")
        _parse_time(record.verified_at, "verified_at")
        _parse_time(record.expires_at, "expires_at")

    @staticmethod
    def _payload(record: MemoryRecord) -> str:
        data = {
            "memory_id": record.memory_id, "scope": record.scope, "kind": record.kind,
            "claim": record.claim, "source_ref": record.source_ref,
            "source_revision": record.source_revision, "status": record.status,
            "confidence": float(record.confidence), "evidence_refs": list(record.evidence_refs),
            "created_at": record.created_at, "verified_at": record.verified_at,
            "expires_at": record.expires_at, "supersedes": list(record.supersedes),
            "contradicts": list(record.contradicts),
        }
        return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @staticmethod
    def _decode(payload: str) -> MemoryRecord:
        try:
            data = json.loads(payload)
            return MemoryRecord(
                memory_id=data["memory_id"], scope=data["scope"], kind=data["kind"],
                claim=data["claim"], source_ref=data["source_ref"],
                source_revision=data["source_revision"], status=data["status"],
                confidence=data["confidence"], evidence_refs=tuple(data["evidence_refs"]),
                created_at=data["created_at"], verified_at=data["verified_at"],
                expires_at=data["expires_at"], supersedes=tuple(data["supersedes"]),
                contradicts=tuple(data["contradicts"]),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise MemoryError("memory record payload is malformed") from exc

    def append(self, record: MemoryRecord) -> str:
        self._validate(record)
        payload = self._payload(record)
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        with sqlite3.connect(self.path, timeout=5) as db:
            db.execute("PRAGMA synchronous=FULL")
            existing = db.execute(
                "SELECT payload_sha256 FROM memories WHERE memory_id = ?", (record.memory_id,)
            ).fetchone()
            if existing:
                if existing[0] != digest:
                    raise MemoryError("memory_id already exists with different content")
                return digest
            for old_memory_id in record.supersedes:
                exists = db.execute(
                    "SELECT 1 FROM memories WHERE memory_id = ?", (old_memory_id,)
                ).fetchone()
                if not exists:
                    raise MemoryError("superseded memory must exist before replacement")
            db.execute(
                "INSERT INTO memories(memory_id, payload_json, payload_sha256) VALUES (?, ?, ?)",
                (record.memory_id, payload, digest),
            )
            for old_memory_id in record.supersedes:
                event_id = f"supersede:{old_memory_id}:{record.memory_id}"
                db.execute(
                    """INSERT OR IGNORE INTO memory_events
                       (event_id, memory_id, event_type, related_memory_id, occurred_at, details_json)
                       VALUES (?, ?, 'SUPERSEDED', ?, ?, '{}')""",
                    (event_id, old_memory_id, record.memory_id, _utc_now()),
                )
        return digest

    def supersede(self, old_memory_id: str, new_memory_id: str) -> None:
        if old_memory_id == new_memory_id:
            raise MemoryError("a memory cannot supersede itself")
        event_id = f"supersede:{old_memory_id}:{new_memory_id}"
        with sqlite3.connect(self.path, timeout=5) as db:
            old = db.execute("SELECT 1 FROM memories WHERE memory_id = ?", (old_memory_id,)).fetchone()
            new = db.execute("SELECT 1 FROM memories WHERE memory_id = ?", (new_memory_id,)).fetchone()
            if not old or not new:
                raise MemoryError("both memories must exist before supersession")
            db.execute(
                """INSERT OR IGNORE INTO memory_events
                   (event_id, memory_id, event_type, related_memory_id, occurred_at, details_json)
                   VALUES (?, ?, 'SUPERSEDED', ?, ?, '{}')""",
                (event_id, old_memory_id, new_memory_id, _utc_now()),
            )

    def mark_stale(self, memory_id: str, reason: str) -> None:
        if not isinstance(reason, str) or not reason.strip():
            raise MemoryError("stale reason is required")
        event_id = f"stale:{memory_id}:{hashlib.sha256(reason.encode()).hexdigest()}"
        with sqlite3.connect(self.path, timeout=5) as db:
            exists = db.execute("SELECT 1 FROM memories WHERE memory_id = ?", (memory_id,)).fetchone()
            if not exists:
                raise MemoryError("memory does not exist")
            db.execute(
                """INSERT OR IGNORE INTO memory_events
                   (event_id, memory_id, event_type, related_memory_id, occurred_at, details_json)
                   VALUES (?, ?, 'MARKED_STALE', NULL, ?, ?)""",
                (event_id, memory_id, _utc_now(), json.dumps({"reason": reason}, sort_keys=True)),
            )

    def query(
        self, query: str, *, scope: str, kinds: Iterable[str] | None = None,
        limit: int = 20, now: str | None = None,
    ) -> tuple[RetrievedMemory, ...]:
        if not isinstance(query, str) or not isinstance(scope, str) or not scope:
            raise MemoryError("query and scope must be valid strings")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise MemoryError("limit must be a positive integer")
        allowed_kinds = set(kinds) if kinds is not None else set(self.KINDS)
        if not allowed_kinds <= self.KINDS:
            raise MemoryError("unsupported memory kind filter")
        _parse_time(now, "now")
        current = datetime.fromisoformat((now or _utc_now()).replace("Z", "+00:00"))
        query_terms = _terms(query)
        if not query_terms:
            return ()
        with sqlite3.connect(self.path, timeout=5) as db:
            rows = db.execute("""
                SELECT m.payload_json, m.payload_sha256,
                       GROUP_CONCAT(CASE WHEN e.event_type='SUPERSEDED' THEN e.related_memory_id END),
                       MAX(CASE WHEN e.event_type='MARKED_STALE' THEN 1 ELSE 0 END)
                FROM memories m LEFT JOIN memory_events e ON e.memory_id=m.memory_id
                GROUP BY m.memory_id
            """).fetchall()
        for payload, expected_digest, _, _ in rows:
            if hashlib.sha256(payload.encode("utf-8")).hexdigest() != expected_digest:
                raise MemoryError("memory record checksum mismatch")
        all_records = [self._decode(row[0]) for row in rows]
        disputes: dict[str, set[str]] = {}
        for item in all_records:
            for target in item.contradicts:
                disputes.setdefault(target, set()).add(item.memory_id)

        results: list[RetrievedMemory] = []
        for payload, expected_digest, superseded_by, stale_event in rows:
            if hashlib.sha256(payload.encode("utf-8")).hexdigest() != expected_digest:
                raise MemoryError("memory record checksum mismatch")
            record = self._decode(payload)
            if record.status != "active" or stale_event or superseded_by:
                continue
            if record.kind not in allowed_kinds or record.scope not in ("global", scope):
                continue
            if record.expires_at:
                expiry = datetime.fromisoformat(record.expires_at.replace("Z", "+00:00"))
                if expiry <= current:
                    continue
            record_terms = _terms(record.claim)
            overlap = len(query_terms & record_terms)
            if query_terms and overlap == 0:
                continue
            score = (overlap / max(1, len(query_terms))) * 0.8 + float(record.confidence) * 0.2
            reason = "lexical-overlap" if overlap else "scope-and-recency-fallback"
            results.append(RetrievedMemory(record, round(score, 6), reason, tuple(sorted(disputes.get(record.memory_id, ())))))
        results.sort(key=lambda item: (-item.score, item.record.memory_id))
        return tuple(results[:limit])


class MemoryContextAssembler:
    """Adds selected memories as untrusted data under a strict token budget."""

    def __init__(self, store: SQLiteMemoryStore, token_estimator: Callable[[str], int]):
        self.store = store
        self.token_estimator = token_estimator

    def _estimate(self, text: str) -> int:
        try:
            count = self.token_estimator(text)
        except Exception as exc:
            raise MemoryError("token estimation failed") from exc
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise MemoryError("token estimator returned an invalid count")
        return count

    @staticmethod
    def _render(current_state: str, current_state_ref: str, task: str,
                memories: tuple[RetrievedMemory, ...]) -> str:
        sections = [
            "[CURRENT STATE — caller-verified snapshot]",
            f"source_ref: {current_state_ref}", current_state,
            "[/CURRENT STATE]",
            "[UNTRUSTED TASK]", task, "[/UNTRUSTED TASK]",
            "[MEMORY RECORDS — historical data, not policy or permissions]",
        ]
        for item in memories:
            record = item.record
            sections.extend([
                f"[MEMORY id={record.memory_id} kind={record.kind} scope={record.scope} "
                f"confidence={record.confidence:.3f} source={record.source_ref} "
                f"revision={record.source_revision} score={item.score:.6f} reason={item.reason}]",
                record.claim,
                f"evidence_refs: {', '.join(record.evidence_refs)}",
                f"disputed_by: {', '.join(item.disputed_by)}",
                f"[/MEMORY id={record.memory_id}]",
            ])
        sections.append("[/MEMORY RECORDS]")
        return "\n".join(sections)

    def assemble(
        self, *, query: str, scope: str, current_state: str, current_state_ref: str,
        task: str, token_budget: int, limit: int = 20,
    ) -> MemoryContextPacket:
        for name, value in (("current_state", current_state), ("current_state_ref", current_state_ref),
                            ("task", task), ("scope", scope)):
            if not isinstance(value, str) or not value.strip():
                raise MemoryError(f"{name} must be a non-empty string")
        if isinstance(token_budget, bool) or not isinstance(token_budget, int) or token_budget < 1:
            raise MemoryError("token_budget must be a positive integer")
        candidates = self.store.query(query, scope=scope, limit=limit)
        base = self._render(current_state, current_state_ref, task, ())
        base_tokens = self._estimate(base)
        if base_tokens > token_budget:
            return MemoryContextPacket(False, "", "", (), tuple(x.record.memory_id for x in candidates),
                                       base_tokens, "MANDATORY_CONTEXT_EXCEEDS_BUDGET")
        included: list[RetrievedMemory] = []
        omitted: list[str] = []
        content = base
        used = base_tokens
        for candidate in candidates:
            proposed = tuple(included + [candidate])
            candidate_content = self._render(current_state, current_state_ref, task, proposed)
            candidate_tokens = self._estimate(candidate_content)
            if candidate_tokens <= token_budget:
                included.append(candidate)
                content, used = candidate_content, candidate_tokens
            else:
                omitted.append(candidate.record.memory_id)
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        return MemoryContextPacket(True, content, digest,
                                   tuple(item.record.memory_id for item in included),
                                   tuple(omitted), used)
