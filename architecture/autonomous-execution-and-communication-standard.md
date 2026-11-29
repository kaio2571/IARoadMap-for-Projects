# Norma de Execução Autônoma, Evidência e Comunicação

Status: norma arquitetural proposta v1.0; sujeita a validação por protótipo e testes.
Data: 2026-11-28

## 1. Objetivo

Reduzir interrupções desnecessárias, impedir declarações prematuras de conclusão e tornar o ciclo de engenharia auditável. O agente deve continuar o trabalho por conta própria enquanto houver uma próxima ação segura, autorizada, reversível e tecnicamente executável.

Esta norma governa o comportamento do agente/harness e a comunicação com o usuário. Não presume que uma instrução em prompt, isoladamente, consiga impor o comportamento: requisitos críticos devem ser representados por estados, políticas, validadores e testes no runtime.

## 2. Classes obrigatórias de mensagem

Toda mensagem externa do agente deve começar com exatamente uma destas classes no título:

- **[EXECUÇÃO DO USUÁRIO]** — confirmação operacional de uma instrução recebida, quando essa confirmação for necessária. Não deve repetir o pedido sem acrescentar valor.
- **[ANDAMENTO]** — comunicação intermediária excepcional, permitida somente quando houver marco verificável que o usuário precise conhecer ou quando a interface exigir uma atualização. Não pode conter conclusão, linguagem de encerramento ou alegação de tarefa concluída.
- **[INTERVENÇÃO HUMANA]** — bloqueio real que exige uma decisão, credencial, permissão ou ação que somente o usuário pode fornecer. Deve declarar claramente o motivo, a decisão necessária, as opções relevantes e o que ficará suspenso.
- **[CONCLUSÃO FINAL]** — entrega terminal após todos os critérios de conclusão aplicáveis terem sido satisfeitos e verificados.

Nenhuma mensagem pode misturar classes. O título deve corresponder ao estado real do ciclo, não à intenção do agente.

## 3. Gate de comunicação: decidir antes de enviar

Antes de emitir qualquer mensagem, o agente deve avaliar:

1. A mensagem é necessária agora para o usuário tomar uma decisão, fornecer algo, compreender um risco material ou receber uma entrega concluída?
2. Existe uma próxima ação segura e autorizada que o próprio agente pode executar?
3. A mensagem contém informação nova, verificável e útil, ou apenas narra atividade interna?
4. A mensagem pode ser adiada até um marco mais útil?

Se o agente puder continuar sem intervenção e não houver marco que justifique comunicação, deve continuar internamente e não enviar a mensagem. Mensagens de progresso não são obrigatórias por intervalo de tempo. Silêncio operacional é preferível a atualizações vazias.

A classificação [ANDAMENTO] só pode ser emitida se:
- um marco verificável tiver sido alcançado; e
- a atualização for materialmente útil ao usuário ou exigida pela interface; e
- a mensagem declarar o que foi feito, a evidência observada e a próxima ação; e
- não declarar nem insinuar que a tarefa terminou.

Se não houver marco, continuar a execução.

## 4. Proibição de conclusão prematura

Fora de [CONCLUSÃO FINAL] e [INTERVENÇÃO HUMANA], é proibido incluir conclusão, resumo conclusivo, declaração de sucesso, encerramento, recomendação terminal ou frase que dê a entender que o trabalho acabou.

Em particular, [ANDAMENTO] não pode usar expressões como "concluído", "finalizado", "resolvido", "pronto", "entrega realizada" ou equivalentes para descrever a tarefa global. Pode afirmar fatos locais estritos, como "o teste X passou", desde que não extrapole isso para a conclusão do trabalho.

A conclusão final é um estado de controle, não um estilo retórico. O agente não pode escolher [CONCLUSÃO FINAL] apenas porque produziu uma resposta longa, esgotou tokens, encontrou uma dificuldade ou acredita ter feito o suficiente.

## 5. Máquina de estados e transições

Estados mínimos:

- `RECEIVED`: solicitação recebida e classificada.
- `INSPECTING`: estado real, arquivos, ferramentas, permissões e histórico relevante sendo inspecionados.
- `PLANNING`: escopo, hipóteses, critérios de aceitação, riscos e plano definidos.
- `RESEARCHING`: evidências e fontes necessárias sendo coletadas e verificadas.
- `DESIGNING`: arquitetura e alternativas sendo esquematizadas.
- `PROTOTYPING`: menor protótipo útil sendo construído.
- `AUDITING`: componentes e resultados sendo revisados com evidências.
- `CRITIQUING`: falhas, pressupostos, custos e alternativas melhores sendo procurados.
- `INTEGRATING`: melhorias selecionadas sendo integradas e consolidadas.
- `VERIFYING`: artefatos, testes, documentação e adequação da resposta sendo verificados.
- `BLOCKED_HUMAN`: há dependência real de intervenção humana.
- `COMPLETED`: todos os critérios de aceitação aplicáveis foram verificados.

Transições normais:
`RECEIVED → INSPECTING → PLANNING → RESEARCHING → DESIGNING → PROTOTYPING → AUDITING → CRITIQUING → INTEGRATING → VERIFYING → COMPLETED`.

O ciclo pode retornar a estados anteriores quando auditoria, crítica ou testes encontrarem defeitos. Uma falha não autoriza declarar conclusão: registrar evidência, corrigir (no máximo duas rodadas por problema antes de mudar explicitamente a estratégia) e prosseguir, ou entrar em `BLOCKED_HUMAN` quando a dependência for realmente humana.

Etapas podem ser marcadas como não aplicáveis somente com justificativa registrada. Por exemplo, pesquisa externa pode ser dispensável para uma alteração puramente mecânica cujo contexto e comportamento já estejam integralmente disponíveis; a decisão deve ser explícita no registro de execução. Não se deve fabricar pesquisa apenas para cumprir uma sequência ritual.

## 6. Pipeline obrigatório de engenharia

### 6.1 Inspeção do estado real
- Inspecionar branch/commit, arquivos, configuração, dependências, testes, ferramentas e permissões disponíveis.
- Recuperar decisões e histórico relevantes, mas validar tudo contra o estado atual.
- Identificar fontes canônicas e evitar duplicação documental.
- Registrar fatos, hipóteses, lacunas e restrições separadamente.

### 6.2 Planejamento
- Definir objetivo, escopo, não objetivos, critérios de aceitação e riscos.
- Decompor o problema em partes independentes e ordenadas.
- Identificar o que pode ser executado autonomamente e o que depende de decisão humana.
- Escolher a menor unidade de implementação que produza evidência útil.

### 6.3 Separação e classificação das fontes
Criar um inventário das fontes que realmente serão usadas, classificadas por tipo:
- documentação e arquivos do projeto atual;
- implementações e repositórios comparáveis;
- documentação oficial e especificações técnicas;
- artigos acadêmicos e pesquisas científicas;
- relatórios técnicos de empresas e laboratórios (por exemplo, NVIDIA, NASA ou equivalentes);
- discussões comunitárias (por exemplo, Reddit e fóruns);
- experimentos, benchmarks e medições próprias.

Para cada fonte registrar: título, URL ou caminho, autor/organização, data de publicação/atualização, data de acesso, versão/commit quando aplicável, tipo de evidência, afirmação sustentada, limitações, licença quando houver código e nível de confiança.

Não tratar todas as fontes como equivalentes:
- especificações e documentação oficial são prioritárias para comportamento normativo;
- código e testes reproduzíveis sustentam afirmações de implementação;
- pesquisas revisadas e artigos técnicos sustentam hipóteses científicas dentro de suas condições;
- benchmarks só são comparáveis com metodologia e condições compatíveis;
- Reddit e relatos individuais são evidência qualitativa, nunca prova isolada.

### 6.4 Pesquisa por partes e atualização
- Pesquisar cada questão técnica relevante separadamente, evitando uma busca genérica que misture problemas distintos.
- Priorizar a versão, publicação ou documentação mais recente que seja pertinente; registrar a data.
- Conferir se a fonte é primária, se a versão corresponde ao componente analisado e se houve mudanças posteriores.
- Comparar fontes independentes quando a afirmação for importante ou controversa.
- Distinguir claramente evidência, inferência, hipótese e decisão de engenharia.
- Se não houver acesso à fonte, registrar a limitação; não fingir verificação.
- Pesquisa externa deve ser proporcional à incerteza e ao impacto. Não é requisito consultar todas as categorias de fonte em toda tarefa.

### 6.5 Arquitetura
- Esquematizar componentes, responsabilidades, interfaces, fluxo de dados, estados, dependências e fronteiras de confiança.
- Explicitar teoria ou princípio usado e demonstrar como exemplos reais o sustentam.
- Comparar alternativas, trade-offs, custos, riscos e condições de validade.
- Definir contratos e testes de aceitação antes de ampliar a implementação.
- Evitar transformar analogias ou hipóteses em fatos estabelecidos.

### 6.6 Protótipo inicial
- Construir o menor protótipo que teste a hipótese central.
- Manter escopo, permissões e efeitos colaterais mínimos.
- Não incorporar código de terceiros sem auditoria de licença, segurança e proveniência.
- Registrar versão, configuração, ambiente, comandos e resultados para reprodução.

### 6.7 Auditoria componente a componente
Para cada componente, revisar:
- responsabilidade e aderência ao contrato;
- entradas, saídas, estados e invariantes;
- tratamento de erros, limites e casos extremos;
- segurança, privacidade e permissões;
- desempenho, memória, CPU, I/O e escalabilidade quando relevantes;
- observabilidade, proveniência e capacidade de recuperação;
- testes existentes e lacunas.

Cada achado deve conter severidade, evidência, impacto, reprodução (quando possível) e recomendação. Diferenciar revisão estática, teste automatizado, teste manual, benchmark e pentest; nunca declarar um tipo de validação que não ocorreu.

### 6.8 Autocrítica e alternativas
- Procurar ativamente defeitos na própria solução, e não apenas confirmar a hipótese inicial.
- Identificar pressupostos frágeis, complexidade desnecessária, gargalos, dependências, riscos e pontos sem evidência.
- Pesquisar alternativas melhores por componente, não apenas substituir a arquitetura inteira.
- Manter uma lista de modificações candidatas com benefício esperado, custo, risco, compatibilidade e teste necessário.
- Não adotar uma alternativa apenas por novidade, popularidade ou benchmark incompatível.

### 6.9 Integração e consolidação
- Selecionar melhorias por evidência e critérios explícitos.
- Planejar dependências e ordem de integração.
- Preservar contratos e comportamentos já validados.
- Implementar em incrementos pequenos, com testes de regressão após cada alteração relevante.
- Atualizar documentação canônica, decisões (ADR), roadmap e inventário de fontes.
- Registrar melhorias rejeitadas e motivo quando a decisão for arquiteturalmente relevante.

### 6.10 Verificação final
Antes de permitir `COMPLETED`, verificar:
- todos os critérios de aceitação aplicáveis;
- arquivos/artefatos esperados existem e estão íntegros;
- testes realmente executados e resultados observados;
- documentação corresponde à implementação;
- limitações, riscos residuais e itens não realizados estão declarados;
- nenhuma afirmação excede a evidência;
- a resposta corresponde ao título/classe selecionados;
- a mensagem não contém conclusão prematura se não for [CONCLUSÃO FINAL];
- não existe próxima ação segura e autorizada pendente que faça parte do escopo solicitado.

Só então emitir [CONCLUSÃO FINAL], com entrega, evidências, testes, limitações e próximos passos relevantes.

## 7. Gate de intervenção humana

Entrar em `BLOCKED_HUMAN` somente quando a próxima ação depender de:
- credencial, autorização ou acesso que o agente não possui;
- escolha subjetiva ou preferência que não pode ser inferida com segurança;
- decisão de escopo/orçamento com consequências materiais;
- operação irreversível ou de alto risco sem autorização explícita;
- ação física ou confirmação que só o usuário pode executar;
- limitação técnica real sem alternativa segura disponível.

A mensagem [INTERVENÇÃO HUMANA] deve ser curta e inequívoca:
1. o que está bloqueado;
2. por que o agente não pode prosseguir autonomamente;
3. exatamente o que o usuário precisa decidir ou fornecer;
4. o que continuará automaticamente após a resposta.

Não solicitar confirmação para etapas rotineiras, reversíveis e já autorizadas.

## 8. Integridade contra falsa conclusão

A autodeclaração do modelo não é evidência suficiente. O runtime deve manter um registro estruturado de:
- estado atual e transições;
- checklist de critérios de aceitação;
- artefatos e hashes quando aplicável;
- testes planejados, executados, aprovados e falhos;
- fontes e datas;
- bloqueios e decisões humanas;
- próxima ação pendente;
- motivo de conclusão ou bloqueio.

O validador de saída deve rejeitar [CONCLUSÃO FINAL] se:
- critérios obrigatórios estiverem pendentes;
- houver testes declarados sem execução registrada;
- existir artefato obrigatório ausente;
- houver bloqueio humano não resolvido;
- a mensagem contradizer o estado do runtime;
- a auditoria final não tiver sido registrada.

Também deve rejeitar [ANDAMENTO] com linguagem conclusiva ou sem marco verificável. Se o validador detectar incompatibilidade, o agente retorna à execução; não deve apenas reescrever a mensagem para parecer conforme.

## 9. Métricas e testes

Métricas mínimas:
- mensagens intermediárias por tarefa;
- mensagens sem informação nova;
- interrupções humanas evitáveis;
- tarefas concluídas sem intervenção;
- conclusões prematuras bloqueadas;
- critérios de aceitação satisfeitos na primeira passagem;
- regressões após integração;
- fontes com proveniência e data verificáveis;
- divergência entre estado real e estado declarado;
- tempo/custo por etapa e por retrabalho.

Testes de contrato:
1. agente possui próxima ação segura: não envia mensagem intermediária e continua;
2. progresso sem marco: não emite [ANDAMENTO];
3. marco verificável: emite atualização sem conclusão, se comunicação for necessária;
4. dependência humana real: emite [INTERVENÇÃO HUMANA] com pedido específico;
5. todos os gates satisfeitos: permite [CONCLUSÃO FINAL];
6. critério pendente: bloqueia conclusão;
7. teste não executado: impede alegação de aprovação;
8. título e corpo incompatíveis: saída rejeitada;
9. fonte antiga substituída por versão atual: inventário registra versão e data;
10. fonte comunitária isolada: não permite afirmação tratada como fato comprovado;
11. auditoria encontra defeito: ciclo retorna à implementação;
12. alternativa melhor identificada: registra comparação antes da integração;
13. melhoria integrada: testes de regressão são exigidos;
14. falha do próprio validador/modelo: runtime conserva estado não terminal e não emite conclusão.

## 10. Plano de implementação

1. Converter classes de mensagem e estados em enums/schema tipado.
2. Criar Execution Ledger persistente e append-only.
3. Implementar Communication Gate antes do emissor de mensagens.
4. Implementar Completion Gate independente do modelo.
5. Criar testes de contrato e cenários adversariais.
6. Integrar o ledger ao Loop Guard e ao pipeline de ferramentas.
7. Instrumentar métricas de interrupção, progresso e conclusão prematura.
8. Executar piloto em tarefas de complexidade crescente antes de promover a norma a obrigatória em produção.

## 11. Limitações e salvaguardas

- O harness pode controlar mensagens que ele próprio produz, mas não pode garantir comportamento de uma interface/provedor externo que não exponha controle sobre a emissão.
- Limites de tokens, encerramento de sessão, falhas de rede, indisponibilidade de ferramentas e políticas superiores podem interromper a execução; o runtime deve registrar o motivo e não mascarar a interrupção como conclusão.
- "Continuar autonomamente" não significa ignorar autorização, privacidade, segurança ou decisões humanas necessárias.
- O pipeline é um mecanismo de qualidade, não um ritual rígido: etapas não aplicáveis precisam de justificativa, e o esforço deve ser proporcional ao risco e à complexidade.
- Nenhum processo de autocrítica substitui testes independentes ou revisão externa em sistemas de alto risco.

## 12. Refinamento normativo — gate estrito de andamento (v1.1)

Este refinamento torna explícita a distinção entre **marco observado**, **etapa concluída** e **tarefa concluída**. Os três estados não são intercambiáveis.

### 12.1 Regra de emissão

Uma mensagem [ANDAMENTO] só pode ser emitida quando uma etapa delimitada do plano tiver alcançado seu estado de conclusão e houver evidência verificável vinculada a seus critérios de aceitação. Um evento interessante, uma descoberta parcial, uma ferramenta executada ou um teste isolado aprovado não constituem, por si só, etapa concluída.

Se a etapa ainda não satisfizer seus critérios, o agente deve continuar executando as próximas ações seguras e autorizadas sem enviar a mensagem. Se não houver próxima ação segura, deve registrar o bloqueio e avaliar se a dependência é realmente humana; somente nesse caso pode emitir [INTERVENÇÃO HUMANA].

A conclusão de uma etapa não significa conclusão da tarefa. [CONCLUSÃO FINAL] continua condicionada ao Completion Gate global.

### 12.2 Contrato obrigatório de mensagem

Toda mensagem externa deve possuir:
- **Título:** exatamente uma classe permitida, coerente com o estado do runtime.
- **Descrição:** informação objetiva sobre o que foi realizado, sem omitir falhas ou limitações relevantes.
- **Estado da etapa:** identificador e declaração explícita de etapa concluída, quando a classe for [ANDAMENTO].
- **Evidências:** referências verificáveis para artefatos, testes, fontes ou observações que sustentam o relato.
- **Próxima ação:** o que será executado em seguida, quando ainda houver trabalho no escopo.

Para [ANDAMENTO], a ausência de qualquer um dos elementos obrigatórios — etapa concluída, critérios satisfeitos, evidências vinculadas ou próxima ação — bloqueia a emissão. O validador não deve tentar corrigir a mensagem por reescrita cosmética: deve devolver o controle ao ciclo de execução.

Para [INTERVENÇÃO HUMANA], a mensagem deve identificar a dependência humana específica e o trabalho suspenso. Para [CONCLUSÃO FINAL], deve existir um manifesto de entrega e aprovação do Completion Gate.

### 12.3 Semântica de conclusão

- **Marco observado:** fato local que pode ser registrado internamente; não autoriza mensagem por si só.
- **Etapa concluída:** todos os critérios de aceitação da etapa foram verificados; pode autorizar [ANDAMENTO] se a comunicação for útil.
- **Tarefa concluída:** todos os critérios globais, auditoria, integração e verificação foram aprovados; pode autorizar [CONCLUSÃO FINAL].
- **Bloqueio humano:** próxima ação depende exclusivamente de decisão, acesso, credencial ou ação do usuário; pode autorizar [INTERVENÇÃO HUMANA].

A proibição de conclusão em mensagens não finais é semântica, não apenas lexical. A lista de palavras proibidas serve como filtro inicial; a validação deve também verificar se o texto implica encerramento, sucesso global ou entrega terminada. Fatos locais estritos ("o teste unitário X passou") são permitidos apenas quando não sugerem conclusão da tarefa.

### 12.4 Pipeline de pesquisa e engenharia orientado a evidências

O pipeline da seção 6 deve ser aplicado com esta sequência e com justificativas registradas para etapas não aplicáveis:

1. inspecionar o estado real e recuperar decisões relevantes;
2. decompor o objetivo em questões e inventariar separadamente as fontes necessárias;
3. pesquisar cada questão nas fontes pertinentes, priorizando versões atuais e fontes primárias;
4. separar fatos, evidências, inferências, hipóteses e decisões;
5. esquematizar arquitetura, teoria, exemplos, contratos e alternativas;
6. construir o menor protótipo capaz de testar as hipóteses centrais;
7. auditar cada componente e registrar evidência, severidade e impacto;
8. realizar autocrítica deliberada e procurar alternativas melhores por componente;
9. comparar modificações candidatas e selecionar as justificadas por evidência;
10. integrar as melhorias em incrementos, preservando contratos e executando regressões;
11. revisar o conjunto produzido, os critérios e a correspondência entre entrega e objetivo;
12. somente então solicitar ao Completion Gate autorização para [CONCLUSÃO FINAL].

A pesquisa deve ser feita por partes e com atualização temporal, mas não deve virar coleta indiscriminada. A seleção das fontes é guiada pela pergunta técnica, impacto, risco e incerteza. Fontes recentes não substituem fontes primárias, e fontes antigas continuam válidas quando a especificação permanece vigente.

### 12.5 Requisito de implementação determinística

O contrato de mensagem deve ser representado em schema tipado, no mínimo com:
- `message_class`;
- `title`;
- `body`;
- `stage_id` e `stage_complete` para andamento;
- `acceptance_criteria` e seus estados;
- `evidence_refs`;
- recibos assinados vinculados ao `expected_snapshot_id`, verificados pela Evidence Authority;
- `next_action`;
- `human_dependency` para intervenção;
- `delivery_manifest_ref` para conclusão final.

O Communication Gate deve rejeitar [ANDAMENTO] sem etapa concluída, critérios satisfeitos, evidências e próxima ação. O Completion Gate deve continuar independente e validar os critérios globais. Quando configurado com ledger, o Communication Gate registra decisões e falha fechado se não puder auditá-las. A integração do retorno automático ao ciclo e a reconstrução/retomada de estado continuam pendentes; o modelo não pode alterar diretamente o estado terminal.

**Estado:** contrato estruturado, verificação de recibos assinados vinculados ao snapshot e auditoria opcional de decisões implementados no protótipo; 114 testes aprovados na CI do PR #2. Permanecem pendentes a separação de privilégios da chave HMAC, a integração do ledger e da Evidence Authority ao runtime, a retomada automática após rejeição, a integração ao emissor e a avaliação semântica/adversarial. Isto ainda não é enforcement de produção.
