import json
from pathlib import Path
import tempfile
import unittest

from domain_resolver import DomainResolver, ResolutionStatus, TaxonomyError, load_taxonomy


class DomainResolverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resolver = DomainResolver()

    def test_frontend_resolves(self):
        result = self.resolver.resolve("Corrija o espaçamento do menu lateral em meu site.")
        self.assertEqual(result.primary_domain_id, "frontend")
        self.assertEqual(result.status, ResolutionStatus.RESOLVED)
        self.assertEqual(result.intent, "debug")

    def test_3d_generation_is_multidomain(self):
        prompt = "Quero gerar modelos 3D localmente, com requisitos mínimos de CPU, RAM e VRAM, e instalar no meu aplicativo."
        result = self.resolver.resolve(prompt)
        self.assertEqual(result.primary_domain_id, "three_d_generation")
        self.assertEqual(result.status, ResolutionStatus.MULTI_DOMAIN)
        self.assertIn("hardware_computing", result.secondary_domain_ids)
        self.assertIn("software_engineering", result.secondary_domain_ids)

    def test_audio_ai_and_compilation_is_multidomain(self):
        result = self.resolver.resolve("Instale uma IA de voz e otimize a compilação no meu computador.")
        self.assertEqual(result.primary_domain_id, "audio_ai")
        self.assertEqual(result.status, ResolutionStatus.MULTI_DOMAIN)
        self.assertIn("software_engineering", result.secondary_domain_ids)

    def test_database_request_resolves(self):
        result = self.resolver.resolve("Analise esta consulta SQL lenta e proponha a melhor correção para PostgreSQL.")
        self.assertEqual(result.primary_domain_id, "databases")
        self.assertEqual(result.status, ResolutionStatus.RESOLVED)

    def test_industrial_domain_sets_high_impact_hint(self):
        result = self.resolver.resolve("Quero controlar uma esteira industrial com sensores, motor e parada de emergência.")
        self.assertEqual(result.primary_domain_id, "industrial_automation")
        self.assertTrue(result.high_impact_domain)
        self.assertEqual(result.risk_class, "UNASSESSED")

    def test_marketing_is_not_confused_with_app_development(self):
        result = self.resolver.resolve("Monte uma campanha de marketing para divulgar meu aplicativo para criadores de conteúdo.")
        self.assertEqual(result.primary_domain_id, "marketing")
        self.assertEqual(result.status, ResolutionStatus.RESOLVED)

    def test_health_topic_is_high_impact(self):
        result = self.resolver.resolve("Qual é a melhor forma de tratar este sintoma?")
        self.assertEqual(result.primary_domain_id, "health_sciences")
        self.assertTrue(result.high_impact_domain)

    def test_finance_and_law_are_both_preserved(self):
        result = self.resolver.resolve("Preciso de ajuda com uma análise financeira e um contrato jurídico.")
        self.assertEqual(result.status, ResolutionStatus.MULTI_DOMAIN)
        self.assertEqual({result.primary_domain_id, *result.secondary_domain_ids},
                         {"finance_economics", "law_compliance"})

    def test_out_of_taxonomy_is_not_forced_into_a_known_domain(self):
        result = self.resolver.resolve("Faça uma análise paleográfica do alfabeto glagolítico em manuscritos eslavos medievais.")
        self.assertEqual(result.status, ResolutionStatus.OUT_OF_TAXONOMY)
        self.assertIsNone(result.primary_domain_id)

    def test_weak_signal_is_provisional(self):
        result = self.resolver.resolve("Preciso lidar com um layout.")
        self.assertEqual(result.status, ResolutionStatus.PROVISIONAL)

    def test_competing_domains_require_clarification(self):
        result = self.resolver.resolve("Quero decidir entre frontend e backend; ainda não sei qual camada precisa mudar.")
        self.assertEqual(result.status, ResolutionStatus.NEEDS_CLARIFICATION)
        self.assertIsNone(result.primary_domain_id)
        self.assertEqual({x.domain_id for x in result.candidates[:2]}, {"frontend", "backend"})

    def test_context_resolves_elliptical_follow_up(self):
        result = self.resolver.resolve(
            "Como otimizo isso?",
            conversation_context="Estou trabalhando com uma consulta SQL no PostgreSQL e um plano de execução lento.",
        )
        self.assertEqual(result.primary_domain_id, "databases")
        self.assertTrue(result.candidates[0].evidence_spans)
        self.assertEqual(result.candidates[0].evidence_spans[0].source, "conversation_context")

    def test_explicit_prompt_outranks_unrelated_old_context(self):
        result = self.resolver.resolve(
            "Analise esta consulta SQL para PostgreSQL.",
            conversation_context="Estamos planejando uma campanha de marketing para Instagram.",
        )
        self.assertEqual(result.primary_domain_id, "databases")
        self.assertNotIn("marketing", {x.domain_id for x in result.candidates})

    def test_evidence_offsets_match_original_accented_text(self):
        prompt = "Quero análise de computação gráfica e geração 3D."
        result = self.resolver.resolve(prompt)
        spans = [span for candidate in result.candidates for span in candidate.evidence_spans]
        self.assertTrue(any("computação gráfica" in span.matched_text for span in spans))
        for span in spans:
            self.assertEqual(prompt[span.start:span.end], span.matched_text)

    def test_user_correction_is_scoped_to_current_task(self):
        original = self.resolver.resolve("Crie uma interface para meu site.")
        corrected = self.resolver.correct(original, "graphic_design")
        self.assertEqual(corrected.primary_domain_id, "graphic_design")
        self.assertEqual(corrected.status, ResolutionStatus.RESOLVED)
        self.assertEqual(corrected.correction_event.scope, "current_task_only")
        again = self.resolver.resolve("Crie uma interface para meu site.")
        self.assertEqual(again.primary_domain_id, original.primary_domain_id)

    def test_correction_rejects_unknown_domain(self):
        original = self.resolver.resolve("Crie uma interface para meu site.")
        with self.assertRaises(KeyError):
            self.resolver.correct(original, "unknown_domain")

    def test_request_metadata_captures_artifact_and_constraints(self):
        result = self.resolver.resolve("Quero gerar modelos 3D localmente, usando CPU, RAM, GPU e VRAM, e instalar no meu aplicativo.")
        self.assertIn("3d_model", result.target_artifacts)
        self.assertIn("application", result.target_artifacts)
        self.assertTrue({"cpu", "ram", "gpu", "vram", "local_execution"}.issubset(
            set(result.environment_constraints)
        ))
        self.assertEqual(result.required_depth, "EXECUTION")

    def test_depth_and_time_sensitivity_are_hints(self):
        deep = self.resolver.resolve("Faça uma pesquisa aprofundada sobre PostgreSQL atualizado.")
        direct = self.resolver.resolve("Resuma brevemente esta consulta SQL.")
        self.assertEqual(deep.required_depth, "DEEP")
        self.assertEqual(deep.time_sensitivity, "CURRENT")
        self.assertEqual(direct.required_depth, "DIRECT")
        self.assertEqual(direct.primary_domain_id, "databases")

    def test_parent_retains_matched_subdomain(self):
        result = self.resolver.resolve("Quero discutir engenharia de software e um menu lateral.")
        self.assertEqual(result.primary_domain_id, "software_engineering")
        self.assertIn("frontend", result.subdomain_ids)

    def test_taxonomy_aliases_are_used(self):
        result = self.resolver.resolve("Preciso de uma solução para front end.")
        self.assertEqual(result.primary_domain_id, "frontend")

    def test_interface_and_website_resolve_frontend(self):
        result = self.resolver.resolve("Crie uma interface para meu site.")
        self.assertEqual(result.primary_domain_id, "frontend")

    def test_short_tokens_do_not_match_inside_other_words(self):
        result = self.resolver.resolve("Explique o capital social da empresa.")
        self.assertNotIn("backend", {x.domain_id for x in result.candidates})

    def test_biology_is_not_mislabeled_as_health(self):
        result = self.resolver.resolve("Compare métodos de sequenciamento genético e expressão gênica.")
        ids = {x.domain_id for x in result.candidates}
        self.assertIn("biology_biotech", ids)
        self.assertNotIn("health_sciences", ids)

    def test_confidence_is_not_claimed_as_calibrated(self):
        result = self.resolver.resolve("Corrija o espaçamento do menu lateral em meu site.")
        self.assertFalse(result.confidence_calibrated)
        self.assertTrue(all(0 <= x.estimated_confidence <= 1 for x in result.candidates))

    def test_resolution_and_task_ids_are_stable_and_scoped(self):
        one = self.resolver.resolve("Explique PostgreSQL.", task_id="TASK-1")
        one_again = self.resolver.resolve("Explique PostgreSQL.", task_id="TASK-1")
        two = self.resolver.resolve("Explique PostgreSQL.", task_id="TASK-2")
        self.assertEqual(one.domain_resolution_id, one_again.domain_resolution_id)
        self.assertNotEqual(one.domain_resolution_id, two.domain_resolution_id)
        self.assertEqual(one.task_id, "TASK-1")

    def test_result_serializes_to_json(self):
        result = self.resolver.resolve("Explique machine learning e fine tuning.")
        payload = result.to_dict()
        self.assertEqual(payload["status"], result.status.value)
        json.dumps(payload, ensure_ascii=False)

    def test_empty_prompt_is_rejected(self):
        with self.assertRaises(ValueError):
            self.resolver.resolve("   ")

    def test_context_must_be_a_string(self):
        with self.assertRaises(TypeError):
            self.resolver.resolve("prompt", conversation_context=None)


class TaxonomyValidationTests(unittest.TestCase):
    def _load_bad_taxonomy(self, domains):
        payload = {"version": "test", "domains": domains}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "taxonomy.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(TaxonomyError):
                load_taxonomy(path)


    def test_duplicate_normalized_signals_are_not_double_counted(self):
        payload = {
            "version": "test",
            "domains": [{
                "domain_id": "sample", "name": "Sample", "parent_domain_id": None,
                "signals": [
                    {"phrase": "fine tuning", "weight": 2.0},
                    {"phrase": "fine-tuning", "weight": 3.0},
                ],
            }],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "taxonomy.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            resolver = DomainResolver(path)
            result = resolver.resolve("Preciso de fine-tuning.")
            self.assertEqual(result.candidates[0].rank_score, 2.2)

    def test_unknown_parent_is_rejected(self):
        self._load_bad_taxonomy([{
            "domain_id": "child", "name": "Child", "parent_domain_id": "missing",
            "signals": [{"phrase": "child", "weight": 1.0}],
        }])

    def test_duplicate_domain_id_is_rejected(self):
        self._load_bad_taxonomy([
            {"domain_id": "same", "name": "A", "signals": [{"phrase": "alpha"}]},
            {"domain_id": "same", "name": "B", "signals": [{"phrase": "beta"}]},
        ])

    def test_taxonomy_cycle_is_rejected(self):
        self._load_bad_taxonomy([
            {"domain_id": "a", "name": "A", "parent_domain_id": "b", "signals": [{"phrase": "alpha"}]},
            {"domain_id": "b", "name": "B", "parent_domain_id": "a", "signals": [{"phrase": "beta"}]},
        ])


if __name__ == "__main__":
    unittest.main()
