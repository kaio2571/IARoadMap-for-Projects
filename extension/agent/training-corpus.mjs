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
    "Meça o custo por tarefa aceita antes de trocar o modelo de inferência.",
    "Calcule o orçamento de contexto incluindo instruções, histórico e reserva de saída.",
    "Reduza chamadas redundantes sem descartar regras obrigatórias.",
    "Ajuste a concorrência conforme a pressão observada de RAM e VRAM.",
    "Compare cache, batching e offloading somente em backends que exponham esses controles.",
    "Registre latência e tokens quando o adaptador realmente fornecer essas métricas.",
    "Selecione o menor modelo que cumpra a qualidade medida para esta classe de tarefa.",
    "Evite repetir a mesma chamada após uma falha não transitória sem nova hipótese.",
    "Reduza o contexto opcional antes de diminuir a cobertura de testes.",
    "Compare o tempo de preparação com o tempo de geração para localizar o gargalo.",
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
  { labels: ["policy_governance", "code_modification", "extension_delivery"], prompt: "Ajuste o adaptador de navegador sem ampliar permissões e preserve as barreiras de envio e autorização." },
  { labels: ["task_planning", "generation_efficiency", "code_modification", "evidence_verification"], prompt: "Divida a otimização do scheduler em mudanças controladas, meça recursos e revalide as regressões." }
];

const WRAPPERS = [
  prompt => prompt,
  prompt => "Solicito a seguinte atividade: " + prompt,
  prompt => "No contexto deste projeto, " + prompt,
  prompt => "Tarefa para a equipe: " + prompt,
  prompt => "Considere o objetivo a seguir: " + prompt
];
const OUT_OF_SCOPE_WRAPPERS = [
  prompt => prompt,
  prompt => "Tenho uma dúvida: " + prompt,
  prompt => "Pode me ajudar com isto? " + prompt,
  prompt => "Pergunta geral: " + prompt,
  prompt => "Preciso de uma recomendação: " + prompt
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
      labels: [label]
    }));
  }
  MULTI.forEach((item, index) => seeds.push({
    id: "multifacet-seed-" + String(index + 1).padStart(2, "0"),
    prompt: item.prompt,
    labels: [...item.labels]
  }));
  if (seeds.length !== 200) throw new Error("O corpus precisa possuir 200 cenários semânticos-base.");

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
