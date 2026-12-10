# Protótipos — Policy Engine, memória contextual e benchmark

**Status:** protótipos experimentais importados da PR #2; não constituem runtime de produção.

## Persistent Policy Engine prototype

- policy_engine.py: resolve a ref aprovada para um commit imutável, lê manifesto e políticas desse mesmo commit por meio de RepositoryReader, exige signatário presente na trust store, valida revisão monotônica e confere SHA-256 de cada política ativa.
- PromptAssembler: inclui regras obrigatórias primeiro, seleciona políticas opcionais por escopo, calcula orçamento por estimador fornecido pelo adaptador e falha fechado se o contexto obrigatório exceder o orçamento ou se o modo de entrega for UNSUPPORTED.
- O cache last-known-good pode ser usado apenas diante de RepositoryUnavailable transitório; falhas de assinatura/integridade nunca fazem fallback silencioso.

Limitações: o teste usa FakeRepository; o adaptador Git real e a verificação de assinatura contra trust store local ainda não existem. SQLite persiste bundle/revisão e fornece checksum contra corrupção acidental, mas não protege contra processo local privilegiado que altere banco e checksum. Permissões, diretório de dados e chave de confiança exigem hardening no agente real. O token estimator é fornecido pelo adaptador e precisa ser validado por plataforma/modelo. O protótipo não injeta prompts em interfaces web.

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


A suíte ampliada executou **143 testes aprovados** e o benchmark smoke rodou com sucesso no GitHub Actions ([execução 46259140560](https://github.com/kaio2571/IARoadMap-for-Projects/actions/runs/46259140560)), incluindo testes do adaptador Ollama local. A validação cobre Python 3.12 no runner Ubuntu; não equivale a integração no browser nem a validação de produção.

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
