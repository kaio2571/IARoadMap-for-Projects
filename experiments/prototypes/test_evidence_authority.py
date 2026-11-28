import tempfile
import time
import unittest
from pathlib import Path

from evidence_authority import EvidenceAuthority, TestObservation


class EvidenceAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.authority = EvidenceAuthority(b"k" * 32)
        self.snapshot = "snapshot-001"

    def test_artifact_receipt_verifies_against_current_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "artifact.txt").write_text("verified output", encoding="utf-8")
            receipt = self.authority.issue_artifact_receipt(root, "artifact.txt", self.snapshot)
            result = self.authority.verify_receipt(
                receipt, expected_snapshot_id=self.snapshot, artifact_root=root
            )
            self.assertTrue(result.valid)

    def test_artifact_change_invalidates_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "artifact.txt"
            target.write_text("original", encoding="utf-8")
            receipt = self.authority.issue_artifact_receipt(root, "artifact.txt", self.snapshot)
            target.write_text("modified", encoding="utf-8")
            result = self.authority.verify_receipt(
                receipt, expected_snapshot_id=self.snapshot, artifact_root=root
            )
            self.assertFalse(result.valid)
            self.assertEqual(result.reason, "artifact content changed")

    def test_artifact_path_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "root"
            root.mkdir()
            outside = Path(directory) / "outside.txt"
            outside.write_text("secret", encoding="utf-8")
            with self.assertRaises(ValueError):
                self.authority.issue_artifact_receipt(root, "../outside.txt", self.snapshot)

    def test_absolute_artifact_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            file = root / "file.txt"
            file.write_text("x", encoding="utf-8")
            with self.assertRaises(ValueError):
                self.authority.issue_artifact_receipt(root, str(file), self.snapshot)

    def test_test_receipt_accepts_zero_exit_code(self):
        now = time.time_ns()
        observation = TestObservation(
            ("python", "-m", "unittest"), 0, b"OK", b"", now, now + 10, "runner-ci"
        )
        receipt = self.authority.issue_test_receipt(observation, self.snapshot)
        result = self.authority.verify_receipt(
            receipt, expected_snapshot_id=self.snapshot, require_successful_test=True
        )
        self.assertTrue(result.valid)

    def test_nonzero_test_exit_code_blocks_success(self):
        now = time.time_ns()
        observation = TestObservation(
            ("python", "-m", "unittest"), 1, b"FAIL", b"traceback", now, now + 10, "runner-ci"
        )
        receipt = self.authority.issue_test_receipt(observation, self.snapshot)
        result = self.authority.verify_receipt(
            receipt, expected_snapshot_id=self.snapshot, require_successful_test=True
        )
        self.assertFalse(result.valid)
        self.assertEqual(result.reason, "test execution did not pass")

    def test_snapshot_mismatch_is_rejected(self):
        now = time.time_ns()
        receipt = self.authority.issue_test_receipt(
            TestObservation(("pytest",), 0, b"", b"", now, now + 1, "runner"), self.snapshot
        )
        result = self.authority.verify_receipt(receipt, expected_snapshot_id="other-snapshot")
        self.assertFalse(result.valid)
        self.assertEqual(result.reason, "snapshot mismatch")

    def test_tampered_receipt_is_rejected(self):
        now = time.time_ns()
        receipt = self.authority.issue_test_receipt(
            TestObservation(("pytest",), 0, b"", b"", now, now + 1, "runner"), self.snapshot
        )
        from dataclasses import replace
        forged = replace(receipt, payload={**receipt.payload, "exit_code": 0, "runner_id": "forged"})
        self.assertFalse(self.authority.verify_signature(forged).valid)

    def test_other_signing_key_is_rejected(self):
        now = time.time_ns()
        receipt = self.authority.issue_test_receipt(
            TestObservation(("pytest",), 0, b"", b"", now, now + 1, "runner"), self.snapshot
        )
        other = EvidenceAuthority(b"z" * 32)
        self.assertFalse(other.verify_signature(receipt).valid)

    def test_completion_requires_every_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "artifact.bin").write_bytes(b"artifact")
            artifact = self.authority.issue_artifact_receipt(root, "artifact.bin", self.snapshot)
            now = time.time_ns()
            test = self.authority.issue_test_receipt(
                TestObservation(("python", "-m", "unittest"), 0, b"OK", b"", now, now + 1, "ci"),
                self.snapshot,
            )
            result = self.authority.verify_completion_evidence(
                [artifact, test], expected_snapshot_id=self.snapshot,
                required_test_ids={test.evidence_id},
                required_artifact_ids={artifact.evidence_id}, artifact_root=root,
            )
            self.assertTrue(result.valid)

    def test_completion_rejects_missing_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.authority.verify_completion_evidence(
                [], expected_snapshot_id=self.snapshot, required_test_ids={"missing"},
                required_artifact_ids=set(), artifact_root=directory,
            )
            self.assertFalse(result.valid)


if __name__ == "__main__":
    unittest.main()
