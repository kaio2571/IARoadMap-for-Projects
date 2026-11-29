# Loop Guard prototype

This is a small, provider-independent executable specification. It does not call an LLM and does not execute shell commands.

## Run

From this directory:

    python -m unittest -v

## Implemented behavior

- Canonical action signatures based on tool, operation, structured arguments, target and relevant pre-state hash.
- Failure signatures based on exit code, normalized error class and conservatively normalized diagnostic text.
- A repeated failed action on the same relevant state requires a strategy change, even if the diagnostic wording changes.
- A small allowlist permits one retry for selected transient error classes.
- A successful action clears the active failure streak for that action while retaining historical records.
- State export/import permits checkpoint round trips.
- No-progress tracking counts only new evidence, newly satisfied requirements, resolved blockers and validated artifacts.

## Deliberate limitations

- The caller must supply a trustworthy relevant-state hash. A poor hash can create false positives or false negatives.
- The transient error allowlist is illustrative and must be calibrated per tool/environment.
- The prototype does not detect semantic loops that use different commands but make no progress. It does detect a repeated failed action on the same state even when its diagnostic text changes.
- The no-progress threshold is configurable and has no production default.
- It does not persist to SQLite or survive process loss unless the caller stores export_state().
- It does not authorize, sandbox or execute actions.
- A new evidence ID is treated as progress; the production verifier must validate evidence quality and uniqueness.
- It has not been evaluated on real agent trajectories.

## Next experiments

1. Replay real command trajectories and measure precision/recall of loop detection.
2. Add state hashing adapters for Git worktrees and filesystem snapshots.
3. Test flaky tests and legitimate repeated verification.
4. Test semantically equivalent commands and shell normalization.
5. Compare fixed thresholds with adaptive thresholds.
6. Persist state transactionally and test crash recovery.

Do not use this prototype as a production safety boundary.


## Identificadores de progresso

IDs passados ao tracker devem identificar eventos únicos. Para requisitos que possam ser reabertos e satisfeitos novamente, use um identificador de transição versionado, por exemplo REQ-12@transition-2, e não apenas o ID estável do requisito.


## Execution control prototype

- `execution_control.py` — protótipo de Execution Ledger SQLite com cadeia SHA-256, máquina de estados com transições validadas, Communication Gate e Completion Gate.
- `test_execution_control.py` — testes para integridade do ledger, supressão de mensagens redundantes, classificação, bloqueio de conclusão prematura e exigência de auditoria.

Execução conjunta:

    python -m unittest -v

O ledger usa transações SQLite, `synchronous=FULL`, encadeamento de hashes e triggers que rejeitam UPDATE/DELETE comuns. Isso fornece detecção de alteração e resistência a modificações acidentais, mas **não é imutabilidade forte**: um processo com acesso ao arquivo pode remover triggers, substituir o banco ou reescrever toda a cadeia. Produção exigirá separação de privilégios, checkpoints externos assinados ou armazenamento remoto/WORM.

Quando recebe um `ExecutionLedger`, o Communication Gate registra cada decisão (ALLOW/SUPPRESS/REJECT) como evento append-only. O registro guarda hashes do título/corpo e metadados estruturais, não o texto integral da mensagem. Se a gravação falhar, o gate falha fechado e rejeita a emissão. Esse registro é opcional no protótipo e ainda não implementa retomada automática do ciclo.

O Communication Gate exige agora, para [ANDAMENTO], um contrato estruturado: identificador da etapa, etapa declarada concluída, critérios de aceitação não vazios e todos satisfeitos, referências de evidência e próxima ação. O antigo campo `verified_milestone` é mantido apenas por compatibilidade e não autoriza a mensagem. Testes negativos cobrem etapa incompleta, critérios não satisfeitos, evidência ausente, próxima ação ausente, campos malformados, valores booleanos não estritos e corpo vazio.

A validação de linguagem conclusiva continua lexical e pode gerar falsos positivos/negativos em português; não é validador semântico. O gate agora exige uma EvidenceAuthority configurada, recibos assinados e snapshot esperado; a autoridade revalida recibos de teste bem-sucedidos e artefatos no root autorizado. A chave HMAC ainda é experimental e mantida em memória, portanto não representa autoridade isolada de produção.

O Completion Gate recebe conjuntos de critérios, artefatos, testes, bloqueios e ações pendentes fornecidos pelo runtime. Ele não verifica sozinho se um teste foi realmente executado nem se um artefato é correto: esses fatos precisam vir de provedores de evidência confiáveis, com IDs, hashes, comandos e resultados.

### Auditoria inicial e alternativas

| Componente | Resultado observado | Limitação | Próxima alternativa a avaliar |
|---|---|---|---|
| Execution Ledger | Append transacional e cadeia de hashes funcionam nos testes | Triggers podem ser removidos por quem controla o DB | Assinatura/checkpoint externo e controle de acesso por processo |
| Communication Gate | Exige etapa, critérios, recibos assinados e snapshot; registra decisões no ledger quando configurado | A análise de linguagem conclusiva ainda é lexical; chave HMAC experimental | Avaliação semântica/adversarial e autoridade de assinatura isolada |
| Completion Gate | Bloqueia critério/teste/artefato pendente, bloqueio humano, ação pendente e ausência de auditoria | Confia nos IDs e conjuntos recebidos | Evidências assinadas/atreladas a execução e snapshot |
| Máquina de estados | Transições permitidas são verificadas e registradas; bloqueio humano pode ser retomado | Estado em memória; retomada após crash ainda não reconstrói automaticamente a máquina | Recuperar estado do ledger e validar concorrência/retomada |

Não integrar ainda ao executor real. A suíte do repositório executou 117 testes com sucesso na CI do PR #2: [execução 46217843209](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46217843209), commit de teste `d8a5b7243403733413cd1c36405ba6abb6631f9d`. A cobertura atual inclui integridade do ledger, recibos assinados, snapshot binding, validação estrita do contrato de andamento, auditoria de decisões, fail-closed, carregamento de bundle de políticas e montagem de contexto. Permanecem pendentes crash injection durante commit, recuperação automática de estado após reinício, testes semânticos/adversariais e integração ao executor real.


## Persistent Policy Engine prototype

- policy_engine.py: resolve a ref aprovada para um commit imutável, lê manifesto e políticas desse mesmo commit por meio de RepositoryReader, exige signatário presente na trust store, valida revisão monotônica e confere SHA-256 de cada política ativa.
- PromptAssembler: inclui regras obrigatórias primeiro, seleciona políticas opcionais por escopo, calcula orçamento por estimador fornecido pelo adaptador e falha fechado se o contexto obrigatório exceder o orçamento ou se o modo de entrega for UNSUPPORTED.
- O cache last-known-good pode ser usado apenas diante de RepositoryUnavailable transitório; falhas de assinatura/integridade nunca fazem fallback silencioso.

Limitações: o teste usa FakeRepository; o adaptador Git real e a verificação de assinatura contra trust store local ainda não existem. SQLite persiste bundle/revisão e fornece checksum contra corrupção acidental, mas não protege contra processo local privilegiado que altere banco e checksum. Permissões, diretório de dados e chave de confiança exigem hardening no agente real. O token estimator é fornecido pelo adaptador e precisa ser validado por plataforma/modelo. O protótipo não injeta prompts em interfaces web.

## Evidence Authority prototype

- `evidence_authority.py` — emissão/verificação de recibos HMAC-SHA256 vinculados a snapshot para artefatos e observações de execução de testes.
- `test_evidence_authority.py` — valida assinatura, alteração de artefato, path traversal, exit code, snapshot divergente, chave diferente e evidências obrigatórias.

### Contrato experimental

1. Recibo de artefato registra path relativo, SHA-256 e tamanho; a verificação recalcula o hash do arquivo atual dentro do root autorizado.
2. Recibo de teste registra argv, exit code, hashes de stdout/stderr, timestamps, duração e identidade declarada do runner.
3. Todo recibo é vinculado a um `snapshot_id` e autenticado com HMAC-SHA256.
4. O verificador rejeita assinatura inválida, snapshot divergente, teste com exit code diferente de zero, artefato alterado e recibos obrigatórios ausentes.
5. O Completion Evidence Check exige todos os IDs de testes e artefatos declarados.

### Limitações e fronteiras de confiança

- O protótipo **não executa testes**. Recebe uma `TestObservation` que deve ser produzida por um runner confiável. Não transformar entrada arbitrária do modelo em observação assinada.
- HMAC comprova posse da chave, não identidade física do processo nem integridade do runner. O protótipo mantém a chave em memória; produção requer processo isolado, segredo protegido, rotação e/ou assinatura assimétrica com chave privada inacessível ao executor.
- O recibo de artefato usa resolução de caminho e leitura comuns em Python. Isso reduz traversal simples, mas não resolve TOCTOU contra filesystem hostil; produção precisa de APIs baseadas em handle e política de symlink/mount point.
- Snapshot ID é um identificador fornecido pelo chamador; produção precisa vinculá-lo a manifesto imutável e digest verificável.
- O recibo de teste autentica uma observação declarada; não prova, isoladamente, que o comando foi executado em sandbox. O runner precisa emitir o recibo somente após execução real, com isolamento, timeout, ambiente controlado e captura íntegra dos resultados.

Não conectar ainda ao Completion Gate de produção. A próxima integração deve aceitar somente recibos verificados por uma autoridade separada, não flags ou conjuntos arbitrários enviados pelo executor.


## Constrained Test Runner prototype

- `constrained_test_runner.py` — executor experimental de perfis fixos, sem shell, com diretório de trabalho fixo, ambiente reduzido, limites POSIX de CPU/memória/arquivos, timeout com encerramento do grupo de processos, captura de saída limitada durante streaming e digest do workspace antes/depois.
- `test_constrained_test_runner.py` — testes de allowlist, configuração de perfil, execução controlada, timeout, mutação do workspace e limite de stdout/stderr.

### Auditoria de segurança

Este componente **não é um sandbox** e não deve ser chamado de Trusted Runner ainda:
- Não restringe acesso ao filesystem nem rede.
- O processo executado continua com a identidade/permissões do usuário.
- RLIMIT limita recursos, mas não fornece isolamento de sistema operacional.
- Digest antes/depois detecta muitas alterações persistentes, mas não prova ausência de mutações transitórias nem impede TOCTOU.
- O protótipo ainda não emite recibos assinados; não possui autoridade de assinatura.
- Os perfis são definidos pelo código chamador. Produção deve carregar catálogo imutável e assinado, nunca argumentos arbitrários do modelo.
- Captura de saída é limitada durante leitura, evitando acumular stdout/stderr sem limite na memória.

Próxima alternativa: executar em sandbox de SO com política explícita de filesystem/rede/processos (por exemplo, namespace/cgroup/seccomp ou serviço isolado), depois medir escapes, limites e comportamento de timeout. Não conectar a Evidence Authority até existir uma identidade de runner atestável e separação de privilégios.

Validação CI do Constrained Test Runner: [execução 46200526853](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200526853), 59 testes aprovados no commit 2f1f2031a05be1b681a6b7a88cee25273e6c52ff.


## Sandbox capability probe and policy-plan compiler

- `sandbox_capabilities.py` — consulta bubblewrap, user namespace, Landlock ABI, seccomp, cgroup v2 e network namespace; compila um plano bwrap offline somente se os requisitos estiverem disponíveis.
- `test_sandbox_capabilities.py` — testa fail-closed quando capacidades obrigatórias faltam, separação source/output e rejeição de perfis com rede.

**Limite importante:** o módulo só detecta capacidades e compila argumentos; não executa o plano nem prova que os controles estão ativos. Landlock, seccomp e cgroup v2 aparecem como controles externos obrigatórios, não como controles aplicados pelo argv do bubblewrap. A política com rede está explicitamente bloqueada nesta versão. O plano carrega `execution_state=PLAN_ONLY_NOT_EXECUTABLE`: não pode ser entregue a executor enquanto Landlock, seccomp e cgroup v2 não forem aplicados e verificados. A detecção de cgroup delegado ainda é conservadora e precisa de teste em hosts reais.

Validação CI do sandbox capability probe: [execução 46200730922](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46200730922), 67 testes aprovados no commit e4033ea096d42c874fbe00b516284d8618879151.


## Revisões adversariais — probe, runner e gates

### Sandbox capability probe
- O probe agora chama bubblewrap diretamente para testar user namespace e network namespace, evitando inferir sua política a partir de `unshare`.
- A verificação de cgroup v2 resolve o caminho do processo em `/proc/self/cgroup` e verifica permissões no subtree atual, não na raiz do mount.
- Foram adicionados testes com mocks para o probe de host e testes isolados para caminho cgroup delegado, caminho inválido e ausência de bubblewrap.
- Limitação: a checagem `os.access(W_OK|X_OK)` é um indicador conservador de acesso ao diretório atual, não prova completa de que o processo pode criar e administrar um subtree cgroup filho. A confirmação final exige operação real supervisionada no host e leitura de control files.

### Runner
- O campo de digest agora separa `workspace_digest_before`, `workspace_digest_after` e `workspace_changed`; não codifica mudança numa string especial.
- Registros do digest usam separadores NUL reais, tipo, modo/permissões e tamanho, além do hash do conteúdo.
- `RLIMIT_NPROC` é aplicado quando disponível. `RLIMIT_AS` limita espaço de endereçamento virtual, não RSS.
- `killpg` não encerra descendentes que escapem da sessão via `setsid()`; cgroup supervision continua obrigatório para o runner confiável.

### Communication Gate
- Rejeita títulos que misturam classes de mensagem.
- A lista lexical de linguagem conclusiva foi ampliada e ganhou testes.
- Continua sendo heurística textual, não análise semântica: paráfrases, negação e contexto ainda podem gerar falsos positivos/negativos.

### Completion Gate
- A API antiga que aceitava conjuntos autodeclarados `verified_artifacts` e `passed_tests` foi substituída.
- Agora recebe recibos de teste/artefato, autoridade verificadora, snapshot esperado e diretório de artefatos; verifica assinatura, exit code, snapshot e hash atual do artefato dentro do próprio gate.
- Cada critério precisa referenciar pelo menos um ID de recibo declarado.
- Limite residual: a associação semântica entre um critério e os recibos ainda é fornecida pelo chamador; HMAC em memória não é autoridade isolada de produção. O gate reduz autodeclaração de resultados, mas não constitui atestação independente do runner.

A suíte CI no commit `c12ae3eb0a2bbdb4dc6c08a59872b387907b71b8` executou 81 testes com sucesso: [execução 46201774300](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46201774300).


## Persistent context memory prototype

- `context_memory.py` — SQLite memory records with scope, kind, claim, source reference/revision, evidence references, confidence, verification/expiry timestamps, and explicit contradiction/supersession relations.
- `test_context_memory.py` — tests for idempotent writes, restart persistence, scope-aware lexical retrieval, expiry, stale records, supersession, conflict visibility, checksums, budget enforcement, and deterministic context digests.
- `SQLiteMemoryStore` stores records separately from append-only lifecycle events. A repeated `memory_id` with identical content is idempotent; reuse with different content is rejected.
- `MemoryContextAssembler` keeps caller-verified current state and the user task separate from historical memory. Memories are explicitly rendered as untrusted data, never policy or permissions. Mandatory context exceeding budget fails closed; optional memories are omitted whole, never silently truncated.
- Retrieval is intentionally lexical and deterministic in this first experiment. Embeddings, semantic ranking, automatic memory writing, and model-driven consolidation are not included.

### Boundaries and limitations

- The caller must verify the current snapshot before passing `current_state`; the memory layer does not inspect a repository or establish truth.
- SQLite checksums detect accidental payload corruption, not a privileged attacker who can rewrite both payload and checksum.
- The prototype does not authenticate source references, cryptographically verify evidence, or grant authority. Confidence is metadata, not proof.
- Contradictions are surfaced with provenance; the store does not decide which claim is true.
- This is an isolated prototype, not yet integrated into the browser bridge or Policy Engine.


A suíte ampliada executou **138 testes aprovados** e o benchmark smoke rodou com sucesso no GitHub Actions ([execução 46259013307](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46259013307)), usando o HEAD de código `d054cfe895753b994188bd2ec60b97b6a8258ad1`. A validação cobre Python 3.12 no runner Ubuntu; não equivale a integração no browser nem a validação de produção.


## Memory retrieval benchmark

- `benchmark_memory_retrieval.py` compares a no-memory baseline with the SQLite lexical retriever and, optionally, a caller-supplied embedding adapter.
- The fixed synthetic fixture contains multiple project scopes, relevant and distractor memories, plus stale and expired records. It has nine fixed queries and reports Precision@3, Precision@returned, Recall@3, query coverage, MRR, scope contamination, stale retrieval rate, mean retrieved records, and approximate context-token cost.
- Run the deterministic baseline and lexical evaluation with:
  `python benchmark_memory_retrieval.py`
- An actual semantic model is **not bundled**. To evaluate one, provide a local adapter exposing `embed(text) -> sequence[float]` and run:
  `python benchmark_memory_retrieval.py --semantic-adapter /absolute/path/adapter.py:embed`
- `ollama_embedding_adapter.py` is an optional local adapter for Ollama's `POST /api/embed`. Example:
  `OLLAMA_EMBED_MODEL=<installed-model> python benchmark_memory_retrieval.py --semantic-adapter ./ollama_embedding_adapter.py:embed`
- The Ollama adapter defaults to `127.0.0.1:11434`, accepts only loopback hosts, disables input truncation, validates returned vectors, and caches repeated texts in-process. It sends no text to remote hosts.
- CI runs the no-memory/lexical benchmark. Ollama integration tests mock HTTP responses; **no real local embedding model has been run by CI**. The test-only fixture embedder validates the adapter contract, not semantic quality.
- The no-memory baseline intentionally retrieves zero records; its zero retrieval scores are a reference point, not an estimate of a model's answer quality.
- This is a controlled smoke benchmark, not a representative user workload. Before architecture decisions, expand the query set using independently labeled real tasks, freeze a train/evaluation split, and compare multiple embedding models with identical corpus, top-k, scope filters, and token budgets.


### Baseline medido no corpus sintético (K=3)

| Métrica | Sem memória | Recuperação lexical |
|---|---:|---:|
| Precision@3 | 0.0000 | 0.3333 |
| Precision@returned | 0.0000 | 0.8889 |
| Recall@3 | 0.0000 | 0.9444 |
| Query coverage | 0.0000 | 1.0000 |
| MRR | 0.0000 | 1.0000 |
| Contaminação entre escopos | 0.0000 | 0.0000 |
| Recuperação obsoleta/expirada | 0.0000 | 0.0000 |
| Memórias por consulta | 0.0000 | 1.2222 |
| Tokens aproximados por consulta | 0.00 | 11.22 |

**Interpretação:** o primeiro resultado relevante aparece em posição 1 em todas as consultas (MRR=1), com recall alto e nenhuma violação de escopo/validade no fixture. Precision@3 é baixa em parte porque o retriever retorna menos de três registros por consulta; Precision@returned (0.8889) mede a proporção dos itens efetivamente retornados. O corpus tem apenas nove consultas sintéticas, então estes números não justificam uma decisão de produção.

A recuperação lexical agora ignora stopwords comuns em português e inglês e retorna vazio quando a consulta contém somente stopwords, evitando matches artificiais por palavras como `and`.
