import test from "node:test";
import assert from "node:assert/strict";
import { searchEntries } from "../lib/search.js";
import { buildPromptPackage, PromptBudgetError } from "../lib/prompt.js";
import { sha256Hex } from "../lib/catalog.js";
import { isSupportedChatGptUrl } from "../lib/platform.js";

const revision = "f".repeat(40);

function entry(id, title, status = "approved") {
  return {
    id,
    title,
    description: "Conteúdo técnico de referência.",
    category: "core",
    type: "instruction",
    tags: ["engenharia"],
    keywords: ["evidência", "integridade"],
    purpose: ["instruction"],
    status,
    language: "pt-BR",
    content_sha256: "0".repeat(64)
  };
}

test("search is accent-insensitive and ranks title matches first", () => {
  const data = [
    entry("core.other", "Procedimento técnico"),
    entry("core.evidence", "Resposta fundamentada em evidências")
  ];
  const results = searchEntries(data, "evidencias");
  assert.equal(results[0].id, "core.evidence");
});

test("drafts are hidden unless explicitly enabled", () => {
  const data = [entry("core.approved", "Aprovado"), entry("core.draft", "Rascunho", "draft")];
  assert.deepEqual(searchEntries(data, "").map((item) => item.id), ["core.approved"]);
  assert.deepEqual(searchEntries(data, "", { includeDrafts: true }).map((item) => item.id), ["core.approved", "core.draft"]);
});

test("filters combine category and type", () => {
  const data = [entry("core.one", "Um"), { ...entry("design.two", "Dois"), category: "design", type: "reference" }];
  assert.deepEqual(searchEntries(data, "", { category: "design", type: "reference" }).map((item) => item.id), ["design.two"]);
});

test("platform adapter target allowlist rejects lookalike domains", () => {
  assert.equal(isSupportedChatGptUrl("https://chatgpt.com/"), true);
  assert.equal(isSupportedChatGptUrl("https://chat.openai.com/"), true);
  assert.equal(isSupportedChatGptUrl("https://chatgpt.com.attacker.invalid/"), false);
  assert.equal(isSupportedChatGptUrl("http://chatgpt.com/"), false);
});

test("prompt package is deterministic and carries provenance", async () => {
  const content = "Use fontes verificáveis e declare incertezas.";
  const hash = await sha256Hex(content);
  const a = entry("core.a", "A");
  const b = entry("core.b", "B");
  a.content_sha256 = hash;
  b.content_sha256 = hash;
  const payloads = new Map([
    ["core.a", { content, sha256: hash }],
    ["core.b", { content, sha256: hash }]
  ]);
  const first = await buildPromptPackage([b, a], payloads, { revision, catalogVersion: "0.1.0", maxChars: 18000 });
  const second = await buildPromptPackage([a, b], payloads, { revision, catalogVersion: "0.1.0", maxChars: 18000 });
  assert.equal(first.prompt, second.prompt);
  assert.equal(first.digest, second.digest);
  assert.match(first.prompt, /Revisão Git/);
  assert.match(first.prompt, /core\.a, core\.b/);
});

test("prompt package preserves the exact user task in marked final section", async () => {
  const content = "Use fontes verificáveis.";
  const hash = await sha256Hex(content);
  const item = entry("core.task", "Regra");
  item.content_sha256 = hash;
  const taskText = "Implemente a validação sem apagar o fluxo atual.";
  const result = await buildPromptPackage([item], new Map([[item.id, { content, sha256: hash }]]), {
    revision, catalogVersion: "0.1.0", maxChars: 18000, taskText
  });
  assert.ok(result.prompt.endsWith(taskText + "\n[[IA_ROADMAP_USER_TASK_END]]"));
  assert.equal(result.taskCharacterCount, taskText.length);
});

test("draft content requires explicit opt-in and remains labelled", async () => {
  const content = "Texto ainda em avaliação.";
  const hash = await sha256Hex(content);
  const draft = entry("core.draft", "Teste", "draft");
  draft.content_sha256 = hash;
  const payloads = new Map([["core.draft", { content, sha256: hash }]]);
  await assert.rejects(buildPromptPackage([draft], payloads, { revision, catalogVersion: "0.1.0" }), /não está aprovada/);
  const result = await buildPromptPackage([draft], payloads, { revision, catalogVersion: "0.1.0", allowDrafts: true });
  assert.match(result.prompt, /RASCUNHO — NÃO APROVADO/);
});

test("accepts large context packages for a file attachment without truncation", async () => {
  const content = "R".repeat(120000);
  const hash = await sha256Hex(content);
  const item = entry("core.large", "Documentação extensa");
  item.content_sha256 = hash;
  const result = await buildPromptPackage(
    [item],
    new Map([[item.id, { content, sha256: hash }]]),
    { revision, catalogVersion: "0.1.0", maxChars: 140000 }
  );
  assert.ok(result.prompt.length > 120000);
  assert.ok(result.prompt.includes(content));
  assert.equal(result.characterCount, result.prompt.length);
});

test("package budget rejects rather than truncating content", async () => {
  const content = "x".repeat(2000);
  const hash = await sha256Hex(content);
  const item = entry("core.long", "Conteúdo longo");
  item.content_sha256 = hash;
  await assert.rejects(
    buildPromptPackage([item], new Map([["core.long", { content, sha256: hash }]]), { revision, maxChars: 1000 }),
    (error) => error instanceof PromptBudgetError && error.actual > error.maximum
  );
});
