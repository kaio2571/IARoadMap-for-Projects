from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from knowledge.validate import validate_repository


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


class KnowledgeRepositoryValidationTests(unittest.TestCase):
    def test_current_repository_is_valid(self) -> None:
        self.assertEqual(validate_repository(REPOSITORY_ROOT), [])

    def _make_fixture(self, root: Path) -> None:
        shutil.copytree(REPOSITORY_ROOT / "knowledge/schemas", root / "knowledge/schemas")
        (root / "knowledge/sources").mkdir(parents=True)
        (root / "knowledge/entries/answers").mkdir(parents=True)
        content = b"Resposta de exemplo para teste.\n"
        (root / "knowledge/entries/answers/example.md").write_bytes(content)
        source = {
            "schema_version": "1.0",
            "sources": [{
                "id": "source.example",
                "title": "Fonte de teste",
                "kind": "official_documentation",
                "url": "https://example.org/docs",
                "publisher": "Example",
                "accessed_at": "2026-11-29",
                "evidence_level": "normative",
                "claims_supported": ["Afirmação de teste."],
                "limitations": []
            }]
        }
        entry = {
            "id": "answer.example",
            "type": "answer",
            "entry_version": "0.1.0",
            "created_at": "2026-11-29T12:00:00Z",
            "title": "Resposta de exemplo",
            "description": "Entrada de teste.",
            "category": "general",
            "tags": ["teste"],
            "keywords": ["exemplo"],
            "purpose": ["response"],
            "content_path": "knowledge/entries/answers/example.md",
            "content_sha256": hashlib.sha256(content).hexdigest(),
            "status": "draft",
            "language": "pt-BR",
            "sources": ["source.example"],
            "limitations": []
        }
        catalog = {
            "schema_version": "1.0",
            "catalog_version": "0.1.0",
            "published_at": "2026-11-29T12:00:00Z",
            "entries": [entry]
        }
        (root / "knowledge/sources/registry.json").write_text(
            json.dumps(source), encoding="utf-8"
        )
        (root / "knowledge/catalog.json").write_text(
            json.dumps(catalog), encoding="utf-8"
        )

    def test_valid_entry_and_source_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            self.assertEqual(validate_repository(root), [])

    def test_approved_entry_requires_verification_date(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            path = root / "knowledge/catalog.json"
            catalog = json.loads(path.read_text(encoding="utf-8"))
            catalog["entries"][0]["status"] = "approved"
            path.write_text(json.dumps(catalog), encoding="utf-8")
            self.assertTrue(any("verified_at" in e for e in validate_repository(root)))


    def test_duplicate_entry_ids_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            path = root / "knowledge/catalog.json"
            catalog = json.loads(path.read_text(encoding="utf-8"))
            duplicate = dict(catalog["entries"][0])
            duplicate["title"] = "Mesmo ID, outro título"
            catalog["entries"].append(duplicate)
            path.write_text(json.dumps(catalog), encoding="utf-8")
            self.assertTrue(any("duplicate entry IDs" in e for e in validate_repository(root)))

    def test_unknown_source_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            path = root / "knowledge/catalog.json"
            catalog = json.loads(path.read_text(encoding="utf-8"))
            catalog["entries"][0]["sources"] = ["source.missing"]
            path.write_text(json.dumps(catalog), encoding="utf-8")
            self.assertTrue(any("unknown source ID" in e for e in validate_repository(root)))

    def test_content_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            content_path = root / "knowledge/entries/answers/example.md"
            content_path.write_text("Conteúdo alterado.\n", encoding="utf-8")
            self.assertTrue(any("SHA-256 mismatch" in e for e in validate_repository(root)))

    def test_path_traversal_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            path = root / "knowledge/catalog.json"
            catalog = json.loads(path.read_text(encoding="utf-8"))
            catalog["entries"][0]["content_path"] = "knowledge/entries/answers/../../outside.md"
            path.write_text(json.dumps(catalog), encoding="utf-8")
            self.assertTrue(any("unsafe content path" in e for e in validate_repository(root)))


    def test_duplicate_source_ids_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            path = root / "knowledge/sources/registry.json"
            registry = json.loads(path.read_text(encoding="utf-8"))
            duplicate = dict(registry["sources"][0])
            duplicate["title"] = "Mesmo ID, outra fonte"
            registry["sources"].append(duplicate)
            path.write_text(json.dumps(registry), encoding="utf-8")
            self.assertTrue(any("duplicate source IDs" in e for e in validate_repository(root)))

    def test_symlink_escape_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._make_fixture(root)
            outside = root.parent / f"{root.name}-outside.md"
            outside.write_text("fora do repositório", encoding="utf-8")
            target = root / "knowledge/entries/answers/example.md"
            target.unlink()
            target.symlink_to(outside)
            try:
                errors = validate_repository(root)
                self.assertTrue(any("content path escapes repository root" in e for e in errors))
            finally:
                outside.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
