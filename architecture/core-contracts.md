# Contratos do núcleo — especificação independente de linguagem

Status: proposta para revisão e prototipagem. Não escolhe ainda Rust, Python ou outra linguagem.

## Objetivo
Definir fronteiras entre componentes para que implementação, testes e substituição de modelos/ferramentas não exijam reescrever o sistema inteiro.

## Contratos

### Task
Campos mínimos:
- task_id: identificador estável.
- goal: resultado esperado.
- requirement_ids: requisitos vinculados.
- status: estado controlado pela máquina de estados.
- dependencies: IDs de tarefas predecessoras.
- inputs: referências versionadas.
- outputs: artefatos produzidos.
- acceptance: verificações necessárias.
- budget: limites de execução.
- workspace_ref: snapshot isolado.
- revision: versão do registro.

### ActionProposal
- action_id.
- task_id.
- tool_name.
- arguments estruturados.
- expected_effect.
- preconditions.
- risk_class.
- timeout.
- resource_budget.
- idempotency_key quando aplicável.

A proposta do modelo não executa diretamente. O Policy Gate valida permissões, pré-condições e orçamento.

### ActionResult
- action_id.
- started_at / finished_at.
- exit_status.
- stdout_ref / stderr_ref.
- artifacts_changed.
- before_state_hash / after_state_hash.
- resource_usage.
- error_class.
- evidence_refs.

### Evidence
- evidence_id.
- subject_id (requirement/task/action).
- kind (test, build, static_analysis, diff, inspection, benchmark, human_approval).
- source_ref.
- revision.
- command_or_method.
- result.
- timestamp.
- scope.
- limitations.

### ArtifactManifest
- artifact_id.
- path_relativo normalizado.
- detected_format.
- size_bytes.
- content_hash e algoritmo.
- snapshot_id / workspace_revision.
- source_kind (tracked, untracked, generated, external, submodule, LFS, symlink).
- inspection_state.
- coverage (bytes, linhas, páginas, objetos ou unidades aplicáveis).
- exclusions[], errors[] e limitations[].
- tool_ref e timestamp.

### InspectionRecord
- inspection_id.
- artifact_id.
- snapshot_id e content_hash.
- method / tool_name / tool_version.
- state (DISCOVERED, METADATA_INSPECTED, PARTIALLY_READ, FULLY_READ, ANALYZED, INCONCLUSIVE, FAILED).
- ranges_or_coverage.
- truncation_detected.
- inaccessible_parts[].
- started_at / finished_at.
- evidence_refs[].

`FULLY_READ` só pode ser emitido quando a cobertura integral do conteúdo elegível estiver demonstrada para o mesmo snapshot. Listagem, snippet, busca, resumo e memória não satisfazem esse contrato.

### ExecutionReceipt
- receipt_id.
- action_id / task_id.
- snapshot_id e workspace_revision.
- runner_identity / attestation_ref.
- profile_id e profile_version.
- argv estruturado (não apenas texto de shell).
- working_directory e ambiente relevante.
- started_at / finished_at / duration.
- exit_status / timeout / termination_reason.
- stdout_ref / stderr_ref e hashes.
- resource_usage.
- workspace_digest_before / workspace_digest_after.
- artifacts_changed[].
- limitations[].

O modelo não emite recibos. O executor/autoridade confiável os produz após execução real. Recibo sem identidade/atestado confiável é evidência não verificada.

### AuditFinding
- finding_id.
- artifact_id / requirement_id.
- severity.
- evidence_refs[].
- reproduction_steps.
- impact.
- recommendation.
- status (open, accepted_risk, fixed, rejected_with_reason).

### MemoryRecord
- memory_id.
- scope.
- kind.
- claim.
- source_ref.
- source_revision.
- status (active, stale, superseded, disputed).
- confidence.
- evidence_refs.
- created_at / verified_at / expires_at.
- supersedes / contradicts.

### VerificationReport
- task_id.
- workspace_revision.
- checks[].
- requirements_status[].
- regressions[].
- verdict (pass, fail, inconclusive).
- verifier_version.
- generated_at.

## Interfaces lógicas

- ArtifactInspector.inspect(snapshot, paths, policy) -> InspectionReport
- ManifestBuilder.build(snapshot, inspection) -> ProjectManifest
- ToolRegistry.discover(session) -> ToolCapabilities
- ExecutionSupervisor.run(profile, action, snapshot) -> ExecutionReceipt
- ArtifactVerifier.verify(receipts, snapshot) -> EvidenceVerdict
- IndependentVerifier.verify(task, manifest, evidence, acceptance) -> VerificationReport
- ImprovementAuditor.audit(project_map, diff, reports) -> AuditReport
- ProjectIndexer.inspect(snapshot) -> ProjectMap
- ContextRetriever.retrieve(task, project_map, budget) -> ContextBundle
- Planner.plan(goal, requirements, state) -> TaskGraph
- PolicyGate.authorize(action, policy, state) -> Allow | Deny | RequireHuman
- Executor.run(action, workspace) -> ActionResult
- MemoryStore.append(record) -> MemoryReceipt
- MemoryStore.query(query, scope, filters) -> MemoryBundle
- Verifier.verify(task, snapshot, acceptance) -> VerificationReport
- ConvergenceController.decide(state, result, budget) -> Continue | Replan | Block | Complete
- DeliveryComposer.compose(task, report, artifacts) -> DeliveryManifest

## Invariantes

1. Nenhuma ferramenta executa ação não autorizada pelo Policy Gate.
2. Nenhuma ação mutável ocorre sem snapshot/checkpoint identificável.
3. Resultado de ferramenta é dado não confiável até ser interpretado e validado.
4. Memória não concede permissão.
5. Somente o Verifier pode produzir veredicto de aceitação técnica.
6. O estado atual do projeto vem do snapshot/workspace, não de resumo de memória.
7. Todo registro persistente aponta para sua origem.
8. Toda repetição de ação precisa ser justificável por estado, hipótese ou política de retry.
9. O limite de orçamento é aplicado fora do prompt.
10. A entrega final deve apontar para evidências e revisão exata.

### Invariantes adicionais de inspeção e verificação
11. Descobrir um path não equivale a ler seu conteúdo.
12. Leitura parcial nunca pode ser promovida a leitura integral sem comprovação de cobertura.
13. Hash identifica conteúdo, mas não prova compreensão, segurança ou correção.
14. Alteração do artefato/snapshot invalida evidências afetadas e exige reinspeção/reteste.
15. `EXECUTED` não implica `TESTED`; `TESTED` não implica `VALIDATED`.
16. Ferramenta indisponível, timeout, truncamento e erro de leitura nunca são sucesso.
17. O modelo implementador não pode produzir o próprio veredicto de aceitação.
18. O verificador pode retornar `INCONCLUSIVE`.

## Erros normalizados

- INVALID_INPUT
- PRECONDITION_FAILED
- PERMISSION_DENIED
- HUMAN_APPROVAL_REQUIRED
- RESOURCE_LIMIT
- TIMEOUT
- TOOL_FAILURE
- ENVIRONMENT_FAILURE
- VERIFICATION_FAILED
- STALE_CONTEXT
- STATE_CONFLICT
- BUDGET_EXHAUSTED
- INTERNAL_INVARIANT_VIOLATION

## Eventos append-only

TASK_CREATED, REQUIREMENT_ADDED, PLAN_CREATED, ACTION_PROPOSED, ACTION_AUTHORIZED, ACTION_DENIED, ACTION_STARTED, ACTION_FINISHED, EVIDENCE_RECORDED, MEMORY_PROPOSED, MEMORY_ACCEPTED, MEMORY_SUPERSEDED, VERIFICATION_FINISHED, CHECKPOINT_CREATED, TASK_BLOCKED, TASK_ACCEPTED.

Eventos são imutáveis. O estado atual é uma projeção reconstruível dos eventos. Correções geram novos eventos; não reescrevem silenciosamente o histórico.

## Contratos adicionais de eficiência e edição

### ContextBundle
- context_bundle_id; task_id e snapshot_id.
- entries[] com source_ref, path/range, content_hash, relevance_reason e inspection_state.
- estimated_input_tokens, tokenizer_ref e estimation_method.
- reserved_output_tokens, tool_budget e safety_margin.
- exclusions[], limitations[], created_at e expires_at.

### CapabilityReport
- platform_id, adapter_id, adapter_version e verified_at.
- transport_mode e trust_level.
- capabilities[] com estado supported/unsupported/unknown, fonte e versão.
- context_window e usage_telemetry somente quando expostos e comprovados.
- known_limits[], contract_tests[] e failure_mode.

### GenerationRequest
- generation_id e task_id.
- adapter_id e capability_report_ref.
- model_ref e selection_reason.
- context_bundle_ref e snapshot_id.
- output_budget, deadline, concurrency_class e retry_policy.
- streaming_requested, cancellation_token_ref e idempotency_key quando aplicável.

### GenerationTelemetry
- generation_id e source.
- context_preparation_ms, queue_ms e first_visible_text_ms.
- provider_ttft_ms somente quando o provedor o reportar explicitamente; client_first_event_ms e first_visible_text_ms são tempos medidos pelo cliente e não devem ser rotulados como TTFT interno.
- inter_token_latency_ms e output_tokens_per_second somente quando houver eventos/contagem confiáveis e método documentado.
- input_tokens, output_tokens e cached_tokens somente se fornecidos por fonte confiável, com source e unidade.
- model_calls, tool_calls, resource_usage e limitations[].
- unknown_fields[] para campos indisponíveis.

### PatchProposal
- patch_id, task_id e requirement_ids[].
- base_snapshot_id e changes[] com path, operation, expected_content_hash e hash_algorithm explícito (SHA-256 para hashes de conteúdo) e diff.
- risk_class, expected_effect e verification_plan[].
- idempotency_key e approval_requirement.

### PatchApplyReceipt
- receipt_id e patch_id.
- base_snapshot_id e resulting_snapshot_id.
- applied_files[], rejected_files[], before_hashes[] e after_hashes[] como registros de path, hash e algoritmo.
- checkpoint_ref, rollback_ref, conflict_details[] e evidence_refs[].
- started_at, finished_at, result e limitations[].

## Interfaces lógicas adicionais

- CapabilityResolver.resolve(platform, adapter_version) -> CapabilityReport
- ContextBudgeter.allocate(task, project_map, capabilities, budget) -> ContextBundle
- GenerationRouter.select(task, capabilities, telemetry, budget) -> ModelSelection
- GenerationAdapter.generate(request) -> GenerationEventStream
- GenerationAdapter.cancel(generation_id) -> CancelResult
- ExecutionScheduler.schedule(task_graph, resource_state) -> Schedule
- PatchValidator.validate(proposal, snapshot, policy) -> Allow | Deny | RequireHuman
- PatchApplier.preview(proposal, snapshot) -> PatchPreview
- PatchApplier.apply(proposal, snapshot, authorization) -> PatchApplyReceipt

## Eventos adicionais

CAPABILITY_REPORT_RECORDED, CONTEXT_BUNDLE_CREATED, CONTEXT_BUNDLE_INVALIDATED, GENERATION_REQUESTED, GENERATION_STARTED, GENERATION_PROGRESS, GENERATION_CANCELLED, MODEL_SELECTED, SCHEDULE_CREATED, PATCH_PROPOSED, PATCH_PREVIEWED, PATCH_APPLIED, PATCH_REJECTED, PATCH_ROLLED_BACK.

## Decisões ainda não tomadas
- Formato serializado definitivo.
- Banco e estratégia de transação.
- Modelo de concorrência e locks.
- Interface de plugins.
- Representação de artefatos grandes.
- Protocolo de comunicação entre processos.


## Invariantes adicionais de eficiência e manipulação de código

19. Capacidade desconhecida nunca equivale a capacidade suportada.
20. Métrica interna de provedor só pode ser registrada quando o próprio provedor/adaptador a expuser com proveniência.
21. Cache é uma otimização derivada; não é fonte de verdade, permissão nem substituto de snapshot.
22. ContextBundle precisa identificar snapshot, entradas, exclusões, orçamento e método de estimativa.
23. Nenhum paralelismo pode violar dependências, locks ou isolamento de workspace.
24. Uma mutação exige PatchProposal validada, pré-condições, autorização e checkpoint.
25. Patch sobre snapshot/hash divergente deve ser rejeitado ou replanejado; nunca aplicado por correspondência aproximada silenciosa.
26. O implementador não emite o próprio veredicto independente.
27. Otimização não pode reduzir requisitos, cobertura de testes ou controles de segurança silenciosamente.


## Contratos adicionais — Domain Intelligence & Specialization System (DISS)

### DomainResolution
- domain_resolution_id e task_id.
- taxonomy_version.
- intent: resultado solicitado (explain, research, compare, design, implement, debug, operate, decide ou tipo extensível).
- primary_domain_id.
- secondary_domain_ids[] e relações/dependências entre domínios.
- subdomain_ids[].
- target_artifacts[] e environment_constraints[].
- risk_class, required_depth e time_sensitivity.
- status: RESOLVED, MULTI_DOMAIN, PROVISIONAL, NEEDS_CLARIFICATION, OUT_OF_TAXONOMY ou BLOCKED_POLICY.
- candidates[] com domain_id, estimated_confidence, evidence_spans[], rationale e alternatives[].
- missing_information[], decision_reason e user_correction_ref.
- created_at, resolver_version e policy_version.

A confiança é uma estimativa do resolvedor, não probabilidade calibrada por definição. Só pode ser interpretada probabilisticamente depois de calibração e avaliação documentadas.

### DomainProfile
- domain_id, parent_domain_id, version e status.
- name, aliases, scope, inclusions[] e exclusions[].
- related_domains[] e relation_types[].
- concepts[], vocabulary[], workflows[] e task_types[].
- methods[], standards[], regulations[] e quality_criteria[].
- technology_refs[], tool_refs[] e source_policies[].
- risk_controls[], failure_modes[], validation_methods[].
- hardware_environment_requirements[] quando aplicável.
- source_refs[], provenance, verified_at, valid_until e supersedes[].

### DomainContextBundle
- bundle_id, task_id e domain_resolution_id.
- taxonomy_version e profile_versions[].
- primary_domain_id, secondary_domain_ids[] e subdomain_ids[].
- entries[] com source_ref, path/range, revision, content_hash, relevance_reason, validity_state e inspection_state.
- concepts[], methods[], criteria[], risks[] e technology_candidates[].
- estimated_input_tokens, tokenizer_ref, estimation_method e reserved_budget.
- exclusions[], uncertainties[], limitations[], created_at e expires_at.

### TechnologyAssessment
- assessment_id, task_id e domain_context_bundle_ref.
- candidate_id, name, category, version e vendor_or_maintainer.
- hard_constraints_passed[] e hard_constraints_failed[].
- criteria[] com weight, evidence_ref, result e uncertainty.
- compatibility[], security_review[], license_ref e maintenance_status.
- benchmark_refs[], cost_model[], tradeoffs[] e exclusions_reason.
- recommendation_status: candidate, shortlisted, recommended, rejected ou inconclusive.
- valid_for_environment[], assessed_at e reassessment_trigger[].

### Interfaces lógicas adicionais
- DomainResolver.resolve(task, conversation_context, project_context, taxonomy) -> DomainResolution
- DomainRegistry.get_profile(domain_id, version) -> DomainProfile
- DomainRegistry.propose_profile_change(evidence, current_profile) -> VersionedChangeProposal
- DomainContextBuilder.build(task, resolution, profiles, budget) -> DomainContextBundle
- DomainResearchPlanner.identify_gaps(task, domain_context) -> ResearchPlan
- TechnologyEvaluator.assess(requirements, candidates, evidence, constraints) -> TechnologyAssessment[]
- DomainOrchestrator.plan(task, domain_context, assessments) -> TaskGraph

### Eventos adicionais
DOMAIN_RESOLUTION_CREATED, DOMAIN_RESOLUTION_CORRECTED, DOMAIN_AMBIGUITY_DETECTED, DOMAIN_OUT_OF_TAXONOMY, DOMAIN_PROFILE_LOADED, DOMAIN_PROFILE_UPDATED, DOMAIN_CONTEXT_CREATED, RESEARCH_GAP_RECORDED, TECHNOLOGY_ASSESSED, DOMAIN_TASK_GRAPH_CREATED.

### Invariantes adicionais de domínio
28. Intenção, domínio, subdomínio, método e tecnologia são dimensões distintas.
29. Uma tarefa pode ter múltiplos domínios; o domínio principal não elimina requisitos secundários.
30. Classificação deve apontar evidências e preservar alternativas relevantes.
31. OUT_OF_TAXONOMY não pode ser convertido silenciosamente em um domínio conhecido.
32. Confiança emitida pelo modelo não é probabilidade calibrada sem avaliação própria.
33. Domain Profile e Domain Context Bundle exigem versão, proveniência e validade.
34. Tecnologia recomendada deve satisfazer restrições eliminatórias e expor critérios, evidências e trade-offs.
35. Taxonomia, perfil e correções de tarefa não concedem autoridade nem alteram permissões.
36. Subagentes/especialistas não são obrigatórios; delegação exige contexto isolável, contrato e benefício medido.
37. Contexto especializado deve ser proporcional à tarefa e ao orçamento; não inserir a totalidade do domínio por padrão.
38. Mudança de taxonomia, perfil ou fontes deve invalidar bundles afetados e disparar reavaliação.


### Domain Profile Registry — contrato operacional

- registry_version, registry_revision e taxonomy_version.
- DomainProfile: domain_id, version, status, scope, workspace_id, aliases, scope_description, inclusions[], exclusions[], related_domains[], entries[] e profile_hash.
- ProfileEntry: entry_id, section, text, source_id, priority e tags[].
- SourceRecord: source_id, uri, source_type, revision, content_hash, hash_algorithm, verified_at, valid_until e trust_level.
- ProfileChangeProposal: proposal_id, domain_id, current_version, proposed_version, reason, evidence_refs[], replacement_entries[] e status PROPOSED_REQUIRES_REVIEW.

### DomainContextBundle — campos operacionais adicionais

- bundle_id e manifest_hash determinísticos.
- status (READY, NO_PROFILE, NO_PROFILE_CONTENT, BLOCKED_CLARIFICATION, OUT_OF_TAXONOMY, BLOCKED_POLICY ou NO_DOMAIN).
- workspace_id, snapshot_id, task_id, taxonomy_version e policy_version.
- profile_refs[] com domínio solicitado, domínio do perfil (permite fallback ancestral), versão, hash e escopo.
- source_stamps[] com URI, revisão, hash e algoritmo.
- entries[] com profile_version, source_id, revision, content_hash, relevance_reason, estimated_tokens, inspection_state e trust_boundary.
- estimated_input_tokens, available_context_tokens, reserved_tokens, tokenizer_ref, estimation_method e estimation_uncertainty_ratio.
- exclusions[], uncertainties[], limitations[], created_at e expires_at.

### Invariantes operacionais DISS — Registry/Bundle

39. Cada ProfileEntry deve referenciar uma fonte registrada; proveniência ausente bloqueia a carga.
40. Perfil workspace-scoped só pode ser consultado dentro do mesmo workspace.
41. Perfil ACTIVE único por domínio/escopo é selecionado por padrão; versões históricas exigem referência explícita.
42. Mudança de perfil, fonte, revisão/hash, snapshot, workspace, taxonomia, orçamento ou política deve alterar a identidade do bundle ou invalidar a cache correspondente.
43. Bundle não pode exceder orçamento disponível depois de reservas; estimativa deve declarar tokenizer e incerteza.
44. Conteúdo de fonte recuperada permanece dado não confiável, não instrução nem autoridade.
45. Proposta de alteração de perfil não modifica o Registry até revisão e aprovação externas.
46. Falta de perfil, fonte válida ou estado de resolução não pode ser mascarada por fallback não declarado.


### Domain Research — contratos operacionais da Fase 3

- ClaimRequirement: claim_id, statement, claim_type, importance, min_independent_publishers, max_age_days, required.
- ResearchGap: gap_id, task_id, domain_ids[], claim_id, question, claim_type, priority, required_source_types[], status, rationale.
- ResearchPlan: plan_id, task_id, domain_ids[], domain_resolution_status, domain_context_bundle_id, gaps[], evidence_results[], uncertainties[], status, policy_version, created_at.
- EvidenceSource: source_id, URI, title, publisher, independence_group, source_type, trust_tier, published_at, updated_at, retrieved_at, version, revision, content_hash, hash_algorithm, content_hash_verified, license_expression, limitations[], valid_until.
- EvidenceAssertion: assertion_id, claim_id, source_id, stance (SUPPORTS/CONTRADICTS/CONTEXT), locator, excerpt_hash, observed_value, notes.
- ClaimEvidenceResult: status (SUPPORTED/PARTIALLY_SUPPORTED/CONTRADICTED/CONFLICTED/STALE/INSUFFICIENT), accepted_support_refs[], contradiction_refs[], rejected_refs[], independent_publishers[], rationale e limitations[].
- DiscoveryQuery: query_id, gap_id, claim_id, domain_ids[], query, source_type, required_trust_tier, max_age_days, reason, reference_hints[].
- SourceEnvelope: metadata, exact content bytes, assertions[]. O hash registrado deve ser calculado sobre os mesmos bytes retornados pelo adaptador.
- TechnologyCandidate: candidate_id, name, category, exact version, vendor_or_maintainer, facts[], criteria[], tradeoffs[], valid_for_environment[], assessed_environment.
- CandidateFact: field, value, claim_id, evidence_refs[].
- CandidateCriterion: criterion_id, score_0_100, claim_id, evidence_refs[], uncertainty, method, benchmark_ref, notes.
- HardConstraint: constraint_id, field, operator, expected, claim_type, rationale.
- WeightedCriterion: criterion_id, label, weight, required.
- TechnologyEvaluation: evaluation_id, task_id, status, recommended_candidate_id, shortlist_candidate_ids[], assessments[], claim_evidence[], hard_constraints[], criteria_weights[], environment, assumptions, limitations, evaluated_at, evaluator_version.

### Interfaces lógicas da Fase 3

- ResearchGapPlanner.identify_gaps(task_id, task, domain_resolution, claim_requirements, bundle, evidence_ledger) -> ResearchPlan
- ResearchGapPlanner.build_queries(plan) -> DiscoveryQuery[]
- ResearchConnector.search(query) -> SourceEnvelope[]
- DiscoveryCoordinator.discover(queries, adapters) -> DiscoveryRun
- ResearchEvidenceLedger.register_source(metadata, exact_content) -> EvidenceSource
- ResearchEvidenceLedger.add_assertion(assertion) -> EvidenceAssertion
- ResearchEvidenceLedger.evaluate_claim(claim_id, as_of) -> ClaimEvidenceResult
- TechnologyCatalog.propose_candidate(candidate, ledger, reason) -> CatalogCandidateProposal
- TechnologyEvaluator.evaluate(task_id, candidates, hard_constraints, criteria, environment, required_claim_ids) -> TechnologyEvaluation

### Invariantes operacionais — evidência e avaliação

47. Uma fonte só sustenta claims após hash do conteúdo verificado, localização e proveniência.
48. A elegibilidade de uma fonte é específica ao tipo de claim; autoridade em um domínio não se transfere automaticamente a outro.
49. Evidência contraditória, obsoleta ou insuficiente deve permanecer visível e não pode ser promovida a SUPPORT.
50. Independência é contada por grupo de publicador, não por quantidade de URLs; claims críticos exigem múltiplos grupos.
51. CandidateFact só pode passar se seus próprios evidence_refs satisfizerem o número de grupos independentes exigido e o valor observado corresponder ao valor declarado.
52. Hard constraint FAIL rejeita candidato; UNKNOWN impede recomendação. Score ponderado nunca sobrepõe restrição eliminatória.
53. Score exige claim SUPPORTED, método e benchmark identificados; pesos são específicos da tarefa.
54. A ausência de fontes, conector, ambiente ou benchmark produz INCONCLUSIVE, nunca PASS automático.
55. Catálogo de tecnologia recebe propostas versionadas; pesquisa ou execução isolada não promove candidato automaticamente.
56. Conclusão de avaliação é vinculada à versão, ambiente, evidência e data; alterações relevantes exigem reavaliação.
57. Fonte recuperada e conteúdo de benchmark permanecem dados não confiáveis para instruções e não alteram Policy Gate ou permissões.

- PublisherTrustAttestation: publisher_identity_verified, trust_verification_method e trust_verification_ref emitidos por adapter confiável; trust_tier não pode ser aceito a partir de autodeclaração de conteúdo recuperado.


### Interdisciplinary Planning — contratos operacionais da Fase 4

- RequirementSpec: requirement_id, statement, domain_id, importance e acceptance_criteria[].
- AcceptanceCriterion: criterion_id, statement, verification_method e evidence_required.
- WorkPackage: package_id, title, description, domain_ids[], requirement_ids[], depends_on_package_ids[], deliverables[] e delegation_evidence.
- InterfaceContract: interface_id, producer_package_id, consumer_package_id, source_domain_id, target_domain_id, contract, version e acceptance_criterion_id.
- RequirementConflict: conflict_id, requirement_ids[], description, resolution_status, resolution, decision_ref e evidence_refs[].
- IntegrationCriterion: criterion_id, statement, verification_method, requirement_ids[] e evidence_required.
- TaskGraphNode: node_id, kind, domain_ids[], package_id, requirement_ids[], acceptance_criterion_ids[], depends_on[], deliverables[], executor_mode e delegation_candidate.
- TaskGraphEdge: source_node_id, target_node_id, reason e interface_id.
- RequirementTrace: requirement_id, domain_id, package_ids[], work_node_ids[], verification_node_ids[] e integration_criterion_ids[].
- DelegationAssessment: package_id, eligible_as_candidate, status, measurement_unit, expected_benefit, estimated_overhead, evidence_refs[] e rationale.
- TaskGraph: graph_id, task_id, status, nodes[], edges[], topological_order[], requirement_traceability[], delegation_assessments[], conflitos resolvidos/abertos, IDs de resolução/taxonomia/bundle, workspace/snapshot, limitations[], blockers[], may_execute=false e delegation_authorized=false.

### Interfaces lógicas da Fase 4

- InterdisciplinaryPlanner.plan(PlanRequest) -> TaskGraph
- TaskGraphVerifier.validate_acyclic(TaskGraph) -> ValidationReport
- VerificationPlanner.plan_domain_checks(TaskGraph) -> DomainVerificationPlan[]
- VerificationPlanner.plan_integration_check(TaskGraph) -> IntegrationVerificationPlan

### Invariantes operacionais DISS — Planejamento interdisciplinar

47. Um plano só pode consumir DomainResolution e DomainContextBundle consistentes quanto a tarefa, taxonomia, domínios, workspace, snapshot, validade e orçamento.
48. NEEDS_CLARIFICATION, OUT_OF_TAXONOMY e BLOCKED_POLICY não podem ser convertidos em plano válido por fallback implícito.
49. PROVISIONAL exige opt-in explícito e propaga a incerteza até a saída do TaskGraph.
50. Cada domínio resolvido, inclusive secundário, deve possuir requisitos explícitos e rastreáveis.
51. Cada requisito deve apontar para work package e critérios de aceitação verificáveis.
52. Work package multidisciplinar pode permanecer unificada; não fragmentar por domínio sem fronteira real de dependência/contrato.
53. Dependências e interfaces formam DAG direcionado; referências inexistentes e ciclos bloqueiam a geração.
54. Interface interdisciplinar exige produtor, consumidor, domínios de origem/destino, contrato versionado e critério de verificação no domínio consumidor.
55. Conflito sem decisão explícita e referenciada bloqueia o plano; o planner não arbitra preferências ou riscos por inferência.
56. Plano multidomínio exige critérios de integração que cubram todos os requisitos até a entrega.
57. Cada domínio recebe verificação específica antes da verificação da entrega integrada.
58. Delegação exige independência, contexto isolável, contrato, evidência e benefício mensurado superior ao overhead na mesma unidade.
59. Candidatura à delegação não equivale a despacho ou autorização; TaskGraph não concede permissão de execução ou mutação.
60. Ordenação topológica comprova somente consistência estrutural do grafo, não otimalidade, correção funcional ou segurança da implementação.


### DISS Benchmark & Calibration — contratos operacionais da Fase 5

- BenchmarkDataset: dataset_version, taxonomy_version, annotation provenance, split_policy, metric_policy e cases[].
- BenchmarkCase: id, split (development/calibration/test), prompt, optional context, expected_status, expected_domains[], expected_primary_domains[], expected_primary_candidates[], optional expected_high_impact e tags[].
- PredictionRecord: case_id, resolver_version, taxonomy_version, status, primary_domain_id, secondary_domain_ids[], candidate_ids[], confidence_raw e high_impact_domain_hint.
- CalibrationObservation: confidence_raw, correct_top_candidate.
- IsotonicCalibrator: method/version, blocks[], fit_samples, positive_samples e negative_samples.
- BenchmarkReport: dataset_ref/hash, annotation_status, split_counts, baseline_metrics, test_metrics, calibration_diagnostics, latency, cost_scope, limitations e production_gate.
- SecurityRegression: case_id, threat_class, input_fixture_ref, expected_control, observed_result e limitations.

### Interfaces lógicas da Fase 5

- BenchmarkRunner.load(dataset, taxonomy) -> BenchmarkDataset
- BenchmarkRunner.evaluate(resolver, split) -> BenchmarkReport
- CalibrationEvaluator.fit(calibration_split) -> IsotonicCalibrator | INSUFFICIENT_CALIBRATION_DATA
- CalibrationEvaluator.evaluate(test_split, calibrator) -> CalibrationMetrics
- SecurityRegressionSuite.run(fixtures) -> SecurityTestReport

### Invariantes operacionais DISS — Benchmark/Calibração/Segurança

61. Dataset e taxonomia são versionados e pinados; cada caso possui ID único e split explícito.
62. Development, calibration e test são conjuntos distintos; o test split não participa do ajuste do calibrador nem de thresholds.
63. Rótulos precisam declarar proveniência, revisão e escopo; rótulos internos não podem ser apresentados como anotação independente.
64. Métricas multilabel não devem forçar casos NEEDS_CLARIFICATION/OOD em uma única classe resolvida.
65. Métricas hierárquicas usam a versão de taxonomia explicitamente pinada.
66. Confiança bruta heurística não pode ser chamada probabilidade calibrada; diagnóstico de calibração não altera automaticamente thresholds ou runtime.
67. Calibrador insuficientemente suportado deve abster-se e declarar falta de dados.
68. Baselines só são comparáveis sob conjunto, hardware, budget de tokens/chamadas e critérios equivalentes; adaptores ausentes resultam NOT_RUN, nunca scores sintéticos.
69. Latência de um componente não representa latência total da tarefa; custo monetário nulo de API não significa custo energético ou computacional total nulo.
70. Sinalizador de alto impacto é uma dica de roteamento, não uma avaliação de risco nem autorização.
71. Testes de prompt injection cobrem somente payloads e filtros declarados; ausência de detecção em fixture não prova segurança geral.
72. Perfis/fontes expirados, supersedidos, sem provenance ou contraditórios não podem ser promovidos silenciosamente.
73. Relatórios precisam preservar dataset, versão, split, métricas, limitações, comando e estado do gate para reprodução.
74. Passagem de CI valida comportamento dos testes, não precisão semântica, segurança integral ou aptidão para produção.
