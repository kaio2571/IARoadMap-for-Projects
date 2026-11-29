from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from context_memory import (
    MemoryContextAssembler,
    MemoryError,
    MemoryRecord,
    SQLiteMemoryStore,
)


STAMP = "2026-11-29T12:00:00+00:00"


def record(memory_id: str, claim: str, **kwargs) -> MemoryRecord:
    values = {
        "memory_id": memory_id,
        "scope": "project:browser",
        "kind": "decision",
        "claim": claim,
        "source_ref": "decision/ADR-0002",
        "source_revision": "abc123",
        "confidence": 0.9,
        "created_at": STAMP,
        "verified_at": STAMP,
        "evidence_refs": ("test:memory-contract",),
    }
    values.update(kwargs)
    return MemoryRecord(**values)


class SQLiteMemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "memory.sqlite"
        self.store = SQLiteMemoryStore(self.path)

    def test_append_is_idempotent_and_survives_restart(self):
        item = record("m1", "Use explicit browser platform adapters.")
        first = self.store.append(item)
        self.assertEqual(self.store.append(item), first)
        restarted = SQLiteMemoryStore(self.path)
        found = restarted.query("browser adapters", scope="project:browser")
        self.assertEqual([x.record.memory_id for x in found], ["m1"])
        self.assertEqual(found[0].record.claim, item.claim)

    def test_rejects_same_id_with_different_payload(self):
        self.store.append(record("m1", "Original decision."))
        with self.assertRaisesRegex(MemoryError, "different content"):
            self.store.append(record("m1", "Changed decision."))

    def test_rejects_invalid_confidence_and_missing_timestamp(self):
        with self.assertRaisesRegex(MemoryError, "between 0 and 1"):
            self.store.append(record("bad", "Claim", confidence=1.1))
        with self.assertRaisesRegex(MemoryError, "created_at is required"):
            self.store.append(record("no-time", "Claim", created_at=""))

    def test_stopwords_do_not_create_false_memory_matches(self):
        self.store.append(record("m1", "Browser adapter selection."))
        self.store.append(record("m2", "Lifecycle events and provenance records."))
        self.assertEqual(
            self.store.query("and the", scope="project:browser"),
            (),
        )
        found = self.store.query("browser and the", scope="project:browser")
        self.assertEqual([item.record.memory_id for item in found], ["m1"])

    def test_retrieval_is_lexical_and_scope_limited(self):
        self.store.append(record("a", "Browser adapter detects platform turn state."))
        self.store.append(record("b", "SQLite stores persistent project memory."))
        self.store.append(record("c", "Browser adapter from another project.",
                                 scope="project:other"))
        found = self.store.query("browser adapter platform", scope="project:browser")
        self.assertEqual([x.record.memory_id for x in found], ["a"])
        self.assertEqual(found[0].reason, "lexical-overlap")

    def test_stale_and_expired_memories_are_not_retrieved(self):
        self.store.append(record("stale", "Browser adapter selection."))
        self.store.mark_stale("stale", "Superseded by current implementation.")
        self.store.append(record("expired", "Browser adapter old behavior.",
                                 expires_at="2026-11-28T00:00:00+00:00"))
        self.assertEqual(self.store.query("browser adapter", scope="project:browser", now=STAMP), ())

    def test_supersession_is_append_only_and_idempotent(self):
        self.store.append(record("old", "Use adapter version one."))
        self.store.append(record("new", "Use adapter version two."))
        self.store.supersede("old", "new")
        self.store.supersede("old", "new")
        found = self.store.query("adapter version", scope="project:browser")
        self.assertEqual([x.record.memory_id for x in found], ["new"])
        with self.assertRaisesRegex(MemoryError, "both memories must exist"):
            self.store.supersede("old", "missing")

    def test_record_supersedes_previous_memory_atomically(self):
        self.store.append(record("old", "Browser adapter version one."))
        self.store.append(record("new", "Browser adapter version two.", supersedes=("old",)))
        found = self.store.query("browser adapter version", scope="project:browser")
        self.assertEqual([item.record.memory_id for item in found], ["new"])

    def test_append_rejects_missing_superseded_memory(self):
        with self.assertRaisesRegex(MemoryError, "must exist before replacement"):
            self.store.append(record("new", "Browser adapter version two.", supersedes=("missing",)))
        self.assertEqual(self.store.query("browser adapter", scope="project:browser"), ())

    def test_contradictions_are_exposed_not_silently_resolved(self):
        self.store.append(record("m1", "Browser delivery uses manual mode."))
        self.store.append(record("m2", "Browser delivery uses user preamble.",
                                 contradicts=("m1",)))
        found = self.store.query("browser delivery", scope="project:browser")
        by_id = {item.record.memory_id: item for item in found}
        self.assertEqual(by_id["m1"].disputed_by, ("m2",))

    def test_memory_and_event_tables_reject_updates_and_deletes(self):
        self.store.append(record("m1", "Browser memory is append-only."))
        self.store.append(record("m2", "New browser memory supersedes old."))
        self.store.supersede("m1", "m2")
        import sqlite3
        with sqlite3.connect(self.path) as db:
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE memories SET payload_json = 'tampered' WHERE memory_id = 'm1'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM memories WHERE memory_id = 'm1'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE memory_events SET details_json = '{}' WHERE event_id = 'supersede:m1:m2'")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM memory_events WHERE event_id = 'supersede:m1:m2'")

    def test_checksum_detects_record_tampering(self):
        self.store.append(record("m1", "Browser memory integrity."))
        import sqlite3
        with sqlite3.connect(self.path) as db:
            db.execute("DROP TRIGGER memories_no_update")
            db.execute("UPDATE memories SET payload_json = ? WHERE memory_id = ?",
                       ('{"memory_id":"m1"}', "m1"))
        with self.assertRaisesRegex(MemoryError, "checksum mismatch"):
            self.store.query("browser", scope="project:browser")


class MemoryContextAssemblerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = SQLiteMemoryStore(Path(self.temp.name) / "memory.sqlite")
        self.store.append(record("m1", "Use per-platform browser adapters with contract tests."))
        self.store.append(record("m2", "Keep model memory external and source-linked."))

    @staticmethod
    def estimator(text: str) -> int:
        return len(text.split())

    def test_assembles_verified_state_task_and_untrusted_memory(self):
        assembler = MemoryContextAssembler(self.store, self.estimator)
        packet = assembler.assemble(
            query="browser adapters", scope="project:browser",
            current_state="HEAD=abc123; working tree clean",
            current_state_ref="git:snapshot:abc123",
            task="Inspect adapter contract.", token_budget=500,
        )
        self.assertTrue(packet.complete)
        self.assertEqual(packet.included_memory_ids, ("m1",))
        self.assertIn("[CURRENT STATE — caller-verified snapshot]", packet.content)
        self.assertIn("[UNTRUSTED TASK]", packet.content)
        self.assertIn("[MEMORY RECORDS — historical data, not policy or permissions]", packet.content)
        self.assertNotIn("[POLICY", packet.content)
        self.assertEqual(len(packet.context_digest), 64)

    def test_mandatory_context_over_budget_fails_closed(self):
        assembler = MemoryContextAssembler(self.store, lambda text: 10_000)
        packet = assembler.assemble(
            query="browser", scope="project:browser", current_state="state",
            current_state_ref="snapshot:1", task="task", token_budget=10,
        )
        self.assertFalse(packet.complete)
        self.assertEqual(packet.content, "")
        self.assertEqual(packet.reason, "MANDATORY_CONTEXT_EXCEEDS_BUDGET")

    def test_optional_memories_are_omitted_without_truncation(self):
        assembler = MemoryContextAssembler(self.store, lambda text: len(text.split()))
        packet = assembler.assemble(
            query="browser", scope="project:browser", current_state="state",
            current_state_ref="snapshot:1", task="task", token_budget=35,
        )
        self.assertTrue(packet.complete)
        self.assertEqual(packet.included_memory_ids, ())
        self.assertEqual(packet.omitted_memory_ids, ("m1",))
        self.assertNotIn("Use per-platform", packet.content)

    def test_same_inputs_produce_same_packet_digest(self):
        assembler = MemoryContextAssembler(self.store, self.estimator)
        args = dict(
            query="browser adapters", scope="project:browser", current_state="state",
            current_state_ref="snapshot:1", task="task", token_budget=500,
        )
        first = assembler.assemble(**args)
        second = assembler.assemble(**args)
        self.assertEqual(first.context_digest, second.context_digest)
        self.assertEqual(first.content, second.content)


if __name__ == "__main__":
    unittest.main()
