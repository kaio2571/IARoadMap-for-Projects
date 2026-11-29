"""Evidence authority prototype: signed, snapshot-bound evidence receipts.

This module is an experimental verifier, not an OS security boundary. HMAC
proves that a receipt was issued by a holder of the local key; it does not
prove that the runner itself was uncompromised or that a command was sandboxed.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import stat
import time
from typing import Any, Iterable


@dataclass(frozen=True)
class TestObservation:
    command: tuple[str, ...]
    exit_code: int
    stdout: bytes
    stderr: bytes
    started_ns: int
    finished_ns: int
    runner_id: str


@dataclass(frozen=True)
class EvidenceReceipt:
    evidence_id: str
    kind: str
    subject: str
    snapshot_id: str
    issued_at_ns: int
    payload: dict[str, Any]
    key_id: str
    signature: str


@dataclass(frozen=True)
class EvidenceCheck:
    valid: bool
    reason: str
    receipt_id: str


class EvidenceAuthority:
    """Issues and verifies HMAC-SHA256 receipts bound to a repository snapshot."""

    def __init__(self, key: bytes | None = None):
        self._key = key if key is not None else secrets.token_bytes(32)
        if len(self._key) < 32:
            raise ValueError("evidence key must contain at least 256 bits")
        self.key_id = hashlib.sha256(self._key).hexdigest()[:16]

    @staticmethod
    def _canonical(value: Any) -> bytes:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")

    @staticmethod
    def _inside_root(root: Path, candidate: Path) -> bool:
        try:
            candidate.relative_to(root)
            return True
        except ValueError:
            return False

    def _issue(self, *, kind: str, subject: str, snapshot_id: str,
               payload: dict[str, Any]) -> EvidenceReceipt:
        if not kind or not subject or not snapshot_id:
            raise ValueError("kind, subject and snapshot_id are required")
        issued_at_ns = time.time_ns()
        body = {
            "evidence_id": secrets.token_hex(16),
            "kind": kind,
            "subject": subject,
            "snapshot_id": snapshot_id,
            "issued_at_ns": issued_at_ns,
            "payload": payload,
            "key_id": self.key_id,
        }
        signature = hmac.new(self._key, self._canonical(body), hashlib.sha256).hexdigest()
        return EvidenceReceipt(**body, signature=signature)

    def issue_artifact_receipt(self, root: str | Path, relative_path: str,
                               snapshot_id: str) -> EvidenceReceipt:
        base = Path(root).resolve(strict=True)
        if Path(relative_path).is_absolute() or "\x00" in relative_path:
            raise ValueError("artifact path must be relative and contain no NUL")
        target = (base / relative_path).resolve(strict=True)
        if not self._inside_root(base, target):
            raise ValueError("artifact escapes authorized root")
        metadata = target.stat()
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError("artifact must be a regular file")
        digest = hashlib.sha256()
        size = 0
        with target.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
                size += len(chunk)
        return self._issue(
            kind="artifact",
            subject=relative_path,
            snapshot_id=snapshot_id,
            payload={"sha256": digest.hexdigest(), "size_bytes": size},
        )

    def issue_test_receipt(self, observation: TestObservation,
                           snapshot_id: str) -> EvidenceReceipt:
        if not observation.command or any(not part for part in observation.command):
            raise ValueError("test command must be a non-empty argv sequence")
        if observation.finished_ns < observation.started_ns:
            raise ValueError("test execution timestamps are invalid")
        if not observation.runner_id:
            raise ValueError("runner_id is required")
        payload = {
            "command": list(observation.command),
            "exit_code": observation.exit_code,
            "stdout_sha256": hashlib.sha256(observation.stdout).hexdigest(),
            "stderr_sha256": hashlib.sha256(observation.stderr).hexdigest(),
            "started_ns": observation.started_ns,
            "finished_ns": observation.finished_ns,
            "duration_ns": observation.finished_ns - observation.started_ns,
            "runner_id": observation.runner_id,
        }
        return self._issue(
            kind="test",
            subject=" ".join(observation.command),
            snapshot_id=snapshot_id,
            payload=payload,
        )

    def verify_signature(self, receipt: EvidenceReceipt) -> EvidenceCheck:
        if receipt.key_id != self.key_id:
            return EvidenceCheck(False, "unknown signing key", receipt.evidence_id)
        body = asdict(receipt)
        signature = body.pop("signature")
        expected = hmac.new(self._key, self._canonical(body), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            return EvidenceCheck(False, "signature mismatch", receipt.evidence_id)
        return EvidenceCheck(True, "signature valid", receipt.evidence_id)

    def verify_receipt(self, receipt: EvidenceReceipt, *,
                       expected_snapshot_id: str,
                       require_successful_test: bool = False,
                       artifact_root: str | Path | None = None) -> EvidenceCheck:
        signature_check = self.verify_signature(receipt)
        if not signature_check.valid:
            return signature_check
        if receipt.snapshot_id != expected_snapshot_id:
            return EvidenceCheck(False, "snapshot mismatch", receipt.evidence_id)
        if receipt.kind == "test":
            if require_successful_test and receipt.payload.get("exit_code") != 0:
                return EvidenceCheck(False, "test execution did not pass", receipt.evidence_id)
            if receipt.payload.get("duration_ns", -1) < 0:
                return EvidenceCheck(False, "invalid test duration", receipt.evidence_id)
            if not receipt.payload.get("runner_id"):
                return EvidenceCheck(False, "missing runner identity", receipt.evidence_id)
        elif receipt.kind == "artifact":
            if artifact_root is None:
                return EvidenceCheck(False, "artifact root required for revalidation", receipt.evidence_id)
            try:
                current = self.issue_artifact_receipt(
                    artifact_root, receipt.subject, expected_snapshot_id
                )
            except (OSError, ValueError):
                return EvidenceCheck(False, "artifact unavailable or outside root", receipt.evidence_id)
            if current.payload != receipt.payload:
                return EvidenceCheck(False, "artifact content changed", receipt.evidence_id)
        else:
            return EvidenceCheck(False, "unsupported evidence kind", receipt.evidence_id)
        return EvidenceCheck(True, "evidence valid", receipt.evidence_id)

    def verify_progress_evidence(
        self,
        receipts: Iterable[EvidenceReceipt],
        *,
        required_ids: set[str],
        expected_snapshot_id: str,
        artifact_root: str | Path | None = None,
    ) -> EvidenceCheck:
        """Verify a mixed set of progress evidence against signatures and one snapshot."""
        if not required_ids or any(not isinstance(item, str) or not item for item in required_ids):
            return EvidenceCheck(False, "no valid progress evidence IDs supplied", "")
        try:
            by_id = {item.evidence_id: item for item in receipts}
        except (AttributeError, TypeError):
            return EvidenceCheck(False, "malformed evidence receipt collection", "")
        missing = required_ids - by_id.keys()
        if missing:
            return EvidenceCheck(False, f"missing evidence: {','.join(sorted(missing))}", "")
        for evidence_id in sorted(required_ids):
            receipt = by_id[evidence_id]
            if receipt.kind == "test":
                result = self.verify_receipt(
                    receipt,
                    expected_snapshot_id=expected_snapshot_id,
                    require_successful_test=True,
                )
            elif receipt.kind == "artifact":
                if artifact_root is None:
                    return EvidenceCheck(False, "artifact root required for revalidation", evidence_id)
                result = self.verify_receipt(
                    receipt,
                    expected_snapshot_id=expected_snapshot_id,
                    artifact_root=artifact_root,
                )
            else:
                return EvidenceCheck(False, "unsupported progress evidence kind", evidence_id)
            if not result.valid:
                return result
        return EvidenceCheck(True, "all progress evidence verified", "")

    def verify_completion_evidence(
        self,
        receipts: Iterable[EvidenceReceipt],
        *,
        expected_snapshot_id: str,
        required_test_ids: set[str],
        required_artifact_ids: set[str],
        artifact_root: str | Path,
    ) -> EvidenceCheck:
        by_id = {item.evidence_id: item for item in receipts}
        required_ids = required_test_ids | required_artifact_ids
        missing = required_ids - by_id.keys()
        if missing:
            return EvidenceCheck(False, f"missing evidence: {','.join(sorted(missing))}", "")
        for evidence_id in sorted(required_ids):
            receipt = by_id[evidence_id]
            if evidence_id in required_test_ids:
                result = self.verify_receipt(
                    receipt, expected_snapshot_id=expected_snapshot_id,
                    require_successful_test=True,
                )
                if result.valid and receipt.kind != "test":
                    result = EvidenceCheck(False, "expected test evidence", evidence_id)
            else:
                result = self.verify_receipt(
                    receipt, expected_snapshot_id=expected_snapshot_id,
                    artifact_root=artifact_root,
                )
                if result.valid and receipt.kind != "artifact":
                    result = EvidenceCheck(False, "expected artifact evidence", evidence_id)
            if not result.valid:
                return result
        return EvidenceCheck(True, "all required evidence verified", "")
