# IA Roadmap for Projects

> Pesquisa e desenvolvimento de uma arquitetura confiável para sistemas de engenharia de software assistida por modelos.

**Status:** pesquisa exploratória consolidada; arquitetura inicial proposta; primeiro protótipo determinístico implementado e testado localmente.  
**Idioma principal:** português.  
**Repositório:** público.  
**Licença:** ainda não definida — não presumir permissões de reutilização de código de terceiros.

## Objetivo

Investigar, especificar e validar mecanismos que permitam a um sistema baseado em modelos compreender, criar, modificar, testar e manter programas de forma consistente ao longo de tarefas e sessões prolongadas.

O foco não é prometer geração perfeita. O foco é maximizar confiabilidade observável por meio de contexto seletivo, memória verificável, planejamento, execução controlada, testes independentes e critérios explícitos de conclusão.

## Princípios

1. **Progresso verificável:** uma etapa só é considerada avanço quando produz evidência, artefato validado ou redução mensurável de incerteza.
2. **Contexto seletivo:** recuperar o menor conjunto suficiente de informações relevantes, não despejar o repositório inteiro no contexto.
3. **Memória com proveniência:** registrar fonte, data, estado, confiança e validade; memória não é autoridade de execução.
4. **Controle determinístico:** regras críticas devem ser aplicadas por código, hooks, políticas e gates, não apenas por instruções em linguagem natural.
5. **Prevenção de estagnação:** detectar repetição sem progresso e exigir mudança de estratégia.
6. **Continuidade real:** preservar comportamento já aceito e revalidá-lo após mudanças.
7. **Verificação independente:** não aceitar a autodeclaração do executor como prova de conclusão.
8. **Entrega consolidada:** produzir uma entrega completa, com escopo, arquivos, testes, limitações e evidências.
9. **Segurança e reversibilidade:** isolar execução, limitar permissões e preservar checkpoints.
10. **Adaptação baseada em experimentos:** nenhuma técnica será adotada como universal sem avaliação comparativa.

## Contrato obrigatório para agentes

**O IA Roadmap é o referencial normativo de engenharia para toda tarefa abrangida por seus padrões.** Agentes devem consultar e cumprir todos os contratos aplicáveis ao escopo, mesmo quando o usuário não os mencionar novamente. A ausência de uma regra no prompt da tarefa não constitui dispensa.

O ponto de entrada operacional é o [Contrato Operacional Mestre para Agentes](AGENTS.md). Antes de agir, o agente deve inspecionar o estado atual, identificar normas especializadas, requisitos, permissões, riscos e critérios de aceitação. Durante a execução, deve preservar o baseline, aplicar mudanças focadas e reversíveis, respeitar interfaces, proveniência, segurança e licenças. Antes de concluir, deve reinspecionar os artefatos, executar verificações proporcionais e apresentar evidências, limitações e itens não verificados.

**Nenhuma conclusão pode exceder as evidências disponíveis.** Especificação, protótipo, implementação, integração, validação e operação em produção são estados distintos. CI verde comprova somente os jobs e testes executados naquele commit. Falhas, conflitos, capacidades desconhecidas e verificações não executadas devem ser declarados — nunca ocultados ou convertidos em sucesso presumido.

O contrato mestre encaminha para as normas específicas; não as substitui. Em conflito, aplicar a hierarquia de autoridade documentada em `AGENTS.md`, preservar o estado e solicitar decisão humana quando não houver resolução segura. Instruções de segurança, limites de autorização e aprovações necessárias nunca podem ser contornados.

## Estrutura

- `research/repositories.md` — repositórios e mecanismos a investigar.
- `research/discussions.md` — evidências e hipóteses extraídas de discussões comunitárias.
- `research/benchmarks.md` — benchmarks e metodologia de avaliação.
- `architecture/initial-architecture.md` — arquitetura inicial proposta.
- `decisions/ADR-0001-research-direction.md` — decisão inicial e premissas.

## Exemplos de interfaces web

- [Local Studio — painel de IA local](examples/local-ai/index.html) — dashboard minimalista para catálogo de modelos, hardware, runtime, playground e atividade; exemplo de navegação por áreas e detalhes sob demanda.
- [Documentação do exemplo Local Studio](examples/local-ai/README.md) — escopo, regras aplicadas, limitações e validação.

- [Glass UI — exemplo de glassmorphism cinematográfico](examples/glassmorphism/index.html) — perfil opcional com header fixo, brilho contido nos cards, temas, animações e indicadores semânticos.
- [Regras Glass UI G-01 a G-17](architecture/glassmorphism-visual-profile.md) e [documentação/limites do exemplo](examples/glassmorphism/README.md).

- [Conecta — exemplo de rede social](examples/social-network/index.html) — interface independente com feed, stories, interações locais, temas e navegação responsiva.
- [Documentação e limites do exemplo](examples/social-network/README.md) — perfil de tarefa, funcionalidades, evidências de validação e lacunas conhecidas.

- [Gerador de Currículos — editor de currículo em etapas](examples/resume-generator/index.html) — formulário progressivo com scroll snap, navegação por âncoras, temas, prévia A4, exportação e backup local.
- [Documentação e testes do Gerador de Currículos](examples/resume-generator/README.md) — funcionalidades, privacidade, proveniência de bibliotecas, limitações e contrato de validação.

## Arcade interativo

- [Abrir página de jogos](games/index.html) — arcade estático com Snake, 2048, Jogo da Memória e Jogo da Velha. Executa localmente no navegador, sem dependências externas.
- [Notas técnicas dos jogos](games/README.md) — controles, estrutura e validação.

## Biblioteca de ícones disponível para agentes

- [Icon Explorer — busca, pré-visualização e download](resources/icon-libraries/index.html)
- [Instruções para agentes](resources/icon-libraries/AGENTS.md) — agentes devem consultar a biblioteca antes de buscar ou criar substitutos.
- [Catálogo JSON](resources/icon-libraries/catalog.json) — índice de 3.199 ativos, incluindo Provider Icons, Lucide e ChatGPT/OpenAI.

## Estado atual

A pesquisa inicial identificou quatro famílias de mecanismos complementares:

- **Harness e execução:** OpenHands, SWE-agent.
- **Compreensão e edição de repositórios:** Aider.
- **Especificação e decomposição:** GitHub Spec Kit.
- **Estado, memória e continuidade:** Pi coding agent, OpenHands event model e pesquisas de long-horizon software engineering.

Também foram identificadas pesquisas recentes que demonstram que benchmarks de issue isolada não são suficientes para medir manutenção contínua, e que manter o histórico de conversa não resolve por si só a degradação ao trabalhar sobre alterações anteriores do próprio agente.

## Limites e rigor

- Resultados do Reddit são evidência qualitativa, não prova experimental.
- Estrelas do GitHub não equivalem a qualidade arquitetural.
- Licenças, versões, atividade, dependências e segurança devem ser auditadas antes de reutilização.
- Números de benchmarks só serão comparados quando tarefas, modelos, orçamento e protocolos forem compatíveis.
- Não declarar "qualquer programa perfeitamente"; medir taxa de sucesso, regressões, custo, recuperação e conformidade.

## Próxima etapa técnica

Concluir a auditoria de código dos projetos prioritários, registrar versões/commits e licenças, depois definir um benchmark próprio com tarefas reproduzíveis e testes de regressão. A implementação começa somente após os contratos arquiteturais e critérios de aceitação estarem definidos.

## Referências de partida

- [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk)
- [Aider](https://github.com/Aider-AI/aider)
- [SWE-agent](https://github.com/SWE-agent/SWE-agent)
- [GitHub Spec Kit](https://github.com/github/spec-kit)
- [Pi coding agent — sessões em árvore](https://github.com/botiverse/pi-coding-agent/blob/main/docs/sessions.md)
- [Harness Engineering: análise de onze sistemas](https://arxiv.org/abs/2609.00006)
- [Long-Horizon Software Engineering Agents survey](https://longhorizonswe.github.io/)
- [RoadmapBench](https://arxiv.org/abs/2605.15846)
- [ABC-Bench](https://github.com/OpenMOSS/ABC-Bench)
- [CompactionBench / APEC](https://www.microsoft.com/en-us/research/wp-content/uploads/2026/10/CompactionBench_preprint.pdf)
- [Survey de agentes de programação, 2026](https://link.springer.com/article/10.1007/s41019-026-00371-9)


## Pesquisas adicionais incorporadas

- [ACE — Agentic Context Engineering](https://arxiv.org/abs/2510.04618): contexto evolutivo com geração, reflexão e curadoria.
- [MemoryAgentBench (ICLR 2026)](https://proceedings.iclr.cc/paper_files/paper/2026/hash/fd1eff9dd295df50a41f2521942fa31d-Abstract.html): recuperação, aprendizado, entendimento de longo prazo e esquecimento seletivo.
- [STALE](https://arxiv.org/abs/2605.06527): detecção de memórias obsoletas e conflitos implícitos.
- [Agent Retrieval Bench](https://arxiv.org/abs/2607.24882): avaliação de recuperação de contexto em repositórios reais.
- [CORE-Bench](https://arxiv.org/abs/2606.11864): recuperação de código em nível de tarefa e repositório.

## Novos artefatos de aprofundamento — 2026-11-28

- [Notas de campo do Reddit](research/reddit-field-notes-2026-11-28.md) — hipóteses qualitativas sobre memória sob demanda, autoridade, contexto estrutural e continuidade.
- [Política de verdade e recuperação](architecture/retrieval-policy.md) — hierarquia de fontes por domínio, recuperação em duas fases e proteção contra ancoragem em memória obsoleta.
- [Matriz inicial de testes](experiments/initial-test-matrix.md) — cenários de memória, retrieval, loops, retomada e integridade de entrega.
- [Protótipo Loop Guard](experiments/prototypes/README.md) — execução, escopo e limitações do primeiro protótipo.
- [CI do protótipo](.github/workflows/prototype-tests.yml) — execução automática dos testes em push e pull request.

### Nova conclusão de pesquisa

A memória histórica deve orientar a investigação, não substituir a inspeção do estado atual do repositório. Para tarefas de código, o runtime deve primeiro verificar checkout, branch, arquivos e dependências; só então recuperar episódios e decisões históricas relevantes. Registros de memória também não podem conceder autoridade para operações de alto risco.

A recuperação será híbrida e específica à tarefa: lexical, estrutural, grafo e semântica são mecanismos complementares. A arquitetura deve conseguir abster-se quando não houver evidência suficiente.

- [Comparação arquitetural](research/architecture-comparison.md) — mecanismos e trade-offs entre OpenHands, Aider, mini-SWE-agent, Spec Kit, LangGraph, ACE e benchmarks de memória/recuperação.
- [Contratos do núcleo](architecture/core-contracts.md) — interfaces independentes de linguagem, invariantes, eventos e erros normalizados.

## Protótipo de controle de execução

- [Execution Control](experiments/prototypes/execution_control.py) — Execution Ledger SQLite com cadeia de hashes, estados tipados, Communication Gate e Completion Gate.
- [Testes do Execution Control](experiments/prototypes/test_execution_control.py) — casos iniciais de ledger, retomada e critérios de conclusão.
- [Auditoria e limitações](experiments/prototypes/README.md#execution-control-prototype) — limitações de imutabilidade, heurística lexical e proveniência das evidências.

Validação local: 67 testes aprovados em uma execução conjunta dos protótipos Loop Guard e Execution Control. Isso inclui 19 testes do Execution Control, abrangendo transições de estado, retomada após bloqueio humano e detecção de adulteração da cadeia de hashes. CI remota confirmada: [GitHub Actions executou os 59 testes com sucesso](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46199995136) no commit 2f1f2031a05be1b681a6b7a88cee25273e6c52ff. O protótipo não está integrado ao runtime de produção.

## Evidence Authority prototype

- [Evidence Authority](experiments/prototypes/evidence_authority.py) — recibos HMAC vinculados a snapshot para artefatos e observações de testes.
- [Testes da Evidence Authority](experiments/prototypes/test_evidence_authority.py) — integridade, assinatura, snapshot, path confinement e gates de evidência.
- [Contrato e limitações](experiments/prototypes/README.md#evidence-authority-prototype) — fronteiras de confiança e requisitos para produção.

O protótipo verifica recibos; não executa testes nem prova que o runner foi isolado. A chave HMAC em memória é experimental e não constitui separação de privilégios.

## Constrained Test Runner prototype

- [Runner experimental](experiments/prototypes/constrained_test_runner.py) — perfis de comando fixos, sem shell, limites de recursos, timeout, captura de saída limitada e digest do workspace.
- [Testes do runner](experiments/prototypes/test_constrained_test_runner.py) — allowlist, timeout, mutação e limites de saída.
- [Auditoria de segurança](experiments/prototypes/README.md#constrained-test-runner-prototype).

**Limite:** ainda não é sandbox, não impede acesso à rede/filesystem e não assina recibos. Não executar código de repositório não confiável em host sensível.

A suíte de protótipos (59 testes) também foi aprovada após a inclusão do Constrained Test Runner: [GitHub Actions](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200526853).

## Pesquisa e decisão de sandbox Linux

- [Comparação de backends de sandbox](research/linux-sandbox-backends.md) — bubblewrap, Landlock, systemd, seccomp e cgroups v2.
- [ADR-0004 — backend Linux em camadas](decisions/ADR-0004-linux-sandbox-backend.md) — decisão preliminar e gates de aceitação.

## Sandbox capability probe

- [Probe e compilador de plano](experiments/prototypes/sandbox_capabilities.py) — detecção de capacidades Linux e geração de plano bubblewrap offline.
- [Testes](experiments/prototypes/test_sandbox_capabilities.py) — falha fechada, capacidades ausentes e política de rede desabilitada.

O módulo não executa sandbox nem comprova controles efetivos. Landlock, seccomp e cgroup v2 ainda dependem de integração externa.

A suíte com o Sandbox Capability Probe também passou na CI: [67 testes aprovados](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200730922).

## Revisão de integridade dos gates

O Completion Gate agora verifica recibos assinados de testes e artefatos, vinculados ao snapshot, em vez de aceitar apenas conjuntos de IDs autodeclarados. A associação critério→recibo ainda depende do chamador e a chave HMAC permanece experimental. O Communication Gate ganhou rejeição de classes conflitantes e mais testes lexicais, mas continua heurístico.

## Primeiro protótipo experimental

- [Loop guard e no-progress tracker](experiments/prototypes/loop_guard.py) — protótipo Python independente de provedor para detectar falhas idênticas no mesmo estado e acompanhar progresso verificável.
- [Testes do protótipo](experiments/prototypes/test_loop_guard.py) — testes unitários reproduzíveis.

Resultado local: 17 testes aprovados. Isso valida apenas o comportamento unitário coberto; não demonstra ainda que o detector identifique todos os loops sem falsos positivos em agentes reais. O protótipo não é runtime de produção e não executa ferramentas.

## Full Context Ingestion

Foi adicionada a proposta de ingestão integral do conjunto elegível de arquivos, sem resumo prévio e sem dependência de RAG. A especificação distingue pacote simultâneo de leitura integral sequencial e exige manifesto, hashes, controle de exclusões, segurança e medição real de tokens.

- [Especificação Full Context Ingestion](architecture/full-context-ingestion.md)
- [Benchmark Full Context vs. Retrieval](experiments/full-context-benchmark.md)

**Decisão de pesquisa:** manter ingestão integral e recuperação seletiva como estratégias complementares. Nenhuma será declarada superior antes de testes controlados.

## Norma transversal de execução autônoma — 2026-11-28

Foi especificada uma norma para reduzir mensagens intermediárias desnecessárias, manter a execução autônoma enquanto houver ações seguras e autorizadas, impedir conclusões prematuras e exigir evidências antes de encerrar tarefas.

- [Norma de Execução Autônoma, Evidência e Comunicação](architecture/autonomous-execution-and-communication-standard.md)
- [Roadmap de validação e MVP](roadmap/browser-repository-bridge.md) — seção de integração da norma e trabalho transversal pendente.

**Estado:** norma documentada; ainda não implementada como mecanismo determinístico no runtime. Permanecem pendentes o Execution Ledger, o Communication Gate, o Completion Gate e os testes adversariais.

## Protocolo de inspeção e verificação de artefatos — 2026-11-30

- [AIVP — Artifact Intelligence & Verification Protocol](architecture/artifact-intelligence-verification-protocol.md) — inspeção verificável, estados de leitura, manifesto de artefatos, execução real, verificação independente e gate de conclusão.

O AIVP formaliza a distinção entre localizar, ler, analisar, executar, testar e validar. Proíbe declarar leitura integral com base em listagem, snippet ou leitura parcial; exige reinspeção dos arquivos gerados, evidências vinculadas a snapshot e verificação independente. **Status:** especificação arquitetural proposta; não implementada como runtime de produção.

## Ponte universal navegador–repositório — 2026-11-28

Nova linha de pesquisa: conectar IAs usadas no navegador a repositórios locais por uma extensão e um agente local independente de fornecedor. A extensão é um adaptador; o agente local mantém autoridade sobre filesystem, Git, snapshots e permissões. Compatibilidade é por plataforma/adaptador testado — não existe promessa de conexão universal automática.

- [Pesquisa comparativa de pontes e ferramentas](research/browser-ai-bridge-comparison.md)
- [Arquitetura Browser–Repository Bridge](architecture/browser-repository-bridge.md)
- [Roadmap de validação e MVP](roadmap/browser-repository-bridge.md)
- [ADR-0002 — direção da ponte](decisions/ADR-0002-browser-repository-bridge.md)

Direção preliminar: WXT/TypeScript para extensão; agente local em Rust como candidato; Native Messaging e loopback autenticado em avaliação; MCP como adaptador opcional. O primeiro protótipo será somente leitura. Escrita, shell e operações destrutivas permanecem fora do MVP até gates de segurança e validação.

A FCI permanece uma estratégia complementar: pacote integral quando cabe no orçamento real, Deep Inspection quando não cabe e atualizações incrementais para mudanças posteriores. Nenhuma estratégia substitui a fonte original nem promete compreensão perfeita.

### Segurança e auditoria da ponte — 2026-11-28

- [Threat Model Browser–Repository Bridge](architecture/threat-model-browser-repository-bridge.md) — ativos, fronteiras de confiança, 16 ameaças, controles e gates do MVP.
- [ADR-0003 — segurança por capacidade e MVP somente leitura](decisions/ADR-0003-readonly-security-gate.md) — decisão de não habilitar escrita, shell ou browser automation no primeiro executável.

Auditorias estáticas parciais foram registradas para Web MCP Bridge, PierCode e Agent360 em [pesquisa comparativa](research/browser-ai-bridge-comparison.md). PierCode possui licença própria que proíbe uso comercial sem autorização escrita; seu código não será reutilizado. Nenhum dos três projetos foi executado ou submetido a pentest nesta etapa.

- [Bridge Protocol v0](architecture/bridge-protocol-v0.md) — envelope tipado, operações read-only, sessão, nonce, proveniência, limites e testes de contrato.

## Catálogo de recursos reutilizáveis

- [Índice de recursos](resources/README.md) — organização, proveniência, licenças e regras de validação.
- [Biblioteca de ícones offline](resources/icon-libraries/README.md) — catálogo de coleções, proveniência, licenças e critérios de uso.
- [Lucide Icons 1.85.0](resources/icon-libraries/lucide-manifest.json) — 2.169 SVGs e metadados JSON, fixados como submódulo Git.
- [Ativos de interface ChatGPT/OpenAI](resources/icon-libraries/openai-chatgpt/README.md) — 11 SVGs oficiais do DevKit, sujeitos às diretrizes de marca.
- [Font Awesome 4.7.0](resources/icon-libraries/manifest.json) — coleção complementar catalogada.
- [Biblioteca canônica de logos de provedores/modelos](resources/icon-libraries/provider-icons/README.md) — fonte prioritária para ícones de marcas, modelos e plataformas de IA.
- [Síntese de voz Kokoro-82M](resources/voice/kokoro/README.md) — TTS local com suporte documentado a português brasileiro, vozes disponíveis, aquisição e critérios de integração.
- [Manifesto Kokoro](resources/voice/kokoro/manifest.json) — origem, variantes, vozes, licença declarada e estado de validação.
- [Protocolo de benchmark](resources/voice/kokoro/benchmark/README.md) — procedimento reproduzível para medir qualidade, latência, memória e backends.

Lucide está integrado como submódulo Git fixado na versão 1.85.0; clone com `--recurse-submodules` ou inicialize-o conforme as instruções do catálogo. Os 11 SVGs do DevKit ChatGPT/OpenAI estão versionados em `resources/icon-libraries/openai-chatgpt/`; esses ativos de marca não são cobertos pela licença não comercial do código do DevKit e exigem observância das diretrizes oficiais. A coleção Provider Icons e o pacote Font Awesome continuam catalogados com seus estados de inclusão física indicados nos respectivos READMEs. Os pesos do Kokoro não estão armazenados neste repositório.

## Engenharia e criação de sites

- [Padrão-base de engenharia web](architecture/web-design-standard.md) — contrato canônico para sites novos, reprodução por referência e manutenção.
- [Especificação visual e funcional da referência](architecture/web-design-reference-spec.md) — anatomia e matriz detalhada aplicáveis à reprodução/adaptação explícita.
- [Roadmap de engenharia web](roadmap/web-engineering.md) — fases, gates e lacunas de browser, acessibilidade, performance e regressão visual.
- [HTML de referência](references/web-design/exemplo.html) — linguagem visual-base fornecida pelo usuário, não um wireframe universal nem licença para reutilização de código/ativos.
- [Validador estático HTML/CSS](experiments/prototypes/web_site_validator.py) e [testes](experiments/prototypes/test_web_site_validator.py) — subconjunto estrutural executado na CI.
- [Matriz operacional de qualidade](experiments/web-site-quality-gates.md) — evidência exigida por etapa.


## Norma transversal — eficiência de geração e manipulação de código (2026-12-01)

A nova linha estabelece regras para melhorar a eficiência de modelos usados por API, navegador e inferência local, sem afirmar controle sobre mecanismos internos de provedores externos.

- [Norma de eficiência de geração](architecture/generation-efficiency-standard.md) — classificação, orçamento de contexto, cache com validade, roteamento, DAG, streaming, cancelamento, adaptação de recursos e observabilidade.
- [Norma de manipulação inteligente de código](architecture/intelligent-code-manipulation.md) — inspeção, mapa de impacto, patches condicionados ao snapshot, aplicação reversível, concorrência e verificação.
- [Arquitetura do runtime de inferência](architecture/inference-runtime.md) — adaptadores, Capability Report, seleção de modelos e scheduler local.
- [Roadmap de implementação](roadmap/generation-efficiency.md) — fases, dependências e gates.
- [Benchmark de eficiência](experiments/generation-efficiency-benchmark.md) — tarefas, métricas, ablações e critérios de promoção.

**Estado:** normas e arquitetura documental propostas; implementação do runtime, dos adaptadores e do scheduler ainda pendente. A linha diferencia explicitamente o que o Roadmap controla, o que o adaptador consegue observar e o que pertence exclusivamente ao provedor. A publicação destes documentos não significa que o ChatGPT no navegador tenha recebido otimização interna nem que os mecanismos avançados estejam ativos.


## Domain Intelligence & Specialization System — 2026-12-01

Nova camada transversal proposta: inferir o domínio e a intenção da solicitação, reconhecer subáreas e disciplinas relacionadas, recuperar contexto especializado e avaliar tecnologias e práticas conforme o objetivo e as restrições reais.

- [Arquitetura DISS](architecture/domain-intelligence-and-specialization.md) — taxonomia hierárquica/multilabel, resolução guardada, perfis versionados, pesquisa de tecnologias, especialização contextual e coordenação interdisciplinar.
- [Roadmap DISS](roadmap/domain-intelligence.md) — fases, gates de aceitação e dependências.
- [Benchmark Domain Routing & Specialization](experiments/domain-routing-benchmark.md) — protocolo para classificação, incerteza, OOD, pesquisa, qualidade e eficiência.
- [Domain Resolver experimental](experiments/prototypes/domain_resolver.py) — baseline determinístico hierárquico/multilabel da Fase 1.
- [Taxonomia inicial](experiments/prototypes/domain_taxonomy.json) — 26 nós de domínio, versionados e extensíveis.
- [Testes e avaliação smoke](experiments/prototypes/test_domain_resolver.py) — contratos e fixture inicial de 19 prompts.
- [Domain Profile Registry](experiments/prototypes/domain_profile_registry.py) — Registry versionado, isolamento por workspace e propostas de atualização.
- [Perfis-semente](experiments/prototypes/domain_profiles.json) — oito perfis com referências internas fixadas por revisão/hash.
- [Testes do Registry e Context Bundle](experiments/prototypes/test_domain_profile_registry.py) — proveniência, orçamento, validade, cache, isolamento e injection.
- [ADR-0005 — DISS](decisions/ADR-0005-domain-intelligence-specialization.md) — decisão arquitetural proposta e alternativas consideradas.
- [Domain Research & Technology Evaluator](experiments/prototypes/domain_research.py) — Evidence Ledger, Research Gap Planner, adaptadores explícitos e avaliação de tecnologias.
- [Política de fontes e claims](experiments/prototypes/domain_research_policy.json) — regras por tipo de afirmação, independência, confiança, atualidade e referências curadas.
- [Technology Catalog](experiments/prototypes/technology_catalog.json) — catálogo versionado e schema de candidatos; inicia vazio até curadoria baseada em evidência.
- [Testes da Fase 3](experiments/prototypes/test_domain_research.py) — integridade de fontes, contradição, atualidade, pesquisa, restrições eliminatórias e comparação ponderada.
- [ADR-0006 — Domain Research & Technology Evaluation](decisions/ADR-0006-domain-research-and-technology-evaluation.md) — decisão sobre evidência por claim e avaliação por restrições + critérios.


**Estado:** protótipos experimentais das Fases 1, 2 e 3 disponíveis; integração real no runtime, classificação semântica calibrada, conectores externos de pesquisa, catálogo curado de candidatos e benchmarks independentes permanecem pendentes.


**Atualização Fase 1 — 2026-12-01:** o baseline lexical experimental e seus testes foram adicionados na branch de trabalho. Ele ainda não é o classificador de produção: comparação com embeddings/ML/LLM, calibração, perfis especializados e integração ao runtime permanecem pendentes.


**Atualização Fase 2 — 2026-12-02:** Registry versionado e builder de Domain Context Bundle adicionados como protótipos experimentais. A validação automatizada e os gates de produção permanecem sujeitos à CI e revisão.

**Atualização Fase 3 — 2026-12-01:** adicionados Evidence Ledger, Research Gap Planner, contrato de conectores externos e Technology Evaluator. O núcleo não realiza chamadas de rede por conta própria; o catálogo começa vazio e não há tecnologia recomendada até existir evidência verificável. A licença do repositório continua **não definida**; não presumir permissão de reutilização.


## DISS Phase 4 — Planejamento interdisciplinar

O protótipo \`experiments/prototypes/interdisciplinary_planner.py\` transforma entradas estruturadas em um TaskGraph com dependências, contratos entre domínios, verificação específica por disciplina e verificação integrada. Requisitos secundários permanecem rastreáveis até a entrega. Conflitos não resolvidos bloqueiam o plano; work packages multidisciplinares não são fragmentadas artificialmente; delegação apenas pode ser sinalizada como candidata após benefício mensurado.

**Limite:** a implementação é experimental e não está conectada ao Task Planner/Verification Engine de produção. Não extrai automaticamente todos os requisitos, não despacha agentes e não autoriza execução. Consulte o [roadmap DISS](roadmap/domain-intelligence.md), a [arquitetura](architecture/domain-intelligence-and-specialization.md) e o [ADR-0007](decisions/ADR-0007-interdisciplinary-task-planning.md).


## Catálogo de 50 Agent Skills — 2026-12-12

Foi criado um catálogo inicial de **50 playbooks especializados** no formato aberto `SKILL.md`, mapeados aos domínios da taxonomia DISS.

- [Índice e instruções de uso](skills/README.md)
- [Manifesto e mapeamento DISS](skills/catalog.json)
- [Arquitetura e limites de integração](architecture/agent-skills-catalog.md)
- [Validador estrutural](experiments/prototypes/validate_skill_catalog.py)

As skills abrangem engenharia de software, infraestrutura e segurança, IA/LLMs, dados e ciência, hardware, design, educação, produto/negócios, áreas reguladas, computação gráfica e engenharia aplicada.

**Limite:** o catálogo e seu validador são conteúdo versionado; carregamento automático, seleção em runtime pelo DISS e adaptadores por provedor/modelo ainda não estão implementados. Skills não alteram pesos nem concedem permissões.

## DISS Phase 5 — Benchmark, calibração e segurança

A Fase 5 adiciona dataset multilabel versionado (35 casos; development/calibration/test), avaliador reprodutível, métricas macro/micro-F1, top-k, hierárquicas, OOD/ambiguidade, Brier/ECE, ajuste isotônico experimental, latência mediana/P95 e regressões para prompt injection, fontes vencidas, supersessão e conflitos de licença.

- [Dataset DISS v1](experiments/prototypes/diss-routing-benchmark-v1.json)
- [Runner do benchmark](experiments/prototypes/diss_benchmark.py)
- [Testes de métricas e calibração](experiments/prototypes/test_diss_benchmark.py)
- [Testes adversariais](experiments/prototypes/test_diss_phase5_security.py)
- [ADR-0008](decisions/ADR-0008-diss-benchmark-calibration-security.md)

**Limite:** os rótulos são internos e não revisados independentemente. O benchmark executa B0/B1; classificador leve, embeddings e LLM permanecem sem execução. A calibração não altera o runtime. Energia/custo total e segurança contra injection semântico não foram comprovados. O gate de produção permanece aberto.


## Consolidação técnica — 2026-12-09

Foram incorporadas à `main`, como componentes **experimentais e explicitamente limitados**, quatro frentes que estavam em PRs abertas:

- **Browser–Repository Bridge:** spike Firefox Native Messaging somente leitura (`project.status`). Ainda não equivale ao agente completo nem passou pelo handshake físico no Firefox do host de produção.
- **Policy Core e memória contextual:** protótipos SQLite para política versionada, montagem de contexto, memória com proveniência e benchmark lexical; o adaptador Ollama permanece local e opcional. Não é enforcement de produção.
- **Knowledge Repository & Prompt Injector:** catálogo, schemas, registry de fontes e validador. Os cinco templates iniciais continuam em `draft`; extensão e entrega de contexto em interfaces de IA não estão implementadas.
- **Engenharia visual:** especificação de materialidade, fontes Geist locais e comparação Playwright. A página Arcade existente foi preservada com seus quatro jogos; a versão alternativa da PR #7 não a substituiu porque removeria Snake e 2048.

Referências:
- [Strict Progress Gate v1.1](architecture/strict-progress-gate-v1.1.md)
- [Policy Core e Prompt Assembler](architecture/policy-core-and-prompt-assembler.md)
- [Protótipos de política e memória](experiments/prototypes/POLICY-AND-MEMORY.md)
- [Knowledge Repository](knowledge/README.md)
- [Evidências da integração visual do Arcade](games/IMPLEMENTATION-EVIDENCE.md)
- [Relatório de consolidação e gates pendentes](CONSOLIDATION-REPORT-2026-12-09.md)

A licença principal do repositório continua não definida; a inclusão desses protótipos não concede licença coletiva a marcas, fontes, logos ou recursos de terceiros.
