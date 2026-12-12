# IA Roadmap — Firefox Prompt Injector

**Versão:** 0.2.0  
**Estado:** MVP funcional em código; homologação física no Firefox e inserção na interface real do ChatGPT ainda pendentes.  
**Plataforma inicial:** Firefox Desktop 128+  
**Integração inicial:** chatgpt.com e chat.openai.com

Esta é uma WebExtension Manifest V3 nativa, sem etapa de compilação e sem dependências de runtime. A decisão reduz a superfície de instalação e permite carregar diretamente a pasta no Firefox. WXT/TypeScript poderá ser adotado posteriormente se a expansão do produto justificar o pipeline de build.

## Funcionalidades implementadas

- Popup com pesquisa por título, descrição, tags e palavras-chave.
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

Para testar o fluxo:
1. Abra **Incluir rascunhos**.
2. Pesquise e selecione uma ou mais entradas; a prévia é montada automaticamente.
3. Confira o conteúdo, revisão e SHA-256.
4. Clique em **Inserir no ChatGPT**, use **Copiar contexto** ou pressione **Alt+Shift+I** para inserir a seleção salva na aba ativa.
5. Revise a mensagem na caixa de composição e envie manualmente.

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
- O catálogo tem cinco rascunhos; o produto não deve tratá-los como conteúdo aprovado.
- A sincronização em segundo plano depende de o Firefox estar aberto; alarmes não acordam o computador nem executam com o navegador encerrado. A instalação temporária continua sendo removida após reiniciar o Firefox.
- O atalho depende de o adaptador de conteúdo estar carregado na aba; páginas já abertas antes da instalação podem exigir recarga.
- A licença principal do repositório permanece indefinida. Não se presume uma licença GPL-3.0 nem direitos sobre marcas ou ativos de terceiros.

## Referências

- Arquitetura do Prompt Injector: ../architecture/knowledge-repository-prompt-injector.md
- Roadmap de implementação: ../roadmap/knowledge-repository-prompt-injector.md
- MDN — Manifest V3: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json
- MDN — content scripts: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Content_scripts
- MDN — armazenamento local: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/storage/local
