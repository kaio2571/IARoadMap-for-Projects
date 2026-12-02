# ADR-0005 — Domain Intelligence & Specialization System

- Status: Proposed; validation and prototype required before production adoption.
- Date: 2026-12-01.
- Scope: domain inference, specialized context, domain research and interdisciplinary planning.

## Context

The current architecture classifies task type, complexity, risk and resource requirements, and retrieves context using task-oriented policies. It does not yet define a first-class contract for inferring the knowledge domain and subdomains implied by a user's request, selecting the relevant domain practices, or coordinating domain-specific requirements.

A single request may cross several disciplines. A keyword-only classifier may confuse the tool or technology mentioned with the actual domain. A closed taxonomy may misroute emerging or uncommon topics. A model-generated confidence value is not calibrated evidence.

Research reviewed:
- Select-then-Route (EMNLP 2025) describes taxonomy-guided narrowing followed by adaptive model routing.
- Guarded Query Routing (online publication 2026-08-25) studies multilabel routing and out-of-domain detection, and compares lightweight classifiers with LLM-based routing.
- Google Cloud agent architecture guidance, reviewed 2026-11-13, recommends handling ambiguity/no-match cases, providing suitable context and grounding, and choosing an architecture proportionate to requirements.
- Google Cloud core agent concepts describe model routing as a cost/capability selection problem rather than maximizing model size.

These sources inform design choices but do not prove that any method or threshold will work for our workloads. The project needs its own representative benchmark.

## Decision proposed

Introduce the Domain Intelligence & Specialization System (DISS) as a transversal layer between task-intent classification and specialized context retrieval/planning.

DISS will:
1. distinguish intent, domain, subdomain, adjacent domains, artifact, environment, constraints, risk and required depth;
2. use a hierarchical, multilabel, extensible taxonomy;
3. retain candidate labels, evidence spans, alternatives and uncertainty;
4. support RESOLVED, MULTI_DOMAIN, PROVISIONAL, NEEDS_CLARIFICATION, OUT_OF_TAXONOMY and BLOCKED_POLICY states;
5. load versioned Domain Profiles and build provenance-aware Domain Context Bundles;
6. identify knowledge gaps and research only decisions relevant to the task;
7. assess candidate technologies against hard constraints and weighted criteria, with evidence and trade-offs;
8. preserve requirements from secondary domains in an interdisciplinary TaskGraph;
9. keep permissions and execution authority in existing Policy Gates;
10. use a single executor with specialized context by default; delegate to subagents only when independent work and measurable benefit justify the cost.

## Alternatives considered

### A. One fixed specialist agent per domain
Deferred. It creates a large maintenance surface, duplicates shared knowledge, and can introduce coordination and context synchronization costs. Revisit only after benchmarks show that separate execution identities materially improve quality.

### B. One universal prompt containing every domain's best practices
Rejected as the primary mechanism. It increases context noise, cannot stay current, does not encode provenance or validity, and relies on natural-language instructions instead of explicit contracts.

### C. Keyword-only classification
Rejected as a standalone solution. It confuses incidental tools/brands with domain intent, has poor handling of polysemy and interdisciplinary tasks, and lacks reliable out-of-domain behavior.

### D. LLM-only classification for every prompt
Not selected as the default. It adds latency/cost and does not itself guarantee calibrated confidence or robust OOD rejection. It remains an escalation option for ambiguous cases.

### E. Closed taxonomy with forced nearest label
Rejected. New or rare topics must be representable as OUT_OF_TAXONOMY or PROVISIONAL rather than being silently mislabeled.

## Consequences

Positive:
- Domain-aware context, methods, standards and evaluation criteria become explicit.
- Cross-disciplinary requirements survive planning and execution.
- Technology recommendations can be compared against user constraints and current evidence.
- The taxonomy can grow without changing core task/execution contracts.
- Model/tool routing gains a semantic specialization signal without requiring one agent per domain.

Costs and risks:
- Taxonomy and profiles need curation and versioning.
- Classification can be wrong or overconfident; OOD detection and correction paths are mandatory.
- Domain research can increase latency and token cost; depth must be proportional.
- Technology evaluation requires current evidence and representative benchmarks.
- Specialist profiles can become stale or contain prompt injection; provenance, validity and trust boundaries remain mandatory.

## Acceptance gate

Do not promote DISS to production until:
- typed contracts and profile registry are implemented;
- multilabel hierarchy and OOD behavior are tested;
- confidence is calibrated on held-out examples or treated only as a ranking signal;
- interdisciplinary and user-correction cases pass;
- domain retrieval preserves provenance and security;
- technology assessments expose constraints, evidence, trade-offs and validity;
- the benchmark compares against simple baselines;
- cost/latency overhead is justified by task-level quality gains;
- no permission or completion gate is bypassed.

## References

- https://aclanthology.org/2025.emnlp-industry.28/
- https://journals.sagepub.com/doi/10.3233/FAIA251304
- https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system/
- https://docs.cloud.google.com/architecture/multiagent-ai-system
- https://cloud.google.com/resources/core-concepts-ai-agents
