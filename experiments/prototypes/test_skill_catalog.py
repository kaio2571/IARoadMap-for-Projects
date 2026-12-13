"""Structural regression tests for the Agent Skills catalogue."""
from __future__ import annotations

import unittest

from validate_skill_catalog import EXPECTED_COUNT, ROOT, _load_json, validate_catalog

class SkillCatalogTests(unittest.TestCase):
    def test_catalog_passes_structural_validation(self):
        self.assertEqual(validate_catalog(ROOT), [])

    def test_exactly_fifty_skills_are_registered(self):
        catalog = _load_json(ROOT / "skills" / "catalog.json")
        self.assertEqual(catalog["count"], EXPECTED_COUNT)
        self.assertEqual(len(catalog["skills"]), EXPECTED_COUNT)

    def test_names_are_unique(self):
        catalog = _load_json(ROOT / "skills" / "catalog.json")
        names = [item["name"] for item in catalog["skills"]]
        self.assertEqual(len(names), len(set(names)))

    def test_every_skill_uses_existing_diss_domain(self):
        catalog = _load_json(ROOT / "skills" / "catalog.json")
        taxonomy = _load_json(ROOT / "experiments" / "prototypes" / "domain_taxonomy.json")
        domain_ids = {item.get("domain_id", item.get("id")) for item in taxonomy["domains"]}
        for skill in catalog["skills"]:
            self.assertTrue(skill["domain_ids"], skill["name"])
            self.assertTrue(set(skill["domain_ids"]).issubset(domain_ids), skill["name"])

    def test_skill_frontmatter_does_not_grant_tool_permissions(self):
        catalog = _load_json(ROOT / "skills" / "catalog.json")
        for skill in catalog["skills"]:
            content = (ROOT / skill["path"]).read_text(encoding="utf-8")
            frontmatter = content.splitlines()[:8]
            self.assertFalse(any(line.startswith("allowed-tools:") for line in frontmatter), skill["name"])

if __name__ == "__main__":
    unittest.main()
