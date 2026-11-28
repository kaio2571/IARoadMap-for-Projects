# ADR-0001 — Direção inicial de pesquisa

- Status: Aceita como direção de pesquisa, sujeita a revisão experimental.
- Data: 2026-11-28.

## Contexto

Agentes de programação falham não apenas por limitações do modelo, mas também por contexto irrelevante, estado perdido, execução sem limites, verificação fraca e dificuldade de preservar funcionalidades ao continuar sobre alterações anteriores.

Pesquisas recentes de long-horizon software engineering mostram que manter histórico de conversa não basta para preservar desempenho quando o sistema precisa continuar seu próprio trabalho. Estudos de harness engineering descrevem o runtime como uma camada arquitetural com execução, ferramentas, contexto e controles.

## Decisão

Pesquisar e especificar um runtime modular, orientado a estado e evidência, com:
- contexto seletivo e estruturado;
- memória com proveniência e validade;
- grafo de tarefas e dependências;
- execução isolada e reversível;
- guardrails determinísticos;
- detecção de loops baseada em ausência de progresso;
- verificação independente;
- preservação de funcionalidades e testes de regressão;
- consolidação de entregas.

## Alternativas rejeitadas por enquanto

### Prompt único gigante
Rejeitado como mecanismo central: instruções em texto não são enforcement e degradam com contexto excessivo.

### RAG vetorial universal
Rejeitado como solução única: código exige busca lexical, símbolos, AST e dependências; embeddings podem complementar, não substituir.

### Multiagentes desde o início
Adiado: coordenação, conflitos, custo e verificação podem superar os benefícios antes de existir um contrato estável de tarefas.

### Memória conversacional integral
Rejeitada como memória principal: histórico bruto acumula ruído, falhas e fatos obsoletos.

### Repetição ilimitada até funcionar
Rejeitada: deve existir diagnóstico, mudança de estratégia, orçamento e checkpoint.

## Consequências

- A primeira implementação será precedida por benchmarks e contratos.
- Cada mecanismo precisa de teste próprio e avaliação por ablação.
- Repositórios de terceiros serão referências, não dependências automáticas.
- Licenças e segurança serão auditadas antes de copiar código.

## Evidências iniciais

- Long-Horizon SWE survey: https://longhorizonswe.github.io/
- Harness Engineering: https://arxiv.org/abs/2609.00006
- CompactionBench/APEC: https://www.microsoft.com/en-us/research/wp-content/uploads/2026/10/CompactionBench_preprint.pdf
- Reddit: https://www.reddit.com/r/ClaudeAI/comments/1xbq7zc/how_do_you_maintain_project_context_across_claude/
- Reddit: https://www.reddit.com/r/ClaudeAI/comments/1u9wuaq/claude_code_is_a_contextengineering_harness_and/

## Próximas decisões necessárias

1. Linguagem principal e requisitos de portabilidade do runtime.
2. Persistência inicial (SQLite/event log + artefatos no filesystem é hipótese).
3. Estratégia de sandbox e suporte multiplataforma.
4. Benchmark mínimo e tarefas de referência.
5. Licença do próprio projeto.
