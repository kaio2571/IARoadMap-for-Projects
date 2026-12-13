# Arquitetura Losango de Agentes

**Identificador:** `diamond-agent-orchestration`  
**Versão:** 0.1.0  
**Estado:** proposta arquitetural para revisão e prototipagem; não é runtime de produção.  
**Data:** 2026-12-13  
**Escopo:** coordenação multiagente do IA Local, com planejamento, divergência controlada, conhecimento compartilhado, convergência, refinamento e verificação.

## 1. Objetivo

Definir um fluxo de trabalho em forma de losango:

1. uma solicitação entra por um único ponto;
2. o sistema interpreta a intenção e transforma o pedido em requisitos verificáveis;
3. o trabalho se expande em linhas independentes de análise e execução;
4. os agentes compartilham uma fonte de conhecimento versionada, sem compartilhar indiscriminadamente seus contextos privados;
5. resultados, evidências e divergências são confrontados;
6. as soluções são sintetizadas e refinadas em ciclos controlados;
7. um verificador independente valida a entrega;
8. uma saída consolidada retorna ao usuário.

A forma do losango representa a distribuição do trabalho e da informação: **entrada concentrada → divergência ampla → convergência progressiva → saída concentrada**. Não representa uma quantidade fixa de agentes nem exige que todo nó execute inferência simultaneamente.

## 2. Escopo e não objetivos

### Dentro do escopo

- orquestração independente do provedor/modelo;
- decomposição em TaskGraph/DAG e work packages;
- agentes operacionais criados conforme fronteiras reais de trabalho;
- cinco agentes internos de revisão, cada um com um gate próprio;
- memória de tarefa, memória persistente e conhecimento compartilhado com proveniência;
- registro de afirmações, evidências, conflitos e decisões;
- escalonamento de inferência e ferramentas conforme recursos medidos;
- convergência, refinamento, verificação e composição de saída;
- retomada por checkpoint, cancelamento, backpressure e controle de loops.

### Fora do escopo desta versão

- prometer dez ou qualquer número fixo de agentes;
- presumir dez inferências simultâneas;
- criar um agente para cada domínio, arquivo ou etapa;
- permitir que modelos concedam suas próprias permissões;
- tratar a saída de um agente ou votação da maioria como prova;
- substituir o Task Planner, Policy Gate, AIVP ou Completion Gate existentes;
- declarar que o runtime já executa o fluxo completo.

## 3. Forma lógica do losango

```text
                         INPUT
                           │
                  [1] Input Gateway
                           │
              [2] Context + Requirement Builder
                           │
                    TaskGraph / DAG
                           │
             ┌─────────────┴─────────────┐
             │       DIVERGÊNCIA        │
             │                          │
       [Worker A]  [Worker B] ... [Worker N]
             │          │          │
             └──────────┼──────────┘
                        │
            Shared Knowledge Fabric
       (snapshots, memória, evidências, eventos)
                        │
             ┌──────────┴──────────┐
             │    CONFRONTAÇÃO     │
             │ deduplicar, comparar│
             │ preservar conflitos │
             └──────────┬──────────┘
                        │
               [Convergence Engine]
                        │
                [Refinement Loop]
                  │          │
            Replanejar    Consolidar
                  └────┬─────┘
                       │
             [Independent Verifier]
                       │
             [Delivery / Output Gate]
                       │
                      OUTPUT
```

Os cinco Gate Agents definidos na seção 7 formam uma camada transversal de revisão da arquitetura e dos marcos do losango. Eles não são os Worker Agents que implementam tarefas. Os gates examinam artefatos e decisões; os workers executam work packages autorizadas.

## 4. Componentes

### 4.1 Input Gateway

Recebe o pedido original sem o reescrever silenciosamente. Produz um registro de tarefa com:

- `task_id`, objetivo e resultado observável esperado;
- requisitos explícitos, restrições e não objetivos;
- critérios de aceitação e métodos de verificação;
- workspace e snapshot de origem, quando houver repositório;
- classe de risco, orçamento e prazo, quando definidos;
- incertezas e informações ausentes.

O gateway separa intenção, domínio, método e tecnologia. A resolução `PROVISIONAL` mantém sua incerteza; estados bloqueados do DISS não podem ser convertidos em plano válido por fallback implícito.

### 4.2 Context Builder e Project Map

Inspeciona o snapshot atual e recupera contexto seletivo. O pacote de contexto deve manter:

- fonte, caminho/intervalo, revisão, hash e estado de inspeção;
- motivo de relevância e relação com requisitos;
- tokenizer/método de estimativa e orçamento, quando disponíveis;
- exclusões, limitações e incertezas;
- validade e identificador do snapshot.

O modo Full Context só é utilizado quando o conjunto elegível cabe no orçamento real. Quando não couber, Deep Inspection e recuperação incremental selecionam as fontes necessárias. Nenhuma compactação ou truncamento pode ocultar requisitos, evidências ou exclusões.

### 4.3 Task Planner e TaskGraph

Converte requisitos em work packages coesas e dependências direcionadas. Cada nó deve declarar entradas, saídas, dependências, critérios de aceitação, modo de execução e candidato à delegação.

O grafo deve ser acíclico e rastreável. Uma work package pode envolver vários domínios; não deve ser dividida apenas porque existem várias especialidades. Delegação só é candidata quando independência, contexto isolável, contrato, verificação e benefício líquido mensurável superam o overhead.

A proposta de TaskGraph não despacha, executa ou autoriza agentes.

### 4.4 Divergence Engine

Expande o plano em linhas independentes de investigação ou execução. Cada worker recebe:

- objetivo e critérios da sua work package;
- ContextBundle restrito ao escopo;
- snapshot imutável de leitura;
- contratos e decisões aplicáveis;
- ferramentas/capacidades autorizadas;
- orçamento e timeout próprios;
- formato de entrega estruturado.

Os workers podem formular hipóteses diferentes e propor alternativas. A divergência é útil quando aumenta cobertura ou reduz incerteza; não é uma quota fixa nem uma competição por quantidade de respostas.

### 4.5 Shared Knowledge Fabric

É a fonte compartilhada de consulta e coordenação, composta por:

1. **Project Snapshot:** estado versionado do repositório/workspace; fonte de verdade para o código.
2. **Evidence Ledger:** fontes, afirmações, trechos, hashes, revisões, proveniência e relações SUPPORTS/CONTRADICTS/CONTEXT.
3. **Task Memory:** decisões, pendências, descobertas e episódios vinculados à tarefa.
4. **Persistent Memory:** registros versionados, com escopo, validade, estado e evidências.
5. **Event Stream:** eventos append-only para mudanças de estado, entregas e bloqueios.
6. **Artifact Registry:** patches, relatórios, logs, benchmarks e recibos de execução.

Compartilhar conhecimento não significa fundir todos os históricos em um prompt. Cada agente mantém contexto de execução próprio e consulta a mesma fonte por referências versionadas. Conteúdo recuperado, saída de modelos e resultado de ferramentas continuam sendo dados não confiáveis até validação; memória não concede permissão.

### 4.6 Confrontation Engine

Recebe entregas estruturadas e executa:

- deduplicação de descobertas equivalentes;
- comparação de hipóteses e propostas;
- detecção de incompatibilidades e dependências;
- associação de afirmações às evidências;
- preservação de contradições e incertezas;
- identificação de lacunas de cobertura;
- geração de itens de decisão e replanejamento.

A quantidade de agentes que apoia uma proposta não é critério de verdade. Evidência, validade, independência da fonte, adequação ao requisito e verificabilidade determinam o peso técnico.

### 4.7 Convergence Engine

Constrói uma proposta única de solução a partir de resultados compatíveis. Não apaga alternativas relevantes nem resolve silenciosamente conflitos materiais.

A saída contém:
- requisitos cobertos e descobertas incorporadas;
- decisões e justificativas com referências;
- alternativas descartadas e razões;
- conflitos ainda abertos;
- riscos residuais;
- artefatos candidatos;
- plano de verificação integrado.

Conflito que exige decisão humana permanece bloqueado até existir decisão referenciada.

### 4.8 Refinement Loop

Recebe achados dos cinco gates e do verificador independente. Decide, conforme estado e orçamento, entre:

- `CONTINUE`: prosseguir com trabalho já planejado;
- `REPLAN`: reabrir TaskGraph, dependências ou hipótese;
- `BLOCK`: parar por autorização, risco, evidência ou recurso insuficiente;
- `COMPLETE`: avançar somente quando os critérios de aceitação tiverem evidência suficiente.

Cada iteração deve declarar o que mudou: hipótese, evidência, artefato, requisito satisfeito ou bloqueio resolvido. Repetir a mesma ação no mesmo estado sem uma nova hipótese não é progresso.

### 4.9 Independent Verifier e Output Gate

O implementador não verifica nem aprova a própria entrega. O verificador independente avalia requisitos, artefatos, evidências, testes, regressões e snapshot final.

A saída só é composta após:
- critérios obrigatórios verificados;
- artefatos finais reinspecionados;
- evidências vinculadas à revisão exata;
- testes aplicáveis executados ou explicitamente marcados;
- bloqueios e riscos residuais apresentados;
- gates obrigatórios aprovados.

## 5. Modelo de agentes operacionais

A quantidade de workers é variável. O planejador propõe delegação, mas o runtime só a despacha depois de verificar:

1. subproblema independente;
2. contexto isolável;
3. contrato de entrada/saída;
4. ferramentas e capacidades disponíveis;
5. verificação independente;
6. benefício esperado superior ao custo de coordenação.

Um worker não recebe automaticamente acesso completo ao repositório ou às ferramentas. Capacidades são concedidas por sessão, escopo e operação, sob Policy Gate.

### 5.1 Contrato de entrega do worker

Cada worker retorna um `WorkerResult` com:

- `worker_id`, `task_id`, `work_package_id`;
- `input_snapshot_id` e `context_bundle_id`;
- `status` e `completion_claim`;
- `findings[]`, `claims[]` e `evidence_refs[]`;
- `proposed_changes[]` e `artifact_refs[]`;
- `dependencies[]`, `conflicts[]` e `risks[]`;
- `limitations[]` e `next_actions[]).

O runtime valida schema, escopo e snapshot antes de aceitar a entrega. A autodeclaração de conclusão não equivale a verificação.

## 6. Inferência, memória e hardware

O losango separa **agentes ativos**, **requisições de inferência** e **tarefas de ferramenta**:

- agentes ativos podem manter estado, aguardar dependências, consultar memória ou executar ferramentas;
- apenas requisições de modelo ocupam slots de inferência;
- tarefas independentes de ferramenta podem executar em paralelo quando não disputam o mesmo recurso mutável;
- pesos compartilhados de um modelo local podem ser carregados uma vez pelo servidor, enquanto cada sessão mantém contexto/KV Cache próprio;
- o runtime só anuncia compartilhamento de pesos, batching, cache ou offloading quando o backend declarar e demonstrar o recurso.

O Scheduler observa, quando disponíveis, CPU, RAM, GPU, VRAM, armazenamento/I/O, temperatura, pressão de memória, contexto/KV Cache, filas e latência. Deve reservar margem para o sistema operacional e aplicações externas.

A concorrência não é definida por uma quantidade fixa de agentes. Ela é limitada por medição do backend e do perfil de carga. Em pressão de recursos, o scheduler aplica backpressure, reduz concorrência, libera recursos ociosos ou bloqueia com checkpoint. Não reduz silenciosamente critérios de qualidade, testes ou controles de segurança.

O orçamento de contexto é calculado por sessão, incluindo instruções, histórico, contexto recuperado, ferramentas, reserva de saída e margem operacional. Contexto longo não substitui recuperação seletiva nem memória persistente.

## 7. Cinco agentes internos de revisão e seus gates

Os cinco agentes abaixo são a equipe de revisão usada para construir, criticar e evoluir a própria Arquitetura Losango. Eles também podem revisar marcos de implementação futura. **Não são os cinco workers de execução do projeto.**

Nesta fase documental, seus perfis são contratos de revisão e podem ser aplicados como cinco passagens de análise especializadas. Isso não significa que cinco processos de modelo independentes já estejam instanciados. O runtime futuro poderá executá-los em sessões separadas se houver ganho mensurado e capacidade de host.

### 7.1 Security Gate Agent — `gate.security`

**Missão:** impedir que a arquitetura introduza exposição, escalada de privilégio, execução não autorizada ou confusão de autoridade.

**Skill base reutilizável:** `security-threat-modeling`; complementar com `privacy-data-governance` e `code-review` conforme o escopo.

**Inspeciona:**
- ativos, atores, trust boundaries e fluxos de dados;
- prompt injection em arquivos, páginas, memória e resultados de ferramentas;
- autenticação de sessão, autorização por operação e privilégio mínimo;
- isolamento de workspace, sandbox, filesystem, rede e processos;
- segredos, logs, memória entre workspaces e retenção;
- propostas de patch, aprovação humana, rollback e cadeia de evidências.

**Gate PASS quando:** ameaças materiais possuem controles atribuídos, fronteiras de autorização explícitas, testes negativos definidos e nenhum risco crítico sem tratamento ou decisão humana formal.

**Gate FAIL quando:** há caminho demonstrável para acesso indevido, execução fora do escopo, alteração sem autorização ou vazamento não mitigado.

**Gate BLOCKED/INCONCLUSIVE quando:** faltam autoridade, threat model, capacidade de host ou evidências indispensáveis.

**Saída obrigatória:** ameaças, ativo afetado, cenário, severidade, evidência, controle, teste negativo, risco residual e veredicto.

### 7.2 Feasibility Gate Agent — `gate.feasibility`

**Missão:** verificar se o desenho pode ser construído incrementalmente com as interfaces, dependências, hardware, ferramentas e capacidades realmente disponíveis.

**Skill base reutilizável:** `system-architecture`, `model-architecture-selection` e `agent-workflow-orchestration`.

**Inspeciona:**
- compatibilidade com contratos e ADRs existentes;
- fronteiras implementáveis e dependências do DAG;
- maturidade de cada componente: especificado, prototipado, implementado, integrado, validado ou produção;
- disponibilidade real dos adaptadores, runtimes, ferramentas e capacidades;
- custo de integração, migração, manutenção e fallback;
- premissas ainda sem prova e protótipos necessários.

**Gate PASS quando:** cada componente crítico tem caminho incremental, dependências explícitas, contratos coerentes e evidência suficiente ou experimento delimitado para resolver incertezas.

**Gate FAIL quando:** a proposta depende de capacidade inexistente/contradita, ciclo insolúvel ou dependência incompatível sem alternativa viável.

**Gate BLOCKED/INCONCLUSIVE quando:** a viabilidade depende de acesso, hardware, benchmark ou decisão não disponível.

**Saída obrigatória:** mapa de dependências, matriz de maturidade, premissas, riscos de integração, experimento de validação e veredicto.

### 7.3 Performance Gate Agent — `gate.performance`

**Missão:** assegurar que o losango aproveite recursos sem criar contenção, latência ou custo de coordenação maiores que o benefício.

**Skill base reutilizável:** `performance-profiling`, `inference-runtime-optimization` e `model-routing-resource-management`.

**Inspeciona:**
- custo de geração, prefill, decode, contexto e KV Cache;
- RAM, VRAM, CPU, GPU, I/O, energia e temperatura;
- concorrência de inferência versus concorrência de ferramentas;
- backpressure, batching, offloading e descarregamento, somente quando suportados;
- latência por fase, throughput, P50/P95 e custo/tempo por tarefa aceita;
- overhead de agentes, mensagens, consolidação e refinamento.

**Gate PASS quando:** existe baseline reproduzível, orçamento por perfil de carga, estratégia de sobrecarga e benchmark que demonstre benefício líquido sem regressão inaceitável.

**Gate FAIL quando:** gargalo ou consumo medido viola requisito obrigatório ou a concorrência proposta causa instabilidade/redução de qualidade.

**Gate BLOCKED/INCONCLUSIVE quando:** faltam medições do hardware/backend ou os parâmetros ainda são apenas estimativas.

**Saída obrigatória:** baseline, carga, ambiente, métricas, dispersão, gargalo, orçamento, trade-offs e veredicto.

### 7.4 Quality Gate Agent — `gate.quality`

**Missão:** assegurar cobertura integral dos requisitos, coerência entre contratos e comportamento verificável.

**Skill base reutilizável:** `test-strategy-design`, `code-review` e `reproducibility-audit`.

**Inspeciona:**
- rastreabilidade de requisito a pacote, artefato e verificação;
- schemas, compatibilidade e versionamento de interfaces;
- consistência de estados e transições;
- cobertura de sucesso, erro, vazio, limites, timeout, cancelamento e retomada;
- testes unitários, contrato, integração, E2E e regressão pertinentes;
- integridade dos artefatos, proveniência e reprodutibilidade.

**Gate PASS quando:** critérios de aceitação estão rastreáveis, os contratos são consistentes e as verificações necessárias possuem evidência independente suficiente.

**Gate FAIL quando:** requisito obrigatório fica sem cobertura, há incompatibilidade material, artefato inválido ou regressão demonstrada.

**Gate BLOCKED/INCONCLUSIVE quando:** testes, fixtures, ambiente ou critérios não estão disponíveis ou são insuficientes.

**Saída obrigatória:** matriz requisito→teste→evidência, defeitos, lacunas, regressões, cobertura e veredicto.

### 7.5 Refinement Gate Agent — `gate.refinement`

**Missão:** transformar a divergência em uma arquitetura coesa, reduzindo duplicação e complexidade sem eliminar requisitos, evidências ou alternativas relevantes.

**Skill base reutilizável:** `agent-workflow-orchestration`, `system-architecture` e `code-review`.

**Inspeciona:**
- redundância, acoplamento e complexidade acidental;
- compatibilidade entre propostas e decisões dos outros gates;
- contradições, interfaces incompletas e dependências não representadas;
- requisitos perdidos durante síntese/compactação;
- loops de revisão sem progresso e custos de coordenação;
- clareza da especificação, migração incremental e limites não resolvidos.

**Gate PASS quando:** a proposta consolidada preserva requisitos e proveniência, resolve conflitos decidíveis, mantém questões humanas explícitas e reduz complexidade sem quebrar contratos.

**Gate FAIL quando:** a síntese perde requisito/evidência, mascara conflito, introduz incoerência ou tenta contornar outro gate.

**Gate BLOCKED/INCONCLUSIVE quando:** há conflito que exige decisão humana ou falta evidência para escolher entre alternativas.

**Saída obrigatória:** mudanças de refinamento, itens preservados, conflitos, decisões requeridas, regressões potenciais e veredicto.

O Refinement Gate não tem autoridade para substituir um FAIL de segurança, viabilidade, desempenho ou qualidade. Ele reabre o ciclo, prepara uma revisão corrigida e solicita nova avaliação dos gates afetados.

## 8. Protocolo comum de gate

Todos os cinco revisores recebem o mesmo identificador imutável de artefato/snapshot e um escopo de inspeção explícito. Na primeira rodada, cada revisor analisa seu domínio sem ver os veredictos dos outros; isso reduz ancoragem e conformidade por maioria. Depois, o controlador confronta os relatórios.

### 8.1 Gate Report

Cada revisor produz estrutura equivalente a:

```json
{
  "schema_version": "0.1.0",
  "report_id": "gate-report-id",
  "gate_id": "gate.security",
  "agent_profile_version": "0.1.0",
  "task_id": "task-id",
  "artifact_snapshot_id": "snapshot-id",
  "artifact_digest": "sha256:...",
  "review_round": "INDEPENDENT | RECHECK",
  "scope": ["architecture/diamond-agent-orchestration.md"],
  "verdict": "PASS | FAIL | BLOCKED | NOT_RUN | UNKNOWN | INCONCLUSIVE",
  "checks": [
    {
      "check_id": "SEC-001",
      "result": "PASS | FAIL | UNKNOWN | NOT_APPLICABLE",
      "finding": "descrição objetiva",
      "severity": "critical | high | medium | low | info",
      "evidence_refs": ["evidence-id"],
      "requirement_ids": ["requirement-id"]
    }
  ],
  "blocking_findings": [],
  "residual_risks": [],
  "required_actions": [],
  "limitations": [],
  "created_at": "RFC3339"
}
```

O schema canônico deverá ser validado e versionado antes da implementação.

### 8.2 Regras de decisão

- Não existe aprovação por maioria nem média de scores entre gates.
- Todo gate obrigatório deve estar em `PASS` para o marco avançar.
- `FAIL` reabre o desenho; `BLOCKED` exige remover o bloqueio; `INCONCLUSIVE`, `UNKNOWN` e `NOT_RUN` não contam como aprovação.
- `NOT_APPLICABLE` exige justificativa, escopo e referência verificável; não é um PASS automático.
- Risco residual material exige aceitação explícita por autoridade humana compatível com o risco.
- O controlador valida schema, snapshot, proveniência e completude; o LLM não altera diretamente o estado do gate.
- Somente o verificador independente produz veredicto de aceitação técnica de artefatos executáveis.

### 8.3 Rodadas de revisão

1. **Rodada independente:** cinco relatórios produzidos sobre o mesmo snapshot.
2. **Confronto:** agrupar achados equivalentes, preservar divergências e ligar cada achado aos requisitos.
3. **Refinamento:** atualizar proposta e criar novo snapshot; não editar evidências antigas.
4. **Revisão seletiva:** repetir todos os gates afetados pela mudança; repetir todos os gates obrigatórios no marco final.
5. **Verificação independente:** validar artefatos, testes e critérios fora do agente implementador.

## 9. Concorrência, estado e prevenção de conflitos

- Paralelizar somente nós independentes do TaskGraph.
- Leituras paralelas usam snapshot consistente.
- Escritas no mesmo arquivo, migrações, commits e efeitos compartilhados são serializados ou isolados em worktrees.
- Cada patch identifica snapshot base, hashes esperados, arquivos, efeitos, política, plano de teste e checkpoint.
- Conflitos de estado geram `STATE_CONFLICT` e replanejamento; nunca aplicar patch por correspondência aproximada.
- Timeouts, cancelamento, retry, idempotência e retomada são definidos por tipo de ação.
- Ferramentas não podem herdar privilégios do modelo; Policy Gate valida cada operação.

## 10. Estados e eventos

Estados mínimos da tarefa:

`RECEIVED → CLASSIFIED → CONTEXT_READY → PLANNED → DIVERGING → CONFRONTING → CONVERGING → REFINING → VERIFYING → ACCEPTED`

Estados laterais: `BLOCKED`, `CANCELLED`, `FAILED`, `INCONCLUSIVE`, `REPLAN_REQUIRED`.

Eventos sugeridos:

- `DIAMOND_TASK_RECEIVED`
- `DIAMOND_CONTEXT_BUILT`
- `DIAMOND_TASK_GRAPH_PROPOSED`
- `DIAMOND_WORKER_DISPATCHED`
- `DIAMOND_WORKER_RESULT_RECORDED`
- `DIAMOND_EVIDENCE_ADDED`
- `DIAMOND_CONFLICT_DETECTED`
- `DIAMOND_CONVERGENCE_PROPOSED`
- `DIAMOND_REFINEMENT_REQUESTED`
- `DIAMOND_GATE_REPORT_RECORDED`
- `DIAMOND_GATE_BLOCKED`
- `DIAMOND_VERIFICATION_FINISHED`
- `DIAMOND_OUTPUT_ACCEPTED`

Eventos são append-only. Correções geram novos eventos e relações de supersessão; não reescrevem o histórico.

## 11. Critérios de aceitação da arquitetura

A especificação só poderá avançar para protótipo quando:

1. cada requisito do usuário estiver rastreado até componente, contrato e critério de aceitação;
2. o TaskGraph for validado como DAG e suas fronteiras de delegação forem justificadas;
3. os cinco perfis e schemas de gate estiverem definidos e versionados;
4. o Security Gate tiver threat model e testes negativos;
5. o Feasibility Gate tiver inventário de capacidades e plano incremental;
6. o Performance Gate tiver baseline e plano de benchmark no hardware/runtime-alvo;
7. o Quality Gate tiver matriz de testes e rastreabilidade;
8. o Refinement Gate confirmar que a síntese não perdeu requisito nem ocultou conflitos;
9. memória e evidência mantiverem proveniência e isolamento;
10. o runtime separar planejamento, autorização, execução e verificação;
11. limites desconhecidos forem explicitados, não preenchidos com estimativas tratadas como fatos;
12. a proposta passar por revisão humana apropriada.

## 12. Plano incremental proposto

### Fase 0 — Contrato e perfis de gate
- formalizar Task, WorkPackage, WorkerResult, GateReport, EvidenceRef e ConvergenceDecision;
- registrar os cinco perfis e mapear Skills reutilizáveis;
- definir máquina de estados e eventos;
- criar matriz de rastreabilidade e fixtures de revisão;
- manter `may_execute=false` nesta fase.

### Fase 1 — Protótipo determinístico de losango

**Estado:** protótipo implementado em `experiments/prototypes/diamond_orchestrator.py`; suíte de contrato em `test_diamond_orchestrator.py`.

Capacidades implementadas no protótipo:
- consumir o contrato existente de TaskGraph, validar status, nós, arestas, ordem topológica, work packages, snapshot e contexto;
- receber WorkerResult externo, validar task/workspace/snapshot/context bundle e recusar IDs duplicados;
- confrontar afirmações por `subject_key`, agrupar duplicatas e preservar pares SUPPORTS/CONTRADICTS sem votação;
- expor afirmações sem referências de evidência como unsupported;
- registrar resoluções de conflito somente com referência e autoridade HUMAN ou INDEPENDENT_VERIFIER, mantendo `RESOLUTION_RECORDED_NOT_REVERIFIED`;
- gerar os cinco GateReviewPacket com o mesmo snapshot/digest e instruções independentes;
- validar GateReport versionado, vinculado a tarefa/snapshot/digest, permitir RECHECK sem apagar histórico;
- bloquear a consolidação quando faltar work package, houver WorkerResult não concluído, conflito sem decisão ou gate que não esteja em PASS;
- exigir IndependentVerification PASS e referências antes de compor DeliveryManifest;
- integrar eventos opcionalmente ao ExecutionLedger existente, falhando fechado se o append falhar.

**Limites:** não chama modelos, não despacha workers, não executa ferramentas/patches, não verifica a validade das fontes referenciadas, não autoriza delegação e não substitui Policy Gate, AIVP, runner isolado ou autoridade de evidência. Workers e relatórios são entradas externas tipadas; seu conteúdo não vira fato verificado apenas por passar no schema.

Exemplo de composição (o chamador fornece o TaskGraph já produzido pelo planner):

```python
from diamond_orchestrator import DiamondOrchestrator

diamond = DiamondOrchestrator(
    task_graph,
    artifact_digest=sha256_do_snapshot_revisado,
    ledger=execution_ledger,  # opcional: ExecutionLedger existente
)
review_packets = diamond.build_review_packets(("architecture/diamond-agent-orchestration.md",))
# O runtime/adaptador externo executa os workers e revisores e devolve resultados tipados.
diamond.record_worker_result(worker_result)
confrontation = diamond.confront()
proposal = diamond.converge(conflict_resolutions)
diamond.submit_gate_report(gate_report)
summary = diamond.gate_summary()
# Somente após os cinco gates PASS e relatório independente PASS:
manifest = diamond.accept(independent_verification)
```

A API não tem dispatch oculto: `review_packets` e `WorkerResult` são contratos para um runtime futuro ou chamador externo.

### Fase 2 — Integração com inferência local
- implementar adaptador para o servidor local;
- emitir Capability Report real;
- medir contexto, KV Cache, RAM/VRAM, CPU/GPU, energia e latência;
- ativar concorrência gradualmente por benchmark, com fallback e backpressure.

### Fase 3 — Execução controlada
- integrar Policy Gate, sandbox de SO, Execution Supervisor e AIVP;
- adicionar worktrees, locks e PatchProposal/PatchApplyReceipt;
- habilitar escrita apenas após validação de isolamento e autorização.

### Fase 4 — Operação adaptativa
- ajustar fan-out, prioridade e concorrência por evidência de benefício;
- comparar tarefas aceitas, qualidade, latência e recursos;
- promover somente mecanismos que passem benchmark, segurança e não regressão.

## 13. Estado atual e limitações

Estado verificado após a implementação experimental desta branch:

- o Task Planner interdisciplinar continua gerando TaskGraph proposto; não despacha subagentes nem executa tarefas;
- `diamond_orchestrator.py` integra o contrato TaskGraph ao registro, confrontação, convergência, gates e DeliveryManifest determinístico;
- os cinco perfis são convertidos em GateReviewPacket e seus GateReport são validados; isso ainda não instancia cinco processos de modelo;
- a integração de Agent Skills continua sendo uma fachada experimental e mantém `may_execute=false`;
- os contratos de eficiência e inference runtime são propostas; scheduler adaptativo e benchmark real por backend/hardware continuam pendentes;
- AIVP, Policy Gate, autoridade de evidência e execução isolada possuem protótipos/contratos com limitações; não são uma autoridade de produção integrada;
- o repositório possui Skills reutilizáveis para modelagem de ameaças, arquitetura, orquestração, perfilamento, testes e revisão.

A implementação é um **protótipo determinístico integrado e testável**, não um runtime multiagente de produção. Nenhum modelo é chamado, nenhum worker é despachado, nenhuma ferramenta ou patch é executado e nenhum resultado de modelo é promovido a evidência verificada automaticamente.

## 14. Referências canônicas

- `AGENTS.md`
- `architecture/core-contracts.md`
- `architecture/generation-efficiency-standard.md`
- `architecture/inference-runtime.md`
- `architecture/domain-intelligence-and-specialization.md`
- `architecture/artifact-intelligence-verification-protocol.md`
- `architecture/agent-skills-catalog.md`
- `architecture/agent-skills-runtime-integration.md`
- `experiments/prototypes/diamond_orchestrator.py`
- `experiments/prototypes/test_diamond_orchestrator.py`
- `architecture/autonomous-execution-and-communication-standard.md`
- `architecture/control-memory-spec.md`
- `decisions/ADR-0007-interdisciplinary-task-planning.md`
- `decisions/ADR-0003-readonly-security-gate.md`
- `.agents/skills/security-threat-modeling/SKILL.md`
- `.agents/skills/performance-profiling/SKILL.md`
- `.agents/skills/test-strategy-design/SKILL.md`
- `.agents/skills/code-review/SKILL.md`
- `.agents/skills/system-architecture/SKILL.md`
- `.agents/skills/agent-workflow-orchestration/SKILL.md`
