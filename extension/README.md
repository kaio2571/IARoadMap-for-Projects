# IA Roadmap — Firefox Prompt Injector

**Versão:** 0.8.0  
**Estado:** FCI v0.8.0 implementado em branch experimental; CI desta revisão e homologação física no Firefox/ChatGPT ainda pendentes.  
**Plataforma inicial:** Firefox Desktop 128+  
**Integração inicial:** chatgpt.com e chat.openai.com

Esta é uma WebExtension Manifest V3 nativa, sem etapa de compilação e sem dependências de runtime. A decisão reduz a superfície de instalação e permite carregar diretamente a pasta no Firefox. WXT/TypeScript poderá ser adotado posteriormente se a expansão do produto justificar o pipeline de build.

## Funcionalidades implementadas

- O popup possui um único botão primário de avanço e um botão secundário para cancelar a sessão. Ao iniciar, lê o rascunho atual, classifica a solicitação, monta o manifesto e tenta inserir o primeiro lote; depois exige envio e confirmação manuais entre lotes. Abrir o popup não lê nem altera o composer.
- O **IA Roadmap Agent** executa um MLP local com nove saídas: oito facetas multilabel do Roadmap e uma cabeça `out_of_scope` para abstenção. A rede usa 1024 características de palavras, bigramas e subpalavras, com 32 unidades ocultas.
- O runtime do agente é JavaScript local no Firefox: classifica facetas, recupera cartões de regras com proveniência e monta o contexto. Nenhum serviço externo recebe o prompt para classificação.
- A solicitação original fica fixada no checkpoint e só é anexada ao lote final. Antes da primeira substituição, a extensão verifica se o texto do composer não mudou durante a análise. Se a classificação for fora do escopo, não injeta nada.
- O painel informa facetas, regras escolhidas, status das fontes, revisão e métricas do agente. A seleção manual do catálogo permanece recolhida e serve apenas para acrescentar referências complementares.
- Popup com pesquisa manual por título, descrição, tags e palavras-chave.
- Filtros por categoria e tipo.
- Entradas approved visíveis por padrão; draft somente após opt-in explícito.
- Seleção múltipla e persistência das preferências em browser.storage.local.
- A extensão acompanha o HEAD de `main` com polling de cinco minutos enquanto o Firefox está ativo e força uma nova conferência quando o usuário aciona a análise.
- A revisão e o Git tree são fixados por commit; os documentos técnicos são baixados da mesma revisão imutável e validados contra o Git blob SHA-1 e SHA-256.
- O **Full Context Ingestion (FCI)** enumera todas as entradas Git-tracked do commit selecionado, não apenas os documentos Markdown do índice de `AGENTS.md`. O manifesto registra caminho, modo Git, tipo, tamanho, hash, codificação/estado de decodificação e motivo de exclusão.
- O archive `tar.gz` do snapshot é baixado uma vez por lote de uma revisão imutável e validado contra o Git tree, Git blob SHA-1 e SHA-256 de cada arquivo. Nenhum script do repositório é executado durante a ingestão.
- Arquivos UTF-8 textuais são incluídos integralmente; arquivos grandes são divididos em trechos determinísticos com offsets. SVG, JSON, HTML, CSS, JavaScript, Python, Markdown e outros textos legíveis não dependem do índice de documentação.
- Arquivos binários reconhecidos e blobs que não decodificam como UTF-8 têm seus bytes originais codificados em Base64 e incluídos em chunks, com Git blob SHA-1, SHA-256 original e SHA-256 da representação exportada. A concatenação dos chunks Base64 permite reconstruir os bytes exatos; isso não equivale a um anexo multimodal nem garante interpretação visual de imagens/fontes pela IA-alvo. Symlinks registram o destino lógico sem segui-lo; submódulos registram o commit externo; objetos Git LFS enviam apenas o pointer, não o objeto externo.
- Um scanner heurístico mascara padrões conhecidos de credenciais antes da exportação e registra quantas redações foram aplicadas. Não é um sistema DLP nem uma garantia de detecção de todos os segredos.
- Se o repositório couber no orçamento de um pacote, o modo é `FULL_CONTEXT`; caso contrário, `DEEP_INSPECTION` envia manifesto e conteúdo em lotes determinísticos, com o mesmo commit e digest do manifesto.
- O fluxo de lotes usa checkpoint local com a tarefa original, orçamento e seleção complementar fixados e metadados de progresso, mas não armazena o archive nem as cópias integrais dos arquivos no storage da extensão. A tarefa só acompanha o lote final.
- Cada lote é inserido no composer, mas só o usuário envia. Para avançar, o usuário confirma o envio e a extensão exige o composer vazio. Uma alteração da `main`, do manifesto ou do número de lotes interrompe a sequência para evitar mistura de snapshots.
- A lista de documentos, a razão de inclusão, o status declarado e os hashes são incluídos no pacote enviado ao composer.
- Validação estrutural dos metadados e SHA-256 do Markdown do catálogo antes de uso.
- Cache local da árvore Git e do estado do snapshot; o conteúdo do archive permanece em memória durante cada lote.
- Prompt Engine determinístico, com origem, revisão, manifesto, lote, cobertura, hashes e limite de caracteres por lote.
- Nenhum truncamento silencioso: excesso de orçamento bloqueia a composição.
- Prévia integral do pacote. Se a inserção falhar, a prévia permanece selecionável para cópia manual com Ctrl+A/Ctrl+C.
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

O classificador continua sendo o modelo local `iaroadmap-policy-router` v2.1.0, treinado no snapshot `8a186159fd84537224e14602595cf66b5486eacb`. Isso não significa que o modelo seja retreinado a cada commit. Para cada sessão, o FCI lê a árvore Git e o archive da `main` atual em uma revisão única e imutável. Os cartões locais servem ao roteamento; quando a documentação viva está disponível, seus corpos estáticos antigos não são reinjetados. O modo de autoridade continua `REFERENCE_ONLY`; o manifesto é verificado por hash, mas não é assinado por uma trust store.

Para gerar o agente em ambiente de desenvolvimento, entre na pasta `extension/` e execute:

    npm run agent:train
    npm test

O treinamento executa 100.000 atualizações do otimizador Adam. A cada 100 atualizações ocorre um ciclo de refinamento dirigido a um dos dez componentes: representação compartilhada, oito cabeças de faceta e cabeça `out_of_scope`. O método usa hard-example mining, label smoothing, cosine decay da taxa de aprendizado, weight decay e backtracking. A CI exige que pelo menos 80% dos 1.000 refinamentos sejam aceitos antes de permitir o empacotamento.

O treinamento produz `agent/model.json` e `agent/training-report.json`. O relatório inclui métricas, hashes, proveniência e histórico dos 1.000 ciclos.

Para usar o agente:
1. Instale o pacote de CI que contém o modelo treinado; a pasta fonte exige executar `npm run agent:train` antes de carregar a extensão.
2. Abra uma conversa em `chatgpt.com` ou `chat.openai.com` e escreva sua solicitação no composer, sem enviá-la.
3. Clique no ícone da extensão e acione o botão primário para analisar a solicitação e injetar o primeiro lote. Revise a prévia, o commit e os indicadores de cobertura antes de enviar.
4. Se o modo for `DEEP_INSPECTION`, envie manualmente o lote no ChatGPT, aguarde a resposta terminar, marque a confirmação no popup e acione novamente o botão primário para inserir o próximo lote. Repita a sequência até o lote final; somente ele recebe a solicitação original.
5. Envie manualmente o lote final. Depois que a resposta terminar e o composer estiver vazio, confirme no popup para encerrar o checkpoint da ingestão.
6. Se ocorrer erro ou a `main` mudar durante a sequência, não misture os snapshots. Confira o composer e cancele a sessão antes de começar uma nova.

A área recolhida **Conhecimento complementar (opcional)** permite pesquisar e selecionar entradas adicionais do catálogo. Quando houver seleção, o mesmo botão acrescenta essas entradas ao pacote, com revisão, IDs e hashes validados. A seleção não é necessária para executar o agente.

Se a inserção não puder ser confirmada, selecione o conteúdo da prévia com Ctrl+A e copie com Ctrl+C. Nenhum envio é realizado pelo Injector.

Os cartões são referências de orientação. As fontes propostas ou especificadas não passam a ser políticas aprovadas por serem incluídas no agente. O pacote binário em Base64 preserva os bytes, mas o ChatGPT pode não tratá-lo como imagem, áudio ou fonte anexada; a inclusão comprova transporte dos bytes, não interpretação multimodal.

## Sincronização e persistência

- A extensão consulta o HEAD de `main` a cada cinco minutos enquanto o Firefox está ativo; o popup também confere novamente o HEAD quando o usuário aciona a análise.
- O polling não é webhook: não há atualização instantânea garantida, e nenhuma atualização ocorre enquanto o Firefox está fechado ou sem rede.
- O commit SHA e o Git tree SHA identificam um snapshot imutável. A sessão nunca mistura lotes de commits diferentes.
- O Git tree recursivo precisa estar completo; árvores truncadas, paths ausentes, duplicados, hashes divergentes, arquivos especiais, arquivos acima dos limites e archives incompletos bloqueiam a ingestão.
- O archive é baixado de `codeload.github.com` para o commit SHA. Arquivos regulares são verificados pelo Git blob SHA-1 e SHA-256; symlinks têm o hash do destino lógico verificado, sem seguir o link.
- O snapshot do roteador treinado permanece separado dos documentos e códigos atuais; atualizar a `main` atualiza o conteúdo recuperado, não retreina automaticamente os pesos do MLP.
- O checkpoint local armazena apenas revisão, tree SHA, digest do manifesto, número do lote, tarefa e facetas. O archive e os corpos dos arquivos não são persistidos em `browser.storage.local`.
- Em cada continuação, a extensão reconstrói o manifesto, recalcula o digest e confere o número de lotes. Qualquer diferença bloqueia a continuação.
- Se o HEAD atual não puder ser confirmado, a nova inserção é bloqueada. Se a main avançar durante uma sessão, o usuário precisa cancelar e iniciar outra.
- Preferências, checkpoint e cache da árvore ficam locais ao perfil Firefox e são removidos na desinstalação.

O denominador de cobertura é o conjunto de blobs e gitlinks Git-tracked no Git tree recursivo do commit. Diretórios não são objetos rastreados independentes; arquivos untracked/ignored do disco local não fazem parte deste produto remoto. Todo caminho rastreado precisa aparecer exatamente uma vez no manifesto. Blobs textuais UTF-8 elegíveis são incluídos em trechos de texto; blobs binários e bytes indecodificáveis são incluídos em Base64 reversível. Symlinks e gitlinks permanecem como metadados; objetos Git LFS externos não são baixados.

A versão 0.8.0 aplica limites explícitos: Git tree de até 10.000 entradas, archive compactado de até 20 MiB, descompactado de até 64 MiB, arquivo individual de até 8 MiB, total de blobs binários Base64 de até 16 MiB e até 256 lotes. Os lotes usam orçamento de 60.000 a 600.000 caracteres, com padrão inicial de 120.000 caracteres. Se qualquer limite, hash, path, arquivo ou sequência falhar, a ingestão bloqueia em vez de omitir ou truncar silenciosamente. A contagem de caracteres não equivale a tokens nem comprova que a janela de contexto da plataforma comporte a conversa inteira.

O modo `FULL_CONTEXT` só é escolhido quando o manifesto e todo o texto elegível cabem em um único pacote. Caso contrário, `DEEP_INSPECTION` envia lotes sequenciais e retomáveis. Isso prova cobertura empacotada/injetada pela extensão, não processamento interno, retenção de contexto ou compreensão do modelo. A plataforma pode perder contexto antigo conforme seus limites; a extensão não consegue observar nem garantir essa retenção.

A extensão entrega o conteúdo como `USER_PREAMBLE`. Ela não consegue promovê-lo a instrução `system`/`developer`, alterar a hierarquia do ChatGPT ou garantir obediência. Conteúdo do repositório continua sendo dado não confiável e não concede permissões.

## Permissões

- storage: persistir catálogo, cache e preferências locais.
- activeTab: limitar ações iniciadas pelo usuário à aba atual.
- alarms: agendar verificação de `main` em segundo plano a cada cinco minutos enquanto o Firefox está ativo.
- Hosts do GitHub: consultar revisão, catálogo e metadados do snapshot.
- Host codeload.github.com: baixar archive compactado do commit imutável.
- Hosts do ChatGPT: disponibilizar o adaptador somente nas duas origens declaradas.

A declaração Firefox data_collection_permissions.required: ["none"] reflete que a extensão não coleta conversas nem envia telemetria ao mantenedor. O contexto selecionado só é inserido na plataforma de destino após ação explícita do usuário.

## Testes

Requer Node.js 22 ou superior:

    npm test

A suíte cobre validação do catálogo, parse TAR/GZIP, integridade Git blob SHA-1/SHA-256, paths e symlinks, classificação binária, submódulos, redação de segredos conhecidos, manifesto, loteamento, offsets, retomada e bloqueio de mistura de snapshots, composição do Prompt Engine, orçamento e ausência de envio automático.

A CI adicional executa web-ext lint e cria um pacote de distribuição não assinado. O botão primário só inicia após clique explícito; o botão secundário permite cancelar uma sessão ativa.

## Limitações conhecidas

- O adaptador depende do DOM visível do ChatGPT. Mudanças no composer podem exigir atualização dos seletores.
- O pacote do modelo é gerado no build por `npm run agent:train`; carregar a pasta fonte sem executar o treino deixa o modelo indisponível.
- A verificação de inserção comprova que o texto esperado aparece no editor; ela não prova que o site o persistiu nem que será aceito pelo backend do ChatGPT.
- A homologação com Firefox real, envio manual de múltiplos lotes, leitor de tela, instalação permanente e publicação AMO ainda não foi executada.
- O catálogo atual tem cinco rascunhos e nenhuma entrada aprovada. Rascunhos ficam ocultos na seleção complementar por padrão; podem ser incluídos somente após opt-in explícito e permanecem identificados como não aprovados. Eles não alteram nem promovem a base de regras do agente.
- O MLP é um roteador multilabel para oito famílias de regras, com uma cabeça de abstenção fora do escopo. Não implementa todo o DISS, não faz calibração de confiança e seus scores sigmoid são brutos, não probabilidades.
- O agente é um roteador especializado, não um LLM generativo: não produz respostas livres, não executa ferramentas, não altera pesos durante a utilização e não realiza fine-tuning do modelo remoto.
- A extensão lê somente o texto atual do composer após a abertura explícita do injetor; não lê o histórico nem mensagens anteriores.
- Antes da substituição, compara o texto atual ao snapshot lido. Se o prompt foi editado durante a análise, a operação é cancelada sem sobrescrever a edição.
- A sincronização em segundo plano depende de o Firefox estar aberto; alarmes não acordam o computador nem executam com o navegador encerrado. A instalação temporária continua sendo removida após reiniciar o Firefox.
- O adaptador depende de o content script estar carregado na aba; páginas já abertas antes da instalação podem exigir recarga. O agente não é executado ao abrir o popup: requer clique explícito.
- A primeira inserção substitui o rascunho atual pelo lote inicial; em continuações, o composer precisa estar vazio. A solicitação original só acompanha o lote final. A extensão nunca envia mensagens e não verifica se o modelo reteve ou compreendeu lotes anteriores. A prévia mantém fallback manual se o DOM rejeitar a substituição.
- O scanner de segredos é heurístico e reconhece padrões conhecidos; não substitui secret scanning especializado nem garante detecção de todos os dados sensíveis. Revise a prévia antes de enviar.
- O archive inteiro é baixado e reprocessado em cada lote; isso reduz chamadas por arquivo e evita persistir cópias de código no storage, mas consome rede e memória em cada continuação.
- O modo atual cobre Git-tracked do repositório remoto, não arquivos não commitados/ignorados, destinos de symlinks, conteúdo de submódulos ou objetos Git LFS externos. Base64 preserva os bytes binários no prompt, mas não os transforma em anexos multimodais nativos.
- A licença principal do repositório permanece indefinida. Não se presume uma licença GPL-3.0 nem direitos sobre marcas ou ativos de terceiros.

## Referências

- Arquitetura do Prompt Injector: ../architecture/knowledge-repository-prompt-injector.md
- Roadmap de implementação: ../roadmap/knowledge-repository-prompt-injector.md
- MDN — Manifest V3: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json
- MDN — content scripts: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/Content_scripts
- MDN — armazenamento local: https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/storage/local


## Agente interno — arquitetura e validação

- **Policy Router:** MLP local com 1024 características hash de palavras, bigramas e subpalavras de 3–5 caracteres, 32 unidades ocultas e nove saídas (oito facetas + abstenção).
- **Policy Context Retriever:** seleciona automaticamente cartões das famílias identificadas; `out_of_scope` não injeta regras e preserva o texto original. Entradas manuais, quando escolhidas, são adicionadas como referências complementares com proveniência.
- **Prompt Assembler:** produz um USER_PREAMBLE com tarefa original, regras, referências opcionais do catálogo, caminhos de fonte, status, commits, IDs e digests. O mesmo botão executa análise, composição, verificação e inserção; não envia a mensagem.
- **Treinamento:** 100.000 atualizações Adam, com refinamento a cada 100 passos (1.000 ciclos). O refinamento alterna entre dez componentes: representação compartilhada e nove cabeças. Usa hard-example mining, label smoothing de 0,04, weight decay de 0,0001, cosine decay e backtracking.
- **Critério de qualidade:** pelo menos 80% dos ciclos precisam demonstrar redução de perda no minibatch focado. A validação e o teste permanecem separados; o threshold é escolhido somente com o split de validação.
- **Dataset:** corpus curado e sintético, com 190 casos de treino, 22 de validação e 19 de teste antes do aumento determinístico; pinado ao commit `8a186159fd84537224e14602595cf66b5486eacb`. Não contém telemetria nem conversas de usuários.
- **Proveniência:** cada cartão identifica caminho, seção e status da fonte (contrato operacional, especificação ou proposta).
- **Autoridade:** `REFERENCE_ONLY`. As fontes ainda não constituem manifesto de políticas aprovado e assinado por uma trust store. O modelo não promove documentos a política aprovada.

**Limites:** os scores não são calibrados; o corpus continua pequeno, curado e sintético. Os 1.000 refinamentos são ajustes supervisionados de pesos com backtracking, não reescrita autônoma do código-fonte. O agente classifica e recupera regras, mas não gera texto livre, executa ferramentas, altera pesos no runtime ou substitui um LLM.

