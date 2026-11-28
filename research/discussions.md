# Discussões comunitárias e evidências qualitativas

Data: 2026-11-28.

> Reddit é fonte de experiência prática e hipóteses. Não é benchmark controlado. Relatos individuais, votos e consenso aparente não provam causalidade.

## 1. Contexto entre sessões e estado de trabalho

Discussão: https://www.reddit.com/r/ClaudeAI/comments/1xbq7zc/how_do_you_maintain_project_context_across_claude/

Pontos relatados:
- Separar instruções estáveis, arquitetura e tarefas abertas.
- Manter um arquivo de estado de tarefas em andamento com critérios de conclusão.
- Fazer handoff explícito para a próxima sessão.
- Utilizar hooks para impor regras críticas, em vez de depender apenas de arquivos de instrução.
- Limitar comandos encadeados e execuções longas sem observabilidade.

Interpretação:
- Um arquivo de instruções não deve ser a única fonte de estado.
- Separar conhecimento durável, estado transitório e autorizações.
- Uma regra crítica precisa ser aplicada por uma camada determinística.
- O sistema deve persistir checkpoints legíveis e estruturados.

## 2. Context rot e seleção de informação

Discussão: https://www.reddit.com/r/ClaudeAI/comments/1u9wuaq/claude_code_is_a_contextengineering_harness_and/

Padrões relatados:
- Persistir fatos estáveis fora da janela de contexto.
- Selecionar arquivos e símbolos relevantes em vez de despejar o repositório inteiro.
- Compactar seletivamente.
- Isolar exploração em contextos/subagentes separados.
- Monitorar o consumo de contexto.

Interpretação:
- Mais contexto não significa necessariamente melhor desempenho.
- A arquitetura precisa medir relevância e custo de recuperação.
- A compactação deve preservar requisitos ativos, decisões, estado e evidências; não apenas produzir uma narrativa resumida.

## 3. Sessões longas, Git e isolamento

Discussão: https://www.reddit.com/r/ClaudeCode/comments/1vmey7d/my_claude_code_workflow_after_months_of_daily_use/

O autor relata uso de Git, worktrees, versionamento, tarefas separadas por sessão e uma conversa coordenadora para delegar trabalho.

Interpretação:
- Git/worktrees são úteis para reversibilidade e isolamento.
- Um coordenador pode reduzir a poluição do contexto principal, mas exige contratos de tarefa e verificação dos resultados delegados.
- A afirmação sobre um limite ideal de tamanho de contexto é anedótica e não deve virar constante universal.

## 4. Relatos de memória e compactação

Discussão: https://www.reddit.com/r/ClaudeAI/comments/1xj9xik/i_asked_claude_code_a_simple_question_and_it_gave/

O autor relata uma base global de conhecimento, uma base por projeto e handoffs de sessão, em vez de depender apenas do histórico conversacional.

Interpretação:
- Memória global e memória de projeto precisam ter escopos separados.
- O handoff deve registrar estado verificável e próxima ação.
- Desligar compactação automática não é uma solução geral; a política deve ser avaliada por modelo, contexto e tarefa.

## 5. Conclusões consolidadas

1. Instruções em texto ajudam a orientar, mas não garantem obediência.
2. Regras críticas devem ser aplicadas em hooks, políticas e verificadores.
3. Contexto deve ser curado por relevância e não por volume.
4. Memória durável, estado da tarefa e autorização são categorias diferentes.
5. Tarefas precisam de critérios objetivos de conclusão.
6. Worktrees e checkpoints tornam experimentos reversíveis.
7. Delegação só ajuda quando o agente principal recebe resultados concisos, rastreáveis e verificáveis.
8. Limites de iteração são proteção contra runaway, não substitutos para raciocínio ou replanejamento.

## Cuidado metodológico

Não transformar opiniões do Reddit em fatos universais. Cada padrão deve virar hipótese e ser testado com ablação: baseline sem o mecanismo versus baseline com o mecanismo, mantendo modelo, tarefa e orçamento constantes.
