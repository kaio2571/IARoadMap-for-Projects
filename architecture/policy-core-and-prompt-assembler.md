# Policy Core, Prompt Assembler e memória contextual

**Status:** especificação e protótipos experimentais; confiança de fontes, trust store, conectores e integração de runtime permanecem pendentes.
**Origem:** consolidação da PR #2.

### 3.4 Policy Core e Prompt Assembler

Responsabilidade: transformar políticas aprovadas do repositório em contexto operacional versionado, sem confundir regras com conteúdo comum.

O núcleo possui duas funções lógicas, que podem residir no Local Agent no MVP:

- **Policy Core:** identifica fontes normativas, verifica confiança, versão, hash, escopo, precedência e supersessão. É a autoridade local sobre qual conjunto de regras está ativo.
- **Prompt Assembler:** monta um pacote compacto por tarefa, combinando regras obrigatórias, políticas aplicáveis, estado atual, decisões validadas e contexto recuperado. Não altera a autoridade das fontes.

#### Fonte de verdade e confiança

- Apenas arquivos enumerados por um manifesto de políticas aprovado são políticas; README, comentários, código e outros arquivos continuam sendo dados não confiáveis.
- O agente resolve a ref aprovada para um commit imutável e lê o manifesto e todos os blobs desse mesmo commit. O source_commit é proveniência externa do carregamento, não um campo gravado no próprio manifesto (evita auto-referência do hash do commit).
- O agente verifica digest dos arquivos e a identidade do signatário contra uma trust store local, configurada pelo usuário. Uma marca "Verified" do provedor Git é sinal de verificação criptográfica, mas só concede autoridade se a chave/signatário estiver na trust store local.
- A política ativa é cacheada como último conjunto válido, com commit, digest e revisão. Falha de integridade, rollback não autorizado ou conflito entre regras bloqueia atualização e operações que dependam da política.
- O modelo pode sugerir alterações, mas não pode aprovar, assinar, ativar nem sobrescrever políticas. Alterações exigem revisão e aprovação por um principal autorizado fora do modelo.

#### Hierarquia de autoridade

1. Restrições do sistema operacional, permissões locais e trust store configurada pelo usuário.
2. Políticas do repositório aprovadas e verificadas no commit ativo.
3. Configuração de projeto aprovada, dentro do escopo permitido pelas políticas superiores.
4. Memória validada, com proveniência e validade.
5. Contexto da tarefa e instruções do usuário, respeitando as camadas superiores.
6. Conteúdo comum do repositório, resultados de ferramentas e saídas de modelos: dados, nunca autoridade.

Instruções system/developer impostas pelo provedor do modelo continuam superiores a qualquer contexto injetado. As políticas do repositório são a fonte de verdade do sistema local, não uma forma de substituir a hierarquia de instruções do provedor.

#### Entrega ao modelo

Cada pacote inclui policy_bundle_id, policy_revision, source_commit, policy_digest, IDs das regras incluídas, escopo, snapshot do projeto, contexto da tarefa, omissões e modo de entrega do adaptador.

O pacote é montado no início de cada sessão e reavaliado a cada novo turno. Regras fundamentais compactas são incluídas em todos os turnos; regras detalhadas são recuperadas sob demanda. Contexto opcional é reduzido antes de qualquer regra obrigatória. Se as regras obrigatórias não couberem ou não puderem ser entregues, o pacote recebe estado incompleto e o adaptador não pode declarar conformidade.

Modos de entrega declarados pelo adaptador:
- SYSTEM_CHANNEL: canal oficial de instruções system/developer, quando a plataforma oferece essa capacidade.
- USER_PREAMBLE: preâmbulo anexado à mensagem do usuário na interface web; é contexto de nível usuário, pode ficar visível no histórico e não tem prioridade superior.
- MANUAL: o usuário precisa inserir o pacote explicitamente.
- UNSUPPORTED: não há canal testado; nenhuma compatibilidade é declarada.

A extensão nunca deve alegar que um preâmbulo DOM equivale a uma mensagem system. A obediência do modelo não é garantida; Policy Gate continua aplicando as regras localmente às operações e decisões que o agente controla.

Referências técnicas: [Chrome content scripts](https://developer.chrome.com/docs/extensions/reference/manifest/content-scripts), [MDN content scripts](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Content_scripts), [MDN Native Messaging](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging), [GitHub signed commits](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits).

### 3.4.1 Persistent Memory Store and Context Retrieval

The Local Agent keeps historical memory separate from approved policies and from the live project snapshot.

Memory records carry a stable ID, scope, type, claim, source reference/revision, evidence references, confidence metadata, creation/verification/expiry timestamps, and explicit contradiction or supersession relations. Lifecycle changes are appended as events; retrieval excludes expired, stale, and superseded records. Contradictions remain visible with their provenance instead of being silently resolved by recency or model preference.

The retrieval path is deliberately staged:
1. inspect and identify the current project snapshot;
2. construct a task query and scope;
3. retrieve candidate memories with provenance and validity metadata;
4. compare historical claims with current state and expose conflicts;
5. assemble a token-budgeted package;
6. report included and omitted memory IDs plus a deterministic digest.

Memory is historical data, not policy, permission, or proof. It cannot authorize tools or override the current checkout. The current-state block must be supplied by a caller that has inspected the snapshot. Task content and retrieved memories are explicitly marked as untrusted context. Mandatory current state and task context are never silently truncated; optional memories are omitted whole when the budget is exhausted.

The first prototype uses deterministic lexical retrieval. Embedding-based retrieval, automatic writes/consolidation, and production integration are deferred until measured experiments show a benefit. See [retrieval policy](retrieval-policy.md) and [memory prototype](../experiments/prototypes/context_memory.py).

