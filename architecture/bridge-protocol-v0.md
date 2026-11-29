# Bridge Protocol v0 — contrato de domínio e mensagens

Status: proposta implementável; limites numéricos ainda precisam de benchmark.  
Data: 2026-11-28

## 1. Princípios

- O protocolo de domínio é independente de WebSocket, Native Messaging, MCP ou HTTP.
- Cada transporte carrega o mesmo envelope versionado.
- O agente local revalida sessão, projeto, capacidade, path e limites.
- A extensão e o modelo são clientes não confiáveis.
- Mensagens inválidas falham fechadas.
- Operações de leitura declaram snapshot e proveniência.
- Nenhuma operação de escrita ou execução existe na versão v0.

## 2. Envelope de requisição

Campos obrigatórios:

| Campo | Tipo | Regra |
|---|---|---|
| protocol | string | `"ba-bridge/0"` |
| kind | string | `"request"` |
| request_id | string | UUID aleatório por chamada |
| session_id | string | emitido pelo agente após pareamento |
| nonce | integer | estritamente crescente por sessão |
| project_id | string | projeto autorizado |
| operation | string | operação do catálogo |
| args | object | schema específico e fechado |

Campos opcionais:
- `snapshot_id`: obrigatório para operações que dependem de snapshot anterior; opcional para status/manifest novo.
- `deadline_ms`: limite de tempo solicitado pelo cliente, sempre limitado pelo agente.
- `policy_bundle_id` e `policy_digest`: obrigatórios em operações que dependam de contexto/política ativa; o agente rejeita revisão obsoleta ou digest divergente.

Exemplo ilustrativo:

```json
{
  "protocol": "ba-bridge/0",
  "kind": "request",
  "request_id": "9a6c9d0e-6db2-4fd6-bfa1-b7b01f5a12c3",
  "session_id": "session-issued-by-agent",
  "nonce": 14,
  "project_id": "project-id",
  "operation": "repo.read_range",
  "snapshot_id": "snapshot-id",
  "args": {
    "path": "src/main.rs",
    "offset": 0,
    "length": 65536
  }
}
```

## 3. Envelope de resposta

Campos:
- protocol;
- kind = `"response"`;
- request_id correspondente;
- status = `"ok" | "error"`;
- result ou error;
- provenance;
- limits;
- warnings;
- policy_bundle_id e policy_digest quando a operação depender de política ativa.

Erro normalizado:
- code;
- message;
- retryable;
- details não sensíveis.

Códigos mínimos:
- INVALID_ENVELOPE
- UNSUPPORTED_PROTOCOL
- INVALID_SESSION
- SESSION_EXPIRED
- REPLAY_DETECTED
- PROJECT_NOT_AUTHORIZED
- CAPABILITY_DENIED
- INVALID_ARGUMENT
- PATH_REJECTED
- SYMLINK_REJECTED
- FILE_NOT_FOUND
- FILE_NOT_REGULAR
- SECRET_BLOCKED
- SIZE_LIMIT
- RATE_LIMITED
- STALE_SNAPSHOT
- STATE_CONFLICT
- IO_ERROR
- INTERNAL_ERROR
- POLICY_BUNDLE_UNTRUSTED
- POLICY_SIGNATURE_INVALID
- POLICY_DIGEST_MISMATCH
- POLICY_ROLLBACK_DETECTED
- POLICY_CONFLICT
- POLICY_CONTEXT_INCOMPLETE
- POLICY_REVISION_STALE
- CONTEXT_PACKET_EXPIRED

## 4. Operações v0

### project.status

Args: vazio.

Result:
- project_id;
- root_display_name (sem expor path completo por padrão);
- git_head (se Git);
- dirty_state;
- snapshot_id;
- manifest_digest;
- created_at.

### repo.manifest

Args:
- include_untracked: boolean, default false;
- policy_profile: identificador de política já configurada localmente, não caminho nem regra arbitrária.

Result:
- snapshot_id;
- manifest_digest;
- entries[] com path relativo, kind, byte_length, sha256 quando aplicável, encoding, eligibility, exclusion_reason;
- totals;
- coverage.

Manifesto precisa contabilizar arquivos incluídos e excluídos, binários, symlinks e erros. Omitir entrada é erro de integridade.

### repo.read

Args:
- path relativo;
- max_bytes opcional dentro do limite do agente.

Result:
- path;
- snapshot_id;
- sha256;
- byte_length;
- encoding;
- content ou chunk reference;
- truncated: boolean;
- continuation quando houver.

### repo.read_range

Args:
- path relativo;
- offset em bytes;
- length em bytes.

Result:
- offset;
- returned_length;
- total_length;
- sha256 do arquivo/snapshot;
- chunk_sha256;
- content codificado de forma inequívoca;
- next_offset ou null.

Ranges não podem se sobrepor silenciosamente nem saltar bytes quando o cliente está em modo Deep Inspection.

### repo.search

Args:
- query literal;
- paths opcional (glob restrito ao root);
- case_sensitive boolean;
- max_results limitado pelo agente.

Result:
- matches com path, linha, trecho limitado e snapshot_id;
- truncated;
- continuation.

Busca não é prova de cobertura integral.

## 5. Operações de política e contexto

Estas operações são uma extensão aditiva opcional do protocolo v0, negociada pela capacidade persistent_policy_context/1. Clientes que não a anunciam continuam compatíveis com o catálogo read-only básico, mas não podem alegar aplicação de políticas persistentes.

### policy.manifest

Args: vazio.

Result:
- bundle_id;
- policy_revision monotônica;
- source_repository_id;
- source_ref aprovada;
- source_commit imutável resolvido pelo agente (metadado externo ao manifesto);
- manifest_digest;
- signer_id e signature_status;
- policies[] com policy_id, path, scope, authority_level, required, sha256, status e supersedes.

O agente só retorna políticas de caminhos enumerados no manifesto confiável. Arquivos do repositório não listados são conteúdo/dados comuns.

### policy.bundle

Args:
- bundle_id;
- policy_ids[] (seleção explícita);
- include_required: boolean, default true.

Result:
- bundle_id;
- policy_revision;
- source_commit;
- policy_digest;
- policies[] com policy_id, authority_level, scope, source_path, sha256 e content.

O cliente não pode pedir para incluir uma regra inativa, não aprovada ou fora do escopo autorizado.

### context.prepare

Args:
- project_id;
- task_text;
- snapshot_id opcional;
- platform_id;
- delivery_mode declarado pelo adaptador;
- token_budget estimado pelo adaptador.

Result:
- packet_id;
- policy_bundle_id;
- policy_revision;
- source_commit;
- policy_digest;
- context_digest;
- required_policy_ids[];
- mandatory_instructions[];
- relevant_context[];
- excluded_context[] com reason;
- estimated_tokens;
- completeness = complete | incomplete;
- delivery_mode;
- warnings[].

Regras:
- regras obrigatórias têm prioridade sobre contexto opcional;
- se as regras obrigatórias não couberem, responder POLICY_CONTEXT_INCOMPLETE, sem truncá-las silenciosamente;
- o pacote não contém token de sessão, segredo ou autoridade de ferramenta;
- a seleção é reproduzível para mesmo snapshot, tarefa, bundle e configuração;
- cada item aponta para fonte, commit, hash, escopo e validade.

### context.delivery_receipt

Args:
- packet_id;
- platform_turn_id;
- delivery_mode;
- delivery_status = delivered | partial | failed;
- adapter_version.

Result:
- receipt_id;
- recorded_at;
- policy_digest;
- status.

O recibo comprova apenas que o adaptador reportou a tentativa/resultado de entrega. Não prova que o modelo leu, entendeu ou obedeceu às instruções.

Erros adicionais:
- POLICY_BUNDLE_UNTRUSTED
- POLICY_SIGNATURE_INVALID
- POLICY_DIGEST_MISMATCH
- POLICY_ROLLBACK_DETECTED
- POLICY_CONFLICT
- POLICY_CONTEXT_INCOMPLETE
- POLICY_REVISION_STALE
- CONTEXT_PACKET_EXPIRED

## 6. Proveniência

Toda resposta de filesystem inclui:
- project_id;
- snapshot_id;
- path relativo;
- hash SHA-256 do arquivo ou do chunk;
- tamanho em bytes;
- instante de observação;
- método de leitura;
- estado de integridade.

A resposta deve distinguir:
- conteúdo integral do arquivo;
- range parcial;
- resultado de busca;
- conteúdo não textual/binário;
- arquivo excluído por política.

## 7. Idempotência e replay

- nonce cresce monotonicamente por sessão;
- requisição com nonce repetido é rejeitada;
- request_id é único dentro da sessão;
- requisições idempotentes podem ser reconsultadas por request_id durante janela limitada;
- resposta cacheada não pode esconder que o snapshot mudou;
- sessão expirada não pode ser reativada com o mesmo token.

## 8. Limites iniciais para benchmark

Valores iniciais de engenharia, não limites finais:
- request envelope: 256 KiB;
- resposta de texto por frame: 256 KiB;
- manifesto: paginado;
- concorrência por sessão: 4 requests;
- timeout padrão de leitura: 10 s;
- máximo de resultados de busca por página: 100.

O agente pode reduzir limites conforme plataforma. Não pode aumentá-los além de hard limits compilados sem nova versão de protocolo. Limites devem ser validados com testes de carga e arquivos grandes.

## 9. Transporte

### Native Messaging
Preferido para extensão ↔ processo local quando suportado. O framing do transporte não altera o envelope. Payloads grandes devem ser divididos em chunks; não assumir que uma única mensagem suporta um repositório completo.

### WebSocket loopback
Alternativa se Native Messaging não cobrir o caso. Exige bind loopback, sessão autenticada, nonce, limite de frame, controle de origem/host e rate limit. Não aceitar Origin como autenticação.

### MCP
Adaptador externo que mapeia operações do protocolo para tools/resources MCP. MCP não substitui session policy interna; o agente valida todas as chamadas.

## 10. Compatibilidade

- Mudança incompatível incrementa versão major do protocolo.
- Campos desconhecidos são rejeitados em envelopes e args de operação v0, exceto em extensões explicitamente namespaced.
- Adaptador declara versão mínima/máxima suportada.
- Erro UNSUPPORTED_PROTOCOL inclui versão suportada.
- O cliente nunca assume que uma operação existe porque o prompt a descreve; consulta o catálogo do agente.

## 11. Testes de contrato obrigatórios

- JSON inválido, envelope incompleto e tipo incorreto.
- Versão incompatível.
- nonce repetido, regressivo e fora de ordem.
- request_id duplicado.
- session inválida, expirada e revogada.
- projeto incorreto.
- capability ausente.
- path absoluto, traversal, NUL, symlink escape, hardlink e mount point.
- arquivo vazio, binário, encoding inválido e arquivo enorme.
- alteração de arquivo durante leitura.
- ranges contíguos, sobrepostos, fora do fim e retomada.
- manifesto reproduzível e contabilidade de exclusões.
- rate limit, concorrência e cancelamento.
- Origin/Host hostil e extensão não autorizada.
- manifesto de política com caminho não listado, hash divergente e assinatura inválida;
- rollback de policy_revision e commit divergente;
- colisão de autoridade entre regras e supersessão;
- pacote obrigatório acima do orçamento de contexto;
- falha/partial delivery e modo USER_PREAMBLE sem canal system;
- tentativa do modelo de alterar manifesto, trust store ou policy_revision.

## 12. Decisões pendentes

- adaptador Git real para ler blobs do commit e verificar assinaturas contra trust store local;
- integração do armazenamento SQLite de revisão/cache ao agente real, com permissões e hardening;
- mecanismo exato de pareamento e autenticação Native Messaging;
- serialização binária/texto para chunks;
- comportamento de cancelamento entre transportes;
- política de hardlinks e mount points por sistema operacional;
- tokenizer/budget provider-aware para FCI;
- versão e política de migração do manifesto;
- se repo.search usa ripgrep embutido, implementação nativa ou fallback lexical.

