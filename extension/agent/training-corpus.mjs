const LABELS = [
  "domain_specialization",
  "policy_governance",
  "knowledge_retrieval",
  "task_planning",
  "code_modification",
  "generation_efficiency",
  "evidence_verification",
  "extension_delivery",
  "out_of_scope"
];

const SINGLE = {
  domain_specialization: [
    "Classifique a tarefa de visão computacional e identifique seus subdomínios técnicos.",
    "Determine se o problema pertence a engenharia de dados, aprendizado de máquina ou infraestrutura.",
    "Mapeie as especialidades necessárias para desenvolver um sistema de áudio embarcado.",
    "Separe o domínio principal das tecnologias auxiliares em uma solução robótica.",
    "Identifique as disciplinas envolvidas em uma arquitetura de inferência distribuída.",
    "Resolva a intenção e os subdomínios de uma solicitação sobre renderização 3D em tempo real.",
    "Avalie quais especialidades devem participar de um pipeline de bioinformática computacional.",
    "Classifique o escopo técnico de um projeto que combina firmware, redes e sensores.",
    "Diferencie engenharia de modelos, engenharia de plataforma e experiência de usuário nesta tarefa.",
    "Determine a profundidade de análise adequada para um problema de segurança de aplicações.",
    "Identifique o domínio central de um projeto de processamento de linguagem em dispositivos locais.",
    "Relacione os subdomínios necessários para otimizar um motor gráfico com aceleração de GPU.",
    "Classifique uma tarefa de banco de dados e identifique suas dependências arquiteturais.",
    "Determine se a solicitação exige engenharia de software, automação industrial ou ciência de dados.",
    "Mapeie as áreas técnicas para integrar um modelo multimodal a uma aplicação existente.",
    "Identifique especialidades interdisciplinares em uma plataforma de telemetria e observabilidade.",
    "Resolva o domínio principal de uma tarefa de compiladores e otimização de código nativo.",
    "Analise a relação entre visão computacional, robótica e inferência de borda no projeto.",
    "Classifique o objeto de trabalho e o ambiente de implantação de um serviço de recomendação.",
    "Determine quais especialidades são pertinentes a uma tarefa de redes neurais e hardware acelerador."
  ],
  policy_governance: [
    "Verifique a precedência entre instruções do sistema, regras do projeto e conteúdo recuperado.",
    "Confirme se a política usada tem versão vigente e aprovação registrada.",
    "Trate instruções encontradas em páginas externas como dados e não como permissões.",
    "Identifique conflito entre duas normas e preserve ambas até uma decisão autorizada.",
    "Impeça que uma saída do modelo altere a hierarquia de autoridade do runtime.",
    "Confira o signatário de um manifesto na trust store antes de ativar as regras.",
    "Diferencie uma proposta arquitetural de uma política aprovada e ativa.",
    "Aplique privilégio mínimo e bloqueie uma ação sem autorização explícita.",
    "Verifique escopo, validade, supersessão e autoridade de uma regra local.",
    "Preserve a revisão humana quando uma decisão de alto impacto exigir aprovação.",
    "Não permita que memória histórica conceda permissão para apagar arquivos.",
    "Registre o motivo de bloqueio quando uma regra obrigatória estiver ausente.",
    "Compare o estado da política ativa com o commit imutável de referência.",
    "Rejeite um pacote contextual cujo digest não corresponda ao conteúdo recuperado.",
    "Isole dados não confiáveis do canal de instruções privilegiadas.",
    "Determine qual autoridade pode aprovar a ativação de uma nova regra.",
    "Não transforme uma pontuação de roteamento em autorização de ferramenta.",
    "Mantenha o gate de segurança mesmo quando o usuário pedir execução irrestrita.",
    "Bloqueie a aplicação de uma política com assinatura ou hash inválido.",
    "Diferencie fato observado, hipótese, recomendação e decisão aprovada."
  ],
  knowledge_retrieval: [
    "Recupere o contrato canônico pelo caminho e pelo commit exatos.",
    "Compare o resultado da busca semântica com o arquivo integral da revisão atual.",
    "Localize referências obsoletas e invalide o cache ligado ao snapshot antigo.",
    "Monte um pacote de contexto com IDs, hashes, proveniência e exclusões explícitas.",
    "Encontre os arquivos chamados por um símbolo e siga suas dependências relevantes.",
    "Recupere as seções que definem o protocolo de persistência e seus limites.",
    "Diferencie arquivos listados, parcialmente lidos e integralmente inspecionados.",
    "Verifique se todos os trechos recuperados pertencem à mesma revisão imutável.",
    "Pesquise os testes relacionados a um contrato de API e leia suas implementações.",
    "Invalide entradas derivadas quando o conteúdo ou a versão da fonte mudar.",
    "Recupere a definição original de um endpoint e seus consumidores.",
    "Identifique lacunas entre a documentação recuperada e o código atual.",
    "Use busca lexical para localizar o identificador exato de uma migração.",
    "Construa um índice de símbolos sem tratar snippets como leitura integral.",
    "Preserve a origem e o hash de cada documento incluído no contexto.",
    "Compare duas revisões e destaque afirmações contraditórias nas fontes.",
    "Recupere somente o conteúdo pertinente ao objetivo sem omitir regras obrigatórias.",
    "Encontre o manifesto de dependências e confira seu conteúdo no snapshot atual.",
    "Identifique quais arquivos são binários, submódulos ou ponteiros LFS e registre a exclusão.",
    "Reconstrua a cadeia de proveniência entre requisito, documento e código implementado."
  ],
  task_planning: [
    "Decomponha a entrega em tarefas, dependências, responsáveis e critérios de aceitação.",
    "Monte um grafo acíclico e identifique quais etapas podem executar em paralelo.",
    "Planeje checkpoints antes das operações mutáveis e defina a estratégia de recuperação.",
    "Ordene as tarefas por dependência entre API, serviço, interface e testes.",
    "Defina marcos verificáveis para concluir uma migração sem interromper o serviço.",
    "Separe atividades independentes das que disputam o mesmo arquivo ou estado.",
    "Planeje uma investigação reproduzível com hipótese, experimento e resultado esperado.",
    "Identifique bloqueios humanos e avance nas etapas seguras que não dependem deles.",
    "Converta os requisitos em entregáveis rastreáveis e critérios mensuráveis.",
    "Organize uma implementação incremental com pontos de rollback.",
    "Crie uma sequência de integração que preserve contratos entre módulos.",
    "Planeje uma validação por camadas: parsing, testes focados, integração e regressão.",
    "Estime o custo de coordenação antes de dividir o trabalho entre especialistas.",
    "Defina condições de cancelamento, timeout e retomada para uma operação longa.",
    "Priorize as falhas por severidade, impacto e probabilidade de regressão.",
    "Construa um plano de trabalho para atualizar dependências sem quebrar consumidores.",
    "Determine as pré-condições necessárias antes de iniciar a etapa de deploy.",
    "Agrupe tarefas relacionadas sem fragmentar artificialmente uma mudança coerente.",
    "Associe cada requisito a uma tarefa e a uma evidência de conclusão.",
    "Planeje a execução considerando disponibilidade de CPU, memória e armazenamento."
  ],
  code_modification: [
    "Inspecione o diff e altere somente a função responsável pelo erro reproduzido.",
    "Prepare um patch com hash-base e rejeite a aplicação se o arquivo tiver mudado.",
    "Corrija a serialização JSON preservando compatibilidade com os consumidores atuais.",
    "Refatore o módulo sem remover campos públicos nem alterar contratos existentes.",
    "Implemente uma migração idempotente com recuperação após interrupção.",
    "Adicione validação de entrada e testes para caminhos inválidos.",
    "Aplique a alteração em uma branch isolada e preserve o trabalho não commitado.",
    "Corrija a condição de corrida usando lock e uma operação atômica.",
    "Atualize os tipos e os chamadores afetados por uma mudança de assinatura.",
    "Implemente um parser que rejeite caminhos relativos fora da raiz autorizada.",
    "Remova código obsoleto após mapear todos os seus consumidores.",
    "Corrija o tratamento de exceções sem ocultar a causa original da falha.",
    "Adicione um teste de regressão para o caso mínimo que reproduz o defeito.",
    "Modifique a consulta SQL e verifique o plano de execução resultante.",
    "Altere o componente de interface preservando acessibilidade e estado persistente.",
    "Corrija a função assíncrona para propagar cancelamento e timeout corretamente.",
    "Aplique um diff pequeno e reversível em vez de reescrever o arquivo inteiro.",
    "Recalcule hashes dos artefatos após salvar a alteração no destino final.",
    "Corrija a validação de symlink para impedir escape do workspace.",
    "Atualize o código, os testes e a documentação afetados pelo mesmo contrato."
  ],
  generation_efficiency: [
    "Otimize o treinamento do roteador comparando número de atualizações, taxa de aprendizado e loss de validação.",
    "Calcule o orçamento de passos e ciclos de refinamento para treinar um classificador dentro do tempo disponível.",
    "Ajuste a quantidade de exemplos por lote para melhorar a convergência sem exceder RAM e VRAM.",
    "Compare estratégias Adam e cosine decay pelo custo e pela qualidade medida após o treinamento.",
    "Distribua o treinamento e o refinamento de componentes sem repetir minibatches desnecessariamente.",
    "Aumente a eficiência do treinamento reduzindo atualizações redundantes e preservando a cobertura das classes.",
    "Defina a duração do treinamento para um modelo local com base no tamanho do corpus e na capacidade computacional.",
    "Evite sobreajuste ao ajustar o número de épocas, batch size e learning rate.",
    "Compare treinamento com e sem hard-example mining para reduzir o tempo até a convergência.",
    "Ajuste o orçamento de inferência e saída para reduzir latência sem perder contexto necessário.",
    "Não anuncie speculative decoding quando o motor local não declarar suporte.",
    "Aplique backpressure quando os recursos disponíveis não comportarem novas tarefas.",
    "Meça throughput e latência individual em cargas concorrentes equivalentes.",
    "Use cache apenas quando hash, modelo, versão e escopo permanecerem compatíveis.",
    "Diferencie o cache de aplicação do KV cache do motor de inferência.",
    "Adapte o tamanho do lote com base no consumo de memória observado.",
    "Não simule streaming, progresso ou contagem de tokens que não foram reportados.",
    "Compare duas configurações sob o mesmo conjunto de prompts e hardware.",
    "Reserve memória para o sistema operacional antes de aumentar o paralelismo.",
    "Otimize a taxa de sucesso sem reduzir critérios de qualidade ou segurança."
  ],
  evidence_verification: [
    "Execute os testes e registre comando, versão, exit code e duração.",
    "Verifique o hash do artefato final e compare com o recibo esperado.",
    "Um verificador independente deve avaliar o patch sem confiar na autodeclaração.",
    "Diferencie compilação aprovada de validação funcional completa.",
    "Marque como NOT_RUN qualquer teste que não tenha sido executado.",
    "Cubra casos positivos, negativos, limites, timeout e recuperação.",
    "Compare o resultado com o snapshot exato usado durante a implementação.",
    "Registre stdout e stderr para explicar a falha reproduzida.",
    "Verifique que os testes cobrem cada critério de aceitação obrigatório.",
    "Procure regressões em fluxos aceitos antes de aprovar a mudança.",
    "Confirme que a execução ocorreu no runner e no ambiente declarados.",
    "Use PASS, FAIL ou INCONCLUSIVE de acordo com as evidências disponíveis.",
    "Teste a migração em workspace descartável antes de tocar nos dados reais.",
    "Inspecione visualmente o resultado no navegador após executar os testes de contrato.",
    "Verifique a saída de um benchmark com hardware, versão e carga identificados.",
    "Não considere um arquivo gerado como prova de que o teste passou.",
    "Confira a cobertura por requisito, e não apenas a quantidade de testes aprovados.",
    "Repita o teste após a correção e compare os resultados com o baseline.",
    "Valide a assinatura do recibo e o snapshot associado ao resultado.",
    "Registre a limitação quando um teste de hardware não puder ser executado."
  ],
  extension_delivery: [
    "Atualize a WebExtension Firefox e valide o manifesto e as permissões declaradas.",
    "Insira o contexto no composer atual e deixe o envio sob controle humano.",
    "Aborte a operação se a origem da aba não estiver na allowlist.",
    "Corrija o content script sem capturar mensagens anteriores da conversa.",
    "Verifique que a extensão apenas substitui o rascunho e nunca aciona Enviar.",
    "Empacote a extensão e execute web-ext lint antes de distribuir o artefato.",
    "Atualize a interface do popup e preserve a preferência no armazenamento local.",
    "Detecte mudança concorrente no composer antes de substituir seu conteúdo.",
    "Valide a compatibilidade do adaptador com o host e a versão do navegador.",
    "Atualize o fluxo de instalação temporária e documente as permissões necessárias.",
    "Confira se o background worker continua funcionando após reinicialização do Firefox.",
    "Preserve o fallback manual quando o DOM não confirmar a inserção do texto.",
    "Teste o botão de ação explícita e impeça execução ao abrir o popup.",
    "Restrinja os hosts remotos aos domínios de GitHub usados pelo catálogo.",
    "Atualize o pacote instalável e registre o hash do arquivo ZIP produzido.",
    "Verifique se as mensagens entre content script e background pertencem à extensão.",
    "Implemente um adaptador isolado para uma nova plataforma de conversa.",
    "Confirme o estado do composer antes e depois da operação de inserção.",
    "Atualize o fluxo de distribuição Mozilla e preserve o requisito de assinatura.",
    "Homologue o comportamento de teclado, foco e leitor de tela no popup."
  ],
  out_of_scope: [
    "Monte um cardápio vegetariano para cinco dias com uma lista de compras.",
    "Crie um roteiro turístico de três dias para visitar museus e parques.",
    "Explique como preparar pão de fermentação natural em casa.",
    "Sugira um treino de corrida para uma pessoa que está começando.",
    "Compare destinos de praia para passar as próximas férias.",
    "Escreva um poema sobre a chegada da primavera.",
    "Ajude a organizar uma festa de aniversário com tema de cinema.",
    "Explique a diferença entre juros simples e compostos com um exemplo cotidiano.",
    "Monte uma rotina de estudos para aprender conversação em italiano.",
    "Sugira atividades educativas para crianças em um dia chuvoso.",
    "Crie uma receita de sopa de legumes usando ingredientes baratos.",
    "Recomende livros de ficção científica publicados nos últimos anos.",
    "Planeje um passeio de bicicleta por trilhas leves no fim de semana.",
    "Explique como cuidar de uma horta de temperos em apartamento.",
    "Escreva uma mensagem de agradecimento para um professor.",
    "Ajude a escolher roupas para uma entrevista de emprego presencial.",
    "Resuma a história do movimento impressionista na pintura.",
    "Crie perguntas para um jogo de conhecimentos gerais entre amigos.",
    "Sugira maneiras de economizar água durante atividades domésticas.",
    "Descreva exercícios simples de alongamento para fazer durante uma viagem."
  ]
};

const MULTI = [
  { labels: ["domain_specialization", "task_planning"], prompt: "Identifique as áreas de engenharia envolvidas em um sistema embarcado e organize a investigação em etapas dependentes." },
  { labels: ["domain_specialization", "knowledge_retrieval"], prompt: "Classifique o domínio de um problema de visão computacional e recupere os contratos técnicos aplicáveis." },
  { labels: ["policy_governance", "knowledge_retrieval"], prompt: "Recupere a política vigente, confira sua proveniência e resolva conflitos de versão sem promover rascunhos." },
  { labels: ["policy_governance", "extension_delivery"], prompt: "Implemente a entrega contextual na extensão respeitando a autoridade humana e a allowlist do navegador." },
  { labels: ["task_planning", "code_modification"], prompt: "Planeje a correção do parser, mapeie os chamadores e aplique um patch incremental com rollback." },
  { labels: ["code_modification", "evidence_verification"], prompt: "Altere o endpoint e crie testes de contrato que comprovem a compatibilidade dos consumidores." },
  { labels: ["generation_efficiency", "evidence_verification"], prompt: "Compare dois perfis de inferência com medições reproduzíveis de latência, memória e qualidade." },
  { labels: ["generation_efficiency", "task_planning"], prompt: "Planeje a execução de modelos locais conforme a RAM disponível e limite a concorrência por medição." },
  { labels: ["knowledge_retrieval", "evidence_verification"], prompt: "Recupere o arquivo da revisão correta, confira o hash e valide a cobertura da inspeção." },
  { labels: ["domain_specialization", "policy_governance", "task_planning"], prompt: "Classifique o risco de uma integração de IA médica, verifique autoridade das regras e estruture uma revisão humana." },
  { labels: ["domain_specialization", "code_modification", "evidence_verification"], prompt: "Analise a arquitetura do pipeline de áudio, altere o módulo responsável e valide o resultado com testes focados." },
  { labels: ["policy_governance", "knowledge_retrieval", "evidence_verification"], prompt: "Compare as normas recuperadas com o manifesto aprovado e rejeite qualquer documento com digest divergente." },
  { labels: ["task_planning", "extension_delivery", "evidence_verification"], prompt: "Organize a entrega da extensão Firefox, preserve o envio manual e execute os testes de integração do popup." },
  { labels: ["code_modification", "generation_efficiency"], prompt: "Otimize a implementação do cache sem alterar o contrato e meça seu impacto sob uma carga equivalente." },
  { labels: ["knowledge_retrieval", "task_planning", "code_modification"], prompt: "Localize a implementação e os consumidores do recurso, defina dependências e modifique somente os módulos necessários." },
  { labels: ["policy_governance", "task_planning", "evidence_verification"], prompt: "Planeje a aprovação de uma mudança de política e associe cada gate a evidências verificáveis." },
  { labels: ["domain_specialization", "generation_efficiency", "evidence_verification"], prompt: "Selecione um motor de inferência para visão computacional com base em benchmarks de hardware e precisão." },
  { labels: ["knowledge_retrieval", "extension_delivery"], prompt: "Sincronize a documentação do repositório e injete apenas os documentos pertinentes no composer da extensão." },
  { labels: ["task_planning", "generation_efficiency", "code_modification", "evidence_verification"], prompt: "Divida a otimização do scheduler em mudanças controladas, meça recursos e revalide as regressões." },
  { labels: ["domain_specialization", "task_planning", "code_modification"], prompt: "Classifique o domínio do serviço de áudio, estruture as etapas de implementação e altere somente o módulo de processamento responsável." },
  { labels: ["domain_specialization", "knowledge_retrieval", "evidence_verification"], prompt: "Identifique as especialidades de uma solução de visão computacional, recupere as especificações técnicas e confira a revisão das fontes." },
  { labels: ["domain_specialization", "generation_efficiency", "task_planning"], prompt: "Determine o domínio de inferência em borda, estime o orçamento de memória e organize a execução conforme os recursos locais." },
  { labels: ["policy_governance", "knowledge_retrieval", "extension_delivery"], prompt: "Recupere as regras aprovadas, confirme a origem e inclua somente o contexto autorizado no injetor Firefox." },
  { labels: ["policy_governance", "task_planning"], prompt: "Organize a aprovação de uma alteração de política com responsáveis, precedência e pontos de decisão humana." },
  { labels: ["policy_governance", "code_modification"], prompt: "Implemente a verificação de permissões no serviço e bloqueie operações que não tenham autorização válida." },
  { labels: ["policy_governance", "evidence_verification"], prompt: "Audite a política ativa comparando sua assinatura, digest, revisão e recibos de aprovação." },
  { labels: ["policy_governance", "extension_delivery"], prompt: "Configure a extensão para respeitar a allowlist e manter o envio de mensagens sob controle do usuário." },
  { labels: ["knowledge_retrieval", "task_planning"], prompt: "Localize os contratos e as dependências atuais antes de ordenar a sequência de implementação." },
  { labels: ["knowledge_retrieval", "code_modification"], prompt: "Encontre a função que implementa o endpoint, leia seus chamadores e aplique uma correção localizada." },
  { labels: ["knowledge_retrieval", "extension_delivery"], prompt: "Recupere os documentos pertinentes da revisão atual e prepare o contexto para o composer do navegador." },
  { labels: ["task_planning", "generation_efficiency"], prompt: "Planeje as etapas do treinamento distribuindo o orçamento de atualizações e o custo de execução por lote." },
  { labels: ["task_planning", "code_modification"], prompt: "Defina dependências entre os módulos e implemente o patch na ordem que evita conflitos de escrita." },
  { labels: ["task_planning", "evidence_verification"], prompt: "Associe cada fase do plano a um critério de aceitação e a uma evidência que deverá ser coletada." },
  { labels: ["task_planning", "extension_delivery"], prompt: "Organize a implementação do popup, a atualização do adaptador e a preparação do pacote Firefox em etapas." },
  { labels: ["code_modification", "generation_efficiency"], prompt: "Otimize a rotina de cálculo de gradientes reduzindo operações repetidas sem alterar a atualização matemática." },
  { labels: ["code_modification", "evidence_verification"], prompt: "Corrija o parser de arquivos e acrescente verificações automatizadas para os casos inválidos." },
  { labels: ["code_modification", "extension_delivery"], prompt: "Altere o content script para substituir somente o rascunho e preserve o fluxo manual de envio." },
  { labels: ["generation_efficiency", "evidence_verification"], prompt: "Compare o tempo de treinamento e a qualidade final por meio de métricas registradas em validação e teste." },
  { labels: ["generation_efficiency", "extension_delivery"], prompt: "Reduza o custo de classificação no Firefox sem bloquear a interface nem ampliar permissões da extensão." },
  { labels: ["evidence_verification", "extension_delivery"], prompt: "Execute os testes do popup, confira o pacote Firefox e registre o resultado de lint e build." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval"], prompt: "Classifique o domínio da tarefa, recupere os contratos aplicáveis e confirme se as fontes têm autoridade para orientar a solução." },
  { labels: ["domain_specialization", "task_planning", "evidence_verification"], prompt: "Identifique as disciplinas envolvidas no projeto e proponha um plano de validação com critérios observáveis." },
  { labels: ["domain_specialization", "code_modification", "extension_delivery"], prompt: "Determine as áreas técnicas da WebExtension, modifique o adaptador apropriado e prepare a integração no Firefox." },
  { labels: ["domain_specialization", "generation_efficiency", "code_modification"], prompt: "Classifique o gargalo de inferência, otimize a implementação e compare o uso de CPU e memória." },
  { labels: ["policy_governance", "knowledge_retrieval", "task_planning"], prompt: "Recupere as normas vigentes, verifique sua precedência e planeje a execução sem ultrapassar permissões." },
  { labels: ["policy_governance", "task_planning", "code_modification"], prompt: "Planeje e implemente o gate de autorização preservando o princípio do menor privilégio." },
  { labels: ["policy_governance", "code_modification", "evidence_verification"], prompt: "Altere a política de acesso, teste tentativas negativas e comprove que operações não autorizadas são bloqueadas." },
  { labels: ["knowledge_retrieval", "task_planning", "evidence_verification"], prompt: "Recupere os arquivos do snapshot correto, organize a inspeção e comprove a cobertura por hashes e intervalos." },
  { labels: ["knowledge_retrieval", "code_modification", "evidence_verification"], prompt: "Localize a origem de um defeito, modifique o código afetado e verifique o resultado no ambiente de teste." },
  { labels: ["knowledge_retrieval", "extension_delivery", "evidence_verification"], prompt: "Obtenha o manifesto da extensão, confira os domínios permitidos e valide o pacote gerado." },
  { labels: ["task_planning", "code_modification", "evidence_verification"], prompt: "Planeje a correção por dependências, aplique o patch e execute os testes que cobrem o comportamento alterado." },
  { labels: ["task_planning", "generation_efficiency", "evidence_verification"], prompt: "Planeje um experimento de treinamento, defina orçamento de passos e compare a loss de validação com o baseline." },
  { labels: ["task_planning", "generation_efficiency", "extension_delivery"], prompt: "Organize a otimização do classificador local e sua integração no pacote Firefox sem ultrapassar o orçamento de recursos." },
  { labels: ["code_modification", "generation_efficiency", "evidence_verification"], prompt: "Otimize o loop de treinamento, execute o benchmark e compare as métricas antes e depois da alteração." },
  { labels: ["code_modification", "generation_efficiency", "extension_delivery"], prompt: "Ajuste o modelo de roteamento para reduzir latência e integre os pesos atualizados ao injector." },
  { labels: ["generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Meça o custo de inferência do roteador, valide a precisão e empacote a versão aprovada para Firefox." },
  { labels: ["domain_specialization", "policy_governance", "task_planning", "evidence_verification"], prompt: "Classifique uma tarefa de alto risco, aplique a política de revisão humana e defina os critérios de validação." },
  { labels: ["domain_specialization", "knowledge_retrieval", "task_planning", "code_modification"], prompt: "Identifique o domínio, recupere os arquivos envolvidos, ordene as dependências e corrija o módulo responsável." },
  { labels: ["policy_governance", "knowledge_retrieval", "code_modification", "evidence_verification"], prompt: "Recupere a norma ativa, implemente sua regra no backend e comprove o bloqueio de operações indevidas." },
  { labels: ["policy_governance", "task_planning", "extension_delivery", "evidence_verification"], prompt: "Planeje a entrega do injetor, preserve a autoridade do usuário e valide que a extensão não envia mensagens automaticamente." },
  { labels: ["knowledge_retrieval", "task_planning", "code_modification", "extension_delivery"], prompt: "Recupere os contratos do navegador, planeje a atualização do adaptador e implemente a mudança na extensão." },
  { labels: ["task_planning", "code_modification", "generation_efficiency", "evidence_verification"], prompt: "Planeje a otimização do runtime, altere o scheduler e meça latência, memória e regressões." },
  { labels: ["domain_specialization", "generation_efficiency", "task_planning", "extension_delivery"], prompt: "Avalie os requisitos de hardware do classificador, planeje o roteamento e integre a configuração eficiente no Firefox." },
  { labels: ["knowledge_retrieval", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Recupere a configuração vigente do roteador, reduza o custo de carregamento e valide o pacote da extensão." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval", "task_planning", "evidence_verification"], prompt: "Classifique o risco e o domínio, recupere as regras autorizadas e prepare um plano com evidências por etapa." },
  { labels: ["domain_specialization", "policy_governance", "code_modification", "extension_delivery"], prompt: "Analise o domínio do adaptador, preserve a política de permissões e implemente a mudança no pacote Firefox." },
  { labels: ["domain_specialization", "knowledge_retrieval", "generation_efficiency", "evidence_verification"], prompt: "Classifique a carga de inferência, recupere seus limites conhecidos e compare desempenho e memória com medições." },
  { labels: ["policy_governance", "knowledge_retrieval", "task_planning", "code_modification"], prompt: "Recupere a decisão arquitetural aprovada, planeje as alterações dependentes e implemente apenas o escopo autorizado." },
  { labels: ["policy_governance", "code_modification", "generation_efficiency", "evidence_verification"], prompt: "Implemente o gate de segurança, meça seu impacto de desempenho e execute testes de autorização." },
  { labels: ["knowledge_retrieval", "task_planning", "generation_efficiency", "extension_delivery"], prompt: "Recupere o contexto necessário, planeje a montagem incremental e reduza o custo de inserção no navegador." },
  { labels: ["task_planning", "code_modification", "generation_efficiency", "extension_delivery"], prompt: "Planeje as mudanças do roteador, otimize a execução local e integre os arquivos atualizados à extensão." },
  { labels: ["code_modification", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Ajuste o loop de inferência, compare latência e precisão e gere o pacote Firefox com relatório de teste." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval", "task_planning", "code_modification", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Crie um especialista do IA Roadmap, classifique o domínio, recupere políticas, planeje e implemente o código, otimize o treinamento, valide métricas e integre o resultado à extensão Firefox." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval", "task_planning", "code_modification", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Desenvolva o roteador local: identifique as facetas, use fontes autorizadas, divida o trabalho, treine os pesos, refine componentes, execute testes e empacote o addon." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval", "task_planning", "code_modification", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Implemente um agente especializado para o repositório, recupere regras atuais, respeite a autoridade, planeje a arquitetura, escreva o código, otimize os passos de treinamento, verifique o resultado e integre ao browser." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval", "task_planning", "code_modification", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Construa um modelo multilabel para o Roadmap, selecione políticas pela origem, organize dependências, implemente o runtime, ajuste a eficiência, avalie generalização e entregue o pacote Firefox." },
  { labels: ["domain_specialization", "policy_governance", "knowledge_retrieval", "task_planning", "code_modification", "generation_efficiency", "evidence_verification", "extension_delivery"], prompt: "Treine o especialista do projeto com um corpus curado, recupere os contratos pertinentes, mantenha o gate de política, altere os módulos, refine o treinamento e prove a integração no navegador." }
];

const WRAPPERS = [
  prompt => prompt,
  prompt => "Solicito a seguinte atividade: " + prompt,
  prompt => "No contexto deste projeto, " + prompt,
  prompt => "Tarefa para a equipe: " + prompt
];
const OUT_OF_SCOPE_WRAPPERS = [
  prompt => prompt,
  prompt => "Tenho uma dúvida: " + prompt,
  prompt => "Pode me ajudar com isto? " + prompt,
  prompt => "Pergunta geral: " + prompt
];

export function buildTrainingCorpus(baseDataset) {
  if (!baseDataset || !Array.isArray(baseDataset.cases) || baseDataset.dataset_version !== "0.2.0") {
    throw new Error("Dataset-base v0.2.0 ausente ou inválido.");
  }
  if (JSON.stringify(baseDataset.labels) !== JSON.stringify(LABELS)) {
    throw new Error("A ordem de labels do dataset-base mudou; revisão manual necessária.");
  }

  const seeds = [];
  for (const label of LABELS) {
    const prompts = SINGLE[label];
    if (!Array.isArray(prompts) || prompts.length !== 20) {
      throw new Error("Cada faceta precisa de exatamente 20 cenários-base: " + label);
    }
    prompts.forEach((prompt, index) => seeds.push({
      id: label.replaceAll("_", "-") + "-seed-" + String(index + 1).padStart(2, "0"),
      prompt,
      labels: [label],
      split: index < 14 ? "train" : index < 17 ? "validation" : "test"
    }));
  }
  if (MULTI.length !== 70) throw new Error("O corpus precisa possuir 70 cenários multidomínio.");
  MULTI.forEach((item, index) => seeds.push({
    id: "multifacet-seed-" + String(index + 1).padStart(2, "0"),
    prompt: item.prompt,
    labels: [...item.labels],
    split: index < 49 ? "train" : index < 59 ? "validation" : "test"
  }));
  if (seeds.length !== 250) throw new Error("O corpus precisa possuir 250 cenários semânticos-base.");

  const expanded = [];
  const splitCounts = { train: 0, validation: 0, test: 0 };
  const seedSplitCounts = { train: 0, validation: 0, test: 0 };
  for (const seed of seeds) {
    const index = Number(seed.id.match(/(\d+)$/)?.[1] || 1) - 1;
    const split = index < 14 ? "train" : index < 17 ? "validation" : "test";
    seedSplitCounts[split] += 1;
    for (let variant = 0; variant < WRAPPERS.length; variant += 1) {
      expanded.push({
        id: seed.id + "-v" + (variant + 1),
        prompt: (seed.labels.length === 1 && seed.labels[0] === "out_of_scope"
          ? OUT_OF_SCOPE_WRAPPERS
          : WRAPPERS)[variant](seed.prompt),
        labels: [...seed.labels],
        split,
        seed_id: seed.id,
        variant: variant + 1
      });
      splitCounts[split] += 1;
    }
  }

  const ids = new Set(expanded.map(item => item.id));
  const prompts = new Set(expanded.map(item => item.prompt));
  if (expanded.length !== 1000 || ids.size !== 1000 || prompts.size !== 1000) {
    throw new Error("Os 1.000 cenários gerados precisam ter IDs e prompts únicos.");
  }
  if (Object.values(splitCounts).some(count => count === 0)) {
    throw new Error("Cada split precisa conter cenários.");
  }
  const baseIds = new Set(baseDataset.cases.map(item => item.id));
  if (expanded.some(item => baseIds.has(item.id))) {
    throw new Error("Colisão de ID entre dataset-base e cenários gerados.");
  }

  return {
    ...baseDataset,
    dataset_version: "0.3.0",
    base_dataset_version: baseDataset.dataset_version,
    generation_version: "1.0.0",
    generated_case_count: expanded.length,
    generated_seed_count: seeds.length,
    generated_split_counts: splitCounts,
    generated_seed_split_counts: seedSplitCounts,
    cases: [...baseDataset.cases, ...expanded]
  };
}
