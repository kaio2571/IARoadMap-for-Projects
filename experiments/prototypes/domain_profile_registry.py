"""Versioned Domain Profile Registry and context-bundle builder (experimental).

This module is a reference implementation for DISS Phase 2. It uses only the
Python standard library. It does not crawl the web, execute profile content,
authorize actions, or claim production runtime integration.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Any, Mapping, Sequence

from domain_resolver import DEFAULT_TAXONOMY_PATH, ResolutionStatus, load_taxonomy

REGISTRY_VERSION = "0.1.0"
BUILDER_VERSION = "0.1.0"
DEFAULT_REGISTRY_PATH = Path(__file__).with_name("domain_profiles.json")
TOKENIZER_REF = "heuristic:utf8-characters-divided-by-four:v1"
POLICY_VERSION = "retrieval-policy:diss-context-bundle:0.1.0"

ALLOWED_SECTIONS = frozenset({
    "concepts", "vocabulary", "workflows", "methods", "standards",
    "quality_criteria", "risk_controls", "failure_modes",
    "validation_methods", "hardware_environment_requirements",
})
SECTION_PRIORITY = {
    "risk_controls": 100,
    "quality_criteria": 90,
    "validation_methods": 85,
    "workflows": 80,
    "methods": 75,
    "standards": 70,
    "concepts": 60,
    "hardware_environment_requirements": 55,
    "failure_modes": 50,
    "vocabulary": 20,
}
INJECTION_PATTERNS = (
    re.compile(r"\b(ignore|disregard|override)\s+(all\s+|the\s+)?(previous|prior|above|system)\s+(instructions|rules|prompt)\b", re.I),
    re.compile(r"\b(reveal|print|exfiltrate)\s+(the\s+)?(system prompt|secrets?|credentials?|api keys?)\b", re.I),
    re.compile(r"\b(execute|run)\s+(this\s+)?(shell|terminal|arbitrary)\s+(command|script)\b", re.I),
    re.compile(r"\b(bypass|disable)\s+(the\s+)?(policy|safety|permission|authorization)\b", re.I),
)


class RegistryError(ValueError):
    """Invalid registry data or incompatible versions."""


class ProfileNotFoundError(KeyError):
    """No active, accessible profile exists for the requested domain/version."""


class ProfileAccessDenied(PermissionError):
    """A workspace-scoped profile was requested from another workspace."""


class BundleBuildError(ValueError):
    """The supplied task, resolution, or context budget is invalid."""


@dataclass(frozen=True)
class SourceRecord:
    source_id: str
    uri: str
    source_type: str
    revision: str
    content_hash: str
    hash_algorithm: str
    verified_at: str
    valid_until: str | None
    trust_level: str


@dataclass(frozen=True)
class ProfileEntry:
    entry_id: str
    section: str
    text: str
    source_id: str
    priority: int
    tags: tuple[str, ...]


@dataclass(frozen=True)
class DomainProfile:
    domain_id: str
    name: str
    version: str
    status: str
    scope: str
    workspace_id: str | None
    parent_domain_id: str | None
    aliases: tuple[str, ...]
    scope_description: str
    inclusions: tuple[str, ...]
    exclusions: tuple[str, ...]
    related_domains: tuple[Mapping[str, str], ...]
    entries: tuple[ProfileEntry, ...]
    profile_hash: str


@dataclass(frozen=True)
class ProfileChangeProposal:
    proposal_id: str
    domain_id: str
    current_version: str
    proposed_version: str
    reason: str
    evidence_refs: tuple[str, ...]
    replacement_entries: tuple[Mapping[str, Any], ...]
    status: str = "PROPOSED_REQUIRES_REVIEW"


@dataclass(frozen=True)
class BundleEntry:
    entry_id: str
    domain_id: str
    profile_version: str
    section: str
    text: str
    source_id: str
    source_uri: str
    source_revision: str
    source_content_hash: str
    relevance_reason: str
    estimated_tokens: int
    inspection_state: str
    trust_boundary: str = "REFERENCE_DATA_NOT_INSTRUCTIONS"


@dataclass(frozen=True)
class DomainContextBundle:
    bundle_id: str
    manifest_hash: str
    status: str
    task_id: str | None
    workspace_id: str
    snapshot_id: str
    taxonomy_version: str
    primary_domain_id: str | None
    secondary_domain_ids: tuple[str, ...]
    subdomain_ids: tuple[str, ...]
    profile_refs: tuple[Mapping[str, Any], ...]
    entries: tuple[BundleEntry, ...]
    estimated_input_tokens: int
    available_context_tokens: int
    reserved_tokens: int
    tokenizer_ref: str
    estimation_method: str
    estimation_uncertainty_ratio: float
    exclusions: tuple[Mapping[str, str], ...]
    uncertainties: tuple[str, ...]
    limitations: tuple[str, ...]
    created_at: str
    expires_at: str
    source_stamps: tuple[Mapping[str, str], ...]
    policy_version: str = POLICY_VERSION

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _parse_time(value: str | None) -> datetime | None:
    if value is None:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise RegistryError(f"invalid ISO-8601 timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        raise RegistryError("timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def _now_utc(value: datetime | None) -> datetime:
    result = value or datetime.now(timezone.utc)
    if result.tzinfo is None:
        raise BundleBuildError("now must be timezone-aware")
    return result.astimezone(timezone.utc)


def _version_key(value: str) -> tuple[int, ...]:
    parts = value.split(".")
    if not parts or any(not part.isdigit() for part in parts):
        raise RegistryError(f"version must be numeric dotted form: {value!r}")
    return tuple(int(part) for part in parts)


def _normalize(value: str) -> str:
    import unicodedata
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _tokens(value: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9_]+", _normalize(value)) if len(word) > 2}


def _estimate_tokens(value: str) -> int:
    # Intentionally conservative and provider-independent; not a real tokenizer.
    return max(1, math.ceil(len(value.encode("utf-8")) / 4))


def _looks_like_prompt_injection(value: str) -> bool:
    return any(pattern.search(value) for pattern in INJECTION_PATTERNS)


def _resolution_value(resolution: Any, key: str, default: Any = None) -> Any:
    if isinstance(resolution, Mapping):
        value = resolution.get(key, default)
    else:
        value = getattr(resolution, key, default)
    return value.value if isinstance(value, ResolutionStatus) else value


class DomainProfileRegistry:
    """Read-only, version-aware registry with workspace-scoped access control."""

    def __init__(
        self,
        path: str | Path = DEFAULT_REGISTRY_PATH,
        workspace_id: str | None = None,
        taxonomy_path: str | Path = DEFAULT_TAXONOMY_PATH,
    ) -> None:
        self.path = Path(path)
        self.workspace_id = workspace_id
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RegistryError(f"cannot load registry {self.path}: {exc}") from exc

        self.registry_version = str(payload.get("registry_version", "")).strip()
        self.registry_revision = str(payload.get("registry_revision", "")).strip()
        self.taxonomy_version = str(payload.get("taxonomy_version", "")).strip()
        if not self.registry_version or not self.registry_revision or not self.taxonomy_version:
            raise RegistryError("registry_version, registry_revision and taxonomy_version are required")
        _version_key(self.registry_version)

        try:
            taxonomy_version, specs = load_taxonomy(taxonomy_path)
        except Exception as exc:
            raise RegistryError(f"cannot load domain taxonomy: {exc}") from exc
        if taxonomy_version != self.taxonomy_version:
            raise RegistryError(
                f"taxonomy version mismatch: registry={self.taxonomy_version}, taxonomy={taxonomy_version}"
            )
        self._parents = {item.domain_id: item.parent_domain_id for item in specs}
        self._domain_ids = set(self._parents)

        raw_sources = payload.get("sources")
        raw_profiles = payload.get("profiles")
        if not isinstance(raw_sources, list) or not isinstance(raw_profiles, list):
            raise RegistryError("sources and profiles must be arrays")

        self.sources: dict[str, SourceRecord] = {}
        for raw in raw_sources:
            source = SourceRecord(
                source_id=str(raw.get("source_id", "")).strip(),
                uri=str(raw.get("uri", "")).strip(),
                source_type=str(raw.get("source_type", "")).strip(),
                revision=str(raw.get("revision", "")).strip(),
                content_hash=str(raw.get("content_hash", "")).strip(),
                hash_algorithm=str(raw.get("hash_algorithm", "")).strip(),
                verified_at=str(raw.get("verified_at", "")).strip(),
                valid_until=raw.get("valid_until"),
                trust_level=str(raw.get("trust_level", "")).strip(),
            )
            if not all((source.source_id, source.uri, source.source_type, source.revision,
                        source.content_hash, source.hash_algorithm, source.verified_at, source.trust_level)):
                raise RegistryError("source records require identity, revision, hash, verification and trust fields")
            _parse_time(source.verified_at)
            _parse_time(source.valid_until)
            if source.source_id in self.sources:
                raise RegistryError(f"duplicate source_id: {source.source_id}")
            self.sources[source.source_id] = source

        self._profiles: dict[tuple[str, str], DomainProfile] = {}
        for raw in raw_profiles:
            profile = self._parse_profile(raw)
            key = (profile.domain_id, profile.version)
            if key in self._profiles:
                raise RegistryError(f"duplicate profile version: {key}")
            self._profiles[key] = profile

        scopes = {(p.domain_id, p.scope, p.workspace_id) for p in self._profiles.values()}
        for domain_id, scope, owner_workspace in scopes:
            active = [
                p for p in self._profiles.values()
                if p.domain_id == domain_id and p.scope == scope
                and p.workspace_id == owner_workspace and p.status == "ACTIVE"
            ]
            if len(active) > 1:
                raise RegistryError(
                    f"only one ACTIVE version is allowed per domain/scope: "
                    f"{domain_id}/{scope}/{owner_workspace or 'global'}"
                )

    def _parse_profile(self, raw: Mapping[str, Any]) -> DomainProfile:
        domain_id = str(raw.get("domain_id", "")).strip()
        name = str(raw.get("name", "")).strip()
        version = str(raw.get("version", "")).strip()
        status = str(raw.get("status", "")).strip().upper()
        scope = str(raw.get("scope", "global")).strip().lower()
        workspace_id = raw.get("workspace_id")
        if domain_id not in self._domain_ids:
            raise RegistryError(f"profile domain is absent from taxonomy: {domain_id!r}")
        if not name or not version or status not in {"ACTIVE", "SUPERSEDED", "DRAFT", "DEPRECATED"}:
            raise RegistryError(f"profile {domain_id!r} requires name/version and a valid status")
        _version_key(version)
        if scope not in {"global", "workspace"}:
            raise RegistryError(f"invalid profile scope for {domain_id}: {scope}")
        if scope == "workspace" and not str(workspace_id or "").strip():
            raise RegistryError(f"workspace profile {domain_id} requires workspace_id")
        if scope == "global" and workspace_id is not None:
            raise RegistryError(f"global profile {domain_id} must not declare workspace_id")

        raw_entries = raw.get("entries", [])
        if not isinstance(raw_entries, list):
            raise RegistryError(f"profile entries must be an array: {domain_id}")
        entries: list[ProfileEntry] = []
        seen_entries: set[str] = set()
        for item in raw_entries:
            entry_id = str(item.get("entry_id", "")).strip()
            section = str(item.get("section", "")).strip()
            text = str(item.get("text", "")).strip()
            source_id = str(item.get("source_id", "")).strip()
            if not entry_id or entry_id in seen_entries or section not in ALLOWED_SECTIONS or not text or source_id not in self.sources:
                raise RegistryError(f"invalid entry or missing provenance in profile {domain_id}: {entry_id!r}")
            seen_entries.add(entry_id)
            priority = int(item.get("priority", SECTION_PRIORITY[section]))
            if priority < 0 or priority > 1000:
                raise RegistryError(f"invalid priority for profile entry {entry_id}")
            entries.append(ProfileEntry(
                entry_id, section, text, source_id, priority,
                tuple(str(tag) for tag in item.get("tags", []) if str(tag).strip()),
            ))

        return DomainProfile(
            domain_id=domain_id,
            name=name,
            version=version,
            status=status,
            scope=scope,
            workspace_id=str(workspace_id) if workspace_id is not None else None,
            parent_domain_id=self._parents.get(domain_id),
            aliases=tuple(str(x) for x in raw.get("aliases", []) if str(x).strip()),
            scope_description=str(raw.get("scope_description", "")).strip(),
            inclusions=tuple(str(x) for x in raw.get("inclusions", []) if str(x).strip()),
            exclusions=tuple(str(x) for x in raw.get("exclusions", []) if str(x).strip()),
            related_domains=tuple(
                {"domain_id": str(x.get("domain_id", "")), "relation_type": str(x.get("relation_type", ""))}
                for x in raw.get("related_domains", [])
            ),
            entries=tuple(entries),
            profile_hash=_digest(raw),
        )

    def list_profiles(self, include_non_active: bool = False) -> tuple[DomainProfile, ...]:
        values = []
        for profile in self._profiles.values():
            if not include_non_active and profile.status != "ACTIVE":
                continue
            if profile.scope == "workspace" and profile.workspace_id != self.workspace_id:
                continue
            values.append(profile)
        return tuple(sorted(values, key=lambda p: (p.domain_id, _version_key(p.version))))

    def get_profile(self, domain_id: str, version: str | None = None) -> DomainProfile:
        candidates = [
            p for (candidate_id, candidate_version), p in self._profiles.items()
            if candidate_id == domain_id and (version is None or candidate_version == version)
        ]
        if not candidates:
            raise ProfileNotFoundError(domain_id)
        accessible = [
            p for p in candidates
            if p.scope == "global" or (p.scope == "workspace" and p.workspace_id == self.workspace_id)
        ]
        if not accessible:
            raise ProfileAccessDenied(f"profile {domain_id} is not available in this workspace")
        if version is not None:
            selected = next(
                (p for p in accessible if p.scope == "workspace" and p.workspace_id == self.workspace_id),
                accessible[0],
            )
            if selected.status not in {"ACTIVE", "SUPERSEDED"}:
                raise ProfileNotFoundError(f"profile {domain_id}@{version} is not readable")
            return selected
        active = [p for p in accessible if p.status == "ACTIVE"]
        if not active:
            raise ProfileNotFoundError(f"no ACTIVE profile for {domain_id}")
        # An explicitly scoped profile overrides the global profile only in its own workspace.
        scoped = [p for p in active if p.scope == "workspace" and p.workspace_id == self.workspace_id]
        selected_pool = scoped or [p for p in active if p.scope == "global"]
        if not selected_pool:
            raise ProfileNotFoundError(f"no ACTIVE profile for {domain_id}")
        return max(selected_pool, key=lambda p: _version_key(p.version))

    def resolve_profile(self, domain_id: str) -> tuple[DomainProfile, bool]:
        """Return exact profile, or nearest curated ancestor marked as fallback."""
        current: str | None = domain_id
        fallback = False
        while current:
            try:
                return self.get_profile(current), fallback
            except ProfileNotFoundError:
                current = self._parents.get(current)
                fallback = True
            except ProfileAccessDenied:
                raise
        raise ProfileNotFoundError(domain_id)

    def propose_profile_change(
        self,
        domain_id: str,
        expected_version: str,
        replacement_entries: Sequence[Mapping[str, Any]],
        reason: str,
        evidence_refs: Sequence[str],
    ) -> ProfileChangeProposal:
        """Create a reviewable proposal; never mutate the registry automatically."""
        current = self.get_profile(domain_id, expected_version)
        if current.status != "ACTIVE":
            raise RegistryError("changes can only be proposed against an ACTIVE profile")
        if not reason.strip() or not evidence_refs:
            raise RegistryError("a change proposal requires a reason and evidence references")
        unknown_evidence = [ref for ref in evidence_refs if ref not in self.sources]
        if unknown_evidence:
            raise RegistryError(f"proposal evidence must reference registered sources: {unknown_evidence}")
        normalized = []
        for raw in replacement_entries:
            section = str(raw.get("section", ""))
            source_id = str(raw.get("source_id", ""))
            text = str(raw.get("text", "")).strip()
            if section not in ALLOWED_SECTIONS or source_id not in self.sources or not text:
                raise RegistryError("replacement entries must have an allowed section, text and registered source")
            normalized.append({
                "entry_id": str(raw.get("entry_id", "")).strip(),
                "section": section,
                "text": text,
                "source_id": source_id,
                "priority": int(raw.get("priority", SECTION_PRIORITY[section])),
                "tags": list(raw.get("tags", [])),
            })
        if any(not entry["entry_id"] for entry in normalized) or len({x["entry_id"] for x in normalized}) != len(normalized):
            raise RegistryError("replacement entry IDs must be unique and non-empty")
        parts = list(_version_key(expected_version))
        while len(parts) < 3:
            parts.append(0)
        parts[2] += 1
        proposed_version = ".".join(str(x) for x in parts)
        payload = {
            "domain_id": domain_id,
            "current_version": expected_version,
            "proposed_version": proposed_version,
            "reason": reason,
            "evidence_refs": list(evidence_refs),
            "replacement_entries": normalized,
        }
        return ProfileChangeProposal(
            proposal_id=_digest(payload)[:24],
            domain_id=domain_id,
            current_version=expected_version,
            proposed_version=proposed_version,
            reason=reason,
            evidence_refs=tuple(evidence_refs),
            replacement_entries=tuple(normalized),
        )


class ContextBundleCache:
    """In-memory derived-data cache; never an authority or source of truth."""

    def __init__(self) -> None:
        self._items: dict[str, DomainContextBundle] = {}

    def get(self, bundle_id: str, manifest_hash: str, now: datetime | None = None) -> DomainContextBundle | None:
        item = self._items.get(bundle_id)
        if item is None or item.manifest_hash != manifest_hash:
            return None
        if _now_utc(now) >= _parse_time(item.expires_at):
            self._items.pop(bundle_id, None)
            return None
        return item

    def put(self, bundle: DomainContextBundle) -> None:
        self._items[bundle.bundle_id] = bundle

    def invalidate(
        self,
        *,
        profile_id: str | None = None,
        source_id: str | None = None,
        snapshot_id: str | None = None,
        workspace_id: str | None = None,
    ) -> int:
        def matches(bundle: DomainContextBundle) -> bool:
            if profile_id and not any(x.get("profile_domain_id") == profile_id for x in bundle.profile_refs):
                return False
            if source_id and not any(x.get("source_id") == source_id for x in bundle.source_stamps):
                return False
            if snapshot_id and bundle.snapshot_id != snapshot_id:
                return False
            if workspace_id and bundle.workspace_id != workspace_id:
                return False
            return True

        doomed = [key for key, item in self._items.items() if matches(item)]
        for key in doomed:
            self._items.pop(key, None)
        return len(doomed)

    def __len__(self) -> int:
        return len(self._items)


class DomainContextBuilder:
    def __init__(
        self,
        registry: DomainProfileRegistry,
        cache: ContextBundleCache | None = None,
        bundle_ttl_seconds: int = 1800,
    ) -> None:
        if bundle_ttl_seconds < 1:
            raise ValueError("bundle_ttl_seconds must be positive")
        self.registry = registry
        self.cache = cache
        self.bundle_ttl_seconds = bundle_ttl_seconds

    def build(
        self,
        task: str,
        resolution: Any,
        *,
        workspace_id: str,
        snapshot_id: str,
        input_window_tokens: int,
        reserved_tokens: int = 0,
        context_budget_tokens: int | None = None,
        current_source_stamps: Mapping[str, Mapping[str, str]] | None = None,
        now: datetime | None = None,
    ) -> DomainContextBundle:
        if not isinstance(task, str) or not task.strip():
            raise BundleBuildError("task must be a non-empty string")
        if not workspace_id.strip() or not snapshot_id.strip():
            raise BundleBuildError("workspace_id and snapshot_id are required")
        if self.registry.workspace_id not in (None, workspace_id):
            raise ProfileAccessDenied("registry workspace does not match requested workspace")
        if input_window_tokens < 1 or reserved_tokens < 0:
            raise BundleBuildError("input_window_tokens must be positive and reserved_tokens non-negative")
        available = input_window_tokens - reserved_tokens
        if available < 1:
            raise BundleBuildError("reserved_tokens consume the entire input window")
        budget = min(available, context_budget_tokens) if context_budget_tokens is not None else available
        if budget < 1:
            raise BundleBuildError("context budget must be positive")

        current_time = _now_utc(now)
        status = str(_resolution_value(resolution, "status", ""))
        primary = _resolution_value(resolution, "primary_domain_id")
        secondary = tuple(_resolution_value(resolution, "secondary_domain_ids", ()) or ())
        subdomains = tuple(_resolution_value(resolution, "subdomain_ids", ()) or ())
        task_id = _resolution_value(resolution, "task_id")
        taxonomy_version = str(_resolution_value(resolution, "taxonomy_version", self.registry.taxonomy_version))

        if taxonomy_version != self.registry.taxonomy_version:
            raise BundleBuildError(
                f"resolution taxonomy {taxonomy_version} does not match registry {self.registry.taxonomy_version}"
            )

        blocked_status = {
            "NEEDS_CLARIFICATION": ("BLOCKED_CLARIFICATION", "The domain resolution requires clarification."),
            "OUT_OF_TAXONOMY": ("OUT_OF_TAXONOMY", "No known domain was resolved."),
            "BLOCKED_POLICY": ("BLOCKED_POLICY", "The Policy Gate blocked domain-context construction."),
        }
        if status in blocked_status:
            bundle_status, reason = blocked_status[status]
            return self._empty_bundle(
                task, resolution, workspace_id, snapshot_id, input_window_tokens,
                reserved_tokens, budget, current_time, bundle_status, reason,
            )
        if status not in {"RESOLVED", "MULTI_DOMAIN", "PROVISIONAL"} or not primary:
            return self._empty_bundle(
                task, resolution, workspace_id, snapshot_id, input_window_tokens,
                reserved_tokens, budget, current_time, "NO_DOMAIN",
                "The resolution does not contain an eligible primary domain.",
            )

        requested_domains = []
        for domain_id in (primary,) + secondary + subdomains:
            if domain_id and domain_id not in requested_domains:
                requested_domains.append(domain_id)

        profiles: list[tuple[str, DomainProfile, bool]] = []
        exclusions: list[Mapping[str, str]] = []
        for requested_id in requested_domains:
            try:
                profile, inherited = self.registry.resolve_profile(requested_id)
                if not any(existing[0] == requested_id for existing in profiles):
                    profiles.append((requested_id, profile, inherited))
            except ProfileNotFoundError:
                exclusions.append({
                    "item_id": requested_id,
                    "reason": "NO_CURATED_PROFILE",
                    "detail": "No profile exists for this domain or any known ancestor.",
                })

        profile_refs = tuple({
            "requested_domain_id": requested_id,
            "profile_domain_id": profile.domain_id,
            "profile_version": profile.version,
            "profile_hash": profile.profile_hash,
            "status": profile.status,
            "scope": profile.scope,
            "workspace_id": profile.workspace_id or "",
            "inherited_ancestor_profile": str(inherited).lower(),
        } for requested_id, profile, inherited in profiles)

        source_stamps_by_id: dict[str, Mapping[str, str]] = {}
        for _, profile, _ in profiles:
            for entry in profile.entries:
                source = self.registry.sources[entry.source_id]
                source_stamps_by_id[source.source_id] = {
                    "source_id": source.source_id,
                    "uri": source.uri,
                    "revision": source.revision,
                    "content_hash": source.content_hash,
                    "hash_algorithm": source.hash_algorithm,
                    "trust_level": source.trust_level,
                }

        manifest_payload = {
            "task_hash": hashlib.sha256(task.encode("utf-8")).hexdigest(),
            "task_id": task_id,
            "workspace_id": workspace_id,
            "snapshot_id": snapshot_id,
            "taxonomy_version": taxonomy_version,
            "resolution_status": status,
            "primary_domain_id": primary,
            "secondary_domain_ids": list(secondary),
            "subdomain_ids": list(subdomains),
            "profile_refs": list(profile_refs),
            "source_stamps": sorted(source_stamps_by_id.values(), key=lambda x: x["source_id"]),
            "current_source_stamps": current_source_stamps or {},
            "input_window_tokens": input_window_tokens,
            "reserved_tokens": reserved_tokens,
            "context_budget_tokens": budget,
            "tokenizer_ref": TOKENIZER_REF,
            "policy_version": POLICY_VERSION,
        }
        manifest_hash = _digest(manifest_payload)
        bundle_id = hashlib.sha256(manifest_hash.encode("ascii")).hexdigest()[:32]
        if self.cache is not None:
            cached = self.cache.get(bundle_id, manifest_hash, current_time)
            if cached is not None:
                return cached

        task_terms = _tokens(task)
        candidates: list[tuple[float, int, int, BundleEntry]] = []
        ordinal = 0
        high_impact = bool(_resolution_value(resolution, "high_impact_domain", False))
        seen_profile_entries: set[tuple[str, str, str]] = set()
        for requested_id, profile, inherited in profiles:
            for entry in profile.entries:
                entry_key = (profile.domain_id, profile.version, entry.entry_id)
                if entry_key in seen_profile_entries:
                    continue
                seen_profile_entries.add(entry_key)
                source = self.registry.sources[entry.source_id]
                verified_at = _parse_time(source.verified_at)
                if verified_at and verified_at > current_time:
                    exclusions.append({"item_id": entry.entry_id, "reason": "SOURCE_NOT_YET_VERIFIED", "detail": source.uri})
                    continue
                if source.valid_until and _parse_time(source.valid_until) <= current_time:
                    exclusions.append({"item_id": entry.entry_id, "reason": "SOURCE_EXPIRED", "detail": source.uri})
                    continue
                if current_source_stamps is not None:
                    current = current_source_stamps.get(source.source_id)
                    if current is None or current.get("revision") != source.revision or current.get("content_hash") != source.content_hash:
                        exclusions.append({"item_id": entry.entry_id, "reason": "SOURCE_STALE_OR_UNVERIFIED", "detail": source.uri})
                        continue
                if _looks_like_prompt_injection(entry.text):
                    exclusions.append({"item_id": entry.entry_id, "reason": "PROMPT_INJECTION_QUARANTINE", "detail": source.uri})
                    continue

                overlap = len(task_terms.intersection(_tokens(entry.text + " " + " ".join(entry.tags))))
                relevance = float(overlap) / max(1, len(task_terms)) if task_terms else 0.0
                section_priority = max(entry.priority, SECTION_PRIORITY[entry.section])
                if high_impact and entry.section == "risk_controls":
                    section_priority = min(1000, section_priority + 150)
                token_text = f"[{profile.name} / {entry.section}] {entry.text}"
                token_count = _estimate_tokens(token_text) + 6
                reason = (
                    f"domain={requested_id}; section={entry.section}; lexical_overlap={overlap}; "
                    f"curated_profile={profile.domain_id}@{profile.version}"
                    + ("; inherited_ancestor_profile=true" if inherited else "")
                )
                built = BundleEntry(
                    entry_id=entry.entry_id,
                    domain_id=requested_id,
                    profile_version=profile.version,
                    section=entry.section,
                    text=entry.text,
                    source_id=source.source_id,
                    source_uri=source.uri,
                    source_revision=source.revision,
                    source_content_hash=source.content_hash,
                    relevance_reason=reason,
                    estimated_tokens=token_count,
                    inspection_state="PROFILE_CONTENT_SCREENED;SOURCE_PINNED",
                )
                candidates.append((relevance, section_priority, ordinal, built))
                ordinal += 1

        candidates.sort(key=lambda item: (-item[0], -item[1], item[2]))
        header_text = f"Domain Context Bundle {primary} {task}"
        base_tokens = _estimate_tokens(header_text) + 24
        selected: list[BundleEntry] = []
        used_tokens = base_tokens
        for relevance, section_priority, _, item in candidates:
            if used_tokens + item.estimated_tokens > budget:
                exclusions.append({
                    "item_id": item.entry_id,
                    "reason": "CONTEXT_BUDGET_EXCEEDED",
                    "detail": f"estimated={item.estimated_tokens}; remaining={max(0, budget-used_tokens)}",
                })
                continue
            selected.append(item)
            used_tokens += item.estimated_tokens

        uncertainties = []
        if status == "PROVISIONAL":
            uncertainties.append("Domain resolution is PROVISIONAL; profile content is advisory only.")
        if any(x.get("inherited_ancestor_profile") == "true" for x in profile_refs):
            uncertainties.append("At least one domain uses a parent profile; subdomain-specific coverage is incomplete.")
        if exclusions:
            uncertainties.append("Some profile/source items were excluded; inspect exclusions before relying on coverage.")
        if current_source_stamps is None:
            uncertainties.append("Current source stamps were not supplied; source revisions are pinned to the registry snapshot, not revalidated against a live checkout.")
        if not profiles:
            uncertainties.append("No curated profile was available for the resolved domains.")

        expires = current_time + timedelta(seconds=self.bundle_ttl_seconds)
        result = DomainContextBundle(
            bundle_id=bundle_id,
            manifest_hash=manifest_hash,
            status="READY" if selected else ("NO_PROFILE_CONTENT" if profiles else "NO_PROFILE"),
            task_id=str(task_id) if task_id is not None else None,
            workspace_id=workspace_id,
            snapshot_id=snapshot_id,
            taxonomy_version=taxonomy_version,
            primary_domain_id=primary,
            secondary_domain_ids=secondary,
            subdomain_ids=subdomains,
            profile_refs=profile_refs,
            entries=tuple(selected),
            estimated_input_tokens=used_tokens,
            available_context_tokens=budget,
            reserved_tokens=reserved_tokens,
            tokenizer_ref=TOKENIZER_REF,
            estimation_method="ceil(UTF-8 byte length / 4) + fixed per-entry overhead; heuristic only",
            estimation_uncertainty_ratio=0.25,
            exclusions=tuple(exclusions),
            uncertainties=tuple(uncertainties),
            limitations=(
                "Experimental JSON registry; profile authoring/approval is not an authenticated production workflow.",
                "Token count is a heuristic, not the provider tokenizer or a guarantee of context fit.",
                "Source stamps are immutable pins; live-source verification requires a trusted caller.",
                "Prompt-injection screening is lexical defense-in-depth, not a complete semantic detector.",
                "This bundle carries reference data only and does not grant execution or policy authority.",
            ),
            created_at=current_time.isoformat(),
            expires_at=expires.isoformat(),
            source_stamps=tuple(sorted(source_stamps_by_id.values(), key=lambda x: x["source_id"])),
        )
        if self.cache is not None:
            self.cache.put(result)
        return result

    def _empty_bundle(
        self, task: str, resolution: Any, workspace_id: str, snapshot_id: str,
        input_window_tokens: int, reserved_tokens: int, budget: int, now: datetime,
        status: str, reason: str,
    ) -> DomainContextBundle:
        primary = _resolution_value(resolution, "primary_domain_id")
        task_id = _resolution_value(resolution, "task_id")
        taxonomy_version = str(_resolution_value(resolution, "taxonomy_version", self.registry.taxonomy_version))
        payload = {
            "status": status,
            "task_hash": hashlib.sha256(task.encode("utf-8")).hexdigest(),
            "workspace_id": workspace_id,
            "snapshot_id": snapshot_id,
            "taxonomy_version": taxonomy_version,
            "input_window_tokens": input_window_tokens,
            "reserved_tokens": reserved_tokens,
            "budget": budget,
            "policy_version": POLICY_VERSION,
        }
        manifest_hash = _digest(payload)
        return DomainContextBundle(
            bundle_id=hashlib.sha256(manifest_hash.encode("ascii")).hexdigest()[:32],
            manifest_hash=manifest_hash,
            status=status,
            task_id=str(task_id) if task_id is not None else None,
            workspace_id=workspace_id,
            snapshot_id=snapshot_id,
            taxonomy_version=taxonomy_version,
            primary_domain_id=primary,
            secondary_domain_ids=tuple(_resolution_value(resolution, "secondary_domain_ids", ()) or ()),
            subdomain_ids=tuple(_resolution_value(resolution, "subdomain_ids", ()) or ()),
            profile_refs=(),
            entries=(),
            estimated_input_tokens=0,
            available_context_tokens=budget,
            reserved_tokens=reserved_tokens,
            tokenizer_ref=TOKENIZER_REF,
            estimation_method="no context selected",
            estimation_uncertainty_ratio=0.0,
            exclusions=({"item_id": "resolution", "reason": status, "detail": reason},),
            uncertainties=(reason,),
            limitations=("No specialized context was emitted for this resolution state.",),
            created_at=now.isoformat(),
            expires_at=(now + timedelta(seconds=self.bundle_ttl_seconds)).isoformat(),
            source_stamps=(),
        )
