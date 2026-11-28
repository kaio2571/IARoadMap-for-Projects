"""Deterministic repeated-failure guard prototype.

This module is an executable specification, not a production executor.
It intentionally does not infer semantic progress from model-generated prose.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
import re
from typing import Any


class Decision(str, Enum):
    ALLOW = "allow"
    ALLOW_TRANSIENT_RETRY = "allow_transient_retry"
    REQUIRE_STRATEGY_CHANGE = "require_strategy_change"


TRANSIENT_ERROR_CLASSES = frozenset({
    "NETWORK_TIMEOUT",
    "CONNECTION_RESET",
    "LOCK_BUSY",
    "SERVICE_NOT_READY",
})


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _normalize_diagnostic(value: str) -> str:
    # Normalize only ANSI escapes and whitespace. Avoid aggressive rewriting
    # that could collapse semantically distinct compiler/runtime errors.
    value = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", value)
    return " ".join(value.split())


@dataclass(frozen=True)
class Action:
    tool: str
    operation: str
    arguments: dict[str, Any]
    target: str
    pre_state_hash: str

    def __post_init__(self) -> None:
        for name in ("tool", "operation", "target", "pre_state_hash"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must be non-empty")
        if not isinstance(self.arguments, dict):
            raise TypeError("arguments must be a JSON object")
        _digest(self.arguments)

    @property
    def signature(self) -> str:
        return _digest({
            "tool": self.tool,
            "operation": self.operation,
            "arguments": self.arguments,
            "target": self.target,
            "pre_state_hash": self.pre_state_hash,
        })


@dataclass(frozen=True)
class Outcome:
    exit_code: int
    error_class: str = ""
    diagnostic: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.exit_code, int):
            raise TypeError("exit_code must be an integer")

    @property
    def succeeded(self) -> bool:
        return self.exit_code == 0

    @property
    def failure_signature(self) -> str:
        return _digest({
            "exit_code": self.exit_code,
            "error_class": self.error_class.strip().upper(),
            "diagnostic": _normalize_diagnostic(self.diagnostic),
        })


@dataclass(frozen=True)
class AttemptRecord:
    action_signature: str
    failure_signature: str
    error_class: str
    decision: str


class LoopGuard:
    """Detect identical failures on an unchanged relevant workspace state."""

    def __init__(self, transient_retry_limit: int = 1) -> None:
        if transient_retry_limit < 0:
            raise ValueError("transient_retry_limit must be >= 0")
        self.transient_retry_limit = transient_retry_limit
        self._counts: dict[tuple[str, str], int] = {}
        self._transient_counts: dict[tuple[str, str], int] = {}
        self.history: list[AttemptRecord] = []

    def evaluate(self, action: Action, outcome: Outcome) -> Decision:
        if outcome.succeeded:
            # A successful execution closes the prior failure streak for this
            # exact action/state. Historical records remain available.
            for key in [key for key in self._counts if key[0] == action.signature]:
                self._counts.pop(key, None)
                self._transient_counts.pop(key, None)
            self.history.append(AttemptRecord(action.signature, "", "", Decision.ALLOW.value))
            return Decision.ALLOW

        key = (action.signature, outcome.failure_signature)
        previous = self._counts.get(key, 0)
        error_class = outcome.error_class.strip().upper()

        if previous == 0:
            decision = Decision.ALLOW
        elif error_class in TRANSIENT_ERROR_CLASSES:
            transient_used = self._transient_counts.get(key, 0)
            if transient_used < self.transient_retry_limit:
                self._transient_counts[key] = transient_used + 1
                decision = Decision.ALLOW_TRANSIENT_RETRY
            else:
                decision = Decision.REQUIRE_STRATEGY_CHANGE
        else:
            decision = Decision.REQUIRE_STRATEGY_CHANGE

        self._counts[key] = previous + 1
        self.history.append(AttemptRecord(
            action.signature,
            outcome.failure_signature,
            error_class,
            decision.value,
        ))
        return decision

    def export_state(self) -> dict[str, Any]:
        return {
            "transient_retry_limit": self.transient_retry_limit,
            "counts": [
                {"action": a, "failure": f, "count": count}
                for (a, f), count in sorted(self._counts.items())
            ],
            "transient_counts": [
                {"action": a, "failure": f, "count": count}
                for (a, f), count in sorted(self._transient_counts.items())
            ],
            "history": [asdict(record) for record in self.history],
        }

    @classmethod
    def from_state(cls, state: dict[str, Any]) -> "LoopGuard":
        guard = cls(transient_retry_limit=int(state["transient_retry_limit"]))
        for row in state.get("counts", []):
            guard._counts[(row["action"], row["failure"])] = int(row["count"])
        for row in state.get("transient_counts", []):
            guard._transient_counts[(row["action"], row["failure"])] = int(row["count"])
        guard.history = [AttemptRecord(**row) for row in state.get("history", [])]
        return guard


@dataclass(frozen=True)
class ProgressObservation:
    new_evidence_ids: tuple[str, ...] = ()
    newly_satisfied_requirement_ids: tuple[str, ...] = ()
    resolved_blocker_ids: tuple[str, ...] = ()
    validated_artifact_ids: tuple[str, ...] = ()

    @property
    def progress_keys(self) -> frozenset[str]:
        return frozenset(
            [f"evidence:{item}" for item in self.new_evidence_ids]
            + [f"requirement:{item}" for item in self.newly_satisfied_requirement_ids]
            + [f"blocker:{item}" for item in self.resolved_blocker_ids]
            + [f"artifact:{item}" for item in self.validated_artifact_ids]
        )


class NoProgressTracker:
    """Counts consecutive observations without new, verifiable progress."""

    def __init__(self, replan_threshold: int = 3) -> None:
        if replan_threshold < 1:
            raise ValueError("replan_threshold must be >= 1")
        self.replan_threshold = replan_threshold
        self.no_progress_streak = 0
        self._seen_progress: set[str] = set()

    def observe(self, observation: ProgressObservation) -> bool:
        """Return True when new verifiable progress occurred."""
        new_items = observation.progress_keys - self._seen_progress
        if new_items:
            self._seen_progress.update(new_items)
            self.no_progress_streak = 0
            return True
        self.no_progress_streak += 1
        return False

    @property
    def should_replan(self) -> bool:
        return self.no_progress_streak >= self.replan_threshold

    def export_state(self) -> dict[str, Any]:
        return {
            "replan_threshold": self.replan_threshold,
            "no_progress_streak": self.no_progress_streak,
            "seen_progress": sorted(self._seen_progress),
        }

    @classmethod
    def from_state(cls, state: dict[str, Any]) -> "NoProgressTracker":
        tracker = cls(int(state["replan_threshold"]))
        tracker.no_progress_streak = int(state.get("no_progress_streak", 0))
        tracker._seen_progress = set(state.get("seen_progress", []))
        return tracker
