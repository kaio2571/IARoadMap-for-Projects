# IA Roadmap — Firefox Prompt Injector

**Versão:** 0.3.1  
**Estado:** MVP funcional em código; homologação física no Firefox e inserção na interface real do ChatGPT ainda pendentes.  
**Plataforma inicial:** Firefox Desktop 128+  
**Integração inicial:** chatgpt.com e chat.openai.com

Esta é uma WebExtension Manifest V3 nativa, sem etapa de compilação e sem dependências de runtime. A decisão reduz a superfície de instalação e permite carregar diretamente a pasta no Firefox. WXT/TypeScript poderá ser adotado posteriormente se a expansão do produto justificar o pipeline de build.

## Funcionalidades implementadas

- Clique no ícone da extensão com uma solicitação escrita no composer do ChatGPT: o popup lê apenas o rascunho atual, classifica a intenção e injeta automaticamente até três entradas pertinentes.
- O classificador local é determinístico: usa normalização sem acentos, variações simples e sinônimos de intenção, com pesos para título, tags, palavras-chave, descrição e finalidade. Não envia o prompt para um serviço externo de classificação.
- A mensagem original é preservada como seção final do pacote. Antes de substituir o composer, a extensão verifica se o texto não mudou durante a análise.
- O painel informa quais regras foram escolhidas e o estado editorial de cada uma; a seleção manual permanece disponível em uma área avançada opcional.
- Popup com pesquisa manual por título, descrição, tags e palavras-chave.
- Filtros por categoria e tipo.
- Entradas approved visíveis por padrão; draft somente após opt-in explícito.
- Seleção múltipla e persistência das preferências em browser.storage.local.
- Catálogo carregado de uma revisão Git imutável: o SHA atual de main é obtido pela API do GitHub e usado para buscar knowledge/catalog.json e seus arquivos.
- Validação estrutural dos metadados e SHA-256 do Markdown antes de uso.
- Cache local de snapshot e conteúdos, com fallback para o último snapshot íntegro quando a rede falha.
- Prompt Engine determinístico, com origem, revisão, IDs, hashes e limite de caracteres.
- Nenhum truncamento silencioso: excesso de orçamento bloqueia a composição.
- Prévia, cópia manual e inserção solicitada pelo usuário na caixa de mensagem do ChatGPT.
- Verificação pós-inserção com fallback manual.
- A extensão nunca clica em Enviar, nunca captura o histórico da conversa e não carrega código remoto.

## Instalação temporária para desenvolvimento

1. Obtenha o repositório e use a branch que contém esta implementação.
2. No Firefox, abra about:debugging#/runtime/this-firefox.
3. Clique em **Carregar extensão temporária…**.
4. Selecione **extension/manifest.json**.
5. Abra https://chatgpt.com/, recarregue a aba se ela já estava aberta e clique no botão da extensão.

A instalação temporária é removida quando o Firefox reinicia. Para instalação permanente em Firefox estável, o pacote precisa ser assinado pela Mozilla/AMO ou distribuído por um canal administrado que aceite a assinatura aplicável. O workflow publica um pacote de build como artefato; ele não assina nem publica automaticamente a extensão.

## Primeiro uso

O catálogo atual do repositório contém cinco entradas em estado draft e nenhuma entrada aprovada. Por integridade editorial, elas ficam ocultas por padrão.

Para usar o fluxo automático:
1. Escreva sua solicitação no composer do ChatGPT, sem enviá-la.
2. Clique no ícone da extensão. Ao abrir, ela analisa o texto atual, seleciona as regras com melhor correspondência, verifica os hashes e substitui o rascunho pelo pacote contextual mais a solicitação original.
3. Confira as regras indicadas no painel e revise a mensagem no composer.
4. Envie manualmente quando estiver satisfeito.

A busca e seleção manuais ficam disponíveis em **Busca e seleção manual (opcional)**. O botão **Reanalisar e injetar** permite repetir o processo enquanto o popup está aberto. O atalho **Alt+Shift+I** continua disponível para inserir a seleção manual salva.

Rascunhos são claramente identificados no pacote e não devem ser tratados como conhecimento aprovado.

## Sincronização e persistência

- A extensão verifica a revisão atual de main no primeiro carregamento e, depois, no máximo uma vez a cada seis horas, salvo atualização manual.
- O conteúdo remoto é solicitado em uma revisão fixada por SHA, não em uma branch mutável.
- Conteúdos Markdown são armazenados após verificação do hash esperado no catálogo.
- Falhas de rede permitem usar o último snapshot íntegro armazenado.
- Uma atualização inválida não substitui o snapshot íntegro anterior.
- Preferências, filtros e IDs selecionados são mantidos em browser.storage.local.
- Um background event page sincroniza o catálogo na instalação/inicialização e em intervalo de seis horas enquanto o Firefox está aberto; alarmes são recriados a cada sessão.
- A prévia é reconstruída automaticamente ao alterar a seleção ou o orçamento, e também é restaurada ao reabrir o popup.
- O atalho **Alt+Shift+I** compõe a seleção persistida e tenta inseri-la na caixa de mensagem da aba ativa, sem abrir o popup.
- Cache e configurações são locais ao perfil do Firefox e são removidos quando a extensão é desinstalada.

## Permissões

- storage: persistir catálogo, cache e preferências locais.
- activeTab: limitar ações iniciadas pelo usuário à aba atual.
- clipboardWrite: permitir cópia explícita do pacote.
- alarms: agendar atualização do catálogo em segundo plano a cada seis horas.
- Hosts do GitHub: consultar revisão, catálogo e Markdown.
- Hosts do ChatGPT: disponibilizar o adaptador somente nas duas origens declaradas.

A declaração Firefox data_collection_permissions.required: ["none"] reflete que a extensão não coleta conversas nem envia telemetria ao mantenedor. O contexto selecionado só é inserido na plataforma de destino após ação explícita do usuário.

## Testes

Requer Node.js 20 ou superior:

    npm test

A suíte cobre validação de catálogo, caminhos e hashes, cache e fallback, pesquisa determinística, filtros, proteção contra rascunhos, composição, limite de caracteres, allowlist de host e ausência de envio automático.

A CI adicional executa web-ext lint e cria um pacote de distribuição não assinado.

## Limitações conhecidas

- O adaptador depende do DOM visível do ChatGPT. Mudanças no composer podem exigir atualização dos seletores.
- A verificação de inserção comprova que o texto esperado aparece no editor; ela não prova que o site o persistiu nem que será aceito pelo backend do ChatGPT.
- A homologação com navegador real, teclado, leitor de tela, instalação permanente e publicação AMO ainda não foi executada.
- O catálogo atual tem cinco rascunhos e nenhuma entrada aprovada. A análise automática pode sugerir esses itens como candidatas, mas só os injeta após ativar **Permitir regras experimentais (rascunhos)**. A extensão não promove drafts a approved.
- O classificador é lexical ponderado com aliases de intenção, não um modelo semântico nem um sistema de embeddings. O vocabulário inclui intenções de treinamento/orientação de agentes, aplicação de regras do roadmap e avaliação de melhorias, com teste de regressão para a solicitação que revelou o falso negativo. Paráfrases fora do vocabulário ainda podem não ser reconhecidas; sem correspondência forte, não há injeção forçada.
- A injeção fornece orientação contextual para a solicitação atual; não atualiza pesos nem realiza fine-tuning do modelo.
- A extensão lê somente o texto atual do composer após a abertura explícita do injetor; não lê o histórico nem mensagens anteriores.
- Antes da substituição, compara o texto atual ao snapshot lido. Se o prompt foi editado durante a análise, a operação é cancelada sem sobrescrever a edição.
- A sincronização em segundo plano depende de o Firefox estar aberto; alarmes não acordam o computador nem executam com o navegador encerrado. A instalação temporária continua sendo removida após reiniciar o Firefox.
- O atalho e a análise automática dependem de o adaptador estar carregado na aba; páginas já abertas antes da instalação podem exigir recarga.
- A inserção altera somente o rascunho atual do composer, acrescentando as regras e a solicitação original. Não envia a mensagem nem altera conversas já enviadas.
- A licença principal do repositório permanece indefinida. Não se presume uma licença GPL-3.0 nem direitos sobre marcas ou ativos de terceiros.

## Referências

- Arquitetura do Prompt Injector: ../architecture/knowledge-repository-prompt-injector.md
- Roadmap de implementação: ../roadmap/knowledge-repository-prompt-injector.md
- MDN — Manifest V3: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json
- MDN — content scripts: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Content_scripts
- MDN — armazenamento local: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/storage/local
