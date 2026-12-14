"""Agent Skills structure, routing, integrity, and budget tests."""
from __future__ import annotations
import json
from pathlib import Path
import tempfile
import unittest
from agent_skills_registry import AgentSkillRegistry, SkillRegistryError

class AgentSkillRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry=AgentSkillRegistry()

    def test_manifest_count_and_specialist_skills_validate(self):
        result=self.registry.validate()
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["skill_count"],len(self.registry.skills))
        names={x.name for x in self.registry.list_skills()}
        self.assertTrue({
            "security-assurance-review",
            "quality-assurance-validation",
            "visual-experience-polish",
        }.issubset(names))

    def test_specialist_skill_routing(self):
        security={x.name for x in self.registry.discover(["cybersecurity"],["security-review"],limit=50)}
        quality={x.name for x in self.registry.discover(["software_engineering"],["quality-assurance"],limit=50)}
        visual={x.name for x in self.registry.discover(["graphic_design"],["ui-polish"],limit=50)}
        self.assertIn("security-assurance-review",security)
        self.assertIn("quality-assurance-validation",quality)
        self.assertIn("visual-experience-polish",visual)

    def test_frontmatter_and_body_contract(self):
        for item in self.registry.list_skills():
            loaded=self.registry.load_skill(item.name)
            self.assertTrue(loaded.content.startswith("---\nname: "))
            self.assertIn("## Workflow",loaded.content)

    def test_discovery_is_deterministic_and_bounded(self):
        a=self.registry.discover(["artificial_intelligence"],limit=6)
        b=self.registry.discover(["artificial_intelligence"],limit=6)
        self.assertEqual([x.name for x in a],[x.name for x in b])
        self.assertLessEqual(len(a),6)
        self.assertTrue(all("artificial_intelligence" in x.domain_ids for x in a))

    def test_multidomain_routing(self):
        result=self.registry.discover(["computer_vision","audio_ai"],limit=50)
        names={x.name for x in result}
        self.assertTrue({"multimodal-system-integration","audio-speech-processing","computer-vision-pipeline"}.issubset(names))

    def test_tag_filter_exact(self):
        self.assertEqual([x.name for x in self.registry.discover(tags=["quantization"])],["model-quantization"])

    def test_blocked_states_fail_closed(self):
        for state in ("NEEDS_CLARIFICATION","OUT_OF_TAXONOMY","BLOCKED_POLICY"):
            self.assertEqual(self.registry.discover(["artificial_intelligence"],resolution_status=state),())

    def test_provisional_requires_opt_in(self):
        self.assertEqual(self.registry.discover(["artificial_intelligence"],resolution_status="PROVISIONAL"),())
        self.assertTrue(self.registry.discover(["artificial_intelligence"],resolution_status="PROVISIONAL",allow_provisional=True))

    def test_model_capability_filter(self):
        found=self.registry.discover(["computer_vision"],available_model_capabilities=["text"],limit=50)
        self.assertNotIn("image-generation-control",{x.name for x in found})
        capable=self.registry.discover(["computer_vision"],available_model_capabilities=["text","vision","image_generation"],limit=50)
        self.assertIn("image-generation-control",{x.name for x in capable})

    def test_bundle_loads_selected_only(self):
        bundle=self.registry.build_bundle(["repository-audit","model-quantization"])
        self.assertEqual(bundle.status,"READY")
        self.assertEqual([x.metadata.name for x in bundle.skills],["repository-audit","model-quantization"])

    def test_bundle_omits_whole_skill_on_budget(self):
        source=self.registry.load_skill("repository-audit")
        bundle=self.registry.build_bundle(["repository-audit"],len(source.content)-1)
        self.assertEqual(bundle.status,"BUDGET_LIMITED")
        self.assertEqual(bundle.skills,())
        self.assertEqual(bundle.omitted_names,("repository-audit",))
        self.assertEqual(bundle.total_characters,0)

    def test_unknown_domain_rejected(self):
        with self.assertRaises(SkillRegistryError):
            self.registry.discover(["unknown-domain"])

    def test_modified_file_fails_hash(self):
        source=self.registry.load_skill("repository-audit")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); skills=root/".agents"/"skills"
            target=skills/"repository-audit";target.mkdir(parents=True)
            (target/"SKILL.md").write_text(source.content+"\nTampered\n",encoding="utf-8")
            tax=root/"experiments"/"prototypes";tax.mkdir(parents=True)
            (tax/"domain_taxonomy.json").write_text(self.registry.taxonomy_path.read_text(encoding="utf-8"),encoding="utf-8")
            manifest=json.loads(json.dumps(self.registry.manifest))
            manifest["skills"]=[next(x for x in manifest["skills"] if x["name"]=="repository-audit")]
            manifest["skill_count"]=1
            (skills/"registry.json").write_text(json.dumps(manifest),encoding="utf-8")
            altered=AgentSkillRegistry(root)
            with self.assertRaises(SkillRegistryError):
                altered.load_skill("repository-audit")

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);skills=root/".agents"/"skills"
            target=skills/"repository-audit";target.mkdir(parents=True)
            (target/"SKILL.md").write_text(self.registry.load_skill("repository-audit").content,encoding="utf-8")
            tax=root/"experiments"/"prototypes";tax.mkdir(parents=True)
            (tax/"domain_taxonomy.json").write_text(self.registry.taxonomy_path.read_text(encoding="utf-8"),encoding="utf-8")
            manifest=json.loads(json.dumps(self.registry.manifest))
            item=dict(next(x for x in manifest["skills"] if x["name"]=="repository-audit"))
            item["path"]="../outside/SKILL.md"
            manifest["skills"]=[item];manifest["skill_count"]=1
            (skills/"registry.json").write_text(json.dumps(manifest),encoding="utf-8")
            with self.assertRaises(SkillRegistryError):
                AgentSkillRegistry(root)

if __name__=="__main__":
    unittest.main()
