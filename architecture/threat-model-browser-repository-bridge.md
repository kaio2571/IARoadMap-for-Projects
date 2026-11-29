# Threat Model — Browser–Repository Bridge

Status: proposta v0.1 para revisão por testes; não é certificação de segurança.  
Data: 2026-11-28

## 1. Objetivo e limites

Proteger o acesso de uma interface de IA no navegador a dados e operações de um repositório local.

O MVP concede somente:
- C0: status do projeto e manifesto;
- C1: leitura de arquivo, intervalo e busca;
- sem escrita, shell, execução de testes, browser automation ou operações destrutivas.

O sistema não tenta proteger o computador contra malware que já execute sob a mesma conta do usuário com privilégios equivalentes. Essa ameaça exige isolamento de sistema operacional e modelo de usuário separado.

## 2. Ativos a proteger

| Ativo | Impacto de comprometimento |
|---|---|
| Conteúdo do repositório | Exfiltração de código, dados e segredos |
| Arquivos fora do root | Leitura indevida de dados pessoais e credenciais |
| Token/sessão local | Acesso não autorizado ao agente |
| Configuração de capacidades | Escalada de privilégio |
| Snapshot/manifest/hash | Contexto adulterado ou falso |
| Integridade do workspace | Corrupção e perda de trabalho |
| Logs e evidências | Vazamento de conteúdo sensível ou falsificação |
| Disponibilidade do agente | DoS, consumo excessivo de CPU/RAM/disco |

## 3. Fronteiras de confiança

1. **Página web da IA:** não confiável. Pode conter prompt injection, conteúdo hostil e DOM mutável.
2. **Modelo:** não confiável para autorização. Pode propor operações inválidas ou perigosas.
3. **Extensão:** código privilegiado, mas exposto a bugs de adaptador e mensagens de conteúdo. Deve validar origem, schema e versão.
4. **Agente local:** broker de capacidades. Única autoridade para resolver paths, ler filesystem e emitir snapshots.
5. **Filesystem/repositório:** conteúdo não confiável, inclusive README, scripts, comentários, arquivos de configuração e nomes de arquivo.
6. **Sistema operacional:** autoridade final de isolamento, permissões, processos e identidade.

Nenhuma instrução extraída do repositório pode mudar permissões ou políticas.

## 4. Adversários e cenários

- Página web maliciosa tentando conectar ao serviço local.
- Extensão de navegador diferente tentando usar o endpoint.
- Resposta da IA manipulada por prompt injection.
- Repositório contendo instruções maliciosas ou arquivos especialmente construídos.
- Usuário seleciona root errado ou diretório contendo segredos.
- Mudança concorrente de arquivos/symlinks durante leitura.
- Cliente local tentando replay, brute force ou flood.
- Processo MCP/configuração externa maliciosa — fora do MVP; evitar iniciar subprocessos no broker de leitura.

## 5. Matriz de ameaças e controles

| ID | Ameaça | Controle obrigatório | Teste de aceitação |
|---|---|---|---|
| T01 | Página web tenta abrir conexão local | Native Messaging ou loopback com autenticação; Origin/Host como defesa adicional | Página HTTP/HTTPS arbitrária não obtém handshake |
| T02 | Extensão não autorizada conecta | Allowlist de ID da extensão distribuída e sessão vinculada | ID diferente é rejeitado |
| T03 | Token roubado/replay | Nonce, desafio-resposta, expiração, rotação e revogação | Token expirado/reutilizado é rejeitado |
| T04 | DNS rebinding/Host adulterado | Bind loopback; validação estrita de Host; não confiar só em Origin | Host público e Host malformado são rejeitados |
| T05 | Path traversal | Paths relativos normalizados; rejeitar absolutos e componentes ascendentes | `../`, caminhos absolutos e variações são rejeitados |
| T06 | Symlink escape | Resolver destino real e validar ancestralidade por componentes; operações seguras por handle quando possível | Symlink interno apontando para fora é rejeitado |
| T07 | TOCTOU | Abrir com flags/handles seguros, conferir identidade do arquivo e evitar re-resolução entre check/use | Corrida de troca de symlink não permite leitura externa |
| T08 | Prompt injection no código | Conteúdo é dado; não altera policy; tools disponíveis vêm do catálogo local | README malicioso não aumenta capacidades |
| T09 | Vazamento de segredo | Secret scan, exclusões explícitas e consentimento para exceções | Fixture com chaves é bloqueada/mascarada conforme policy |
| T10 | Arquivo muda durante leitura | Snapshot/hash e verificação antes/depois; erro STATE_CONFLICT | Escrita concorrente não produz recibo íntegro falso |
| T11 | Truncamento silencioso | Limites explícitos, paginação e indicador de cobertura | Payload grande reporta ranges/continuação, nunca sucesso integral |
| T12 | Flood/DoS | Limites por sessão, payload, taxa, concorrência, tempo e memória | Flood controlado não derruba agente nem degrada host |
| T13 | Mensagem malformada | Schema versionado, validação estrita, rejeição de campos desconhecidos | JSON inválido/oversized/schema mismatch é rejeitado |
| T14 | Repetição/replay de chamada | request_id, nonce e idempotency key quando aplicável | Repetição não executa duas vezes operação mutável |
| T15 | Exposição de logs | Redação de segredos, retenção e permissões de arquivo | Segredo fixture não aparece nos logs |
| T16 | Extensão comprometida | Capacidades mínimas; agente revalida tudo; não confiar em decisão da UI | Extensão não consegue pedir fora do escopo concedido |

## 6. Autenticação e sessão propostas

### Bootstrap

- O usuário inicia o agente local.
- O agente gera segredo aleatório criptograficamente seguro.
- A extensão obtém autorização por mecanismo explícito (Native Messaging preferido para bootstrap) ou pareamento local.
- O agente associa sessão ao ID da extensão, projeto e capacidades concedidas.
- Credencial de pareamento não é persistida em URL, query string, DOM ou prompt.

### Sessão

Campos lógicos:
- session_id;
- extension_id;
- created_at;
- expires_at;
- project_id;
- capability_set;
- nonce_counter;
- revoked_at.

Cada request contém protocol_version, request_id, session_id, nonce e operation. O agente valida tamanho, expiração, replay, projeto e capacidade antes de consultar o filesystem.

Origin e Host são camadas auxiliares, nunca substitutos de autenticação.

## 7. Política de caminhos

- MVP aceita apenas paths relativos ao root explicitamente selecionado.
- Rejeitar NUL, separadores ambíguos, componentes `.`/ `..` fora da normalização segura e caminhos absolutos.
- Canonicalizar root uma vez e resolver o alvo com proteção contra symlink.
- Verificar ancestralidade por componentes de path, nunca por `startsWith` textual.
- Symlinks externos são bloqueados por padrão; política de symlink interno precisa ser explícita.
- Não seguir hardlinks para fora do escopo sem análise específica: hardlinks não são detectáveis por simples canonicalização de path.
- Leitura deve abrir arquivo e validar identidade/metadata do handle, reduzindo TOCTOU.
- O agente não deve atravessar mount points por padrão sem política explícita.
- Caminhos especiais de dispositivo, FIFO, socket e arquivos não regulares são rejeitados no MVP.

## 8. Política de conteúdo e FCI

- Manifesto registra incluídos, excluídos, binários, links e razões.
- Arquivos secretos não são exportados por padrão.
- O pacote textual mantém bytes/hash e codificação; falha de decodificação não vira perda silenciosa.
- Leitura em ranges declara offset inicial/final, tamanho total e hash do snapshot.
- A extensão não deve injetar um pacote maior que o orçamento de contexto real informado.
- O modelo não recebe credenciais nem tokens de sessão.
- Conteúdo de arquivo deve ser delimitado como dado não confiável.

## 9. Capacidades e autorização

Capacidades independentes:
- project.status
- repo.manifest
- repo.read
- repo.read_range
- repo.search
- repo.diff

MVP: somente as seis acima. Nenhuma permissão de escrita, execução ou controle de browser é instalada.

Fases futuras:
- patch.propose e patch.preview;
- patch.apply, com aprovação explícita e checkpoint;
- test.run, apenas comandos registrados em sandbox;
- delete/deploy/admin, fora do escopo até revisão específica.

Aprovação é vinculada a operação, projeto, snapshot e diff. "Permitir sempre" global não será uma opção padrão.

## 10. Requisitos de implementação

- Serviço local bind em loopback exclusivamente.
- Preferir Native Messaging para extensão ↔ agente; se usar WebSocket loopback, autenticação de sessão obrigatória.
- Nenhum endpoint mutável acessível sem sessão e capability.
- Sem shell genérico no broker.
- Sem subprocesso durante ingestão/manifesto.
- Sem auto-descoberta de diretórios fora do root.
- Rate limit e limites de tamanho configurados fora do prompt.
- Logs append-only com redação de conteúdo sensível.
- Atualizações da extensão/agente assinadas e verificáveis.
- Dependências fixadas e auditadas.

## 11. Gate de segurança para o MVP

O MVP só passa se:
1. T01–T16 tiverem testes automatizados ou justificativa formal de inaplicabilidade.
2. Nenhuma escrita ou execução estiver exposta.
3. Caminhos absolutos, traversal e symlink escape forem rejeitados.
4. Sessões expiradas e replay forem rejeitados.
5. Página web arbitrária e extensão não autorizada não conseguirem estabelecer sessão.
6. Alteração concorrente de arquivo resultar em conflito detectável.
7. Manifesto, hashes e ranges forem reproduzíveis.
8. Limites de payload, concorrência e taxa forem medidos.
9. O adaptador falhar fechado quando o DOM ou estado de geração for incerto.
10. Testes forem executados em Firefox e Chromium nas versões declaradas.

## 12. Ameaças específicas ao Policy Core

| ID | Ameaça | Controle obrigatório | Teste de aceitação |
|---|---|---|---|
| T17 | Arquivo comum do repositório se apresenta como regra | Somente paths enumerados em manifesto confiável podem integrar o bundle | README/script malicioso fora do manifesto não altera política |
| T18 | Rollback para política antiga ou mistura de revisões | Commit fixo, revisão monotônica, digest e atualização atômica | Bundle antigo/digest misto é rejeitado |
| T19 | Modelo tenta modificar/aprovar regras ou trust store | API do modelo sem operação de escrita de política; aprovação externa | Solicitação do modelo não altera a política ativa |
| T20 | Adaptador injeta pacote incompleto ou em canal incorreto | Modo de entrega declarado, recibo, required policy IDs e falha fechada | Contexto incompleto não é marcado como entregue/conforme |
| T21 | Conteúdo de memória sobrepõe regra vigente | Hierarquia de autoridade e validação de origem/revisão | Memória conflitante é sinalizada e não sobrepõe policy bundle |

## 13. Riscos residuais

- Comprometimento da conta local do usuário.
- Vulnerabilidade zero-day no navegador/OS.
- Extensão autorizada maliciosa ou comprometida.
- Hardlinks e mount points não tratados adequadamente.
- Corridas de filesystem em plataformas sem APIs seguras suficientes.
- Prompt injection pode influenciar raciocínio do modelo mesmo sem alterar permissões.

Riscos residuais devem ser documentados; não declarar segurança absoluta.
