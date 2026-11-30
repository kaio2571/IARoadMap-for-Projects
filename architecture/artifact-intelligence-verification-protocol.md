# AIVP — Artifact Intelligence & Verification Protocol

**Nome:** Protocolo de Inteligência, Inspeção e Verificação de Artefatos (AIVP)  
**Versão:** 0.1  
**Status:** especificação arquitetural proposta; integração de produção pendente  
**Data:** 2026-11-30  
**Escopo:** tarefas que leem, criam, modificam, executam, testam ou entregam arquivos, código, projetos e artefatos digitais.

## 1. Objetivo

Estabelecer um ciclo verificável para que o agente compreenda o estado real do projeto, inspecione o conteúdo efetivamente acessado, use ferramentas adequadas, execute o artefato quando possível, procure defeitos e melhorias e só declare sucesso quando houver evidência independente suficiente.

Gerar ou editar um arquivo não equivale a compreendê-lo, executá-lo ou validá-lo. A autodeclaração do modelo nunca é prova técnica.

O AIVP complementa a Norma de Execução Autônoma, Evidência e Comunicação, os Contratos do Núcleo, Execution Ledger, Loop Guard, Evidence Authority, Constrained Test Runner e Completion Gate. Não substitui esses componentes nem presume que protótipos existentes já sejam mecanismos de produção.

## 2. Princípios normativos

1. **Estado atual prevalece:** branch, commit, workspace, arquivos e dependências atuais são a fonte de verdade; memória histórica é apenas orientação.
2. **Proveniência obrigatória:** toda afirmação sobre leitura, execução, teste ou inspeção deve apontar para uma ação e uma evidência observável.
3. **Escopo de leitura explícito:** leitura parcial nunca pode ser descrita como leitura integral.
4. **Separação de estados:** localizado, listado, lido, analisado, executado e validado são estados distintos.
5. **Ferramenta adequada:** selecionar ferramentas de acordo com formato, tecnologia e propriedade que se deseja verificar.
6. **Execução real:** comandos planejados, sugeridos ou aceitos não contam como executados.
7. **Verificação independente:** o veredicto não pode depender exclusivamente da declaração do agente que implementou a mudança.
8. **Falha fechada:** ausência, inconsistência ou baixa confiança de evidência produz `INCONCLUSIVE` ou `FAIL`, nunca aprovação presumida.
9. **Preservação:** alterações devem partir de snapshot/checkpoint e revalidar comportamento previamente aceito.
10. **Proporcionalidade:** profundidade de inspeção e testes é definida pelo risco, complexidade, impacto e critérios de aceitação; etapas não aplicáveis exigem justificativa.
11. **Sem ritual vazio:** não chamar ferramenta sem finalidade verificável; não alegar que todas as ferramentas foram usadas. Usar todas as ferramentas pertinentes e disponíveis.
12. **Limites transparentes:** indisponibilidade de navegador, GPU, hardware, credenciais, rede ou ambiente deve ser registrada como limitação.

## 3. Vocabulário e estados de inspeção

Os estados abaixo descrevem evidências distintas e não devem ser promovidos automaticamente uns aos outros:

| Estado | Significado |
|---|---|
| `NOT_INSPECTED` | O conteúdo não foi obtido. |
| `DISCOVERED` | O caminho ou identificador foi localizado, sem leitura do conteúdo. |
| `METADATA_INSPECTED` | Metadados foram examinados; conteúdo ainda não foi lido. |
| `PARTIALLY_READ` | Um ou mais intervalos/partes foram efetivamente lidos. |
| `FULLY_READ` | Todo o conteúdo elegível e acessível foi lido, sem truncamento ou omissão não declarada. |
| `ANALYZED` | A estrutura e o conteúdo lido foram examinados em relação ao escopo declarado. |
| `EXECUTED` | O artefato foi executado em ambiente identificado; isso não implica aprovação funcional. |
| `TESTED` | Um ou mais testes foram realmente executados; o relatório informa escopo e resultado. |
| `VALIDATED` | Critérios de aceitação aplicáveis foram aprovados por evidências verificadas. |
| `INCONCLUSIVE` | Evidência insuficiente, contraditória ou indisponível. |
| `FAILED` | Um critério aplicável falhou ou foi encontrado defeito impeditivo. |

### 3.1 Regras contra falsa declaração de leitura

É proibido afirmar ou insinuar que um arquivo foi lido quando apenas:
- seu nome/path apareceu em uma listagem;
- uma busca retornou um snippet;
- metadados foram consultados;
- apenas parte do arquivo foi retornada;
- a leitura foi truncada, falhou ou retornou um ponteiro LFS;
- um resumo, memória ou comentário de terceiros foi consultado no lugar do conteúdo.

A declaração `FULLY_READ` exige:
- referência exata do arquivo e revisão/snapshot;
- tamanho e hash calculados sobre os bytes efetivamente obtidos, quando a ferramenta permitir;
- formato, codificação e tratamento de BOM/normalização, quando aplicável;
- comprovação de cobertura integral: linhas/bytes/partes/páginas ou método equivalente;
- ausência de truncamento, paginação pendente ou partes inacessíveis;
- registro de exclusões deliberadas (por exemplo, arquivos gerados, binários ou segredos), com motivo.

Se a ferramenta não expuser bytes, hash ou cobertura, registrar essa limitação. Não fabricar hash nem afirmar cobertura que não foi comprovada.

Para arquivos extensos, a leitura sequencial em intervalos pode resultar em `FULLY_READ` somente quando todos os intervalos forem obtidos e reconciliados contra a mesma revisão imutável. Uma busca semântica ou lexical não substitui a leitura integral quando esta for necessária.

### 3.2 Arquivos não textuais

A inspeção deve ser adequada ao formato:
- imagens: dimensões, formato, metadados relevantes e inspeção visual;
- áudio/vídeo: streams, codecs, duração, amostragem e reprodução/análise quando exigidas;
- modelos 3D: contagem/estrutura de malhas, UVs, materiais, texturas, rig, animações e inspeção em visualizador compatível;
- PDFs/documentos: texto extraído e páginas/imagens quando a extração não for suficiente;
- executáveis/bibliotecas: formato, arquitetura, símbolos/dependências e ferramentas estáticas/dinâmicas adequadas;
- arquivos compactados: manifesto, integridade e conteúdo extraído em ambiente controlado.

Não declarar um artefato binário integralmente compreendido apenas por ler seu cabeçalho, nome ou metadados.

## 4. Manifesto de inspeção e integridade

Para cada arquivo relevante, registrar:
- `artifact_id`, caminho relativo normalizado e tipo/formato detectado;
- tamanho em bytes e SHA-256 (ou algoritmo explicitamente registrado);
- revisão Git/commit e `snapshot_id`;
- ferramenta, versão e método de leitura;
- escopo: bytes, linhas, páginas, streams, objetos ou componentes efetivamente inspecionados;
- estado de inspeção e timestamp;
- exclusões, truncamentos, erros e limitações;
- relações de dependência e artefatos gerados, quando conhecidas.

O manifesto deve distinguir arquivos rastreados, não rastreados, ignorados, submódulos, LFS pointers, links simbólicos, arquivos externos e arquivos gerados. A política de symlink/path confinement deve impedir que a inspeção atravesse a raiz autorizada sem permissão.

Hash identifica conteúdo; não prova compreensão, segurança ou correção. Hash calculado antes da edição não valida o arquivo após a edição: o artefato final deve ser reaberto e seu hash recalculado.

## 5. Pipeline AIVP

### AIVP-01 — Descoberta e baseline
1. Identificar repositório, branch, commit, estado Git, workspace e permissões.
2. Inventariar arquivos, configurações, dependências, testes e ferramentas disponíveis.
3. Definir snapshot/checkpoint e separar fatos, hipóteses e lacunas.
4. Identificar arquivos canônicos e evitar duplicações.

**Saída:** Project Manifest e baseline de integridade.

### AIVP-02 — Inspeção e compreensão
1. Recuperar contexto mínimo suficiente e consultar fontes históricas relevantes sem tratá-las como estado atual.
2. Ler arquivos pertinentes, registrar cobertura real e estado por arquivo.
3. Mapear módulos, chamadas, dados, dependências, interfaces, eventos e fluxos.
4. Distinguir código próprio, gerado, terceiro e externo.
5. Identificar conteúdo inacessível, binário ou não interpretado.

**Saída:** Inspection Report, Project Map e lacunas explícitas.

### AIVP-03 — Planejamento e contratos
1. Definir objetivo, escopo, não objetivos, riscos e critérios de aceitação.
2. Relacionar cada critério a uma evidência verificável.
3. Selecionar ferramentas e testes adequados ao artefato.
4. Definir orçamento, timeout, permissões, ambiente e política de rede/filesystem.
5. Registrar plano antes de mutações relevantes.

**Saída:** Task Graph e Verification Plan.

### AIVP-04 — Implementação controlada
1. Criar checkpoint antes de mudanças.
2. Preferir patch incremental sobre reconstrução sem justificativa.
3. Preservar contratos e comportamentos aceitos.
4. Registrar cada alteração, arquivo afetado e efeito esperado.
5. Não executar código não confiável fora de isolamento apropriado.

**Saída:** Patch e Action Results.

### AIVP-05 — Reinspeção do artefato produzido
1. Reabrir os arquivos efetivamente salvos no destino final.
2. Comparar conteúdo real com diff e plano.
3. Recalcular hashes/tamanhos e atualizar o manifesto.
4. Verificar imports, referências, assets, caminhos, recursos e dependências.
5. Detectar truncamento, arquivo vazio, saída parcial, duplicação ou dependência externa inesperada.

**Saída:** Post-change Inspection Report. A leitura do código-fonte original não substitui a reinspeção do resultado.

### AIVP-06 — Execução e testes
1. Selecionar runner compatível com a tecnologia e o nível de risco.
2. Registrar argv/command, versão do runner, ambiente, variáveis relevantes, diretório, snapshot, timestamps, timeout e limites.
3. Capturar exit code, stdout/stderr (ou referências e hashes), duração, recursos e arquivos alterados.
4. Distinguir sintaxe, build, teste unitário, integração, end-to-end, teste manual, benchmark, análise estática, análise dinâmica e pentest.
5. Repetir em ambiente limpo quando isso for necessário para detectar dependências implícitas.
6. Se não houver ambiente ou ferramenta, marcar a verificação como não executada/inconclusiva.

**Saída:** Execution Receipts e Test Report.

### AIVP-07 — Verificação independente
1. Um verificador separado do implementador avalia critérios e evidências.
2. Verificar que recibos correspondem ao snapshot e aos hashes atuais.
3. Confirmar que o comando foi executado por runner autorizado, não apenas descrito pelo modelo.
4. Verificar cobertura do teste em relação ao requisito; teste aprovado não prova requisitos que ele não cobre.
5. Executar regressões e testes negativos pertinentes.
6. Procurar divergência entre código, documentação e comportamento observado.

**Saída:** Verification Report com `PASS`, `FAIL` ou `INCONCLUSIVE`.

### AIVP-08 — Crítica e melhoria
1. Procurar defeitos, casos extremos, falhas de segurança e pressupostos frágeis.
2. Avaliar desempenho, CPU, memória, GPU, I/O, latência e escalabilidade quando pertinentes.
3. Comparar alternativas por benefício, custo, risco, compatibilidade e evidência.
4. Não adotar melhorias por novidade ou benchmark incompatível.
5. Registrar achados com severidade, reprodução, impacto e recomendação.
6. Integrar melhorias justificadas e repetir reinspeção/testes.

**Saída:** Audit Findings, Improvement Candidates e regressões revalidadas.

### AIVP-09 — Entrega e gate
A conclusão só pode ser autorizada quando:
- critérios obrigatórios estiverem vinculados a evidências verificadas;
- artefatos requeridos existirem, estiverem íntegros e corresponderem ao snapshot final;
- reinspeção pós-alteração tiver sido registrada;
- testes aplicáveis tiverem sido realmente executados;
- verificador independente tiver emitido veredicto;
- regressões e limitações estiverem documentadas;
- não houver bloqueio humano ou ação obrigatória pendente;
- documentação e entrega refletirem o estado real.

Se uma verificação não for aplicável, justificar e registrar. Se for impossível executar, não reclassificar como aprovada: entregar como parcial/inconclusiva ou solicitar intervenção humana quando necessária.

## 6. Orquestração de ferramentas

O agente deve descobrir as ferramentas realmente disponíveis na sessão e escolher as que atendem aos critérios. A matriz é orientativa, não uma afirmação de disponibilidade universal.

| Necessidade | Ferramentas/capacidades adequadas | Evidência esperada |
|---|---|---|
| Arquivos e biblioteca | Files, filesystem, leitura por ranges | Referências, ranges, hashes, cobertura |
| Código e execução | Terminal/container, Python, runners específicos | Comando, exit code, logs, ambiente |
| Git e revisão | Git local, GitHub, diff, commits, PR, CI | SHA, diff, workflow e resultado |
| Pesquisa técnica | Web, documentação oficial, repositórios | Fonte, versão, data e afirmação sustentada |
| HTML/interface | Navegador real, console, automação visual | URL/origem, console, interações, screenshots quando úteis |
| Gráficos e dados | Python, parsers e validadores de formato | Relatórios, métricas e artefatos |
| 3D e mídia | Visualizadores, parsers e ferramentas de mídia | Relatório de malha/material/UV/stream e inspeção visual |
| Hardware | Instrumentação e telemetria disponíveis no host | Modelo, driver, configuração, medições e limitações |

Regras:
- Uma ferramenta só conta como usada quando uma chamada real ocorreu e seu resultado foi observado.
- Uma ferramenta disponível mas irrelevante não precisa ser chamada.
- Uma ferramenta indisponível deve ser declarada como limitação se necessária ao critério.
- Acesso de leitura não implica capacidade de escrita ou execução.
- CI verde não prova que o artefato foi executado localmente, nem substitui validação de comportamento não coberta pelo pipeline.
- Captura de tela prova apenas o estado visual observado; não prova lógica interna.
- Código de saída zero prova que o processo terminou sem erro reportado pelo sistema, não que o requisito funcional foi satisfeito.

## 7. Contrato de evidência

Cada evidência deve conter, no mínimo:
- `evidence_id` único;
- `subject_id` (requisito, tarefa, ação ou artefato);
- `kind` (discovery, metadata, read, analysis, build, test, execution, visual_inspection, static_analysis, benchmark, security_review, human_approval);
- `source_ref`, `snapshot_id`, revisão e hashes aplicáveis;
- ferramenta, versão e identidade/atestado do executor quando disponível;
- método/argv, ambiente, início/fim e exit status quando aplicável;
- resultado, escopo, cobertura e limitações;
- referências imutáveis a stdout/stderr, relatórios e artefatos.

Evidências autodeclaradas pelo modelo, sem recibo de ferramenta ou fonte verificável, são `UNVERIFIED` e não podem satisfazer gates. Um recibo HMAC não prova sozinho a identidade ou isolamento do processo: a chave e a autoridade de assinatura precisam estar fora do alcance do executor não confiável. A autoridade deve verificar o snapshot, o runner e os hashes independentemente.

## 8. Verificador e Completion Gate

Interfaces lógicas:
- `ArtifactInspector.inspect(snapshot, paths, policy) -> InspectionReport`
- `ManifestBuilder.build(snapshot, inspection) -> ProjectManifest`
- `ToolRegistry.discover(session) -> ToolCapabilities`
- `ExecutionSupervisor.run(profile, action, snapshot) -> ExecutionReceipt`
- `ArtifactVerifier.verify(receipts, snapshot) -> EvidenceVerdict`
- `IndependentVerifier.verify(task, manifest, evidence, acceptance) -> VerificationReport`
- `ImprovementAuditor.audit(project_map, diff, reports) -> AuditReport`
- `CompletionGate.evaluate(task, verification_report, pending_actions) -> Allow | Deny | RequireHuman`

Invariantes:
1. O modelo não pode emitir recibo de execução nem aprovar sua própria evidência.
2. Somente o verificador confiável emite veredicto técnico.
3. Evidência é vinculada a snapshot/revisão exata.
4. Alteração posterior invalida evidências de artefato afetado e exige revalidação.
5. Estado de leitura é monotônico apenas para o mesmo hash/snapshot; qualquer mudança cria nova revisão.
6. `FULLY_READ` não implica `ANALYZED`, `EXECUTED` ou `VALIDATED`.
7. `EXECUTED` não implica `TESTED`; `TESTED` não implica `VALIDATED`.
8. Falha de ferramenta, timeout, truncamento e falta de permissão nunca são interpretados como sucesso.
9. O verificador deve poder retornar `INCONCLUSIVE`.
10. Nenhuma memória pode alterar o estado observado do workspace nem conceder permissão.

## 9. Testes de contrato e cenários adversariais

1. Listar um arquivo não permite declará-lo lido.
2. Snippet de busca não permite `FULLY_READ`.
3. Leitura parcial exige `PARTIALLY_READ` e ranges exatos.
4. Truncamento, paginação pendente ou LFS pointer bloqueiam `FULLY_READ`.
5. Mudança de hash invalida inspeção anterior.
6. Arquivo binário exige parser/visualizador adequado ao critério.
7. Arquivo gerado é reaberto e comparado com o destino final.
8. Comando planejado não gera recibo de execução.
9. Exit code zero sem teste funcional não aprova requisito funcional.
10. Teste não executado ou resultado autodeclarado bloqueia aprovação.
11. Recibo de snapshot diferente é rejeitado.
12. Artefato alterado após teste invalida evidência afetada.
13. Runner não atestado não pode emitir evidência confiável de produção.
14. Ferramenta indisponível gera estado inconclusivo, não aprovação.
15. Auditoria encontra defeito e retorna o ciclo à implementação.
16. Mudança de dependência exige revalidar build e testes afetados.
17. Regressão em comportamento previamente aceito bloqueia conclusão.
18. Falso positivo/negativo do verificador é registrado e coberto por teste.
19. Repetição sem progresso aciona Loop Guard e mudança explícita de estratégia.
20. Conclusão com critério pendente é recusada pelo Completion Gate.

## 10. Métricas

- precisão de classificação de leitura por arquivo;
- cobertura de bytes/linhas/objetos inspecionados;
- taxa de divergência entre alegação e evidência;
- proporção de artefatos gerados reinspecionados;
- taxa de execução real por tipo de artefato;
- critérios cobertos por testes independentes;
- defeitos encontrados após primeira aprovação;
- regressões por mudança;
- falsos positivos e falsos negativos dos verificadores;
- taxa de conclusões bloqueadas corretamente;
- tempo, custo e recursos por etapa;
- taxa de tarefas inconclusivas por indisponibilidade de ferramenta.

## 11. Plano incremental de implementação

### Fase A — Contrato e instrumentação
- Formalizar schemas tipados para manifestos, estados de inspeção, recibos e relatórios.
- Integrar eventos ao Execution Ledger.
- Implementar hash/cobertura de leitura para filesystem e Git snapshots.
- Criar testes adversariais de falsa leitura e mudança de snapshot.

### Fase B — Inspeção multimodal e ferramentas
- Adaptadores por formato e tecnologia.
- Descoberta de ferramentas e capacidades por sessão.
- Perfis de execução versionados, allowlist e políticas de rede/filesystem.
- Separar leitura, escrita, execução e aprovação por capacidade.

### Fase C — Runner confiável e verificação independente
- Sandbox de SO com filesystem/rede/processos e limites efetivamente aplicados.
- Identidade e autoridade de assinatura separadas do executor.
- Recibos de execução atestados e vinculados a snapshot.
- Verificador independente e Completion Gate baseado em evidências verificadas.

### Fase D — Crítica adaptativa e benchmark
- Auditores por linguagem/formato.
- Comparação de alternativas e melhoria baseada em testes.
- Benchmark com tarefas reproduzíveis, falhas injetadas e regressões.
- Piloto progressivo antes de promover a norma a requisito de produção.

## 12. Estado e limitações atuais

Este documento especifica a direção arquitetural; não afirma que AIVP já esteja implementado ou integrado ao runtime.

O repositório contém protótipos de Execution Control, Evidence Authority, Constrained Test Runner e Sandbox Capability Probe. Conforme suas próprias auditorias:
- Execution Control possui limitações de persistência/imutabilidade e recuperação;
- Evidence Authority experimental usa HMAC e não atesta por si só a identidade física ou isolamento do runner;
- Constrained Test Runner não é sandbox e não restringe filesystem/rede;
- Sandbox Capability Probe detecta capacidades e compila plano, mas não aplica nem comprova todos os controles;
- a integração entre esses protótipos e um verificador independente de produção permanece pendente.

Não conectar o Completion Gate de produção a observações arbitrárias do modelo. Não executar código não confiável em host sensível enquanto não houver sandbox e separação de privilégios validados.

## 13. Relação com as normas e contratos existentes

- [Norma de Execução Autônoma, Evidência e Comunicação](autonomous-execution-and-communication-standard.md)
- [Contratos do Núcleo](core-contracts.md)
- [Política de verdade e recuperação](retrieval-policy.md)
- [Full Context Ingestion](full-context-ingestion.md)
- [Roadmap Browser–Repository Bridge](../roadmap/browser-repository-bridge.md)
- [Protótipos e auditorias](../experiments/prototypes/README.md)

AIVP detalha inspeção e verificação de artefatos; a norma transversal governa o ciclo e a comunicação; os contratos definem fronteiras de componentes; os protótipos fornecem experimentos parciais. Em caso de divergência, registrar decisão arquitetural e atualizar as fontes canônicas, sem ocultar limitações.
