import test from "node:test";
import assert from "node:assert/strict";
import {
  extractIndexedPaths, gitBlobSha1, loadMainContext, selectMainDocumentPaths
} from "../lib/main-context.js";

function memoryStorage(initial = {}) {
  const values = { ...initial };
  return {
    values,
    async get(key) {
      if (key === null) return { ...values };
      const keys = Array.isArray(key) ? key : [key];
      return Object.fromEntries(keys.filter((item) => item in values).map((item) => [item, values[item]]));
    },
    async set(update) { Object.assign(values, update); },
    async remove(keys) { for (const key of Array.isArray(keys) ? keys : [keys]) delete values[key]; }
  };
}

function makeAgents(extra = "") {
  return [
    "# Contrato operacional mestre",
    "## 8. Índice obrigatório de contratos e recursos",
    "- [Contexto](architecture/full-context-ingestion.md)",
    "- [Recuperação](architecture/retrieval-policy.md)",
    "- [Extensão](architecture/knowledge-repository-prompt-injector.md)",
    extra,
    "## 9. Estado normativo versus estado de implementação"
  ].join("\n");
}

test("extrai somente caminhos Markdown internos do índice do AGENTS", () => {
  const paths = extractIndexedPaths(makeAgents(
    "- [Link externo](https://example.invalid/file.md)\n- [Âncora](#local)\n- [Outro](roadmap/example.md)"
  ));
  assert.deepEqual(paths, [
    "architecture/full-context-ingestion.md",
    "architecture/knowledge-repository-prompt-injector.md",
    "architecture/retrieval-policy.md",
    "roadmap/example.md"
  ]);
});

test("seleciona AGENTS, contratos por faceta e detalhes adicionais por intenção", () => {
  const entries = [
    "AGENTS.md",
    "architecture/generation-efficiency-standard.md",
    "roadmap/generation-efficiency.md",
    "architecture/inference-runtime.md",
    "architecture/autonomous-execution-and-communication-standard.md",
    "architecture/knowledge-repository-prompt-injector.md",
    "architecture/threat-model-browser-repository-bridge.md",
    "architecture/frontend-engineering-standard.md",
    "architecture/backend-engineering-standard.md",
    "roadmap/knowledge-repository-prompt-injector.md"
  ].map((path) => ({ path, type: "blob", mode: "100644", sha: "a".repeat(40), size: 100 }));
  const selected = selectMainDocumentPaths(
    "Atualize a extensão Firefox em tempo real conforme a main e passe contexto técnico completo.",
    ["generation_efficiency", "task_planning"],
    entries.map((item) => item.path),
    entries
  );
  const paths = selected.map((item) => item.path);
  for (const expected of [
    "AGENTS.md",
    "architecture/generation-efficiency-standard.md",
    "architecture/autonomous-execution-and-communication-standard.md",
    "architecture/knowledge-repository-prompt-injector.md",
    "architecture/threat-model-browser-repository-bridge.md",
    "architecture/backend-engineering-standard.md"
  ]) assert.ok(paths.includes(expected), "documento esperado não selecionado: " + expected);
});

test("calcula o Git blob SHA-1 sobre header e conteúdo UTF-8", async () => {
  assert.match(await gitBlobSha1("texto de teste\n"), /^[a-f0-9]{40}$/);
  assert.notEqual(await gitBlobSha1("texto de teste\n"), await gitBlobSha1("texto de teste"));
});

test("baixa documentos integrais da mesma revisão e valida Git SHA-1 e SHA-256", async () => {
  const agents = makeAgents();
  const fullContext = "# Full Context Ingestion\nStatus: proposed\n\nDocumento integral.\n";
  const injector = "# Prompt Injector\nStatus: specification\n\nDetalhes técnicos integrais.\n";
  const documents = {
    "AGENTS.md": agents,
    "architecture/full-context-ingestion.md": fullContext,
    "architecture/retrieval-policy.md": "# Retrieval Policy\nStatus: proposed\n\nFonte da verdade.\n",
    "architecture/knowledge-repository-prompt-injector.md": injector,
    "architecture/threat-model-browser-repository-bridge.md": "# Threat model\n\nAmeaças.\n",
    "architecture/frontend-engineering-standard.md": "# Frontend\n\nContratos.\n",
    "architecture/backend-engineering-standard.md": "# Backend\n\nAPIs.\n"
  };
  const entries = [];
  for (const [path, content] of Object.entries(documents)) {
    entries.push({
      path, type: "blob", mode: "100644",
      sha: await gitBlobSha1(content),
      size: new TextEncoder().encode(content).length
    });
  }
  const treeSha = "b".repeat(40);
  const revision = "c".repeat(40);
  const storage = memoryStorage();
  const api = { storage: { local: storage } };
  const requests = [];
  const fetchImpl = async (url) => {
    requests.push(String(url));
    if (String(url).includes("/git/trees/")) {
      return new Response(JSON.stringify({ sha: treeSha, truncated: false, tree: entries }), { status: 200 });
    }
    const path = String(url).split("/" + revision + "/")[1];
    const decoded = path.split("/").map(decodeURIComponent).join("/");
    const content = documents[decoded];
    if (typeof content !== "string") return new Response("missing", { status: 404 });
    return new Response(content, { status: 200 });
  };
  const result = await loadMainContext(api, { revision, treeSha }, "Atualizar extensão Firefox e contexto", [
    "knowledge_retrieval", "extension_delivery"
  ], { fetchImpl });
  assert.equal(result.revision, revision);
  assert.equal(result.treeSha, treeSha);
  assert.ok(result.documentPaths.includes("AGENTS.md"));
  assert.ok(result.documentPaths.includes("architecture/full-context-ingestion.md"));
  assert.ok(result.documentPaths.includes("architecture/knowledge-repository-prompt-injector.md"));
  assert.ok(result.prompt.includes(fullContext));
  assert.ok(result.prompt.includes(injector));
  assert.ok(result.documents.every((document) => /^[a-f0-9]{40}$/.test(document.blobSha)));
  assert.ok(result.documents.every((document) => /^[a-f0-9]{64}$/.test(document.sha256)));
  assert.equal(result.digest.length, 64);
  assert.ok(requests.every((url) => !url.includes("/main/")), "URLs de conteúdo devem usar commit SHA, nunca branch mutável.");
});

test("rejeita árvores truncadas em vez de declarar contexto completo", async () => {
  const revision = "d".repeat(40);
  const treeSha = "e".repeat(40);
  const api = { storage: { local: memoryStorage() } };
  const fetchImpl = async () => new Response(JSON.stringify({ sha: treeSha, truncated: true, tree: [] }), { status: 200 });
  await assert.rejects(loadMainContext(api, { revision, treeSha }, "teste", [], { fetchImpl }), /incompleta\/truncada/);
});

test("rejeita conteúdo cujo Git blob SHA diverge da árvore do commit", async () => {
  const revision = "f".repeat(40);
  const treeSha = "1".repeat(40);
  const agents = makeAgents();
  const api = { storage: { local: memoryStorage() } };
  const fetchImpl = async (url) => {
    if (String(url).includes("/git/trees/")) {
      return new Response(JSON.stringify({
        sha: treeSha, truncated: false,
        tree: [{ path: "AGENTS.md", type: "blob", mode: "100644", sha: "0".repeat(40), size: agents.length }]
      }), { status: 200 });
    }
    return new Response(agents, { status: 200 });
  };
  await assert.rejects(loadMainContext(api, { revision, treeSha }, "teste", [], { fetchImpl }), /Git blob SHA divergente/);
});



test("modo live seleciona AGENTS e documentos da tarefa sem carregar todo o índice", () => {
  const indexed = [
    "architecture/knowledge-repository-prompt-injector.md",
    "architecture/threat-model-browser-repository-bridge.md",
    "architecture/frontend-engineering-standard.md",
    "architecture/unrelated-reference.md"
  ];
  const entries = [
    "AGENTS.md",
    ...indexed,
    "roadmap/knowledge-repository-prompt-injector.md"
  ].map((path) => ({
    path, type: "blob", mode: "100644", sha: "a".repeat(40), size: 100
  }));
  const selected = selectMainDocumentPaths(
    "Atualize a extensão Firefox no composer do ChatGPT.",
    ["extension_delivery"],
    indexed,
    entries,
    { includeAllIndexedDocuments: false }
  );
  const paths = new Set(selected.map((item) => item.path));
  assert.ok(paths.has("AGENTS.md"));
  assert.ok(paths.has("architecture/knowledge-repository-prompt-injector.md"));
  assert.ok(paths.has("architecture/threat-model-browser-repository-bridge.md"));
  assert.ok(!paths.has("architecture/unrelated-reference.md"));
});

test("inclui todos os documentos Markdown do índice AGENTS mesmo sem facetas específicas", () => {
  const indexed = ["architecture/a.md", "architecture/b.md", "roadmap/c.md"];
  const entries = ["AGENTS.md", ...indexed].map((path) => ({
    path, type: "blob", mode: "100644", sha: "a".repeat(40), size: 100
  }));
  const selected = selectMainDocumentPaths("solicitação genérica", [], indexed, entries);
  assert.deepEqual(new Set(selected.map((item) => item.path)), new Set(["AGENTS.md", ...indexed]));
});
