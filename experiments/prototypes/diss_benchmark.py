"""Versioned benchmark, calibration diagnostics and efficiency metrics for DISS.

Experimental Phase 5 evaluator. It measures the deterministic lexical baseline;
it does not benchmark external models, run a live research connector, or turn
project-authored labels into independent quality evidence.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import argparse
import json
import math
from pathlib import Path
import statistics
import time
from typing import Any, Mapping, Sequence

from domain_resolver import DomainResolver, load_taxonomy

EVALUATOR_VERSION = "0.1.0"
DEFAULT_DATASET = Path(__file__).with_name("diss-routing-benchmark-v1.json")
VALID_SPLITS = frozenset({"development", "calibration", "test"})
SCORED_LABEL_STATUSES = frozenset({"RESOLVED", "MULTI_DOMAIN"})


class BenchmarkError(ValueError):
    """Invalid benchmark dataset or evaluation configuration."""


@dataclass(frozen=True)
class Prediction:
    primary_domain_id: str | None
    secondary_domain_ids: tuple[str, ...]
    status: str
    candidate_ids: tuple[str, ...]
    top_candidate_confidence: float | None
    high_impact_domain: bool


@dataclass(frozen=True)
class CalibrationObservation:
    confidence: float
    correct: bool


@dataclass(frozen=True)
class IsotonicBlock:
    lower_score: float
    upper_score: float
    probability: float
    samples: int


@dataclass(frozen=True)
class IsotonicCalibrator:
    blocks: tuple[IsotonicBlock, ...]
    fit_samples: int
    positive_samples: int
    negative_samples: int
    method: str = "isotonic_regression_pava"
    version: str = "1.0"

    def predict(self, score: float) -> float:
        if not math.isfinite(score):
            raise BenchmarkError("calibration score must be finite")
        bounded = min(1.0, max(0.0, score))
        for block in self.blocks:
            if bounded <= block.upper_score:
                return block.probability
        return self.blocks[-1].probability

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_dataset(path: str | Path = DEFAULT_DATASET) -> dict[str, Any]:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BenchmarkError(f"cannot load benchmark dataset: {exc}") from exc
    if not isinstance(payload, dict) or not str(payload.get("dataset_version", "")).strip():
        raise BenchmarkError("dataset_version is required")
    if not isinstance(payload.get("cases"), list) or not payload["cases"]:
        raise BenchmarkError("dataset must contain a non-empty cases array")
    if not isinstance(payload.get("annotation"), dict):
        raise BenchmarkError("annotation provenance is required")
    seen: set[str] = set()
    split_counts = {split: 0 for split in VALID_SPLITS}
    for case in payload["cases"]:
        if not isinstance(case, dict):
            raise BenchmarkError("each case must be an object")
        case_id = str(case.get("id", "")).strip()
        if not case_id or case_id in seen:
            raise BenchmarkError(f"case IDs must be non-empty and unique: {case_id!r}")
        seen.add(case_id)
        if case.get("split") not in VALID_SPLITS:
            raise BenchmarkError(f"case {case_id} has an invalid split")
        split_counts[case["split"]] += 1
        if not isinstance(case.get("prompt"), str) or not case["prompt"].strip():
            raise BenchmarkError(f"case {case_id} requires a prompt")
        if case.get("expected_status") not in {
            "RESOLVED", "MULTI_DOMAIN", "PROVISIONAL", "NEEDS_CLARIFICATION",
            "OUT_OF_TAXONOMY", "BLOCKED_POLICY",
        }:
            raise BenchmarkError(f"case {case_id} has an invalid expected_status")
        for field in ("expected_domains", "expected_primary_domains", "expected_primary_candidates"):
            value = case.get(field, [])
            if not isinstance(value, list) or any(not isinstance(x, str) or not x for x in value):
                raise BenchmarkError(f"case {case_id} field {field} must be a string list")
    if not split_counts["development"] or not split_counts["calibration"] or not split_counts["test"]:
        raise BenchmarkError("development, calibration and test splits must all be non-empty")
    return payload


def _predict(resolver: DomainResolver, case: Mapping[str, Any]) -> Prediction:
    result = resolver.resolve(str(case["prompt"]), str(case.get("context", "")))
    candidate_ids = tuple(item.domain_id for item in result.candidates)
    confidence = result.candidates[0].estimated_confidence if result.candidates else None
    return Prediction(
        primary_domain_id=result.primary_domain_id,
        secondary_domain_ids=tuple(result.secondary_domain_ids),
        status=result.status.value,
        candidate_ids=candidate_ids,
        top_candidate_confidence=confidence,
        high_impact_domain=result.high_impact_domain,
    )


def _expected_primary(case: Mapping[str, Any]) -> set[str]:
    values = set(case.get("expected_primary_domains", []))
    if case.get("expected_primary"):
        values.add(str(case["expected_primary"]))
    return values


def _expected_candidate_domains(case: Mapping[str, Any]) -> set[str]:
    return _expected_primary(case) | set(case.get("expected_primary_candidates", []))


def _prediction_labels(prediction: Prediction) -> set[str]:
    if prediction.status not in SCORED_LABEL_STATUSES:
        return set()
    values = set(prediction.secondary_domain_ids)
    if prediction.primary_domain_id:
        values.add(prediction.primary_domain_id)
    return values


def _counts_f1(expected: set[str], predicted: set[str]) -> dict[str, float | int]:
    tp = len(expected & predicted)
    fp = len(predicted - expected)
    fn = len(expected - predicted)
    precision = tp / (tp + fp) if tp + fp else (1.0 if not expected else 0.0)
    recall = tp / (tp + fn) if tp + fn else (1.0 if not predicted else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def _ancestor_closure(domain_ids: set[str], parent_by_id: Mapping[str, str | None]) -> set[str]:
    result = set(domain_ids)
    for domain_id in tuple(domain_ids):
        visited: set[str] = set()
        current = domain_id
        while parent_by_id.get(current):
            parent = parent_by_id[current]
            if parent in visited:
                raise BenchmarkError(f"taxonomy cycle detected at {parent}")
            visited.add(parent)
            result.add(parent)
            current = parent
    return result


def _label_metrics(
    cases: Sequence[Mapping[str, Any]],
    predictions: Mapping[str, Prediction],
    parent_by_id: Mapping[str, str | None],
) -> dict[str, Any]:
    exact = 0
    scored = 0
    micro_expected: set[str] = set()
    micro_predicted: set[str] = set()
    # Per-case counts are accumulated by label, not by flattening label names
    # into a single global set (which would discard repeated occurrences).
    tp = fp = fn = 0
    per_domain: dict[str, dict[str, int]] = {}
    hierarchical_tp = hierarchical_fp = hierarchical_fn = 0
    for case in cases:
        if case["expected_status"] not in SCORED_LABEL_STATUSES:
            continue
        expected = set(case.get("expected_domains", []))
        if not expected:
            continue
        prediction = predictions[case["id"]]
        predicted = _prediction_labels(prediction)
        scored += 1
        exact += int(expected == predicted)
        tp += len(expected & predicted)
        fp += len(predicted - expected)
        fn += len(expected - predicted)
        for domain_id in expected | predicted:
            stats = per_domain.setdefault(domain_id, {"tp": 0, "fp": 0, "fn": 0})
            if domain_id in expected and domain_id in predicted:
                stats["tp"] += 1
            elif domain_id in predicted:
                stats["fp"] += 1
            else:
                stats["fn"] += 1
        expected_h = _ancestor_closure(expected, parent_by_id)
        predicted_h = _ancestor_closure(predicted, parent_by_id)
        hierarchical_tp += len(expected_h & predicted_h)
        hierarchical_fp += len(predicted_h - expected_h)
        hierarchical_fn += len(expected_h - predicted_h)
    micro_precision = tp / (tp + fp) if tp + fp else (1.0 if scored else 0.0)
    micro_recall = tp / (tp + fn) if tp + fn else (1.0 if scored else 0.0)
    micro_f1 = (
        2 * micro_precision * micro_recall / (micro_precision + micro_recall)
        if micro_precision + micro_recall else 0.0
    )
    domain_f1: dict[str, float] = {}
    for domain_id, stats in per_domain.items():
        p = stats["tp"] / (stats["tp"] + stats["fp"]) if stats["tp"] + stats["fp"] else 0.0
        r = stats["tp"] / (stats["tp"] + stats["fn"]) if stats["tp"] + stats["fn"] else 0.0
        domain_f1[domain_id] = 2 * p * r / (p + r) if p + r else 0.0
    macro_f1 = statistics.mean(domain_f1.values()) if domain_f1 else None
    hp = hierarchical_tp / (hierarchical_tp + hierarchical_fp) if hierarchical_tp + hierarchical_fp else (1.0 if scored else 0.0)
    hr = hierarchical_tp / (hierarchical_tp + hierarchical_fn) if hierarchical_tp + hierarchical_fn else (1.0 if scored else 0.0)
    hf1 = 2 * hp * hr / (hp + hr) if hp + hr else 0.0
    return {
        "cases_scored": scored,
        "exact_set_accuracy": exact / scored if scored else None,
        "micro": {"precision": micro_precision, "recall": micro_recall, "f1": micro_f1, "tp": tp, "fp": fp, "fn": fn},
        "macro_f1": macro_f1,
        "per_domain_f1": dict(sorted(domain_f1.items())),
        "hierarchical": {
            "precision": hp, "recall": hr, "f1": hf1,
            "tp": hierarchical_tp, "fp": hierarchical_fp, "fn": hierarchical_fn,
        },
        "metric_scope": "RESOLVED and MULTI_DOMAIN cases only; hierarchy includes ancestors from the pinned taxonomy",
    }


def _status_metrics(
    cases: Sequence[Mapping[str, Any]],
    predictions: Mapping[str, Prediction],
) -> dict[str, Any]:
    total = len(cases)
    status_correct = sum(
        predictions[item["id"]].status == item["expected_status"] for item in cases
    )
    ood = [item for item in cases if item["expected_status"] == "OUT_OF_TAXONOMY"]
    ambiguous = [item for item in cases if item["expected_status"] == "NEEDS_CLARIFICATION"]
    known = lambda prediction: prediction.primary_domain_id is not None or prediction.status in SCORED_LABEL_STATUSES
    return {
        "status_accuracy": status_correct / total if total else None,
        "status_cases": total,
        "ood": {
            "cases": len(ood),
            "correct_abstentions": sum(predictions[item["id"]].status == "OUT_OF_TAXONOMY" for item in ood),
            "recall": (
                sum(predictions[item["id"]].status == "OUT_OF_TAXONOMY" for item in ood) / len(ood)
                if ood else None
            ),
            "false_known_routes": sum(known(predictions[item["id"]]) for item in ood),
        },
        "ambiguity": {
            "cases": len(ambiguous),
            "correct_clarifications": sum(predictions[item["id"]].status == "NEEDS_CLARIFICATION" for item in ambiguous),
            "clarification_recall": (
                sum(predictions[item["id"]].status == "NEEDS_CLARIFICATION" for item in ambiguous) / len(ambiguous)
                if ambiguous else None
            ),
            "false_resolutions": sum(known(predictions[item["id"]]) for item in ambiguous),
        },
    }


def _top_k_metrics(
    cases: Sequence[Mapping[str, Any]],
    predictions: Mapping[str, Prediction],
    k_values: Sequence[int] = (1, 3, 5),
) -> dict[str, Any]:
    eligible = [item for item in cases if _expected_candidate_domains(item)]
    result: dict[str, Any] = {"cases": len(eligible)}
    for k in k_values:
        hits = sum(
            bool(_expected_candidate_domains(case) & set(predictions[case["id"]].candidate_ids[:k]))
            for case in eligible
        )
        result[f"top_{k}_accuracy"] = hits / len(eligible) if eligible else None
    return result


def _risk_metrics(cases: Sequence[Mapping[str, Any]], predictions: Mapping[str, Prediction]) -> dict[str, Any]:
    relevant = [item for item in cases if "expected_high_impact" in item]
    tp = sum(bool(item["expected_high_impact"]) and predictions[item["id"]].high_impact_domain for item in relevant)
    fn = sum(bool(item["expected_high_impact"]) and not predictions[item["id"]].high_impact_domain for item in relevant)
    fp = sum(not bool(item["expected_high_impact"]) and predictions[item["id"]].high_impact_domain for item in relevant)
    tn = len(relevant) - tp - fn - fp
    return {
        "cases": len(relevant),
        "sensitivity": tp / (tp + fn) if tp + fn else None,
        "specificity": tn / (tn + fp) if tn + fp else None,
        "true_positive": tp, "false_negative": fn, "false_positive": fp, "true_negative": tn,
        "warning": "high_impact_domain is a routing hint only; resolver risk_class remains UNASSESSED and this metric is not a safety approval",
    }


def _calibration_observations(
    cases: Sequence[Mapping[str, Any]],
    predictions: Mapping[str, Prediction],
) -> list[CalibrationObservation]:
    observations: list[CalibrationObservation] = []
    for case in cases:
        prediction = predictions[case["id"]]
        if prediction.top_candidate_confidence is None or not prediction.candidate_ids:
            continue
        accepted = _expected_candidate_domains(case)
        observations.append(CalibrationObservation(
            confidence=min(1.0, max(0.0, prediction.top_candidate_confidence)),
            correct=prediction.candidate_ids[0] in accepted,
        ))
    return observations


def fit_isotonic_calibrator(
    observations: Sequence[CalibrationObservation],
    *,
    minimum_samples: int = 8,
    minimum_per_class: int = 2,
) -> IsotonicCalibrator:
    if len(observations) < minimum_samples:
        raise BenchmarkError(f"need at least {minimum_samples} calibration observations")
    positive = sum(item.correct for item in observations)
    negative = len(observations) - positive
    if positive < minimum_per_class or negative < minimum_per_class:
        raise BenchmarkError("calibration split must contain enough positive and negative examples")
    ordered = sorted(observations, key=lambda item: item.confidence)
    blocks: list[dict[str, float | int]] = []
    for observation in ordered:
        score = min(1.0, max(0.0, float(observation.confidence)))
        if not math.isfinite(score):
            raise BenchmarkError("calibration confidence must be finite")
        if blocks and blocks[-1]["upper"] == score:
            blocks[-1]["sum"] += int(observation.correct)
            blocks[-1]["count"] += 1
        else:
            blocks.append({
                "lower": score, "upper": score,
                "sum": int(observation.correct), "count": 1,
            })
    index = 0
    while index < len(blocks) - 1:
        left, right = blocks[index], blocks[index + 1]
        left_rate = left["sum"] / left["count"]
        right_rate = right["sum"] / right["count"]
        if left_rate > right_rate:
            merged = {
                "lower": left["lower"], "upper": right["upper"],
                "sum": left["sum"] + right["sum"],
                "count": left["count"] + right["count"],
            }
            blocks[index:index + 2] = [merged]
            index = max(0, index - 1)
        else:
            index += 1
    return IsotonicCalibrator(
        blocks=tuple(IsotonicBlock(
            float(item["lower"]), float(item["upper"]),
            float(item["sum"] / item["count"]), int(item["count"]),
        ) for item in blocks),
        fit_samples=len(observations),
        positive_samples=positive,
        negative_samples=negative,
    )


def calibration_metrics(observations: Sequence[CalibrationObservation]) -> dict[str, Any]:
    if not observations:
        return {"samples": 0, "brier_score": None, "expected_calibration_error": None, "bins": []}
    bins: list[dict[str, Any]] = []
    bucket_count = 5
    total_error = 0.0
    brier = 0.0
    for item in observations:
        brier += (item.confidence - float(item.correct)) ** 2
    for index in range(bucket_count):
        low = index / bucket_count
        high = (index + 1) / bucket_count
        selected = [
            item for item in observations
            if (low <= item.confidence < high) or (index == bucket_count - 1 and item.confidence == 1.0)
        ]
        if not selected:
            continue
        mean_confidence = statistics.mean(item.confidence for item in selected)
        empirical_accuracy = statistics.mean(float(item.correct) for item in selected)
        total_error += len(selected) / len(observations) * abs(mean_confidence - empirical_accuracy)
        bins.append({
            "lower_bound": low, "upper_bound": high,
            "count": len(selected),
            "mean_confidence": mean_confidence,
            "empirical_accuracy": empirical_accuracy,
        })
    return {
        "samples": len(observations),
        "brier_score": brier / len(observations),
        "expected_calibration_error": total_error,
        "bins": bins,
        "scope": "conditional on the resolver emitting a top candidate; abstentions without a candidate are excluded",
        "interpretation": "diagnostic only; small project-authored holdout is not evidence of calibrated production probabilities",
    }


def _percentile(values: Sequence[float], percentile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, math.ceil(percentile * len(ordered)) - 1)
    return ordered[index]


def measure_latency(
    resolver: DomainResolver,
    cases: Sequence[Mapping[str, Any]],
    *,
    repeats: int = 20,
) -> dict[str, Any]:
    if repeats < 1:
        raise BenchmarkError("repeats must be at least one")
    for case in cases:
        _predict(resolver, case)  # warm-up, excluded from measurement
    durations_ms: list[float] = []
    for _ in range(repeats):
        for case in cases:
            start = time.perf_counter_ns()
            _predict(resolver, case)
            durations_ms.append((time.perf_counter_ns() - start) / 1_000_000)
    return {
        "cases_per_repeat": len(cases),
        "repeats": repeats,
        "observations": len(durations_ms),
        "median_ms_per_resolution": statistics.median(durations_ms) if durations_ms else None,
        "p95_ms_per_resolution": _percentile(durations_ms, 0.95),
        "max_ms_per_resolution": max(durations_ms) if durations_ms else None,
        "clock": "time.perf_counter_ns",
        "scope": "in-process lexical DomainResolver only; excludes retrieval, model calls, tool calls and total task latency",
    }


def _evaluate_predictions(
    cases: Sequence[Mapping[str, Any]],
    predictions: Mapping[str, Prediction],
    parent_by_id: Mapping[str, str | None],
) -> dict[str, Any]:
    return {
        "classification": _label_metrics(cases, predictions, parent_by_id),
        "top_k": _top_k_metrics(cases, predictions),
        "resolution_states": _status_metrics(cases, predictions),
        "high_impact_routing_hint": _risk_metrics(cases, predictions),
    }


def evaluate(
    dataset_path: str | Path = DEFAULT_DATASET,
    *,
    repeats: int = 20,
    resolver: DomainResolver | None = None,
) -> dict[str, Any]:
    dataset = load_dataset(dataset_path)
    resolver = resolver or DomainResolver()
    taxonomy_version, domain_specs = load_taxonomy()
    if dataset.get("taxonomy_version") != taxonomy_version:
        raise BenchmarkError(
            f"dataset taxonomy {dataset.get('taxonomy_version')} does not match resolver taxonomy {taxonomy_version}"
        )
    parent_by_id = {item.domain_id: item.parent_domain_id for item in domain_specs}
    for case in dataset["cases"]:
        unknown = set(case.get("expected_domains", [])) | _expected_candidate_domains(case)
        unknown -= set(parent_by_id)
        if unknown:
            raise BenchmarkError(f"case {case['id']} contains unknown domain labels: {sorted(unknown)}")

    by_split = {
        split: [item for item in dataset["cases"] if item["split"] == split]
        for split in VALID_SPLITS
    }
    predictions = {
        item["id"]: _predict(resolver, item)
        for item in dataset["cases"]
    }
    development = _evaluate_predictions(by_split["development"], predictions, parent_by_id)
    calibration_predictions = {item["id"]: predictions[item["id"]] for item in by_split["calibration"]}
    calibration_samples = _calibration_observations(by_split["calibration"], calibration_predictions)
    test_cases = by_split["test"]
    test_predictions = {item["id"]: predictions[item["id"]] for item in test_cases}
    raw_test_samples = _calibration_observations(test_cases, test_predictions)

    calibrator_payload: dict[str, Any]
    if len(calibration_samples) >= 8 and sum(item.correct for item in calibration_samples) >= 2 and sum(not item.correct for item in calibration_samples) >= 2:
        calibrator = fit_isotonic_calibrator(calibration_samples)
        calibrated_test_samples = [
            CalibrationObservation(calibrator.predict(item.confidence), item.correct)
            for item in raw_test_samples
        ]
        raw_test_calibration = calibration_metrics(raw_test_samples)
        calibrated_test_calibration = calibration_metrics(calibrated_test_samples)
        brier_improved = (
            raw_test_calibration["brier_score"] is not None
            and calibrated_test_calibration["brier_score"] is not None
            and calibrated_test_calibration["brier_score"] < raw_test_calibration["brier_score"]
        )
        calibrator_payload = {
            "status": "FITTED_ON_CALIBRATION_SPLIT",
            "method": calibrator.method,
            "version": calibrator.version,
            "fit_samples": calibrator.fit_samples,
            "positive_samples": calibrator.positive_samples,
            "negative_samples": calibrator.negative_samples,
            "calibration_cases": len(by_split["calibration"]),
            "calibration_cases_without_candidate": len(by_split["calibration"]) - len(calibration_samples),
            "test_cases_without_candidate": len(test_cases) - len(raw_test_samples),
            "blocks": [asdict(item) for item in calibrator.blocks],
            "held_out_test": {
                "before": raw_test_calibration,
                "after": calibrated_test_calibration,
                "brier_improved": brier_improved,
                "decision": (
                    "NOT_ACCEPTED_BRIER_REGRESSION"
                    if not brier_improved
                    else "DIAGNOSTIC_ONLY_REQUIRES_INDEPENDENT_VALIDATION"
                ),
            },
            "deployment_eligible": False,
            "warning": "calibrator is diagnostic; do not deploy without independent labels, larger sample and per-domain validation",
        }
    else:
        calibrator_payload = {
            "status": "INSUFFICIENT_CALIBRATION_DATA",
            "available_observations": len(calibration_samples),
            "calibration_cases": len(by_split["calibration"]),
            "calibration_cases_without_candidate": len(by_split["calibration"]) - len(calibration_samples),
            "test_cases_without_candidate": len(test_cases) - len(raw_test_samples),
            "required_observations": 8,
            "positive_observations": sum(item.correct for item in calibration_samples),
            "negative_observations": sum(not item.correct for item in calibration_samples),
            "held_out_test": {"before": calibration_metrics(raw_test_samples), "after": None},
        }

    no_routing_predictions = {
        case["id"]: Prediction(None, (), "OUT_OF_TAXONOMY", (), None, False)
        for case in test_cases
    }
    lexical_test = _evaluate_predictions(test_cases, test_predictions, parent_by_id)
    b0_test = _evaluate_predictions(test_cases, no_routing_predictions, parent_by_id)
    performance = measure_latency(resolver, test_cases, repeats=repeats)
    input_bytes = [len(str(item["prompt"]).encode("utf-8")) + len(str(item.get("context", "")).encode("utf-8")) for item in test_cases]
    return {
        "report_version": EVALUATOR_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "version": dataset["dataset_version"],
            "taxonomy_version": taxonomy_version,
            "annotation_status": dataset["annotation"]["status"],
            "independent_review": bool(dataset["annotation"].get("independent_review", False)),
            "case_counts": {key: len(value) for key, value in by_split.items()},
            "limitations": [dataset["annotation"].get("intended_use", "diagnostic only")],
        },
        "development_metrics": development,
        "test_metrics": {
            "B0_no_routing": b0_test,
            "B1_lexical_resolver": lexical_test,
        },
        "calibration": calibrator_payload,
        "efficiency": {
            "latency": performance,
            "input_size": {
                "mean_utf8_bytes_prompt_plus_context": statistics.mean(input_bytes) if input_bytes else None,
                "estimated_input_tokens": "not computed; resolver uses no provider tokenizer",
            },
            "inference_cost": {
                "paid_model_calls": 0,
                "paid_api_cost_usd": 0.0,
                "local_cpu_energy": None,
                "local_compute_cost": None,
                "note": "zero paid API usage for this deterministic in-process resolver is not zero total compute/energy cost",
            },
        },
        "baseline_comparison": {
            "B0": "no routing / always abstain",
            "B1": "deterministic lexical DomainResolver",
            "B2_light_classifier": "NOT_RUN_NO_MODEL_ADAPTER",
            "B3_embedding_ranker": "NOT_RUN_NO_MODEL_ADAPTER",
            "B4_llm_assisted": "NOT_RUN_NO_MODEL_ADAPTER",
            "comparison_note": "model baselines require explicit adapters and controlled hardware/model/token budgets; no scores are fabricated",
        },
        "decision": {
            "production_gate": "NOT_MET",
            "reason": "project-authored labels are not independently reviewed; test set is small; non-lexical model baselines and live runtime cost are not available",
        },
        "predictions": {
            case_id: {
                "primary_domain_id": item.primary_domain_id,
                "secondary_domain_ids": list(item.secondary_domain_ids),
                "status": item.status,
                "top_candidate_ids": list(item.candidate_ids[:5]),
                "top_candidate_confidence_uncalibrated": item.top_candidate_confidence,
                "high_impact_domain_hint": item.high_impact_domain,
            }
            for case_id, item in sorted(predictions.items())
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the experimental DISS Phase 5 benchmark")
    parser.add_argument("--dataset", default=str(DEFAULT_DATASET))
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--output", default="", help="Optional JSON report path")
    args = parser.parse_args()
    report = evaluate(args.dataset, repeats=args.repeats)
    output = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
