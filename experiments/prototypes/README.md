# Loop Guard prototype

This is a small, provider-independent executable specification. It does not call an LLM and does not execute shell commands.

## Run

From this directory:

    python -m unittest -v

## Implemented behavior

- Canonical action signatures based on tool, operation, structured arguments, target and relevant pre-state hash.
- Failure signatures based on exit code, normalized error class and conservatively normalized diagnostic text.
- A repeated failed action on the same relevant state requires a strategy change, even if the diagnostic wording changes.
- A small allowlist permits one retry for selected transient error classes.
- A successful action clears the active failure streak for that action while retaining historical records.
- State export/import permits checkpoint round trips.
- No-progress tracking counts only new evidence, newly satisfied requirements, resolved blockers and validated artifacts.

## Deliberate limitations

- The caller must supply a trustworthy relevant-state hash. A poor hash can create false positives or false negatives.
- The transient error allowlist is illustrative and must be calibrated per tool/environment.
- The prototype does not detect semantic loops that use different commands but make no progress. It does detect a repeated failed action on the same state even when its diagnostic text changes.
- The no-progress threshold is configurable and has no production default.
- It does not persist to SQLite or survive process loss unless the caller stores export_state().
- It does not authorize, sandbox or execute actions.
- A new evidence ID is treated as progress; the production verifier must validate evidence quality and uniqueness.
- It has not been evaluated on real agent trajectories.

## Next experiments

1. Replay real command trajectories and measure precision/recall of loop detection.
2. Add state hashing adapters for Git worktrees and filesystem snapshots.
3. Test flaky tests and legitimate repeated verification.
4. Test semantically equivalent commands and shell normalization.
5. Compare fixed thresholds with adaptive thresholds.
6. Persist state transactionally and test crash recovery.

Do not use this prototype as a production safety boundary.


## Identificadores de progresso

IDs passados ao tracker devem identificar eventos únicos. Para requisitos que possam ser reabertos e satisfeitos novamente, use um identificador de transição versionado, por exemplo REQ-12@transition-2, e não apenas o ID estável do requisito.


## Execution control prototype

- `execution_control.py` — protótipo de Execution Ledger SQLite com cadeia SHA-256, máquina de estados com transições validadas, Communication Gate e Completion Gate.
- `test_execution_control.py` — testes para integridade do ledger, supressão de mensagens redundantes, classificação, bloqueio de conclusão prematura e exigência de auditoria.

Execução conjunta:

    python -m unittest -v

O ledger usa transações SQLite, `synchronous=FULL`, encadeamento de hashes e triggers que rejeitam UPDATE/DELETE comuns. Isso fornece detecção de alteração e resistência a modificações acidentais, mas **não é imutabilidade forte**: um processo com acesso ao arquivo pode remover triggers, substituir o banco ou reescrever toda a cadeia. Produção exigirá separação de privilégios, checkpoints externos assinados ou armazenamento remoto/WORM.

O Communication Gate é deliberadamente conservador e inicial. Sua detecção lexical de linguagem conclusiva pode gerar falsos positivos/negativos em português; não deve ser considerada validador semântico. A direção de produção é validar uma estrutura tipada de mensagem e estado, usando regras lexicais apenas como defesa adicional.

O Completion Gate recebe conjuntos de critérios, artefatos, testes, bloqueios e ações pendentes fornecidos pelo runtime. Ele não verifica sozinho se um teste foi realmente executado nem se um artefato é correto: esses fatos precisam vir de provedores de evidência confiáveis, com IDs, hashes, comandos e resultados.

### Auditoria inicial e alternativas

| Componente | Resultado observado | Limitação | Próxima alternativa a avaliar |
|---|---|---|---|
| Execution Ledger | Append transacional e cadeia de hashes funcionam nos testes | Triggers podem ser removidos por quem controla o DB | Assinatura/checkpoint externo e controle de acesso por processo |
| Communication Gate | Suprime confirmação redundante e andamento sem marco | Heurística lexical não entende negação, citação ou contexto | Contrato estruturado + classificador semântico como sinal não autoritativo |
| Completion Gate | Bloqueia critério/teste/artefato pendente, bloqueio humano, ação pendente e ausência de auditoria | Confia nos IDs e conjuntos recebidos | Evidências assinadas/atreladas a execução e snapshot |
| Máquina de estados | Transições permitidas são verificadas e registradas; bloqueio humano pode ser retomado | Estado em memória; retomada após crash ainda não reconstrói automaticamente a máquina | Recuperar estado do ledger e validar concorrência/retomada |

Não integrar ainda ao executor real. Testes locais atuais: 19 casos do Execution Control; 11 casos da Evidence Authority; conjunto total de 67 testes incluindo Loop Guard, Constrained Test Runner e Sandbox Capability Probe. Inclui adulteração após remoção deliberada de trigger, que é detectada pela cadeia de hashes. Concorrência de append e reabertura após encerramento foram testadas. Ainda ampliar entradas malformadas, crash injection durante commit, falsos positivos/negativos e recuperação automática do estado da máquina após reinício. CI remota confirmada no GitHub Actions: execução [46199995136](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46199995136), commit 2f1f2031a05be1b681a6b7a88cee25273e6c52ff, 59 testes aprovados.


## Evidence Authority prototype

- `evidence_authority.py` — emissão/verificação de recibos HMAC-SHA256 vinculados a snapshot para artefatos e observações de execução de testes.
- `test_evidence_authority.py` — valida assinatura, alteração de artefato, path traversal, exit code, snapshot divergente, chave diferente e evidências obrigatórias.

### Contrato experimental

1. Recibo de artefato registra path relativo, SHA-256 e tamanho; a verificação recalcula o hash do arquivo atual dentro do root autorizado.
2. Recibo de teste registra argv, exit code, hashes de stdout/stderr, timestamps, duração e identidade declarada do runner.
3. Todo recibo é vinculado a um `snapshot_id` e autenticado com HMAC-SHA256.
4. O verificador rejeita assinatura inválida, snapshot divergente, teste com exit code diferente de zero, artefato alterado e recibos obrigatórios ausentes.
5. O Completion Evidence Check exige todos os IDs de testes e artefatos declarados.

### Limitações e fronteiras de confiança

- O protótipo **não executa testes**. Recebe uma `TestObservation` que deve ser produzida por um runner confiável. Não transformar entrada arbitrária do modelo em observação assinada.
- HMAC comprova posse da chave, não identidade física do processo nem integridade do runner. O protótipo mantém a chave em memória; produção requer processo isolado, segredo protegido, rotação e/ou assinatura assimétrica com chave privada inacessível ao executor.
- O recibo de artefato usa resolução de caminho e leitura comuns em Python. Isso reduz traversal simples, mas não resolve TOCTOU contra filesystem hostil; produção precisa de APIs baseadas em handle e política de symlink/mount point.
- Snapshot ID é um identificador fornecido pelo chamador; produção precisa vinculá-lo a manifesto imutável e digest verificável.
- O recibo de teste autentica uma observação declarada; não prova, isoladamente, que o comando foi executado em sandbox. O runner precisa emitir o recibo somente após execução real, com isolamento, timeout, ambiente controlado e captura íntegra dos resultados.

Não conectar ainda ao Completion Gate de produção. A próxima integração deve aceitar somente recibos verificados por uma autoridade separada, não flags ou conjuntos arbitrários enviados pelo executor.


## Constrained Test Runner prototype

- `constrained_test_runner.py` — executor experimental de perfis fixos, sem shell, com diretório de trabalho fixo, ambiente reduzido, limites POSIX de CPU/memória/arquivos, timeout com encerramento do grupo de processos, captura de saída limitada durante streaming e digest do workspace antes/depois.
- `test_constrained_test_runner.py` — testes de allowlist, configuração de perfil, execução controlada, timeout, mutação do workspace e limite de stdout/stderr.

### Auditoria de segurança

Este componente **não é um sandbox** e não deve ser chamado de Trusted Runner ainda:
- Não restringe acesso ao filesystem nem rede.
- O processo executado continua com a identidade/permissões do usuário.
- RLIMIT limita recursos, mas não fornece isolamento de sistema operacional.
- Digest antes/depois detecta muitas alterações persistentes, mas não prova ausência de mutações transitórias nem impede TOCTOU.
- O protótipo ainda não emite recibos assinados; não possui autoridade de assinatura.
- Os perfis são definidos pelo código chamador. Produção deve carregar catálogo imutável e assinado, nunca argumentos arbitrários do modelo.
- Captura de saída é limitada durante leitura, evitando acumular stdout/stderr sem limite na memória.

Próxima alternativa: executar em sandbox de SO com política explícita de filesystem/rede/processos (por exemplo, namespace/cgroup/seccomp ou serviço isolado), depois medir escapes, limites e comportamento de timeout. Não conectar a Evidence Authority até existir uma identidade de runner atestável e separação de privilégios.

Validação CI do Constrained Test Runner: [execução 46200526853](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200526853), 59 testes aprovados no commit 2f1f2031a05be1b681a6b7a88cee25273e6c52ff.


## Sandbox capability probe and policy-plan compiler

- `sandbox_capabilities.py` — consulta bubblewrap, user namespace, Landlock ABI, seccomp, cgroup v2 e network namespace; compila um plano bwrap offline somente se os requisitos estiverem disponíveis.
- `test_sandbox_capabilities.py` — testa fail-closed quando capacidades obrigatórias faltam, separação source/output e rejeição de perfis com rede.

**Limite importante:** o módulo só detecta capacidades e compila argumentos; não executa o plano nem prova que os controles estão ativos. Landlock, seccomp e cgroup v2 aparecem como controles externos obrigatórios, não como controles aplicados pelo argv do bubblewrap. A política com rede está explicitamente bloqueada nesta versão. O plano carrega `execution_state=PLAN_ONLY_NOT_EXECUTABLE`: não pode ser entregue a executor enquanto Landlock, seccomp e cgroup v2 não forem aplicados e verificados. A detecção de cgroup delegado ainda é conservadora e precisa de teste em hosts reais.

Validação CI do sandbox capability probe: [execução 46200730922](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200730922), 67 testes aprovados no commit e4033ea096d42c874fbe00b516284d8618879151.


## Revisões adversariais — probe, runner e gates

### Sandbox capability probe
- O probe agora chama bubblewrap diretamente para testar user namespace e network namespace, evitando inferir sua política a partir de `unshare`.
- A verificação de cgroup v2 resolve o caminho do processo em `/proc/self/cgroup` e verifica permissões no subtree atual, não na raiz do mount.
- Foram adicionados testes com mocks para o probe de host e testes isolados para caminho cgroup delegado, caminho inválido e ausência de bubblewrap.
- Limitação: a checagem `os.access(W_OK|X_OK)` é um indicador conservador de acesso ao diretório atual, não prova completa de que o processo pode criar e administrar um subtree cgroup filho. A confirmação final exige operação real supervisionada no host e leitura de control files.

### Runner
- O campo de digest agora separa `workspace_digest_before`, `workspace_digest_after` e `workspace_changed`; não codifica mudança numa string especial.
- Registros do digest usam separadores NUL reais, tipo, modo/permissões e tamanho, além do hash do conteúdo.
- `RLIMIT_NPROC` é aplicado quando disponível. `RLIMIT_AS` limita espaço de endereçamento virtual, não RSS.
- `killpg` não encerra descendentes que escapem da sessão via `setsid()`; cgroup supervision continua obrigatório para o runner confiável.

### Communication Gate
- Rejeita títulos que misturam classes de mensagem.
- A lista lexical de linguagem conclusiva foi ampliada e ganhou testes.
- Continua sendo heurística textual, não análise semântica: paráfrases, negação e contexto ainda podem gerar falsos positivos/negativos.

### Completion Gate
- A API antiga que aceitava conjuntos autodeclarados `verified_artifacts` e `passed_tests` foi substituída.
- Agora recebe recibos de teste/artefato, autoridade verificadora, snapshot esperado e diretório de artefatos; verifica assinatura, exit code, snapshot e hash atual do artefato dentro do próprio gate.
- Cada critério precisa referenciar pelo menos um ID de recibo declarado.
- Limite residual: a associação semântica entre um critério e os recibos ainda é fornecida pelo chamador; HMAC em memória não é autoridade isolada de produção. O gate reduz autodeclaração de resultados, mas não constitui atestação independente do runner.

A suíte CI no commit `c12ae3eb0a2bbdb4dc6c08a59872b387907b71b8` executou 81 testes com sucesso: [execução 46201774300](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46201774300).

## Domain Resolver — DISS Phase 1 baseline

Files:
- \`domain_resolver.py\` — deterministic hierarchical/multilabel lexical resolver.
- \`domain_taxonomy.json\` — versioned starter taxonomy (26 domain nodes).
- \`test_domain_resolver.py\` — unit/contract tests for resolution, evidence, ambiguity, context, correction and taxonomy integrity.
- \`domain-routing-cases.json\` — 19 Portuguese smoke cases.
- \`evaluate_domain_resolver.py\` — reproducible fixture evaluator.

Run from this directory:

    python -m unittest -v test_domain_resolver
    python evaluate_domain_resolver.py
    python domain_resolver.py "Quero gerar modelos 3D localmente, com requisitos mínimos de CPU, RAM e VRAM, e instalar no meu aplicativo."

The resolver returns the primary domain, secondary domains, matched subdomains, intent hint, evidence spans with source offsets, resolution status, candidate ranking, extracted artifact/environment hints and missing information.

Statuses:
- \`RESOLVED\`: one domain is sufficiently supported.
- \`MULTI_DOMAIN\`: multiple independent domains are supported and the request relates them.
- \`PROVISIONAL\`: a weak signal exists but needs confirmation.
- \`NEEDS_CLARIFICATION\`: competing domains cannot safely be reduced to one.
- \`OUT_OF_TAXONOMY\`: no known domain has sufficient evidence.
- \`BLOCKED_POLICY\`: reserved for the orchestrator/Policy Gate; the lexical resolver does not authorize or block actions.

Important limitations:
- It is a deterministic lexical baseline, not a semantic classifier.
- Ranking scores and \`estimated_confidence\` are not calibrated probabilities.
- The initial taxonomy is a starter set, not a complete map of knowledge.
- Conversation context is used only when the current prompt lacks sufficiently strong domain evidence; callers must pass relevant context, not the entire raw history.
- \`risk_class\` remains \`UNASSESSED\`. A high-impact-domain flag is only a routing hint; safety policy and authorization remain external.
- User correction affects the current resolution only. It does not rewrite the taxonomy or train a global model.
- No embeddings, external model calls, online research, Domain Profile Registry or production Task Planner integration are included yet.

This is an experimental baseline for comparison and must not be presented as production-ready domain inference.


O conjunto inicial possui 32 testes unitários de contrato. A execução local reportada pelo mantenedor não substitui a confirmação da CI remota; verifique o status da PR antes de promover o protótipo.


## DISS Phase 2 — Domain Profile Registry and Context Bundle

Files:
- domain_profile_registry.py — versioned JSON registry reader, profile change proposals, workspace filtering, Domain Context Builder and in-memory derived cache.
- domain_profiles.json — eight initial profile seeds with internal architecture references pinned by commit/revision and Git blob hash.
- test_domain_profile_registry.py — registry contracts, workspace isolation, provenance, source freshness/expiry, bundle budgets, uncertainty, cache invalidation and prompt-injection quarantine.

Run from this directory:

    python -m unittest -v test_domain_profile_registry
    python -m unittest -v

### Important boundaries

- Registry and profiles are experimental JSON fixtures; there is no authenticated profile curator or transactional production service.
- The eight profiles are initial internal guidance seeds, not a complete specialist knowledge base for all 26 taxonomy domains.
- Profile changes are proposals only. They require registered evidence and external review; the prototype does not auto-promote changes.
- A bundle is pinned to task/workspace/snapshot/taxonomy/profile/source/budget/policy identifiers.
- Live source freshness is checked only when a trusted caller supplies current source stamps.
- Token estimation is a documented UTF-8-byte heuristic, not a provider tokenizer.
- Prompt-injection detection is lexical quarantine and must not be treated as a complete security boundary.
- The cache is in-memory derived data with TTL, never authority or source of truth.
- Production Context Engine/Task Planner integration remains pending.


## DISS Phase 3 — Domain Research & Technology Evaluator

Files:
- domain_research.py — claim-specific Research Policy, Evidence Ledger, ResearchGapPlanner, DiscoveryCoordinator, TechnologyCatalog proposal flow and TechnologyEvaluator.
- domain_research_policy.json — 21 claim policies, 28 source types and six curated discovery/methodology references with explicit limitations.
- technology_catalog.json — versioned candidate schema; initially empty until candidates have facts/criteria with accepted evidence.
- test_domain_research.py — tests for source integrity, claim/source eligibility, freshness, independence, contradiction, OOD, adapters, hard constraints, environment matching and weighted comparison.

Run from this directory:

    python -m unittest -v test_domain_research
    python -m unittest -v

### Important boundaries

- No live web/network connector is bundled. The runtime must implement ResearchConnector adapters and enforce timeout, rate limits, terms/licensing and network policy.
- ClaimRequirement is a structured input from the caller; automatic semantic extraction of all decision-relevant claims is not implemented.
- Adapters must return the exact content bytes hashed; search snippets alone do not close a claim.
- Candidate facts must match accepted assertion observed values. Weighted scores require accepted evidence, declared method and benchmark reference.
- Hard constraints are evaluated before weighted criteria. FAIL rejects; UNKNOWN prevents recommendation.
- Source independence is approximated by independence_group and requires review where publishers share ownership or editorial control.
- The source reference catalog is not itself candidate evidence. The technology catalog starts empty and must not be populated with invented specifications.
- The evaluator does not make legal determinations, security certifications or procurement decisions, and it does not install/execute/purchase/deploy technologies.


### Publisher trust boundary

- The external page/document cannot establish its own trust tier.
- A trusted ResearchConnector must return an adapter attestation: publisher_identity_verified=true, trust_verification_method and trust_verification_ref.
- The Ledger rejects sources without this attestation even when metadata says OFFICIAL or STANDARDS_BODY.
- This is an attestation boundary, not cryptographic proof of the connector process. Production must authenticate connector identity and protect its trust registry/configuration.


## DISS Phase 4 — Interdisciplinary Planner

Files:
- \`interdisciplinary_planner.py\` — builds a traceable, acyclic TaskGraph from structured domain resolution, context, requirements, work packages, interfaces, conflicts and integration criteria.
- \`test_interdisciplinary_planner.py\` — contract and adversarial tests for domain/context gates, DAG cycles, requirement traceability, interfaces, conflicts, verification and delegation.

Run from this directory:

    python -m unittest -v test_interdisciplinary_planner
    python -m unittest -v

### Important boundaries

- The caller must supply structured requirements and work packages. Semantic extraction and automatic decomposition are not implemented.
- The planner checks DomainResolution and DomainContextBundle status, task/workspace/snapshot/taxonomy pins, expiration and declared context budget.
- Every resolved domain, including secondary domains, must have explicit requirements, package assignments and acceptance criteria.
- Cross-domain plans require integration criteria covering all requirements. Domain verification precedes integration verification.
- Versioned interfaces create dependency edges. Missing dependencies and cycles are rejected.
- Unresolved conflicts block the graph. The planner records an explicit decision reference for resolved conflicts; it does not decide trade-offs itself.
- A multidomain work package can remain a single unit. The planner does not split work merely because multiple domain labels exist.
- Delegation is only flagged as a candidate with independence, isolatable context, a defined contract, evidence and measured benefit greater than overhead. Candidate status is not authorization.
- The TaskGraph is a proposal. It does not execute, delegate, authorize tools or mutate files. Production Task Planner, Verification Engine and Policy Gate integration remain pending.


## DISS Phase 5 — Benchmark, Calibration and Security

Files:
- \`diss-routing-benchmark-v1.json\` — 35 labeled diagnostic cases, split into development (10), calibration (11) and test (14); labels are project-authored and not independently reviewed.
- \`diss_benchmark.py\` — deterministic evaluator for B0 (no routing) and B1 (lexical resolver), multilabel/hierarchical metrics, top-k, OOD, ambiguity, risk-routing hints, latency and isotonic calibration diagnostics.
- \`test_diss_benchmark.py\` — tests dataset integrity, split protocol, metrics, calibration and report limitations.
- \`test_diss_phase5_security.py\` — adversarial regressions for profile injection, expiry/supersession, license evidence and contradictory claims.

Run from this directory:

    python diss_benchmark.py --repeats 20 --output diss-benchmark-report.json
    python -m unittest -v test_diss_benchmark test_diss_phase5_security
    python -m unittest -v

### Interpretation and trust boundaries

- Every label is \`PROJECT_AUTHORED_UNREVIEWED\`; the report must not be described as independent accuracy evidence.
- Calibration is fitted only on the calibration split and evaluated on held-out test. It is diagnostic, does not alter the live resolver or thresholds, and fails closed when sample/class support is insufficient.
- B0 and B1 are executed. B2/B3/B4 are explicitly NOT_RUN until model adapters and equivalent compute/token budgets exist.
- Latency measures in-process lexical resolution only. The report records zero paid model calls, but local CPU energy, hardware cost and total task latency are not measured.
- Prompt-injection quarantine uses the existing lexical detector. It is not a complete defense against semantic, encoded, multimodal or live-page attacks.
- High-impact classification remains a routing hint; \`risk_class\` stays UNASSESSED.
- Passing tests/CI validates the implementation and test fixtures, not generalization, production calibration or security compliance.

The GitHub Actions workflow runs the benchmark and uploads \`diss-benchmark-report.json\` as a versioned run artifact for inspection.


## Agent Skills Runtime — integração experimental

Files:
- agent_skills_runtime.py — fachada que conecta DISS, Domain Context Builder, Agent Skills registry e Task Planner.
- test_agent_skills_runtime.py — testes de ativação, capacidades, orçamento integral, bloqueios e associação de skills a pacotes.

Executar a partir da raiz:

    python experiments/prototypes/agent_skills_runtime.py --self-check

Executar a partir deste diretório:

    python -m unittest -v test_agent_skills_runtime

### Limites
- A fachada prepara contexto e DAG proposto; não executa modelos, agentes, ferramentas, patches ou comandos.
- PlanRequest exige requisitos, pacotes e critérios estruturados fornecidos pelo chamador.
- Capacidades do host são filtros de compatibilidade, não permissões.
- Skills são carregadas com hash verificado e omitidas integralmente quando não cabem no orçamento.
- may_execute=false permanece invariável. Verification Engine, Policy Gate integrado, dispatcher e runtime de produção continuam pendentes.


## Diamond Agent Orchestration prototype

- `diamond_orchestrator.py` — núcleo determinístico que consome um TaskGraph proposto, valida worker results, confronta afirmações, preserva contradições, prepara os cinco pacotes de gate e consolida uma saída somente após os cinco gates e uma verificação independente passarem.
- `test_diamond_orchestrator.py` — testes de contrato para DAG/snapshot/contexto, duplicatas e contradições, cobertura de work packages, decisões explícitas, cinco gates, recheck, bloqueio de aprovação por maioria e integração com ExecutionLedger.

Executar a partir desta pasta:

    python -m unittest -v test_diamond_orchestrator

A suíte completa também inclui estes testes:

    python -m unittest -v

### Limites explícitos

- Não chama modelos nem instancia processos independentes de agentes.
- Não despacha WorkerResult; recebe resultados produzidos por um chamador/adaptador externo.
- Não executa shell, ferramentas, patches, commits, publicação ou merge.
- Referências de evidência são preservadas, mas a validade da fonte/recibo deve ser verificada pelo AIVP/autoridade independente.
- Resolução de conflito é registrada com autoridade e referência; `RESOLUTION_RECORDED_NOT_REVERIFIED` não equivale a evidência revalidada.
- O protótipo nunca altera `may_execute` ou autoriza delegação.
- O ExecutionLedger é opcional e mantém suas limitações documentadas: a cadeia SHA-256 e os triggers são tamper-evident, não imutabilidade forte contra quem controla o arquivo SQLite.

A aprovação dos testes deste protótipo demonstra somente os contratos exercitados no runner CI. Não demonstra integração com Ollama, inferência paralela, sandbox de produção, qualidade semântica dos revisores ou capacidade/performance no Zyphon.
