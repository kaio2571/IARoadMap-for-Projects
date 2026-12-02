# Comparação arquitetural de referências

Data: 2026-11-28. Síntese baseada em documentação oficial, repositórios e artigos listados nas referências. Não é benchmark comparativo executado por este projeto.

## Matriz de mecanismos

| Referência | Mecanismo observado | O que estudar | O que não presumir |
|---|---|---|---|
| OpenHands SDK | SDK, Agent Server, workspaces, ferramentas, conversas, eventos e condensadores | Fronteiras de runtime, isolamento, event model e API | Que a complexidade seja necessária para um primeiro protótipo |
| Aider | Repo map, modos ask/code/architect, edição Git, lint/test | Contexto estrutural, separação de planejamento e edição | Que repo map sozinho encontre todos os arquivos necessários |
| mini-SWE-agent | Interface minimalista baseada em shell e execução independente de ações | Loop mínimo, simplicidade, isolamento por subprocesso | Que menos código signifique melhor resultado em qualquer tarefa |
| Spec Kit | Processos spec → plan → tasks → implement e fluxos para bugs/ideias | Rastreabilidade entre intenção, plano e execução | Que especificação gerada esteja correta sem validação |
| LangGraph | Estado de grafo, checkpointers, stores, interrupts e retomada | Persistência de estado e pausa/retomada | Que adotar um framework resolva qualidade de planejamento |
| ACE | Generator, Reflector e Curator para playbooks incrementais | Aprendizado de estratégias a partir de trajetórias | Que os ganhos publicados se transfiram diretamente para coding |
| MemoryAgentBench | Avaliação de retrieval, test-time learning, long-range understanding e selective forgetting | Benchmark de capacidades de memória | Que uma única métrica de recall represente memória útil |
| STALE | Conflito implícito, resolução de estado e adaptação de política | Validade temporal e atualização de crenças | Que timestamp sozinho detecte obsolescência |
| Agent Retrieval Bench | Avaliação de recuperação de arquivos por sinais reais de workflow | Comparação lexical, RepoMap, embeddings e abstenção | Que exista um retriever vencedor universal |

## Síntese técnica

### 1. O runtime deve ser pequeno no núcleo e extensível nas bordas
mini-SWE-agent é uma referência para manter o loop de ação simples e observável. OpenHands é referência para interfaces e isolamento mais completos. A arquitetura própria deve começar com um núcleo pequeno, sem impedir workspaces remotos, múltiplas ferramentas ou clientes futuros.

### 2. Contexto precisa ser estrutural e orientado pela tarefa
Aider e Agent Retrieval Bench sustentam a necessidade de estudar repo maps, sinais de workflow e recuperação de arquivos. Agent Retrieval Bench reporta diferenças por métrica e tarefa entre lexical, RepoMap e embeddings. Portanto, o Context Engine deve ter um roteador híbrido e permitir abstenção.

### 3. Intenção deve sobreviver à decomposição
Spec Kit oferece processos explícitos de especificação e planejamento. Nossa arquitetura deve ligar cada tarefa aos requisitos originais e aos critérios de aceitação, evitando que o plano se torne um objetivo independente.

### 4. Memória deve evoluir sem reescrever o passado
ACE sugere geração, reflexão e curadoria incremental. MemoryAgentBench e STALE mostram que recuperação, atualização e esquecimento seletivo são capacidades distintas. A memória deve ser versionada, auditável e reversível.

### 5. Continuidade precisa de estado persistido fora do modelo
LangGraph documenta checkpointers para estado de execução/thread e stores para dados duráveis. A arquitetura própria pode adotar o padrão conceitual sem assumir dependência do framework.

### 6. A conclusão deve ser determinada por evidência
Aider demonstra integração de lint e testes; OpenHands separa agente, ferramentas e validação de ações. Nosso Completion Gate deve receber resultados de verificadores externos e não aceitar texto do modelo como prova.

## Arquitetura recomendada para o primeiro protótipo

- Um único executor.
- Um planner com tarefas tipadas.
- Estado persistido em armazenamento simples.
- Ferramentas de shell e filesystem isoladas.
- Busca lexical e mapa estrutural antes de embeddings.
- Memória histórica sob demanda.
- Verificador independente.
- Controlador de convergência determinístico.
- Logs append-only e checkpoints.

Multiagentes, grafo complexo, banco vetorial e execução distribuída ficam adiados até um benchmark demonstrar necessidade.

## Referências primárias

- OpenHands SDK: https://github.com/OpenHands/software-agent-sdk
- OpenHands architecture: https://docs.openhands.dev/sdk/arch/overview
- Aider modes: https://aider.chat/docs/usage/modes.html
- Aider lint/test: https://aider.chat/docs/usage/lint-test.html
- mini-SWE-agent: https://github.com/SWE-agent/mini-swe-agent
- Spec Kit: https://github.com/github/spec-kit
- LangGraph persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- ACE: https://arxiv.org/abs/2510.04618
- MemoryAgentBench: https://proceedings.iclr.cc/paper_files/paper/2026/hash/fd1eff9dd295df50a41f2521942fa31d-Abstract.html
- STALE: https://arxiv.org/abs/2605.06527
- Agent Retrieval Bench: https://arxiv.org/abs/2607.24882


## 7. Domain-aware classification and specialization

The DISS design is informed by four complementary reference directions:

| Reference | Mechanism / evidence | Architectural implication | Limitation |
|---|---|---|---|
| Select-then-Route (EMNLP 2025) | Taxonomy-guided selection narrows candidates before adaptive model routing; reports benchmark results across six tasks/domains | Use a lightweight semantic taxonomy to narrow relevant profiles/tools/models before expensive specialization | Reported gains belong to the paper's datasets and setup; not a project benchmark |
| Guarded Query Routing (online 2026) | Compares multilabel classifiers and LLM routers; explicitly evaluates out-of-domain cases | Keep multilabel output, OOD detection and abstention; do not force every prompt into a known domain | Three target domains and selected datasets do not represent all knowledge areas |
| Google Cloud agent design guidance (reviewed 2026-11-13) | Calls out ambiguity, no-match, task fit, context, grounding and security | Model ambiguity and out-of-taxonomy states; choose the simplest suitable architecture | Vendor architecture guidance, not a DISS benchmark |
| Google Cloud core agent concepts | Describes model specialization/routing and grounding as separate concerns | Separate domain knowledge retrieval from model capability selection | General architectural guidance; specific implementation remains workload-dependent |

### Decision derived for this project

Adopt an extensible, hierarchical and multilabel domain registry with guarded resolution. Domain classification produces a versioned hypothesis and evidence; it does not decide the solution or authorize execution. The Context Engine retrieves only the relevant specialist profile and sources, while the Task Planner retains secondary-domain requirements.

The default is not a multi-agent swarm. Begin with one executor plus domain-specific context and tools. Introduce specialist execution agents only when isolated work contracts and measured benefits justify the orchestration cost.

Canonical specification: [DISS](../architecture/domain-intelligence-and-specialization.md). Evaluation protocol: [Domain Routing Benchmark](../experiments/domain-routing-benchmark.md).
