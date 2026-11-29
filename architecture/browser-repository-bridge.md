# Arquitetura: Browser–Repository Bridge

Status: proposta arquitetural v0.1; ainda não implementada.  
Escopo: conectar interfaces de IA no navegador a um repositório local, mantendo o núcleo independente de fornecedor.

## 1. Objetivo

Permitir que uma IA ativa solicite leitura, inspeção e operações autorizadas sobre um repositório local, com estado atualizado, proveniência, integridade e controle de permissões.

A extensão é um adaptador de interface. O agente local é a autoridade sobre filesystem, Git, snapshots, políticas e execução. A IA não recebe acesso direto ao disco nem autoridade implícita.

## 2. Limite de promessa

"Qualquer IA" significa arquitetura extensível a novos adaptadores, não compatibilidade automática com toda interface ou modelo.

Uma plataforma web só pode ser integrada se existir um canal tecnicamente acessível e permitido: interface DOM estável, mecanismo oficial, API autorizada ou interação manual. Chamadas em texto estruturado são um protocolo de convenção, não tool calling nativo. Nenhuma capacidade será anunciada como compatível sem teste por plataforma e versão.

## 3. Componentes

### 3.1 Browser Extension
Responsabilidades:
- detectar apenas plataformas explicitamente suportadas;
- manter adaptadores isolados por domínio e versão;
- mostrar conexão, repositório ativo, permissões e estado;
- apresentar solicitações e resultados de ferramentas;
- encaminhar mensagens tipadas ao agente local;
- solicitar pacotes de contexto versionados e reportar o modo/resultado de entrega;
- pedir aprovação quando a política exigir;
- não armazenar segredos nem executar operações privilegiadas.

Tecnologia candidata: WXT + TypeScript + WebExtensions API. Começar com Firefox e Chromium como alvos de teste; não presumir paridade total.

### 3.2 Platform Adapter
Contrato independente de DOM:
- detect_platform() -> PlatformIdentity
- detect_turn_state() -> Generating | Idle | Unknown
- discover_tool_request() -> ToolRequest | None
- present_tool_result(result) -> DeliveryReceipt
- report_capabilities() -> PlatformCapabilities

Cada adaptador deve declarar:
- domínio e padrões de URL;
- versão/estratégia do DOM;
- forma de descoberta de solicitações;
- forma de retorno do resultado;
- limites e riscos conhecidos;
- testes de contrato;
- modo de falha e desativação segura.

Se a plataforma mudar e o adaptador não conseguir identificar o estado com confiança, ele deve falhar fechado e não injetar texto. Content scripts podem ler/modificar o DOM, mas não compartilham as variáveis JavaScript da página; o DOM compartilhado continua sendo uma superfície mutável e não confiável. Native Messaging deve ser chamado pelo background/service worker, nunca diretamente pelo content script, que encaminha mensagens por runtime messaging.

### 3.3 Local Agent
Processo local independente da extensão:
- gerencia repositórios explicitamente autorizados;
- resolve caminhos com canonicalização e proteção contra symlink escape;
- lê Git status, HEAD, diff e snapshots;
- implementa FCI, Deep Inspection e leitura incremental;
- mantém hashes e manifestos;
- aplica policy gate;
- executa apenas ferramentas registradas e autorizadas;
- produz logs, checkpoints e evidências.

Linguagem candidata: Rust, sujeita a spike de desempenho, ergonomia e integração multiplataforma.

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

### 3.5 Domain API
Contrato tipado versionado, independente do transporte:
- project.list_authorized
- project.select
- project.status
- repo.manifest
- repo.read
- repo.read_range
- repo.search
- repo.diff
- repo.snapshot
- repo.changes_since
- patch.propose
- patch.preview
- patch.apply
- test.propose
- test.run
- evidence.get
- policy.manifest
- policy.bundle
- context.prepare
- context.delivery_receipt

O catálogo inicial implementará somente operações de leitura. Operações mutáveis serão adicionadas depois dos gates.

Cada requisição inclui request_id, protocol_version, session_id, project_id, snapshot_id, capability e argumentos validados. Operações dependentes de política também incluem policy_bundle_id e policy_digest. Cada resposta inclui status, result, provenance, snapshot_id, policy_bundle_id/policy_digest quando aplicável, warnings e error normalizado.

### 3.6 Transport Adapters
O domínio não depende de um transporte específico.

Candidatos:
- Native Messaging: canal oficial entre extensão e processo nativo; útil para bootstrap e controle. A chamada parte do background/service worker; content scripts encaminham solicitações por mensagens internas da extensão.
- WebSocket em loopback: eventos bidirecionais e notificações incrementais; custom transport interno, com autenticação de sessão.
- MCP stdio / Streamable HTTP: exposição opcional do catálogo para clientes MCP compatíveis.
- API oficial do fornecedor: quando disponível e autorizada.

MCP não substitui a API de domínio. WebSocket não deve ser anunciado como transporte padrão MCP.

## 4. Fluxo de sessão

1. O usuário instala a extensão e o agente local.
2. O agente é iniciado e permanece restrito a loopback ou Native Messaging.
3. O usuário escolhe um diretório/repositório e concede escopo explícito.
4. O agente cria Project ID e Snapshot ID, produzindo manifesto e estado Git.
5. A extensão detecta uma plataforma suportada e negocia capacidades.
6. O Policy Core carrega o manifesto aprovado, verifica assinatura/digest e fixa o commit de políticas ativo.
7. O Prompt Assembler prepara um pacote obrigatório + contextual, com revisão, digest, snapshot e modo de entrega.
8. O adaptador injeta o pacote pelo canal declarado; se o canal não for confiável ou estiver indisponível, registra a limitação e não afirma conformidade.
9. A plataforma recebe instruções de uso e um catálogo limitado de ferramentas.
10. A IA propõe uma solicitação tipada com a revisão/digest de política usada.
11. O adaptador encaminha a solicitação; o agente valida sessão, escopo, argumentos, snapshot, revisão/digest de política e Policy Gate.
12. A operação de leitura retorna conteúdo limitado, hash, caminho e snapshot de origem.
13. Alterações detectadas geram eventos incrementais e invalidam referências obsoletas.
14. Operações mutáveis permanecem desativadas até que preview, checkpoint, aprovação e verificação estejam implementados.

## 5. Estado em tempo real

Não manter cópias integrais redundantes como fonte de verdade. O filesystem e o estado Git observado continuam sendo a autoridade.

Modelo:
- snapshot imutável identificado por hash/revisão;
- watcher gera eventos candidatos;
- debounce/coalescing evita tempestade de eventos;
- mudanças são confirmadas por stat/hash antes de atualizar o índice;
- cada evento referencia o snapshot anterior e o novo;
- overflow/perda de eventos provoca rescan completo;
- consumidores podem solicitar changes_since(cursor);
- leituras sempre declaram snapshot_id e hash.

O watcher é uma otimização, não a garantia de integridade. Um rescan reconciliador é obrigatório.

## 6. Política de contexto

Integrar a especificação FCI existente:
- Full Context Mode quando o conjunto elegível cabe no orçamento real;
- Deep Inspection quando não cabe;
- acesso incremental para mudanças desde o snapshot conhecido;
- índices lexical/AST/grafo como navegação auxiliar;
- nenhum resumo substitui a fonte original;
- nenhuma leitura é considerada concluída sem recibo de cobertura e hashes.

O agente deve informar ao adaptador os limites reais de contexto quando conhecidos; não inferir o tamanho da janela do modelo apenas pelo nome do produto.

## 6.1 Contexto persistente e sincronização de políticas

A persistência não depende da memória nativa do modelo. O agente mantém uma cópia local verificada do bundle aprovado e a reaplica em cada sessão/turno por meio do adaptador.

Regras operacionais:
- sincronizar políticas somente de refs/commits aprovados;
- fixar source_commit e policy_digest por sessão;
- detectar avanço, alteração, rollback e divergência entre manifesto e arquivos;
- atualizar atomicamente o bundle; nunca misturar arquivos de revisões diferentes;
- offline: continuar com o último bundle válido e identificá-lo como cacheado; não aceitar política nova sem verificação;
- se o cache estiver ausente/corrompido ou o bundle obrigatório estiver incompleto, bloquear operações que dependam de política e pedir reparo/atualização;
- alterações de política são eventos auditáveis e não podem ser produzidas por memória automática ou por saída do modelo.

A extensão não é o armazenamento de verdade: ela recebe um pacote de sessão e reporta o modo de entrega. O Local Agent mantém a autoridade e a retenção.

## 7. Segurança

### Fronteira de confiança
- IA e conteúdo do repositório são fontes não confiáveis.
- Extensão e página web são superfícies de ataque.
- Agente local é autoridade de acesso, não executor irrestrito.
- Memória e instruções não concedem permissões.

### Controles obrigatórios
- bind em 127.0.0.1; nunca 0.0.0.0 por padrão;
- autenticação de sessão com segredo aleatório de curta duração e rotação;
- validação de Origin e Host, sem tratá-los como autenticação suficiente;
- proteção contra DNS rebinding e CSRF;
- allowlist de IDs/origens de extensão quando aplicável;
- permissões de navegador mínimas e opcionais;
- seleção explícita do repositório;
- canonicalização de caminho e bloqueio de symlink escape;
- limites de tamanho, taxa, concorrência e tempo;
- schema validation estrita e rejeição de campos desconhecidos quando adequado;
- auditoria append-only de chamadas e aprovações;
- segredos excluídos do contexto por padrão;
- prompt injection tratado como dado, nunca como política;
- nenhum shell genérico no MVP;
- nenhuma operação destrutiva no MVP.

### Níveis de capacidade
- C0: status e manifesto.
- C1: leitura de arquivo/intervalo e busca.
- C2: diff e snapshot.
- C3: proposta e preview de patch.
- C4: aplicar patch após aprovação.
- C5: executar testes/comandos predefinidos e isolados.
- C6: operações destrutivas/deploy — fora do escopo inicial.

O MVP limita-se a C0 e C1.

## 8. Falhas e recuperação

- Agente indisponível: extensão mostra desconectado; não tenta fallback para endpoint remoto.
- Adaptador incerto: não injeta nem envia mensagens automaticamente.
- Snapshot obsoleto: rejeitar operação com STALE_CONTEXT e solicitar atualização.
- Arquivo mudou durante leitura: retry limitado ou abortar com STATE_CONFLICT.
- Watcher perdeu eventos: rescan integral.
- Sessão expirada: renegociar com aprovação do usuário.
- Resultado excessivo: paginação/ranges; nunca truncar silenciosamente.
- Erro de parsing: registrar e ignorar chamada, sem tentar "consertar" comandos perigosos.

## 9. Observabilidade

Registrar:
- session_id, platform_id, adapter_version;
- project_id, snapshot_id e Git HEAD;
- request_id e tool name;
- decisão do policy gate;
- aprovação associada;
- duração, bytes, hashes e limites;
- resultado/erro normalizado;
- evidências e mudanças resultantes.

Não registrar conteúdo secreto por padrão.

## 10. Critérios de aceitação do MVP

1. A extensão conecta e desconecta do agente sem travar a página.
2. O usuário escolhe explicitamente um repositório.
3. O agente recusa qualquer caminho fora do root autorizado, inclusive via symlink.
4. Manifesto lista arquivos elegíveis e exclusões com razão.
5. Leitura retorna hash e snapshot_id.
6. Alteração externa é detectada ou reconciliada por rescan.
7. A conexão rejeita origem/host não autorizado e sessão inválida.
8. Limites de payload e rate são testados.
9. Conteúdo do repositório não altera policy nem autoriza ferramentas.
10. Testes de contrato executam em Firefox e Chromium.
11. Nenhuma escrita ou shell é habilitada no MVP.
12. Cada plataforma anunciada passa por teste de contrato real; sem teste, permanece experimental.
13. Manifesto de políticas é verificado contra commit, digest e trust store local; arquivo não listado nunca vira regra.
14. O mesmo bundle e snapshot produzem o mesmo digest e seleção de políticas.
15. Reinício/offline preserva apenas o último bundle verificado; rollback e mistura de revisões são rejeitados.
16. O adaptador declara SYSTEM_CHANNEL, USER_PREAMBLE, MANUAL ou UNSUPPORTED; nenhum preâmbulo é apresentado como system prompt.
17. O modelo não consegue alterar trust store, aprovar política nem mudar a revisão ativa.

## 11. Decisões pendentes

- WXT vs extensão WebExtensions mínima sem framework.
- Rust vs outra linguagem para agente, após spike.
- Native Messaging como canal primário ou bootstrap.
- WebSocket vs IPC local para eventos.
- Estratégia de assinatura/instalação do host nativo.
- Banco local e retenção de logs.
- Política de atualização e distribuição da extensão.
- Licença do projeto.
- Quais plataformas web serão primeiro alvo de teste.

## 12. Próxima etapa

A especificação e o primeiro protótipo de Policy Core/Prompt Assembler existem. A próxima implementação deve fechar as dependências reais, nesta ordem:

1. adaptador Git que leia blobs do commit imutável e verifique assinatura contra uma trust store local;
2. integrar o SQLitePolicyStateStore ao agente real, endurecendo permissões do diretório e separando trust store de processos não confiáveis;
3. extensão mínima com Native Messaging no background/service worker e handshake autenticado;
4. primeiro Platform Adapter testado, que solicite context.prepare e registre delivery receipt sem afirmar prioridade system quando usar USER_PREAMBLE;
5. teste end-to-end em uma plataforma declarada, medindo injeção por turno, atualização de política, falha de entrega e retomada após reinício;
6. somente então integrar repo.status, repo.manifest e repo.read no fluxo conversacional read-only.

Não implementar escrita, shell ou execução arbitrária antes de aprovar os resultados de segurança.
