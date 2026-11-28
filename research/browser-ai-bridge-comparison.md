# Pesquisa: pontes entre IA no navegador e repositório local

Data da revisão: 2026-11-28  
Status: triagem técnica baseada em documentação pública; não equivale a auditoria de código, teste de segurança ou validação independente dos projetos.

## Pergunta

Como permitir que uma IA usada em uma interface web consulte e, quando autorizado, modifique um repositório local em tempo real, sem acoplar o núcleo a um único fornecedor?

## Conclusão executiva

Não existe uma API universal que permita a uma extensão controlar qualquer IA ou injetar ferramentas nativas em qualquer conversa. Interfaces web de fornecedores são aplicações independentes, com DOM, políticas, mecanismos de segurança e ciclos de atualização próprios.

A arquitetura viável é um núcleo local independente de fornecedor, exposto por contratos tipados, mais adaptadores:
1. adaptadores de interface web, quando a plataforma permitir interação compatível;
2. adaptadores MCP para clientes que aceitam servidores MCP;
3. adaptadores de API oficial para provedores com API e autorização explícitas;
4. integração manual/degradada quando uma plataforma não oferecer um canal estável.

A extensão é um dos conectores, não o runtime nem a fonte de verdade.

## Projetos examinados

### PierCode
URL: https://github.com/Sirhap/PierCode  
Documentação consultada: https://sirhap.github.io/PierCode/docs/index.html

A documentação descreve uma extensão Chrome e servidor Go local, com operações de arquivo, patches, shell e navegador. O fluxo anunciado detecta blocos JSON especiais na resposta da IA, mostra aprovação e encaminha a chamada ao servidor local. O servidor declara bind em 127.0.0.1, token por inicialização e sandbox pelo diretório de trabalho com resolução de caminho real.

Valor para a pesquisa:
- demonstra fluxo de extensão + serviço local + aprovação;
- oferece um exemplo concreto de sandbox e operações tipadas;
- serve como baseline de adaptador de interface web.

Riscos e perguntas não resolvidas:
- detecção de chamadas por conteúdo da resposta é um protocolo de convenção, não uma chamada de ferramenta nativa;
- DOM e seletores podem mudar;
- a documentação pública consultada não substitui auditoria do código, testes adversariais ou análise de licença do snapshot;
- segurança de execução shell e isolamento precisam ser verificados no código.

Decisão: estudar como referência prioritária; não adotar como dependência nem copiar código antes da auditoria.

### Web MCP Bridge
URL: https://github.com/AstraxOf/web-mcp-bridge

O README descreve extensão de navegador e bridge Python/WebSocket para conectar interfaces web (ChatGPT, Gemini, Claude Web, DeepSeek) a servidores MCP locais. O projeto relata aprovação padrão por chamada, bind em 127.0.0.1, validação de Origin, token opcional e distinção entre resultado de ferramenta e instruções. Também reconhece que seletores de interface precisam de manutenção.

Valor:
- referência mais próxima para adaptação de MCP a interfaces web;
- separação entre adaptadores por plataforma;
- apresenta testes de parser, prompt builder e integração no próprio README;
- informa presença de licenças Apache-2.0 e MIT no repositório.

Riscos:
- a aprovação e validação descritas precisam de revisão de implementação e testes;
- confiar somente em Origin não substitui autenticação, autorização e proteção contra DNS rebinding;
- a interface web continua sendo uma superfície frágil;
- licença mista exige identificar exatamente quais arquivos/partes estão sob cada licença antes de reutilização.

Decisão: prioridade máxima para auditoria de arquitetura, testes e segurança.

### Agent360
URL: https://github.com/manojdaspy/Agent360

O README descreve extensão Chrome + servidor Python/MCP, com detecção de comandos estruturados em respostas, injeção do resultado de volta na conversa e operações de arquivos, Git e shell. O próprio README orienta instalar instruções de sistema/custom instructions para ensinar o formato de chamadas. O projeto declara licença MIT. Também alerta que a ferramenta shell não tem allowlist de comandos.

Valor:
- demonstra um loop de agente em interfaces web;
- útil para estudar estado de geração, parser, retorno de resultados e integração com MCP.

Riscos:
- o mecanismo depende de formato de texto emitido pelo modelo e da automação da interface;
- a ausência declarada de allowlist para shell é incompatível com o nível de segurança pretendido;
- suporte anunciado a várias plataformas não significa API uniforme ou compatibilidade garantida.

Decisão: referência comparativa, não baseline de segurança nem base para copiar shell executor.

## Comparação

| Critério | PierCode | Web MCP Bridge | Agent360 |
|---|---|---|---|
| Extensão + agente local | Sim | Sim | Sim |
| Interfaces web múltiplas | Declarado | Declarado | Declarado |
| MCP | Não é o centro documentado | Centro da integração | Integração no servidor |
| Transporte local anunciado | localhost | WebSocket | HTTP localhost |
| Aprovação humana | Por operação | Ask every time padrão | Depende do fluxo/operação |
| Sandbox declarado | Sim | Integra MCPs e políticas | Não demonstrado como sandbox robusto |
| Operações Git | Não é o foco principal | Via MCP conectado | Declaradas |
| Testes visíveis na documentação | Plano de teste citado | npm test documentado | Testes de integração/parsing mencionados |
| Licença | Auditar snapshot | Apache-2.0 e MIT presentes; mapear arquivos | MIT declarado |

A tabela resume declarações documentais, não certifica comportamento real.

## Auditoria estática inicial adicional — Agent360

Em 2026-11-28, o arquivo `main.py` do branch `main` foi lido pelo conector GitHub. Esta é uma inspeção estática parcial do snapshot consultado, não uma execução dinâmica nem pentest.

Achados concretos no código consultado:

1. **Escape do diretório raiz por caminho absoluto:** `_safe()` retorna `p.resolve()` diretamente quando o argumento é absoluto (linhas 148–150 no snapshot consultado). Assim, a proteção do root não se aplica a caminhos absolutos.
2. **Validação de prefixo de caminho insegura:** para caminhos relativos, usa `str(target).startswith(str(root))` (linhas 151–154). Comparação textual de prefixo não equivale a verificação de ancestralidade; diretórios irmãos com prefixo comum podem passar. A proteção também precisa considerar symlinks e TOCTOU.
3. **Execução arbitrária de shell:** `_run()` usa `subprocess.run(cmd, shell=True, ...)` (linhas 158–165); a ferramenta MCP `shell` aceita comando de texto livre (a partir da linha 797).
4. **Servidor exposto por padrão no exemplo de inicialização:** o cabeçalho do arquivo recomenda `uvicorn main:app --host 0.0.0.0 --port 8000 --reload`.
5. **CORS amplo e PNA permissivo:** o app adiciona `CORSMiddleware(allow_origins=["*"], allow_methods=["GET","POST","OPTIONS"], allow_headers=["*"])` e middleware que responde preflight com allow-origin/headers/methods em wildcard e `access-control-allow-private-network: true` (linhas 65–91 e 1181–1189). Isso aumenta a superfície de ataque; não é mitigado pelo fato de um token ser opcional em alguns endpoints.
6. **Operação destrutiva:** há ferramenta de exclusão de arquivo e instrução de usar shell para remover diretórios (linhas 773–792).

Implicação: Agent360 **não é uma referência aceitável de segurança para o nosso agente local**. Pode continuar sendo estudado para UI, fluxo de chamadas e estado da extensão, mas não reutilizar seu mecanismo de filesystem, CORS, shell ou autorização sem redesenho independente.

Correções exigidas para nossa arquitetura:
- aceitar apenas caminhos relativos ao root autorizado nas ferramentas do MVP;
- resolver e validar ancestralidade por componentes/canonical path, não `startswith`;
- bloquear symlink escape e reduzir TOCTOU com operações seguras;
- não expor serviço em 0.0.0.0;
- negar por padrão origens desconhecidas e não emitir permissões PNA wildcard;
- autenticar todas as operações sensíveis, não apenas endpoints isolados;
- não disponibilizar shell ou delete no MVP.

Referência do código: https://github.com/manojdaspy/Agent360/blob/main/main.py

## Auditoria estática do Web MCP Bridge — snapshot main

Data: 2026-11-28  
Repositório: https://github.com/AstraxOf/web-mcp-bridge  
Commit auditado: `416ad4e50c0c689601291fd0a27438832bfe22f8`  
Versão declarada no código/package: 1.8.0.  
Arquivos examinados: `server/mcp_ws_bridge.py`, `background/background.js`, `background/ws_client.js`, `content_scripts/core_bridge.js`, `shared/constants.js`, `manifest.json`, testes Python, `install_service.py`, `SECURITY.md`, licenças e `package.json`.  
Natureza: inspeção estática parcial do código remoto. Não houve execução local, pentest, fuzzing, auditoria de dependências ou validação em browser real.

### Achados positivos observados no código

1. O WebSocket do bridge usa `127.0.0.1` por padrão e o servidor de controle também faz bind em `127.0.0.1`.
2. O handler rejeita Origin que não comece com `chrome-extension://` ou `moz-extension://`; o controle também verifica Origin e Host local quando estes cabeçalhos estão presentes.
3. O token por servidor é opcional e comparado com `hmac.compare_digest`.
4. O subprocesso MCP é iniciado com `create_subprocess_exec` e argumentos separados, não com `shell=True` no caminho principal de spawn.
5. A extensão tem permissões `allow`, `ask`, `deny`; `ask` é o padrão documentado em `shared/constants.js`. A chamada `ask` abre aprovação por operação em `core_bridge.js`; somente uma escolha explícita "always" muda o servidor para `allow`.
6. A chamada de ferramenta é encaminhada ao servidor selecionado; a extensão mantém IDs/repetições e descarta resultados obsoletos em certos estados.
7. Há testes de parser, catálogo, background, envio, bridge, controle e launcher; `package.json` agrega os comandos de teste. A existência desses testes não significa que foram executados nesta auditoria.
8. A licença raiz é Apache-2.0, existe `LICENSE-MIT`, e `NOTICE` declara dual licensing MIT ou Apache-2.0. O package declara `(MIT OR Apache-2.0)`. Confirmar cabeçalhos e licenças de dependências/arquivos antes de copiar qualquer código.

### Riscos e limitações identificados

1. **Origin ausente é aceito:** `_origin_allowed` retorna true quando Origin é None; o comentário explica compatibilidade com CLI. Isso amplia o conjunto de clientes aceitos além de extensões. É aceitável apenas sob bind loopback e ameaça local bem definida; não é autenticação.
2. **Origin por prefixo, não identidade de extensão:** valida o esquema `chrome-extension://` ou `moz-extension://`, mas não fixa IDs de extensão confiáveis. Qualquer extensão instalada com capacidade de abrir conexão local pode potencialmente alcançar o endpoint, dependendo de permissões e políticas do browser. Recomendação: allowlist de IDs de extensão do build distribuído, além do esquema.
3. **Token opcional:** `_token_ok` aceita tudo quando não há token configurado. Para nosso produto, sessão autenticada de curta duração deve ser obrigatória, não opt-in.
4. **Host do WebSocket configurável:** `load_config` lê `entry.get("host", "127.0.0.1")` sem validação explícita de loopback no trecho examinado; o supervisor passa esse valor ao listener. O default é seguro, mas a configuração pode ampliar a exposição. Nosso MVP deve rejeitar qualquer bind não-loopback por construção.
5. **Subprocesso executa configuração confiável:** o bridge executa o comando configurado em `servers.json`. Isso é esperado num bridge genérico, mas significa que a segurança depende de quem controla o arquivo de configuração e dos servidores MCP instalados. Nosso núcleo deve usar um catálogo próprio de capacidades e não executar comandos recebidos do chat.
6. **Controle sem autenticação criptográfica própria:** o servidor de controle depende de bind loopback, Origin e Host; não há token obrigatório observado no fluxo de `/servers`, `/config`, `/reload` e `/shutdown`. Para nosso projeto, exigir sessão/nonce em cada chamada mutável e autenticação também em leitura sensível.
7. **Aprovação por MCP pode ser ampla:** a opção `allow` é persistente por servidor, não granular por ferramenta ou classe de risco. Nosso Policy Gate deve autorizar por capacidade, ferramenta, projeto e classe de risco, com concessões limitadas e revogáveis.
8. **Prompt protocol baseado em texto/DOM:** a extensão detecta `mcp_call` na resposta e insere resultados no chat. É uma integração útil, mas não é tool calling nativo e depende da estabilidade do DOM, do parser e do mecanismo de envio. Deve ser um adaptador substituível e falhar fechado.
9. **Sem isolamento do servidor MCP garantido pelo bridge:** o subprocesso herda o ambiente do usuário com sobreposição de variáveis e roda sob a identidade/permissões do usuário; não foi observado sandbox de sistema operacional no `_spawn`. Nosso agente deve separar o broker de leitura do executor e começar sem subprocessos externos.
10. **Limites e contenção:** o bridge define tamanho máximo de mensagem de 32 MiB e timeout/controle em alguns caminhos, mas isso não substitui quotas por sessão, limitação de processos, CPU/memória, rate limit e controle de concorrência. Não concluir resistência a DoS sem testes.

### Decisão após auditoria

Web MCP Bridge é a referência mais próxima para estudar:
- adaptadores por plataforma;
- fluxo de aprovação;
- reconexão e entrega;
- separação extensão/bridge;
- testes de parser e transporte.

Não será usado como base de segurança nem como dependência direta. Copiar componentes exigiria mapeamento arquivo a arquivo da licença, revisão de dependências e reescrita dos controles de sessão, identidade, política e execução.

### Estado dos testes

Os arquivos de teste foram localizados no snapshot, e `package.json` define `npm test` agregando Node e Python. Não executamos os testes; portanto o status correto é **testes existentes, resultado não verificado nesta auditoria**.

## Auditoria estática do PierCode — snapshot master

Data: 2026-11-28  
Repositório: https://github.com/Sirhap/PierCode  
Branch auditada: `master`  
Commit auditado: `be3e27e3bfaf609732ac47a6a24ba4fab1089c12`  
Versão declarada na documentação: 3.0.0; o binário Go usa versão interna própria.  
Natureza: inspeção estática parcial de arquivos-fonte remotos. Não houve build, execução, fuzzing, pentest ou validação no navegador.

### Licença — bloqueio para reutilização comercial

O GitHub API classifica o repositório como `NOASSERTION`/Other. O arquivo `LICENSE` encontrado declara uma licença própria "PierCode Research & Learning License", limita o uso a aprendizagem/pesquisa pessoal/educacional e proíbe uso comercial sem autorização escrita prévia do titular.

Decisão: **não copiar, adaptar nem incorporar código PierCode ao produto** sem autorização escrita/licença compatível. Podemos estudar conceitos e comportamentos observáveis, sem reproduzir expressão protegida. Isso é um bloqueio de licenciamento, independentemente da qualidade técnica.

### Achados positivos observados

1. O servidor Go faz bind em `127.0.0.1` por padrão (main.go e Server.Run).
2. Gera token aleatório de 32 bytes; o token pode ser persistido em `~/.piercode/token` com diretório 0700 e arquivo 0600. O middleware protege rotas exceto `/health` e `/auth`; para WebSocket, token é aceito por query.
3. `SafePath` exige caminho relativo e resolve symlinks existentes, incluindo pais de arquivos que ainda serão criados; compara a localização real com a raiz usando separação de componentes.
4. `SafeAbsPath` valida caminhos absolutos contra raízes explicitamente autorizadas.
5. O servidor suporta modo de permissão default, auto e unrestricted; o default limita caminhos ao workspace e diretórios adicionais.
6. Há testes de sandbox, ferramentas, snapshots, browser e fluxos E2E no repositório.
7. Há uma separação de ferramentas e metadados, incluindo `ReadOnly`, e várias ações de browser requerem aprovação documentada.
8. O código documenta explicitamente que blacklist de comandos não é sandbox de sistema operacional.

### Riscos e limitações identificados

1. **Shell habilitado por padrão:** `cmd/server/main.go` define `--allow-shell=true`; o próprio startup avisa que a IA pode executar qualquer comando shell e que a blacklist é apenas proteção básica. `exec_cmd.go` executa `sh -c`/ `cmd /C`. A flag `--no-shell` desativa o recurso, mas depender de configuração do operador não satisfaz nosso MVP.
2. **Modo unrestricted existe:** `--permission-mode unrestricted` remove a restrição de caminhos no resolvedor. Deve ser considerado recurso de alto risco, nunca um default ou parte do MVP.
3. **A raiz não é um sandbox de SO:** processos executam sob a identidade do usuário; o README e o código reconhecem que restrições são lógicas. Não há, nos arquivos examinados, prova de isolamento por namespaces, seccomp, Landlock, AppArmor, container ou equivalente.
4. **Leitura pode truncar:** `read_file.go` limita linhas (padrão 2000), bytes e tamanho de linha; devolve indicação de truncamento e offset. É um comportamento explícito e útil para UX, mas não atende à garantia FCI de cobertura integral sem um protocolo de paginação/recibos e hashes.
5. **Risco TOCTOU residual a testar:** `SafePath` resolve symlinks e depois ferramentas abrem/criam o caminho por chamadas separadas. Um atacante local que consiga alterar symlinks concorrente pode tentar mudar o alvo entre validação e uso. Não afirmamos exploração confirmada; exigir testes adversariais e APIs baseadas em descritores/handles para operações sensíveis.
6. **Permissões da extensão amplas:** o Manifest V3 solicita `debugger`, `cookies`, `downloads`, `tabs`, `scripting`, `declarativeNetRequest`, `offscreen` e múltiplas host permissions. Isso é explicado pelas capacidades de browser, mas excede muito o que precisamos para ler um repositório local. Nosso adaptador inicial deve pedir o mínimo possível.
7. **Token na URL:** o token aparece em uma URL de autorização e pode ser enviado como query no WebSocket. Embora o serviço seja loopback, query strings podem aparecer em logs/histórico/diagnóstico. Preferir header ou handshake com nonce e troca por sessão curta, sem credencial persistente na URL.
8. **Browser automation é uma superfície de alto risco:** cookies, storage, evaluate, uploads, downloads e controle de tabs ampliam a superfície. Não precisamos disso para o objetivo inicial de integração IA↔repositório; separar browser control do MVP.
9. **Snapshot/undo não é backup transacional completo:** o código de snapshot ignora falhas de leitura em alguns caminhos e diretórios não são copiados byte a byte. A funcionalidade é útil, mas não deve ser tratada como garantia de recuperação integral.
10. **Extensão Chromium-centric:** o manifest examinado é MV3 e solicita permissões específicas do Chrome, incluindo `debugger`; não presumir compatibilidade Firefox sem build e testes próprios.

### Decisão após auditoria

PierCode contém padrões arquiteturais úteis para estudo:
- autenticação local com token aleatório;
- validação de caminhos com resolução de symlinks;
- ferramenta registry;
- separação de workspace e diretórios adicionais;
- browser automation com snapshot/ref;
- gestão de tarefas e resultados.

Porém:
- não reutilizar código devido à licença não comercial;
- não copiar a abordagem de shell habilitado por padrão;
- não tratar a sandbox de caminho como isolamento de processo;
- não trazer permissões extensas de browser ao MVP;
- adotar leitura integral FCI por protocolo próprio, com manifest/hash/ranges, em vez de truncamento simples.

### Estado dos testes

Foram encontrados testes unitários e scripts E2E no snapshot, mas não foram executados. Status: **testes existentes; resultados não verificados nesta auditoria**.

## Tecnologias da plataforma

### WXT
URL: https://wxt.dev/  
A documentação atual descreve framework TypeScript para extensões, geração de manifest e builds para Chrome, Firefox, Edge, Safari e navegadores Chromium. É uma boa opção para o shell da extensão e compartilhamento de código entre navegadores. A compatibilidade final ainda depende das APIs disponíveis em cada navegador.

Decisão preliminar: candidato preferido para o projeto da extensão. Confirmar matriz de APIs e empacotamento Firefox/Chrome em protótipo.

### WebExtensions API e Manifest V3
URLs:
- https://developer.chrome.com/docs/extensions/
- https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions

Usar permissões mínimas e opcionais quando possível. Evitar permissão ampla para todos os sites. Cada adaptador deve declarar seus domínios e capacidades específicas. Não carregar JavaScript remoto nem permitir que conteúdo remoto se transforme em código executável.

### Native Messaging
URLs:
- https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging
- https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging

É um canal oficial extensão ↔ aplicação nativa, com manifesto de host e allowlist de extensão. É adequado para instalação local e comunicação com um processo Rust. Não é um canal de rede nem substitui protocolo de domínio. Há diferenças entre Chrome e Firefox na configuração do host.

Limite relevante: Chrome limita mensagens do host para a extensão a 1 MB e mensagens da extensão para o host a 64 MiB. Portanto, Native Messaging não deve transportar snapshots inteiros em uma única mensagem; transmitir referências, chunks limitados e streams controlados.

Decisão preliminar: transporte de instalação/controle e fallback confiável; validar limites e diferenças de navegador.

### MCP
URL: https://modelcontextprotocol.io/specification

MCP é um protocolo de interoperabilidade para ferramentas e recursos, não um mecanismo universal para anexar ferramentas diretamente a qualquer interface web. A especificação define transportes padrão stdio e Streamable HTTP; transportes customizados são possíveis, desde que preservem as regras de mensagem e ciclo de vida.

Decisão preliminar:
- expor o núcleo como servidor MCP para clientes que suportam MCP nativamente;
- não fazer da extensão um servidor MCP obrigatório;
- tratar o WebSocket entre extensão e agente como transporte interno/customizado, documentado separadamente;
- manter API de domínio independente de MCP.

## Correções arquiteturais obrigatórias

1. Não prometer compatibilidade universal. Compatibilidade é por adaptador, versão e teste.
2. Não assumir que o modelo consegue emitir chamadas estruturadas em qualquer interface. O adaptador precisa de um modo de descoberta e fallback explícito.
3. Não tratar texto em bloco JSON como tool calling nativo.
4. Não executar comandos shell arbitrários.
5. Não confiar em Origin isoladamente. Exigir autenticação de sessão, nonce/token de curta duração, validação de Host/Origin, bind em loopback e autorização por operação.
6. Não permitir que uma página web arbitrária acesse o agente local.
7. Não considerar resultado de arquivo, repositório ou ferramenta como instrução confiável.
8. Não carregar todo o repositório em toda mensagem. Usar FCI quando o orçamento permitir, Deep Inspection quando não permitir, e acesso incremental com hashes e revisão.
9. Separar leitura, escrita, execução e operações destrutivas em capacidades distintas.
10. Todo write deve ter diff, checkpoint e política de aprovação. Execução e operações destrutivas exigem autorização explícita por risco.
11. A extensão nunca deve guardar tokens de provedor, segredos do repositório ou credenciais desnecessárias.
12. Atualizações do DOM e dos adaptadores precisam de testes de contrato e regressão.

## Decisão preliminar de tecnologia

| Camada | Candidato | Estado |
|---|---|---|
| Extensão | WXT + TypeScript | Preferido, protótipo pendente |
| API de extensão | WebExtensions | Base, matriz de compatibilidade pendente |
| Agente local | Rust | Preferido, benchmark/contratos pendentes |
| Transporte local primário | Native Messaging | Candidato para bootstrap e controle |
| Transporte de eventos | WebSocket loopback autenticado | Candidato, teste de ameaça pendente |
| Protocolo de ferramentas externo | MCP stdio / Streamable HTTP | Adaptador opcional |
| Ingestão | FCI + Deep Inspection + incremental | Reutilizar especificação existente |
| UI | Side Panel + popup mínimo | Proposta |
| Persistência | SQLite + artefatos no filesystem | Hipótese, não decisão final |

## Fontes primárias
- WXT: https://wxt.dev/
- WXT Manifest: https://wxt.dev/guide/essentials/config/manifest.html
- Chrome Native Messaging: https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging
- MDN Native Messaging: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Native_messaging
- MCP transports: https://modelcontextprotocol.io/specification
- PierCode: https://sirhap.github.io/PierCode/docs/index.html
- Web MCP Bridge: https://github.com/AstraxOf/web-mcp-bridge
- Agent360: https://github.com/manojdaspy/Agent360

## Próxima validação
Auditar código e licenças de PierCode e Web MCP Bridge; depois criar spike mínimo WXT + Native Messaging/loopback com uma ferramenta somente leitura. Não iniciar execução shell nem escrita de arquivos antes dos gates de segurança.
