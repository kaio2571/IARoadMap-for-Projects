# Norma de manipulação inteligente de código

**Versão:** 1.0  
**Data:** 2026-12-01  
**Status:** norma arquitetural proposta; integração de produção pendente.

## 1. Objetivo

Reduzir alterações desnecessárias, retrabalho e regressões durante tarefas de programação. O modelo pode propor código e patches; o agente local permanece autoridade sobre o estado do repositório, aplicação de mudanças, execução e evidências.

Esta norma complementa os Contratos do Núcleo, a Browser–Repository Bridge, o AIVP, o Execution Ledger e a política de recuperação. Não substitui seus gates de segurança.

## 2. Regras obrigatórias

### CM-001 — Baseline antes da edição
Antes de propor ou aplicar uma alteração, identificar repositório autorizado, branch, HEAD, estado do índice, alterações locais, arquivos não rastreados e snapshot. Criar checkpoint ou worktree isolada de acordo com o risco. Não tratar histórico ou memória como estado atual.

### CM-002 — Inspeção proporcional e comprovada
Localizar e ler os arquivos relacionados, suas interfaces, dependências e testes. Usar busca lexical, AST, grafo, histórico e busca semântica conforme a tarefa. Registrar o estado de inspeção de cada artefato. Snippet, nome de arquivo ou resumo não equivale a leitura integral.

### CM-003 — Mapa de impacto antes do patch
Identificar símbolos públicos, chamadores, consumidores, contratos, migrações, configuração, documentação e testes afetados. A análise deve diferenciar dependência confirmada, hipótese e lacuna. Se o impacto não puder ser determinado com segurança, ampliar a inspeção ou marcar a decisão como inconclusiva.

### CM-004 — Menor alteração sem microfragmentação
Preferir patch semântico e incremental à reescrita integral de arquivos. A unidade deve preservar coerência: função, tipo, módulo, componente ou conjunto de arquivos da mesma mudança. Não dividir artificialmente uma alteração que exige consistência conjunta; não reescrever conteúdo não relacionado para simplificar a geração.

### CM-005 — Proposta estruturada e rastreável
Toda proposta deve vincular alteração a tarefa, requisitos, snapshot, arquivos esperados, efeito pretendido, risco e verificações. O patch deve incluir o hash do conteúdo atual de cada arquivo e o algoritmo utilizado (SHA-256 neste protocolo), ou uma pré-condição versionada equivalente. O digest é calculado sobre os bytes do arquivo; não confundir com o identificador de objeto Git, que usa sua própria representação.

Envelope mínimo:

~~~json
{
  "protocol_version": "1",
  "patch_id": "stable-id",
  "task_id": "task-id",
  "base_snapshot_id": "snapshot-id",
  "requirement_ids": ["REQ-001"],
  "risk_class": "low|medium|high",
  "changes": [
    {
      "path": "relative/path",
      "operation": "create|update|delete",
      "expected_content_hash": "sha256-of-current-file-or-null-for-create",
      "hash_algorithm": "sha256",
      "diff": "unified-diff-or-structured-edit"
    }
  ],
  "verification_plan": ["format", "focused_tests", "regression"]
}
~~~

Para criação, expected_content_hash deve ser null; para atualização ou exclusão, deve conter o digest hexadecimal real do arquivo-base. Esse envelope é contrato conceitual, não schema de produção já implementado. O validador deverá rejeitar campos, operações e caminhos não autorizados.

### CM-006 — Pré-condições de aplicação
Antes de aplicar:
- confirmar o snapshot e a revisão esperados;
- normalizar o caminho relativo e garantir que permaneça dentro da raiz autorizada;
- rejeitar traversal, symlink escape e tipos de arquivo não permitidos;
- conferir o hash esperado e estado de concorrência;
- validar formato, tamanho, codificação e operação permitida;
- verificar autorização e aprovação exigidas pela capacidade.

Snapshot ou hash divergente produz conflito de estado. Não aplicar fuzzy patch silenciosamente nem sobrescrever edição humana concorrente.

### CM-007 — Aplicação transacional e reversível
Aplicar em worktree ou workspace isolado sempre que possível. Preparar arquivos temporários, validar o resultado e substituir arquivos individualmente de forma atômica quando suportado. Para mudanças multi-arquivo, tratar o conjunto como transação lógica: se uma etapa falhar, restaurar checkpoint ou descartar o workspace de tarefa. Não declarar atomicidade multi-arquivo quando o sistema de arquivos não a garante.

Registrar diff antes/depois, hashes, arquivos alterados, erro e resultado. Toda aplicação mutável deve ser idempotente ou protegida contra repetição.

### CM-008 — Preservação do artefato
Preservar, quando aplicável, codificação, BOM, finais de linha, permissões, atributos relevantes e formato. Não converter arquivos binários em texto. Reinspecionar o arquivo salvo no destino final, recalcular hash e comparar com a proposta e o diff.

### CM-009 — Concorrência por arquivo e snapshot
Duas operações que escrevam no mesmo arquivo ou dependam de estado mutável comum devem ser serializadas ou isoladas. Operações independentes podem executar em paralelo somente com entradas versionadas e integração verificável. Conflitos devem gerar novo ciclo de leitura, planejamento e patch, nunca mesclagem presumida.

### CM-010 — Validação proporcional ao risco
O plano deve selecionar verificações em camadas:
1. parsing/sintaxe e formato;
2. lint, tipos e compilação;
3. testes focados no comportamento alterado;
4. regressões dos requisitos preservados;
5. integração/E2E quando o contrato atravessar componentes;
6. segurança e análise estática/dinâmica conforme risco.

Teste não executado deve ser registrado como não executado. Teste aprovado só sustenta os requisitos que realmente cobre.

### CM-011 — Verificador independente
O modelo que propõe ou aplica o patch não pode emitir o próprio veredicto técnico. O verificador deve inspecionar o snapshot final, diffs, recibos, critérios e resultados. O veredicto permitido é PASS, FAIL ou INCONCLUSIVE, conforme AIVP.

### CM-012 — Retry com diagnóstico
Permitir retry somente quando houver hipótese nova, alteração de condição ou falha transitória identificada. Repetir a mesma assinatura de patch/erro no mesmo snapshot sem mudança de estratégia deve acionar diagnóstico e replanejamento.

### CM-013 — Rollback e preservação de trabalho humano
Antes de mutação, registrar checkpoint. Em rollback, restaurar apenas os artefatos geridos pela operação; nunca descartar silenciosamente alterações preexistentes do usuário. O relatório deve distinguir reversão completa, parcial e indisponível.

### CM-014 — Entrega orientada a evidências
A entrega deve declarar arquivos criados, modificados e removidos; resumo semântico do diff; requisitos atendidos e evidências; comandos e testes executados; testes não executados e limitações; riscos remanescentes; snapshot/revisão final.

Não despejar arquivos inteiros na conversa quando diff, resumo e referências forem suficientes.

## 3. Integração com interfaces de navegador

A extensão é um adaptador, nunca a autoridade de escrita. A página e o conteúdo gerado pelo modelo são superfícies não confiáveis.

- C0/C1 permanecem operações de descoberta e leitura no MVP da Bridge.
- Proposta e preview de patch exigem contrato C3.
- Aplicação exige C4, autorização e aprovação por operação conforme política.
- Execução de comandos predefinidos e isolados exige C5 e gates de sandbox.
- Shell genérico, deploy e operações destrutivas não são habilitados por convenção textual.
- Texto semelhante a uma chamada de ferramenta só pode ser interpretado por parser estrito de adaptador explicitamente testado; não é tool calling nativo nem autorização.
- Se o adaptador não reconhecer com confiança o estado da conversa ou o formato de solicitação, falhar fechado e não injetar conteúdo.
- Resultado de ferramenta deve retornar com request_id, snapshot_id, proveniência e status; a extensão não pode fabricar recibos.

A integração pela API oficial pode usar ferramentas estruturadas oferecidas pelo provedor, mas o Policy Gate local continua obrigatório.

## 4. Critérios de conformidade

- Nenhuma mutação sem snapshot e pré-condições válidas.
- Nenhum arquivo fora da raiz autorizada.
- Nenhuma sobrescrita silenciosa de mudança concorrente.
- Toda mudança possui patch/diff e checkpoint.
- Reinspeção do conteúdo final e hashes atualizados.
- Verificações rastreáveis e proporcionais ao risco.
- Preservação das funcionalidades aceitas e rollback testável.
- Resultado independente PASS/FAIL/INCONCLUSIVE.
- Compatibilidade anunciada por plataforma e versão realmente testadas.

## 5. Dependências canônicas

- Contratos do Núcleo: core-contracts.md
- Browser–Repository Bridge: browser-repository-bridge.md
- AIVP: artifact-intelligence-verification-protocol.md
- Norma de execução e comunicação: autonomous-execution-and-communication-standard.md
- Roadmap de geração eficiente: ../roadmap/generation-efficiency.md
