"""DISS Phase 3 tests: evidence policies, discovery, hard gates and weighted evaluation."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import unittest

from domain_research import (
    AssessmentStatus,
    ClaimRequirement,
    ConstraintStatus,
    DecisionStatus,
    DiscoveryCoordinator,
    DiscoveryQuery,
    EvidenceStatus,
    HardConstraint,
    ResearchEvidenceLedger,
    ResearchError,
    ResearchGapPlanner,
    ResearchPolicy,
    SourceEnvelope,
    StaticDiscoveryAdapter,
    TechnologyCandidate,
    TechnologyCatalog,
    TechnologyEvaluator,
    CandidateFact,
    CandidateCriterion,
    WeightedCriterion,
)

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


def source_metadata(source_id, source_type, trust_tier, independence_group, retrieved_at=None, updated_at=None):
    content = f"verified source body for {source_id}"
    return {
        "source_id": source_id,
        "uri": f"https://evidence.example/{source_id}",
        "title": f"Evidence {source_id}",
        "publisher": independence_group,
        "independence_group": independence_group,
        "source_type": source_type,
        "trust_tier": trust_tier,
        "publisher_identity_verified": True,
        "trust_verification_method": "pinned-publisher-registry",
        "trust_verification_ref": "fixture:verified-publisher:" + source_id,
        "published_at": "2026-11-20T00:00:00Z",
        "updated_at": updated_at or "2026-11-30T00:00:00Z",
        "retrieved_at": retrieved_at or NOW.isoformat(),
        "version": "1.0.0",
        "revision": "rev-" + source_id,
        "content_hash": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "hash_algorithm": "sha256",
        "license_expression": "UNKNOWN",
        "limitations": [],
        "valid_until": None,
    }, content


class ResearchPolicyTests(unittest.TestCase):
    def test_policy_loads_claim_types_and_curated_references(self):
        policy = ResearchPolicy.load()
        self.assertEqual(policy.policy_version, "0.1.0")
        self.assertGreaterEqual(len(policy.claim_policies), 20)
        self.assertGreaterEqual(len(policy.curated_references), 6)
        self.assertIn("security_vulnerability", policy.claim_policies)

    def test_technology_catalog_is_versioned_but_does_not_invent_candidates(self):
        catalog = TechnologyCatalog()
        self.assertEqual(catalog.catalog_version, "0.1.0")
        self.assertEqual(catalog.candidates, ())

    def test_unknown_claim_type_fails_closed(self):
        with self.assertRaises(ResearchError):
            ResearchPolicy.load().claim_policy("made_up_claim")


class EvidenceLedgerTests(unittest.TestCase):
    def setUp(self):
        self.policy = ResearchPolicy.load()

    def make_ledger(self, *requirements):
        return ResearchEvidenceLedger(self.policy, requirements)

    def add_evidence(
        self, ledger, claim_id, source_id, source_type, trust_tier,
        group, *, stance="SUPPORTS", observed_value=None,
        retrieved_at=None, updated_at=None, valid_until=None, published_at="2026-11-20T00:00:00Z",
        excerpt=None,
    ):
        metadata, content = source_metadata(source_id, source_type, trust_tier, group, retrieved_at, updated_at)
        if valid_until:
            metadata["valid_until"] = valid_until
        if published_at:
            metadata["published_at"] = published_at
        ledger.register_source(metadata, content)
        assertion_id = "assert-" + source_id
        ledger.add_assertion({
            "assertion_id": assertion_id,
            "claim_id": claim_id,
            "source_id": source_id,
            "stance": stance,
            "locator": "section/1",
            "excerpt": excerpt or f"Evidence excerpt from {source_id}.",
            "observed_value": observed_value,
        })
        return assertion_id

    def test_source_body_hash_is_verified_before_registration(self):
        requirement = ClaimRequirement("c1", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        metadata, _ = source_metadata("s1", "official_documentation", "OFFICIAL", "publisher-A")
        metadata["content_hash"] = "0" * 64
        with self.assertRaises(ResearchError):
            ledger.register_source(metadata, "tampered body")

    def test_unknown_source_type_is_rejected(self):
        requirement = ClaimRequirement("c1", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        metadata, body = source_metadata("s1", "invented_source", "OFFICIAL", "publisher-A")
        with self.assertRaises(ResearchError):
            ledger.register_source(metadata, body)

    def test_unverified_publisher_identity_cannot_claim_official_trust(self):
        requirement = ClaimRequirement("c1", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        metadata, body = source_metadata("s1", "official_documentation", "OFFICIAL", "publisher-A")
        metadata["publisher_identity_verified"] = False
        with self.assertRaises(ResearchError):
            ledger.register_source(metadata, body)

    def test_trust_attestation_requires_a_verification_reference(self):
        requirement = ClaimRequirement("c1", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        metadata, body = source_metadata("s1", "official_documentation", "OFFICIAL", "publisher-A")
        metadata["trust_verification_ref"] = ""
        with self.assertRaises(ResearchError):
            ledger.register_source(metadata, body)

    def test_vendor_claim_cannot_prove_independent_performance(self):
        requirement = ClaimRequirement("perf", "Latency is below 10ms", "performance")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "perf", "vendor-1", "vendor_claim", "VENDOR", "vendor-A", observed_value=4)
        result = ledger.evaluate_claim("perf", NOW)
        self.assertEqual(result.status, EvidenceStatus.INSUFFICIENT)
        self.assertIn("assert-vendor-1:SOURCE_TYPE_NOT_ALLOWED_FOR_CLAIM", result.rejected_refs)

    def test_security_claim_requires_two_independent_publishers(self):
        requirement = ClaimRequirement("security", "No known critical vulnerability", "security_vulnerability")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "security", "s1", "security_advisory", "OFFICIAL", "publisher-A")
        result = ledger.evaluate_claim("security", NOW)
        self.assertEqual(result.status, EvidenceStatus.PARTIALLY_SUPPORTED)
        self.add_evidence(ledger, "security", "s2", "vulnerability_database", "OFFICIAL", "publisher-B")
        result = ledger.evaluate_claim("security", NOW)
        self.assertEqual(result.status, EvidenceStatus.SUPPORTED)
        self.assertEqual(len(result.independent_publishers), 2)

    def test_caller_cannot_lower_policy_independence_requirement(self):
        requirement = ClaimRequirement(
            "security", "Security status", "security_vulnerability",
            min_independent_publishers=1,
        )
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "security", "s1", "security_advisory", "OFFICIAL", "publisher-A")
        result = ledger.evaluate_claim("security", NOW)
        self.assertEqual(result.required_independent_publishers, 2)
        self.assertEqual(result.status, EvidenceStatus.PARTIALLY_SUPPORTED)

    def test_caller_cannot_relax_policy_freshness_window(self):
        requirement = ClaimRequirement(
            "vuln", "Current vulnerability status", "security_vulnerability",
            max_age_days=3650,
        )
        ledger = self.make_ledger(requirement)
        old = (NOW - timedelta(days=60)).isoformat()
        self.add_evidence(
            ledger, "vuln", "old", "vulnerability_database", "OFFICIAL", "db-A",
            retrieved_at=old, updated_at=old,
        )
        self.assertEqual(ledger.evaluate_claim("vuln", NOW).status, EvidenceStatus.STALE)

    def test_two_urls_from_same_independence_group_do_not_count_twice(self):
        requirement = ClaimRequirement("security", "Security status", "security_vulnerability")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "security", "s1", "security_advisory", "OFFICIAL", "same-org")
        self.add_evidence(ledger, "security", "s2", "vulnerability_database", "OFFICIAL", "same-org")
        self.assertEqual(ledger.evaluate_claim("security", NOW).status, EvidenceStatus.PARTIALLY_SUPPORTED)

    def test_critical_claim_requires_two_publishers_even_when_policy_requires_one(self):
        requirement = ClaimRequirement("compat", "Critical compatibility fact", "hardware_compatibility", importance="CRITICAL")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "compat", "s1", "official_documentation", "OFFICIAL", "vendor-A")
        self.assertEqual(ledger.evaluate_claim("compat", NOW).required_independent_publishers, 2)
        self.assertEqual(ledger.evaluate_claim("compat", NOW).status, EvidenceStatus.PARTIALLY_SUPPORTED)

    def test_contradictory_current_evidence_is_conflicted(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "feature", "s1", "official_documentation", "OFFICIAL", "vendor-A", stance="SUPPORTS")
        self.add_evidence(ledger, "feature", "s2", "source_code", "MAINTAINER", "vendor-A", stance="CONTRADICTS")
        self.assertEqual(ledger.evaluate_claim("feature", NOW).status, EvidenceStatus.CONFLICTED)

    def test_only_contradicting_evidence_is_not_support(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "feature", "s1", "official_documentation", "OFFICIAL", "vendor-A", stance="CONTRADICTS")
        self.assertEqual(ledger.evaluate_claim("feature", NOW).status, EvidenceStatus.CONTRADICTED)

    def test_stale_security_evidence_is_not_accepted(self):
        requirement = ClaimRequirement("vuln", "Current vulnerability status", "security_vulnerability")
        ledger = self.make_ledger(requirement)
        old = (NOW - timedelta(days=60)).isoformat()
        self.add_evidence(ledger, "vuln", "old", "vulnerability_database", "OFFICIAL", "db-A", retrieved_at=old, updated_at=old)
        result = ledger.evaluate_claim("vuln", NOW)
        self.assertEqual(result.status, EvidenceStatus.STALE)
        self.assertIn("assert-old:SOURCE_STALE", result.rejected_refs)

    def test_recent_retrieval_does_not_refresh_old_source_content(self):
        requirement = ClaimRequirement("vuln", "Current vulnerability status", "security_vulnerability")
        ledger = self.make_ledger(requirement)
        old_update = (NOW - timedelta(days=60)).isoformat()
        self.add_evidence(
            ledger, "vuln", "old-content", "vulnerability_database", "OFFICIAL", "db-A",
            retrieved_at=NOW.isoformat(), updated_at=old_update,
        )
        result = ledger.evaluate_claim("vuln", NOW)
        self.assertEqual(result.status, EvidenceStatus.STALE)

    def test_expired_evidence_is_not_accepted(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger(requirement)
        expired = (NOW - timedelta(days=1)).isoformat()
        self.add_evidence(ledger, "feature", "expired", "official_documentation", "OFFICIAL", "vendor-A", valid_until=expired)
        self.assertEqual(ledger.evaluate_claim("feature", NOW).status, EvidenceStatus.STALE)

    def test_future_publication_is_rejected(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "feature", "future", "official_documentation", "OFFICIAL", "vendor-A", published_at="2027-01-01T00:00:00Z")
        self.assertEqual(ledger.evaluate_claim("feature", NOW).status, EvidenceStatus.INSUFFICIENT)

    def test_draft_standard_cannot_prove_final_normative_requirement(self):
        requirement = ClaimRequirement("norm", "Final normative requirement", "normative_requirement")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "norm", "draft", "draft_standard", "STANDARDS_BODY", "standards-org")
        self.assertEqual(ledger.evaluate_claim("norm", NOW).status, EvidenceStatus.INSUFFICIENT)

    def test_assertion_must_reference_declared_claim(self):
        ledger = self.make_ledger(ClaimRequirement("real", "Claim", "feature_support"))
        metadata, body = source_metadata("s1", "official_documentation", "OFFICIAL", "publisher-A")
        ledger.register_source(metadata, body)
        with self.assertRaises(ResearchError):
            ledger.add_assertion({
                "assertion_id": "a1", "claim_id": "unknown", "source_id": "s1",
                "stance": "SUPPORTS", "locator": "section", "excerpt": "text",
            })

    def test_excerpt_integrity_is_checked(self):
        ledger = self.make_ledger(ClaimRequirement("c1", "Claim", "feature_support"))
        metadata, body = source_metadata("s1", "official_documentation", "OFFICIAL", "publisher-A")
        ledger.register_source(metadata, body)
        with self.assertRaises(ResearchError):
            ledger.add_assertion({
                "assertion_id": "a1", "claim_id": "c1", "source_id": "s1",
                "stance": "SUPPORTS", "locator": "section",
                "excerpt": "actual excerpt", "excerpt_hash": "0" * 64,
            })

    def test_candidate_fact_must_cite_enough_independent_supporting_sources(self):
        requirement = ClaimRequirement("license", "Candidate license is permissive", "licensing")
        ledger = self.make_ledger(requirement)
        a1 = self.add_evidence(ledger, "license", "s1", "license_registry", "STANDARDS_BODY", "group-A", observed_value="MIT")
        self.add_evidence(ledger, "license", "s2", "license_text", "OFFICIAL", "group-B", observed_value="MIT")
        result = ledger.evaluate_claim("license", NOW)
        self.assertEqual(result.status, EvidenceStatus.SUPPORTED)
        self.assertFalse(ledger.supported_fact("license", [a1], "MIT", result))

    def test_candidate_fact_value_must_match_evidence(self):
        requirement = ClaimRequirement("vram", "Requires at least 8GB VRAM", "hardware_compatibility")
        ledger = self.make_ledger(requirement)
        assertion_id = self.add_evidence(ledger, "vram", "s1", "test_report", "MAINTAINER", "lab-A", observed_value=8)
        result = ledger.evaluate_claim("vram", NOW)
        self.assertFalse(ledger.supported_fact("vram", [assertion_id], 16, result))

    def test_published_date_missing_is_allowed_when_retrieval_is_pinned(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "feature", "s1", "official_documentation", "OFFICIAL", "vendor-A", published_at=None)
        self.assertEqual(ledger.evaluate_claim("feature", NOW).status, EvidenceStatus.SUPPORTED)


class ResearchPlanningAndDiscoveryTests(EvidenceLedgerTests):
    def test_license_query_contains_curated_spdx_reference_hint(self):
        requirement = ClaimRequirement("license", "Identify the project's declared software license.", "licensing")
        ledger = self.make_ledger()
        plan = ResearchGapPlanner(ledger).identify_gaps(
            "TASK-LICENSE", "Verify license.",
            {"status": "RESOLVED", "primary_domain_id": "software_engineering"},
            [requirement], now=NOW,
        )
        queries = ResearchGapPlanner(ledger).build_queries(plan)
        hints = [hint for query in queries for hint in query.reference_hints]
        self.assertTrue(any(x["reference_id"] == "REF-SPDX-LICENSES-2026-09" for x in hints))

    def test_missing_evidence_creates_research_gap_and_query_plan(self):
        requirement = ClaimRequirement("compat", "Supports Linux and ROCm", "hardware_compatibility")
        ledger = self.make_ledger()
        planner = ResearchGapPlanner(ledger)
        plan = planner.identify_gaps(
            "TASK-1", "Choose a local inference runtime.",
            {"status": "RESOLVED", "primary_domain_id": "gpu_compute", "secondary_domain_ids": ["artificial_intelligence"]},
            [requirement], now=NOW,
        )
        self.assertEqual(plan.status, "READY_FOR_RESEARCH")
        self.assertEqual(len(plan.gaps), 1)
        queries = planner.build_queries(plan)
        self.assertTrue(any(x.source_type == "official_documentation" for x in queries))
        self.assertTrue(any(x.source_type == "test_report" for x in queries))

    def test_supported_claim_does_not_create_research_gap(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger(requirement)
        self.add_evidence(ledger, "feature", "s1", "official_documentation", "OFFICIAL", "publisher-A")
        plan = ResearchGapPlanner(ledger).identify_gaps(
            "TASK-2", "Check a feature.",
            {"status": "RESOLVED", "primary_domain_id": "software_engineering"},
            [requirement], now=NOW,
        )
        self.assertEqual(plan.status, "EVIDENCE_SUFFICIENT")
        self.assertEqual(plan.gaps, ())

    def test_ambiguous_domain_blocks_research_queries(self):
        requirement = ClaimRequirement("feature", "Feature is available", "feature_support")
        ledger = self.make_ledger()
        planner = ResearchGapPlanner(ledger)
        plan = planner.identify_gaps(
            "TASK-3", "Build a site.",
            {"status": "NEEDS_CLARIFICATION", "primary_domain_id": None},
            [requirement], now=NOW,
        )
        self.assertEqual(plan.status, "BLOCKED_CLARIFICATION")
        self.assertTrue(all(x.status.value == "BLOCKED" for x in plan.gaps))
        self.assertEqual(planner.build_queries(plan), ())

    def test_out_of_taxonomy_uses_domain_neutral_exploratory_queries(self):
        requirement = ClaimRequirement("standard", "Identify the governing standard", "normative_requirement")
        ledger = self.make_ledger()
        planner = ResearchGapPlanner(ledger)
        plan = planner.identify_gaps(
            "TASK-4", "Explore an unfamiliar technical field.",
            {"status": "OUT_OF_TAXONOMY", "primary_domain_id": None},
            [requirement], now=NOW,
        )
        self.assertEqual(plan.status, "OUT_OF_TAXONOMY_EXPLORATORY")
        queries = planner.build_queries(plan)
        self.assertTrue(queries)
        self.assertTrue(all(not q.domain_ids for q in queries))

    def test_context_bundle_reference_is_preserved_as_a_pointer(self):
        requirement = ClaimRequirement("feature", "Feature exists", "feature_support")
        ledger = self.make_ledger()
        plan = ResearchGapPlanner(ledger).identify_gaps(
            "TASK-5", "Find a feature.",
            {"status": "RESOLVED", "primary_domain_id": "frontend"},
            [requirement],
            domain_context_bundle={"bundle_id": "bundle-abc", "status": "READY"},
            now=NOW,
        )
        self.assertEqual(plan.domain_context_bundle_id, "bundle-abc")

    def test_missing_connector_is_explicit_not_silent(self):
        requirement = ClaimRequirement("feature", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        query = DiscoveryQuery("q1", "g1", "feature", ("software_engineering",), "feature exists", "official_documentation", "OFFICIAL", 365, "need official docs")
        result = DiscoveryCoordinator(ledger, {}).discover([query])
        self.assertEqual(result.status, "PARTIAL_CONNECTOR_COVERAGE")
        self.assertEqual(result.results[0].status, "CONNECTOR_UNAVAILABLE")

    def test_static_adapter_ingests_hashed_source_and_assertion(self):
        requirement = ClaimRequirement("feature", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        query = DiscoveryQuery("q1", "g1", "feature", ("software_engineering",), "feature exists", "official_documentation", "OFFICIAL", 365, "need official docs")
        metadata, content = source_metadata("s1", "official_documentation", "OFFICIAL", "vendor-A")
        envelope = SourceEnvelope(metadata, content, ({
            "assertion_id": "a1", "claim_id": "feature", "source_id": "s1",
            "stance": "SUPPORTS", "locator": "docs/features", "excerpt": "Feature is documented.",
        },))
        adapter = StaticDiscoveryAdapter({"q1": [envelope]})
        result = DiscoveryCoordinator(ledger, {"official_documentation": adapter}).discover([query])
        self.assertEqual(result.status, "COMPLETED")
        self.assertEqual(ledger.evaluate_claim("feature", NOW).status, EvidenceStatus.SUPPORTED)

    def test_failed_adapter_query_rolls_back_partial_ingestion(self):
        requirement = ClaimRequirement("feature", "Feature exists", "feature_support")
        ledger = self.make_ledger(requirement)
        query = DiscoveryQuery("q1", "g1", "feature", (), "feature exists", "official_documentation", "OFFICIAL", 365, "need docs")
        good_meta, good_content = source_metadata("s1", "official_documentation", "OFFICIAL", "vendor-A")
        good = SourceEnvelope(good_meta, good_content, ({
            "assertion_id": "a1", "claim_id": "feature", "source_id": "s1",
            "stance": "SUPPORTS", "locator": "docs", "excerpt": "Good evidence.",
        },))
        bad_meta, bad_content = source_metadata("s2", "official_documentation", "OFFICIAL", "vendor-A")
        bad = SourceEnvelope(bad_meta, bad_content, ({
            "assertion_id": "a2", "claim_id": "undeclared", "source_id": "s2",
            "stance": "SUPPORTS", "locator": "docs", "excerpt": "Invalid evidence.",
        },))
        adapter = StaticDiscoveryAdapter({"q1": [good, bad]})
        result = DiscoveryCoordinator(ledger, {"official_documentation": adapter}).discover([query])
        self.assertEqual(result.results[0].status, "REJECTED")
        self.assertEqual(ledger.sources, {})
        self.assertEqual(ledger.assertions, {})


class TechnologyEvaluationTests(EvidenceLedgerTests):
    def add_candidate_evidence(self, ledger, candidate_id, claim_suffix, claim_type, value, source_type, groups):
        claim_id = f"{candidate_id}.{claim_suffix}"
        ledger.add_requirement(ClaimRequirement(claim_id, f"{claim_suffix} for {candidate_id}", claim_type))
        refs = []
        for index, group in enumerate(groups, start=1):
            refs.append(self.add_evidence(
                ledger, claim_id, f"{candidate_id}-{claim_suffix}-{index}",
                source_type, "INDEPENDENT_EXPERT" if source_type in {"independent_benchmark", "reproducible_benchmark"} else "MAINTAINER",
                group, observed_value=value,
            ))
        return claim_id, tuple(refs)

    def build_candidate(self, ledger, candidate_id, score, vram=12):
        vram_claim, vram_refs = self.add_candidate_evidence(
            ledger, candidate_id, "vram", "hardware_compatibility", vram,
            "test_report", [candidate_id + "-lab"],
        )
        os_claim, os_refs = self.add_candidate_evidence(
            ledger, candidate_id, "environment.os", "hardware_compatibility", "Linux",
            "test_report", [candidate_id + "-os-lab"],
        )
        gpu_claim, gpu_refs = self.add_candidate_evidence(
            ledger, candidate_id, "environment.gpu", "hardware_compatibility", "test-device",
            "test_report", [candidate_id + "-gpu-lab"],
        )
        perf_claim, perf_refs = self.add_candidate_evidence(
            ledger, candidate_id, "performance", "performance", {"latency_ms": 10 if score >= 85 else 16},
            "independent_benchmark", [candidate_id + "-bench-A", candidate_id + "-bench-B"],
        )
        return TechnologyCandidate(
            candidate_id=candidate_id,
            name=f"Runtime {candidate_id}",
            category="local_inference",
            version="1.0.0",
            vendor_or_maintainer="Maintainer " + candidate_id,
            facts=(
                CandidateFact("vram_gb", vram, vram_claim, vram_refs),
                CandidateFact("environment.os", "Linux", os_claim, os_refs),
                CandidateFact("environment.gpu", "test-device", gpu_claim, gpu_refs),
            ),
            criteria=(CandidateCriterion(
                "performance", score, perf_claim, perf_refs, 0.1,
                "repeated local benchmark", "BENCH-" + candidate_id,
                "Same host, batch, precision and thermal conditions.",
            ),),
            tradeoffs=("Needs environment-specific validation.",),
            valid_for_environment=("Linux", "same GPU/runtime snapshot"),
            assessed_environment={"os": "Linux", "gpu": "test-device"},
        )

    def test_catalog_candidate_proposal_requires_and_preserves_evidence(self):
        ledger = self.make_ledger()
        candidate = self.build_candidate(ledger, "A", 92)
        catalog = TechnologyCatalog()
        proposal = catalog.propose_candidate(candidate, ledger, "Add evidence-backed runtime candidate.")
        self.assertEqual(proposal.status, "PROPOSED_REQUIRES_REVIEW")
        self.assertEqual(proposal.candidate_id, "A")
        self.assertTrue(proposal.evidence_refs)
        self.assertEqual(catalog.candidates, ())

    def test_catalog_rejects_candidate_with_unsupported_criterion(self):
        ledger = self.make_ledger(ClaimRequirement("a.vram", "VRAM", "hardware_compatibility"))
        self.add_evidence(ledger, "a.vram", "s1", "test_report", "MAINTAINER", "lab-A", observed_value=12)
        candidate = TechnologyCandidate(
            "A", "A", "runtime", "1.0", "Maintainer",
            (CandidateFact("vram_gb", 12, "a.vram", ("assert-s1",)),),
            (CandidateCriterion("performance", 90, "missing", ("missing-ref",), 0.1, "benchmark", "BENCH-A"),),
            (), ("Linux",), {"os": "Linux"},
        )
        with self.assertRaises(ResearchError):
            TechnologyCatalog().propose_candidate(candidate, ledger, "Evidence is incomplete.")

    def test_benchmark_environment_mismatch_is_a_hard_failure(self):
        ledger = self.make_ledger()
        candidate = self.build_candidate(ledger, "A", 92)
        mismatched = TechnologyCandidate(
            candidate.candidate_id, candidate.name, candidate.category, candidate.version,
            candidate.vendor_or_maintainer, candidate.facts, candidate.criteria,
            candidate.tradeoffs, candidate.valid_for_environment, {"os": "Windows"},
        )
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [mismatched],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        self.assertEqual(result.assessments[0].status, AssessmentStatus.REJECTED)
        self.assertTrue(any(x.field == "os" and x.status == ConstraintStatus.FAIL for x in result.assessments[0].hard_constraints_failed))

    def test_missing_benchmark_environment_is_unknown(self):
        ledger = self.make_ledger()
        candidate = self.build_candidate(ledger, "A", 92)
        incomplete = TechnologyCandidate(
            candidate.candidate_id, candidate.name, candidate.category, candidate.version,
            candidate.vendor_or_maintainer, candidate.facts, candidate.criteria,
            candidate.tradeoffs, candidate.valid_for_environment, {},
        )
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [incomplete],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        self.assertEqual(result.assessments[0].status, AssessmentStatus.INCONCLUSIVE)
        self.assertTrue(any(x.field == "os" and x.status == ConstraintStatus.UNKNOWN for x in result.assessments[0].hard_constraints_unknown))

    def test_hard_constraint_failure_overrides_high_weighted_score(self):
        ledger = self.make_ledger()
        candidate = self.build_candidate(ledger, "A", 99, vram=4)
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [candidate],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        assessment = result.assessments[0]
        self.assertEqual(assessment.status, AssessmentStatus.REJECTED)
        self.assertEqual(assessment.hard_constraints_failed[0].status, ConstraintStatus.FAIL)
        self.assertIsNone(result.recommended_candidate_id)

    def test_unknown_hard_constraint_does_not_pass(self):
        ledger = self.make_ledger()
        candidate = TechnologyCandidate("A", "A", "runtime", "1.0", "Maintainer", (), (), (), ("Linux",), {})
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [candidate],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        self.assertEqual(result.assessments[0].status, AssessmentStatus.INCONCLUSIVE)
        self.assertEqual(result.assessments[0].hard_constraints_unknown[0].status, ConstraintStatus.UNKNOWN)

    def test_two_candidates_with_supported_evidence_can_be_compared(self):
        ledger = self.make_ledger(ClaimRequirement(
            "shared-security", "Two independent reviews support the security baseline.",
            "security_posture", importance="HIGH",
        ))
        self.add_evidence(ledger, "shared-security", "shared-sec-1", "independent_security_assessment", "INDEPENDENT_EXPERT", "audit-A")
        self.add_evidence(ledger, "shared-security", "shared-sec-2", "scorecard_assessment", "INDEPENDENT_EXPERT", "audit-B")
        a = self.build_candidate(ledger, "A", 90)
        b = self.build_candidate(ledger, "B", 72)
        result = TechnologyEvaluator(ledger, recommendation_threshold=80, recommendation_margin=5).evaluate(
            "TASK-EVAL", [a, b],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux", "gpu": "test-device"},
            required_claim_ids=["shared-security"], now=NOW,
        )
        self.assertEqual(result.status, DecisionStatus.RECOMMENDED)
        self.assertEqual(result.recommended_candidate_id, "A")
        self.assertEqual(next(x for x in result.assessments if x.candidate_id == "A").status, AssessmentStatus.RECOMMENDED)
        self.assertEqual(result.shortlist_candidate_ids, ("B",))

    def test_one_candidate_can_only_be_shortlisted_not_declared_best(self):
        ledger = self.make_ledger()
        candidate = self.build_candidate(ledger, "A", 92)
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [candidate],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        self.assertEqual(result.status, DecisionStatus.SHORTLISTED)
        self.assertIsNone(result.recommended_candidate_id)
        self.assertEqual(result.shortlist_candidate_ids, ("A",))

    def test_close_scores_return_shortlist_not_winner(self):
        ledger = self.make_ledger()
        a = self.build_candidate(ledger, "A", 90)
        b = self.build_candidate(ledger, "B", 88)
        result = TechnologyEvaluator(ledger, recommendation_threshold=80, recommendation_margin=5).evaluate(
            "TASK-EVAL", [a, b],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        self.assertEqual(result.status, DecisionStatus.SHORTLISTED)
        self.assertIsNone(result.recommended_candidate_id)

    def test_unsupported_criterion_is_not_scored(self):
        ledger = self.make_ledger(ClaimRequirement("a.vram", "VRAM", "hardware_compatibility"))
        self.add_evidence(ledger, "a.vram", "s1", "test_report", "MAINTAINER", "lab-A", observed_value=12)
        candidate = TechnologyCandidate(
            "A", "A", "runtime", "1.0", "Maintainer",
            (CandidateFact("vram_gb", 12, "a.vram", ("assert-s1",)),),
            (CandidateCriterion("performance", 95, "missing-performance", ("missing-ref",), 0.1, "benchmark", "BENCH-A"),),
            (), ("Linux",), {},
        )
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [candidate],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, now=NOW,
        )
        self.assertEqual(result.status, DecisionStatus.INCONCLUSIVE)
        self.assertIsNone(result.assessments[0].weighted_score_0_100)
        self.assertEqual(result.assessments[0].criteria[0].status, "UNSUPPORTED_EVIDENCE")

    def test_hard_constraint_fact_value_must_match_source_assertion(self):
        ledger = self.make_ledger(ClaimRequirement("a.vram", "VRAM", "hardware_compatibility"))
        self.add_evidence(ledger, "a.vram", "s1", "test_report", "MAINTAINER", "lab-A", observed_value=4)
        candidate = TechnologyCandidate(
            "A", "A", "runtime", "1.0", "Maintainer",
            (CandidateFact("vram_gb", 16, "a.vram", ("assert-s1",)),),
            (), (), ("Linux",), {},
        )
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [candidate],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [], environment={"os": "Linux"}, now=NOW,
        )
        self.assertTrue(any(
            item.field == "vram_gb" and item.status == ConstraintStatus.UNKNOWN
            for item in result.assessments[0].hard_constraints_unknown
        ))

    def test_unsupported_or_missing_critical_claim_prevents_recommendation(self):
        ledger = self.make_ledger(ClaimRequirement(
            "global-security", "Independent security evidence", "security_posture",
        ))
        a = self.build_candidate(ledger, "A", 95)
        b = self.build_candidate(ledger, "B", 70)
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [a, b],
            [HardConstraint("min-vram", "vram_gb", "gte", 8, "hardware_compatibility", "At least 8GB VRAM.")],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={"os": "Linux"}, required_claim_ids=["global-security"], now=NOW,
        )
        self.assertEqual(result.status, DecisionStatus.SHORTLISTED)
        self.assertIsNone(result.recommended_candidate_id)

    def test_invalid_operator_is_rejected_even_when_fact_is_missing(self):
        ledger = self.make_ledger()
        candidate = TechnologyCandidate("A", "A", "runtime", "1.0", "Maintainer", (), (), (), (), {})
        with self.assertRaises(ResearchError):
            TechnologyEvaluator(ledger).evaluate(
                "TASK-EVAL", [candidate],
                [HardConstraint("bad", "field", "approx", 1, "feature_support", "Bad operator.")],
                [], environment={}, now=NOW,
            )

    def test_duplicate_candidate_ids_are_rejected(self):
        ledger = self.make_ledger()
        candidate = TechnologyCandidate("A", "A", "runtime", "1.0", "Maintainer", (), (), (), (), {})
        with self.assertRaises(ResearchError):
            TechnologyEvaluator(ledger).evaluate(
                "TASK-EVAL", [candidate, candidate], [], [],
                environment={}, now=NOW,
            )

    def test_required_claims_are_part_of_recommendation_gate(self):
        ledger = self.make_ledger(ClaimRequirement("critical", "Critical property", "security_posture"))
        a = self.build_candidate(ledger, "A", 95)
        b = self.build_candidate(ledger, "B", 70)
        result = TechnologyEvaluator(ledger).evaluate(
            "TASK-EVAL", [a, b], [],
            [WeightedCriterion("performance", "Performance", 100)],
            environment={}, required_claim_ids=["critical"], now=NOW,
        )
        self.assertEqual(result.status, DecisionStatus.SHORTLISTED)
        self.assertIsNone(result.recommended_candidate_id)

    def test_weights_must_be_positive(self):
        ledger = self.make_ledger()
        candidate = TechnologyCandidate("A", "A", "runtime", "1.0", "Maintainer", (), (), (), (), {})
        with self.assertRaises(ResearchError):
            TechnologyEvaluator(ledger).evaluate(
                "TASK-EVAL", [candidate], [],
                [WeightedCriterion("quality", "Quality", 0)],
                environment={}, now=NOW,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
