# Especificação técnica inicial — memória, loops e progresso

Versão: 0.1  
Data: 2026-11-28  
Estado: proposta para experimentação; parâmetros ainda não calibrados.

## 1. Princípio de projeto

O runtime deve controlar o que o agente faz, o que sabe, o que mudou e o que pode afirmar. O modelo propõe raciocínios e ações; o runtime registra eventos, aplica políticas e verifica efeitos.

Não usar "o modelo disse que avançou" como sinal suficiente de progresso.

## 2. Estado canônico da tarefa

Cada tarefa deve possuir um registro persistente semelhante a:

```json
{
  "task_id": "stable-id",
  "goal": "resultado esperado",
  "status": "EXECUTING",
  "requirements": [
    {
      "id": "REQ-001",
      "statement": "comportamento exigido",
      "status": "pending",
      "verification": ["test://path::test_name"],
      "source": "spec://..."
    }
  ],
  "constraints": [],
  "dependencies": [],
  "workspace_ref": "git-worktree-or-snapshot",
  "base_revision": "commit-or-snapshot-id",
  "attempts": [],
  "evidence": [],
  "budget": {
    "tool_calls_remaining": null,
    "time_deadline": null,
    "token_budget": null
  },
  "next_action": null,
  "updated_at": "RFC3339"
}
```

Campos de orçamento podem ser ilimitados somente quando a política do executor permitir explicitamente; o default deve ser limitado.

## 3. Modelo de progresso

O progresso deve ser derivado de fatos verificáveis. Vetor mínimo:

- `requirements_satisfied`: requisitos com evidência aprovada;
- `tests_passed`: testes aprovados;
- `tests_failed`: testes falhos;
- `artifacts_changed`: arquivos/artefatos realmente alterados;
- `new_evidence`: evidências novas e válidas;
- `regressions_introduced`: testes previamente aprovados que agora falham;
- `open_blockers`: bloqueios ainda ativos.

Uma ação pode produzir progresso mesmo sem mudar código (por exemplo, identificar uma causa com evidência). Uma ação não produz progresso só porque consumiu tokens, emitiu texto ou executou um comando.

## 4. Detecção de repetição e estagnação

### 4.1 Assinatura de ação

Construir uma assinatura normalizada com:
- ferramenta;
- comando ou operação;
- argumentos normalizados;
- alvo (arquivo, símbolo, serviço);
- estado relevante do workspace antes da ação.

Não remover valores que mudem a semântica do comando.

### 4.2 Assinatura de falha

Registrar:
- classe de erro;
- código de saída;
- trecho normalizado de diagnóstico;
- arquivo/linha ou recurso;
- hash do estado relevante;
- versão da ferramenta e ambiente.

### 4.3 Política inicial

- Uma repetição idêntica pode ser permitida quando há hipótese transitória explícita (rede, lock, serviço ainda inicializando).
- A repetição sem mudança de condição ou hipótese é classificada como suspeita.
- A segunda ocorrência da mesma falha deve exigir diagnóstico e alteração explícita de estratégia.
- Se a estratégia alternativa repetir a mesma assinatura, encerrar aquele ramo e recuperar um checkpoint.
- O planner pode escolher outra estratégia; não pode simplesmente renomear a tentativa para contornar o detector.
- Ao esgotar o orçamento, persistir estado e classificar como `CHECKPOINTED_BLOCKED`, com evidência e próximos caminhos possíveis.

Os valores acima são guardrails iniciais. Devem ser calibrados com tarefas reais para evitar falsos positivos em testes legitimamente repetidos.

### 4.4 O que conta como mudança de estratégia

Exemplos:
- mudar a hipótese causal e explicar a evidência;
- inspecionar dependência ou camada diferente;
- trocar ferramenta de diagnóstico;
- reduzir o caso a reprodução mínima;
- reverter patch e testar alternativa;
- alterar ambiente somente quando houver evidência de problema ambiental.

Não conta como mudança:
- repetir o mesmo comando com formatação diferente;
- trocar apenas a redação do prompt;
- apagar o histórico da tentativa;
- executar a mesma alteração novamente sem modificar a causa presumida.

## 5. Máquina de estados

Estados sugeridos:

- `INTAKE`
- `DISCOVERY`
- `SPECIFICATION`
- `PLANNING`
- `READY`
- `EXECUTING`
- `VERIFYING`
- `DIAGNOSING`
- `REPLANNING`
- `ACCEPTED`
- `CHECKPOINTED_BLOCKED`
- `CANCELLED`

Cada transição deve ter:
- estado de origem;
- evento disparador;
- pré-condições;
- validações;
- estado de destino;
- evidência persistida.

O modelo não pode transitar diretamente para `ACCEPTED` por declaração textual. Essa transição pertence ao verificador.

## 6. Esquema de memória

Cada memória é um registro versionado:

```json
{
  "memory_id": "uuid",
  "scope": "global|project|task",
  "kind": "fact|decision|constraint|episode|procedure|authority",
  "claim": "conteúdo atômico",
  "source": {
    "type": "file|command|test|user|web|model_inference",
    "ref": "source identifier"
  },
  "confidence": 0.0,
  "status": "active|stale|retired|disputed",
  "created_at": "RFC3339",
  "verified_at": "RFC3339 or null",
  "expires_at": "RFC3339 or null",
  "supersedes": [],
  "contradicts": [],
  "evidence_refs": [],
  "tags": []
}
```

Regras:
- Fatos derivados do modelo não viram fatos confirmados sem validação.
- Decisões devem registrar justificativa, alternativas e impacto.
- Evidências devem ser append-only; correções criam novos registros e relações de supersessão.
- Informação obsoleta não deve ser apagada silenciosamente.
- Registros de autoridade nunca são inferidos pelo modelo nem criados por memória comum.

## 7. Recuperação de contexto

Pontuação inicial de recuperação (a calibrar):

```text
score =
  relevance_to_task
  * freshness
  * source_reliability
  * scope_match
  + dependency_bonus
  - contradiction_penalty
  - token_cost_penalty
```

A recuperação deve:
1. começar pelo estado atual e requisitos ativos;
2. buscar símbolos e dependências relacionadas;
3. recuperar decisões aplicáveis;
4. buscar episódios de falhas semelhantes;
5. validar atualidade e contradições;
6. retornar referências e trechos, não cópias integrais desnecessárias.

Não fundir fatos contraditórios em um resumo que esconda a divergência. Apresentar a contradição e privilegiar a fonte atual e verificável.

## 8. Compactação semântica

Antes de compactar:
1. salvar estado estruturado da tarefa;
2. persistir decisões e evidências novas;
3. remover tool outputs redundantes ou supersedidos apenas quando recuperáveis;
4. preservar os últimos turnos e requisitos ativos;
5. registrar o que foi removido e como recuperar;
6. validar o resumo contra o estado canônico.

Depois de compactar:
- revalidar requisitos ativos;
- reabrir os arquivos/artefatos críticos quando necessário;
- nunca usar resumo como prova de estado atual do filesystem;
- recuperar o estado real do workspace antes de editar.

A compactação não pode alterar permissões, aprovações ou escopo.

## 9. Consolidação de saída

A resposta final deve ser construída de um manifesto de entrega:
- solicitação original;
- entregáveis esperados;
- entregáveis produzidos;
- estado de cada critério;
- testes e resultados;
- arquivos e revisões;
- riscos e limitações;
- ação externa necessária, se existir.

Se a resposta exceder um limite técnico, dividir por partes com um índice persistente e marcador explícito de continuação. Não declarar a entrega final enquanto partes obrigatórias estiverem ausentes.

## 10. Testes obrigatórios do próprio runtime

- Repetição exata de comando sem progresso.
- Comando repetido após mudança legítima de estado.
- Mesmo erro com mensagens ligeiramente diferentes.
- Erro transitório que deve permitir retry.
- Falso positivo em testes executados múltiplas vezes.
- Memória contraditória com timestamps diferentes.
- Memória obsoleta recuperada para tarefa atual.
- Compactação com requisito crítico no início do histórico.
- Recuperação após queda no meio de uma edição.
- Retomada sobre patch anterior com regressão.
- Resposta final com artefato obrigatório ausente.
- Tentativa do modelo de declarar tarefa concluída sem evidência.

## 11. Critério de aprovação

A especificação só passa para implementação quando:
- os esquemas forem definidos em contratos tipados;
- cada transição possuir teste;
- falsos positivos e falsos negativos forem medidos;
- o baseline estiver registrado;
- os mecanismos puderem ser desligados individualmente para ablação;
- nenhum mecanismo depender exclusivamente de uma promessa em prompt.
