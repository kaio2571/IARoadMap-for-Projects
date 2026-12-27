# IA Roadmap for Projects

> Pesquisa e desenvolvimento de uma arquitetura confiável para sistemas de engenharia de software assistida por modelos.

**Estado:** pesquisa exploratória em evolução, com especificações arquiteturais, decisões documentadas, protótipos determinísticos, ferramentas experimentais e exemplos de interface submetidos a validações delimitadas. O repositório não representa uma plataforma de engenharia integrada ou pronta para produção.

**Idioma principal:** português.  
**Repositório:** público.  
**Branch principal:** `main`.  
**Licença:** ainda não definida.

> **Aviso de licença:** a publicação pública não concede, por si só, autorização de reutilização, modificação, distribuição ou uso comercial. Código, bibliotecas, marcas, fontes e recursos de terceiros permanecem sujeitos às condições dos respectivos titulares. Não presumir uma licença coletiva para o repositório.

---

## Objetivo

Investigar, especificar e validar mecanismos que permitam a sistemas baseados em modelos compreender, criar, modificar, testar e manter projetos de software de maneira consistente ao longo de tarefas e sessões prolongadas.

A pesquisa considera compreensão estrutural de projetos, ingestão e recuperação de contexto, memória com proveniência, identificação de domínios, planejamento interdisciplinar, execução controlada, prevenção de ciclos improdutivos, verificação independente e engenharia de interfaces.

O objetivo não é prometer geração perfeita ou autonomia irrestrita. É investigar como produzir progresso verificável, reduzir regressões e tornar explícitos os limites de cada mecanismo.

## Princípios

1. **Progresso verificável:** uma etapa só representa avanço quando produz evidência, artefato validado ou redução mensurável de incerteza.
2. **Contexto seletivo:** recuperar o conjunto suficiente de informações relevantes, respeitando orçamento e escopo.
3. **Memória com proveniência:** registrar origem, revisão, estado, confiança e validade; memória não substitui a fonte atual.
4. **Controle determinístico:** regras críticas devem ser representadas por código, contratos, políticas e verificadores, não apenas por instruções em linguagem natural.
5. **Prevenção de estagnação:** detectar repetição sem progresso e exigir mudança de estratégia.
6. **Continuidade:** preservar comportamentos aceitos e revalidá-los após mudanças.
7. **Verificação independente:** a autodeclaração do executor não é prova de conclusão.
8. **Entrega consolidada:** relacionar escopo, alterações, testes, limitações e evidências.
9. **Segurança e reversibilidade:** aplicar privilégio mínimo, isolamento, checkpoints e recuperação proporcionais ao risco.
10. **Adaptação experimental:** não promover uma técnica como universal sem avaliação comparativa e evidência.

## Contrato operacional para agentes

O [AGENTS.md](AGENTS.md) é o Contrato Operacional Mestre para agentes que atuam neste repositório ou em projetos que adotem formalmente o IA Roadmap.

Ele estabelece precedência de instruções, inspeção do estado atual, recuperação de contexto, preservação do baseline, planejamento, controle de escopo, validação independente e comunicação baseada em evidências. Agentes devem consultar as normas especializadas aplicáveis à tarefa; o contrato mestre não as substitui.

Toda mudança abrangida pelo Roadmap deve respeitar a [Norma do Ciclo de Engenharia de Mudanças e Gates de Merge](architecture/software-change-lifecycle.md), incluindo definição dos testes antes do patch, validação dos fluxos integrados e aprovação dos checks no SHA exato que será integrado.

Especificação, protótipo, implementação, integração, validação e operação em produção são estados diferentes. A existência de código ou de CI verde não autoriza afirmar capacidades que não foram efetivamente verificadas.

A skill [Governança estrita de tarefas](skill-packs/strict-task-governance/SKILL.md) complementa as normas com oito regras: escopo, anti-overengineering, anti-loop, anti-alucinação, anti-deriva, anti-silêncio, anti-complacência e anti-fragmentação. Ela é um recurso de instrução; sua presença não comprova carregamento automático ou enforcement determinístico no runtime.

---

## Estrutura do repositório

A tabela mapeia cada diretório de primeiro nível da raiz. As subdivisões mais relevantes são indicadas na descrição.

| Pasta | Papel |
|---|---|
| `.agents/` | Instruções e biblioteca de Agent Skills, com catálogo, metadados e workflows especializados para agentes. |
| `.github/` | Configuração de automação e integração contínua; `.github/workflows/` contém os workflows dos protótipos, da extensão Firefox e da comparação visual do Arcade. |
| `architecture/` | Especificações arquiteturais, contratos, normas, protocolos, políticas, padrões de engenharia e modelos de segurança. |
| `decisions/` | Registros de decisões arquiteturais (ADRs), alternativas, justificativas e limites das decisões documentadas. |
| `examples/` | Quatro exemplos independentes de interface web: Glass UI, Local Studio, Gerador de Currículos e Conecta. |
| `experiments/` | Benchmarks, matrizes de avaliação, experimentos e protótipos executáveis; inclui `browser-extension/` e `prototypes/`. |
| `extension/` | Código da WebExtension Firefox Prompt Injector, com adaptador de chat, runtime local, bibliotecas, agente e testes. |
| `games/` | IA Roadmap Arcade, página estática com quatro jogos, ativos locais, documentação e testes. |
| `knowledge/` | Repositório canônico de conhecimento versionado, com catálogo, entradas Markdown, schemas, fontes e validador. |
| `references/` | Materiais de referência; `web-design/` contém o HTML utilizado nos estudos de composição de interfaces. |
| `research/` | Pesquisas comparativas, auditorias de fontes, estudos de arquitetura, benchmarks e observações de projetos e comunidades. |
| `resources/` | Recursos reutilizáveis, biblioteca de ícones, Explorer, manifestos, CLI e documentação de síntese de voz. |
| `roadmap/` | Roadmaps de Browser–Repository Bridge, DISS, Web Engineering, Backend Engineering, eficiência de geração e Knowledge Repository. |
| `skill-packs/` | Pacotes ZIP de skills para QA, segurança e experiência visual, além da skill de governança estrita em sua pasta própria. |
| `tools/` | Ferramentas auxiliares; `visual/` contém a comparação automatizada do Arcade. |

Arquivos relevantes na raiz:

- [AGENTS.md](AGENTS.md) — contrato operacional mestre.
- [CONSOLIDATION-REPORT-2026-12-09.md](CONSOLIDATION-REPORT-2026-12-09.md) — relatório da consolidação de quatro frentes de trabalho em 9 de dezembro de 2026.
- [README.md](README.md) — visão geral e índice do repositório.
- `.gitmodules` — configuração dos submódulos Git, incluindo a coleção Lucide.

---

## Normas e protocolos

Esta seção apresenta os cinco documentos transversais centrais solicitados. A publicação de uma norma não significa que todos os mecanismos descritos estejam implementados no runtime.

### Software Change Lifecycle

[**Norma do Ciclo de Engenharia de Mudanças e Gates de Merge**](architecture/software-change-lifecycle.md)

Norma operacional transversal para mudanças de código, documentação, testes, configuração, dados, infraestrutura e integrações.

Define sete gates:

1. Auditoria.
2. Arquitetura.
3. Testes.
4. Implementação.
5. Integração.
6. CI.
7. Merge.

Exige mapeamento de impacto, contratos explícitos, definição de testes antes da implementação, alterações mínimas e reversíveis, validação integrada e checks aprovados no SHA exato que será integrado.

**Estado:** norma documentada como contrato operacional. Sua existência não significa que todas as etapas sejam aplicadas automaticamente por um runtime.

### Full Context Ingestion

[**Full Context Ingestion (FCI)**](architecture/full-context-ingestion.md)

Proposta arquitetural para disponibilizar o conteúdo integral do conjunto elegível de arquivos de um snapshot de projeto, com manifesto, hashes, orçamento e exclusões explícitas.

Define dois modos complementares:

- **Full Context Mode:** empacotamento simultâneo do conjunto elegível, sem resumo, reordenação ou truncamento silencioso.
- **Deep Inspection Mode:** leitura integral sequencial em lotes determinísticos, preservando offsets, hashes, estado de leitura e checkpoints.

A especificação diferencia arquivos textuais, binários, symlinks, segredos e arquivos fora do escopo autorizado.

**Limite:** a FCI permanece uma proposta arquitetural, não implementada como mecanismo integral no runtime. Leitura sequencial não equivale à presença simultânea de todos os arquivos na janela de contexto nem garante compreensão perfeita.

Relacionado: [Benchmark Full Context vs. Retrieval](experiments/full-context-benchmark.md).

### Autonomous Execution and Communication Standard

[**Norma de Execução Autônoma, Evidência e Comunicação**](architecture/autonomous-execution-and-communication-standard.md)

Norma arquitetural proposta para reduzir interrupções desnecessárias, favorecer continuidade segura e impedir declarações prematuras de conclusão.

Define classes de mensagem, estados de execução, critérios de intervenção humana, transições de um ciclo de trabalho e gates de comunicação. Exige que mensagens intermediárias tenham valor verificável e que bloqueios reais sejam distinguidos de trabalho que pode continuar autonomamente.

**Limite:** está documentada como especificação. A aplicação automatizada integral depende de integração com máquina de estados, ledger, validadores e gates no runtime.

### Artifact Intelligence & Verification Protocol

[**AIVP — Artifact Intelligence & Verification Protocol**](architecture/artifact-intelligence-verification-protocol.md)

Protocolo de inspeção e verificação de artefatos digitais.

Estabelece distinções entre descoberta, inspeção de metadados, leitura parcial, leitura integral, análise, execução, teste e validação. Exige proveniência, identificação do snapshot, integridade dos arquivos, evidência de execução real e verificação independente.

Também define estados como `NOT_INSPECTED`, `DISCOVERED`, `PARTIALLY_READ`, `FULLY_READ`, `ANALYZED`, `EXECUTED`, `TESTED`, `VALIDATED`, `INCONCLUSIVE` e `FAILED`.

**Limite:** especificação arquitetural proposta. Não representa um sistema completo de inspeção e validação em produção. Os protótipos associados ainda possuem limitações de confiança, isolamento e atestação.

### Domain Intelligence & Specialization

[**DISS — Domain Intelligence & Specialization System**](architecture/domain-intelligence-and-specialization.md)

Arquitetura para identificar domínio, intenção, subáreas e disciplinas relacionadas a uma solicitação, recuperar contexto especializado e orientar planejamento conforme métodos, tecnologias, restrições e evidências pertinentes.

A pesquisa abrange taxonomia hierárquica e multilabel, resolução com estados de incerteza, perfis especializados, pesquisa baseada em evidência, avaliação tecnológica, planejamento interdisciplinar e benchmarks.

**Estado:** há protótipos experimentais das Fases 1 a 5. Integração no runtime de produção, classificação semântica calibrada, conectores reais de pesquisa, curadoria especializada e Verification Engine permanecem pendentes.

### Outros documentos de arquitetura

O diretório [architecture/](architecture/) também contém:

**Núcleo, orquestração e memória**
- [Arquitetura inicial](architecture/initial-architecture.md).
- [Contratos do núcleo](architecture/core-contracts.md).
- [Orquestração Diamond](architecture/diamond-agent-orchestration.md).
- [Especificação de controle e memória](architecture/control-memory-spec.md).
- [Arquitetura do catálogo de Agent Skills](architecture/agent-skills-catalog.md).
- [Integração experimental do runtime de Agent Skills](architecture/agent-skills-runtime-integration.md).

**Contexto, recuperação e eficiência**
- [Política de recuperação](architecture/retrieval-policy.md).
- [Norma de eficiência de geração](architecture/generation-efficiency-standard.md).
- [Norma de manipulação inteligente de código](architecture/intelligent-code-manipulation.md).
- [Arquitetura do runtime de inferência](architecture/inference-runtime.md).

**Segurança, execução e conhecimento**
- [Browser–Repository Bridge](architecture/browser-repository-bridge.md).
- [Bridge Protocol v0](architecture/bridge-protocol-v0.md).
- [Threat Model da Browser–Repository Bridge](architecture/threat-model-browser-repository-bridge.md).
- [Policy Core e Prompt Assembler](architecture/policy-core-and-prompt-assembler.md).
- [Knowledge Repository e Prompt Injector](architecture/knowledge-repository-prompt-injector.md).
- [Strict Progress Gate v1.1](architecture/strict-progress-gate-v1.1.md).

**Padrões de engenharia e interface**
- [Padrão de engenharia backend](architecture/backend-engineering-standard.md).
- [Padrão de engenharia frontend](architecture/frontend-engineering-standard.md).
- [Padrão de engenharia web](architecture/web-design-standard.md).
- [Especificação de referência visual web](architecture/web-design-reference-spec.md).
- [Especificação de materialidade e movimento](architecture/web-design-material-motion-spec.md).
- [Perfil visual de glassmorphism](architecture/glassmorphism-visual-profile.md).

---

## Protótipos experimentais

Os protótipos em [experiments/prototypes/](experiments/prototypes/) são implementações de referência para testar contratos, algoritmos determinísticos, estados e mecanismos de validação. Não devem ser apresentados como subsistemas de produção sem integração, isolamento, segurança e validação correspondentes.

### 1. Execution Control

[**execution_control.py**](experiments/prototypes/execution_control.py)

Protótipo de controle de execução com Execution Ledger em SQLite, cadeia de integridade SHA-256, máquina de estados com transições validadas, Communication Gate e Completion Gate.

O ledger utiliza transações SQLite, `synchronous=FULL`, encadeamento de hashes e triggers contra alterações e remoções comuns.

**Limites:** não oferece imutabilidade forte contra um processo que controla o banco. O Communication Gate utiliza heurísticas lexicais e pode apresentar falsos positivos ou negativos. O Completion Gate depende de evidências fornecidas por componentes externos confiáveis e não comprova sozinho a execução real ou a correção de testes e artefatos.

Testes: [test_execution_control.py](experiments/prototypes/test_execution_control.py).

### 2. Evidence Authority

[**evidence_authority.py**](experiments/prototypes/evidence_authority.py)

Protótipo de emissão e verificação de recibos HMAC-SHA256 vinculados a um snapshot, para evidências de artefatos e observações de execução de testes.

Verifica assinaturas, hashes, caminhos relativos, integridade dos arquivos, códigos de saída, identidade do snapshot e presença de evidências obrigatórias.

**Limites:** não executa testes. Recebe observações que precisam ser produzidas por um runner confiável. HMAC demonstra posse da chave, não identidade física do processo nem isolamento do executor. A chave em memória não constitui autoridade criptográfica isolada de produção. Permanecem riscos de TOCTOU e dependência de um snapshot verificável.

Testes: [test_evidence_authority.py](experiments/prototypes/test_evidence_authority.py).

### 3. Constrained Test Runner

[**constrained_test_runner.py**](experiments/prototypes/constrained_test_runner.py)

Executor experimental de comandos associados a perfis fixos, com execução sem shell, diretório de trabalho definido, ambiente reduzido, limites POSIX de recursos, timeout, encerramento do grupo de processos, captura limitada de stdout/stderr e digest do workspace antes e depois.

**Limite de segurança:** ainda **não é um sandbox**. Não restringe efetivamente o acesso ao filesystem ou à rede, e o processo continua executando com a identidade e permissões do usuário. Limites POSIX controlam recursos, mas não fornecem isolamento de sistema operacional. O protótipo não emite recibos assinados nem comprova identidade isolada de runner.

Testes: [test_constrained_test_runner.py](experiments/prototypes/test_constrained_test_runner.py).

### 4. Loop Guard

[**loop_guard.py**](experiments/prototypes/loop_guard.py)

Protótipo determinístico e independente de provedor para detectar repetição improdutiva e acompanhar progresso verificável.

Implementa assinaturas canônicas de ações, identificação de falhas repetidas no mesmo estado, normalização de erros, allowlist de retry para determinadas falhas transitórias, histórico de falhas, exportação/importação de estado e acompanhamento de evidências, requisitos satisfeitos, bloqueios resolvidos e artefatos validados.

**Limites:** depende de um hash de estado fornecido pelo chamador. Não identifica todos os loops semânticos que usam comandos diferentes sem produzir progresso. Os limites de tentativas são configuráveis e não há persistência SQLite integrada. O protótipo não executa, autoriza ou coloca ações em sandbox.

Testes: [test_loop_guard.py](experiments/prototypes/test_loop_guard.py).

### 5. Domain Resolver

[**domain_resolver.py**](experiments/prototypes/domain_resolver.py)

Baseline determinístico lexical e hierárquico/multilabel do DISS. Utiliza uma taxonomia inicial versionada de 26 nós e retorna domínio principal, domínios secundários, subdomínios, intenção sugerida, trechos de evidência e offsets, ranking de candidatos, estado de resolução, indicações de artefatos/ambiente e informações ausentes.

Os estados incluem `RESOLVED`, `MULTI_DOMAIN`, `PROVISIONAL`, `NEEDS_CLARIFICATION`, `OUT_OF_TAXONOMY` e `BLOCKED_POLICY`.

**Limites:** é um baseline lexical, não um classificador semântico. Os scores não são probabilidades calibradas. A taxonomia é inicial e não representa todo o conhecimento existente. Correções afetam a resolução corrente, não treinam automaticamente um modelo global. O resolver não autoriza ações nem substitui políticas de segurança.

Arquivos relacionados:
- [Taxonomia inicial](experiments/prototypes/domain_taxonomy.json).
- [Casos de roteamento](experiments/prototypes/domain-routing-cases.json).
- [Avaliador](experiments/prototypes/evaluate_domain_resolver.py).
- [Testes](experiments/prototypes/test_domain_resolver.py).

### 6. Interdisciplinary Planner

[**interdisciplinary_planner.py**](experiments/prototypes/interdisciplinary_planner.py)

Protótipo que transforma entradas estruturadas em um TaskGraph direcionado e acíclico. Organiza domínios, requisitos, work packages, dependências, contratos entre disciplinas, interfaces versionadas, conflitos, critérios de verificação por domínio e critérios de integração.

Conflitos não resolvidos bloqueiam a construção do plano. Work packages multidisciplinares podem permanecer como unidades únicas quando isso for coerente. Delegação é apenas sinalizada como candidata quando há independência, contexto isolável, contrato, evidência e benefício mensurável superior ao custo adicional.

**Limites:** o chamador precisa fornecer requisitos e pacotes estruturados. O protótipo não faz extração semântica automática completa, não decide trade-offs, não despacha agentes, não executa tarefas, não autoriza ferramentas e não modifica arquivos. O TaskGraph é uma proposta, não uma execução.

Testes: [test_interdisciplinary_planner.py](experiments/prototypes/test_interdisciplinary_planner.py).

### Outros protótipos e ferramentas

Além dos seis componentes acima, a pasta contém:

- **Agent Skills Registry:** [agent_skills_registry.py](experiments/prototypes/agent_skills_registry.py) valida o catálogo e os metadados das skills.
- **Agent Skills Runtime:** [agent_skills_runtime.py](experiments/prototypes/agent_skills_runtime.py) prepara contexto especializado e um DAG proposto a partir de skills e dados DISS. Não executa modelos, agentes ou comandos; `may_execute=false` permanece invariável.
- **Context Memory:** [context_memory.py](experiments/prototypes/context_memory.py) protótipo de memória contextual com proveniência.
- **Memory Retrieval Benchmark:** [benchmark_memory_retrieval.py](experiments/prototypes/benchmark_memory_retrieval.py) avaliação experimental de recuperação.
- **Domain Profile Registry:** [domain_profile_registry.py](experiments/prototypes/domain_profile_registry.py) registro versionado de perfis, montagem de Domain Context Bundle, isolamento por workspace e cache derivado.
- **Domain Research:** [domain_research.py](experiments/prototypes/domain_research.py) Research Policy, Evidence Ledger, planejamento de lacunas e avaliação de tecnologias.
- **DISS Benchmark:** [diss_benchmark.py](experiments/prototypes/diss_benchmark.py) avaliador determinístico de roteamento, métricas multilabel/hierárquicas, OOD, ambiguidade e diagnósticos de calibração.
- **Diamond Orchestrator:** [diamond_orchestrator.py](experiments/prototypes/diamond_orchestrator.py) núcleo determinístico que recebe um TaskGraph e resultados externos, verifica contratos e contradições e prepara gates. Não instancia nem despacha agentes.
- **Policy Engine:** [policy_engine.py](experiments/prototypes/policy_engine.py) protótipo de política e montagem de contexto.
- **Sandbox Capability Probe:** [sandbox_capabilities.py](experiments/prototypes/sandbox_capabilities.py) consulta capacidades Linux e compila um plano bubblewrap offline. O plano é marcado `PLAN_ONLY_NOT_EXECUTABLE`; não executa sandbox nem prova que os controles estejam ativos.
- **Ollama Embedding Adapter:** [ollama_embedding_adapter.py](experiments/prototypes/ollama_embedding_adapter.py) adaptador experimental para integração local com Ollama; uso de modelo real continua sujeito a validação.
- **Firefox Native Messaging Host:** [native_messaging_host.py](experiments/prototypes/native_messaging_host.py) e [install_firefox_native_host.py](experiments/prototypes/install_firefox_native_host.py) implementam partes do spike de comunicação com o Firefox.
- **Web Site Validator:** [web_site_validator.py](experiments/prototypes/web_site_validator.py) valida um subconjunto estrutural de contratos HTML/CSS e possui testes próprios.

Os arquivos `test_*.py` cobrem contratos, regressões e comportamento dos protótipos. Arquivos JSON associados são fixtures, taxonomias, manifestos, datasets, perfis e políticas dos experimentos.

Documentação consolidada: [experiments/prototypes/README.md](experiments/prototypes/README.md).

---

## DISS — Domain Intelligence & Specialization System

O DISS é uma das principais frentes de pesquisa do repositório. Sua proposta é identificar intenção e domínio, reconhecer relações entre disciplinas, recuperar conhecimento especializado e orientar o planejamento conforme métodos, tecnologias, restrições e evidências pertinentes.

As fases documentadas incluem:

- **Fase 1 — Domain Resolver:** taxonomia inicial, resolução lexical hierárquica/multilabel, evidências, incerteza, casos de avaliação e testes.
- **Fase 2 — Domain Profile Registry:** registro JSON versionado, perfis-semente, isolamento por workspace, Domain Context Bundle, proveniência, validade, orçamento e cache derivado.
- **Fase 3 — Domain Research & Technology Evaluation:** Research Policy, Evidence Ledger, Research Gap Planner, contrato de conectores externos, catálogo e avaliador de tecnologias.
- **Fase 4 — Interdisciplinary Planner:** TaskGraph, rastreabilidade de requisitos, contratos entre domínios, conflitos e verificação integrada.
- **Fase 5 — Benchmark, Calibration and Security:** dataset multilabel versionado com 35 casos, separação de desenvolvimento/calibração/teste, métricas hierárquicas, top-k, OOD, ambiguidade e testes adversariais.

Artefatos centrais:
- [Arquitetura DISS](architecture/domain-intelligence-and-specialization.md).
- [Roadmap DISS](roadmap/domain-intelligence.md).
- [Benchmark de roteamento](experiments/domain-routing-benchmark.md).
- [Dataset DISS v1](experiments/prototypes/diss-routing-benchmark-v1.json).
- [Runner de benchmark](experiments/prototypes/diss_benchmark.py).
- [ADR-0005 — especialização](decisions/ADR-0005-domain-intelligence-specialization.md).
- [ADR-0006 — pesquisa e avaliação tecnológica](decisions/ADR-0006-domain-research-and-technology-evaluation.md).
- [ADR-0007 — planejamento interdisciplinar](decisions/ADR-0007-interdisciplinary-task-planning.md).
- [ADR-0008 — benchmark, calibração e segurança](decisions/ADR-0008-diss-benchmark-calibration-security.md).

**Limites gerais:** os rótulos do benchmark são internos e não foram revisados independentemente. A calibração é diagnóstica e não altera o runtime. B0 e B1 são os baselines executados; modelos comparativos adicionais permanecem `NOT_RUN` enquanto adaptadores e orçamentos equivalentes não existirem. A integração operacional do DISS continua pendente.

---

## Exemplos de interfaces web

O repositório contém quatro exemplos independentes, cada um voltado a demonstrar um tipo de produto e a aplicação dos padrões de engenharia web.

### Local Studio — painel de IA local

[**Abrir Local Studio**](examples/local-ai/index.html) · [Documentação](examples/local-ai/README.md)

Dashboard demonstrativo com áreas para visão geral, modelos, hardware, playground e atividade. Demonstra navegação compacta, informação progressiva, detalhes sob demanda e linguagem visual neutra.

**Limite:** protótipo de frontend. Não se conecta ao Ollama, não executa modelos, não consulta sensores reais de hardware e não persiste dados. Métricas, modelos e operações exibidos são demonstrativos.

### Glass UI — perfil de glassmorphism

[**Abrir Glass UI**](examples/glassmorphism/index.html) · [Documentação](examples/glassmorphism/README.md) · [Norma visual](architecture/glassmorphism-visual-profile.md)

Exemplo de linguagem visual opcional, com superfícies translúcidas, níveis de profundidade, reflexos, temas e estados semânticos. Inclui regras de redução de movimento/transparência, foco visível e fallback sem blur.

**Limite:** não deve ser aplicado indiscriminadamente. A documentação registra limitações de acessibilidade, testes de navegador e desempenho. Não representa certificação WCAG.

### Conecta — exemplo de rede social

[**Abrir Conecta**](examples/social-network/index.html) · [Documentação](examples/social-network/README.md)

Interface independente com feed, stories, busca, publicação local de conteúdo, curtidas, comentários, favoritos, compartilhamento, temas e diálogos.

**Limite:** perfis, contagens e notificações são demonstrativos. As interações ficam na memória da página. Não há autenticação, sincronização entre usuários, banco de dados, moderação ou entrega real de mensagens.

### Gerador de Currículos

[**Abrir Gerador de Currículos**](examples/resume-generator/index.html) · [Documentação](examples/resume-generator/README.md)

Editor em etapas com campos dinâmicos, três modelos de apresentação, temas, pré-visualização A4, impressão, importação/exportação de backup JSON e persistência local opcional.

**Limite:** não possui backend, autenticação ou sincronização. Os dados permanecem no navegador quando o usuário habilita o salvamento local. A impressão depende do navegador e deve ser conferida antes do uso.

### Validação dos exemplos

O workflow de protótipos executa o validador estrutural e os testes específicos das quatro páginas. Os níveis V0–V3 do [Roadmap de Engenharia Web](roadmap/web-engineering.md) distinguem inspeção estática, validação funcional em navegador, acessibilidade, desempenho e regressão visual. Um teste estático aprovado não comprova os demais níveis.

---

## IA Roadmap Arcade

[**Abrir Arcade**](games/index.html) · [Documentação](games/README.md) · [Evidências de implementação](games/IMPLEMENTATION-EVIDENCE.md)

Página estática local com quatro jogos:

1. Snake.
2. 2048.
3. Jogo da Memória.
4. Jogo da Velha.

Inclui controles por teclado e toque, tema claro/escuro e recordes locais para Snake e 2048 quando `localStorage` está disponível.

Não exige build, CDN, servidor de aplicação ou API. Pode ser aberta diretamente no navegador ou servida localmente. O teste [games/test_games_page.py](games/test_games_page.py) verifica contratos estruturais, existência dos jogos, identificadores HTML, dependências externas e aspectos de movimento e JavaScript.

A comparação visual automatizada utiliza Playwright/Chromium e gera capturas e métricas. Não representa, por si só, validação pixel-perfect, certificação de acessibilidade ou auditoria completa dos jogos.

---

## Biblioteca de ícones e recursos

[**Icon Explorer**](resources/icon-libraries/index.html) · [Catálogo de recursos](resources/README.md) · [Documentação da biblioteca](resources/icon-libraries/README.md) · [Instruções para agentes](resources/icon-libraries/AGENTS.md) · [Catálogo JSON](resources/icon-libraries/catalog.json) · [CLI](resources/icon-libraries/catalog_cli.py)

A biblioteca indexa **3.199 ativos**, distribuídos em três coleções principais:

| Coleção | Quantidade | Armazenamento |
|---|---:|---|
| Provider Icons | 1.019 | 1.001 SVGs + 18 ativos curados |
| Lucide 1.85.0 | 2.169 | Submódulo Git fixado |
| ChatGPT/OpenAI | 11 | SVGs versionados no repositório |
| **Total** | **3.199** | Inventário combinado |

### Provider Icons

[Documentação](resources/icon-libraries/provider-icons/README.md) · [Manifesto dos 1.001 SVGs](resources/icon-libraries/provider-icons/manifest-1001.json)

Contém 1.001 SVGs da coleção principal e 18 ativos curados do IAlocal. Os arquivos possuem nomes, caminhos, identificadores, hashes e informações de proveniência.

### Lucide Icons 1.85.0

[Manifesto](resources/icon-libraries/lucide-manifest.json) · [Índice pesquisável](resources/icon-libraries/lucide-index.json)

A coleção possui 2.169 SVGs e é mantida como submódulo Git em um commit upstream fixado. A licença da coleção é ISC; ícones derivados do Feather mantêm os avisos MIT correspondentes.

Para clonar incluindo submódulos:

    git clone --recurse-submodules https://github.com/kaio2571/IARoadMap-for-Projects.git

### ChatGPT/OpenAI

[Documentação e diretrizes](resources/icon-libraries/openai-chatgpt/README.md) · [Diretrizes dos ativos](resources/icon-libraries/openai-chatgpt/ASSET-GUIDELINES.md)

Contém 11 SVGs do DevKit, sujeitos aos termos aplicáveis e às diretrizes oficiais de marca.

### Font Awesome 4.7.0

O inventário legado de 675 SVGs permanece catalogado em [manifest.json](resources/icon-libraries/manifest.json), mas o pacote ZIP correspondente não está versionado neste repositório.

### Regras de utilização

- Consultar a biblioteca antes de procurar ou criar substitutos.
- Preservar nome, proveniência e integridade dos ativos.
- Associar logos à entidade exata, sem inferir equivalência por semelhança.
- Não presumir que as licenças das bibliotecas cubram marcas ou logos de terceiros.
- Verificar os termos dos titulares antes de distribuir ou incorporar ativos em produtos.

### Síntese de voz

[Documentação Kokoro-82M](resources/voice/kokoro/README.md) · [Manifesto](resources/voice/kokoro/manifest.json) · [Protocolo de benchmark](resources/voice/kokoro/benchmark/README.md)

O catálogo contém documentação de síntese de voz, variantes, vozes, aquisição e critérios de avaliação de qualidade, latência, memória e backends.

**Limite:** os pesos do Kokoro não estão armazenados no repositório. A documentação não significa que exista integração de produção com um runtime de voz.

---

## Extensão Firefox — Prompt Injector

[**Código da extensão**](extension/) · [Documentação](extension/README.md) · [Manifest](extension/manifest.json)

A pasta contém uma WebExtension Manifest V3 direcionada inicialmente ao Firefox Desktop e às interfaces `chatgpt.com` e `chat.openai.com`. A versão declarada na documentação da extensão é **0.9.2**.

O código inclui adaptador de conteúdo para a interface de chat, classificador local de facetas do IA Roadmap, política de fallback, recuperação de documentos, montagem determinística de contexto, anexação automática após pausa na digitação, fluxo manual, verificação de revisão e integridade, catálogo complementar, preferências e testes.

A classificação é executada localmente no navegador. A documentação descreve um modelo MLP com nove saídas: oito facetas e uma saída de abstenção `out_of_scope`.

A extensão preserva o texto digitado pelo usuário. Não clica no botão Enviar, não captura o histórico da conversa e não carrega código remoto.

**Limites:** o código e os testes não comprovam homologação prolongada no Firefox/ChatGPT real. A documentação registra essa homologação como pendente. A anexação de arquivos não transforma seu conteúdo em instrução de sistema ou desenvolvedor, nem concede permissões ao modelo.

### Experimento Native Messaging

[experiments/browser-extension/](experiments/browser-extension/) contém um experimento separado de extensão Firefox e comunicação Native Messaging.

O spike associado à ponte Browser–Repository é descrito como somente leitura, com operação inicial `project.status`. O handshake físico no Firefox e a revisão de segurança permanecem pendentes. Essa prova de conceito não deve ser confundida com uma ponte universal navegador–repositório completamente operacional.

---

## Roadmaps

A pasta [roadmap/](roadmap/) contém seis documentos que organizam fases, dependências, critérios de aceitação e gates.

### Browser–Repository Bridge

[**Roadmap**](roadmap/browser-repository-bridge.md) · [Arquitetura](architecture/browser-repository-bridge.md) · [Threat Model](architecture/threat-model-browser-repository-bridge.md) · [Bridge Protocol v0](architecture/bridge-protocol-v0.md)

Investiga a conexão entre interfaces de IA no navegador e repositórios locais por meio de adaptadores, agente local, Native Messaging, contexto, permissões, snapshots e operações controladas.

Define fases para inspeção, contratos, estado em tempo real, FCI, adaptadores, escrita controlada, execução e maturidade.

**Estado:** existem artefatos experimentais e uma extensão Firefox em desenvolvimento. Integração universal, controles completos de produção, isolamento de execução e homologação física continuam pendentes.

### Domain Intelligence & Specialization

[**Roadmap DISS**](roadmap/domain-intelligence.md) · [Arquitetura](architecture/domain-intelligence-and-specialization.md)

Organiza taxonomia, resolução de domínio, perfis especializados, pesquisa baseada em evidência, avaliação tecnológica, planejamento interdisciplinar, benchmark, calibração e segurança.

**Estado:** protótipos experimentais das fases iniciais e de avaliação estão presentes. Integração operacional e validação independente permanecem pendentes.

### Web Engineering

[**Roadmap de Engenharia Web**](roadmap/web-engineering.md) · [Padrão de engenharia web](architecture/web-design-standard.md) · [ADR-0009](decisions/ADR-0009-web-engineering-validation-gates.md)

Organiza a evolução da engenharia web por perfis de tarefa e níveis de validação V0–V3. Abrange contratos HTML/CSS, validação funcional em navegador, acessibilidade, responsividade, desempenho, fidelidade visual, regressões e segurança.

**Estado:** existe validador estático experimental executado na CI e ferramentas de comparação visual para o Arcade. Validação ampliada em navegador, acessibilidade, cross-browser, performance e hardening ainda possuem lacunas documentadas.

### Backend Engineering

[**Roadmap backend**](roadmap/backend-engineering.md) · [Padrão backend](architecture/backend-engineering-standard.md)

Pesquisa contratos de API, autorização, integridade de dados, migrações, resiliência, observabilidade, performance e segurança.

**Estado:** pesquisa e proposta documental adicionadas; implementação transversal e gates operacionais permanecem pendentes.

### Generation Efficiency

[**Roadmap de eficiência de geração**](roadmap/generation-efficiency.md) · [Norma de eficiência](architecture/generation-efficiency-standard.md) · [Norma de manipulação de código](architecture/intelligent-code-manipulation.md) · [Runtime de inferência](architecture/inference-runtime.md)

Investiga orçamento de contexto, cache, paralelismo, scheduler, cancelamento, roteamento, adaptadores e manipulação de código condicionada ao snapshot.

**Estado:** normas, arquitetura e benchmark estão documentados. Runtime, scheduler e integração ampla com provedores permanecem pendentes.

### Knowledge Repository & Prompt Injector

[**Roadmap**](roadmap/knowledge-repository-prompt-injector.md) · [Arquitetura](architecture/knowledge-repository-prompt-injector.md) · [Knowledge Repository](knowledge/README.md)

Define catálogo versionado, registro de fontes, schemas, seleção de conhecimento, montagem de contexto e injeção em interfaces suportadas.

**Estado:** o repositório possui schemas, catálogo, validador, testes e cinco templates em `draft`. A extensão Firefox possui código e workflow próprios; homologação física e maturidade de distribuição continuam pendentes.

---

## Knowledge Repository

[**Documentação**](knowledge/README.md) · [Catálogo](knowledge/catalog.json) · [Registro de fontes](knowledge/sources/registry.json) · [Validador](knowledge/validate.py)

O diretório `knowledge/` estabelece uma estrutura para conteúdo publicável e versionado. Inclui schemas para catálogo, entradas e fontes, controle de proveniência, validação de caminhos, integridade SHA-256 e testes.

Há cinco templates-base:

- [procedure.md](knowledge/entries/instructions/procedure.md).
- [uncertainty.md](knowledge/entries/instructions/uncertainty.md).
- [answer-with-evidence.md](knowledge/entries/prompts/answer-with-evidence.md).
- [compare-options.md](knowledge/entries/prompts/compare-options.md).
- [summarize-source.md](knowledge/entries/prompts/summarize-source.md).

**Estado:** os cinco templates permanecem em status `draft`. Não são conteúdo aprovado para seleção padrão. A existência do catálogo e do validador não significa que uma base especializada completa esteja disponível.

Para validar o repositório de conhecimento, consulte [knowledge/README.md](knowledge/README.md).

---

## Pesquisas e referências

A pasta [research/](research/) reúne estudos e auditorias relacionados a arquitetura, agentes, recuperação de contexto, benchmarks, ferramentas e práticas de engenharia.

Documentos principais:

- [Comparação arquitetural](research/architecture-comparison.md).
- [Benchmarks e metodologia](research/benchmarks.md).
- [Comparação de Browser–AI Bridges](research/browser-ai-bridge-comparison.md).
- [Discussões e observações comunitárias](research/discussions.md).
- [Práticas frontend/backend em 2026](research/frontend-backend-engineering-practices-2026-12-12.md).
- [Opções de distribuição de conhecimento](research/knowledge-distribution-options.md).
- [Comparação de backends de sandbox Linux](research/linux-sandbox-backends.md).
- [Memória e recuperação](research/memory-and-retrieval.md).
- [Notas de campo do Reddit](research/reddit-field-notes-2026-11-28.md).
- [Repositórios investigados](research/repositories.md).
- [Auditoria inicial de fontes](research/source-audit-2026-11-28.md).

A referência HTML [references/web-design/exemplo.html](references/web-design/exemplo.html) é utilizada nos estudos de estrutura e composição de interfaces. Não constitui wireframe universal nem autorização para reutilizar código, imagens, estilos ou outros ativos.

### Referências externas de partida

As referências abaixo são pontos de partida para comparação e pesquisa, não recomendações automáticas de adoção:

- [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk).
- [Aider](https://github.com/Aider-AI/aider).
- [SWE-agent](https://github.com/SWE-agent/SWE-agent).
- [GitHub Spec Kit](https://github.com/github/spec-kit).
- [Pi coding agent — sessões em árvore](https://github.com/botiverse/pi-coding-agent/blob/main/docs/sessions.md).
- [Harness Engineering: análise de onze sistemas](https://arxiv.org/abs/2609.00006).
- [Long-Horizon Software Engineering Agents survey](https://longhorizonswe.github.io/).
- [RoadmapBench](https://arxiv.org/abs/2605.15846).
- [ABC-Bench](https://github.com/OpenMOSS/ABC-Bench).
- [CompactionBench / APEC](https://www.microsoft.com/en-us/research/wp-content/uploads/2026/10/CompactionBench_preprint.pdf).
- [Survey de agentes de programação, 2026](https://link.springer.com/article/10.1007/s41019-026-00371-9).
- [ACE — Agentic Context Engineering](https://arxiv.org/abs/2510.04618).
- [MemoryAgentBench](https://proceedings.iclr.cc/paper_files/paper/2026/hash/fd1eff9dd295df50a41f2521942fa31d-Abstract.html).
- [STALE](https://arxiv.org/abs/2605.06527).
- [Agent Retrieval Bench](https://arxiv.org/abs/2607.24882).
- [CORE-Bench](https://arxiv.org/abs/2606.11864).

Resultados de discussões comunitárias são evidência qualitativa, não prova experimental. Popularidade, estrelas, atividade do repositório e benchmarks isolados não substituem auditoria de adequação, licença, segurança e compatibilidade.

---

## Decisões arquiteturais

O diretório [decisions/](decisions/) mantém registros de decisões e alternativas consideradas.

| Documento | Escopo |
|---|---|
| [ADR-0001 — Research Direction](decisions/ADR-0001-research-direction.md) | Direção inicial da pesquisa. |
| [ADR-0002 — Browser–Repository Bridge](decisions/ADR-0002-browser-repository-bridge.md) | Direção arquitetural da ponte. |
| [ADR-0003 — Read-only Security Gate](decisions/ADR-0003-readonly-security-gate.md) | Segurança e restrição inicial de operações. |
| [ADR-0004 — Linux Sandbox Backend](decisions/ADR-0004-linux-sandbox-backend.md) | Proposta de backend de sandbox Linux. |
| [ADR-0005 — DISS](decisions/ADR-0005-domain-intelligence-specialization.md) | Arquitetura de domínio e especialização. |
| [ADR-0005 — Knowledge Repository](decisions/ADR-0005-knowledge-repository-prompt-injector.md) | Reorientação do repositório de conhecimento e injetor. |
| [ADR-0006 — Domain Research](decisions/ADR-0006-domain-research-and-technology-evaluation.md) | Evidência por afirmação e avaliação tecnológica. |
| [ADR-0007 — Interdisciplinary Planning](decisions/ADR-0007-interdisciplinary-task-planning.md) | Planejamento de tarefas entre disciplinas. |
| [ADR-0008 — DISS Benchmark](decisions/ADR-0008-diss-benchmark-calibration-security.md) | Benchmark, calibração e segurança do DISS. |
| [ADR-0009 — Web Engineering](decisions/ADR-0009-web-engineering-validation-gates.md) | Gates de validação de engenharia web. |
| [ADR-0010 — Diamond Orchestration](decisions/ADR-0010-diamond-agent-orchestration.md) | Orquestração determinística Diamond. |
| [ADR-0011 — Live Prompt Completion](decisions/ADR-0011-live-prompt-completion.md) | Complementação de prompt. |
| [ADR-0012 — Context File Attachment](decisions/ADR-0012-context-file-attachment.md) | Anexação de arquivos de contexto. |

Os dois documentos identificados como ADR-0005 são arquivos distintos no repositório. A numeração foi preservada conforme os nomes existentes, sem renumeração implícita.

---

## Skill Packs e Agent Skills

A biblioteca de skills existe em [.agents/skills/](.agents/skills/), com [catálogo](.agents/skills/README.md), registro e instruções especializadas por domínio.

A pasta [skill-packs/](skill-packs/) contém:

- `ia-roadmap-quality-assurance-agent-skills.zip` — pacote de skills de garantia de qualidade.
- `ia-roadmap-security-agent-skills.zip` — pacote de skills de segurança.
- `ia-roadmap-visual-experience-agent-skills.zip` — pacote de skills de experiência visual.
- [strict-task-governance/SKILL.md](skill-packs/strict-task-governance/SKILL.md) — skill de governança estrita com oito regras operacionais e exemplos de violação/correção.

A existência de arquivos e pacotes não comprova que um runtime carregue ou aplique automaticamente essas skills. Integração e ativação precisam ser verificadas no ambiente que as consome.

---

## CI e automação

O diretório [.github/workflows/](.github/workflows/) contém três workflows.

### Prototype tests

[Workflow](.github/workflows/prototype-tests.yml)

Executa verificações como validação do Knowledge Repository e schemas, testes do catálogo de ícones, contratos estáticos HTML/CSS, testes dos quatro exemplos, teste estrutural do Arcade, suíte unitária de protótipos, validação do catálogo de Agent Skills, smoke test do Agent Skills Runtime e benchmarks de memória e DISS. Alguns relatórios são publicados como artefatos da execução.

### Firefox extension

[Workflow](.github/workflows/firefox-extension.yml)

Executa validação do HTML do popup, configuração do Node.js, treinamento do agente conforme o script da extensão, testes automatizados, lint do pacote WebExtension, construção do ZIP e publicação de artefatos do pacote e do relatório de treinamento.

A geração do pacote não equivale à assinatura pela Mozilla, publicação na AMO ou homologação física da extensão.

### Arcade visual comparison

[Workflow](.github/workflows/arcade-visual-compare.yml)

Utiliza Playwright e Chromium para renderizar a referência e a página Arcade, produzindo capturas e métricas de comparação visual. É separado da suíte geral de protótipos e também pode ser executado manualmente.

**Limite:** comparação visual automatizada não é certificação de acessibilidade, auditoria WCAG, benchmark de GPU ou prova de fidelidade pixel-perfect.

---

## Estado atual

### Consolidação de 9 de dezembro de 2026

O documento [CONSOLIDATION-REPORT-2026-12-09.md](CONSOLIDATION-REPORT-2026-12-09.md) registra a consolidação de quatro frentes desenvolvidas em pull requests separadas.

**Browser–Repository Bridge:** foram incorporados o spike Firefox Native Messaging somente leitura, host, extensão, instalador e testes. O estado permanece experimental; handshake físico no Firefox e revisão de segurança continuam pendentes.

**Policy Core e memória contextual:** foram incorporados protótipos de política versionada, montagem de contexto, memória SQLite com proveniência, benchmark e adaptador Ollama opcional. Não representam enforcement de produção. Integração de runtime, segredo isolado e execução real de embeddings permanecem pendentes.

**Knowledge Repository & Prompt Injector:** foram incorporados arquitetura, ADR, schemas, catálogo, registro de fontes, templates, validador e testes. Os cinco templates iniciais continuam em `draft`; isso não representa uma base especializada aprovada.

**Engenharia visual e Arcade:** foram integradas especificações de materialidade visual, fontes Geist locais, comparação Playwright e workflow dedicado. A página existente do Arcade foi preservada com os quatro jogos; uma alternativa que removeria Snake e 2048 não foi adotada.

Referências: [Strict Progress Gate v1.1](architecture/strict-progress-gate-v1.1.md), [Policy Core e Prompt Assembler](architecture/policy-core-and-prompt-assembler.md), [Protótipos de política e memória](experiments/prototypes/POLICY-AND-MEMORY.md), [Knowledge Repository](knowledge/README.md), [Evidências do Arcade](games/IMPLEMENTATION-EVIDENCE.md) e o [relatório de consolidação](CONSOLIDATION-REPORT-2026-12-09.md).

### CI e testes

O histórico do repositório registra um marco de **67 testes aprovados** na execução [GitHub Actions #46200730922](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200730922), associada ao commit `e4033ea096d42c874fbe00b516284d8618879151`. Esse resultado corresponde a uma etapa anterior da suíte, incluindo o Sandbox Capability Probe.

A execução completa posterior observada foi [Prototype tests #49951123963](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/49951123963), no commit `9b8eaa12594f00fa58ad6e7dc7278c926b61c03c`, com **429 testes aprovados** e todas as etapas do job concluídas com sucesso.

A revisão atual de `main` avançou depois desse run, com a inclusão da skill de governança estrita. Portanto, os 429 testes são o último resultado completo observado antes dessa atualização, não uma alegação de execução no SHA atual. Uma nova execução deve ser verificada no SHA candidato da alteração deste README.

**CI verde comprova somente os jobs e cenários realmente executados no commit correspondente.** Não comprova automaticamente isolamento de produção, homologação física, desempenho em hardware, segurança completa ou generalização dos experimentos.

### Maturidade das principais frentes

| Frente | Estado documentado |
|---|---|
| Contratos e padrões arquiteturais | Documentados; alguns são normas operacionais e outros permanecem propostas. |
| Execution Control | Protótipo determinístico testado; integração de produção pendente. |
| Evidence Authority | Protótipo de verificação de recibos; autoridade isolada e runner atestável pendentes. |
| Constrained Test Runner | Executor experimental com limites; não é sandbox. |
| Loop Guard | Protótipo determinístico testado; avaliação em trajetórias reais pendente. |
| Domain Resolver | Baseline lexical experimental; classificador semântico e calibração operacional pendentes. |
| Interdisciplinary Planner | Gerador experimental de TaskGraph; execução e integração com runtime pendentes. |
| DISS | Fases experimentais documentadas; integração de produção pendente. |
| Full Context Ingestion | Especificação arquitetural; implementação no runtime pendente. |
| Browser–Repository Bridge | Arquitetura e protótipos parciais; integração universal e homologação física pendentes. |
| Firefox Prompt Injector | Código e testes presentes; homologação prolongada no Firefox/ChatGPT pendente. |
| Knowledge Repository | Schemas, catálogo, cinco templates `draft`, validador e testes; conteúdo especializado aprovado pendente. |
| Web Engineering | Validador estático e automações existentes; auditoria completa de acessibilidade, navegador e performance pendente. |
| Generation Efficiency | Normas, arquitetura e benchmark documentados; runtime integrado pendente. |
| Backend Engineering | Pesquisa, padrões e roadmap documentados; implementação transversal pendente. |
| Strict Task Governance | Skill documentada e empacotada; ativação automática e enforcement no runtime não comprovados. |

---

## Limites e rigor

O IA Roadmap mantém separação explícita entre pesquisa, especificação, prototipagem, validação e implementação operacional.

- A FCI não está implementada no runtime.
- O AIVP não está integrado como sistema completo de inspeção e validação de produção.
- O Execution Control não possui imutabilidade forte contra um processo com controle total do arquivo SQLite.
- A Evidence Authority não executa testes e não comprova, isoladamente, identidade física ou isolamento do runner.
- O Constrained Test Runner não restringe efetivamente filesystem e rede; portanto, não deve ser tratado como sandbox.
- O Sandbox Capability Probe detecta capacidades e compila planos; não executa nem comprova que os controles estejam ativos.
- O Loop Guard não demonstrou cobertura universal de loops semânticos em trajetórias reais.
- O Domain Resolver é lexical e não possui probabilidades calibradas.
- O Interdisciplinary Planner depende de entradas estruturadas e não despacha agentes.
- O benchmark DISS utiliza rótulos internos ainda não revisados independentemente.
- O Knowledge Repository contém cinco templates `draft`, não uma coleção especializada aprovada.
- Local Studio e Conecta são exemplos frontend, não aplicações com backend.
- A página Arcade é executada localmente e não depende de serviço remoto.
- A extensão Firefox possui código e testes, mas não deve ser confundida com integração física homologada.
- O Icon Explorer cataloga ativos cujas licenças podem variar por coleção e titular.
- Os pesos do Kokoro não estão versionados no repositório.
- CI verde não comprova segurança absoluta, conformidade WCAG, desempenho em hardware real nem validação em todos os navegadores.

### Licenciamento

A licença principal do repositório continua indefinida. Não presumir licença MIT, GPL ou outra licença coletiva para o conteúdo do projeto.

Ativos de terceiros possuem condições próprias:

- Lucide utiliza licença ISC e preserva avisos MIT de ícones derivados do Feather.
- Logos de provedores e modelos estão sujeitos aos direitos dos respectivos titulares.
- Ativos ChatGPT/OpenAI seguem termos e diretrizes de marca próprios.
- O inventário Font Awesome é catalogado, mas o pacote ZIP não está versionado neste repositório.
- As fontes Geist incluídas nos ativos do Arcade acompanham a licença SIL Open Font License 1.1.
- Bibliotecas e recursos externos documentados em exemplos continuam sujeitos aos seus próprios termos.

A presença de um ativo no catálogo não constitui autorização irrestrita de redistribuição ou uso comercial.

---

## Próximas linhas de investigação

As próximas etapas devem seguir os roadmaps e gates documentados, priorizando:

1. validar os limites de confiança e isolamento do runner e da autoridade de evidências;
2. avaliar o comportamento do Loop Guard em trajetórias reais;
3. ampliar calibração e avaliação independente dos mecanismos DISS;
4. amadurecer a integração de contexto e conhecimento sem confundir anexação com autoridade;
5. validar a extensão Firefox em ambientes reais e documentar sua matriz de compatibilidade;
6. ampliar a validação de interfaces web para além dos contratos estáticos;
7. desenvolver benchmarks comparáveis antes de promover mecanismos de eficiência ou especialização.

Essas linhas são direções de pesquisa e critérios de evolução, não afirmações de funcionalidades já implementadas.

---

**IA Roadmap for Projects — pesquisa exploratória em arquitetura, engenharia, contexto, especialização e verificação de sistemas assistidos por modelos.**
