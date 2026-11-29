# Roadmap — Browser–Repository Bridge

Data: 2026-11-28  
Status geral: pesquisa e especificação em consolidação; nenhum código de extensão/agente implementado neste repositório.

## Objetivo final

Conectar diferentes IAs a um repositório local em tempo real por meio de adaptadores, mantendo o núcleo local independente de fornecedor e preservando integridade, segurança, proveniência e capacidade de retomada.

## Regra de continuidade e integridade

Continuar automaticamente enquanto a próxima etapa puder ser executada com os recursos disponíveis. Interromper somente quando depender de ação exclusivamente humana, decisão subjetiva/artística, permissão/credencial inacessível, risco irreversível sem cobertura ou limitação técnica real.

Fluxo obrigatório:
1. inspecionar estado real;
2. formular plano e critérios;
3. executar a menor alteração útil;
4. testar;
5. corrigir em até duas rodadas por problema;
6. avançar;
7. consolidar evidências e documentação;
8. repetir.

Não afirmar conclusão sem artefato e evidência. Não substituir inspeção atual por memória. Não enfraquecer componente validado para acelerar expansão. Não criar duplicatas quando uma fonte canônica pode ser estendida.

## Norma transversal de execução e comunicação

A execução deste roadmap também obedece a [Norma de Execução Autônoma, Evidência e Comunicação](../architecture/autonomous-execution-and-communication-standard.md).

Requisitos incorporados:
- decidir antes de cada mensagem se ela é necessária; se houver próxima ação segura e autorizada, continuar sem interromper o usuário;
- classificar o título de toda mensagem externa como [EXECUÇÃO DO USUÁRIO], [ANDAMENTO], [INTERVENÇÃO HUMANA] ou [CONCLUSÃO FINAL];
- não permitir linguagem de conclusão em mensagens de andamento;
- exigir marco verificável para atualizações intermediárias;
- usar pipeline de inspeção, planejamento, inventário e pesquisa por partes, arquitetura, protótipo, auditoria, autocrítica, comparação de alternativas, integração e verificação final;
- impedir conclusão por autodeclaração: critérios, artefatos, testes e auditoria devem estar registrados;
- solicitar intervenção humana somente diante de dependência humana real.

A norma é uma especificação, não uma capacidade já implementada. Sua aplicação automatizada depende dos gates de execução, ledger, validador de comunicação e testes previstos no próprio documento.

### Refinamento do gate de comunicação — 2026-11-28

A norma v1.1 diferencia marco observado, etapa concluída e tarefa concluída. Uma atualização [ANDAMENTO] exige etapa concluída, critérios satisfeitos, evidências vinculadas e próxima ação explícita. Marco parcial não autoriza emissão. A conclusão global permanece exclusiva do Completion Gate.

Pendências de implementação:
- [x] Estender o schema experimental de mensagem com stage_id, stage_complete, acceptance_criteria, evidence_refs e next_action.
- [x] Alterar CommunicationGate para bloquear andamento sem etapa formalmente concluída, critérios satisfeitos e evidências vinculadas.
- [ ] Exigir descrição estruturada do que foi feito e do próximo passo.
- [x] Criar testes negativos para etapa incompleta, critérios não satisfeitos, evidência ausente, próxima ação ausente e campos malformados; manter os testes lexicais existentes.
- [x] Exigir no protótipo EvidenceAuthority, recibos HMAC válidos, teste bem-sucedido/artefato íntegro e snapshot esperado antes de permitir [ANDAMENTO].
- [x] Registrar decisões ALLOW/SUPPRESS/REJECT no ledger append-only quando configurado; falhar fechado se a gravação falhar.
- [ ] Separar a chave de assinatura do executor e integrar a autoridade por processo isolado/atestado.
- [ ] Conectar o controlador ao resultado do gate para retomar automaticamente a execução após SUPPRESS/REJECT.
- [x] Testar ausência de recibo, divergência de snapshot e ausência de EvidenceAuthority no gate de andamento.
- [ ] Ampliar testes semânticos/adversariais para linguagem de conclusão implícita, negação, citação e paráfrases.
- [ ] Validar falsos positivos/negativos do detector semântico; o filtro lexical atual não é prova suficiente.
- [ ] Integrar o contrato ao emissor de mensagens e executar piloto antes de declarar enforcement.

### Próxima integração — Policy Core e Prompt Assembler

- [x] Especificar manifesto versionado de políticas, escopos, precedência e supersessão nos documentos de arquitetura.
- [x] Especificar trust store local e verificação de commit/assinatura/digest; não confiar apenas no nome da branch.
- [x] Prototipar validação de manifesto/commit, trust store, hashes, revisão anti-rollback em memória e fallback last-known-good em indisponibilidade transitória.
- [x] Implementar protótipo SQLite para persistir revisão anti-rollback e cache last-known-good entre reinícios, com transação e checksum de corrupção acidental.
- [ ] Integrar store ao agente de produção e endurecer permissões/segredos; checksum local não protege contra adulteração privilegiada.
- [x] Especificar context.prepare com regras obrigatórias, recuperação seletiva e budget sem truncamento silencioso.
- [ ] Prototipar context.prepare com regras obrigatórias, recuperação seletiva e budget sem truncamento silencioso.
- [x] Especificar receipt de entrega com modo SYSTEM_CHANNEL/USER_PREAMBLE/MANUAL/UNSUPPORTED.
- [ ] Prototipar receipt de entrega e validar cada adaptador real.
- [x] Testar signatário não confiável, hash adulterado, commit divergente, path traversal, rollback, revisão repetida, budget insuficiente e modo UNSUPPORTED.
- [ ] Testar prompt injection em arquivos não listados, conflitos/supersessão e tentativa de autoprovação pelo modelo.

## Trabalho transversal pendente
- [x] Definir enums iniciais para classes de mensagem e estados.
- [x] Implementar máquina de estados com transições permitidas, estado terminal e bloqueio/retomada humana.
- [x] Criar protótipo SQLite de Execution Ledger com cadeia SHA-256 e triggers contra UPDATE/DELETE comuns.
- [x] Criar Communication Gate e Completion Gate independentes do modelo.
- [x] Criar testes unitários iniciais para supressão, classificação e bloqueio de conclusão.
- [x] Cobrir transições inválidas, retomada após bloqueio e adulteração do ledger após remoção de trigger.
- [x] Validar os testes no GitHub Actions: 38 testes aprovados no commit 0e1a008916242adc18637e7cd4e7135bb06744c8 ([execução CI](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46199995136)).
- [x] Testar append concorrente e reabertura do ledger após encerramento.
- [ ] Ampliar testes adversariais (crash injection durante commit, entradas malformadas, falsos positivos/negativos e recuperação automática de estado).
- [ ] Integrar métricas ao Loop Guard e ao runtime quando este existir.
- [x] Implementar protótipo de runner com perfis fixos, sem shell, limites POSIX, timeout e captura de saída limitada.
- [ ] Validar sandbox de SO, restrição de filesystem/rede e identidade de runner; o protótipo atual não é sandbox nem emite recibos assinados.
- [ ] Integrar runner isolado à Evidence Authority somente após atestação e separação de privilégios.

## Estado confirmado em 2026-11-28

- Pesquisa geral de engenharia assistida por modelos documentada.
- Arquitetura inicial e contratos lógicos documentados.
- Política de verdade e recuperação documentada.
- Loop Guard experimental documentado; 17 testes locais são reportados no README, sem validação remota de CI afirmada.
- FCI documentado como proposta; ainda não implementado.
- Benchmark FCI vs Retrieval é protocolo proposto; ainda sem resultados.
- Pesquisa inicial sobre pontes browser-local concluída em documentação pública.
- Arquitetura Browser–Repository Bridge v0.1 criada; ainda não implementada.
- Comparação de PierCode, Web MCP Bridge e Agent360 é triagem documental, não auditoria de código ou segurança.
- WXT é candidato preferido para extensão, não decisão irreversível.
- Rust é candidato para agente local, sujeito a spike.
- MCP é adaptador opcional; não é o núcleo nem sinônimo de WebSocket.


### Pesquisa de isolamento Linux

- [x] Comparar bubblewrap, Landlock e systemd a partir das documentações primárias.
- [x] Registrar ADR-0004 com proposta em camadas e comportamento fail-closed.
- [x] Implementar capability probe e compilador de plano bubblewrap offline sem executar workload (67 testes aprovados na [CI](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200730922)).
- [ ] Validar o probe em hosts Linux reais e confirmar cgroup v2 delegado.
- [ ] Implementar Landlock, seccomp e cgroup supervisor; o plano atual apenas os declara como controles externos obrigatórios.
- [ ] Validar controles efetivos e testes negativos em ambiente Linux declarado.

A proposta é preliminar: bubblewrap como construtor de namespaces/filesystem view, Landlock e seccomp como defesa em profundidade, cgroups v2/systemd para recursos e ciclo de vida. O plano gerado é marcado `PLAN_ONLY_NOT_EXECUTABLE`; controles externos ainda não são aplicados. Nenhum componente foi testado quanto a escape neste repositório.

## Fases

### Fase 0 — Baseline e integridade documental
Status: em consolidação.
- [x] Reabrir README, arquitetura inicial, contratos, política de recuperação, FCI e benchmark.
- [x] Identificar divergência entre contexto seletivo como default e FCI como opção; manter estratégias complementares.
- [x] Registrar pesquisa específica sobre browser-to-local.
- [x] Corrigir promessa de universalidade: suporte é por adaptador e versão.
- [x] Separar protocolo de domínio, transporte e integração de interface.
- [ ] Revisar índice/links e registrar commit-base final.

Gate: documentos não podem contradizer as fontes de verdade nem declarar capacidades não testadas.

### Fase 1 — Auditoria de referências
Status: concluída como triagem estática parcial dos três projetos; nenhum foi executado nem submetido a pentest.
1. Auditoria estática parcial concluída para Web MCP Bridge, PierCode e Agent360; detalhes e commits em `research/browser-ai-bridge-comparison.md`.
   - Web MCP Bridge: referência funcional mais próxima; controles úteis, mas Origin sem identidade de extensão, token opcional, bind configurável e permissões amplas por servidor exigem redesenho.
   - PierCode: conceitos úteis de SafePath e autenticação; licença proíbe uso comercial sem autorização escrita, shell habilitado por padrão e sandbox não é isolamento de SO.
   - Agent360: bypass de raiz e shell arbitrário; não usar como base de segurança.
2. Fechar matriz de ameaça e contratos antes de qualquer spike mutável.
3. Auditorias futuras mais profundas (dinâmica, fuzzing, dependências) só se um padrão específico for candidato a adoção.

### Arquivado — checklist de auditoria original

1. Auditar código do Web MCP Bridge:
   - handshake e validação Origin/Host;
   - autenticação, CSRF e DNS rebinding;
   - parser e injeção de mensagens;
   - aprovação, armazenamento de permissões e logs;
   - tratamento de prompt injection;
   - testes, cobertura e falhas conhecidas;
   - licença por arquivo/componente.
2. Auditar PierCode:
   - resolução de caminhos e sandbox;
   - token por sessão;
   - validação de comandos;
   - execução de shell;
   - isolamento e limites;
   - extensão e adaptadores de plataforma;
   - licença e dependências.
3. Agent360 permanece referência secundária para loop e UI. A inspeção estática de `main.py` confirmou bypass de root para caminhos absolutos, comparação textual insegura de prefixo, shell livre via `shell=True`, exemplo de bind em 0.0.0.0 e CORS/PNA wildcard. Não reutilizar filesystem, shell ou configuração de rede/autorização.
4. Registrar commits, versões, licenças e evidências, sem copiar código ainda. As auditorias estáticas parciais de Agent360 e Web MCP Bridge estão registradas em `research/browser-ai-bridge-comparison.md`.

Gate: revisão de segurança e licença suficiente para decidir quais padrões podem ser reutilizados.

### Fase 2 — Contratos e threat model
Status: especificação inicial publicada; precisa passar por revisão adversarial e testes de contrato.
- [x] Definir ativos, fronteiras de confiança e matriz inicial T01–T16.
- [x] Definir envelope de request/response e operações read-only v0.
- [x] Definir sessão, nonce, capacidades, proveniência e erros normalizados.
- [ ] Revisar limites numéricos com benchmark de payload e carga.
- Definir schema de mensagens versionado.
- Definir identidade da sessão e autorização por capacidade.
- Definir lifecycle de request, cancelamento, timeout e idempotência.
- Definir limites de payload e paginação.
- Definir matriz de ameaças: página hostil, prompt injection, DNS rebinding, CSRF, symlink escape, path traversal, race condition, replay, extensão comprometida, agente local exposto.
- Especificar teste para cada mitigação.

Gate: todos os riscos críticos têm mitigação e teste verificável.

### Fase 3 — Spike read-only
- Extensão mínima WXT/TypeScript.
- Agente local mínimo (Rust candidato).
- Native Messaging e/ou loopback autenticado, comparados por testes.
- Handshake e seleção explícita do repositório.
- Ferramentas C0: status e manifesto.
- Ferramentas C1: leitura de arquivo, range e busca.
- Hash, snapshot_id, provenance e limites.
- Testes de Firefox e Chromium.

Gate: nenhuma escrita, shell ou execução arbitrária; testes de segurança e contrato aprovados.

### Fase 4 — Estado em tempo real
- Watcher de filesystem.
- Eventos com debounce/coalescing.
- Hash/reconciliação após evento.
- Cursor changes_since.
- Detecção de overflow e rescan completo.
- Git HEAD/index/diff como sinais independentes.
- Testes de eventos perdidos, arquivos renomeados, escrita concorrente e grandes árvores.

Gate: nenhuma mudança silenciosa; snapshot e eventos reconciliáveis.

### Fase 5 — FCI e contexto incremental
- Manifesto de todos arquivos elegíveis.
- Full Context Mode com budget real.
- Deep Inspection com checkpoint e cobertura por bytes.
- Leitura incremental baseada em snapshot.
- Proteção contra segredos e arquivos binários.
- Testes de truncamento, encoding, symlinks, race conditions e integridade.

Gate: cobertura e hashes reproduzíveis; nenhum truncamento/omissão silenciosos.

### Fase 6 — Adaptadores de IA
Prioridade:
1. primeira interface web selecionada pelo teste de viabilidade;
2. segunda interface independente para testar abstração;
3. MCP para clientes nativos compatíveis;
4. APIs oficiais onde autorizadas.

Cada adaptador precisa de:
- identificação de plataforma;
- estado de geração;
- descoberta de chamada;
- apresentação de resultado;
- teste de contrato;
- monitoramento de quebra;
- fallback seguro.

Gate: não declarar "universal"; matriz pública de suporte com status testado/experimental/incompatível.

### Fase 7 — Escrita controlada
- Proposta de patch.
- Preview/diff.
- Checkpoint antes da mutação.
- Aprovação por operação.
- Aplicação atômica quando possível.
- Verificação de hash e testes de regressão.
- Rollback documentado.

Gate: escrita só é habilitada depois dos gates de segurança, integridade e teste.

### Fase 8 — Execução controlada
- Catálogo de comandos predefinidos.
- Sandbox e limites de recursos.
- Timeout e cancelamento.
- Logs e evidências.
- Proibição de shell genérico por padrão.
- Aprovação explícita para operações de maior risco.

Gate: isolamento validado; nenhuma execução arbitrária por prompt.

### Fase 9 — Benchmark e maturidade
Comparar:
- integração por prompt/DOM;
- MCP;
- API oficial;
- Native Messaging;
- WebSocket loopback;
- diferentes browsers;
- diferentes tamanhos de repositório.

Métricas:
- taxa de sucesso de conexão;
- estabilidade por versão da plataforma;
- latência de chamada;
- perda/duplicação de eventos;
- integridade de leitura;
- segurança e falsos positivos;
- custo de manutenção de adaptadores;
- sucesso de tarefa e regressões;
- recuperação após interrupção.

Gate final: só promover para estável quando houver resultados reproduzíveis, documentação, testes, limitações e política de atualização.



### Revisões adversariais — probe, runner e gates

- **Probe:** agora testa bubblewrap diretamente para user/network namespaces e resolve o cgroup do processo via `/proc/self/cgroup`, verificando o subtree atual. Testes com mocks cobrem probe de host e caminhos cgroup. `os.access(W_OK|X_OK)` é apenas um indicador de acesso, não prova completa de delegação para criar/gerenciar sub-cgroups.
- **Runner:** digest antes/depois agora usa campos tipados; inclui separadores NUL reais, tipo, permissões e tamanho. Adiciona `RLIMIT_NPROC` quando disponível. `RLIMIT_AS` limita espaço virtual, não RSS. `killpg` não alcança descendentes que escapem via `setsid()`; cgroups continuam necessários.
- **Communication Gate:** valida contrato estruturado de etapa, critérios, recibos assinados e snapshot; registra decisões no ledger quando configurado. A detecção de linguagem conclusiva continua heurística, não semântica.
- **Completion Gate:** remove a aceitação de `verified_artifacts`/`passed_tests` autodeclarados. Agora verifica recibos assinados de teste/artefato, snapshot e hash atual, além de exigir vínculo critério→IDs de recibos. A associação semântica ainda é fornecida pelo chamador; HMAC em memória não é autoridade isolada de produção.

A suíte CI anterior no commit `c12ae3eb0a2bbdb4dc6c08a59872b387907b71b8` executou 81 testes com sucesso: [execução 46201774300](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46201774300). A validação atualizada no PR #2 executou 117 testes: [execução 46217843209](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46217843209).

## Próxima ação automática

Evidence Authority e Constrained Test Runner existem como protótipos. O runner usa perfis fixos, sem shell, limites POSIX, timeout e captura limitada de saída. CI mais recente da suíte do PR #2: 117 testes aprovados ([execução 46217843209](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46217843209)). Ainda não fornece isolamento de filesystem/rede nem atestação. Probe/compilador de plano implementado, com política de rede fechada por padrão. Ainda não executa sandbox nem prova controles efetivos. Próximos gates: validar em host Linux real, implementar Landlock/seccomp/cgroup supervisor, identidade e separação de privilégios do runner, snapshot_id vinculado a manifesto imutável e autoridade de assinatura separada. Só depois integrar recibos verificados ao Completion Gate e iniciar o spike read-only da ponte.


### Spike — memória contextual externa e montagem de contexto — 2026-11-29

**Objetivo:** provar o ciclo mínimo de registrar, persistir, recuperar e inserir memória histórica num pacote contextual, sem confundi-la com políticas aprovadas ou estado atual.

- [x] Implementar `SQLiteMemoryStore` com registros tipados, escopo, proveniência, evidências, confiança e validade temporal.
- [x] Implementar eventos append-only para supersessão e obsolescência; preservar contradições como informação explícita.
- [x] Implementar recuperação lexical determinística por escopo e montagem de contexto limitada por estimador de tokens.
- [x] Separar estado atual verificado pelo chamador, tarefa não confiável e memórias históricas não normativas.
- [x] Falhar fechado quando o contexto obrigatório exceder o orçamento; omitir memórias opcionais integralmente, sem truncamento silencioso.
- [x] Adicionar testes de persistência, idempotência, colisão de identidade, escopo, validade, supersessão, contradição, integridade e orçamento.
- [x] Confirmar a suíte na CI desta revisão e corrigir falhas antes de promover o protótipo — 132 testes aprovados no HEAD `276a5c402abb48489a059baec235c93b7a731995` ([execução 46257176632](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46257176632)).

**Limites:** recuperação lexical apenas; sem embeddings, escrita automática, resolução automática de conflitos, verificação criptográfica das fontes ou integração ao agente/extensão. O checksum SQLite detecta corrupção acidental, não adulteração privilegiada. A fonte atual do projeto continua sendo o snapshot inspecionado pelo runtime, nunca a memória.

**Próximo gate:** executar o adaptador Ollama em um host com modelo de embeddings local instalado e registrar nome/versão, latência, dimensões, métricas e custo. O adaptador já está implementado e isolado; a execução real depende do runtime local do usuário. Não adicionar embeddings ao caminho padrão antes de demonstrar ganho mensurável.


### Benchmark — qualidade da recuperação de memória — 2026-11-29

- [x] Implementar comparação reproduzível entre baseline sem memória e recuperação lexical.
- [x] Definir adaptador opcional para embeddings reais e adaptador Ollama local, sem tornar modelo/API requisito do caminho padrão.
- [x] Medir Precision@3, Precision@returned, Recall@3, cobertura, MRR, contaminação entre escopos, recuperação de memórias obsoletas, quantidade recuperada e custo aproximado de tokens.
- [x] Criar corpus sintético fixo com múltiplos projetos, distratores, registros obsoletos e expirados; adicionar testes para métricas e contrato do adaptador.
- [x] Executar CI da suíte ampliada e corrigir falhas — 143 testes aprovados e benchmark smoke concluído, incluindo testes do adaptador Ollama ([execução 46259140560](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46259140560)).
- [ ] Executar adaptador Ollama com modelo de embedding real no host local, registrar modelo/versão/configuração, latência e comparar no mesmo corpus.
- [ ] Só considerar embeddings para o caminho padrão se houver ganho consistente de recuperação sem aumento inaceitável de falsos positivos, vazamento de escopo ou custo.

**Limite de validade:** corpus e consultas são sintéticos; os números não representam qualidade em tarefas reais. O benchmark mede recuperação, não melhora da resposta do modelo. O baseline sem memória recupera zero registros e serve apenas como referência de custo/recall, não como avaliação de qualidade de respostas. A comparação semântica permanece indisponível até um adaptador real ser executado.


**Resultado do smoke benchmark (9 consultas sintéticas, K=3):** recuperação lexical: Precision@3=0,3333; Precision@returned=0,8889; Recall@3=0,9444; query coverage=1,0; MRR=1,0; contaminação de escopo=0; recuperação obsoleta=0; média de 1,2222 memórias e 11,22 tokens aproximados por consulta. O baseline sem memória tem recall e custo contextual iguais a zero. A interpretação e as limitações estão em [README do protótipo](../experiments/prototypes/README.md).

**Conclusão limitada:** stopwords foram removidas após o primeiro benchmark revelar falsos positivos. O resultado atual é suficiente para manter recuperação lexical como baseline experimental, não para declarar superioridade sobre embeddings ou adequação a cargas reais.