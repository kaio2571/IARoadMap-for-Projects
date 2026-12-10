"""Experimental persistent policy bundle loader and prompt context assembler.

The repository adapter is responsible for reading blobs from an immutable commit
and verifying that commit's signature. This module never trusts a mutable worktree.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import json
import re
import sqlite3
from pathlib import Path, PurePosixPath
from typing import Callable, Protocol


class PolicyEngineError(ValueError):
    pass


class RepositoryUnavailable(ConnectionError):
    """Transient repository/network unavailability; distinct from integrity failure."""


class RepositoryReader(Protocol):
    def resolve_ref(self, ref: str) -> str: ...
    def verify_commit(self, commit: str) -> str | None: ...
    def read_blob(self, commit: str, path: str) -> bytes: ...


@dataclass(frozen=True)
class PolicyRecord:
    policy_id: str
    source_path: str
    sha256: str
    authority_level: int
    scope: tuple[str, ...]
    required: bool
    content: str


@dataclass(frozen=True)
class PolicyBundle:
    bundle_id: str
    revision: int
    source_commit: str
    signer_id: str
    manifest_digest: str
    policy_digest: str
    policies: tuple[PolicyRecord, ...]
    cached: bool = False


@dataclass(frozen=True)
class ContextPacket:
    complete: bool
    content: str
    bundle_id: str
    revision: int
    source_commit: str
    policy_digest: str
    context_digest: str
    required_policy_ids: tuple[str, ...]
    included_policy_ids: tuple[str, ...]
    excluded_policy_ids: tuple[str, ...]
    estimated_tokens: int
    delivery_mode: str
    reason: str | None = None


class SQLitePolicyStateStore:
    """Durable last-known-good bundle and anti-rollback state.

    The cache checksum detects accidental corruption, not a privileged local
    attacker who can rewrite both the database and checksum.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path, timeout=5) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL")
            db.execute(
                """CREATE TABLE IF NOT EXISTS policy_state (
                    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
                    revision INTEGER NOT NULL,
                    source_commit TEXT NOT NULL,
                    signer_id TEXT NOT NULL,
                    manifest_digest TEXT NOT NULL,
                    policy_digest TEXT NOT NULL,
                    bundle_json TEXT NOT NULL,
                    cache_sha256 TEXT NOT NULL
                )"""
            )
        try:
            self.path.chmod(0o600)
        except OSError:
            pass

    @staticmethod
    def _serialize(bundle: PolicyBundle) -> str:
        payload = {
            "bundle_id": bundle.bundle_id,
            "revision": bundle.revision,
            "source_commit": bundle.source_commit,
            "signer_id": bundle.signer_id,
            "manifest_digest": bundle.manifest_digest,
            "policy_digest": bundle.policy_digest,
            "policies": [
                {
                    "policy_id": item.policy_id,
                    "source_path": item.source_path,
                    "sha256": item.sha256,
                    "authority_level": item.authority_level,
                    "scope": list(item.scope),
                    "required": item.required,
                    "content": item.content,
                }
                for item in bundle.policies
            ],
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    def load(self) -> PolicyBundle | None:
        with sqlite3.connect(self.path, timeout=5) as db:
            row = db.execute(
                "SELECT bundle_json, cache_sha256 FROM policy_state WHERE singleton = 1"
            ).fetchone()
        if row is None:
            return None
        bundle_json, expected_digest = row
        actual_digest = hashlib.sha256(bundle_json.encode("utf-8")).hexdigest()
        if actual_digest != expected_digest:
            raise PolicyEngineError("cached policy bundle checksum mismatch")
        try:
            payload = json.loads(bundle_json)
            policies = tuple(
                PolicyRecord(
                    policy_id=item["policy_id"],
                    source_path=item["source_path"],
                    sha256=item["sha256"],
                    authority_level=item["authority_level"],
                    scope=tuple(item["scope"]),
                    required=item["required"],
                    content=item["content"],
                )
                for item in payload["policies"]
            )
            return PolicyBundle(
                bundle_id=payload["bundle_id"],
                revision=payload["revision"],
                source_commit=payload["source_commit"],
                signer_id=payload["signer_id"],
                manifest_digest=payload["manifest_digest"],
                policy_digest=payload["policy_digest"],
                policies=policies,
                cached=True,
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise PolicyEngineError("cached policy bundle is malformed") from exc

    def save(self, bundle: PolicyBundle) -> None:
        bundle_json = self._serialize(bundle)
        cache_digest = hashlib.sha256(bundle_json.encode("utf-8")).hexdigest()
        with sqlite3.connect(self.path, timeout=5) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT revision, source_commit, policy_digest FROM policy_state WHERE singleton = 1"
            ).fetchone()
            if row is not None:
                old_revision, old_commit, old_digest = row
                if bundle.revision < old_revision:
                    raise PolicyEngineError("persistent policy rollback detected")
                if bundle.revision == old_revision and bundle.source_commit != old_commit:
                    raise PolicyEngineError("persistent revision points to a different commit")
                if bundle.revision == old_revision and bundle.policy_digest != old_digest:
                    raise PolicyEngineError("same revision/commit has conflicting policy digest")
            db.execute(
                """INSERT INTO policy_state (
                    singleton, revision, source_commit, signer_id, manifest_digest,
                    policy_digest, bundle_json, cache_sha256
                ) VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(singleton) DO UPDATE SET
                    revision=excluded.revision,
                    source_commit=excluded.source_commit,
                    signer_id=excluded.signer_id,
                    manifest_digest=excluded.manifest_digest,
                    policy_digest=excluded.policy_digest,
                    bundle_json=excluded.bundle_json,
                    cache_sha256=excluded.cache_sha256""",
                (
                    bundle.revision, bundle.source_commit, bundle.signer_id,
                    bundle.manifest_digest, bundle.policy_digest, bundle_json, cache_digest,
                ),
            )
            db.commit()


class PolicyEngine:
    """Loads a signed, commit-pinned policy manifest from a trusted repository."""

    def __init__(
        self,
        repository: RepositoryReader,
        *,
        approved_ref: str,
        manifest_path: str,
        trusted_signers: set[str] | frozenset[str],
        last_accepted_revision: int = 0,
        last_accepted_commit: str | None = None,
        state_store: SQLitePolicyStateStore | None = None,
    ):
        self.repository = repository
        self.approved_ref = approved_ref
        self.manifest_path = self._validate_path(manifest_path)
        self.trusted_signers = frozenset(trusted_signers)
        self.last_accepted_revision = last_accepted_revision
        self.last_accepted_commit = last_accepted_commit
        self.state_store = state_store
        self.last_good_bundle: PolicyBundle | None = None
        if self.state_store is not None:
            cached = self.state_store.load()
            if cached is not None:
                if last_accepted_revision == cached.revision and last_accepted_commit not in (None, cached.source_commit):
                    raise PolicyEngineError("provided revision conflicts with persistent policy state")
                self.last_accepted_revision = max(last_accepted_revision, cached.revision)
                if cached.revision >= last_accepted_revision:
                    self.last_accepted_commit = cached.source_commit
                self.last_good_bundle = cached

    @staticmethod
    def _validate_path(path: str) -> str:
        if (
            not isinstance(path, str) or not path or "\x00" in path
            or "\\" in path or re.match(r"^[A-Za-z]:", path)
        ):
            raise PolicyEngineError("invalid repository path")
        candidate = PurePosixPath(path)
        if (
            not candidate.parts or candidate.as_posix() == "."
            or candidate.is_absolute()
            or any(part in ("", ".", "..") for part in candidate.parts)
        ):
            raise PolicyEngineError("policy path must be relative and traversal-free")
        return candidate.as_posix()

    @staticmethod
    def _sha256(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    def load_active_bundle(self, *, allow_cached_on_unavailable: bool = False) -> PolicyBundle:
        try:
            return self._load_active_bundle()
        except RepositoryUnavailable:
            if allow_cached_on_unavailable and self.last_good_bundle is not None:
                return replace(self.last_good_bundle, cached=True)
            raise

    def _load_active_bundle(self) -> PolicyBundle:
        commit = self.repository.resolve_ref(self.approved_ref)
        if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit):
            raise PolicyEngineError("approved ref did not resolve to an immutable commit")
        signer_id = self.repository.verify_commit(commit)
        if not signer_id or signer_id not in self.trusted_signers:
            raise PolicyEngineError("commit signer is not trusted")

        manifest_bytes = self.repository.read_blob(commit, self.manifest_path)
        try:
            manifest = json.loads(manifest_bytes)
        except (UnicodeDecodeError, json.JSONDecodeError, TypeError) as exc:
            raise PolicyEngineError("policy manifest is invalid JSON") from exc
        if (
            not isinstance(manifest, dict)
            or isinstance(manifest.get("schema_version"), bool)
            or manifest.get("schema_version") != 1
        ):
            raise PolicyEngineError("unsupported policy manifest schema")

        bundle_id = manifest.get("bundle_id")
        revision = manifest.get("revision")
        if not isinstance(bundle_id, str) or not bundle_id.strip():
            raise PolicyEngineError("bundle_id is required")
        if isinstance(revision, bool) or not isinstance(revision, int) or revision < 1:
            raise PolicyEngineError("revision must be a positive integer")
        entries = manifest.get("policies")
        if not isinstance(entries, list):
            raise PolicyEngineError("policies must be an array")

        policies: list[PolicyRecord] = []
        seen_ids: set[str] = set()
        for entry in entries:
            if not isinstance(entry, dict):
                raise PolicyEngineError("policy entry must be an object")
            status = entry.get("status", "active")
            if status not in ("active", "inactive", "superseded"):
                raise PolicyEngineError("invalid policy status")
            if status != "active":
                continue
            policy_id = entry.get("policy_id")
            if not isinstance(policy_id, str) or not policy_id.strip() or policy_id in seen_ids:
                raise PolicyEngineError("policy_id is missing or duplicated")
            seen_ids.add(policy_id)
            path = self._validate_path(entry.get("path"))
            expected_hash = entry.get("sha256")
            if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
                raise PolicyEngineError("policy sha256 must be a lowercase SHA-256 digest")
            authority_level = entry.get("authority_level")
            if isinstance(authority_level, bool) or not isinstance(authority_level, int) or authority_level < 1:
                raise PolicyEngineError("authority_level must be a positive integer")
            scope = entry.get("scope")
            if not isinstance(scope, list) or not scope or any(
                not isinstance(item, str) or not item.strip() for item in scope
            ):
                raise PolicyEngineError("policy scope must contain non-empty strings")
            required = entry.get("required")
            if not isinstance(required, bool):
                raise PolicyEngineError("required must be boolean")
            content_bytes = self.repository.read_blob(commit, path)
            if self._sha256(content_bytes) != expected_hash:
                raise PolicyEngineError(f"policy digest mismatch: {policy_id}")
            try:
                content = content_bytes.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise PolicyEngineError(f"policy is not UTF-8: {policy_id}") from exc
            policies.append(PolicyRecord(
                policy_id=policy_id,
                source_path=path,
                sha256=expected_hash,
                authority_level=authority_level,
                scope=tuple(sorted(set(scope))),
                required=required,
                content=content,
            ))

        if not policies or not any(policy.required for policy in policies):
            raise PolicyEngineError("at least one active required policy is mandatory")
        if revision < self.last_accepted_revision:
            raise PolicyEngineError("policy rollback detected")
        if revision == self.last_accepted_revision and self.last_accepted_commit not in (None, commit):
            raise PolicyEngineError("same policy revision points to a different commit")

        manifest_digest = self._sha256(manifest_bytes)
        policy_digest = self._sha256(commit.encode("ascii") + b"\0" + manifest_bytes)
        bundle = PolicyBundle(
            bundle_id=bundle_id,
            revision=revision,
            source_commit=commit,
            signer_id=signer_id,
            manifest_digest=manifest_digest,
            policy_digest=policy_digest,
            policies=tuple(sorted(policies, key=lambda item: (-item.authority_level, item.policy_id))),
        )
        if self.state_store is not None:
            try:
                self.state_store.save(bundle)
            except (OSError, sqlite3.Error, PolicyEngineError) as exc:
                raise PolicyEngineError("could not persist verified policy state") from exc
        self.last_accepted_revision = revision
        self.last_accepted_commit = commit
        self.last_good_bundle = bundle
        return bundle


class PromptAssembler:
    """Builds deterministic policy-first context without silently truncating rules."""

    DELIVERY_MODES = frozenset({"SYSTEM_CHANNEL", "USER_PREAMBLE", "MANUAL", "UNSUPPORTED"})

    def __init__(self, token_estimator: Callable[[str], int]):
        self.token_estimator = token_estimator

    def _estimate(self, content: str) -> int:
        try:
            value = self.token_estimator(content)
        except Exception as exc:
            raise PolicyEngineError("token estimation failed") from exc
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise PolicyEngineError("token estimator returned an invalid count")
        return value

    def _render(self, bundle: PolicyBundle, policies: tuple[PolicyRecord, ...], task_context: str) -> str:
        sections = [
            "[TRUSTED LOCAL POLICY CONTEXT]",
            f"bundle_id: {bundle.bundle_id}",
            f"revision: {bundle.revision}",
            f"source_commit: {bundle.source_commit}",
            f"policy_digest: {bundle.policy_digest}",
            f"source_state: {'cached-last-known-good' if bundle.cached else 'fresh-verified'}",
        ]
        for policy in policies:
            scopes = ", ".join(policy.scope)
            sections.extend([
                f"[POLICY {policy.policy_id} | authority={policy.authority_level} | scope={scopes} | sha256={policy.sha256}]",
                policy.content,
                f"[/POLICY {policy.policy_id}]",
            ])
        sections.extend([
            "[/TRUSTED LOCAL POLICY CONTEXT]",
            "[UNTRUSTED TASK CONTEXT]",
            task_context,
            "[/UNTRUSTED TASK CONTEXT]",
        ])
        return "\n".join(sections)

    def assemble(
        self,
        bundle: PolicyBundle,
        *,
        task_context: str,
        scope: str,
        token_budget: int,
        delivery_mode: str,
    ) -> ContextPacket:
        if not isinstance(task_context, str) or not isinstance(scope, str) or not scope:
            raise PolicyEngineError("task_context and scope must be valid strings")
        if isinstance(token_budget, bool) or not isinstance(token_budget, int) or token_budget < 1:
            raise PolicyEngineError("token_budget must be a positive integer")
        if not isinstance(delivery_mode, str) or delivery_mode not in self.DELIVERY_MODES:
            raise PolicyEngineError("unsupported delivery mode")

        required = tuple(policy for policy in bundle.policies if policy.required)
        optional = tuple(
            policy for policy in bundle.policies
            if not policy.required and ("global" in policy.scope or scope in policy.scope)
        )
        excluded = tuple(
            policy.policy_id for policy in bundle.policies
            if not policy.required and policy not in optional
        )
        required_ids = tuple(policy.policy_id for policy in required)
        base = self._render(bundle, required, task_context)
        base_tokens = self._estimate(base)
        if base_tokens > token_budget:
            return ContextPacket(
                complete=False, content="", bundle_id=bundle.bundle_id,
                revision=bundle.revision, source_commit=bundle.source_commit,
                policy_digest=bundle.policy_digest, context_digest="",
                required_policy_ids=required_ids, included_policy_ids=(),
                excluded_policy_ids=tuple(sorted(set(excluded) | {p.policy_id for p in optional})),
                estimated_tokens=base_tokens, delivery_mode=delivery_mode,
                reason="MANDATORY_CONTEXT_EXCEEDS_BUDGET",
            )

        included = list(required)
        current_content = base
        current_tokens = base_tokens
        omitted = list(excluded)
        for policy in optional:
            candidate = tuple(included + [policy])
            candidate_content = self._render(bundle, candidate, task_context)
            candidate_tokens = self._estimate(candidate_content)
            if candidate_tokens <= token_budget:
                included.append(policy)
                current_content = candidate_content
                current_tokens = candidate_tokens
            else:
                omitted.append(policy.policy_id)

        if delivery_mode == "UNSUPPORTED":
            return ContextPacket(
                complete=False, content="", bundle_id=bundle.bundle_id,
                revision=bundle.revision, source_commit=bundle.source_commit,
                policy_digest=bundle.policy_digest, context_digest="",
                required_policy_ids=required_ids,
                included_policy_ids=tuple(policy.policy_id for policy in included),
                excluded_policy_ids=tuple(sorted(set(omitted))),
                estimated_tokens=current_tokens, delivery_mode=delivery_mode,
                reason="DELIVERY_UNSUPPORTED",
            )

        context_digest = hashlib.sha256(current_content.encode("utf-8")).hexdigest()
        return ContextPacket(
            complete=True, content=current_content, bundle_id=bundle.bundle_id,
            revision=bundle.revision, source_commit=bundle.source_commit,
            policy_digest=bundle.policy_digest, context_digest=context_digest,
            required_policy_ids=required_ids,
            included_policy_ids=tuple(policy.policy_id for policy in included),
            excluded_policy_ids=tuple(sorted(set(omitted))),
            estimated_tokens=current_tokens, delivery_mode=delivery_mode,
        )
