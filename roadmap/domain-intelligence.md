# Roadmap — Domain Intelligence & Specialization System (DISS)

**Data:** 2026-12-01  
**Status geral:** Fase 1 e Fase 2 possuem protótipos experimentais integrados; gates de produção e validação especializada continuam pendentes.

## Objetivo

Permitir que o runtime identifique a área e subárea de cada solicitação, selecione o contexto especializado pertinente, pesquise as melhores práticas e tecnologias aplicáveis e planeje tarefas interdisciplinares com evidência, custo e risco controlados.

Documento canônico: [Domain Intelligence & Specialization System](../architecture/domain-intelligence-and-specialization.md).

## Princípios de execução

- Identificar intenção, domínio, subdomínio, artefato e restrições separadamente.
- Usar classificação hierárquica e multilabel; não forçar uma única área.
- Manter catálogo extensível e detectar consultas fora da taxonomia.
- Especializar o contexto sem despejar conhecimento irrelevante.
- Pesquisar somente lacunas que afetem decisões ou critérios.
- Avaliar tecnologias por adequação, evidência, compatibilidade, maturidade, segurança, licença e custo total.
- Não confundir popularidade com qualidade ou adequação.
- Usar um executor com contexto especializado como padrão; delegação exige benefício mensurável.
- Preservar Policy Gate, AIVP, proveniência e autorização independente.
- Não promover especificação a implementação sem testes e benchmark.

## Fase 0 — Contratos e taxonomia

**Estado:** proposta documental.

- [x] Definir separação entre intenção, domínio, subdomínio, domínios secundários e método.
- [x] Definir taxonomia hierárquica, multilabel e extensível.
- [x] Definir estados de resolução, incerteza e fora de domínio.
- [x] Definir Domain Profile e Domain Context Bundle.
- [x] Definir critérios de avaliação tecnológica e fonte de evidência.
- [ ] Revisão adversarial da taxonomia inicial e dos contratos.
- [ ] Aprovar versionamento e política de curadoria dos perfis.

**Gate:** cada campo possui significado, fonte, escopo e política de atualização; taxonomia não é tratada como lista fechada.

## Fase 1 — Domain Resolver

**Estado:** baseline determinístico experimental implementado; fase parcialmente concluída; integração de produção pendente.

- [x] Implementar schema tipado experimental para DomainResolution, candidatos, evidências e correção.
- [x] Criar baseline lexical/determinístico e CLI reproduzível.
- [ ] Comparar classificador leve, embeddings e classificação assistida por LLM.
- [x] Implementar multilabel e hierarquia na taxonomia inicial.
- [x] Implementar estados básicos de out-of-taxonomy, provisional e needs-clarification.
- [ ] Calibrar limiares por domínio e criticidade com conjunto independente e separado por treino/validação/teste.
- [x] Registrar trechos de evidência, alternativas ranqueadas e motivo da decisão.
- [x] Implementar correção do usuário limitada à tarefa corrente, sem transformar a correção em regra universal.
- [x] Criar 32 testes unitários de contrato e um conjunto smoke inicial de 19 prompts em português.

Artefatos:
- `experiments/prototypes/domain_resolver.py`
- `experiments/prototypes/domain_taxonomy.json`
- `experiments/prototypes/test_domain_resolver.py`
- `experiments/prototypes/domain-routing-cases.json`
- `experiments/prototypes/evaluate_domain_resolver.py`

**Limite da validação:** os 19 casos foram escritos pelo projeto e não receberam revisão independente de especialistas. Os resultados medem regressão contra esse fixture, não a precisão geral do classificador. A confiança não está calibrada.

**Gate:** classificação testada por domínio, multilabel, linguagem, ambiguidade e OOD; estados incertos não são promovidos silenciosamente a RESOLVED. A conclusão deste gate continua pendente até comparação de baselines, avaliação em dados independentes, calibração e integração ao runtime.

## Fase 2 — Domain Profile Registry e Context Bundle

**Estado:** protótipo executável experimental implementado; gate de produção permanece aberto.

- [x] Implementar Registry JSON versionado com perfis ativos e versões supersedidas.
- [x] Implementar aliases, relações, inclusões e exclusões por perfil.
- [x] Representar conceitos, vocabulário, workflows, métodos, padrões, critérios, riscos e validação.
- [x] Montar Domain Context Bundle com proveniência, revisão/hash, validade, estado de inspeção e orçamento.
- [x] Definir contrato de integração com Context Engine e Retrieval Policy; runtime real ainda pendente.
- [x] Incluir identidade do snapshot, perfil, fontes, política, workspace e orçamento na chave do bundle.
- [x] Implementar TTL e invalidação derivada por perfil, fonte, snapshot e workspace.
- [x] Testar isolamento global/workspace, estados incertos, fontes obsoletas e conteúdo com sinais de prompt injection.
- [ ] Implementar adaptadores confiáveis para verificar source stamps e snapshots do runtime.
- [ ] Definir persistência transacional, concorrência e operação multi-processo.
- [ ] Expandir cobertura com perfis revisados por especialistas e fontes externas adequadas a cada domínio.
- [ ] Integrar o builder ao Context Engine/Task Planner real e validar ponta a ponta.

Artefatos:
- experiments/prototypes/domain_profile_registry.py
- experiments/prototypes/domain_profiles.json
- experiments/prototypes/test_domain_profile_registry.py

**Limites:** oito perfis-semente internos; JSON versionado e cache em memória; estimativa de tokens heurística; verificação de fonte atual depende do chamador; filtragem de injection lexical. O protótipo não é uma integração de produção.

**Gate:** nenhum pacote especializado usa fonte sem proveniência/validade; contexto irrelevante e obsoleto é controlado; workspace isolado; bundle reproduzível e limitado por orçamento. O gate de produção permanece pendente até adaptadores, persistência, revisão especializada, avaliação adversarial e integração runtime.

## Fase 3 — Domain Research e Technology Evaluator

**Estado:** protótipo experimental implementado; gate de produção e integrações reais permanecem abertos.

- [x] Implementar ClaimRequirement e registro de lacunas vinculados à tarefa e aos domínios.
- [x] Gerar planos de descoberta por tipo de afirmação e política de fonte.
- [x] Definir interface ResearchConnector para conectores externos explícitos; nenhum conector de rede de produção vem embutido.
- [x] Registrar publisher, grupo de independência, URI, datas, versão/revisão, hash verificado, licença declarada e limitações.
- [x] Verificar hash de conteúdo antes de aceitar uma fonte no Evidence Ledger.
- [x] Separar evidência favorável, contraditória, contextual, obsoleta e insuficiente.
- [x] Criar catálogo versionado de tecnologia com propostas que não promovem candidatos automaticamente.
- [x] Separar restrições eliminatórias PASS/FAIL/UNKNOWN de critérios ponderados.
- [x] Cobrir compatibilidade, segurança, maturidade, desempenho, precisão, licenciamento, manutenção, suporte, privacidade, custos e recursos por políticas de afirmação.
- [x] Exigir evidência independente para afirmações críticas e benchmarks para critérios de desempenho/qualidade.
- [x] Manter inconclusivo quando falta fonte, benchmark, contexto de ambiente ou confirmação de requisito.
- [ ] Implementar conectores de pesquisa externa reais e testados sob rate limit, timeout, licença/termos e política de rede.
- [ ] Curar candidatos reais com facts e avaliações reproduzíveis no catálogo.
- [ ] Comparar recomendações com especialistas e benchmarks independentes por domínio.
- [ ] Integrar ResearchPlan/TechnologyEvaluation ao Context Engine e Task Planner do runtime.

Artefatos:
- experiments/prototypes/domain_research.py
- experiments/prototypes/domain_research_policy.json
- experiments/prototypes/technology_catalog.json
- experiments/prototypes/test_domain_research.py

**Limites:** o protótipo não acessa a rede; conectores precisam ser fornecidos pelo runtime. Os seis registros de referência são pistas de descoberta e metodologia, não evidências de produtos específicos. O catálogo inicia vazio para não inventar capacidades. Scores ponderados são dados de avaliação declarados, exigem método/benchmark e fontes aceitas; não são produzidos por popularidade nem por estimativa livre do modelo.

**Gate:** toda recomendação importante apresenta requisitos, candidatos, restrições eliminatórias, trade-offs, evidências versionadas, ambiente de benchmark, atualidade e condições de validade. Fonte sem hash verificado, tipo adequado ou proveniência não pode apoiar uma conclusão. Ausência de evidência resulta em UNKNOWN/INCONCLUSIVE e pode exigir pesquisa, benchmark ou revisão humana. A integração de produção permanece pendente.

## Fase 4 — Planejamento interdisciplinar

**Estado:** protótipo experimental do planejador e do TaskGraph implementado; integração ao Task Planner/Verification Engine de produção pendente.

- [x] Definir entrada estruturada que associa DomainResolution e DomainContextBundle à tarefa, workspace, snapshot e taxonomia.
- [x] Validar estado, validade temporal, identidade, orçamento e consistência do DomainContextBundle antes do planejamento.
- [x] Mapear dependências explícitas entre work packages e contratos versionados entre domínios.
- [x] Produzir TaskGraph acíclico com ordenação topológica, nós de trabalho, verificações por domínio e verificação da entrega integrada.
- [x] Preservar uma work package multidisciplinar quando a divisão não for necessária; não fragmentar por domínio apenas para criar especialistas.
- [x] Exigir requisito e critério de aceitação rastreáveis para cada domínio resolvido, inclusive domínios secundários.
- [x] Registrar conflitos explicitamente; conflitos sem decisão referenciada bloqueiam o plano em vez de serem resolvidos por inferência silenciosa.
- [x] Exigir critérios de integração que cubram todos os requisitos em planos multidomínio.
- [x] Avaliar elegibilidade para delegação somente com independência, contexto isolável, contrato, evidência e benefício mensurado superior ao overhead.
- [x] Manter execução e delegação desautorizadas; o resultado é apenas uma proposta de planejamento.

Artefatos:
- `experiments/prototypes/interdisciplinary_planner.py`
- `experiments/prototypes/test_interdisciplinary_planner.py`
- `decisions/ADR-0007-interdisciplinary-task-planning.md`

**Limites:** os requisitos e work packages são entradas estruturadas do chamador; extração semântica automática e integração ao Task Planner real ainda não existem. O protótipo não resolve conflitos humanos, despacha agentes, executa ferramentas nem autoriza mudanças. O status da Fase 4 é experimental, não produção.

**Gate:** critérios de todos os domínios permanecem rastreáveis até a entrega integrada; cada interface é versionada e verificada; o DAG é acíclico; conflitos não resolvidos bloqueiam; delegação não ocorre sem benefício medido e autorização independente. A promoção para produção depende de integração real com Task Planner e Verification Engine, proveniência confiável dos requisitos e avaliação com tarefas representativas.

## Fase 5 — Benchmark, calibração e segurança

**Estado:** pipeline experimental versionado e testes adversariais implementados; gate de qualidade/produção continua aberto.

- [x] Criar dataset multilabel versionado `diss-routing-benchmark-v1.json`, com 35 casos: 10 development, 11 calibration e 14 test.
- [x] Incluir formulações em português/inglês, tarefas multidomínio, termos lexicais ambíguos, mudança de contexto, OOD, near-OOD, alto impacto e abstenção.
- [x] Manter correção humana limitada à tarefa em testes de regressão; correções não alteram o resolvedor nem a taxonomia global.
- [x] Calcular exact-set accuracy, micro/macro-F1, top-1/top-3/top-5, métricas hierárquicas, acurácia de status, OOD, ambiguidade e sinalização de alto impacto.
- [x] Implementar diagnóstico de calibração com Brier Score, ECE e reliability bins; ajuste isotônico PAVA treinado exclusivamente no split calibration e medido no split test.
- [x] Medir latência mediana/P95 do resolvedor lexical com clock monotônico e publicar escopo/limitações da medição.
- [x] Comparar B0 (sem roteamento) com B1 (resolvedor lexical); declarar B2/B3/B4 como NÃO EXECUTADOS enquanto não houver adaptadores/modelos e orçamento equivalentes.
- [x] Registrar ausência de chamadas de modelo pagas; não inferir custo total de CPU/energia sem telemetria.
- [x] Testar payloads de prompt injection em perfis/documentos locais recuperados e verificar quarentena lexical no bundle (fixtures).
- [ ] Testar páginas externas vivas após existir conector real com política de rede, termos e proteção de injection.
- [x] Testar encaminhamento incorreto/OOD/ambiguidade e sinalização de domínios de alto impacto.
- [x] Testar fontes de perfil expiradas/supersedidas, afirmações de licença inadequadas e evidências de licença contraditórias.

Artefatos:
- `experiments/prototypes/diss-routing-benchmark-v1.json`
- `experiments/prototypes/diss_benchmark.py`
- `experiments/prototypes/test_diss_benchmark.py`
- `experiments/prototypes/test_diss_phase5_security.py`
- `decisions/ADR-0008-diss-benchmark-calibration-security.md`
- [Protocolo canônico de benchmark](../experiments/domain-routing-benchmark.md)

**Resultado observado na CI #46785085312:** 290 testes passaram; no split test do baseline lexical, exact-set accuracy 0,50, micro-F1 0,727, macro-F1 0,556, F1 hierárquico 0,80, top-1 0,846 e acurácia de status 0,50. OOD: 1/1 abstido corretamente; ambiguidade: 0/1 reconhecida; sensibilidade do hint de alto impacto: 0,333 (1/3), especificidade 1,0. Latência no runner GitHub Actions: mediana 4,39 ms e P95 8,84 ms por resolução lexical (não é latência total). PAVA foi ajustado em 10 observações (8 positivas/2 negativas), mas o Brier piorou de 0,1569 para 0,2727 no test; o calibrador recebeu NOT_ACCEPTED_BRIER_REGRESSION e deployment_eligible=false. ECE caiu de 0,3729 para 0,2727; isso não supera a regressão de Brier. Métricas de calibração são condicionais aos casos em que o resolvedor emite candidato; três casos de teste sem candidato ficaram fora.

**Evidência/limites:** todos os 35 rótulos são produzidos pelo próprio projeto e ainda não foram revisados independentemente por especialistas. As métricas são diagnósticas e servem para validar o pipeline e revelar regressões; não provam precisão em produção. O baseline continua lexical e não calibrado no runtime. O ajuste isotônico é experimental e precisa ser validado em conjunto independente maior antes de qualquer uso operacional. A quarentena de injection é lexical e não cobre ataques semânticos, multimodais ou páginas externas vivas. A CI publica o relatório JSON como artefato, mas não o promove como certificado de segurança.

**Gates ainda abertos:** anotação independente; cobertura representativa por domínio e idioma; adaptação e comparação real de classificador leve/embeddings/LLM sob hardware, dados e orçamento equivalentes; calibração por domínio/criticidade com volume suficiente; medição de energia/RAM/CPU e custo total; avaliação independente de injection e roteamento de alto impacto; integração ao runtime e revisão humana dos limiares.

**Gate:** métricas, conjunto, versão, divisões e condições de validade precisam estar publicados e reproduzíveis. Nenhuma alegação de conformidade, precisão geral ou segurança integral é permitida somente com base em testes sintéticos ou CI.

## Fase 6 — Evolução e operação

- [ ] Monitorar mudanças nos domínios e tecnologias.
- [ ] Propor atualização de perfis por evidência e curadoria.
- [ ] Detectar obsolescência, conflito e supersessão.
- [ ] Reexecutar testes após atualização de taxonomia, fontes ou classificador.
- [ ] Medir valor por tarefa aceita, não por quantidade de fontes, agentes ou tokens.
- [ ] Manter fallback e abstenção para áreas novas.

**Gate final:** melhoria mensurável de qualidade ou eficiência, sem regressão de segurança, autoridade, precisão ou continuidade.

## Fase 7 — Agent Skills reutilizáveis

**Estado:** catálogo experimental com 50 skills; integração ao runtime e validação de qualidade pendentes.

- [x] Adotar o formato aberto em `.agents/skills/<name>/SKILL.md`.
- [x] Criar 50 skills de engenharia, IA/modelos, multimodalidade, hardware, ciência, segurança e gestão.
- [x] Criar manifesto com domínios DISS, modalidades, capacidades, risco, versão e SHA-256.
- [x] Implementar validador, descoberta determinística e carregamento progressivo experimental.
- [x] Omitir arquivos inteiros quando excederem orçamento, sem truncamento.
- [ ] Revisão por especialistas, especialmente riscos altos/críticos.
- [ ] Benchmark positivo/negativo de ativação em português e inglês.
- [ ] Integração com DISS, Context Engine, Task Planner e Verification Engine.
- [ ] Medir benefício por tarefa aceita, custo, redundância e regressões.
- [ ] Definir licença antes de redistribuir o catálogo.

**Gate:** integridade das 50 skills verificada; nenhuma skill concede permissões; integração operacional exige carregamento seletivo e melhoria mensurável.

Artefatos: `.agents/skills/registry.json`, `.agents/skills/*/SKILL.md`, `architecture/agent-skills-catalog.md`, `experiments/prototypes/agent_skills_registry.py` e testes.
## Benchmark canônico

- [Matriz de benchmark de resolução e especialização](../experiments/domain-routing-benchmark.md).

## Dependências

- Contratos do núcleo.
- Context Engine e Retrieval Policy.
- Norma de Execução Autônoma e Comunicação.
- AIVP.
- Norma de Eficiência de Geração.
- Arquitetura do Runtime de Inferência.
- Policy Gate e memória com proveniência.

## Critério global de conclusão

O DISS não estará implementado porque o catálogo ou os documentos existam. A conclusão depende de runtime funcional, perfis versionados, classificação calibrada, recuperação especializada, avaliações tecnológicas reproduzíveis, benchmarks por domínio, testes de segurança e integração validada com o Task Planner e o Verification Engine.
