"""Deterministic experimental baseline for DISS domain resolution.

This is not a production semantic classifier. Scores are ranking signals, not
calibrated probabilities. It does not search, execute tools, or grant authority.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata
from typing import Any, Mapping, Sequence

RESOLVER_VERSION = "0.1.0"
DEFAULT_TAXONOMY_PATH = Path(__file__).with_name("domain_taxonomy.json")


class ResolutionStatus(str, Enum):
    RESOLVED = "RESOLVED"
    MULTI_DOMAIN = "MULTI_DOMAIN"
    PROVISIONAL = "PROVISIONAL"
    NEEDS_CLARIFICATION = "NEEDS_CLARIFICATION"
    OUT_OF_TAXONOMY = "OUT_OF_TAXONOMY"
    BLOCKED_POLICY = "BLOCKED_POLICY"


@dataclass(frozen=True)
class EvidenceSpan:
    source: str
    phrase: str
    matched_text: str
    start: int
    end: int


@dataclass(frozen=True)
class DomainSignal:
    phrase: str
    weight: float = 1.0


@dataclass(frozen=True)
class DomainSpec:
    domain_id: str
    name: str
    parent_domain_id: str | None
    aliases: tuple[str, ...] = ()
    signals: tuple[DomainSignal, ...] = ()


@dataclass(frozen=True)
class DomainCandidate:
    domain_id: str
    name: str
    rank_score: float
    estimated_confidence: float
    evidence_spans: tuple[EvidenceSpan, ...]
    rationale: str


@dataclass(frozen=True)
class DomainCorrectionEvent:
    event_type: str
    previous_primary_domain_id: str | None
    corrected_domain_id: str
    scope: str = "current_task_only"


@dataclass(frozen=True)
class DomainResolution:
    intent: str
    primary_domain_id: str | None
    secondary_domain_ids: tuple[str, ...]
    subdomain_ids: tuple[str, ...]
    status: ResolutionStatus
    candidates: tuple[DomainCandidate, ...]
    missing_information: tuple[str, ...]
    decision_reason: str
    taxonomy_version: str
    resolver_version: str = RESOLVER_VERSION
    confidence_calibrated: bool = False
    high_impact_domain: bool = False
    target_artifacts: tuple[str, ...] = ()
    environment_constraints: tuple[str, ...] = ()
    risk_class: str = "UNASSESSED"
    required_depth: str = "STANDARD"
    time_sensitivity: str = "UNSPECIFIED"
    domain_resolution_id: str = ""
    task_id: str | None = None
    correction_event: DomainCorrectionEvent | None = None

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["status"] = self.status.value
        return payload


class TaxonomyError(ValueError):
    """Invalid or inconsistent domain taxonomy."""


def _normalize_with_offsets(value: str) -> tuple[str, list[int]]:
    chars: list[str] = []
    offsets: list[int] = []
    for index, char in enumerate(value):
        emitted = False
        for item in unicodedata.normalize("NFKD", char.casefold()):
            if unicodedata.category(item) == "Mn":
                continue
            if item.isalnum() or item == "_":
                chars.append(item)
                offsets.append(index)
                emitted = True
            elif chars and chars[-1] != " ":
                chars.append(" ")
                offsets.append(index)
        if not emitted and char.isspace() and chars and chars[-1] != " ":
            chars.append(" ")
            offsets.append(index)
    raw = "".join(chars)
    normalized = raw.strip()
    if not normalized:
        return "", []
    left = len(raw) - len(raw.lstrip())
    right = len(raw.rstrip())
    return normalized, offsets[left:right]


def _phrase_pattern(phrase: str) -> re.Pattern[str]:
    normalized, _ = _normalize_with_offsets(phrase)
    if not normalized:
        raise TaxonomyError("signal phrases must contain letters or digits")
    expression = re.escape(normalized).replace(r"\ ", r"\s+")
    return re.compile(rf"(?<!\w){expression}(?!\w)")


def _load_specs(raw_domains: Sequence[Mapping[str, Any]]) -> tuple[DomainSpec, ...]:
    specs: list[DomainSpec] = []
    seen: set[str] = set()
    for raw in raw_domains:
        domain_id = str(raw.get("domain_id", "")).strip()
        name = str(raw.get("name", "")).strip()
        if not domain_id or not name:
            raise TaxonomyError("each domain requires non-empty domain_id and name")
        if domain_id in seen:
            raise TaxonomyError(f"duplicate domain_id: {domain_id}")
        seen.add(domain_id)
        parent = raw.get("parent_domain_id")
        parent_id = str(parent).strip() if parent is not None else None
        aliases = tuple(str(x).strip() for x in raw.get("aliases", []) if str(x).strip())
        signals: list[DomainSignal] = []
        for item in raw.get("signals", []):
            phrase = str(item.get("phrase", "")).strip()
            weight = float(item.get("weight", 1.0))
            if not phrase or not math.isfinite(weight) or weight <= 0:
                raise TaxonomyError(f"invalid signal in domain {domain_id}")
            signals.append(DomainSignal(phrase, weight))
        if not signals:
            raise TaxonomyError(f"domain {domain_id} must define at least one signal")
        specs.append(DomainSpec(domain_id, name, parent_id, aliases, tuple(signals)))

    by_id = {item.domain_id: item for item in specs}
    for item in specs:
        if item.parent_domain_id and item.parent_domain_id not in by_id:
            raise TaxonomyError(f"unknown parent {item.parent_domain_id!r} for {item.domain_id!r}")
    for item in specs:
        visited: set[str] = set()
        current: DomainSpec | None = item
        while current and current.parent_domain_id:
            if current.domain_id in visited:
                raise TaxonomyError(f"taxonomy cycle involving {current.domain_id}")
            visited.add(current.domain_id)
            current = by_id.get(current.parent_domain_id)
        if current and current.domain_id in visited:
            raise TaxonomyError(f"taxonomy cycle involving {current.domain_id}")
    return tuple(specs)


def load_taxonomy(path: str | Path = DEFAULT_TAXONOMY_PATH) -> tuple[str, tuple[DomainSpec, ...]]:
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TaxonomyError(f"cannot load taxonomy {source}: {exc}") from exc
    version = str(payload.get("version", "")).strip()
    domains = payload.get("domains")
    if not version:
        raise TaxonomyError("taxonomy version is required")
    if not isinstance(domains, list) or not domains:
        raise TaxonomyError("taxonomy must contain a non-empty domains array")
    return version, _load_specs(domains)


INTENT_SIGNALS: dict[str, tuple[str, ...]] = {
    "debug": ("corrija", "corrigir", "conserte", "corrigir erro", "corrigir bug", "depurar", "debug", "bug", "erro", "falha"),
    "implement": ("implemente", "implementar", "crie", "criar", "desenvolva", "desenvolver", "construa", "construir", "adicione", "adicionar", "faca"),
    "research": ("pesquise", "pesquisar", "investigue", "investigar", "levante", "descubra", "descobrir"),
    "compare": ("compare", "comparar", "qual e o melhor", "melhor tecnologia", "alternativas", "versus", "vs"),
    "design": ("projete", "projetar", "desenhe", "desenhar", "planeje", "planejar", "arquitetura"),
    "install_configure": ("instale", "instalar", "configure", "configurar", "compilar", "compilacao", "setup", "instalacao"),
    "explain": ("explique", "explicar", "o que e", "como funciona", "por que", "me ensine", "ensinar"),
    "analyze": ("analise", "analisar", "audite", "auditar", "avalie", "avaliar", "revise", "revisar"),
}

HIGH_IMPACT_DOMAINS = frozenset({
    "health_sciences", "law_compliance", "finance_economics", "industrial_automation"
})


class DomainResolver:
    """Hierarchical, multilabel lexical baseline with guarded context fallback."""

    def __init__(
        self,
        taxonomy_path: str | Path = DEFAULT_TAXONOMY_PATH,
        *,
        min_candidate_score: float = 0.8,
        min_resolve_score: float = 1.8,
        min_secondary_score: float = 1.8,
        ambiguity_margin: float = 0.45,
        context_weight: float = 0.65,
    ) -> None:
        if min_candidate_score < 0 or min_resolve_score <= min_candidate_score:
            raise ValueError("thresholds must satisfy 0 <= candidate < resolve")
        if min_secondary_score <= 0 or ambiguity_margin < 0:
            raise ValueError("secondary threshold must be positive and margin non-negative")
        if not 0 <= context_weight <= 1:
            raise ValueError("context_weight must be between 0 and 1")
        self.taxonomy_version, self.domains = load_taxonomy(taxonomy_path)
        self._by_id = {item.domain_id: item for item in self.domains}
        self.min_candidate_score = min_candidate_score
        self.min_resolve_score = min_resolve_score
        self.min_secondary_score = min_secondary_score
        self.ambiguity_margin = ambiguity_margin
        self.context_weight = context_weight
        self._ancestors = {item.domain_id: self._get_ancestors(item.domain_id) for item in self.domains}
        self._compiled: dict[str, tuple[tuple[DomainSignal, re.Pattern[str]], ...]] = {}
        for spec in self.domains:
            signals: list[DomainSignal] = []
            known: set[str] = set()
            for signal in spec.signals:
                normalized = _normalize_with_offsets(signal.phrase)[0]
                if normalized and normalized not in known:
                    signals.append(signal)
                    known.add(normalized)
            for alias in spec.aliases:
                normalized = _normalize_with_offsets(alias)[0]
                if normalized and normalized not in known:
                    weight = 2.0 if len(normalized.split()) > 1 else 1.2
                    signals.append(DomainSignal(alias, weight))
                    known.add(normalized)
            self._compiled[spec.domain_id] = tuple(
                (signal, _phrase_pattern(signal.phrase)) for signal in signals
            )

    def _get_ancestors(self, domain_id: str) -> frozenset[str]:
        result: set[str] = set()
        current = self._by_id[domain_id]
        while current.parent_domain_id:
            result.add(current.parent_domain_id)
            current = self._by_id[current.parent_domain_id]
        return frozenset(result)

    @staticmethod
    def _find_evidence(
        text: str, source: str, phrase: str, pattern: re.Pattern[str], weight: float
    ) -> list[tuple[EvidenceSpan, float]]:
        normalized, offsets = _normalize_with_offsets(text)
        results: list[tuple[EvidenceSpan, float]] = []
        seen: set[tuple[int, int]] = set()
        for match in pattern.finditer(normalized):
            if not offsets or match.start() >= len(offsets) or match.end() - 1 >= len(offsets):
                continue
            start, end = offsets[match.start()], offsets[match.end() - 1] + 1
            if (start, end) in seen:
                continue
            seen.add((start, end))
            span = EvidenceSpan(source, phrase, text[start:end], start, end)
            tokens = len(normalized[match.start():match.end()].split())
            specificity = 1.0 + min(max(tokens - 1, 0), 5) * 0.10
            results.append((span, weight * specificity))
        return results

    @staticmethod
    def _intent(prompt: str) -> str:
        normalized, _ = _normalize_with_offsets(prompt)
        hits: list[tuple[int, str]] = []
        for intent, phrases in INTENT_SIGNALS.items():
            count = sum(bool(_phrase_pattern(phrase).search(normalized)) for phrase in phrases)
            if count:
                hits.append((count, intent))
        return max(hits, default=(0, "unknown"))[1]

    @staticmethod
    def _request_metadata(prompt: str, intent: str) -> dict[str, Any]:
        normalized, _ = _normalize_with_offsets(prompt)
        artifact_signals = {
            "website": ("site", "pagina web", "website"),
            "application": ("aplicativo", "aplicacao", "app"),
            "database_query": ("consulta sql", "query sql", "consulta postgresql"),
            "3d_model": ("modelo 3d", "modelos 3d", "objeto 3d"),
            "campaign": ("campanha", "campanha publicitaria"),
            "contract": ("contrato", "contrato juridico"),
            "industrial_equipment": ("esteira industrial", "motor industrial", "plc"),
        }
        artifacts = sorted({
            item for item, phrases in artifact_signals.items()
            if any(_phrase_pattern(phrase).search(normalized) for phrase in phrases)
        })
        extensions = sorted(set(re.findall(r"(?<![\w])\.[a-z0-9]{1,8}(?![\w])", normalized)))
        artifacts.extend(f"file_type:{item[1:]}" for item in extensions)

        environment_signals = {
            "cpu": ("cpu",), "ram": ("ram", "memoria ram"),
            "gpu": ("gpu", "placa de video", "placa grafica"),
            "vram": ("vram", "memoria de video"), "linux": ("linux",),
            "windows": ("windows",), "macos": ("macos", "mac os"),
            "local_execution": ("local", "localmente"), "offline": ("offline", "sem internet"),
            "cloud": ("nuvem", "cloud"), "browser": ("navegador", "browser"),
            "docker": ("docker",), "api": ("api", "api rest"),
        }
        constraints = sorted({
            item for item, phrases in environment_signals.items()
            if any(_phrase_pattern(phrase).search(normalized) for phrase in phrases)
        })

        direct = ("brevemente", "resposta curta", "resuma", "resumidamente", "direto ao ponto")
        deep = ("em profundidade", "profundamente", "exaustivamente", "analise completa", "pesquisa aprofundada")
        if any(_phrase_pattern(x).search(normalized) for x in direct):
            depth = "DIRECT"
        elif any(_phrase_pattern(x).search(normalized) for x in deep):
            depth = "DEEP"
        elif intent in {"debug", "implement", "install_configure"}:
            depth = "EXECUTION"
        else:
            depth = "STANDARD"
        current = ("atualizado", "mais recente", "versao atual", "hoje", "agora", "latest", "current version")
        time_sensitivity = "CURRENT" if any(_phrase_pattern(x).search(normalized) for x in current) else "UNSPECIFIED"
        return {
            "target_artifacts": tuple(artifacts),
            "environment_constraints": tuple(constraints),
            "risk_class": "UNASSESSED",
            "required_depth": depth,
            "time_sensitivity": time_sensitivity,
        }

    def resolve(self, prompt: str, conversation_context: str = "", task_id: str | None = None) -> DomainResolution:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string")
        if not isinstance(conversation_context, str):
            raise TypeError("conversation_context must be a string")
        if task_id is not None and (not isinstance(task_id, str) or not task_id.strip()):
            raise ValueError("task_id must be None or a non-empty string")
        resolution_source = "\\0".join((self.taxonomy_version, task_id or "", prompt, conversation_context))
        resolution_id = hashlib.sha256(resolution_source.encode("utf-8")).hexdigest()[:32]

        prompt_scores: dict[str, float] = {}
        prompt_evidence: dict[str, list[EvidenceSpan]] = {}
        context_scores: dict[str, float] = {}
        context_evidence: dict[str, list[EvidenceSpan]] = {}
        for spec in self.domains:
            prompt_score, prompt_spans, context_score, context_spans = 0.0, [], 0.0, []
            for signal, pattern in self._compiled[spec.domain_id]:
                prompt_matches = self._find_evidence(prompt, "prompt", signal.phrase, pattern, signal.weight)
                if prompt_matches:
                    prompt_score += max(item[1] for item in prompt_matches)
                    prompt_spans.extend(item[0] for item in prompt_matches)
                    continue
                if conversation_context:
                    context_matches = self._find_evidence(
                        conversation_context, "conversation_context", signal.phrase, pattern,
                        signal.weight * self.context_weight,
                    )
                    if context_matches:
                        context_score += max(item[1] for item in context_matches)
                        context_spans.extend(item[0] for item in context_matches)
            if prompt_score:
                prompt_scores[spec.domain_id], prompt_evidence[spec.domain_id] = prompt_score, prompt_spans
            if context_score:
                context_scores[spec.domain_id], context_evidence[spec.domain_id] = context_score, context_spans

        # Explicit current-prompt evidence outranks stale or unrelated history.
        if max(prompt_scores.values(), default=0.0) >= self.min_resolve_score:
            scores, evidence = prompt_scores, prompt_evidence
        else:
            scores = dict(prompt_scores)
            evidence = {key: list(value) for key, value in prompt_evidence.items()}
            for domain_id, score in context_scores.items():
                scores[domain_id] = scores.get(domain_id, 0.0) + score
                evidence.setdefault(domain_id, []).extend(context_evidence[domain_id])

        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        candidates = tuple(
            DomainCandidate(
                domain_id=domain_id,
                name=self._by_id[domain_id].name,
                rank_score=round(score, 4),
                estimated_confidence=round(min(0.99, score / (score + 2.0)), 4),
                evidence_spans=tuple(evidence[domain_id]),
                rationale="Matched domain-specific signals; score is heuristic and uncalibrated.",
            )
            for domain_id, score in ranked
        )
        intent = self._intent(prompt)
        metadata = self._request_metadata(prompt, intent)

        if not ranked or ranked[0][1] < self.min_candidate_score:
            return DomainResolution(
                intent, None, (), (), ResolutionStatus.OUT_OF_TAXONOMY, candidates,
                ("domain_evidence",),
                "No known domain has sufficient lexical evidence; expand the taxonomy or ask for context.",
                self.taxonomy_version, domain_resolution_id=resolution_id, task_id=task_id, **metadata,
            )
        top_id, top_score = ranked[0]
        if top_score < self.min_resolve_score:
            return DomainResolution(
                intent, top_id, (), (), ResolutionStatus.PROVISIONAL, candidates,
                ("domain_confirmation",),
                "A weak domain signal exists, but it is below the resolution threshold.",
                self.taxonomy_version,
                high_impact_domain=top_id in HIGH_IMPACT_DOMAINS,
                domain_resolution_id=resolution_id, task_id=task_id, **metadata,
            )

        independent = [
            (domain_id, score) for domain_id, score in ranked[1:]
            if score >= self.min_secondary_score
            and domain_id not in self._ancestors[top_id]
            and top_id not in self._ancestors[domain_id]
        ]
        second_score = ranked[1][1] if len(ranked) > 1 else 0.0
        if independent and self._has_cross_domain_cue(prompt):
            status, secondary, primary, missing = (
                ResolutionStatus.MULTI_DOMAIN,
                tuple(domain_id for domain_id, _ in independent),
                top_id,
                (),
            )
            reason = "Multiple independent domains have strong evidence and the request expresses a cross-domain relation."
        elif second_score >= self.min_secondary_score and top_score - second_score <= self.ambiguity_margin:
            status, secondary, primary, missing = (
                ResolutionStatus.NEEDS_CLARIFICATION,
                tuple(domain_id for domain_id, _ in ranked[1:3]),
                None,
                ("primary_domain_or_relationship",),
            )
            reason = "Two or more domain candidates have similar evidence without a sufficiently clear cross-domain objective."
        else:
            status, secondary, primary, missing = (
                ResolutionStatus.RESOLVED,
                tuple(domain_id for domain_id, _ in independent),
                top_id,
                (),
            )
            reason = "The highest-ranked domain has sufficient evidence and is distinguishable from alternatives."

        subdomains = tuple(
            domain_id for domain_id, _ in ranked if primary and primary in self._ancestors[domain_id]
        )
        high_impact = any(
            item in HIGH_IMPACT_DOMAINS for item in ((primary,) if primary else ()) + secondary
        )
        return DomainResolution(
            intent, primary, secondary, subdomains, status, candidates, missing, reason,
            self.taxonomy_version, high_impact_domain=high_impact,
            domain_resolution_id=resolution_id, task_id=task_id, **metadata,
        )

    @staticmethod
    def _has_cross_domain_cue(prompt: str) -> bool:
        normalized, _ = _normalize_with_offsets(prompt)
        padded = f" {normalized} "
        contrast = (" entre ", " ou ", " versus ", " vs ", " decidir entre ", " escolher entre ", " qual dos ", " nao sei qual ")
        if any(item in padded for item in contrast):
            return False
        integration = (" e ", " com ", " junto ", " integrado", " integracao", " instalar", " localmente", " no meu aplicativo", " no computador", " usando ")
        return any(item in padded for item in integration)

    def correct(self, resolution: DomainResolution, corrected_domain_id: str) -> DomainResolution:
        """Apply an explicit correction to this task only; never mutate the taxonomy."""
        if corrected_domain_id not in self._by_id:
            raise KeyError(f"unknown domain_id: {corrected_domain_id}")
        event = DomainCorrectionEvent(
            "DOMAIN_RESOLUTION_CORRECTED", resolution.primary_domain_id, corrected_domain_id
        )
        candidate = DomainCandidate(
            corrected_domain_id, self._by_id[corrected_domain_id].name, 0.0, 1.0, (),
            "Explicit user correction for the current task; not a calibrated model score.",
        )
        candidates = tuple(x for x in resolution.candidates if x.domain_id != corrected_domain_id)
        existing = tuple(x for x in resolution.secondary_domain_ids if x != corrected_domain_id)
        return DomainResolution(
            intent=resolution.intent,
            primary_domain_id=corrected_domain_id,
            secondary_domain_ids=existing,
            subdomain_ids=(),
            status=ResolutionStatus.RESOLVED,
            candidates=(candidate,) + candidates,
            missing_information=(),
            decision_reason="The user explicitly corrected the domain for this task only.",
            taxonomy_version=resolution.taxonomy_version,
            resolver_version=resolution.resolver_version,
            confidence_calibrated=False,
            high_impact_domain=corrected_domain_id in HIGH_IMPACT_DOMAINS or any(x in HIGH_IMPACT_DOMAINS for x in existing),
            target_artifacts=resolution.target_artifacts,
            environment_constraints=resolution.environment_constraints,
            risk_class=resolution.risk_class,
            required_depth=resolution.required_depth,
            time_sensitivity=resolution.time_sensitivity,
            domain_resolution_id=resolution.domain_resolution_id,
            task_id=resolution.task_id,
            correction_event=event,
        )


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Run the experimental DISS domain resolver")
    parser.add_argument("prompt", help="User request to classify")
    parser.add_argument("--context", default="", help="Optional relevant conversation context")
    args = parser.parse_args()
    result = DomainResolver().resolve(args.prompt, args.context)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
