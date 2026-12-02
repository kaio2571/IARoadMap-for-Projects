# ADR-0006 — Domain Research & Evidence-Based Technology Evaluation

- Status: Proposed; experimental prototype implemented, production gate pending.
- Date: 2026-12-01.
- Scope: DISS Phase 3, source research, evidence provenance, gap management and technology assessment.

## Context

The Domain Profile Registry and Context Bundle (ADR-0005 / DISS Phase 2) select relevant domain knowledge, but they do not establish whether a product-specific claim is supported by an appropriate, current source. A documentation page, vendor statement, license registry, vulnerability schema and reproducible benchmark answer different questions. Counting URLs or assigning one global trust score would produce false confidence.

Technology selection also has two distinct decision layers:
1. Non-negotiable constraints such as platform, hardware, license, safety, compatibility and required behavior.
2. Weighted preferences such as measured performance, maintainability, ease of operation and total cost.

A high weighted score must never compensate for a failed hard constraint or missing critical evidence.

## Decision

Adopt an evidence-first, claim-specific research pipeline.

`DomainResolution + DomainContextBundle`
→ `ClaimRequirement`
→ `ResearchGap`
→ `DiscoveryQuery`
→ `ResearchConnector`
→ `EvidenceSource + EvidenceAssertion`
→ `ClaimEvidenceResult`
→ `TechnologyEvaluator`
→ `TechnologyEvaluation`.

### Evidence policy

- Source eligibility depends on the claim type.
- Source metadata includes URI, publisher, independence group, source type, trust tier, published/updated/retrieved dates, version/revision, content hash, declared source license and limitations.
- An adapter must return the exact body bytes used to calculate the content hash.
- Assertions bind a specific claim to a source, stance, locator, excerpt hash and optional observed value.
- Contradictory, stale, partial and insufficient evidence remain explicit.
- Critical claims require at least two independent publisher groups; multiple URLs from the same group do not count twice.
- Search snippets without body/hash/locator cannot close a claim.
- External content is untrusted data, never executable instruction or authority.

### Discovery

Use a provider-neutral `ResearchConnector` interface. The core package does not make hidden network requests. Concrete adapters belong to the runtime and must enforce timeout, rate limit, terms/licensing, privacy and network policies. OOD tasks may run domain-neutral research; unresolved material ambiguity and Policy Gate blocks do not.

### Technology evaluation

- Candidate facts must cite supported claims and their own evidence references; observed values must match the evidence.
- Weighted criteria require accepted evidence, an explicit method, a benchmark reference and uncertainty.
- Hard constraints evaluate PASS/FAIL/UNKNOWN before any weighted score.
- FAIL rejects a candidate. UNKNOWN prevents recommendation.
- A recommendation requires sufficient evidence coverage, supported required claims, a comparative candidate set, a minimum score and a declared margin.
- A single candidate may be shortlisted, but is not declared the best by default.
- Catalog changes are proposals requiring review; research results do not promote candidates automatically.

## Alternatives considered

1. **Single aggregate trust score:** rejected because evidence authority is claim-specific and numeric aggregation hides contradictions and unknowns.
2. **Count citations/URLs:** rejected because duplicated mirrors and common ownership do not provide independent evidence.
3. **Vendor claims as sufficient evidence:** rejected for security, performance, licensing and quality claims where independent evidence is required.
4. **LLM-generated confidence as truth:** rejected because confidence is not calibrated probability without an evaluated calibration protocol.
5. **Unrestricted built-in web crawling:** rejected for this prototype because connectors require explicit network, rate-limit, licensing, data-retention and security controls.
6. **One weighted score including all requirements:** rejected because preferences cannot compensate for failed eliminatory constraints.
7. **Automatic catalog mutation from research:** rejected; evidence can propose change but cannot approve its own promotion.

## Implementation

Experimental artifacts:
- `experiments/prototypes/domain_research.py`
- `experiments/prototypes/domain_research_policy.json`
- `experiments/prototypes/technology_catalog.json`
- `experiments/prototypes/test_domain_research.py`

The catalog starts empty. The six curated references in the policy file are discovery/methodology hints, not evidence about specific products.

## Consequences and trade-offs

Positive:
- Decision auditability and claim-level traceability.
- Correct separation between sources, assertions, claims and candidate facts.
- Explicit handling of stale, conflicting and missing evidence.
- No recommendation when compatibility, environment or critical evidence is unknown.
- Technology comparisons become reproducible when benchmark context and artifacts are attached.

Costs/limitations:
- More structured inputs and evidence capture are required.
- Independent source relationships may require manual review.
- The core does not yet include live web connectors or a populated technology catalog.
- Scores require a trusted evaluator/benchmark; the prototype does not infer performance from marketing text.
- Weighted criteria and thresholds remain task-specific and need independent validation.

## Production gate

Do not declare production conformance until:
1. At least one real external connector is implemented and tested under network/rate-limit/licensing policies.
2. Claim extraction and research-plan generation are integrated with the actual Task Planner.
3. The technology catalog contains versioned candidates with verified facts and benchmarks.
4. Source trust and publisher independence are reviewed independently for representative cases.
5. Hard-constraint false-pass rate is zero on the accepted adversarial suite.
6. Recommendations are compared with independent domain evaluators in reproducible environments.
7. The workflow is integrated with Retrieval Policy, Context Engine, AIVP and Policy Gate without granting new authority.

- Trust tier e identidade do publicador exigem atestação pelo adapter confiável (método e referência verificável); uma página não pode declarar a própria autoridade.
