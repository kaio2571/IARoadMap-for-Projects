import test from "node:test";
import assert from "node:assert/strict";
import { composeSelectedContext } from "../lib/automation.js";

const approved = {
  id: "answer.memory",
  status: "approved",
  title: "Memória",
  category: "architecture",
  language: "pt-BR",
  content_sha256: "b".repeat(64)
};
const draft = { ...approved, id: "prompt.experimental", status: "draft", title: "Experimental" };
function snapshot(entries = [approved, draft]) {
  return { revision: "a".repeat(40), catalog: { catalog_version: "0.1.0", entries } };
}
const getEntryContent = async (_api, _snapshot, entry) => ({
  content: "Conteúdo verificado de " + entry.id,
  sha256: entry.content_sha256
});

test("compõe automaticamente as entradas aprovadas selecionadas", async () => {
  const result = await composeSelectedContext(snapshot(), {
    selectedIds: [approved.id], includeDrafts: false, maxChars: 18000
  }, { getEntryContent });
  assert.deepEqual(result.entryIds, [approved.id]);
  assert.match(result.prompt, /Conteúdo verificado de answer\.memory/);
  assert.equal(result.revision, "a".repeat(40));
});

test("não permite inserir rascunhos sem opt-in persistido", async () => {
  await assert.rejects(
    composeSelectedContext(snapshot(), { selectedIds: [draft.id], includeDrafts: false }, { getEntryContent }),
    /não autorizado para uso/
  );
});

test("inclui rascunho somente quando a configuração permite", async () => {
  const result = await composeSelectedContext(snapshot(), {
    selectedIds: [draft.id], includeDrafts: true, maxChars: 18000
  }, { getEntryContent });
  assert.deepEqual(result.entryIds, [draft.id]);
  assert.match(result.prompt, /RASCUNHO — NÃO APROVADO/);
});

test("rejeita seleção vazia e IDs removidos do catálogo", async () => {
  await assert.rejects(
    composeSelectedContext(snapshot(), { selectedIds: [] }, { getEntryContent }),
    /Nenhuma entrada foi selecionada/
  );
  await assert.rejects(
    composeSelectedContext(snapshot(), { selectedIds: ["removed.entry"] }, { getEntryContent }),
    /não existem mais nesta revisão/
  );
});

test("deduplica IDs salvos para evitar conteúdo repetido", async () => {
  const result = await composeSelectedContext(snapshot(), {
    selectedIds: [approved.id, approved.id], maxChars: 18000
  }, { getEntryContent });
  assert.deepEqual(result.entryIds, [approved.id]);
});
