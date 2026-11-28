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

## Decisões ainda não tomadas
- Formato serializado definitivo.
- Banco e estratégia de transação.
- Modelo de concorrência e locks.
- Interface de plugins.
- Representação de artefatos grandes.
- Protocolo de comunicação entre processos.
