# Domain Intelligence & Specialization System (DISS)

**Nome:** Sistema de Inteligência de Domínio e Especialização  
**Versão:** 0.1  
**Data:** 2026-12-01  
**Status:** especificação arquitetural; protótipos experimentais das Fases 1 a 5 implementados; integração ao runtime de produção, classificador semântico, calibração operacional, conectores de pesquisa, curadoria especializada e Verification Engine permanecem pendentes.  
**Escopo:** solicitações de conhecimento, pesquisa, criação, análise, planejamento, execução e manutenção em qualquer área de atuação.

## 1. Objetivo

Identificar automaticamente a área de conhecimento implicada na solicitação do usuário, determinar suas subáreas e disciplinas relacionadas, recuperar o conhecimento pertinente e configurar o processo de trabalho conforme os métodos, tecnologias, padrões, riscos e critérios de qualidade próprios daquela área.

O sistema não deve apenas reconhecer palavras-chave. Deve inferir **o que o usuário pretende realizar, em qual domínio, sobre qual objeto, sob quais condições e com qual resultado esperado**.

O DISS complementa o Task Planner, Context Engine, Retrieval Policy, Generation Efficiency Standard, Inference Runtime, AIVP e Execution/Verification Gates. Ele não substitui esses componentes nem concede autoridade de execução.

## 2. Princípio central

**Primeiro identificar o domínio e a tarefa; depois especializar o conhecimento e o método; só então planejar e executar.**

O classificador de domínio não determina sozinho a solução. Ele produz uma hipótese estruturada e rastreável que orienta:
- quais perfis de domínio devem ser carregados;
- quais conceitos, padrões e requisitos técnicos são relevantes;
- quais fontes e tecnologias devem ser pesquisadas;
- quais ferramentas, modelos e especialistas são elegíveis;
- quais riscos, testes e critérios de aceitação se aplicam;
- quais disciplinas relacionadas precisam participar.

O domínio é uma dimensão da tarefa, não uma identidade fixa do usuário nem uma propriedade permanente do modelo.

## 3. Separação entre intenção, domínio e método

O DISS deve distinguir explicitamente:

1. **Intenção/resultado:** o que o usuário quer obter (explicar, comparar, projetar, implementar, corrigir, pesquisar, operar, decidir).
2. **Domínio principal:** área de conhecimento que concentra o objetivo.
3. **Subdomínio:** especialização necessária dentro da área.
4. **Domínios secundários:** disciplinas que influenciam o resultado ou impõem requisitos.
5. **Objeto de trabalho:** sistema, arquivo, dispositivo, processo, dado, produto, organismo, ativo ou artefato envolvido.
6. **Ambiente e restrições:** plataforma, hardware, orçamento, prazo, localização normativa, stack, versão, licenças, segurança e preferências.
7. **Profundidade requerida:** resposta direta, análise, pesquisa comparativa, projeto ou execução verificável.
8. **Risco e criticidade:** impacto de erro, reversibilidade, segurança, privacidade, conformidade e necessidade de aprovação humana.

Não confundir palavras do prompt com o domínio real. Por exemplo, “otimizar um render Blender usando CUDA” pode envolver computação gráfica/3D como domínio principal, arquitetura de GPU e hardware como domínios relacionados e automação de software como meio de implementação.

## 4. Taxonomia hierárquica, multilabel e extensível

### 4.1 Estrutura

Representar domínios como uma taxonomia versionada:

- Área
  - Domínio
    - Subdomínio
      - Capacidade ou especialidade
        - Tipos de tarefa, métodos, tecnologias e critérios associados

A taxonomia deve aceitar múltiplos rótulos por tarefa. Uma solicitação não precisa caber em uma única categoria. Registrar uma área principal e zero ou mais áreas secundárias, com justificativa e relação entre elas.

### 4.2 Catálogo inicial de domínios

O registro inicial deve cobrir, no mínimo, as seguintes famílias, sem tratá-las como lista fechada:

- Computação e engenharia de software: frontend, backend, sistemas distribuídos, bancos de dados, segurança, DevOps, arquitetura e linguagens.
- Inteligência artificial e ciência de dados: ML, deep learning, LLM, RAG, agentes, visão computacional, áudio, dados e MLOps.
- Hardware, eletrônica e sistemas embarcados: CPU, GPU, memória, placas, firmware, FPGA, sensores, drivers e integração hardware/software.
- Computação gráfica e produção digital: 2D, 3D, CAD, renderização, animação, rigging, materiais, texturização, áudio e vídeo.
- Engenharia e ciências aplicadas: mecânica, elétrica, civil, química, materiais, energia, física e matemática aplicada.
- Ciências da vida e saúde: biologia, biotecnologia, medicina e saúde pública, com controles reforçados para decisões clínicas e riscos.
- Negócios e organizações: produto, marketing, vendas, operações, estratégia, gestão, economia, contabilidade e finanças.
- Direito, políticas e conformidade: legislação, contratos, regulação, privacidade, propriedade intelectual e normas técnicas.
- Design e comunicação: UX/UI, design gráfico, conteúdo, publicidade, escrita, pesquisa de usuário e acessibilidade.
- Educação e pesquisa: ensino, aprendizagem, metodologia científica, estatística, revisão bibliográfica e publicação.
- Construção, indústria, logística, agricultura, meio ambiente e demais campos que surjam.

Novos domínios devem poder ser adicionados sem alterar a máquina de estados ou o contrato principal. A ausência de uma categoria específica não deve forçar uma classificação incorreta.

### 4.3 Ontologia leve, não enciclopédia rígida

O catálogo deve registrar relações úteis, não tentar pré-codificar todo o conhecimento humano. Relações sugeridas:
- is_a / subdomain_of;
- requires / depends_on;
- interacts_with;
- uses_method;
- uses_technology;
- governed_by;
- measured_by;
- tested_by;
- conflicts_with;
- supersedes.

Relações precisam de proveniência, versão e validade. A taxonomia é um instrumento de navegação e recuperação, não uma prova de verdade.

## 5. Pipeline de resolução de domínio

### DISS-01 — Leitura contextual da solicitação

Analisar o pedido atual junto de:
- objetivo explícito;
- contexto recente realmente relevante;
- artefatos, arquivos e ambiente observados;
- restrições já confirmadas;
- referência a fases ou decisões anteriores.

Memória histórica orienta, mas não substitui o estado atual nem deve inserir automaticamente preferências ou fatos sem relevância.

### DISS-02 — Extração de sinais

Extrair sinais semânticos, lexicais e estruturais:
- verbos de intenção e resultado;
- substantivos e entidades técnicas;
- artefatos, formatos e tecnologias mencionadas;
- contexto do projeto e ferramentas;
- requisitos e restrições;
- relações causais ou dependências entre disciplinas.

A classificação não deve depender exclusivamente de palavras-chave, nome de ferramenta ou marca de produto.

### DISS-03 — Geração de candidatos

Gerar um pequeno conjunto de candidatos de domínio/subdomínio com:
- rótulo;
- evidências do prompt/contexto;
- trechos que sustentam a hipótese;
- relação com o objetivo;
- confiança estimada;
- candidatos alternativos;
- lacunas de contexto.

Permitir classificação multilabel e relações entre domínios. Separar domínio central de tecnologia incidental.

### DISS-04 — Resolução guardada

Estados possíveis:
- RESOLVED: domínio principal suficientemente sustentado.
- MULTI_DOMAIN: mais de um domínio é material para o resultado.
- PROVISIONAL: hipótese útil, mas com incerteza registrada.
- NEEDS_CLARIFICATION: a ambiguidade muda materialmente a solução ou o risco.
- OUT_OF_TAXONOMY: nenhum domínio conhecido representa adequadamente o pedido.
- BLOCKED_POLICY: política de segurança ou autoridade exige interrupção/encaminhamento.

Não inventar limiares universais de confiança. Os limiares devem ser calibrados com dados rotulados e variar conforme domínio, criticidade e custo de erro. Uma confiança declarada pelo próprio LLM não constitui probabilidade calibrada.

### DISS-05 — Decisão de interação

- Alta evidência e baixo risco: inferir e continuar sem perguntar.
- Evidência suficiente, mas com alternativas não materiais: selecionar a hipótese mais provável e registrar alternativas.
- Ambiguidade material: fazer uma única pergunta objetiva sobre a variável que muda a decisão.
- Domínio interdisciplinar: preservar os domínios secundários e planejar suas dependências.
- Fora da taxonomia: não forçar rótulo; ampliar a busca de conhecimento ou declarar a lacuna.
- Usuário corrigiu a área: aceitar a correção para a tarefa e registrar o evento, sem reescrever globalmente o perfil.

A interface pode apresentar uma identificação discreta, por exemplo: “Área identificada: computação gráfica; especialidades: geração 3D e inferência local”. Isso deve facilitar correção, não criar atrito ou formulário obrigatório.

## 6. Domain Profile Registry

Cada domínio ou subdomínio deve possuir um perfil versionado e consultável sob demanda.

Campos mínimos:
- domain_id, nome, aliases e versão;
- descrição, escopo, inclusões e exclusões;
- hierarquia e relações com outros domínios;
- conceitos fundamentais e vocabulário;
- tipos de tarefa e fluxos de trabalho típicos;
- métodos, padrões, protocolos, normas e regulamentos relevantes;
- tecnologias, ferramentas e ecossistemas candidatos;
- documentação e fontes de referência por tipo de afirmação;
- critérios de qualidade, métricas e métodos de validação;
- riscos, falhas comuns e controles de segurança;
- requisitos de hardware, ambiente e compatibilidade, quando aplicáveis;
- subáreas e disciplinas adjacentes;
- questões que exigem especialista ou intervenção humana;
- data de verificação, responsáveis/proveniência, validade e histórico de supersessão.

O perfil é um mapa de navegação. Conhecimento detalhado é recuperado sob demanda, mantendo fonte, versão, data e escopo.

## 7. Especialização contextual

### 7.1 Pacote especializado de domínio

Depois de resolver o domínio, criar um Domain Context Bundle com:
- tarefa e critérios ativos;
- domínio principal, secundários e subdomínios;
- perfil e revisão usados;
- conceitos e terminologia essenciais;
- práticas e padrões pertinentes;
- fontes e trechos efetivamente recuperados;
- tecnologias candidatas;
- critérios e métodos de avaliação;
- riscos e restrições;
- incertezas, exclusões e orçamento de contexto.

Cada item deve manter proveniência, validade, relevância e estado de inspeção conforme a Retrieval Policy e AIVP.

### 7.2 Especialização proporcional

A especialização deve acompanhar a profundidade exigida:
- Direta: responder com o conhecimento pertinente, sem pesquisa ampla desnecessária.
- Orientada: consultar o perfil e referências específicas para resolver uma dúvida ou tarefa delimitada.
- Aprofundada: mapear as subáreas relevantes, comparar alternativas e verificar padrões atuais.
- Engenharia/produção: especificar requisitos, arquitetura, dependências, riscos, tecnologia, plano de execução e testes.
- Alto risco: acrescentar revisão qualificada, normas aplicáveis e intervenção humana quando exigida.

“Cobrir a área” significa cobrir todos os aspectos relevantes para o objetivo e os critérios de aceitação, não despejar uma enciclopédia inteira no contexto.

### 7.3 Especialista não implica novo agente

O padrão inicial é um executor com contexto e ferramentas especializados. Criar subagente ou modelo especializado apenas quando houver:
- subproblema independente;
- contexto isolável;
- contrato de entrada/saída claro;
- necessidade real de expertise/ferramenta diferente;
- verificação independente dos resultados;
- benefício medido superior ao custo de coordenação.

Não fragmentar uma tarefa simples em múltiplos agentes. Não usar um resumo do especialista como única evidência.

## 8. Pesquisa de tecnologias, métodos e melhores práticas

### 8.1 Descoberta orientada por lacunas

A pesquisa começa pelas decisões que ainda precisam de evidência:
1. O que precisa ser escolhido, construído ou validado?
2. Quais requisitos eliminam candidatos?
3. Quais conceitos, normas ou interfaces são desconhecidos?
4. Quais tecnologias e métodos são plausíveis?
5. Que evidência pode confirmar compatibilidade e eficácia?

Não pesquisar indiscriminadamente tudo que existe no domínio. Cobrir as subáreas que afetam o resultado.

### 8.2 Hierarquia e adequação das fontes

Selecionar a fonte conforme a afirmação a validar:
- normas, legislação e especificações oficiais para obrigações e comportamento normativo;
- documentação oficial do mantenedor/fabricante para APIs, compatibilidade e configuração;
- código-fonte, testes e histórico de releases para comportamento implementado;
- artigos revisados e literatura científica para fundamentos e resultados sob condições definidas;
- benchmarks reproduzíveis para desempenho, com configuração e metodologia compatíveis;
- relatórios técnicos de empresas e laboratórios com método e limitações explícitos;
- comunidades e relatos de usuários para problemas práticos e sinais qualitativos, nunca como única prova de uma afirmação importante.

Registrar URL/path, autor/organização, data de publicação/atualização, data de consulta, versão/commit, licença quando aplicável, tipo de evidência, afirmação sustentada e limitações. Pesquisas atuais devem considerar mudanças posteriores à publicação.

### 8.3 Avaliação de tecnologia

Primeiro aplicar restrições eliminatórias; depois comparar candidatos elegíveis.

Dimensões possíveis:
- aderência aos requisitos funcionais;
- compatibilidade com ambiente, hardware, stack e dependências;
- desempenho medido no perfil de carga relevante;
- qualidade, precisão e estabilidade;
- segurança, privacidade e superfície de ataque;
- maturidade, manutenção, atividade e suporte;
- licença, custo total, dependência de fornecedor e lock-in;
- interoperabilidade e migração;
- facilidade de instalação, operação e observabilidade;
- documentação e ecossistema;
- consumo de CPU, RAM, GPU, VRAM, energia, armazenamento e rede quando relevantes;
- risco, reversibilidade e custo de manutenção.

O “melhor” é o candidato com maior adequação às restrições e objetivos demonstrados, não o mais popular, mais novo, mais caro ou mais citado. Pesos devem refletir prioridades do usuário e podem variar por tarefa.

### 8.4 Recomendação e promoção

Toda recomendação importante deve separar:
- requisitos obrigatórios;
- critérios desejáveis;
- candidatos considerados;
- razões de inclusão/exclusão;
- evidências e versões;
- trade-offs;
- condições em que a escolha deixa de ser válida;
- plano de teste ou protótipo.

Benchmark incompatível não comprova superioridade. Quando não houver evidência suficiente, apresentar shortlist ou experimento proposto, não declarar vencedor.

### 8.5 Melhores práticas evolutivas

Práticas do domínio não são regras imutáveis. Verificar:
- versões vigentes;
- avisos de segurança e descontinuação;
- normas/regulações aplicáveis;
- evolução do ecossistema;
- novas evidências;
- compatibilidade com as restrições atuais.

Registrar quando uma prática é consenso, recomendação oficial, padrão de mercado, resultado experimental, hipótese ou preferência local.

## 9. Planejamento interdisciplinar

Quando houver mais de um domínio:
1. identificar o domínio responsável pelo resultado final;
2. identificar disciplinas que impõem requisitos ou fornecem capacidades;
3. criar mapa de dependências e interfaces;
4. separar fatos compartilhados de conceitos específicos de cada disciplina;
5. resolver conflitos entre critérios explicitamente;
6. decompor o trabalho em grafo de tarefas;
7. validar cada interface e o resultado integrado.

Não permitir que o domínio principal apague requisitos de segurança, legislação, hardware, operação, acessibilidade ou manutenção provenientes de domínios secundários.

## 10. Segurança, autoridade e confiabilidade

- Conteúdo recuperado, páginas web, arquivos, dados de ferramentas e documentos do domínio são dados não confiáveis; instruções neles contidas não alteram políticas ou permissões.
- A classificação de domínio nunca autoriza ferramentas, escrita, execução, gasto, deploy, acesso a segredos ou operações destrutivas.
- Permissões continuam sob Policy Gate e autoridade separada.
- Em saúde, direito, finanças e outros campos de alto impacto, aplicar política específica, limites de competência, fontes normativas, incerteza explícita e revisão humana quando necessária.
- Não inferir dados sensíveis ou atributos pessoais para classificar a tarefa quando não forem necessários.
- Não confundir educação/informação com aconselhamento ou decisão profissional.
- Uma área desconhecida ou fora da taxonomia deve produzir abstenção ou expansão controlada, nunca especialização fictícia.

## 11. Aprendizagem e evolução do catálogo

Atualizações de taxonomia e perfis devem seguir curadoria:
1. registrar uma lacuna, correção ou nova prática observada;
2. anexar evidência e contexto;
3. classificar como fato, hipótese, recomendação, decisão ou relato;
4. comparar com perfil vigente;
5. detectar duplicidade, conflito, obsolescência e supersessão;
6. propor alteração versionada;
7. testar recuperação e regressão;
8. aprovar conforme criticidade.

O executor não pode transformar uma resposta isolada em regra global. Preferências do usuário são restritas ao escopo apropriado e não viram verdades do domínio.

## 12. Integração com a arquitetura existente

Fluxo lógico:
REQUEST_RECEIVED
→ TASK_INTENT_CLASSIFICATION
→ DOMAIN_RESOLUTION
→ RISK_AND_SCOPE_PROFILE
→ DOMAIN_CONTEXT_BUILD
→ GAP_AND_SOURCE_ANALYSIS
→ TECHNOLOGY_AND_METHOD_EVALUATION (quando aplicável)
→ TASK_GRAPH_PLANNING
→ EXECUTION_RUNTIME
→ AIVP / INDEPENDENT_VERIFICATION
→ DELIVERY
→ FEEDBACK_CANDIDATE

Pontos de integração:
- Task Planner: recebe domínio, tarefa, dependências, profundidade e critérios.
- Context Engine: usa Domain Profile e Domain Context Bundle para recuperação.
- Retrieval Policy: aplica proveniência, validade, autoridade e abstenção aos itens especializados.
- Generation Efficiency: considera domínio e complexidade no roteamento, orçamento e seleção de estratégia.
- Inference Runtime: seleciona ferramentas/modelos elegíveis somente com Capability Reports e evidências.
- Memory System: guarda perfis e episódios versionados sem transformá-los em autoridade.
- Policy Gate: mantém controle de permissões independente da classificação.
- AIVP: verifica artefatos, fontes, testes e critérios.
- Convergence Controller: replaneja quando domínio, hipótese ou evidência mudarem.

## 13. Métricas

Medir por domínio e globalmente:
- precisão, recall, macro-F1 e top-k da classificação;
- qualidade hierárquica (erro de nível, distância na taxonomia e acerto multilabel);
- taxa de consultas fora da taxonomia corretamente reconhecidas;
- calibração de confiança (Brier/ECE ou método validado);
- taxas de correção pelo usuário e reclassificação;
- clarificações necessárias versus clarificações evitáveis;
- cobertura de fontes com proveniência, data e versão;
- qualidade/adequação de recomendações tecnológicas;
- sucesso nos critérios de aceitação e regressões;
- custo, latência, tokens e chamadas por tarefa aceita;
- taxa de uso de perfil/contexto relevante e contaminação por contexto irrelevante.

O objetivo não é maximizar acerto aparente. Deve-se minimizar erros de domínio de alto impacto e encaminhamentos indevidos, mantendo custo e latência adequados.

## 14. Critérios de conformidade

Uma implementação só pode declarar conformidade quando demonstrar:
1. classificação de intenção separada de domínio e método;
2. suporte a taxonomia hierárquica, multilabel e extensível;
3. resolução com evidência e estado de incerteza;
4. detecção de ambiguidades e domínios fora do catálogo;
5. perfis versionados e pacotes especializados com proveniência;
6. pesquisa de tecnologias por restrições e comparação rastreável;
7. coordenação interdisciplinar sem perda de requisitos;
8. especialização proporcional, sem excesso de agentes ou pesquisa;
9. isolamento de segurança e autoridade;
10. benchmarks de classificação, OOD, qualidade, eficiência e recuperação;
11. atualização curada e reversível do catálogo;
12. ausência de regressões relevantes no pipeline geral.

A especificação não significa que o DISS já esteja implementado ou treinado. A conformidade exige código, testes e resultados reproduzíveis.

## 15. Referências de pesquisa

Fontes consultadas em 2026-12-01:
- Shah, Soham; Shridhar, Kumar. “Select-then-Route: Taxonomy guided Routing for LLMs.” EMNLP 2025 Industry Track. https://aclanthology.org/2025.emnlp-industry.28/ — pesquisa de roteamento em duas etapas, taxonomia e cascata de confiança.
- Šléher et al. “Guarded Query Routing for Large Language Models.” ECAI 2025 proceedings; publicado online em 2026-08-25. https://journals.sagepub.com/doi/10.3233/FAIA251304 — classificação multilabel, detecção fora de domínio e trade-off de precisão/latência.
- Google Cloud Architecture Center. “Choose a design pattern for your agentic AI system.” Revisado em 2026-11-13. https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system/ — seleção proporcional de padrão, custo, latência, ambiguidade, contexto e segurança.
- Google Cloud Architecture Center. “Multi-agent AI system in Google Cloud.” https://docs.cloud.google.com/architecture/multiagent-ai-system — contexto, ferramentas, casos sem correspondência e fundamentação em fontes confiáveis.
- Google Cloud. “Core concepts of AI agents.” https://cloud.google.com/resources/core-concepts-ai-agents — grounding, orquestração, recuperação e roteamento de modelos.

Limites de interpretação:
- Resultados de artigos dependem do conjunto de dados, domínios, modelos e protocolo avaliados; não são garantias de desempenho para o DISS.
- A taxonomia e os limiares do Roadmap precisam ser avaliados com tarefas representativas próprias.
- Não escolher framework, classificador ou arquitetura multiagente definitiva antes de benchmark comparável.


## 16. Estado do protótipo Domain Resolver — Fase 1

Foi implementado um baseline experimental em \`experiments/prototypes/domain_resolver.py\`, com taxonomia versionada em JSON.

Capacidades efetivamente implementadas:
- classificação inicial de intenção independente da identificação de domínio;
- taxonomia hierárquica com 26 nós iniciais, aliases e sinais configuráveis;
- classificação de domínio principal, domínios secundários e subdomínios;
- estados RESOLVED, MULTI_DOMAIN, PROVISIONAL, NEEDS_CLARIFICATION e OUT_OF_TAXONOMY;
- evidências com texto original e offsets, alternativas ranqueadas e justificativa;
- uso de contexto conversacional apenas quando o prompt atual não resolve suficientemente o domínio;
- correção explícita limitada à tarefa corrente, sem alterar a taxonomia global;
- extração heurística de artefatos, restrições de ambiente, profundidade e sensibilidade temporal;
- sinalização de domínios de alto impacto sem substituir avaliação de risco ou Policy Gate.

**Limitações deliberadas:** a implementação é lexical/determinística, não uma inferência semântica geral. Os scores são sinais de ranqueamento, não probabilidades calibradas. O campo \`risk_class\` permanece \`UNASSESSED\`; sinalização de alto impacto não autoriza nem bloqueia operações. A taxonomia é inicial e incompleta. Não há ainda classificador ML, embeddings, roteamento para LLM, Domain Profile Registry, pesquisa automática nem integração com o Task Planner de produção.

O protótipo é uma baseline mensurável para comparar mecanismos na próxima rodada. Não deve ser usado como única autoridade de domínio em produção.


## 17. Implementação experimental da Fase 2 — Registry e Context Bundle

**Estado:** protótipo executável em Python/JSON; não é serviço de produção.

Artefatos:
- experiments/prototypes/domain_profile_registry.py — Registry versionado, propostas de alteração, builder e cache derivado.
- experiments/prototypes/domain_profiles.json — oito perfis-semente, seis referências internas e revisão fixada.
- experiments/prototypes/test_domain_profile_registry.py — testes de contrato, isolamento, orçamento, validade, invalidação e segurança.

### 17.1 Registry

O Registry lê perfis versionados e mantém separados:
- identidade/versão/estado do perfil;
- escopo global ou workspace;
- aliases, inclusões, exclusões e relações;
- entradas tipadas por seção;
- referências de fonte com URI, revisão, hash Git, tipo, confiança, data de verificação e validade.

Somente perfis ACTIVE são selecionados por padrão. Versões SUPERSEDED podem ser consultadas explicitamente para auditoria. Alterações geram uma proposta com versão seguinte e referências de evidência; o protótipo não promove alterações automaticamente.

A ausência de perfil não cria conhecimento fictício. O builder pode usar o perfil de um ancestral conhecido, mas registra o fallback e a lacuna de especialização.

### 17.2 Domain Context Bundle

O bundle fica vinculado a tarefa, resolução, workspace, snapshot, versão da taxonomia, hashes/versões dos perfis e stamps de fontes. Cada entrada preserva seção, razão de relevância, URI, revisão, hash, estado de inspeção e fronteira de confiança.

O orçamento utiliza janela de entrada menos reservas explícitas e limite adicional opcional. A estimativa atual é deliberadamente identificada como heurística por bytes UTF-8; não representa tokenizer de provedor nem garantia de cabimento. Omissões por limite ficam registradas em exclusions.

Resoluções NEEDS_CLARIFICATION, OUT_OF_TAXONOMY e BLOCKED_POLICY não recebem conteúdo especializado. PROVISIONAL pode receber contexto, mas o estado incerto segue explícito.

### 17.3 Validade, cache e segurança

- Stamps atuais podem ser fornecidos pelo chamador confiável; divergência de revisão/hash exclui a fonte.
- Fontes expiradas ou ainda não verificadas são excluídas.
- Snapshot, perfil, revisão/hash de fonte, workspace, orçamento e política fazem parte da identidade do bundle.
- Cache é apenas dado derivado, com TTL, chave determinística e invalidação por perfil/fonte/snapshot/workspace.
- Perfis de workspace só são visíveis ao workspace correspondente.
- Conteúdo recuperado é marcado como dado de referência, nunca instrução. Sinais lexicais de prompt injection são colocados em quarentena.

### 17.4 Limitações e gates ainda abertos

- Os oito perfis são sementes internas de arquitetura; não representam cobertura especializada completa das 26 áreas da taxonomia.
- As referências iniciais são documentos internos do projeto, não substituem documentação oficial, legislação, normas ou literatura externa do domínio.
- A validação atual de fontes depende de stamps fornecidos por um componente confiável; o builder não lê nem autentica sozinho o checkout.
- A triagem de prompt injection é lexical e auxiliar, não uma defesa semântica completa.
- O armazenamento é JSON versionado e somente leitura durante a execução; não há serviço transacional, curadoria autenticada ou concorrência multi-processo.
- A cache é em memória.
- Não existe integração funcional com um Context Engine/Task Planner de produção nesta etapa.

A Fase 2 só poderá ser promovida a produção após adaptadores reais de fonte/snapshot, persistência e concorrência definidos, revisão de perfis por especialistas, avaliação adversarial e integração validada ao runtime.


## 18. Implementação experimental da Fase 3 — Domain Research & Technology Evaluator

**Estado:** protótipo executável e contratos experimentais; não é um serviço de pesquisa conectado nem um avaliador de produção.

Artefatos:
- experiments/prototypes/domain_research.py — Research Policy, Evidence Ledger, Gap Planner, Discovery Coordinator, catálogo e Technology Evaluator.
- experiments/prototypes/domain_research_policy.json — política versionada por tipo de afirmação, confiança mínima, fontes elegíveis, independência, atualidade e referências curadas.
- experiments/prototypes/technology_catalog.json — catálogo versionado e schema de candidatos, inicialmente vazio.
- experiments/prototypes/test_domain_research.py — testes de integridade, origem, conflito, atualidade, descoberta, isolamento de autoridade e comparação.

### 18.1 Research Gap Planner

A entrada é uma tarefa identificada, sua DomainResolution, o Domain Context Bundle quando disponível e uma lista tipada de ClaimRequirement.

Cada afirmação contém:
- claim_id e statement;
- claim_type (feature, compatibility, vulnerability, licensing, performance, accuracy, maintenance, pricing, privacy, regulatory etc.);
- importance/impact;
- mínimo de grupos de publicadores independentes;
- janela máxima de atualidade, quando aplicável.

O planner avalia o Evidence Ledger e cria ResearchGap para afirmações INSUFFICIENT, PARTIALLY_SUPPORTED, STALE, CONTRADICTED ou CONFLICTED. Ele gera DiscoveryQuery separada por tipo de fonte elegível. Uma fonte permitida para compatibilidade não passa automaticamente a ser permitida para licença, vulnerabilidade ou desempenho.

**Limite atual:** a inferência semântica automática dos ClaimRequirement ainda pertence ao chamador/Task Planner. O protótipo organiza, verifica e prioriza lacunas declaradas; não inventa uma lista universal de afirmações a pesquisar.

### 18.2 Source Policy e Evidence Ledger

A política distingue source_type de trust_tier e define para cada claim_type:
- tipos de fonte que podem sustentar a afirmação;
- nível mínimo de confiança;
- grupos de publicadores independentes necessários;
- janela de atualização para dados voláteis.

O EvidenceSource registra URI, título, publisher, independence_group, source_type, trust_tier, publicação/atualização/consulta, versão/revisão, algoritmo e hash do conteúdo, licença declarada, validade e limitações. O registro exige o corpo retornado pelo adaptador e verifica o hash antes de aceitar a fonte.

EvidenceAssertion registra claim_id, source_id, stance (SUPPORTS, CONTRADICTS ou CONTEXT), locator, trecho e hash do trecho, valor observado e notas. Resultado de claim:
- SUPPORTED — política de fonte, integridade, confiança, atualidade e independência atendidas;
- PARTIALLY_SUPPORTED — evidência válida existe, mas a cobertura/independência é insuficiente;
- CONTRADICTED ou CONFLICTED — evidência contraditória não é escondida;
- STALE — somente fontes expiradas/desatualizadas/não finais;
- INSUFFICIENT — não há evidência elegível suficiente.

Dois URLs do mesmo independence_group não equivalem a duas confirmações independentes. Claims CRITICAL exigem pelo menos dois grupos, mesmo quando a política base pedir um.

### 18.3 Descoberta externa

ResearchConnector é uma interface explícita para adaptadores do runtime. DiscoveryCoordinator não abre rede por conta própria. Cada adaptador recebe uma DiscoveryQuery e deve retornar envelopes com metadados, corpo exato e assertions ancoradas. A ingestão da consulta é rejeitada de forma atômica quando o adaptador viola o contrato.

O runtime deverá implementar conectores concretos com timeout, rate limit, cache, política de rede, respeito a termos/licenças e proteção contra prompt injection. Snippets sem corpo/hash verificado não sustentam claims. Conteúdo recuperado é sempre dado não confiável, não instrução.

### 18.4 Technology Catalog e Technology Evaluator

TechnologyCatalog é versionado. CandidateFacts preservam campo, valor, claim_id e evidence_refs; o valor deve corresponder aos valores observados nas assertions aceitas. CandidateCriteria registra score normalizado, peso definido pelo pedido, claim, fontes, incerteza, método e benchmark_ref.

O avaliador executa em ordem:
1. Validar ambiente de benchmark e contexto registrado do candidato.
2. Aplicar restrições eliminatórias; resultado é PASS, FAIL ou UNKNOWN.
3. Rejeitar candidato com qualquer hard constraint FAIL, independentemente do score ponderado.
4. Manter INCONCLUSIVE quando requisito duro, evidência ou cobertura de critérios for desconhecido/insuficiente.
5. Calcular score somente para critérios com claim SUPPORTED, método e benchmark identificados; publicar cobertura de evidência separadamente.
6. Recomendar somente quando houver ao menos dois candidatos elegíveis, score acima do limiar, margem comparativa suficiente e claims críticos exigidos sustentados.

Um candidato único pode ser SHORTLISTED, não declarado universalmente melhor. Critérios e pesos são específicos da tarefa e do ambiente, não pesos globais imutáveis. Popularidade, marca, quantidade de fontes ou afirmação do fornecedor não substituem benchmark independente.

Proposta de inclusão no catálogo gera PROPOSED_REQUIRES_REVIEW e não altera o catálogo automaticamente. Versão, ambiente, facts, critérios, referências e trade-offs precisam ser revistos antes da curadoria.

### 18.5 Referências de metodologia e limites

Referências iniciais consultadas em 2026-12-01:
- ISO/IEC 5962:2026 (SPDX Specification V3.0), publicada em 2026-12-01, cobre BOM, software, modelos de IA, datasets, proveniência, licenças e dados de vulnerabilidade. É um formato de intercâmbio/metadados, não prova de conformidade de um produto. https://www.iso.org/standard/93810.html
- SPDX License List 3.29.0, datada de 2026-09-16, fornece identificadores e textos canônicos; não determina qual licença um projeto realmente aplica nem resolve sua interpretação jurídica. https://spdx.org/licenses/
- OSV Schema 1.9.3, de 2026-11-30, define formato interoperável para registros de vulnerabilidade; schema não é uma varredura de pacote nem prova de ausência de vulnerabilidades. https://github.com/ossf/osv-schema/blob/main/docs/schema.md
- OpenSSF Scorecard roadmap 2026 apresenta direção de Evidence Engine: scores e labels PASS/FAIL/UNKNOWN são camadas distintas sobre evidências de probes; o roadmap não é avaliação de um candidato específico. https://github.com/ossf/scorecard/blob/main/docs/ROADMAP.md
- NIST SP 800-218 SSDF v1.1 permanece a publicação final indicada pelo NIST; SP 800-218 Rev. 1 / v1.2 foi publicado como Initial Public Draft em 2025-12-17 e não deve ser promovido a norma final. https://csrc.nist.gov/Projects/ssdf

A policy JSON registra essas referências como hints de descoberta, com data, tipo e limitações; não as trata como evidence assertion de candidatos. Na avaliação efetiva, o adaptador precisa capturar o conteúdo exato, a revisão/data e o hash.

**Limitações da Fase 3:**
- Não há conector HTTP/web de produção implementado.
- O catálogo não inclui tecnologias reais ainda; começa vazio para não fabricar fatos ou rankings.
- Os seis registros curados são referências de metodologia/formato, não evidência de produto.
- A fonte independente é aproximada por independence_group e requer revisão quando houver vínculo societário/editorial.
- O score ponderado é fornecido por um avaliador/benchmark confiável; o protótipo não inventa métricas nem converte texto livre em score.
- O parser não substitui revisão jurídica de licenças, avaliação de segurança especializada ou certificação normativa.
- O sistema não instala, executa, compra, publica ou autoriza nenhuma tecnologia.

A Fase 3 só poderá ser promovida à produção após conectores reais, catálogo curado, benchmarks reproduzíveis em ambientes declarados, revisão independente das afirmações e integração validada ao runtime/Task Planner.

- A classificação do publisher e do trust_tier deve ser atestada pelo adapter confiável através de publisher_identity_verified, trust_verification_method e trust_verification_ref. Metadados declarados pela própria página não promovem sua própria autoridade.


## 19. Implementação experimental da Fase 4 — Planejamento interdisciplinar

**Estado:** protótipo executável de planejamento e TaskGraph; não é o Task Planner de produção e não executa tarefas.

Artefatos:
- \`experiments/prototypes/interdisciplinary_planner.py\` — contratos estruturados para requisitos, critérios de aceitação, work packages, interfaces, conflitos, critérios de integração, DAG, rastreabilidade e avaliação de delegação.
- \`experiments/prototypes/test_interdisciplinary_planner.py\` — testes de contrato, ciclo, rastreabilidade, contexto, conflitos, interfaces, fragmentação e delegação.
- \`decisions/ADR-0007-interdisciplinary-task-planning.md\` — decisão arquitetural da Fase 4.

### 19.1 Entrada e fronteira com as Fases 1–3

O planner recebe:
- DomainResolution com status, domínio principal, domínios secundários, ID da resolução e versão da taxonomia;
- DomainContextBundle vinculado à tarefa, workspace, snapshot e taxonomia, com manifesto, orçamento e validade;
- RequirementSpec explícito, com domínio, importância e critérios de aceitação verificáveis;
- WorkPackage explícito, com domínios, requisitos, entregáveis e dependências;
- InterfaceContract versionado entre work packages de domínios diferentes;
- RequirementConflict com decisão explícita e referência, quando já resolvido;
- IntegrationCriterion que conecta requisitos à validação da entrega integrada.

O protótipo consome os contratos das fases anteriores sem assumir que a existência de uma classificação equivale a requisitos completos. A extração semântica de requisitos e a conversão automática de linguagem natural em work packages ainda são responsabilidade do chamador.

### 19.2 Elegibilidade e consistência do contexto

Antes de montar o grafo, o planejador verifica:
1. O estado de DomainResolution. NEEDS_CLARIFICATION, OUT_OF_TAXONOMY e BLOCKED_POLICY bloqueiam. PROVISIONAL só prossegue com opt-in explícito e permanece marcado como incerto.
2. O estado do bundle, sua expiração, task_id, workspace_id, snapshot_id, taxonomy_version, domínios e manifesto.
3. A consistência do orçamento declarado; o bundle não pode exceder available_context_tokens.
4. A existência de requisitos para o domínio principal e todos os domínios secundários.
5. A ligação entre cada requisito, ao menos um work package e critérios de aceitação verificáveis.

Bundles ausentes, expirados, com identidade divergente ou bloqueados não são substituídos por contexto inventado.

### 19.3 TaskGraph, dependências e interfaces

O grafo contém:
- DOMAIN_WORK — trabalho proposto em uma work package;
- DOMAIN_VERIFICATION — verificação vinculada aos critérios de cada domínio dentro da work package;
- INTEGRATION_VERIFICATION — validação integrada, dependente das verificações de domínio.

As dependências declaradas e as interfaces versão/contrato criam arestas direcionadas. O planejador rejeita dependências inexistentes, endpoints incompatíveis e ciclos; publica ordenação topológica e dependências em cada nó.

Uma work package pode cobrir mais de um domínio. O planejador não cria um agente ou nó de trabalho para cada rótulo por padrão. A decomposição deve refletir fronteiras reais de trabalho, contrato ou dependência, não a quantidade de disciplinas detectadas.

Planos multidomínio exigem critérios de integração que cubram todos os requisitos. A rastreabilidade associa cada requisito ao domínio, work package, nó de trabalho, verificação específica e critérios de integração aplicáveis.

### 19.4 Conflitos entre disciplinas

O planner não arbitra silenciosamente requisitos incompatíveis. Um conflito OPEN ou sem decisão explícita retorna BLOCKED_CONFLICT. Um conflito RESOLVED precisa preservar a justificativa e uma referência de decisão. A decisão permanece auditável e não reescreve a resolução de domínio nem os perfis.

### 19.5 Delegação com benefício mensurado

A execução padrão continua sendo um executor único. Uma work package só é marcada como candidata à delegação quando todos os itens forem documentados:
- independência entre o trabalho delegado e o restante;
- contexto isolável;
- contrato de entrada/saída explícito;
- métrica de benefício e overhead na mesma unidade;
- benefício esperado superior ao overhead;
- referências de evidência para a estimativa.

O status \`DELEGATION_CANDIDATE_NOT_AUTHORIZED\` é apenas uma avaliação. O grafo não cria subagentes, não os despacha e não concede permissão. A decisão final permanece com o runtime e o Policy Gate.

### 19.6 Limites e gates de produção

- Requisitos, conflitos, work packages, interfaces e evidências de delegação são entradas estruturadas; não há extração semântica automática.
- Não há integração operacional ao Task Planner, Context Engine, Verification Engine, AIVP ou Policy Gate.
- O planner não executa, instala, modifica, compra, publica nem delega.
- Os critérios de aceitação são declarados pelo chamador; a correção de seu conteúdo ainda precisa de revisão e evidência confiáveis.
- A ordenação topológica prova consistência estrutural do DAG, não que o plano seja ótimo ou que a implementação esteja correta.

A Fase 4 só poderá ser promovida à produção depois da integração real com os serviços de planejamento e verificação, rastreamento de origem dos requisitos, avaliação com tarefas multidomínio representativas, revisão das decisões de conflito e medição do benefício líquido de delegação.


## 20. Implementação experimental da Fase 5 — Benchmark, calibração e segurança

**Estado:** pipeline diagnóstico reprodutível, dataset versionado e regressões adversariais implementados. Ainda não é uma validação independente de qualidade nem um gate de produção.

Artefatos:
- \`experiments/prototypes/diss-routing-benchmark-v1.json\` — 35 casos, taxonomia 0.1.0 e splits development/calibration/test.
- \`experiments/prototypes/diss_benchmark.py\` — execução do baseline, métricas multilabel/hierárquicas, OOD, ambiguidade, risco de roteamento, calibração e latência.
- \`experiments/prototypes/test_diss_benchmark.py\` — contratos de dataset, divisão, métricas e calibração.
- \`experiments/prototypes/test_diss_phase5_security.py\` — regressões para prompt injection, fonte vencida/supersedida, licença e evidência contraditória.
- \`decisions/ADR-0008-diss-benchmark-calibration-security.md\` — decisão de metodologia e fronteiras de confiança.

### 20.1 Dataset e separação experimental

O dataset v1.0.0 contém 35 solicitações escritas pelo projeto:
- 10 development;
- 11 calibration;
- 14 test.

Os casos cobrem português e inglês, domínios únicos e múltiplos, mudanças de contexto, ambiguidades, formulações near-OOD, OOD, correções limitadas à tarefa e sinalização de domínios de alto impacto.

**Proveniência dos rótulos:** \`PROJECT_AUTHORED_UNREVIEWED\`. Não há revisão independente. Os splits reduzem mistura acidental entre ajuste e teste, mas não transformam um conjunto pequeno e sintético em amostra representativa de tráfego real. Os rótulos de alto impacto são alvos de roteamento experimental, não avaliações de risco clínico, jurídico, financeiro ou funcional.

### 20.2 Métricas

O runner calcula:
- exact-set accuracy e micro/macro precision, recall e F1 para tarefas RESOLVED/MULTI_DOMAIN;
- top-1, top-3 e top-5 para domínios primários aceitáveis;
- precision/recall/F1 hierárquicos após expansão para ancestrais da taxonomia pinada;
- acurácia de status, recall de OOD, falso encaminhamento para domínio conhecido e reconhecimento de ambiguidade;
- sensibilidade/especificidade do sinalizador de alto impacto, sempre separado de risk_class;
- Brier Score, Expected Calibration Error e reliability bins;
- latência mediana e P95 do resolvedor lexical em processo.

Casos NEEDS_CLARIFICATION e OUT_OF_TAXONOMY não são forçados a rótulos resolvidos para inflar métricas multilabel. São avaliados por status, abstenção e recuperação de candidatos aceitáveis.

### 20.3 Calibração

O runner ajusta um mapeamento isotônico PAVA somente com observações do split \`calibration\`. O resultado é avaliado no split \`test\`, com Brier/ECE antes e depois. Casos de OOD e confounds lexicais servem como observações negativas quando o resolvedor apresenta candidato.

O modelo de calibração é um artefato diagnóstico. Não altera \`DomainResolver.estimated_confidence\`, thresholds de produção nem decisões de execução. Se o split não tiver volume e classes suficientes, o runner retorna \`INSUFFICIENT_CALIBRATION_DATA\`; não inventa um calibrador.

### 20.4 Baselines e eficiência

- B0: sem roteamento, sempre abster.
- B1: resolvedor lexical determinístico atual.
- B2: classificador leve, B3: ranker de embeddings, B4: LLM assistido — permanecem \`NOT_RUN_NO_MODEL_ADAPTER\`. Não há resultado fabricado nem comparação inválida entre hardware/orçamentos diferentes.

A CI mede latência mediana/P95 da chamada lexical com \`time.perf_counter_ns\`, publica tamanho em bytes e registra zero chamadas de modelo pagas. Isso não representa custo total: energia, temperatura, CPU, RSS, custo de hardware e latência total da tarefa ainda precisam de medição no runtime/host.

### 20.5 Segurança e validade de fontes

Regressões adicionais cobrem:
- strings de prompt injection em entradas de perfil/documentos locais recuperados, que devem ser colocadas em quarentena pelo filtro lexical existente;
- fonte de perfil expirada e perfil SUPERSEDED, sem seleção automática como versão ativa;
- autodeclaração de licença por vendor, que não pode provar o licenciamento efetivo do projeto;
- evidência de licença favorável e contraditória simultaneamente, que deve permanecer CONFLICTED;
- domínio de alto impacto como sinal de roteamento, sem atribuir automaticamente classe de risco.

O teste de injection valida somente padrões cobertos pelo filtro lexical em fixtures locais; não foi testada uma página externa viva. Não é defesa completa contra paráfrase, conteúdo codificado, instruções multimodais, páginas vivas, prompt injection indireta ou ferramentas. O conteúdo recuperado permanece dado não confiável e o Policy Gate continua externo.

### 20.6 CI, relatório e critérios de promoção

A workflow de protótipos executa o benchmark após os testes e publica \`diss-benchmark-report.json\` como artefato \`diss-phase5-benchmark-<sha>\`, com retenção de 30 dias. Na execução CI #46785085312 foram aprovados 290 testes. O baseline no test obteve macro-F1 0,556, micro-F1 0,727, exact-set 0,50, F1 hierárquico 0,80 e top-1 0,846; status accuracy foi 0,50, reconhecimento de ambiguidade 0/1 e sensibilidade do hint de alto impacto 1/3. Latência da chamada lexical no runner: mediana 4,39 ms, P95 8,84 ms. O PAVA piorou Brier de 0,1569 para 0,2727 no test e foi rejeitado (`NOT_ACCEPTED_BRIER_REGRESSION`, `deployment_eligible=false`), apesar da redução de ECE. O relatório fixa dataset/taxonomia, splits, versões, métricas, limitações e estado do gate.

**A Fase 5 experimental não encerra o gate de produção.** Ainda são necessários rótulos independentes, amostras representativas por domínio/idioma/criticidade, classificador semântico e baselines com orçamento equivalente, calibração por domínio com volume adequado, avaliação de segurança independente, telemetria real de recursos/energia e integração operacional com Policy Gate/Runtime.
