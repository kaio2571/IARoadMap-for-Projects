# ADR-0002 — Ponte independente entre navegador, IA e repositório

- Status: aceita como direção de pesquisa; escolhas de implementação permanecem provisórias.
- Data: 2026-11-28.

## Contexto

O usuário quer conectar em tempo real um repositório local à IA ativa em uma interface web, evitando acoplamento do projeto a um único fornecedor. Projetos públicos demonstram abordagens de extensão + serviço local, mas as interfaces web não oferecem um contrato universal de tool calling.

## Decisão

Pesquisar e desenvolver uma arquitetura com:
- agente local como autoridade sobre filesystem, Git, snapshots e policy gate;
- extensão como adaptador de navegador;
- adaptadores específicos por plataforma;
- API de domínio tipada e versionada, independente de transporte;
- FCI/Deep Inspection e atualização incremental como estratégias de contexto;
- MCP como adaptador opcional para clientes compatíveis;
- Native Messaging e transporte loopback autenticado como candidatos de comunicação local;
- capacidades graduais, iniciando em leitura.

## Correções explícitas

1. Não prometer compatibilidade com qualquer IA sem adaptador testado.
2. Não confundir chamada estruturada em texto com ferramenta nativa do modelo.
3. Não usar DOM automation como fonte de verdade.
4. Não confiar somente em Origin ou bind localhost.
5. Não habilitar shell arbitrário.
6. Não habilitar escrita antes de preview, checkpoint, aprovação e verificação.
7. Não enviar repositório inteiro a cada turno.
8. Não escolher linguagem/transporte de forma irreversível antes de spike e benchmark.

## Alternativas

### Extensão sozinha
Rejeitada: não tem acesso irrestrito ao filesystem local e não deve conter a autoridade de execução.

### MCP como núcleo obrigatório
Rejeitada: MCP é útil para interoperabilidade, mas clientes web não suportam todos o mesmo mecanismo. O domínio precisa existir independentemente de MCP.

### WebSocket como protocolo de domínio
Rejeitada: WebSocket é apenas um transporte. O schema e a semântica das operações devem ser independentes.

### API de um único fornecedor
Rejeitada como arquitetura central: contradiz o objetivo de conectar diferentes plataformas e cria dependência comercial/técnica.

### Automação DOM como única integração
Rejeitada: é frágil a mudanças de interface, pode contrariar políticas da plataforma e não equivale a API oficial.

## Consequências

- WXT/TypeScript e Rust são candidatos, não decisões finais.
- Primeira prova de conceito será read-only.
- Auditoria de segurança e licença precede reutilização de código.
- Suporte de cada plataforma será rotulado como testado, experimental ou não suportado.
- O núcleo continuará funcional sem extensão, por meio de CLI/API e adaptadores adicionais.

## Fontes iniciais
- PierCode: https://github.com/Sirhap/PierCode
- Web MCP Bridge: https://github.com/AstraxOf/web-mcp-bridge
- Agent360: https://github.com/manojdaspy/Agent360
- WXT: https://wxt.dev/
- Chrome Native Messaging: https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging
- MDN Native Messaging: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging
- MCP transports: https://modelcontextprotocol.io/specification
