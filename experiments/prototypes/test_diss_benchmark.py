"""Phase 5 benchmark metric, split integrity and calibration tests."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from diss_benchmark import (
    BenchmarkError,
    CalibrationObservation,
    IsotonicCalibrator,
    _ancestor_closure,
    calibration_metrics,
    evaluate,
    fit_isotonic_calibrator,
    load_dataset,
)


class BenchmarkDatasetTests(unittest.TestCase):
    def test_versioned_dataset_has_independent_named_splits(self):
        dataset = load_dataset()
        self.assertEqual(dataset["dataset_version"], "1.0.0")
        self.assertEqual(dataset["annotation"]["status"], "PROJECT_AUTHORED_UNREVIEWED")
        counts = {name: sum(item["split"] == name for item in dataset["cases"])
                  for name in ("development", "calibration", "test")}
        self.assertEqual(counts, {"development": 10, "calibration": 11, "test": 14})

    def test_duplicate_case_ids_are_rejected(self):
        dataset = load_dataset()
        dataset["cases"].append(dict(dataset["cases"][0]))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(dataset), encoding="utf-8")
            with self.assertRaises(BenchmarkError):
                load_dataset(path)

    def test_unknown_split_is_rejected(self):
        dataset = load_dataset()
        dataset["cases"][0]["split"] = "training"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(dataset), encoding="utf-8")
            with self.assertRaises(BenchmarkError):
                load_dataset(path)

    def test_report_is_explicitly_diagnostic_and_does_not_claim_production_gate(self):
        report = evaluate(repeats=1)
        self.assertEqual(report["dataset"]["annotation_status"], "PROJECT_AUTHORED_UNREVIEWED")
        self.assertEqual(report["decision"]["production_gate"], "NOT_MET")
        self.assertEqual(report["baseline_comparison"]["B2_light_classifier"], "NOT_RUN_NO_MODEL_ADAPTER")
        self.assertEqual(report["baseline_comparison"]["B3_embedding_ranker"], "NOT_RUN_NO_MODEL_ADAPTER")
        self.assertEqual(report["baseline_comparison"]["B4_llm_assisted"], "NOT_RUN_NO_MODEL_ADAPTER")
        self.assertEqual(report["efficiency"]["inference_cost"]["paid_model_calls"], 0)
        self.assertIsNone(report["efficiency"]["inference_cost"]["local_cpu_energy"])
        self.assertGreater(report["test_metrics"]["B1_lexical_resolver"]["resolution_states"]["status_cases"], 0)

    def test_calibration_split_is_not_used_as_held_out_test_report(self):
        report = evaluate(repeats=1)
        self.assertEqual(
            report["calibration"]["status"],
            "FITTED_ON_CALIBRATION_SPLIT",
        )
        before = report["calibration"]["held_out_test"]["before"]
        after = report["calibration"]["held_out_test"]["after"]
        self.assertEqual(before["samples"], after["samples"])
        self.assertGreaterEqual(report["calibration"]["fit_samples"], 8)
        self.assertFalse(report["calibration"]["deployment_eligible"])
        self.assertEqual(
            report["calibration"]["held_out_test"]["decision"],
            "NOT_ACCEPTED_BRIER_REGRESSION",
        )
        self.assertEqual(
            report["calibration"]["held_out_test"]["before"]["scope"],
            "conditional on the resolver emitting a top candidate; abstentions without a candidate are excluded",
        )
        self.assertGreaterEqual(report["calibration"]["test_cases_without_candidate"], 0)
        self.assertLessEqual(
            report["calibration"]["fit_samples"],
            report["dataset"]["case_counts"]["calibration"],
        )

    def test_latency_report_has_repeats_and_uses_high_resolution_clock(self):
        report = evaluate(repeats=2)
        latency = report["efficiency"]["latency"]
        self.assertEqual(latency["repeats"], 2)
        self.assertEqual(latency["clock"], "time.perf_counter_ns")
        self.assertGreater(latency["observations"], 0)
        self.assertGreaterEqual(latency["p95_ms_per_resolution"], 0)

    def test_hierarchical_closure_includes_all_ancestors(self):
        parents = {
            "software_engineering": None,
            "frontend": "software_engineering",
            "deep_component": "frontend",
        }
        self.assertEqual(
            _ancestor_closure({"deep_component"}, parents),
            {"deep_component", "frontend", "software_engineering"},
        )


class CalibrationTests(unittest.TestCase):
    def test_isotonic_calibrator_is_monotonic(self):
        samples = [
            CalibrationObservation(0.1, False),
            CalibrationObservation(0.2, True),
            CalibrationObservation(0.3, False),
            CalibrationObservation(0.4, False),
            CalibrationObservation(0.5, True),
            CalibrationObservation(0.6, True),
            CalibrationObservation(0.7, True),
            CalibrationObservation(0.8, True),
        ]
        calibrator = fit_isotonic_calibrator(samples, minimum_samples=8, minimum_per_class=2)
        values = [calibrator.predict(score / 10) for score in range(0, 11)]
        self.assertEqual(values, sorted(values))
        self.assertEqual(calibrator.fit_samples, 8)
        self.assertEqual(calibrator.positive_samples, 5)
        self.assertEqual(calibrator.negative_samples, 3)

    def test_isotonic_fit_rejects_too_few_examples(self):
        with self.assertRaises(BenchmarkError):
            fit_isotonic_calibrator([
                CalibrationObservation(0.4, True),
                CalibrationObservation(0.6, False),
            ])

    def test_isotonic_fit_rejects_single_class_calibration_data(self):
        observations = [CalibrationObservation(i / 10, True) for i in range(1, 9)]
        with self.assertRaises(BenchmarkError):
            fit_isotonic_calibrator(observations)

    def test_brier_and_ece_are_bounded_and_report_sample_size(self):
        metrics = calibration_metrics([
            CalibrationObservation(0.9, True),
            CalibrationObservation(0.8, True),
            CalibrationObservation(0.2, False),
            CalibrationObservation(0.1, False),
        ])
        self.assertEqual(metrics["samples"], 4)
        self.assertGreaterEqual(metrics["brier_score"], 0)
        self.assertLessEqual(metrics["brier_score"], 1)
        self.assertGreaterEqual(metrics["expected_calibration_error"], 0)
        self.assertLessEqual(metrics["expected_calibration_error"], 1)


if __name__ == "__main__":
    unittest.main()
