import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import {
  assembleGeneralFallbackContext,
  GENERAL_FALLBACK_POLICY_VERSION
} from "../agent/prompt-assembler.js";
import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "../lib/task-markers.js";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const policy = await readFile(path.join(ROOT, "../agent/general-fallback-policy.md"), "utf8");

test("resumo local cobre as regras transversais e identifica sua versão", () => {
  assert.match(policy, /^# IA Roadmap — Resumo geral de regras/m);
  assert.match(policy, new RegExp("\\*\\*Versão do resumo:\\*\\* " + GENERAL_FALLBACK_POLICY_VERSION));
  for (const heading of [
    "## 1. Autoridade e precedência",
    "## 2. Objetivo do usuário em primeiro lugar",
    "## 3. Escopo e prevenção de overengineering",
    "## 4. Inspeção e fontes de verdade",
    "## 5. Planejamento e execução",
    "## 6. Ferramentas, permissões e efeitos colaterais",
    "## 7. Segurança, privacidade e confiança",
    "## 8. Domínios, pesquisa e especialização",
    "## 9. Código, arquivos e artefatos",
    "## 10. Testes, evidências e qualidade",
    "## 11. Eficiência e continuidade",
    "## 12. Comunicação, entrega e versionamento",
    "## 13. Aplicação por tipo de tarefa"
  ]) assert.ok(policy.includes(heading), "seção ausente: " + heading);
});

test("fallback para texto curto preserva a solicitação e inclui o resumo completo", () => {
  const task = "oi";
  const prompt = assembleGeneralFallbackContext(task, policy, "INCOMPLETE_PROMPT");
  assert.ok(prompt.includes("**Modo:** GENERAL_FALLBACK"));
  assert.ok(prompt.includes("**Versão do resumo:** " + GENERAL_FALLBACK_POLICY_VERSION));
  assert.ok(prompt.includes(policy));
  assert.ok(prompt.includes("**Motivo:** A solicitação ainda é curta/incompleta"));
  assert.ok(prompt.includes(TASK_BEGIN_MARKER + "\\n" + task + "\\n" + TASK_END_MARKER));
  assert.ok(prompt.includes("USER_PREAMBLE"));
  assert.ok(prompt.includes("não concede ferramentas/permissões"));
});

test("modelo indisponível, abstenção e contexto especializado indisponível usam o mesmo contrato geral", () => {
  for (const reason of [
    "MODEL_UNAVAILABLE",
    "CLASSIFIER_ABSTAIN",
    "MAIN_CONTEXT_UNAVAILABLE"
  ]) {
    const prompt = assembleGeneralFallbackContext("Implemente esta alteração.", policy, reason);
    assert.ok(prompt.includes("**Modo:** GENERAL_FALLBACK"));
    assert.ok(prompt.includes(TASK_BEGIN_MARKER + "\\nImplemente esta alteração.\\n" + TASK_END_MARKER));
  }
});

test("fallback rejeita solicitação vazia, motivo desconhecido e resumo incompatível", () => {
  assert.throws(() => assembleGeneralFallbackContext("", policy, "INCOMPLETE_PROMPT"), /não pode ficar vazia/);
  assert.throws(() => assembleGeneralFallbackContext("pedido", policy, "UNKNOWN"), /Motivo de fallback/);
  assert.throws(() => assembleGeneralFallbackContext("pedido", policy.replace("1.0.0", "0.0.1"), "MODEL_UNAVAILABLE"), /ausente, incompleto ou incompatível/);
});
