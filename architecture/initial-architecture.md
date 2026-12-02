# Arquitetura inicial — versão 0.1

## Decisão central

Construir um runtime de engenharia de software orientado a estado, evidência e controle determinístico. O modelo é um componente de raciocínio; não deve ser a única autoridade sobre memória, execução, permissões ou conclusão.

## Subsistemas

### 1. Project Model
Representação canônica do projeto:
- manifesto e stack;
- módulos, símbolos e dependências;
- requisitos e critérios de aceitação;
- interfaces públicas;
- testes e contratos;
- restrições e políticas.

Fontes: filesystem, AST, build system, package manifests, Git e documentação. Cada dado mantém proveniência e timestamp.

### 2. Context Engine
Monta o contexto por tarefa:
- objetivo e requisitos ativos;
- arquivos e símbolos relevantes;
- dependências;
- decisões arquiteturais aplicáveis;
- evidências e falhas relacionadas;
- restrições operacionais.

Estratégia híbrida:
1. busca lexical;
2. busca por símbolos/AST;
3. grafo de dependências;
4. busca semântica sob demanda;
5. reranking por relevância, atualidade e confiabilidade.

Não carregar o projeto inteiro por padrão.

### 3. Memory System
Separar quatro classes:

**Durable knowledge:** arquitetura, convenções, glossário e fatos estáveis.  
**Working state:** tarefa atual, estado, hipóteses, pendências e próximo passo.  
**Episodic memory:** tentativas, comandos, falhas e resultados observados.  
**Authority records:** permissões, aprovações e políticas de ações de risco.

Cada registro deve conter:
- id;
- tipo;
- conteúdo;
- origem/proveniência;
- criado_em e verificado_em;
- estado (active, stale, retired);
- confiança;
- escopo;
- links para artefatos/evidências;
- condição de expiração quando aplicável.

Memória não concede autorização. Registros de aprovação devem ser imutáveis ou controlados por uma autoridade separada.

### 4. Task Planner
Converter objetivo em grafo de tarefas:
- pré-condições;
- entradas;
- saídas;
- arquivos afetados;
- critérios de aceitação;
- riscos;
- dependências;
- orçamento;
- plano alternativo.

Cada tarefa deve ser pequena o suficiente para verificar, mas não fragmentada artificialmente.

### 5. Execution Runtime
- ferramentas tipadas;
- workspace isolado;
- permissões mínimas;
- timeout;
- limites de CPU/RAM/processos;
- logs estruturados;
- checkpoints;
- operações reversíveis;
- diff obrigatório antes de integrar.

Separar exploração, edição, execução de testes e integração.

### 6. Verification Engine
Verificação independente do executor:
- formatter e linter;
- compilação;
- testes unitários;
- testes de integração;
- testes E2E;
- análise estática e segurança;
- testes de regressão;
- verificação dos critérios de aceitação.

O resultado deve apontar comando, versão, exit code, duração, artefatos e escopo coberto.

### 7. Convergence Controller
Máquina de estados sugerida:

INTAKE → DISCOVERY → SPECIFICATION → PLANNING → EXECUTION → VERIFICATION

VERIFICATION:
- aprovado → ACCEPTED;
- falha nova → DIAGNOSIS;
- falha repetida → STRATEGY_CHANGE;
- progresso insuficiente → REPLAN;
- limite técnico esgotado → CHECKPOINTED_BLOCKED.

DIAGNOSIS → STRATEGY_CHANGE → EXECUTION.

Nenhuma transição para ACCEPTED ocorre sem evidência.

### 8. Output Integrity
Antes de apresentar resultado:
- comparar entregáveis solicitados com entregáveis produzidos;
- conferir critérios de aceitação;
- consolidar alterações e resultados;
- distinguir concluído, parcial, bloqueado e não verificado;
- listar limitações e riscos;
- evitar dividir uma única entrega lógica em respostas incompletas.

## Prevenção de loops

Não usar apenas contagem de chamadas. Combinar:
- assinatura normalizada da ação (ferramenta + argumentos + alvo);
- hash da saída/erro;
- diff do workspace;
- mudança no estado da tarefa;
- evidência nova;
- orçamento de tentativas por classe de falha.

Política inicial experimental:
1. Permitir uma repetição quando houver motivo plausível transitório.
2. Se a mesma assinatura de falha reaparecer sem alteração de condições, exigir diagnóstico e mudança de estratégia.
3. Se a estratégia alternativa repetir a mesma falha, interromper aquele ramo, preservar checkpoint e avaliar outro caminho.
4. Se não existir caminho seguro ou orçamento, marcar bloqueio técnico com evidência — nunca fingir conclusão.

Os limiares serão calibrados por experimento; não são constantes universais.

## Controle de redundância

Não apagar texto apenas porque é parecido. Classificar:
- duplicata exata;
- equivalência semântica;
- contradição;
- versão obsoleta;
- informação complementar.

Preservar a fonte canônica e links para registros substituídos. Em código, usar símbolos/AST e análise de comportamento; similaridade textual não basta para remover implementação.

## Multiagentes

Não iniciar por arquitetura multiagente obrigatória. Primeiro validar um executor único com ferramentas e verificação independentes. Delegação será adicionada quando:
- tarefas forem independentes;
- contexto puder ser isolado;
- contrato de entrada/saída for claro;
- integração puder ser verificada;
- custo de coordenação for inferior ao benefício.

Papéis possíveis: planner, explorer, implementer, tester, reviewer. O reviewer não deve depender apenas do resumo do implementer; deve inspecionar diff e evidências.

## Segurança

- sandbox/worktree por tarefa;
- least privilege;
- secrets fora do contexto e dos logs;
- aprovação explícita para deploy, pagamentos, exclusão irreversível, acesso a dados sensíveis e mudanças de infraestrutura;
- rollback/checkpoint;
- validação de comandos e caminhos;
- proteção contra prompt injection em conteúdo recuperado.

## Critério de conclusão

Uma tarefa só está concluída quando:
1. todos os critérios obrigatórios foram verificados;
2. os testes relevantes passaram;
3. regressões relevantes foram avaliadas;
4. diff e arquivos estão coerentes com o escopo;
5. evidências são recuperáveis;
6. limitações restantes estão declaradas.

"Perfeito" não é critério operacional. Conformidade mensurável e risco residual documentado são.


## Atualização após pesquisas de recuperação e memória (2026-11-28)

A arquitetura de recuperação deve ser híbrida e avaliada por tarefa. Agent Retrieval Bench reporta que lexical, RepoMap e embeddings vencem em métricas diferentes; portanto, não declarar embeddings ou AST como solução universal. O sistema deve suportar ranking híbrido, orçamento explícito e abstenção quando a evidência não sustentar recuperação.

A memória evolutiva pode estudar o padrão ACE (Generator → Reflector → Curator), mas atualizações precisam ser incrementais, rastreáveis e sujeitas a testes. Não reescrever a base inteira a cada sessão. Cada aprendizado candidato deve guardar trajetória/evidência de origem, escopo, confiança e possibilidade de reversão.

MemoryAgentBench e STALE indicam que a avaliação precisa incluir atualização de fatos, detecção de memória obsoleta, conflitos implícitos e esquecimento seletivo. Recuperar um fato antigo corretamente não significa que ele ainda seja válido.


## 9. Camada de eficiência de geração e manipulação

A arquitetura incorpora três documentos complementares:
- [Norma de eficiência de geração](generation-efficiency-standard.md): orçamento de contexto, seleção de modelo, cache com validade, DAG, streaming, cancelamento, observabilidade e fronteira entre controle local e capacidade do provedor.
- [Norma de manipulação inteligente de código](intelligent-code-manipulation.md): inspeção, mapa de impacto, patches condicionados ao snapshot, aplicação reversível, concorrência por arquivo e verificação independente.
- [Arquitetura do runtime de inferência](inference-runtime.md): Capability Report, adaptadores por modo operacional, roteamento e scheduler local.

A camada opera entre Task Planner, Context Engine, Execution Runtime e Verification Engine. Ela não substitui esses subsistemas e não recebe autoridade própria para executar ações.

**Regra de composição:** primeiro satisfazer requisitos e política; depois escolher a estratégia de menor custo/latência comprovadamente adequada. Não otimizar somente tokens/s. Para interfaces web externas, a camada controla a preparação e a orquestração permitidas, não os mecanismos internos do serviço remoto.

**Estado:** documentação arquitetural proposta; código de runtime, adaptadores, scheduler e integração de produção pendentes.


## 10. Domain Intelligence & Specialization System (DISS)

O DISS é a camada transversal que identifica o domínio de conhecimento antes da recuperação especializada e do planejamento. Ele separa intenção, domínio principal, subdomínios, disciplinas secundárias, objeto de trabalho, ambiente, profundidade e risco.

Responsabilidades:
- resolver domínio por classificação hierárquica e multilabel;
- manter candidatos, evidências, alternativas e incerteza;
- reconhecer ambiguidade material e domínios fora do catálogo;
- carregar Domain Profiles versionados;
- montar Domain Context Bundles com fontes, métodos, padrões, riscos e critérios;
- identificar lacunas que exigem pesquisa;
- comparar tecnologias por restrições, qualidade, compatibilidade, segurança, licença, manutenção, custo e evidência;
- organizar tarefas interdisciplinares sem perder requisitos de domínios secundários.

**Posicionamento arquitetural:** REQUEST → Task Intent Classification → DISS Domain Resolution → Risk/Scope Profile → Domain Context Builder → Retrieval/Research → Task Planner → Execution Runtime → Independent Verification.

O DISS informa o Context Engine e o Task Planner, mas não substitui a Retrieval Policy, o Generation Router, o Policy Gate ou o AIVP. A classificação nunca concede autorização. O padrão inicial é um executor com contexto especializado; subagentes só são usados quando independência e ganho forem demonstrados.

Especificação: [Domain Intelligence & Specialization System](domain-intelligence-and-specialization.md).  
Implementação: [Roadmap DISS](../roadmap/domain-intelligence.md).  
Avaliação: [Benchmark Domain Routing & Specialization](../experiments/domain-routing-benchmark.md).

**Estado:** especificação e protocolo de avaliação propostos; runtime, taxonomy registry, classificador calibrado, perfis e integração de produção pendentes.
