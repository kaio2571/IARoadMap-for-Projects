import test from "node:test";
import assert from "node:assert/strict";
import { createContextAttachment, MAX_CONTEXT_ATTACHMENT_CHARACTERS } from "../lib/context-attachment.js";
import { sha256Hex } from "../lib/catalog.js";
import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "../lib/task-markers.js";

function makePrompt(task, body = "Regras técnicas e documentação integral da main.") {
  return [
    "# Contexto especializado — IA Roadmap",
    "Commit da main: " + "a".repeat(40),
    body,
    "",
    "## Solicitação original do usuário",
    TASK_BEGIN_MARKER,
    task,
    TASK_END_MARKER
  ].join("\n");
}

test("creates a Markdown attachment that contains the complete policy bundle and exact user task", async () => {
  const task = "Atualize o adaptador e valide o anexo.";
  const prompt = makePrompt(task, "AGENTS.md integral\nContrato de segurança\nADR-0011\nTestes e limites.");
  const attachment = await createContextAttachment(prompt, task);
  assert.equal(attachment.content, prompt);
  assert.equal(attachment.taskCharacterCount, task.length);
  assert.equal(attachment.characterCount, prompt.length);
  assert.equal(attachment.digest, await sha256Hex(prompt));
  assert.equal(attachment.fileName, "IA-Roadmap-Contexto-" + attachment.digest.slice(0, 16) + ".md");
  assert.equal(attachment.mimeType, "text/markdown;charset=utf-8");
  assert.ok(attachment.byteLength > 0);
});

test("rejects a package whose embedded task differs from the current composer text", async () => {
  const prompt = makePrompt("Solicitação antiga.");
  await assert.rejects(
    createContextAttachment(prompt, "Solicitação atual."),
    /diverge do texto/
  );
});

test("rejects a package without intact task markers", async () => {
  await assert.rejects(
    createContextAttachment("# Contexto sem tarefa", "Solicitação"),
    /marcadores íntegros/
  );
});

test("rejects empty prompt and empty user task", async () => {
  await assert.rejects(createContextAttachment("", "Solicitação"), /vazio/);
  await assert.rejects(createContextAttachment(makePrompt(""), ""), /não pode ficar vazia/);
});

test("rejects content above the two-million-character attachment budget without truncating", async () => {
  const task = "Validar limite.";
  const oversized = makePrompt(task, "x".repeat(MAX_CONTEXT_ATTACHMENT_CHARACTERS));
  await assert.rejects(
    createContextAttachment(oversized, task),
    /excede o limite seguro/
  );
});

