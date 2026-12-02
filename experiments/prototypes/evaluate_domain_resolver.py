"""Evaluate the DISS baseline against a small labeled JSON smoke dataset."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from domain_resolver import DomainResolver

HERE = Path(__file__).parent


def evaluate(dataset_path: Path = HERE / "domain-routing-cases.json") -> dict[str, Any]:
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    resolver = DomainResolver()
    rows: list[dict[str, Any]] = []
    primary_checked = primary_correct = status_correct = 0
    label_checked = label_hits = risk_checked = risk_correct = 0

    for case in dataset["cases"]:
        result = resolver.resolve(case["prompt"])
        labels = {result.primary_domain_id, *result.secondary_domain_ids}
        primary = case.get("expected_primary")
        primary_any = case.get("expected_primary_any")
        if primary is not None or primary_any is not None:
            primary_checked += 1
            ok = result.primary_domain_id == primary if primary is not None else result.primary_domain_id in primary_any
            primary_correct += int(ok)

        status_ok = result.status.value == case["expected_status"]
        status_correct += int(status_ok)
        expected_labels = set(case.get("expected_secondary", []))
        expected_labels.update(case.get("expected_secondary_any", []))
        if primary:
            expected_labels.add(primary)
        expected_labels.update(primary_any or [])
        if expected_labels:
            label_checked += len(expected_labels)
            label_hits += len(expected_labels & labels)

        alternatives = set(case.get("expected_alternatives", []))
        alternatives_ok = alternatives.issubset({item.domain_id for item in result.candidates})
        if "expected_high_impact" in case:
            risk_checked += 1
            risk_correct += int(result.high_impact_domain is case["expected_high_impact"])

        rows.append({
            "id": case["id"], "status": result.status.value,
            "primary": result.primary_domain_id,
            "secondary": list(result.secondary_domain_ids),
            "status_ok": status_ok, "alternatives_ok": alternatives_ok,
            "candidate_ids": [item.domain_id for item in result.candidates[:3]],
        })

    total = len(dataset["cases"])
    return {
        "dataset_version": dataset["dataset_version"],
        "cases": total,
        "primary_accuracy": round(primary_correct / primary_checked, 4) if primary_checked else None,
        "primary_evaluated": primary_checked,
        "status_accuracy": round(status_correct / total, 4) if total else None,
        "domain_label_recall": round(label_hits / label_checked, 4) if label_checked else None,
        "expected_domain_labels": label_checked,
        "high_impact_flag_accuracy": round(risk_correct / risk_checked, 4) if risk_checked else None,
        "high_impact_cases": risk_checked,
        "results": rows,
        "limitations": [
            "small, project-authored dataset; not representative of all domains or prompt formulations",
            "Portuguese only; no independent domain-expert annotation",
            "deterministic lexical baseline; not a semantic or calibrated classifier",
            "metrics are smoke-test diagnostics, not production acceptance evidence",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2))
