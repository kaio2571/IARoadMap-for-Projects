from __future__ import annotations

import unittest

from benchmark_memory_retrieval import (
    CASES,
    CORPUS,
    cosine_similarity,
    metrics,
    run_benchmark,
    semantic_rank,
)


class RetrievalBenchmarkTests(unittest.TestCase):
    def test_benchmark_has_reproducible_no_memory_and_lexical_results(self):
        first = run_benchmark()
        second = run_benchmark()
        self.assertEqual(first, second)
        self.assertEqual(first["dataset"], {"memories": len(CORPUS), "queries": len(CASES), "k": 3})
        self.assertEqual(first["no_memory_baseline"]["recall_at_3"], 0.0)
        self.assertFalse(first["semantic"]["available"])
        self.assertAlmostEqual(first["lexical"]["recall_at_3"], 0.9444, places=4)
        self.assertEqual(first["lexical"]["mrr"], 1.0)
        self.assertEqual(first["lexical"]["query_coverage"], 1.0)
        self.assertAlmostEqual(first["lexical"]["precision_at_returned"], 0.8889, places=4)
        self.assertEqual(first["lexical"]["scope_contamination_rate"], 0.0)
        self.assertEqual(first["lexical"]["stale_retrieval_rate"], 0.0)

    def test_cosine_similarity_validates_dimensions(self):
        self.assertAlmostEqual(cosine_similarity((1.0, 0.0), (1.0, 0.0)), 1.0)
        self.assertEqual(cosine_similarity((0.0, 0.0), (1.0, 0.0)), 0.0)
        with self.assertRaisesRegex(ValueError, "equal dimensions"):
            cosine_similarity((1.0,), (1.0, 0.0))

    def test_cosine_rejects_non_finite_embedding_values(self):
        with self.assertRaisesRegex(ValueError, "finite values"):
            cosine_similarity((float("nan"),), (1.0,))
        with self.assertRaisesRegex(ValueError, "finite values"):
            cosine_similarity((float("inf"),), (1.0,))

    def test_semantic_adapter_is_applied_after_scope_and_lifecycle_filters(self):
        # A tiny deterministic fixture embedder validates the adapter contract only;
        # it is not a semantic model and must not be reported as one.
        vocabulary = {
            "browser": (1.0, 0.0),
            "provider": (0.9, 0.1),
            "adapter": (0.8, 0.2),
            "database": (0.0, 1.0),
            "sqlite": (0.0, 0.9),
            "historical": (0.0, 0.8),
            "context": (0.1, 0.9),
            "interfaces": (0.7, 0.3),
            "different": (0.6, 0.4),
        }

        def fixture_embed(text: str):
            tokens = text.lower().replace(".", "").split()
            vectors = [vocabulary[token] for token in tokens if token in vocabulary]
            if not vectors:
                return (0.0, 0.0)
            return tuple(sum(vector[i] for vector in vectors) for i in range(2))

        case = next(item for item in CASES if item.case_id == "browser_platforms")
        ranked = semantic_rank(case, CORPUS, fixture_embed, limit=3)
        self.assertIn("browser_adapter", ranked)
        self.assertNotIn("policy_signatures", ranked)
        self.assertNotIn("memory_stale", ranked)
        self.assertNotIn("memory_expired", ranked)

    def test_metrics_report_scope_and_stale_contamination(self):
        case = CASES[0]
        ranked = {
            case.case_id: ["browser_adapter", "policy_signatures", "memory_stale"]
        }
        result = metrics((case,), ranked, CORPUS, k=3)
        self.assertAlmostEqual(result["scope_contamination_rate"], 1 / 3, places=3)
        self.assertAlmostEqual(result["stale_retrieval_rate"], 1 / 3, places=3)
        self.assertAlmostEqual(result["precision_at_3"], 1 / 3, places=3)
        self.assertAlmostEqual(result["precision_at_returned"], 1 / 3, places=3)
        self.assertEqual(result["query_coverage"], 1.0)


if __name__ == "__main__":
    unittest.main()
