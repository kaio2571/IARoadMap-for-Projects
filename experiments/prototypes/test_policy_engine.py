from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from policy_engine import PolicyEngine, PolicyEngineError, PromptAssembler, RepositoryUnavailable, SQLitePolicyStateStore


class FakeRepository:
    def __init__(self, commit: str, signer: str, blobs: dict[str, bytes]):
        self.commit = commit
        self.signer = signer
        self.blobs = blobs

    def resolve_ref(self, ref: str) -> str:
        return self.commit

    def verify_commit(self, commit: str) -> str | None:
        return self.signer if commit == self.commit else None

    def read_blob(self, commit: str, path: str) -> bytes:
        if commit != self.commit:
            raise OSError("commit not available")
        return self.blobs[path]


def build_repo(commit: str = "a" * 40, revision: int = 1, signer: str = "trusted-key"):
    core = b"Always verify evidence before claiming completion."
    project = b"Use the project's current architecture and tests."
    irrelevant = b"Project-specific release notes."
    policies = [
        {
            "policy_id": "core.execution",
            "path": "policies/core.md",
            "sha256": hashlib.sha256(core).hexdigest(),
            "authority_level": 100,
            "scope": ["global"],
            "required": True,
            "status": "active",
        },
        {
            "policy_id": "project.bridge",
            "path": "policies/bridge.md",
            "sha256": hashlib.sha256(project).hexdigest(),
            "authority_level": 50,
            "scope": ["project:bridge"],
            "required": False,
            "status": "active",
        },
        {
            "policy_id": "project.release",
            "path": "policies/release.md",
            "sha256": hashlib.sha256(irrelevant).hexdigest(),
            "authority_level": 40,
            "scope": ["project:release"],
            "required": False,
            "status": "active",
        },
    ]
    manifest = {
        "schema_version": 1,
        "bundle_id": "repo-policy",
        "revision": revision,
        "policies": policies,
    }
    blobs = {
        "policy-manifest.json": json.dumps(manifest, sort_keys=True).encode(),
        "policies/core.md": core,
        "policies/bridge.md": project,
        "policies/release.md": irrelevant,
    }
    return FakeRepository(commit, signer, blobs), manifest


class PolicyEngineTests(unittest.TestCase):
    def make_engine(self, repo, revision=0, prior_commit=None, signers=None):
        return PolicyEngine(
            repo, approved_ref="refs/heads/policy-approved",
            manifest_path="policy-manifest.json",
            trusted_signers=signers or {"trusted-key"},
            last_accepted_revision=revision,
            last_accepted_commit=prior_commit,
        )

    def test_loads_signed_commit_pinned_policy_bundle(self):
        repo, _ = build_repo()
        bundle = self.make_engine(repo).load_active_bundle()
        self.assertEqual(bundle.source_commit, "a" * 40)
        self.assertEqual(bundle.signer_id, "trusted-key")
        self.assertEqual(bundle.revision, 1)
        self.assertEqual(len(bundle.policies), 3)

    def test_rejects_untrusted_signer(self):
        repo, _ = build_repo(signer="unknown-key")
        with self.assertRaisesRegex(PolicyEngineError, "not trusted"):
            self.make_engine(repo).load_active_bundle()

    def test_rejects_policy_blob_digest_mismatch(self):
        repo, _ = build_repo()
        repo.blobs["policies/core.md"] = b"tampered policy"
        with self.assertRaisesRegex(PolicyEngineError, "digest mismatch"):
            self.make_engine(repo).load_active_bundle()

    def test_rejects_mutable_ref_instead_of_commit(self):
        repo, _ = build_repo()
        repo.resolve_ref = lambda ref: "refs/heads/main"
        with self.assertRaisesRegex(PolicyEngineError, "immutable commit"):
            self.make_engine(repo).load_active_bundle()

    def test_rejects_path_traversal(self):
        repo, manifest = build_repo()
        manifest["policies"][0]["path"] = "../outside.md"
        repo.blobs["policy-manifest.json"] = json.dumps(manifest).encode()
        with self.assertRaisesRegex(PolicyEngineError, "traversal-free"):
            self.make_engine(repo).load_active_bundle()

    def test_uses_last_good_bundle_only_for_transient_unavailability(self):
        repo, _ = build_repo()
        engine = self.make_engine(repo)
        first = engine.load_active_bundle()
        self.assertFalse(first.cached)

        def unavailable(ref):
            raise RepositoryUnavailable("offline")

        repo.resolve_ref = unavailable
        cached = engine.load_active_bundle(allow_cached_on_unavailable=True)
        self.assertTrue(cached.cached)
        self.assertEqual(cached.source_commit, first.source_commit)
        with self.assertRaises(RepositoryUnavailable):
            engine.load_active_bundle()

    def test_does_not_fallback_to_cache_on_integrity_failure(self):
        repo, _ = build_repo()
        engine = self.make_engine(repo)
        engine.load_active_bundle()
        repo.verify_commit = lambda commit: "untrusted-key"
        with self.assertRaisesRegex(PolicyEngineError, "not trusted"):
            engine.load_active_bundle(allow_cached_on_unavailable=True)

    def test_rejects_windows_and_empty_policy_paths(self):
        repo, manifest = build_repo()
        manifest["policies"][0]["path"] = "C:\\\\outside.md"
        repo.blobs["policy-manifest.json"] = json.dumps(manifest).encode()
        with self.assertRaisesRegex(PolicyEngineError, "invalid repository path"):
            self.make_engine(repo).load_active_bundle()

    def test_persists_bundle_and_anti_rollback_state_across_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            store_path = Path(directory) / "policy-state.sqlite"
            repo, _ = build_repo(revision=2)
            engine = self.make_engine(repo)
            engine.state_store = SQLitePolicyStateStore(store_path)
            first = engine.load_active_bundle()
            self.assertFalse(first.cached)

            offline_repo, _ = build_repo(revision=1)
            offline_repo.resolve_ref = lambda ref: (_ for _ in ()).throw(RepositoryUnavailable("offline"))
            restarted = PolicyEngine(
                offline_repo, approved_ref="refs/heads/policy-approved",
                manifest_path="policy-manifest.json", trusted_signers={"trusted-key"},
                state_store=SQLitePolicyStateStore(store_path),
            )
            cached = restarted.load_active_bundle(allow_cached_on_unavailable=True)
            self.assertTrue(cached.cached)
            self.assertEqual(cached.revision, 2)
            self.assertEqual(cached.policy_digest, first.policy_digest)

    def test_persistent_state_rejects_rollback_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            store = SQLitePolicyStateStore(Path(directory) / "policy-state.sqlite")
            repo, _ = build_repo(revision=3)
            engine = PolicyEngine(
                repo, approved_ref="refs/heads/policy-approved",
                manifest_path="policy-manifest.json", trusted_signers={"trusted-key"},
                state_store=store,
            )
            engine.load_active_bundle()
            older_repo, _ = build_repo(revision=2, commit="b" * 40)
            older = PolicyEngine(
                older_repo, approved_ref="refs/heads/policy-approved",
                manifest_path="policy-manifest.json", trusted_signers={"trusted-key"},
                state_store=SQLitePolicyStateStore(Path(directory) / "policy-state.sqlite"),
            )
            with self.assertRaisesRegex(PolicyEngineError, "rollback"):
                older.load_active_bundle()

    def test_persistent_cache_checksum_detects_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            store_path = Path(directory) / "policy-state.sqlite"
            repo, _ = build_repo()
            engine = PolicyEngine(
                repo, approved_ref="refs/heads/policy-approved",
                manifest_path="policy-manifest.json", trusted_signers={"trusted-key"},
                state_store=SQLitePolicyStateStore(store_path),
            )
            engine.load_active_bundle()
            import sqlite3
            with sqlite3.connect(store_path) as db:
                db.execute("UPDATE policy_state SET bundle_json = 'tampered'")
            with self.assertRaisesRegex(PolicyEngineError, "checksum mismatch"):
                SQLitePolicyStateStore(store_path).load()

    def test_rejects_policy_rollback(self):
        repo, _ = build_repo(revision=3)
        engine = self.make_engine(repo, revision=4, prior_commit="c" * 40)
        with self.assertRaisesRegex(PolicyEngineError, "rollback"):
            engine.load_active_bundle()

    def test_rejects_same_revision_with_different_commit(self):
        repo, _ = build_repo(revision=3)
        engine = self.make_engine(repo, revision=3, prior_commit="c" * 40)
        with self.assertRaisesRegex(PolicyEngineError, "different commit"):
            engine.load_active_bundle()

    def test_requires_at_least_one_active_required_policy(self):
        repo, manifest = build_repo()
        for policy in manifest["policies"]:
            policy["required"] = False
        repo.blobs["policy-manifest.json"] = json.dumps(manifest).encode()
        with self.assertRaisesRegex(PolicyEngineError, "required policy"):
            self.make_engine(repo).load_active_bundle()


class PromptAssemblerTests(unittest.TestCase):
    def setUp(self):
        repo, _ = build_repo()
        self.bundle = PolicyEngine(
            repo, approved_ref="refs/heads/policy-approved",
            manifest_path="policy-manifest.json", trusted_signers={"trusted-key"},
        ).load_active_bundle()
        self.assembler = PromptAssembler(token_estimator=lambda value: len(value))

    def test_includes_required_and_matching_scope_policies(self):
        packet = self.assembler.assemble(
            self.bundle, task_context="Implement a read-only bridge.",
            scope="project:bridge", token_budget=10000, delivery_mode="USER_PREAMBLE",
        )
        self.assertTrue(packet.complete)
        self.assertIn("core.execution", packet.included_policy_ids)
        self.assertIn("project.bridge", packet.included_policy_ids)
        self.assertNotIn("project.release", packet.included_policy_ids)
        self.assertIn("UNTRUSTED TASK CONTEXT", packet.content)

    def test_required_policy_budget_overflow_fails_closed(self):
        packet = self.assembler.assemble(
            self.bundle, task_context="Do work.", scope="project:bridge",
            token_budget=10, delivery_mode="SYSTEM_CHANNEL",
        )
        self.assertFalse(packet.complete)
        self.assertEqual(packet.content, "")
        self.assertEqual(packet.reason, "MANDATORY_CONTEXT_EXCEEDS_BUDGET")

    def test_optional_policy_is_omitted_before_required_policy(self):
        required = tuple(policy for policy in self.bundle.policies if policy.required)
        optional = tuple(policy for policy in self.bundle.policies if not policy.required and "project:bridge" in policy.scope)
        base_tokens = len(self.assembler._render(self.bundle, required, ""))
        with_optional_tokens = len(self.assembler._render(self.bundle, required + optional, ""))
        self.assertGreater(with_optional_tokens, base_tokens)
        packet = self.assembler.assemble(
            self.bundle, task_context="", scope="project:bridge",
            token_budget=base_tokens, delivery_mode="SYSTEM_CHANNEL",
        )
        self.assertTrue(packet.complete)
        self.assertIn("core.execution", packet.included_policy_ids)
        if "project.bridge" not in packet.included_policy_ids:
            self.assertIn("project.bridge", packet.excluded_policy_ids)

    def test_same_inputs_produce_same_context_digest(self):
        args = dict(
            task_context="Review protocol", scope="project:bridge",
            token_budget=10000, delivery_mode="SYSTEM_CHANNEL",
        )
        first = self.assembler.assemble(self.bundle, **args)
        second = self.assembler.assemble(self.bundle, **args)
        self.assertEqual(first.context_digest, second.context_digest)

    def test_unsupported_delivery_mode_fails_closed(self):
        packet = self.assembler.assemble(
            self.bundle, task_context="Task", scope="project:bridge",
            token_budget=10000, delivery_mode="UNSUPPORTED",
        )
        self.assertFalse(packet.complete)
        self.assertEqual(packet.content, "")
        self.assertEqual(packet.reason, "DELIVERY_UNSUPPORTED")

    def test_token_estimator_failure_is_normalized(self):
        assembler = PromptAssembler(token_estimator=lambda value: (_ for _ in ()).throw(RuntimeError("bad tokenizer")))
        with self.assertRaisesRegex(PolicyEngineError, "token estimation failed"):
            assembler.assemble(
                self.bundle, task_context="Task", scope="project:bridge",
                token_budget=10000, delivery_mode="SYSTEM_CHANNEL",
            )

    def test_rejects_unknown_delivery_mode(self):
        with self.assertRaisesRegex(PolicyEngineError, "delivery mode"):
            self.assembler.assemble(
                self.bundle, task_context="Task", scope="project:bridge",
                token_budget=1000, delivery_mode="HIDDEN_SYSTEM",
            )


if __name__ == "__main__":
    unittest.main()
