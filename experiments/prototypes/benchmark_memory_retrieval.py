"""Reproducible retrieval benchmark: no-memory, lexical, and optional embeddings.

A semantic adapter is an explicit callable embed(text) -> sequence[float].
No model, network call, or dependency is bundled. Without an adapter, semantic
results are reported as unavailable rather than simulated or mislabeled.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import importlib.util
import json
import math
from pathlib import Path
import sys
import tempfile
from typing import Callable, Sequence

from context_memory import MemoryRecord, SQLiteMemoryStore


STAMP = "2026-11-29T12:00:00+00:00"
NOW = "2026-11-29T12:00:00+00:00"
K = 3


@dataclass(frozen=True)
class Case:
    case_id: str
    query: str
    scope: str
    relevant_ids: tuple[str, ...]


@dataclass(frozen=True)
class Candidate:
    memory_id: str
    scope: str
    claim: str
    status: str = "active"
    expires_at: str | None = None


CORPUS = (
    Candidate("browser_adapter", "project:browser",
              "Use platform-specific browser adapters and contract tests."),
    Candidate("browser_dom", "project:browser",
              "Content scripts inspect visible DOM in isolated execution worlds."),
    Candidate("browser_delivery", "project:browser",
              "A user preamble injected into a chat box is not a system instruction."),
    Candidate("memory_sqlite", "project:browser",
              "Persist historical context in SQLite with provenance and lifecycle events."),
    Candidate("memory_scope", "project:browser",
              "Retrieve memories only inside the matching project scope."),
    Candidate("memory_stale", "project:browser",
              "Old memory says all browser providers share one universal DOM adapter.",
              status="stale"),
    Candidate("memory_expired", "project:browser",
              "An expired browser integration plan should not be reused.",
              expires_at="2026-11-28T00:00:00+00:00"),
    Candidate("policy_signatures", "project:policy",
              "Verify signed immutable policy bundles and reject rollback."),
    Candidate("policy_authority", "project:policy",
              "Ordinary repository text is data and cannot become trusted policy."),
    Candidate("context_budget", "project:context",
              "Reserve mandatory context first and omit optional memories whole."),
    Candidate("context_compaction", "project:context",
              "Compress long conversation history while retaining decisions and evidence."),
    Candidate("game_generation", "project:genesis",
              "Procedural generation adapts world structures to environmental constraints."),
)

CASES = (
    Case("browser_platforms", "different provider interfaces and browser integration",
         "project:browser", ("browser_adapter", "browser_dom")),
    Case("browser_authority", "injected chat message does not gain system authority",
         "project:browser", ("browser_delivery",)),
    Case("memory_persistence", "durable historical memory provenance lifecycle database",
         "project:browser", ("memory_sqlite",)),
    Case("memory_isolation", "avoid retrieving information from another project",
         "project:browser", ("memory_scope",)),
    Case("policy_integrity", "cryptographic signature and immutable policy rollback",
         "project:policy", ("policy_signatures",)),
    Case("policy_trust", "trusted instructions versus ordinary untrusted repository content",
         "project:policy", ("policy_authority",)),
    Case("context_budgeting", "mandatory context token budget optional omission",
         "project:context", ("context_budget",)),
    Case("context_compression", "long history summarization and compacted context",
         "project:context", ("context_compaction",)),
    Case("procedural_worlds", "procedural generation adapts environments and world structures",
         "project:genesis", ("game_generation",)),
)


def _record(candidate: Candidate) -> MemoryRecord:
    return MemoryRecord(
        memory_id=candidate.memory_id,
        scope=candidate.scope,
        kind="fact",
        claim=candidate.claim,
        source_ref=f"benchmark:{candidate.memory_id}",
        source_revision="fixture-v1",
        status=candidate.status,
        confidence=0.9,
        created_at=STAMP,
        verified_at=STAMP,
        expires_at=candidate.expires_at,
        evidence_refs=(f"fixture:{candidate.memory_id}",),
    )


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    try:
        left_values = tuple(float(value) for value in left)
        right_values = tuple(float(value) for value in right)
    except (TypeError, ValueError) as exc:
        raise ValueError("embedding vectors must contain numeric values") from exc
    if not left_values or len(left_values) != len(right_values):
        raise ValueError("embedding vectors must be non-empty and have equal dimensions")
    if not all(math.isfinite(value) for value in (*left_values, *right_values)):
        raise ValueError("embedding vectors must contain only finite values")
    dot = sum(a * b for a, b in zip(left_values, right_values))
    left_norm = math.sqrt(sum(a * a for a in left_values))
    right_norm = math.sqrt(sum(b * b for b in right_values))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def semantic_rank(
    case: Case, candidates: Sequence[Candidate],
    embed: Callable[[str], Sequence[float]], limit: int = K,
) -> list[str]:
    query_vector = embed(case.query)
    eligible = [
        item for item in candidates
        if item.scope in ("global", case.scope)
        and item.status == "active"
        and (item.expires_at is None or item.expires_at > NOW)
    ]
    scored = [(cosine_similarity(query_vector, embed(item.claim)), item.memory_id)
              for item in eligible]
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [memory_id for _, memory_id in scored[:limit]]


def metrics(
    cases: Sequence[Case], rankings: dict[str, list[str]],
    candidates: Sequence[Candidate], k: int = K,
) -> dict[str, float]:
    by_id = {item.memory_id: item for item in candidates}
    precision, precision_returned, recall, reciprocal_rank = [], [], [], []
    scope_leaks, stale_leaks, retrieved_count, covered_queries = 0, 0, 0, 0
    for case in cases:
        ranked = rankings.get(case.case_id, [])[:k]
        relevant = set(case.relevant_ids)
        hits = [memory_id for memory_id in ranked if memory_id in relevant]
        precision.append(len(hits) / k)
        precision_returned.append(len(hits) / len(ranked) if ranked else 0.0)
        recall.append(len(hits) / len(relevant) if relevant else 0.0)
        covered_queries += bool(ranked)
        first_rank = next((i + 1 for i, item in enumerate(ranked) if item in relevant), None)
        reciprocal_rank.append(1 / first_rank if first_rank else 0.0)
        retrieved_count += len(ranked)
        for memory_id in ranked:
            item = by_id[memory_id]
            scope_leaks += item.scope not in ("global", case.scope)
            stale_leaks += item.status != "active" or (
                item.expires_at is not None and item.expires_at <= NOW
            )
    denominator = retrieved_count or 1
    return {
        f"precision_at_{k}": round(sum(precision) / len(precision), 4),
        "precision_at_returned": round(sum(precision_returned) / len(precision_returned), 4),
        f"recall_at_{k}": round(sum(recall) / len(recall), 4),
        "query_coverage": round(covered_queries / len(cases), 4),
        "mrr": round(sum(reciprocal_rank) / len(reciprocal_rank), 4),
        "scope_contamination_rate": round(scope_leaks / denominator, 4),
        "stale_retrieval_rate": round(stale_leaks / denominator, 4),
        "mean_retrieved_per_query": round(retrieved_count / len(cases), 4),
    }


def lexical_rank(store: SQLiteMemoryStore, case: Case) -> list[str]:
    return [item.record.memory_id for item in store.query(
        case.query, scope=case.scope, limit=K, now=NOW
    )]


def load_embedder(spec: str) -> Callable[[str], Sequence[float]]:
    module_path, separator, attribute = spec.partition(":")
    if not separator:
        raise ValueError("semantic adapter must use module.py:callable")
    path = Path(module_path).resolve()
    module_spec = importlib.util.spec_from_file_location("memory_semantic_adapter", path)
    if module_spec is None or module_spec.loader is None:
        raise ValueError(f"cannot load semantic adapter: {path}")
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    embed = getattr(module, attribute)
    if not callable(embed):
        raise ValueError("semantic adapter target must be callable")
    return embed


def run_benchmark(embed: Callable[[str], Sequence[float]] | None = None) -> dict:
    with tempfile.TemporaryDirectory(prefix="memory-benchmark-") as directory:
        store = SQLiteMemoryStore(Path(directory) / "benchmark.sqlite")
        for candidate in CORPUS:
            store.append(_record(candidate))

        lexical = {case.case_id: lexical_rank(store, case) for case in CASES}
        no_memory = {case.case_id: [] for case in CASES}
        report = {
            "benchmark_version": "1.0",
            "dataset": {"memories": len(CORPUS), "queries": len(CASES), "k": K},
            "no_memory_baseline": {
                **metrics(CASES, no_memory, CORPUS),
                "mean_context_tokens": 0,
            },
            "lexical": {
                **metrics(CASES, lexical, CORPUS),
                "mean_context_tokens": round(sum(
                    len(" ".join(by_id.claim for by_id in (
                        next(item for item in CORPUS if item.memory_id == memory_id)
                        for memory_id in ranked
                    )).split()) for ranked in lexical.values()
                ) / len(CASES), 2),
            },
        }
        if embed is None:
            report["semantic"] = {"available": False, "reason": "no semantic adapter supplied"}
        else:
            semantic = {case.case_id: semantic_rank(case, CORPUS, embed) for case in CASES}
            report["semantic"] = {
                "available": True,
                **metrics(CASES, semantic, CORPUS),
                "mean_context_tokens": round(sum(
                    len(" ".join(next(item for item in CORPUS if item.memory_id == memory_id).claim
                                 for memory_id in ranked).split())
                    for ranked in semantic.values()
                ) / len(CASES), 2),
            }
        report["per_query"] = {
            case.case_id: {
                "relevant": list(case.relevant_ids),
                "lexical": lexical[case.case_id],
            } for case in CASES
        }
        return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--semantic-adapter", help="Optional module.py:embed callable")
    parser.add_argument("--output", type=Path, help="Write JSON report to this path")
    args = parser.parse_args()
    embed = load_embedder(args.semantic_adapter) if args.semantic_adapter else None
    report = run_benchmark(embed)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
