# IA Roadmap — Firefox Prompt Injector

**Versão:** 0.4.0  
**Estado:** MVP funcional em código; homologação física no Firefox e inserção na interface real do ChatGPT ainda pendentes.  
**Plataforma inicial:** Firefox Desktop 128+  
**Integração inicial:** chatgpt.com e chat.openai.com

Esta é uma WebExtension Manifest V3 nativa, sem etapa de compilação e sem dependências de runtime. A decisão reduz a superfície de instalação e permite carregar diretamente a pasta no Firefox. WXT/TypeScript poderá ser adotado posteriormente se a expansão do produto justificar o pipeline de build.

## Funcionalidades implementadas

- Clique no ícone da extensão com uma solicitação escrita no composer do ChatGPT: o popup lê apenas o rascunho atual, classifica as facetas, recupera cartões pertinentes e prepara um USER_PREAMBLE revisável.
- O **IA Roadmap Agent** executa um MLP local com oito saídas multilabel (1024 características hash (palavras, bigramas e subpalavras) → 32 unidades ocultas → 8 facetas), treinado por exatamente 3.000 atualizações Adam sobre um corpus curado e sintético derivado dos contratos do repositório.
- O runtime do agente é JavaScript local no Firefox: classifica facetas, recupera cartões de regras com proveniência e monta o contexto. Nenhum serviço externo recebe o prompt para classificação.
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

O catálogo de seleção manual contém cinco entradas `draft` e nenhuma entrada `approved`. A opção de incluir rascunhos afeta somente esse seletor manual.

O agente usa uma base local separada com cartões de referência derivados dos contratos canônicos do IA Roadmap, pinados ao commit `8a186159fd84537224e14602595cf66b5486eacb`. Esses cartões exibem o status de cada fonte e operam em modo `REFERENCE_ONLY`; não são um manifesto de políticas assinado por trust store.

Para gerar o agente em ambiente de desenvolvimento, entre na pasta `extension/` e execute:

    npm run agent:train
    npm test

O treinamento produz `agent/model.json` e `agent/training-report.json`. A CI executa as 3.000 atualizações antes dos testes e do empacotamento; ambos os arquivos gerados entram no pacote Firefox e o relatório é publicado como artefato separado.

Para usar o agente:
1. Instale o pacote de CI que contém o modelo treinado; a pasta fonte exige executar `npm run agent:train` antes de carregar a extensão.
2. Escreva sua solicitação no composer do ChatGPT, sem enviá-la.
3. Clique no ícone da extensão. O agente local classifica a tarefa em facetas, recupera os cartões pertinentes, verifica os hashes do modelo/base e substitui o rascunho pelo contexto mais a solicitação original.
4. Confira as facetas, os cartões e a proveniência apresentados no painel; revise a mensagem no composer.
5. Envie manualmente quando estiver satisfeito.

A busca e seleção manuais ficam disponíveis em **Busca e seleção manual (opcional)**. O botão **Reanalisar e injetar** permite repetir a operação. O atalho **Alt+Shift+I** continua disponível para inserir a seleção manual salva.

Os cartões são referências de orientação. As fontes propostas ou especificadas não passam a ser políticas aprovadas por serem incluídas no agente.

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
- O pacote do modelo é gerado no build por `npm run agent:train`; carregar a pasta fonte sem executar o treino deixa o modelo indisponível.
- A verificação de inserção comprova que o texto esperado aparece no editor; ela não prova que o site o persistiu nem que será aceito pelo backend do ChatGPT.
- A homologação com navegador real, teclado, leitor de tela, instalação permanente e publicação AMO ainda não foi executada.
- O catálogo atual tem cinco rascunhos e nenhuma entrada aprovada. A análise automática pode sugerir esses itens como candidatas, mas só os injeta após ativar **Permitir regras experimentais (rascunhos)**. A extensão não promove drafts a approved.
- O MLP é um roteador multilabel para oito famílias de regras. Não implementa todo o DISS, não faz calibração de confiança e seus scores sigmoid são brutos, não probabilidades.
- O agente é um roteador especializado, não um LLM generativo: não produz respostas livres, não executa ferramentas, não altera pesos durante a utilização e não realiza fine-tuning do modelo remoto.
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


## Agente interno — arquitetura e validação

- **Policy Router:** MLP local com 1024 características hash de palavras, bigramas e subpalavras de 3–5 caracteres, 32 unidades ocultas e oito saídas multilabel.
- **Policy Context Retriever:** recupera cartões das famílias selecionadas e sempre inclui os limites de autoridade e confiança.
- **Prompt Assembler:** produz um USER_PREAMBLE com tarefa original, regras, caminhos de fonte, status, commit, versão do modelo e digest. Não envia a mensagem.
- **Treinamento:** exatamente 3.000 atualizações do otimizador Adam, com splits train/validation/test separados. O limiar de seleção é escolhido por grid search no split de validação; o split de teste não participa do ajuste. A CI gera pesos e relatório em cada build.
- **Dataset:** corpus curado e sintético, pinado ao commit `8a186159fd84537224e14602595cf66b5486eacb`; não contém telemetria nem conversas de usuários.
- **Proveniência:** cada cartão identifica caminho, seção e status da fonte (contrato operacional, especificação ou proposta).
- **Autoridade:** `REFERENCE_ONLY`. As fontes ainda não constituem manifesto de políticas aprovado e assinado por uma trust store. O modelo não promove documentos a política aprovada.

**Limites:** os scores não são calibrados; o corpus ainda é pequeno e sintético; o agente classifica e recupera regras, mas não gera texto livre, executa ferramentas, altera pesos no runtime ou substitui um LLM. A injeção permanece no canal de usuário e precisa ser revisada antes do envio.

