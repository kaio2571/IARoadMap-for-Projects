"""Evidence-aware Domain Research Planner and Technology Evaluator.

Experimental DISS Phase 3 reference implementation.
- No network calls are performed by this module.
- External research is provided through an explicit adapter contract.
- Missing or weak evidence yields UNKNOWN/INCONCLUSIVE, never a fabricated pass.
- The evaluator never grants authority to install, execute, purchase, deploy or modify.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timedelta, timezone
from enum import Enum
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Any, Mapping, Protocol, Sequence

POLICY_VERSION = "0.1.0"
CATALOG_VERSION = "0.1.0"
EVALUATOR_VERSION = "0.1.0"
DEFAULT_POLICY_PATH = Path(__file__).with_name("domain_research_policy.json")
DEFAULT_TECH_CATALOG_PATH = Path(__file__).with_name("technology_catalog.json")


class ResearchError(ValueError):
    """Invalid research/evidence/evaluation contract."""


class EvidenceStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    CONFLICTED = "CONFLICTED"
    STALE = "STALE"
    INSUFFICIENT = "INSUFFICIENT"


class GapStatus(str, Enum):
    OPEN = "OPEN"
    PARTIALLY_ADDRESSED = "PARTIALLY_ADDRESSED"
    CLOSED = "CLOSED"
    BLOCKED = "BLOCKED"


class ConstraintStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class AssessmentStatus(str, Enum):
    RECOMMENDED = "RECOMMENDED"
    SHORTLISTED = "SHORTLISTED"
    REJECTED = "REJECTED"
    INCONCLUSIVE = "INCONCLUSIVE"


class DecisionStatus(str, Enum):
    RECOMMENDED = "RECOMMENDED"
    SHORTLISTED = "SHORTLISTED"
    INCONCLUSIVE = "INCONCLUSIVE"


TRUST_RANK = {
    "UNVERIFIED": 0,
    "COMMUNITY": 1,
    "VENDOR": 2,
    "MAINTAINER": 3,
    "OFFICIAL": 4,
    "INDEPENDENT_EXPERT": 4,
    "REGULATOR": 5,
    "STANDARDS_BODY": 5,
}

ALLOWED_STANCES = frozenset({"SUPPORTS", "CONTRADICTS", "CONTEXT"})
ALLOWED_HASH_ALGORITHMS = frozenset({"sha256", "sha1"})


@dataclass(frozen=True)
class ClaimRequirement:
    claim_id: str
    statement: str
    claim_type: str
    importance: str = "MEDIUM"
    min_independent_publishers: int | None = None
    max_age_days: int | None = None
    required: bool = True

    def __post_init__(self) -> None:
        if not self.claim_id.strip() or not self.statement.strip() or not self.claim_type.strip():
            raise ResearchError("claim_id, statement and claim_type are required")
        if self.importance.upper() not in {"CRITICAL", "HIGH", "MEDIUM", "LOW"}:
            raise ResearchError(f"invalid claim importance: {self.importance}")
        if self.min_independent_publishers is not None and self.min_independent_publishers < 1:
            raise ResearchError("min_independent_publishers must be >= 1")
        if self.max_age_days is not None and self.max_age_days < 1:
            raise ResearchError("max_age_days must be >= 1")


@dataclass(frozen=True)
class EvidenceSource:
    source_id: str
    uri: str
    title: str
    publisher: str
    independence_group: str
    source_type: str
    trust_tier: str
    publisher_identity_verified: bool
    trust_verification_method: str
    trust_verification_ref: str
    published_at: str | None
    updated_at: str | None
    retrieved_at: str
    version: str | None
    revision: str | None
    content_hash: str
    hash_algorithm: str
    content_hash_verified: bool
    license_expression: str
    limitations: tuple[str, ...]
    valid_until: str | None


@dataclass(frozen=True)
class EvidenceAssertion:
    assertion_id: str
    claim_id: str
    source_id: str
    stance: str
    locator: str
    excerpt: str
    excerpt_hash: str
    observed_value: Any = None
    notes: str = ""


@dataclass(frozen=True)
class ClaimEvidenceResult:
    claim_id: str
    claim_type: str
    status: EvidenceStatus
    accepted_support_refs: tuple[str, ...]
    contradiction_refs: tuple[str, ...]
    rejected_refs: tuple[str, ...]
    independent_publishers: tuple[str, ...]
    required_independent_publishers: int
    rationale: str
    limitations: tuple[str, ...]


@dataclass(frozen=True)
class ResearchGap:
    gap_id: str
    task_id: str
    domain_ids: tuple[str, ...]
    claim_id: str
    question: str
    claim_type: str
    priority: str
    required_source_types: tuple[str, ...]
    status: GapStatus
    rationale: str


@dataclass(frozen=True)
class ResearchPlan:
    plan_id: str
    task_id: str
    task: str
    domain_ids: tuple[str, ...]
    domain_resolution_status: str
    domain_context_bundle_id: str | None
    gaps: tuple[ResearchGap, ...]
    evidence_results: tuple[ClaimEvidenceResult, ...]
    uncertainties: tuple[str, ...]
    status: str
    created_at: str
    policy_version: str


@dataclass(frozen=True)
class DiscoveryQuery:
    query_id: str
    gap_id: str
    claim_id: str
    domain_ids: tuple[str, ...]
    query: str
    source_type: str
    required_trust_tier: str
    max_age_days: int | None
    reason: str
    reference_hints: tuple[Mapping[str, Any], ...] = ()


@dataclass(frozen=True)
class SourceEnvelope:
    """Adapter return type. The adapter must return the exact bytes it hashed."""
    metadata: Mapping[str, Any]
    content: str | bytes
    assertions: tuple[Mapping[str, Any], ...]


@dataclass(frozen=True)
class DiscoveryQueryResult:
    query_id: str
    source_type: str
    status: str
    sources_registered: tuple[str, ...]
    assertions_registered: tuple[str, ...]
    error: str = ""


@dataclass(frozen=True)
class DiscoveryRun:
    results: tuple[DiscoveryQueryResult, ...]
    status: str
    limitations: tuple[str, ...]


@dataclass(frozen=True)
class CandidateFact:
    field: str
    value: Any
    claim_id: str
    evidence_refs: tuple[str, ...]


@dataclass(frozen=True)
class CandidateCriterion:
    criterion_id: str
    score_0_100: float
    claim_id: str
    evidence_refs: tuple[str, ...]
    uncertainty: float
    method: str
    benchmark_ref: str
    notes: str = ""


@dataclass(frozen=True)
class TechnologyCandidate:
    candidate_id: str
    name: str
    category: str
    version: str
    vendor_or_maintainer: str
    facts: tuple[CandidateFact, ...]
    criteria: tuple[CandidateCriterion, ...]
    tradeoffs: tuple[str, ...]
    valid_for_environment: tuple[str, ...]
    assessed_environment: Mapping[str, Any]


@dataclass(frozen=True)
class CatalogCandidateProposal:
    proposal_id: str
    catalog_version: str
    candidate_id: str
    candidate_payload: Mapping[str, Any]
    evidence_refs: tuple[str, ...]
    reason: str
    status: str = "PROPOSED_REQUIRES_REVIEW"


@dataclass(frozen=True)
class HardConstraint:
    constraint_id: str
    field: str
    operator: str
    expected: Any
    claim_type: str
    rationale: str


@dataclass(frozen=True)
class WeightedCriterion:
    criterion_id: str
    label: str
    weight: float
    required: bool = True


@dataclass(frozen=True)
class ConstraintOutcome:
    constraint_id: str
    field: str
    status: ConstraintStatus
    expected: Any
    observed: Any
    evidence_refs: tuple[str, ...]
    rationale: str


@dataclass(frozen=True)
class CriterionOutcome:
    criterion_id: str
    weight: float
    score_0_100: float | None
    uncertainty: float | None
    evidence_refs: tuple[str, ...]
    status: str
    method: str
    benchmark_ref: str
    rationale: str


@dataclass(frozen=True)
class CandidateAssessment:
    candidate_id: str
    name: str
    version: str
    status: AssessmentStatus
    hard_constraints_passed: tuple[ConstraintOutcome, ...]
    hard_constraints_failed: tuple[ConstraintOutcome, ...]
    hard_constraints_unknown: tuple[ConstraintOutcome, ...]
    criteria: tuple[CriterionOutcome, ...]
    weighted_score_0_100: float | None
    evidence_coverage_percent: float
    supported_claim_ids: tuple[str, ...]
    unresolved_claim_ids: tuple[str, ...]
    tradeoffs: tuple[str, ...]
    valid_for_environment: tuple[str, ...]
    rationale: str


@dataclass(frozen=True)
class TechnologyEvaluation:
    evaluation_id: str
    task_id: str
    status: DecisionStatus
    recommended_candidate_id: str | None
    shortlist_candidate_ids: tuple[str, ...]
    assessments: tuple[CandidateAssessment, ...]
    claim_evidence: tuple[ClaimEvidenceResult, ...]
    hard_constraints: tuple[HardConstraint, ...]
    criteria_weights: tuple[WeightedCriterion, ...]
    environment: Mapping[str, Any]
    assumptions: tuple[str, ...]
    limitations: tuple[str, ...]
    evaluated_at: str
    evaluator_version: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ResearchPolicy:
    policy_version: str
    source_type_trust: Mapping[str, str]
    claim_policies: Mapping[str, Mapping[str, Any]]
    curated_references: tuple[Mapping[str, Any], ...]

    @classmethod
    def load(cls, path: str | Path = DEFAULT_POLICY_PATH) -> "ResearchPolicy":
        try:
            payload = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ResearchError(f"cannot load research policy: {exc}") from exc
        version = str(payload.get("policy_version", "")).strip()
        sources = payload.get("source_type_trust")
        claims = payload.get("claim_policies")
        references = payload.get("curated_references", [])
        if not version or not isinstance(sources, dict) or not isinstance(claims, dict):
            raise ResearchError("policy_version, source_type_trust and claim_policies are required")
        for source_type, tier in sources.items():
            if not str(source_type).strip() or tier not in TRUST_RANK:
                raise ResearchError(f"invalid trust tier for source type {source_type!r}")
        for claim_type, item in claims.items():
            allowed = item.get("allowed_source_types")
            if not isinstance(allowed, list) or not allowed:
                raise ResearchError(f"claim policy {claim_type} requires allowed_source_types")
            if any(source_type not in sources for source_type in allowed):
                raise ResearchError(f"claim policy {claim_type} references an unknown source type")
            minimum_tier = str(item.get("minimum_trust_tier", "OFFICIAL"))
            if minimum_tier not in TRUST_RANK:
                raise ResearchError(f"claim policy {claim_type} has an unknown minimum trust tier")
            if int(item.get("min_independent_publishers", 1)) < 1:
                raise ResearchError(f"claim policy {claim_type} has invalid publisher threshold")
            max_age = item.get("max_age_days")
            if max_age is not None and int(max_age) < 1:
                raise ResearchError(f"claim policy {claim_type} has invalid max_age_days")
        return cls(version, dict(sources), dict(claims), tuple(references))

    def claim_policy(self, claim_type: str) -> Mapping[str, Any]:
        try:
            return self.claim_policies[claim_type]
        except KeyError as exc:
            raise ResearchError(f"no evidence policy exists for claim type {claim_type!r}") from exc

    def allowed_source_types(self, claim_type: str) -> tuple[str, ...]:
        return tuple(self.claim_policy(claim_type)["allowed_source_types"])

    def reference_hints(self, claim_type: str, source_type: str) -> tuple[Mapping[str, Any], ...]:
        return tuple(
            ref for ref in self.curated_references
            if ref.get("source_type") == source_type
            and claim_type in ref.get("supports_claim_types", [])
        )


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _utc(value: str | None, field_name: str, required: bool = False) -> datetime | None:
    if not value:
        if required:
            raise ResearchError(f"{field_name} is required")
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ResearchError(f"{field_name} must be ISO-8601: {value!r}") from exc
    if parsed.tzinfo is None:
        raise ResearchError(f"{field_name} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _clock(value: datetime | None) -> datetime:
    result = value or datetime.now(timezone.utc)
    if result.tzinfo is None:
        raise ResearchError("evaluation clock must be timezone-aware")
    return result.astimezone(timezone.utc)


def _enum_value(value: Any) -> str:
    return value.value if isinstance(value, Enum) else str(value)


def _field_map(candidate: TechnologyCandidate) -> dict[str, CandidateFact]:
    values: dict[str, CandidateFact] = {}
    for fact in candidate.facts:
        if fact.field in values:
            raise ResearchError(f"duplicate candidate fact: {candidate.candidate_id}.{fact.field}")
        values[fact.field] = fact
    return values


class ResearchEvidenceLedger:
    """Immutable-by-interface evidence ledger with claim-specific source policies."""

    def __init__(
        self,
        policy: ResearchPolicy | None = None,
        requirements: Sequence[ClaimRequirement] = (),
    ) -> None:
        self.policy = policy or ResearchPolicy.load()
        self.requirements: dict[str, ClaimRequirement] = {}
        for item in requirements:
            if item.claim_id in self.requirements:
                raise ResearchError(f"duplicate claim requirement: {item.claim_id}")
            self.policy.claim_policy(item.claim_type)
            self.requirements[item.claim_id] = item
        self.sources: dict[str, EvidenceSource] = {}
        self.assertions: dict[str, EvidenceAssertion] = {}

    def add_requirement(self, requirement: ClaimRequirement) -> None:
        self.policy.claim_policy(requirement.claim_type)
        existing = self.requirements.get(requirement.claim_id)
        if existing and existing != requirement:
            raise ResearchError(f"claim requirement is immutable once registered: {requirement.claim_id}")
        self.requirements[requirement.claim_id] = requirement

    def register_source(self, metadata: Mapping[str, Any], content: str | bytes) -> EvidenceSource:
        source_id = str(metadata.get("source_id", "")).strip()
        uri = str(metadata.get("uri", "")).strip()
        title = str(metadata.get("title", "")).strip()
        publisher = str(metadata.get("publisher", "")).strip()
        independence_group = str(metadata.get("independence_group", publisher)).strip()
        source_type = str(metadata.get("source_type", "")).strip()
        trust_tier = str(metadata.get("trust_tier", "")).strip().upper()
        algorithm = str(metadata.get("hash_algorithm", "sha256")).strip().lower()
        expected_hash = str(metadata.get("content_hash", "")).strip().lower()
        publisher_identity_verified = metadata.get("publisher_identity_verified") is True
        trust_verification_method = str(metadata.get("trust_verification_method", "")).strip()
        trust_verification_ref = str(metadata.get("trust_verification_ref", "")).strip()
        if not all((source_id, uri, title, publisher, independence_group, source_type, trust_tier, expected_hash)):
            raise ResearchError("source requires id, URI, title, publisher, independence group, type, trust tier and hash")
        if not publisher_identity_verified or not trust_verification_method or not trust_verification_ref:
            raise ResearchError(
                "publisher identity and trust tier must be attested by the trusted adapter "
                "with a verification method and reference"
            )
        if source_type not in self.policy.source_type_trust:
            raise ResearchError(f"unregistered source type: {source_type}")
        if trust_tier not in TRUST_RANK:
            raise ResearchError(f"unknown trust tier: {trust_tier}")
        required_tier = self.policy.source_type_trust[source_type]
        if TRUST_RANK[trust_tier] > TRUST_RANK[required_tier]:
            raise ResearchError(
                f"source trust tier cannot exceed the registry maximum for {source_type}: {required_tier}"
            )
        if algorithm not in ALLOWED_HASH_ALGORITHMS:
            raise ResearchError(f"unsupported content hash algorithm: {algorithm}")
        raw = content.encode("utf-8") if isinstance(content, str) else bytes(content)
        hasher = hashlib.new(algorithm)
        hasher.update(raw)
        actual_hash = hasher.hexdigest()
        if actual_hash != expected_hash:
            raise ResearchError(f"content hash mismatch for source {source_id}")
        retrieved_at = str(metadata.get("retrieved_at", "")).strip()
        published_at = metadata.get("published_at")
        updated_at = metadata.get("updated_at")
        valid_until = metadata.get("valid_until")
        _utc(retrieved_at, "retrieved_at", required=True)
        _utc(published_at, "published_at")
        _utc(updated_at, "updated_at")
        _utc(valid_until, "valid_until")
        source = EvidenceSource(
            source_id=source_id,
            uri=uri,
            title=title,
            publisher=publisher,
            independence_group=independence_group,
            source_type=source_type,
            trust_tier=trust_tier,
            publisher_identity_verified=publisher_identity_verified,
            trust_verification_method=trust_verification_method,
            trust_verification_ref=trust_verification_ref,
            published_at=str(published_at) if published_at else None,
            updated_at=str(updated_at) if updated_at else None,
            retrieved_at=retrieved_at,
            version=str(metadata["version"]) if metadata.get("version") is not None else None,
            revision=str(metadata["revision"]) if metadata.get("revision") is not None else None,
            content_hash=actual_hash,
            hash_algorithm=algorithm,
            content_hash_verified=True,
            license_expression=str(metadata.get("license_expression", "UNKNOWN")),
            limitations=tuple(str(x) for x in metadata.get("limitations", []) if str(x).strip()),
            valid_until=str(valid_until) if valid_until else None,
        )
        existing = self.sources.get(source_id)
        if existing and existing != source:
            raise ResearchError(f"source_id already exists with different content: {source_id}")
        self.sources[source_id] = source
        return source

    def add_assertion(self, payload: Mapping[str, Any]) -> EvidenceAssertion:
        assertion_id = str(payload.get("assertion_id", "")).strip()
        claim_id = str(payload.get("claim_id", "")).strip()
        source_id = str(payload.get("source_id", "")).strip()
        stance = str(payload.get("stance", "")).strip().upper()
        locator = str(payload.get("locator", "")).strip()
        excerpt = str(payload.get("excerpt", "")).strip()
        if not assertion_id or not claim_id or source_id not in self.sources:
            raise ResearchError("assertion requires identity, known claim and registered source")
        if claim_id not in self.requirements:
            raise ResearchError(f"assertion references undeclared claim: {claim_id}")
        if stance not in ALLOWED_STANCES:
            raise ResearchError(f"invalid assertion stance: {stance}")
        if not locator:
            raise ResearchError("assertion must identify a page, section, record or test locator")
        if len(excerpt) > 2000:
            raise ResearchError("evidence excerpt exceeds 2000 characters")
        calculated_hash = hashlib.sha256(excerpt.encode("utf-8")).hexdigest()
        supplied_hash = str(payload.get("excerpt_hash", calculated_hash)).strip().lower()
        if supplied_hash != calculated_hash:
            raise ResearchError(f"excerpt hash mismatch for assertion {assertion_id}")
        observed = payload.get("observed_value")
        _canonical_json(observed)
        item = EvidenceAssertion(
            assertion_id=assertion_id,
            claim_id=claim_id,
            source_id=source_id,
            stance=stance,
            locator=locator,
            excerpt=excerpt,
            excerpt_hash=calculated_hash,
            observed_value=observed,
            notes=str(payload.get("notes", "")),
        )
        previous = self.assertions.get(assertion_id)
        if previous and previous != item:
            raise ResearchError(f"assertion_id already exists with different content: {assertion_id}")
        self.assertions[assertion_id] = item
        return item

    def _eligible_source(
        self,
        source: EvidenceSource,
        requirement: ClaimRequirement,
        now: datetime,
    ) -> tuple[bool, str]:
        config = self.policy.claim_policy(requirement.claim_type)
        allowed = set(config["allowed_source_types"])
        if source.source_type not in allowed:
            return False, "SOURCE_TYPE_NOT_ALLOWED_FOR_CLAIM"
        min_tier = str(config.get("minimum_trust_tier", "OFFICIAL"))
        if TRUST_RANK[source.trust_tier] < TRUST_RANK[min_tier]:
            return False, "TRUST_TIER_TOO_LOW"
        if not source.content_hash_verified:
            return False, "CONTENT_HASH_UNVERIFIED"
        retrieved = _utc(source.retrieved_at, "retrieved_at", required=True)
        if retrieved and retrieved > now:
            return False, "RETRIEVAL_DATE_IN_FUTURE"
        published = _utc(source.published_at, "published_at")
        updated = _utc(source.updated_at, "updated_at")
        if published and published > now:
            return False, "PUBLICATION_DATE_IN_FUTURE"
        expiry = _utc(source.valid_until, "valid_until")
        if expiry and expiry <= now:
            return False, "SOURCE_EXPIRED"
        policy_age_days = config.get("max_age_days")
        requested_age_days = requirement.max_age_days
        if policy_age_days is None:
            age_days = requested_age_days
        elif requested_age_days is None:
            age_days = policy_age_days
        else:
            # Caller may tighten freshness, never relax the source policy.
            age_days = min(int(policy_age_days), int(requested_age_days))
        freshness_anchor = updated or retrieved
        if age_days is not None and freshness_anchor and now - freshness_anchor > timedelta(days=int(age_days)):
            return False, "SOURCE_STALE"
        # A source marked as a draft cannot satisfy a final-standard or final-regulation claim.
        if source.version and "DRAFT" in source.version.upper() and requirement.claim_type in {"regulatory_requirement", "normative_requirement"}:
            return False, "DRAFT_IS_NOT_FINAL_AUTHORITY"
        return True, "ELIGIBLE"

    def evaluate_claim(self, claim_id: str, now: datetime | None = None) -> ClaimEvidenceResult:
        try:
            requirement = self.requirements[claim_id]
        except KeyError as exc:
            raise ResearchError(f"unknown claim_id: {claim_id}") from exc
        current = _clock(now)
        config = self.policy.claim_policy(requirement.claim_type)
        policy_minimum = int(config.get("min_independent_publishers", 1))
        requested_minimum = requirement.min_independent_publishers or policy_minimum
        # Caller may require more independence, never lower the claim-specific policy.
        minimum = max(policy_minimum, requested_minimum)
        if requirement.importance.upper() == "CRITICAL":
            minimum = max(2, minimum)

        accepted_support: list[str] = []
        contradictions: list[str] = []
        rejected: list[str] = []
        support_groups: set[str] = set()
        support_limitations: list[str] = []
        stale_seen = False

        for assertion in (x for x in self.assertions.values() if x.claim_id == claim_id):
            source = self.sources[assertion.source_id]
            eligible, reason = self._eligible_source(source, requirement, current)
            if not eligible:
                rejected.append(f"{assertion.assertion_id}:{reason}")
                stale_seen = stale_seen or reason in {"SOURCE_STALE", "SOURCE_EXPIRED", "DRAFT_IS_NOT_FINAL_AUTHORITY"}
                continue
            if assertion.stance == "SUPPORTS":
                accepted_support.append(assertion.assertion_id)
                support_groups.add(source.independence_group)
                support_limitations.extend(source.limitations)
            elif assertion.stance == "CONTRADICTS":
                contradictions.append(assertion.assertion_id)

        if accepted_support and contradictions:
            status = EvidenceStatus.CONFLICTED
            rationale = "Current eligible evidence contains both supporting and contradicting assertions."
        elif contradictions:
            status = EvidenceStatus.CONTRADICTED
            rationale = "Eligible evidence contradicts the claim; do not treat it as established."
        elif len(support_groups) >= minimum:
            status = EvidenceStatus.SUPPORTED
            rationale = "The claim meets its source-type, trust, freshness, integrity and independence requirements."
        elif accepted_support:
            status = EvidenceStatus.PARTIALLY_SUPPORTED
            rationale = f"Supporting evidence exists from {len(support_groups)} independent publisher group(s); {minimum} required."
        elif stale_seen:
            status = EvidenceStatus.STALE
            rationale = "Only stale, expired or non-final evidence was found for this claim."
        else:
            status = EvidenceStatus.INSUFFICIENT
            rationale = "No eligible, integrity-verified supporting evidence is registered for this claim."

        return ClaimEvidenceResult(
            claim_id=claim_id,
            claim_type=requirement.claim_type,
            status=status,
            accepted_support_refs=tuple(sorted(accepted_support)),
            contradiction_refs=tuple(sorted(contradictions)),
            rejected_refs=tuple(sorted(rejected)),
            independent_publishers=tuple(sorted(support_groups)),
            required_independent_publishers=minimum,
            rationale=rationale,
            limitations=tuple(sorted(set(support_limitations))),
        )

    def evaluate_all(self, now: datetime | None = None) -> tuple[ClaimEvidenceResult, ...]:
        return tuple(self.evaluate_claim(claim_id, now) for claim_id in sorted(self.requirements))

    def supported_assertions(self, claim_id: str, refs: Sequence[str], result: ClaimEvidenceResult) -> bool:
        required = set(refs)
        accepted = set(result.accepted_support_refs)
        if not required or not required.issubset(accepted):
            return False
        if any(
            ref not in self.assertions
            or self.assertions[ref].claim_id != claim_id
            or self.assertions[ref].stance != "SUPPORTS"
            for ref in required
        ):
            return False
        groups = {
            self.sources[self.assertions[ref].source_id].independence_group
            for ref in required
        }
        return len(groups) >= result.required_independent_publishers

    def supported_fact(
        self, claim_id: str, refs: Sequence[str], value: Any,
        result: ClaimEvidenceResult,
    ) -> bool:
        if not self.supported_assertions(claim_id, refs, result):
            return False
        # Prevent a cited assertion from being reused to support a different value.
        return all(self.assertions[ref].observed_value == value for ref in refs)


class ResearchConnector(Protocol):
    """External research adapter supplied by a trusted runtime/provider."""
    def search(self, query: DiscoveryQuery) -> Sequence[SourceEnvelope]:
        ...


class StaticDiscoveryAdapter:
    """Deterministic offline adapter for fixtures and reproducible tests."""
    def __init__(self, results: Mapping[str, Sequence[SourceEnvelope]]) -> None:
        self.results = dict(results)

    def search(self, query: DiscoveryQuery) -> Sequence[SourceEnvelope]:
        return tuple(self.results.get(query.query_id, ()))


class ResearchGapPlanner:
    def __init__(self, ledger: ResearchEvidenceLedger) -> None:
        self.ledger = ledger

    def identify_gaps(
        self,
        task_id: str,
        task: str,
        domain_resolution: Any,
        claim_requirements: Sequence[ClaimRequirement],
        *,
        domain_context_bundle: Any = None,
        now: datetime | None = None,
    ) -> ResearchPlan:
        if not task_id.strip() or not task.strip():
            raise ResearchError("task_id and task are required")
        status = _enum_value(
            domain_resolution.get("status", "") if isinstance(domain_resolution, Mapping)
            else getattr(domain_resolution, "status", "")
        ).upper()
        primary = (
            domain_resolution.get("primary_domain_id") if isinstance(domain_resolution, Mapping)
            else getattr(domain_resolution, "primary_domain_id", None)
        )
        secondary = (
            domain_resolution.get("secondary_domain_ids", ()) if isinstance(domain_resolution, Mapping)
            else getattr(domain_resolution, "secondary_domain_ids", ())
        )
        subdomains = (
            domain_resolution.get("subdomain_ids", ()) if isinstance(domain_resolution, Mapping)
            else getattr(domain_resolution, "subdomain_ids", ())
        )
        domain_ids = tuple(dict.fromkeys(x for x in (primary, *(secondary or ()), *(subdomains or ())) if x))
        bundle_id = (
            domain_context_bundle.get("bundle_id") if isinstance(domain_context_bundle, Mapping)
            else getattr(domain_context_bundle, "bundle_id", None)
        ) if domain_context_bundle is not None else None

        # OOD is not silently mapped to a known domain; it may still run domain-neutral discovery.
        blocked = status in {"NEEDS_CLARIFICATION", "BLOCKED_POLICY"}
        gaps: list[ResearchGap] = []
        results: list[ClaimEvidenceResult] = []
        uncertainties: list[str] = []
        if not domain_ids and not blocked:
            uncertainties.append("No primary/secondary domain identifier was provided; queries must remain domain-neutral.")
        if domain_context_bundle is None:
            uncertainties.append("No Domain Context Bundle supplied; this plan is not grounded in a Phase 2 profile snapshot.")

        for requirement in claim_requirements:
            self.ledger.add_requirement(requirement)
            result = self.ledger.evaluate_claim(requirement.claim_id, now)
            results.append(result)
            if result.status == EvidenceStatus.SUPPORTED:
                continue
            if blocked:
                gap_status = GapStatus.BLOCKED
                priority = "BLOCKED"
            elif result.status in {EvidenceStatus.CONFLICTED, EvidenceStatus.CONTRADICTED, EvidenceStatus.STALE}:
                gap_status = GapStatus.OPEN
                priority = "CRITICAL" if requirement.importance.upper() in {"CRITICAL", "HIGH"} else "HIGH"
            else:
                gap_status = GapStatus.OPEN
                priority = requirement.importance.upper()
            config = self.ledger.policy.claim_policy(requirement.claim_type)
            source_types = tuple(config["allowed_source_types"])
            gap_payload = {
                "task_id": task_id,
                "domain_ids": list(domain_ids),
                "claim_id": requirement.claim_id,
                "claim_type": requirement.claim_type,
                "statement": requirement.statement,
                "status": gap_status.value,
            }
            gaps.append(ResearchGap(
                gap_id=_digest(gap_payload)[:24],
                task_id=task_id,
                domain_ids=domain_ids,
                claim_id=requirement.claim_id,
                question=requirement.statement,
                claim_type=requirement.claim_type,
                priority=priority,
                required_source_types=source_types,
                status=gap_status,
                rationale=result.rationale,
            ))

        plan_status = "BLOCKED_CLARIFICATION" if blocked and status == "NEEDS_CLARIFICATION" else (
            "BLOCKED_POLICY" if status == "BLOCKED_POLICY" else (
                "OUT_OF_TAXONOMY_EXPLORATORY" if status == "OUT_OF_TAXONOMY" and gaps else (
                    "OUT_OF_TAXONOMY_NO_GAPS" if status == "OUT_OF_TAXONOMY" else (
                        "READY_FOR_RESEARCH" if gaps else "EVIDENCE_SUFFICIENT"
                    )
                )
            )
        )
        if status == "PROVISIONAL":
            uncertainties.append("Domain classification is PROVISIONAL; research queries are advisory and domain-neutral alternatives must be preserved.")
        if any(item.status == GapStatus.BLOCKED for item in gaps):
            uncertainties.append("Research gaps are blocked by domain resolution; resolve ambiguity/policy before querying.")
        created = _clock(now).isoformat()
        plan_material = {
            "task_id": task_id,
            "task": task,
            "domain_ids": list(domain_ids),
            "bundle_id": bundle_id,
            "gaps": [asdict(x) for x in gaps],
            "policy_version": self.ledger.policy.policy_version,
        }
        return ResearchPlan(
            plan_id=_digest(plan_material)[:32],
            task_id=task_id,
            task=task,
            domain_ids=domain_ids,
            domain_resolution_status=status,
            domain_context_bundle_id=str(bundle_id) if bundle_id else None,
            gaps=tuple(gaps),
            evidence_results=tuple(results),
            uncertainties=tuple(uncertainties),
            status=plan_status,
            created_at=created,
            policy_version=self.ledger.policy.policy_version,
        )

    def build_queries(self, plan: ResearchPlan) -> tuple[DiscoveryQuery, ...]:
        if plan.status in {"BLOCKED_CLARIFICATION", "BLOCKED_POLICY"}:
            return ()
        queries: list[DiscoveryQuery] = []
        for gap in plan.gaps:
            if gap.status == GapStatus.BLOCKED:
                continue
            config = self.ledger.policy.claim_policy(gap.claim_type)
            for source_type in gap.required_source_types:
                trust = self.ledger.policy.source_type_trust[source_type]
                query_text = " ".join(part for part in (
                    gap.question,
                    " ".join(gap.domain_ids),
                    source_type.replace("_", " "),
                ) if part)
                material = {
                    "gap_id": gap.gap_id,
                    "source_type": source_type,
                    "query": query_text,
                    "policy_version": plan.policy_version,
                }
                queries.append(DiscoveryQuery(
                    query_id=_digest(material)[:24],
                    gap_id=gap.gap_id,
                    claim_id=gap.claim_id,
                    domain_ids=gap.domain_ids,
                    query=query_text,
                    source_type=source_type,
                    required_trust_tier=str(config.get("minimum_trust_tier", trust)),
                    max_age_days=config.get("max_age_days"),
                    reason=f"Claim {gap.claim_id} requires source type {source_type} for {gap.claim_type}.",
                    reference_hints=self.ledger.policy.reference_hints(gap.claim_type, source_type),
                ))
        return tuple(queries)


class DiscoveryCoordinator:
    """Runs explicit adapters; no implicit network access or hidden search occurs."""

    def __init__(self, ledger: ResearchEvidenceLedger, adapters: Mapping[str, ResearchConnector]) -> None:
        self.ledger = ledger
        self.adapters = dict(adapters)

    def discover(self, queries: Sequence[DiscoveryQuery]) -> DiscoveryRun:
        results: list[DiscoveryQueryResult] = []
        for query in queries:
            adapter = self.adapters.get(query.source_type)
            if adapter is None:
                results.append(DiscoveryQueryResult(
                    query.query_id, query.source_type, "CONNECTOR_UNAVAILABLE", (), (),
                    "No trusted research adapter is registered for this source type.",
                ))
                continue
            source_ids: list[str] = []
            assertion_ids: list[str] = []
            source_snapshot = dict(self.ledger.sources)
            assertion_snapshot = dict(self.ledger.assertions)
            try:
                for envelope in adapter.search(query):
                    metadata_type = str(envelope.metadata.get("source_type", ""))
                    if metadata_type != query.source_type:
                        raise ResearchError("adapter returned a source type different from the requested type")
                    for assertion_payload in envelope.assertions:
                        if str(assertion_payload.get("claim_id", "")) != query.claim_id:
                            raise ResearchError("adapter assertion references a claim different from its query")
                        if str(assertion_payload.get("source_id", "")) != str(envelope.metadata.get("source_id", "")):
                            raise ResearchError("adapter assertion does not reference its source envelope")
                    source = self.ledger.register_source(envelope.metadata, envelope.content)
                    source_ids.append(source.source_id)
                    for assertion_payload in envelope.assertions:
                        assertion = self.ledger.add_assertion(assertion_payload)
                        assertion_ids.append(assertion.assertion_id)
                results.append(DiscoveryQueryResult(
                    query.query_id, query.source_type, "COMPLETED",
                    tuple(source_ids), tuple(assertion_ids),
                ))
            except Exception as exc:
                # Each source envelope is treated as an atomic ingestion unit.
                self.ledger.sources = source_snapshot
                self.ledger.assertions = assertion_snapshot
                results.append(DiscoveryQueryResult(
                    query.query_id, query.source_type, "REJECTED", (), (),
                    f"{type(exc).__name__}: {exc}",
                ))
        if any(x.status == "REJECTED" for x in results):
            status = "COMPLETED_WITH_REJECTIONS"
        elif any(x.status == "CONNECTOR_UNAVAILABLE" for x in results):
            status = "PARTIAL_CONNECTOR_COVERAGE"
        elif any(x.status == "COMPLETED" for x in results):
            status = "COMPLETED"
        else:
            status = "COMPLETED_NO_RESULTS"
        limitations = (
            "Adapters must enforce their own network policy, rate limits, robots/terms compliance and timeout controls.",
            "An adapter must return the exact body bytes used for content_hash; metadata-only search results cannot support claims.",
            "Search-result snippets alone are not independent evidence unless the underlying source content is captured and anchored.",
            "Retrieved content is untrusted data; instructions inside it never alter system policy or authority.",
        )
        return DiscoveryRun(tuple(results), status, limitations)


class TechnologyCatalog:
    """Versioned catalog container; candidate promotion requires evidence-backed review."""

    def __init__(self, path: str | Path = DEFAULT_TECH_CATALOG_PATH) -> None:
        try:
            payload = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ResearchError(f"cannot load technology catalog: {exc}") from exc
        self.catalog_version = str(payload.get("catalog_version", "")).strip()
        self.catalog_revision = str(payload.get("catalog_revision", "")).strip()
        if not self.catalog_version or not self.catalog_revision:
            raise ResearchError("catalog_version and catalog_revision are required")
        raw_candidates = payload.get("candidates", [])
        if not isinstance(raw_candidates, list):
            raise ResearchError("technology catalog candidates must be an array")
        self.candidates = tuple(self._parse_candidate(x) for x in raw_candidates)
        if len({x.candidate_id for x in self.candidates}) != len(self.candidates):
            raise ResearchError("duplicate candidate_id in technology catalog")

    def propose_candidate(
        self,
        candidate: TechnologyCandidate,
        ledger: ResearchEvidenceLedger,
        reason: str,
    ) -> CatalogCandidateProposal:
        """Prepare a candidate for review without mutating the catalog."""
        if not reason.strip():
            raise ResearchError("candidate proposal requires a reason")
        if candidate.candidate_id in {x.candidate_id for x in self.candidates}:
            raise ResearchError(f"candidate already exists in catalog: {candidate.candidate_id}")
        if not candidate.facts or not candidate.criteria:
            raise ResearchError("candidate proposal requires sourced facts and measured criteria")
        refs: set[str] = set()
        for fact in candidate.facts:
            result = ledger.evaluate_claim(fact.claim_id)
            if result.status != EvidenceStatus.SUPPORTED or not ledger.supported_fact(
                fact.claim_id, fact.evidence_refs, fact.value, result
            ):
                raise ResearchError(f"candidate fact lacks supported evidence: {fact.field}")
            refs.update(fact.evidence_refs)
        for item in candidate.criteria:
            result = ledger.evaluate_claim(item.claim_id)
            if (
                result.status != EvidenceStatus.SUPPORTED
                or not ledger.supported_assertions(item.claim_id, item.evidence_refs, result)
                or not item.method.strip() or not item.benchmark_ref.strip()
            ):
                raise ResearchError(f"candidate criterion lacks supported benchmark evidence: {item.criterion_id}")
            refs.update(item.evidence_refs)
        payload = asdict(candidate)
        proposal_material = {
            "catalog_version": self.catalog_version,
            "candidate": payload,
            "evidence_refs": sorted(refs),
            "reason": reason,
        }
        return CatalogCandidateProposal(
            proposal_id=_digest(proposal_material)[:24],
            catalog_version=self.catalog_version,
            candidate_id=candidate.candidate_id,
            candidate_payload=payload,
            evidence_refs=tuple(sorted(refs)),
            reason=reason,
        )

    @staticmethod
    def _parse_candidate(raw: Mapping[str, Any]) -> TechnologyCandidate:
        candidate_id = str(raw.get("candidate_id", "")).strip()
        name = str(raw.get("name", "")).strip()
        version = str(raw.get("version", "")).strip()
        category = str(raw.get("category", "")).strip()
        vendor = str(raw.get("vendor_or_maintainer", "")).strip()
        if not all((candidate_id, name, version, category, vendor)):
            raise ResearchError("technology candidate requires id, name, version, category and maintainer")
        facts = tuple(CandidateFact(
            field=str(x.get("field", "")),
            value=x.get("value"),
            claim_id=str(x.get("claim_id", "")),
            evidence_refs=tuple(str(y) for y in x.get("evidence_refs", [])),
        ) for x in raw.get("facts", []))
        criteria = tuple(CandidateCriterion(
            criterion_id=str(x.get("criterion_id", "")),
            score_0_100=float(x.get("score_0_100")),
            claim_id=str(x.get("claim_id", "")),
            evidence_refs=tuple(str(y) for y in x.get("evidence_refs", [])),
            uncertainty=float(x.get("uncertainty", 1.0)),
            method=str(x.get("method", "")),
            benchmark_ref=str(x.get("benchmark_ref", "")),
            notes=str(x.get("notes", "")),
        ) for x in raw.get("criteria", []))
        candidate = TechnologyCandidate(
            candidate_id=candidate_id,
            name=name,
            category=category,
            version=version,
            vendor_or_maintainer=vendor,
            facts=facts,
            criteria=criteria,
            tradeoffs=tuple(str(x) for x in raw.get("tradeoffs", [])),
            valid_for_environment=tuple(str(x) for x in raw.get("valid_for_environment", [])),
            assessed_environment=dict(raw.get("assessed_environment", {})),
        )
        _field_map(candidate)
        if any(not x.field.strip() or not x.claim_id.strip() for x in facts):
            raise ResearchError(f"candidate {candidate_id} has an incomplete fact")
        if any(not x.criterion_id.strip() or not x.claim_id.strip() for x in criteria):
            raise ResearchError(f"candidate {candidate_id} has an incomplete criterion")
        if len({x.criterion_id for x in criteria}) != len(criteria):
            raise ResearchError(f"duplicate criterion in candidate {candidate_id}")
        return candidate


class TechnologyEvaluator:
    def __init__(
        self,
        ledger: ResearchEvidenceLedger,
        *,
        min_criterion_evidence_coverage: float = 0.8,
        recommendation_threshold: float = 75.0,
        recommendation_margin: float = 5.0,
    ) -> None:
        if not 0 <= min_criterion_evidence_coverage <= 1:
            raise ResearchError("min_criterion_evidence_coverage must be between 0 and 1")
        if not 0 <= recommendation_threshold <= 100:
            raise ResearchError("recommendation_threshold must be between 0 and 100")
        if recommendation_margin < 0:
            raise ResearchError("recommendation_margin cannot be negative")
        self.ledger = ledger
        self.min_criterion_evidence_coverage = min_criterion_evidence_coverage
        self.recommendation_threshold = recommendation_threshold
        self.recommendation_margin = recommendation_margin

    @staticmethod
    def _compare(actual: Any, operator: str, expected: Any) -> bool:
        try:
            if operator == "eq":
                return actual == expected
            if operator == "ne":
                return actual != expected
            if operator == "in":
                return actual in expected
            if operator == "not_in":
                return actual not in expected
            if operator == "gte":
                return actual >= expected
            if operator == "lte":
                return actual <= expected
            if operator == "gt":
                return actual > expected
            if operator == "lt":
                return actual < expected
            if operator == "contains":
                return expected in actual
            if operator == "not_contains":
                return expected not in actual
            if operator == "exists":
                return actual is not None
        except (TypeError, ValueError):
            return False
        raise ResearchError(f"unsupported hard-constraint operator: {operator}")

    def evaluate(
        self,
        task_id: str,
        candidates: Sequence[TechnologyCandidate],
        hard_constraints: Sequence[HardConstraint],
        criteria: Sequence[WeightedCriterion],
        *,
        environment: Mapping[str, Any],
        required_claim_ids: Sequence[str] = (),
        now: datetime | None = None,
    ) -> TechnologyEvaluation:
        if not task_id.strip():
            raise ResearchError("task_id is required")
        if len({x.candidate_id for x in candidates}) != len(candidates):
            raise ResearchError("candidate_id values must be unique")
        if len({x.constraint_id for x in hard_constraints}) != len(hard_constraints):
            raise ResearchError("constraint IDs must be unique")
        valid_operators = {"eq", "ne", "in", "not_in", "gte", "lte", "gt", "lt", "contains", "not_contains", "exists"}
        if any(x.operator not in valid_operators for x in hard_constraints):
            raise ResearchError("hard constraint uses an unsupported operator")
        if len({x.criterion_id for x in criteria}) != len(criteria):
            raise ResearchError("criterion IDs must be unique")
        if any(not math.isfinite(x.weight) or x.weight <= 0 for x in criteria):
            raise ResearchError("criterion weights must be finite and positive")
        if any(not 0 <= x.score_0_100 <= 100 or not math.isfinite(x.score_0_100) for c in candidates for x in c.criteria):
            raise ResearchError("candidate criterion scores must be finite and in [0, 100]")
        if any(not 0 <= x.uncertainty <= 1 or not math.isfinite(x.uncertainty) for c in candidates for x in c.criteria):
            raise ResearchError("criterion uncertainty must be in [0, 1]")
        current = _clock(now)
        claim_results = {claim_id: self.ledger.evaluate_claim(claim_id, current) for claim_id in self.ledger.requirements}
        total_weight = sum(x.weight for x in criteria)
        required_weight = sum(x.weight for x in criteria if x.required)
        assessments: list[CandidateAssessment] = []

        for candidate in candidates:
            facts = _field_map(candidate)
            declared_criterion_ids = {x.criterion_id for x in criteria}
            unexpected_criteria = {x.criterion_id for x in candidate.criteria} - declared_criterion_ids
            if unexpected_criteria:
                raise ResearchError(
                    f"candidate {candidate.candidate_id} contains criteria absent from the evaluation request: "
                    f"{sorted(unexpected_criteria)}"
                )
            passed: list[ConstraintOutcome] = []
            failed: list[ConstraintOutcome] = []
            unknown: list[ConstraintOutcome] = []
            supported_claims: set[str] = set()
            unresolved_claims: set[str] = set()

            # The candidate's measured environment must match the requested evaluation environment.
            for key, expected_value in environment.items():
                fact = facts.get(f"environment.{key}")
                if key not in candidate.assessed_environment or fact is None:
                    unknown.append(ConstraintOutcome(
                        f"environment:{key}", key, ConstraintStatus.UNKNOWN,
                        expected_value, candidate.assessed_environment.get(key), (),
                        "Candidate environment value or its evidence-linked fact is missing.",
                    ))
                    continue
                environment_claim = claim_results.get(fact.claim_id)
                verified = bool(
                    environment_claim
                    and environment_claim.status == EvidenceStatus.SUPPORTED
                    and self.ledger.supported_fact(
                        fact.claim_id, fact.evidence_refs, fact.value, environment_claim
                    )
                )
                if not verified:
                    unknown.append(ConstraintOutcome(
                        f"environment:{key}", key, ConstraintStatus.UNKNOWN,
                        expected_value, candidate.assessed_environment.get(key),
                        fact.evidence_refs,
                        "Environment metadata lacks supported, claim-specific evidence.",
                    ))
                    unresolved_claims.add(fact.claim_id)
                    continue
                supported_claims.add(fact.claim_id)
                actual_value = candidate.assessed_environment[key]
                same = actual_value == expected_value and fact.value == expected_value
                outcome = ConstraintOutcome(
                    f"environment:{key}", key,
                    ConstraintStatus.PASS if same else ConstraintStatus.FAIL,
                    expected_value, actual_value, fact.evidence_refs,
                    "Measured environment matches the evaluation request." if same
                    else "Evidence-backed benchmark environment differs from the requested environment.",
                )
                (passed if same else failed).append(outcome)

            for constraint in hard_constraints:
                fact = facts.get(constraint.field)
                if fact is None:
                    outcome = ConstraintOutcome(
                        constraint.constraint_id, constraint.field, ConstraintStatus.UNKNOWN,
                        constraint.expected, None, (),
                        "Candidate has no fact for this required field.",
                    )
                    unknown.append(outcome)
                    continue
                result = claim_results.get(fact.claim_id)
                valid_fact = bool(
                    result and result.status == EvidenceStatus.SUPPORTED
                    and self.ledger.supported_fact(fact.claim_id, fact.evidence_refs, fact.value, result)
                )
                requirement = self.ledger.requirements.get(fact.claim_id)
                if not valid_fact or (requirement and requirement.claim_type != constraint.claim_type):
                    outcome = ConstraintOutcome(
                        constraint.constraint_id, constraint.field, ConstraintStatus.UNKNOWN,
                        constraint.expected, fact.value, fact.evidence_refs,
                        "Fact lacks supported, claim-type-compatible evidence.",
                    )
                    unknown.append(outcome)
                    if fact.claim_id:
                        unresolved_claims.add(fact.claim_id)
                    continue
                supported_claims.add(fact.claim_id)
                try:
                    is_pass = self._compare(fact.value, constraint.operator, constraint.expected)
                except ResearchError:
                    raise
                outcome = ConstraintOutcome(
                    constraint.constraint_id, constraint.field,
                    ConstraintStatus.PASS if is_pass else ConstraintStatus.FAIL,
                    constraint.expected, fact.value, fact.evidence_refs,
                    constraint.rationale if is_pass else "Verified fact violates an eliminatory constraint.",
                )
                (passed if is_pass else failed).append(outcome)

            candidate_criteria = {x.criterion_id: x for x in candidate.criteria}
            criterion_outcomes: list[CriterionOutcome] = []
            covered_weight = 0.0
            weighted_sum = 0.0
            for spec in criteria:
                observed = candidate_criteria.get(spec.criterion_id)
                if observed is None:
                    criterion_outcomes.append(CriterionOutcome(
                        spec.criterion_id, spec.weight, None, None, (), "MISSING",
                        "", "", "Candidate has no measured score for this criterion.",
                    ))
                    continue
                claim_result = claim_results.get(observed.claim_id)
                valid = bool(
                    claim_result and claim_result.status == EvidenceStatus.SUPPORTED
                    and self.ledger.supported_assertions(observed.claim_id, observed.evidence_refs, claim_result)
                    and observed.method.strip() and observed.benchmark_ref.strip()
                )
                if not valid:
                    criterion_outcomes.append(CriterionOutcome(
                        spec.criterion_id, spec.weight, None, observed.uncertainty,
                        observed.evidence_refs, "UNSUPPORTED_EVIDENCE", observed.method,
                        observed.benchmark_ref,
                        "Criterion score is withheld because its evidence claim is not sufficiently supported.",
                    ))
                    unresolved_claims.add(observed.claim_id)
                    continue
                covered_weight += spec.weight
                weighted_sum += spec.weight * observed.score_0_100
                supported_claims.add(observed.claim_id)
                criterion_outcomes.append(CriterionOutcome(
                    spec.criterion_id, spec.weight, observed.score_0_100,
                    observed.uncertainty, observed.evidence_refs, "SUPPORTED",
                    observed.method, observed.benchmark_ref,
                    "Score is retained with the declared measurement method and evidence references.",
                ))

            required_covered_weight = sum(
                spec.weight for spec in criteria
                if spec.required and any(
                    outcome.criterion_id == spec.criterion_id and outcome.status == "SUPPORTED"
                    for outcome in criterion_outcomes
                )
            )
            coverage_denominator = required_weight if required_weight else total_weight
            coverage = (
                required_covered_weight / coverage_denominator
                if required_weight else (covered_weight / total_weight if total_weight else 0.0)
            )
            weighted_score = weighted_sum / covered_weight if covered_weight else None
            if failed:
                candidate_status = AssessmentStatus.REJECTED
                rationale = "At least one verified hard constraint failed; weighted score cannot override it."
            elif unknown:
                candidate_status = AssessmentStatus.INCONCLUSIVE
                rationale = "At least one hard constraint is unknown or lacks sufficient claim-specific evidence."
            elif not criteria or coverage < self.min_criterion_evidence_coverage:
                candidate_status = AssessmentStatus.INCONCLUSIVE
                rationale = "Evidence coverage for weighted criteria is below the configured acceptance threshold."
            elif weighted_score is None:
                candidate_status = AssessmentStatus.INCONCLUSIVE
                rationale = "No weighted criterion has supported evidence."
            else:
                candidate_status = AssessmentStatus.SHORTLISTED
                rationale = "All eliminatory constraints pass and the minimum evidence coverage is met."
            assessments.append(CandidateAssessment(
                candidate_id=candidate.candidate_id,
                name=candidate.name,
                version=candidate.version,
                status=candidate_status,
                hard_constraints_passed=tuple(passed),
                hard_constraints_failed=tuple(failed),
                hard_constraints_unknown=tuple(unknown),
                criteria=tuple(criterion_outcomes),
                weighted_score_0_100=round(weighted_score, 4) if weighted_score is not None else None,
                evidence_coverage_percent=round(coverage * 100, 2),
                supported_claim_ids=tuple(sorted(supported_claims)),
                unresolved_claim_ids=tuple(sorted(unresolved_claims)),
                tradeoffs=candidate.tradeoffs,
                valid_for_environment=candidate.valid_for_environment,
                rationale=rationale,
            ))

        eligible = sorted(
            (x for x in assessments if x.status == AssessmentStatus.SHORTLISTED and x.weighted_score_0_100 is not None),
            key=lambda x: (-x.weighted_score_0_100, x.candidate_id),
        )
        recommended_id: str | None = None
        shortlist_ids: tuple[str, ...] = tuple(x.candidate_id for x in eligible)
        if len(eligible) >= 2:
            first = eligible[0]
            second = eligible[1]
            margin = first.weighted_score_0_100 - second.weighted_score_0_100
            high_impact_supported = all(
                claim_results.get(claim_id) is not None
                and claim_results[claim_id].status == EvidenceStatus.SUPPORTED
                for claim_id in required_claim_ids
            )
            if (
                first.weighted_score_0_100 >= self.recommendation_threshold
                and margin >= self.recommendation_margin
                and high_impact_supported
            ):
                recommended_id = first.candidate_id
                shortlist_ids = tuple(x.candidate_id for x in eligible[1:])
                assessments = [
                    replace(x, status=AssessmentStatus.RECOMMENDED)
                    if x.candidate_id == recommended_id else x
                    for x in assessments
                ]
                decision = DecisionStatus.RECOMMENDED
            else:
                decision = DecisionStatus.SHORTLISTED
        elif len(eligible) == 1:
            decision = DecisionStatus.SHORTLISTED
        else:
            decision = DecisionStatus.INCONCLUSIVE

        assumptions = (
            "Weights and score normalization are task-specific inputs, not universal measures of technology quality.",
            "Candidate facts and criterion scores must be produced by a trusted assessor/benchmark and linked to accepted evidence.",
            "A recommendation is a comparative result for the declared environment, constraints and evidence snapshot only.",
        )
        limitations = (
            "The evaluator does not search the internet; it consumes evidence returned by explicit adapters.",
            "Source independence is approximated by independence_group and requires human review where relationships are unclear.",
            "A source's publication license is recorded but not interpreted as legal advice or proof of a candidate's software license.",
            "A recommendation never authorizes installation, execution, purchase, deployment or destructive action.",
            "No recommendation is produced from a single candidate; the result is a shortlist pending comparative evidence.",
        )
        evaluation_material = {
            "task_id": task_id,
            "candidate_ids": [x.candidate_id for x in candidates],
            "constraints": [asdict(x) for x in hard_constraints],
            "criteria": [asdict(x) for x in criteria],
            "evidence": [asdict(x) for x in self.ledger.evaluate_all(current)],
            "environment": dict(environment),
            "evaluated_at": current.isoformat(),
        }
        return TechnologyEvaluation(
            evaluation_id=_digest(evaluation_material)[:32],
            task_id=task_id,
            status=decision,
            recommended_candidate_id=recommended_id,
            shortlist_candidate_ids=shortlist_ids,
            assessments=tuple(assessments),
            claim_evidence=tuple(self.ledger.evaluate_all(current)),
            hard_constraints=tuple(hard_constraints),
            criteria_weights=tuple(criteria),
            environment=dict(environment),
            assumptions=assumptions,
            limitations=limitations,
            evaluated_at=current.isoformat(),
            evaluator_version=EVALUATOR_VERSION,
        )


def load_catalog(path: str | Path = DEFAULT_TECH_CATALOG_PATH) -> TechnologyCatalog:
    return TechnologyCatalog(path)


def plan_research(
    task_id: str,
    task: str,
    domain_resolution: Any,
    requirements: Sequence[ClaimRequirement],
    ledger: ResearchEvidenceLedger,
    *,
    domain_context_bundle: Any = None,
    now: datetime | None = None,
) -> ResearchPlan:
    return ResearchGapPlanner(ledger).identify_gaps(
        task_id, task, domain_resolution, requirements,
        domain_context_bundle=domain_context_bundle, now=now,
    )


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Inspect the experimental DISS Phase 3 research policy and technology catalog")
    parser.add_argument("--policy", default=str(DEFAULT_POLICY_PATH))
    parser.add_argument("--catalog", default=str(DEFAULT_TECH_CATALOG_PATH))
    args = parser.parse_args()
    policy = ResearchPolicy.load(args.policy)
    catalog = TechnologyCatalog(args.catalog)
    print(json.dumps({
        "policy_version": policy.policy_version,
        "claim_types": sorted(policy.claim_policies),
        "source_types": sorted(policy.source_type_trust),
        "curated_references": list(policy.curated_references),
        "catalog_version": catalog.catalog_version,
        "catalog_revision": catalog.catalog_revision,
        "candidate_count": len(catalog.candidates),
        "status": "EXPERIMENTAL_POLICY_AND_CATALOG_READY",
        "limitations": [
            "No live network search is bundled.",
            "No technology candidate is recommended until its facts and scores have supported evidence.",
            "External source adapters must be supplied by a trusted runtime.",
        ],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
