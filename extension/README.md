# IA Roadmap — Firefox Prompt Injector

**Versão:** 0.9.2  
**Estado:** MVP funcional em código; geração e anexação progressiva de arquivos Markdown de contexto implementadas. Homologação física prolongada no Firefox/ChatGPT ainda pendente.  
**Plataforma inicial:** Firefox Desktop 128+  
**Integração inicial:** chatgpt.com e chat.openai.com

Esta é uma WebExtension Manifest V3 nativa, sem etapa de compilação e sem dependências de runtime. A decisão reduz a superfície de instalação e permite carregar diretamente a pasta no Firefox. WXT/TypeScript poderá ser adotado posteriormente se a expansão do produto justificar o pipeline de build.

## Funcionalidades implementadas

- O composer possui **anexação automática de contexto durante a digitação**, ativada por padrão e controlável no popup. Após 2,2 s sem edição, o roteador local classifica o rascunho, monta um arquivo Markdown com o conjunto integral de documentos indexados da `main` e uma cópia da solicitação, e anexa esse arquivo à conversa. O campo de mensagem permanece com o texto digitado pelo usuário. O popup mantém um único botão para o mesmo fluxo manual; abrir o popup não lê nem altera o composer.
- O **IA Roadmap Agent** executa um MLP local com nove saídas: oito facetas multilabel do Roadmap e uma cabeça `out_of_scope` para abstenção. A rede usa 1024 características de palavras, bigramas e subpalavras, com 32 unidades ocultas.
- **Fallback geral de regras:** resumo transversal empacotado em `agent/general-fallback-policy.md` (v1.0.0), entregue apenas quando o classificador/modelo não consegue selecionar regras confiáveis, o rascunho é muito curto para classificação ou o contexto especializado não pode ser montado. Esse caminho não substitui o contexto especializado quando ele funciona.
- O runtime do agente é JavaScript local no Firefox: classifica facetas, recupera cartões de regras com proveniência e monta o contexto. Nenhum serviço externo recebe o prompt para classificação.
- A solicitação original é preservada em uma seção delimitada dentro do arquivo anexado e continua no composer como texto normal. Antes de anexar, a extensão verifica se o texto não mudou durante a composição e confere o digest SHA-256 do arquivo. Quando o roteador se abstém, o modelo local não carrega/valida, o rascunho ainda tem menos de 12 caracteres após a pausa de digitação ou o contexto especializado não pode ser montado, a extensão anexa o resumo geral local de regras em vez de deixar a conversa sem contexto.
- O painel informa facetas, regras escolhidas, status das fontes, revisão e métricas do agente. A seleção manual do catálogo permanece recolhida e serve apenas para acrescentar referências complementares.
- Popup com pesquisa manual por título, descrição, tags e palavras-chave.
- Filtros por categoria e tipo.
- Entradas approved visíveis por padrão; draft somente após opt-in explícito.
- Seleção múltipla e persistência das preferências em browser.storage.local.
- A extensão acompanha o HEAD de `main` com polling de cinco minutos enquanto o Firefox está ativo e força uma nova conferência quando o usuário aciona a análise.
- A revisão e o Git tree são fixados por commit; os documentos técnicos são baixados da mesma revisão imutável e validados contra o Git blob SHA-1 e SHA-256.
- Tanto o fluxo automático quanto o botão manual empacotam o `AGENTS.md` e todos os documentos Markdown internos listados no índice canônico da seção 8 do `AGENTS.md`, além dos documentos complementares aplicáveis. Cada arquivo-fonte é recuperado integralmente e validado por Git blob SHA-1 e SHA-256; o pacote mantém uma única revisão imutável da `main`.
- A lista de documentos, a razão de inclusão, o status declarado, os hashes e a solicitação original são incluídos no arquivo Markdown anexado à conversa.
- Validação estrutural dos metadados e SHA-256 do Markdown do catálogo antes de uso.
- Cache local de snapshot e conteúdos, com fallback para o último snapshot íntegro quando a rede falha.
- Prompt Engine determinístico, com origem, revisão, IDs, hashes e limite de caracteres.
- Nenhum truncamento silencioso: o orçamento padrão do arquivo é de 2.000.000 caracteres e 10 MiB; excesso bloqueia a composição.
- Prévia integral do arquivo. Se o ChatGPT não expuser um campo de arquivo reconhecível ou a anexação não for confirmada, a extensão oferece um link para baixar o `.md` e anexá-lo manualmente.
- Verificação do nome do arquivo na prévia de anexos do composer e remoção apenas de versões anteriores geradas pela própria extensão.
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

O classificador continua sendo o modelo local `iaroadmap-policy-router` v2.4.0, treinado no snapshot `8a186159fd84537224e14602595cf66b5486eacb`. Isso não significa que o modelo seja retreinado a cada commit. Para cada tarefa, a extensão recupera todos os documentos indexados no `AGENTS.md` e os extras aplicáveis da `main` atual em uma revisão única e imutável. Os cartões locais servem ao roteamento; quando a documentação viva está disponível, seus corpos estáticos antigos não são reinjetados. O modo de autoridade continua `REFERENCE_ONLY`; não há manifesto assinado por trust store.

Para gerar o agente em ambiente de desenvolvimento, entre na pasta `extension/` e execute:

    npm run agent:train
    npm test

O treinamento monta deterministicamente um corpus de 1.000 solicitações variantes a partir de 250 cenários-base curados (180 monofaceta e 70 multidomínio). Os quatro enunciados de cada cenário permanecem no mesmo split, evitando que uma paráfrase do mesmo caso apareça simultaneamente em treino e teste. O corpus preserva os 231 casos-base da versão 0.2.0 e acrescenta 700 casos de treino, 148 de validação e 152 de teste (totais: 890/170/171). Esses exemplos são sintéticos e não representam tráfego real.

O treinamento executa 100.000 atualizações do otimizador Adam e 1.000 ciclos de refinamento. Durante a execução, registra checkpoints a cada 5.000 passos e seleciona os pesos com melhor macro-F1 no split de validação; o split de teste não participa dessa seleção. A cada 100 atualizações ocorre um ciclo de refinamento dirigido a um dos dez componentes: representação compartilhada, oito cabeças de faceta e cabeça `out_of_scope`. O método usa input dropout determinístico de 0,12 com renormalização, hard-example mining, label smoothing, cosine decay da taxa de aprendizado, weight decay e backtracking. A CI exige que pelo menos 80% dos 1.000 refinamentos sejam aceitos antes de permitir o empacotamento.

O treinamento produz `agent/model.json`, `agent/training-report.json` e `agent/training-corpus.generated.json`. O relatório inclui métricas por faceta, hashes do corpus-base e expandido, proveniência, contagens de cada split e histórico dos 1.000 ciclos. O runtime recusa modelos com versão ou corpus incompatíveis.

Para usar o agente:
1. Instale o pacote de CI que contém o modelo treinado; a pasta fonte exige executar `npm run agent:train` antes de carregar a extensão.
2. Abra uma conversa em `chatgpt.com` ou `chat.openai.com` e escreva sua solicitação no composer, sem enviá-la.
3. A complementação automática fica ativada por padrão: após uma pausa de aproximadamente 2,2 s, a extensão anexa um arquivo `.md` com os documentos integrais indexados e uma cópia da solicitação. O texto que você digitou permanece no campo de mensagem.
4. Para gerar/anexar manualmente, clique no ícone da extensão e acione **Analisar e anexar arquivo de contexto**. O fluxo é o mesmo; o popup mostra a prévia integral e disponibiliza download manual se a anexação não puder ser verificada.
5. Quando satisfeito, envie manualmente pela própria interface do ChatGPT.

A área recolhida **Conhecimento complementar (opcional)** permite pesquisar e selecionar entradas adicionais do catálogo. Quando houver seleção, o mesmo botão acrescenta essas entradas ao pacote, com revisão, IDs e hashes validados. A seleção não é necessária para executar o agente.

Se a anexação não puder ser confirmada, use o link de download apresentado no popup ou na página do ChatGPT e anexe o arquivo pelo menu `+` / `Adicionar fotos e arquivos`. O Injector nunca envia a mensagem.

Os cartões são referências de orientação. As fontes propostas ou especificadas não passam a ser políticas aprovadas por serem incluídas no agente.

## Sincronização e persistência

- A extensão consulta o HEAD de `main` a cada cinco minutos enquanto o Firefox está ativo; o popup também confere novamente o HEAD quando o usuário aciona a análise.
- O polling não é webhook: não há atualização instantânea garantida, e nenhuma atualização ocorre enquanto o Firefox está fechado ou sem rede.
- O commit SHA e o Git tree SHA identificam um snapshot imutável. Todos os documentos de um pacote vêm da mesma revisão.
- Cada documento é conferido pelo Git blob SHA-1 da árvore e por SHA-256 calculado localmente antes de entrar no pacote.
- O snapshot do roteador treinado permanece separado dos documentos técnicos vivos; atualizar a `main` atualiza o conhecimento recuperado, não retreina automaticamente os pesos do MLP.
- Falha ao confirmar o HEAD atual impede usar contexto especializado possivelmente desatualizado. Nessa situação, a extensão usa o resumo geral empacotado localmente; não rebaixa silenciosamente para documentos antigos.
- Preferências, filtros, IDs selecionados e cache verificado são mantidos em `browser.storage.local`.
- O background verifica a revisão na instalação/inicialização e por alarme de cinco minutos enquanto o Firefox está ativo; alarmes são recriados a cada sessão.
- A prévia integral é criada durante a ação manual; no modo automático, a extensão compõe e anexa o arquivo diretamente após o debounce.
- A seleção complementar e o limite de contexto são mantidos em `browser.storage.local`.
- Cache e configurações são locais ao perfil do Firefox e são removidos quando a extensão é desinstalada.

O arquivo anexado inclui integralmente o conjunto de documentos Markdown explicitamente indexados na seção 8 do `AGENTS.md` (30 documentos na revisão de referência desta implementação), o próprio `AGENTS.md`, documentos adicionais aplicáveis e a solicitação original. Isso não equivale a 100% de todos os arquivos Git-tracked: código, binários, dados e arquivos fora do índice não são enviados. O orçamento local do arquivo pode chegar a 2.000.000 caracteres e 10 MiB; cada fonte individual continua limitada a 512 KiB e o conjunto não é truncado silenciosamente. O ChatGPT aceita arquivos Markdown e texto e documenta limite de até 2 milhões de tokens por arquivo de texto/documento, sujeito a cotas de upload e conta. Caracteres não são uma medição exata de tokens.

A extensão entrega o material como arquivo anexado à mensagem do usuário. O arquivo não equivale a uma instrução `system`/`developer`, não altera a hierarquia do ChatGPT e não concede permissões. A aplicação do conteúdo continua sujeita às instruções superiores e à capacidade do modelo de processar anexos.

## Permissões

- storage: persistir catálogo, cache e preferências locais.
- activeTab: limitar ações iniciadas pelo usuário à aba atual.
- alarms: agendar verificação de `main` em segundo plano a cada cinco minutos enquanto o Firefox está ativo.
- scripting: executar somente a atribuição do arquivo no contexto `MAIN` da aba ChatGPT autorizada, após validar o remetente, o host permitido, o tamanho e o digest no background.
- Hosts do GitHub: consultar revisão, catálogo e Markdown.
- Hosts do ChatGPT: disponibilizar o adaptador somente nas duas origens declaradas.

A declaração Firefox data_collection_permissions.required: ["none"] reflete que a extensão não coleta histórico nem envia telemetria ao mantenedor. O rascunho é lido localmente somente para compor o arquivo e o pacote é anexado à conversa nos hosts permitidos quando a complementação automática está ativa ou quando o usuário inicia o fluxo manual.

## Testes

Requer Node.js 22 ou superior:

    npm test

A suíte cobre validação do catálogo, seleção e integridade dos documentos da main, hashes Git/SHA-256, árvores truncadas, cache, pesquisa determinística, filtros, proteção contra rascunhos, composição, limites de contexto, allowlist de host e ausência de envio automático.

A CI adicional executa web-ext lint e cria um pacote de distribuição não assinado. O popup mantém exatamente um botão de ação manual; a complementação progressiva é ativada pela preferência local persistida.

## Limitações conhecidas

- O arquivo é construído no mundo `MAIN` usando `browser.scripting.executeScript`, pois o input de arquivos pertence ao contexto da página. O background isolado valida origem, nome e digest antes de encaminhar conteúdo somente para `chatgpt.com` ou `chat.openai.com`.

- O adaptador depende do DOM visível do ChatGPT, inclusive do campo de seleção de arquivos e da prévia de anexos. Mudanças na interface podem exigir atualização dos seletores.
- O pacote do modelo é gerado no build por `npm run agent:train`; carregar a pasta fonte sem executar o treino deixa o modelo indisponível.
- A verificação da anexação comprova que o nome do arquivo aparece na prévia de anexos do composer; não comprova que o upload remoto terminou com sucesso nem que o backend aceitará o arquivo.
- A homologação com navegador real, teclado, leitor de tela, instalação permanente e publicação AMO ainda não foi executada.
- O catálogo atual tem cinco rascunhos e nenhuma entrada aprovada. Rascunhos ficam ocultos na seleção complementar por padrão; podem ser incluídos somente após opt-in explícito e permanecem identificados como não aprovados. Eles não alteram nem promovem a base de regras do agente.
- O MLP é um roteador multilabel para oito famílias de regras, com uma cabeça de abstenção fora do escopo. Não implementa todo o DISS, não faz calibração de confiança e seus scores sigmoid são brutos, não probabilidades.
- O resumo geral de contingência cobre as regras transversais do IA Roadmap, mas não substitui o texto integral de contratos especializados web, backend, segurança, AIVP, DISS ou ADRs. Ele é versionado junto à extensão; alterações futuras nessas normas podem exigir atualização do resumo.
- O agente é um roteador especializado, não um LLM generativo: não produz respostas livres, não executa ferramentas, não altera pesos durante a utilização e não realiza fine-tuning do modelo remoto.
- O modo automático observa somente eventos de edição do campo de mensagem nos hosts permitidos e processa localmente o rascunho atual após debounce de 2,2 s; não lê o histórico nem mensagens anteriores. Para evitar deslocar o cursor, a anexação progressiva ocorre quando a seleção/cursor está no final do composer.
- Antes da anexação e novamente após a prévia aparecer, compara o texto atual ao snapshot lido. Se o prompt foi editado durante a análise ou upload, a versão recém-criada é descartada, sem sobrescrever a edição.
- A sincronização em segundo plano depende de o Firefox estar aberto; alarmes não acordam o computador nem executam com o navegador encerrado. A instalação temporária continua sendo removida após reiniciar o Firefox.
- O adaptador depende de o content script estar carregado na aba; páginas já abertas antes da instalação podem exigir recarga. O agente não é executado ao abrir o popup: requer clique explícito.
- A anexação automática cria um arquivo novo com as regras e a solicitação; versões automáticas anteriores são removidas apenas quando identificadas pelo prefixo de nome próprio da extensão e por um controle de remoção dentro do composer. Arquivos anexados pelo usuário não são removidos. O campo de mensagem mantém o texto digitado. Não envia mensagens nem altera conversas já enviadas. Se a anexação automática não puder ser confirmada, a extensão oferece download manual.
- A licença principal do repositório permanece indefinida. Não se presume uma licença GPL-3.0 nem direitos sobre marcas ou ativos de terceiros.

## Referências

- Arquitetura do Prompt Injector: ../architecture/knowledge-repository-prompt-injector.md
- Roadmap de implementação: ../roadmap/knowledge-repository-prompt-injector.md
- MDN — Manifest V3: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json
- MDN — content scripts: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Content_scripts
- MDN — armazenamento local: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/storage/local


## Agente interno — arquitetura e validação

- **Policy Router:** MLP local com 1024 características hash de palavras, bigramas e subpalavras de 3–5 caracteres, 32 unidades ocultas e nove saídas (oito facetas + abstenção).
- **Policy Context Retriever:** no fluxo normal, seleciona automaticamente as famílias identificadas e anexa o conjunto integral de documentos da `main`. Em abstenção, falha do modelo ou impossibilidade de montar o contexto especializado, usa o resumo geral local v1.0.0; o texto original continua preservado. Entradas manuais, quando escolhidas, são adicionadas como referências complementares com proveniência.
- **Prompt Assembler:** produz um arquivo Markdown com tarefa original, regras, documentos da `main`, referências opcionais do catálogo, caminhos de fonte, status, commits, IDs e digests. O fluxo verifica a integridade, anexa o arquivo e preserva o prompt no composer; não envia a mensagem.
- **Treinamento:** 100.000 atualizações Adam, com refinamento a cada 100 passos (1.000 ciclos). O refinamento alterna entre dez componentes: representação compartilhada e nove cabeças. Usa hard-example mining, label smoothing de 0,04, weight decay de 0,0001, cosine decay e backtracking.
- **Critério de qualidade:** pelo menos 80% dos ciclos precisam demonstrar redução de perda no minibatch focado. A validação e o teste permanecem separados; o threshold é escolhido somente com o split de validação.
- **Dataset:** base v0.2.0 com 190 casos de treino, 22 de validação e 19 de teste, acrescida de 1.000 variações determinísticas derivadas de 250 cenários-base (180 monofaceta e 70 multidomínio); o corpus v0.3.0 final contém 890/170/171 casos nos splits. Os grupos-base não atravessam splits. Os exemplos são sintéticos, pinados à base `8a186159fd84537224e14602595cf66b5486eacb`, e não contêm telemetria nem conversas de usuários.
- **Proveniência:** cada cartão identifica caminho, seção e status da fonte (contrato operacional, especificação ou proposta).
- **Autoridade:** `REFERENCE_ONLY`. As fontes ainda não constituem manifesto de políticas aprovado e assinado por uma trust store. O modelo não promove documentos a política aprovada.

**Limites:** os scores não são calibrados; o corpus continua pequeno, curado e sintético. Os 1.000 refinamentos são ajustes supervisionados de pesos com backtracking, não reescrita autônoma do código-fonte. O agente classifica e recupera regras, mas não gera texto livre, executa ferramentas, altera pesos no runtime ou substitui um LLM.

