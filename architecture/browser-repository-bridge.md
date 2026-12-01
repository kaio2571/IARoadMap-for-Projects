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

Se a plataforma mudar e o adaptador não conseguir identificar o estado com confiança, ele deve falhar fechado e não injetar texto.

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

### 3.4 Domain API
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

O catálogo inicial implementará somente operações de leitura. Operações mutáveis serão adicionadas depois dos gates.

Cada requisição inclui request_id, protocol_version, session_id, project_id, snapshot_id, capability e argumentos validados. Cada resposta inclui status, result, provenance, snapshot_id, warnings e error normalizado.

### 3.5 Transport Adapters
O domínio não depende de um transporte específico.

Candidatos:
- Native Messaging: canal oficial entre extensão e processo nativo; útil para bootstrap e controle.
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
6. A plataforma recebe instruções de uso e um catálogo limitado de ferramentas.
7. A IA propõe uma solicitação tipada.
8. O adaptador encaminha a solicitação; o agente valida sessão, escopo, argumentos, estado e policy gate.
9. A operação de leitura retorna conteúdo limitado, hash, caminho e snapshot de origem.
10. Alterações detectadas geram eventos incrementais e invalidam referências obsoletas.
11. Operações mutáveis permanecem desativadas até que preview, checkpoint, aprovação e verificação estejam implementados.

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

## 6.1 Eficiência de geração e manipulação de código

A Bridge integra as normas [Generation Efficiency](generation-efficiency-standard.md) e [Intelligent Code Manipulation](intelligent-code-manipulation.md).

Responsabilidades permitidas por modo:
- **Interface web:** observar capacidades e estados que o adaptador consiga verificar; entregar contexto e resultados somente pelos canais testados e permitidos; não alegar controle de inferência interna.
- **API oficial:** usar streaming, ferramentas estruturadas, cancelamento, métricas e controles de cache apenas quando documentados e expostos pelo provedor.
- **Agente local:** manter snapshot, ContextBundle, PatchProposal, preview, aplicação, checkpoint, testes e recibos.

Regras adicionais:
1. Um Capability Report precisa distinguir supported, unsupported e unknown.
2. O adaptador não deve inferir tamanho de janela, cache hit, TTFT interno ou tool calling nativo a partir do nome da plataforma.
3. Streaming ou progresso só pode ser exibido quando observado; etapas de ferramenta e verificação devem ter estados próprios.
4. Consultas somente leitura independentes podem ser agrupadas ou paralelizadas; escritas no mesmo arquivo e operações com dependências devem ser serializadas.
5. A escrita segue os níveis C3/C4/C5 definidos nesta arquitetura e permanece fora do MVP somente-leitura.
6. Saída estruturada em texto de uma conversa não é autorização. Parser, capacidades e versão da plataforma devem passar por testes de contrato.

**Limite:** a extensão não altera KV cache, quantização, speculative decoding, batching ou distribuição de GPU de um provedor web. Essas otimizações pertencem ao servidor do provedor. O Roadmap mede apenas o que o adaptador ou backend realmente expõe.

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

Executar auditoria de código e licença de PierCode e Web MCP Bridge. Em seguida, spike read-only com:
- extensão WXT mínima;
- agente local;
- handshake autenticado;
- seleção explícita de repositório;
- repo.status e repo.manifest;
- testes de origem, symlink escape, sessão expirada e payload excessivo.

Não implementar escrita, shell ou execução arbitrária antes de aprovar os resultados de segurança.


## 13. Integração com a norma de eficiência

A implementação futura deve acompanhar [roadmap/generation-efficiency.md](../roadmap/generation-efficiency.md). Essa linha não altera os níveis de capacidade da Bridge: C0/C1 continuam leitura no MVP; mutações dependem de gates próprios. A eficiência deve ser obtida por recuperação seletiva, cache validado, planejamento e orquestração, não por ampliação implícita de permissões.
