# Arquitetura — Knowledge Repository & Universal Prompt Injector

- Versão: 2.1
- Status: especificação para prototipação; o fluxo popup de ação única está em implementação.
- ADR de referência: ADR-0005.
- Objetivo: distribuir conhecimento padronizado para IAs usadas em interfaces web, por meio de um Prompt Engine e de adaptadores de navegador.

## 1. Limites do produto

O sistema não é um modelo de linguagem, não treina modelos, não acessa pesos/KV cache/prompts ocultos e não controla a hierarquia interna de instruções dos provedores.

A extensão entrega conteúdo ao composer visível da interface. Esse conteúdo é uma mensagem de usuário. A aplicação deve apresentar essa limitação claramente.

## 2. Componentes e responsabilidades

### 2.1 Knowledge Repository

Fonte canônica no GitHub. Contém:
- catálogo de entradas;
- conteúdo em Markdown;
- categorias e taxonomia;
- schemas;
- fontes e proveniência;
- changelog e revisão publicada.

Não contém código executável para a extensão. Entradas são dados.

### 2.2 Catalog Loader

Responsável por:
- obter catálogo e conteúdo da revisão selecionada;
- validar schema e versão;
- validar tamanho, IDs e referências;
- calcular SHA-256 dos arquivos;
- validar digest do catálogo;
- construir snapshot local imutável;
- rejeitar pacotes incompletos ou inconsistentes.

O loader não executa conteúdo recebido. A revisão e os hashes devem ser registrados no pacote final.

A leitura remota deve ocorrer em contexto privilegiado da extensão (service worker/background ou página da extensão), não no content script injetado na página da IA. Em Chromium, fetch cross-origin do service worker exige host permission para o domínio remoto; no Firefox, host permissions também controlam fetches cross-origin da extensão. Solicitar host permissions opcionais quando possível e ativá-las somente quando o usuário habilitar sincronização. O content script fica restrito à interação com o DOM visível da plataforma.

### 2.3 Knowledge Selector

Pipeline inicial:
1. aplicar filtro de categoria;
2. aplicar filtro de finalidade/tipo;
3. normalizar consulta (Unicode NFC e case-fold);
4. pesquisar título, descrição, keywords e tags;
5. calcular ranking lexical determinístico;
6. aplicar filtros de estado e compatibilidade;
7. apresentar resultados e permitir seleção explícita.

A busca lexical é baseline. Embeddings e recuperação semântica ficam fora do MVP até que corpus e consultas reais revelem falhas mensuráveis.

### 2.4 Prompt Engine

Entrada:
- revisão do catálogo;
- IDs das entradas selecionadas;
- perfil de composição;
- idioma;
- pergunta/tarefa do usuário;
- orçamento máximo de caracteres/tokens, quando conhecido.

Saída:
- conteúdo montado;
- IDs incluídos e excluídos;
- ordem de composição;
- revisão do catálogo;
- hashes das fontes;
- modo de entrega;
- estimativa de tamanho;
- avisos e motivo de incompletude.

Requisitos:
- ordenação determinística;
- deduplicação por ID;
- preservação integral de blocos obrigatórios;
- omissão explícita de opcionais;
- nunca truncar silenciosamente;
- escapar delimitadores e separar claramente conteúdo de referência;
- não tratar texto recuperado como política de segurança;
- permitir prévia e edição pelo usuário.

### 2.5 Browser Prompt Injector

Além do fluxo manual, o adaptador pode operar em **modo de complementação progressiva**:

- observar somente eventos de edição no composer dos hosts permitidos;
- aguardar debounce (900 ms no primeiro protótipo) antes de classificar o rascunho com o roteador local;
- abster-se quando a tarefa estiver fora do escopo ou não houver facetas suficientes;
- recuperar `AGENTS.md` e documentos direcionados pelas facetas/sinais da tarefa, todos da mesma revisão Git imutável;
- validar o pacote e seu digest antes de atualizar o composer;
- delimitar o contexto gerenciado e preservar a solicitação original em seção própria;
- substituir o bloco gerenciado anterior, sem acumular cópias;
- suspender a atualização quando o cursor não estiver no fim do composer, para não deslocar edições intermediárias;
- nunca ler o histórico, enviar mensagens ou operar fora dos hosts permitidos;
- oferecer preferência persistente para desativar o modo progressivo.

O modo progressivo usa orçamento próprio de 60.000 caracteres e recuperação documental direcionada. O botão manual continua disponível para a composição integral do conjunto indexado. Falha ao confirmar o snapshot atual deve suspender a inserção automática; não se deve usar silenciosamente uma revisão desatualizada.

### 2.5.1 Fluxo manual e painel de controle

Interface da extensão:
- popup com um único botão primário para executar o fluxo completo após clique explícito;
- carregamento e verificação do agente no início da sessão do popup, sem ler o composer nessa etapa;
- seleção automática de regras pelo agente;
- pesquisa/seleção do catálogo disponível como complemento opcional;
- preview integral, indicação de versão, fontes, revisão e digest;
- fallback manual por seleção da prévia quando a inserção verificada falhar;
- feedback de sucesso, abstenção, falha e estado do catálogo.

A ação primária lê o rascunho, classifica a tarefa, recupera regras, monta o pacote, verifica integridade e tenta substituir o composer numa única operação. A extensão não envia a mensagem e não clica no botão de envio. O usuário controla o envio.

### 2.6 Platform Adapter

Contrato lógico:
- `detectPlatform()`
- `detectComposer()`
- `insertText(text)`
- `verifyInsertedText(expected)`
- `reportCapabilities()`
- `disable(reason)`

Cada adaptador declara:
- host/domínios suportados;
- navegador e versões testados;
- estratégia DOM;
- tipos de composer suportados;
- limites conhecidos;
- política de ativação;
- testes de contrato;
- fallback.

A detecção não deve depender exclusivamente de título da página ou texto superficial. Não usar APIs privadas não documentadas.

## 3. Estrutura canônica de dados

Estrutura proposta:

```text
knowledge/
  catalog.json
  schemas/
    catalog.schema.json
    entry.schema.json
    source.schema.json
  categories/
    general.json
  entries/
    answers/
    prompts/
    procedures/
  sources/
    registry.json
  CHANGELOG.md
```

O conteúdo de cada entrada pode ficar em arquivo Markdown separado. O catálogo guarda metadados e caminho relativo, nunca HTML ou JavaScript executável.

### 3.1 Catálogo — contrato conceitual

```json
{
  "schema_version": "1.0",
  "catalog_version": "0.1.0",
  "published_at": "2026-11-29T00:00:00Z",
  "entries": [
    {
      "id": "answer.example",
      "type": "answer",
      "title": "Título",
      "description": "Descrição curta",
      "category": "general",
      "tags": ["exemplo"],
      "keywords": ["termo", "sinônimo"],
      "purpose": ["reference", "response"],
      "content_path": "knowledge/entries/answers/example.md",
      "content_sha256": "hex",
      "status": "approved",
      "language": "pt-BR",
      "sources": ["source.example"],
      "verified_at": "2026-11-29",
      "limitations": []
    }
  ]
}
```

### 3.2 Tipos de entrada

- `answer`: resposta padronizada.
- `instruction`: instrução de uso/contextualização.
- `prompt`: modelo reutilizável de solicitação.
- `procedure`: procedimento sequencial.
- `reference`: informação factual ou explicativa.

### 3.3 Estado

- `draft`: não aprovada para uso padrão.
- `approved`: disponível para seleção.
- `deprecated`: substituída; não selecionada por padrão.
- `withdrawn`: retirada por erro, risco ou invalidade.

Uma entrada aprovada não se torna automaticamente verdadeira: sua proveniência, data de verificação e limitações devem ser visíveis.

## 4. Prompt Package

O pacote final deve conter:
- versão do schema;
- versão do catálogo;
- revisão Git imutável do snapshot, fornecida pelo loader e não pelo próprio arquivo catalog.json;
- IDs e hashes das entradas;
- perfil de composição;
- idioma;
- modo de entrega;
- conteúdo final;
- tamanho/estimativa;
- avisos;
- digest do pacote.

Estrutura lógica:

```json
{
  "schema_version": "1.0",
  "catalog_revision": "commit-sha",
  "selected_entry_ids": ["answer.example"],
  "included_entry_ids": ["answer.example"],
  "excluded_entry_ids": [],
  "delivery_mode": "USER_PREAMBLE",
  "language": "pt-BR",
  "content": "Texto que será apresentado ao usuário...",
  "sources": [
    {"entry_id": "answer.example", "sha256": "hex"}
  ],
  "warnings": [],
  "complete": true,
  "package_sha256": "hex"
}
```

O hash do pacote deve ser calculado sobre serialização canônica definida no contrato. Não calcular hash sobre JSON cuja ordem de chaves ou normalização seja indefinida.

## 5. Composição do contexto

Ordem recomendada:
1. cabeçalho curto que identifica o pacote e sua revisão;
2. instruções de utilização do conteúdo;
3. referências selecionadas, cada uma identificada;
4. procedimento ou resposta padronizada;
5. tarefa/pergunta atual do usuário.

Não inserir instruções redundantes em cada entrada. Perfis de composição devem definir quais seções são obrigatórias e opcionais.

Se uma entrada obrigatória não puder ser carregada ou validada, a composição deve falhar. Se uma entrada opcional falhar, o pacote pode prosseguir somente se a omissão for indicada na prévia.

## 6. Atualização e cache

- O MVP consulta o repositório público em uma revisão imutável. A revisão Git (commit SHA) é metadado externo do snapshot de download, obtido da resposta/URL de conteúdo fixada; não é armazenada dentro do próprio catálogo, pois isso criaria uma referência circular ao hash do commit que contém o catálogo.

A estratégia de distribuição ainda precisa de um spike comparativo. Candidatos: arquivos estáticos em `raw.githubusercontent.com` fixados por commit; GitHub REST Contents API; ou bundle estático publicado via GitHub Pages. A API REST pública sem autenticação tem limite primário de 60 requisições por hora por IP, então não fazer uma requisição por entrada a cada abertura. Preferir bundle/catalogo consolidado, cache local e backoff em 403/429. GitHub Pages é público; nunca publicar dados privados ou segredos. Não assumir que uma resposta 304 reduz limite em acesso anônimo: a documentação do GitHub vincula essa isenção a solicitações condicionais devidamente autenticadas.
- Branches mutáveis não devem ser a única identidade do pacote publicado.
- Atualizações são verificadas e validadas antes de substituir o snapshot local.
- O snapshot anterior íntegro é mantido como last-known-good.
- Falha de rede permite usar cache íntegro com aviso de desatualização.
- Falha de integridade não permite fallback silencioso para conteúdo suspeito.
- O usuário pode ver a revisão local e solicitar atualização.
- Conteúdo e catálogo têm limites de tamanho e quantidade.

## 7. Extensão e permissões

Tecnologia candidata: WXT + TypeScript + WebExtensions API.

Princípios:
- permissões mínimas;
- preferir `activeTab` e injeção após ação do usuário;
- fetch remoto somente no contexto da extensão com host permission estrita; nunca delegar fetch cross-origin ao content script;
- evitar token pessoal GitHub embutido na extensão;
- não solicitar acesso ao histórico;
- não observar ou registrar conversas por padrão;
- não coletar texto da conversa para montar contexto sem ação explícita;
- não enviar automaticamente;
- não carregar JavaScript remoto;
- conteúdo do repositório não pode alterar código, permissões ou configuração da extensão.

A compatibilidade de Side Panel e APIs varia por navegador. A interface deve possuir fallback para popup e cópia manual.

## 8. Modos de entrega

- `USER_PREAMBLE`: inserir no campo de mensagem do usuário.
- `MANUAL`: copiar/exibir para inserção manual.
- `UNSUPPORTED`: nenhuma operação de inserção confiável.

Não usar `SYSTEM_CHANNEL` como promessa genérica. Somente documentar se uma integração oficial e autorizada oferecer canal real de instrução de sistema.

## 9. Falhas

- Catálogo inválido: rejeitar atualização; manter snapshot íntegro anterior com aviso.
- Hash divergente: rejeitar o arquivo/pacote.
- Entrada ausente: falhar se obrigatória; informar se opcional.
- Composer não detectado: MANUAL.
- Plataforma não reconhecida: UNSUPPORTED.
- DOM mudou: desativar adaptador até teste/atualização.
- Inserção parcial: reportar falha e não declarar sucesso.
- Verificação inconclusiva: oferecer cópia manual.
- Texto excede orçamento: pedir seleção/redução explícita; nunca cortar silenciosamente.

## 10. Segurança e ameaças

- Conteúdo malicioso no Markdown: renderizar como texto seguro; nunca interpretar HTML/JS.
- Prompt injection dentro de entrada: delimitar como conteúdo de referência e não permitir que altere permissões ou políticas do Injector.
- Catálogo adulterado: hash e revisão imutável; HTTPS não substitui integridade de conteúdo.
- Composer falso/hostile: allowlist de hosts e detecção conservadora.
- Vazamento de conversa: não coletar por padrão.
- Permissão excessiva: auditoria de manifest e testes de permissão.
- Dependência comprometida: lockfile, auditoria de dependências e build reproduzível quando possível.

## 11. Testes de aceitação

### Repository
1. schema válido é aceito;
2. schema inválido é rejeitado;
3. IDs duplicados são rejeitados;
4. path absoluto/traversal é rejeitado;
5. hash divergente é rejeitado;
6. arquivo ausente é reportado;
7. revisão imutável é preservada;
8. falha de rede permite cache íntegro com aviso;
9. corrupção não substitui last-known-good.

### Selector / Prompt Engine
1. consulta idêntica produz ranking idêntico;
2. filtros por categoria e finalidade funcionam;
3. entrada draft/deprecated não aparece por padrão;
4. duplicação de ID é removida;
5. entradas obrigatórias são preservadas;
6. orçamento insuficiente falha sem truncamento silencioso;
7. pacote idêntico produz mesmo digest;
8. fontes e revisões aparecem na prévia.

### Injector
1. adaptador reconhece apenas host permitido;
2. composer ausente leva a MANUAL;
3. texto inserido é verificado;
4. inserção parcial não é sucesso;
5. extensão nunca clica em enviar;
6. mudança de DOM desativa o adaptador;
7. usuário consegue copiar o conteúdo;
8. Firefox e Chromium têm resultados registrados separadamente.

## 12. Fora do MVP

- embeddings e vector database;
- modelo local/Ollama;
- agente local e filesystem broker;
- MCP obrigatório;
- automação de ferramentas da IA;
- captura automática de conversa;
- sincronização privada/autenticada;
- geração automática de conhecimento;
- escrita de respostas pelo modelo sem revisão;
- analytics de uso com conteúdo de conversas.

## 13. Gate de promoção

O MVP só pode ser declarado utilizável quando catálogo, schema, selector, prompt engine, preview, fallback manual e pelo menos um adaptador real tiverem testes aprovados e evidências registradas.

A segunda plataforma deve validar a independência dos adaptadores, não apenas repetir o primeiro teste com outro rótulo.

## 14. Fontes técnicas iniciais

- Chrome — segurança e cross-origin fetch: https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure
- Chrome — declaração de permissões: https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions
- MDN — host_permissions: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json/host_permissions
- GitHub — limites REST: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- GitHub — boas práticas e requisições condicionais: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- GitHub Pages — configuração da origem de publicação: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 15. Pesquisa de distribuição

- [Comparação de opções de distribuição do catálogo](../research/knowledge-distribution-options.md) — raw content fixado por commit, GitHub REST, GitHub Pages e bundle embutido.

## 16. Decisões pendentes

- Qual plataforma será o primeiro alvo real.
- Se o catálogo será publicado via GitHub Pages, raw content fixado por commit ou endpoint estático.
- Estratégia de versionamento semântico do catálogo.
- Limites iniciais de tamanho e orçamento de contexto.
- Política de assinatura além de SHA-256 e commit imutável.
- UX final entre Side Panel e popup por navegador.
- Licença do próprio projeto.
