import test from "node:test";
import assert from "node:assert/strict";
import { hasLiveContext, wrapLiveContext, LIVE_CONTEXT_BEGIN, LIVE_CONTEXT_END } from "../lib/live-completion.js";
import { extractTaskText } from "../agent/agent-runtime.js";
import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "../lib/task-markers.js";

const sample = [
  "# Contexto especializado — Agente do IA Roadmap",
  "Fonte: main atual; conteúdo de referência em nível de usuário.",
  "",
  "## Solicitação original do usuário",
  TASK_BEGIN_MARKER,
  "Atualize a extensão para completar as regras enquanto digito.",
  TASK_END_MARKER
].join("\n");

test("envolve apenas o contexto gerado e mantém a tarefa do usuário no final", () => {
  const wrapped = wrapLiveContext(sample);
  assert.ok(wrapped.startsWith(LIVE_CONTEXT_BEGIN + "\n"));
  assert.ok(wrapped.includes(LIVE_CONTEXT_END + "\n\n## Solicitação original do usuário"));
  assert.equal(wrapped.split(LIVE_CONTEXT_BEGIN).length - 1, 1);
  assert.equal(wrapped.split(LIVE_CONTEXT_END).length - 1, 1);
  assert.equal(extractTaskText(wrapped), "Atualize a extensão para completar as regras enquanto digito.");
});

test("identifica somente blocos de contexto gerenciados pela extensão", () => {
  assert.equal(hasLiveContext(sample), false);
  assert.equal(hasLiveContext(wrapLiveContext(sample)), true);
});

test("recusa pacote sem seção delimitada de tarefa", () => {
  assert.throws(() => wrapLiveContext("# Contexto sem tarefa"), /seção delimitada/);
});

test("recusa duplicar marcadores de contexto gerenciado", () => {
  assert.throws(() => wrapLiveContext(wrapLiveContext(sample)), /já contém/);
});
