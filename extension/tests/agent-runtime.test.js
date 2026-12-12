import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import {
  makeFeatureVector,
  scoreRoadmapTask,
  retrieveRoadmapRules
} from "../agent/agent-runtime.js";
import { assembleRoadmapAgentContext } from "../agent/prompt-assembler.js";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const agentRoot = path.join(ROOT, "..", "agent");
const [modelText, knowledgeText, reportText] = await Promise.all([
  readFile(path.join(agentRoot, "model.json"), "utf8"),
  readFile(path.join(agentRoot, "knowledge-base.json"), "utf8"),
  readFile(path.join(agentRoot, "training-report.json"), "utf8")
]);
const model = JSON.parse(modelText);
const knowledgeBase = JSON.parse(knowledgeText);
const report = JSON.parse(reportText);

test("o agente foi treinado em exatamente 3000 atualizações e tem pesos finitos", () => {
  assert.equal(model.training_steps, 3000);
  assert.equal(model.feature_size, 1024);
  assert.equal(model.hidden_size, 32);
  assert.equal(model.threshold_method, "macro_f1_grid_search_on_validation_only");
  assert.equal(report.optimizer_steps, 3000);
  assert.equal(model.source_commit, knowledgeBase.source_commit);
  assert.equal(model.w1.length, model.feature_size * model.hidden_size);
  assert.equal(model.w2.length, model.hidden_size * model.labels.length);
  assert.ok([...model.w1, ...model.b1, ...model.w2, ...model.b2].every(Number.isFinite));
});

test("features e inferência são determinísticas e retornam oito scores brutos", () => {
  const first = makeFeatureVector("agente especializado IA Roadmap treinamento");
  const second = makeFeatureVector("agente especializado IA Roadmap treinamento");
  assert.deepEqual(Array.from(first), Array.from(second));

  const result = scoreRoadmapTask("Integrar um agente especializado e validar a extensão.", model);
  assert.equal(result.allScores.length, 8);
  assert.equal(result.trainingSteps, 3000);
  assert.equal(result.scoreKind, "raw_sigmoid_score_not_calibrated_probability");
  assert.deepEqual(result.allScores, scoreRoadmapTask("Integrar um agente especializado e validar a extensão.", model).allScores);
});

test("o caso-alvo seleciona facetas de engenharia e entrega para a extensão", () => {
  const prompt = "preciso que vc integre um proprio agente de ia especializado nas regras do ia roadmap, crie e treine em 3mil passos ate dar um resultado visivel, para ser integrado e usado na propria extensao do ia roadmap";
  const decision = scoreRoadmapTask(prompt, model);
  const selected = new Set(decision.selected.map((item) => item.label));
  for (const required of [
    "domain_specialization",
    "policy_governance",
    "knowledge_retrieval",
    "task_planning",
    "code_modification",
    "generation_efficiency",
    "evidence_verification",
    "extension_delivery"
  ]) {
    assert.ok(selected.has(required), "faceta esperada ausente: " + required);
  }
  assert.equal(decision.selected.length, 8, "a solicitação-alvo deve ativar as oito facetas treinadas");

  const recorded = report.test.predictions.find((item) => item.id === "test-agent-task-exact");
  assert.ok(recorded, "solicitação exata deve estar no split de teste");
  assert.deepEqual(new Set(recorded.predicted), new Set(recorded.expected));
});

test("recusa um pedido fora do escopo em vez de forçar uma regra", () => {
  const result = scoreRoadmapTask("Desenhe uma floresta ao entardecer com lago e montanhas.", model);
  assert.equal(result.status, "NO_MATCH");
  assert.deepEqual(result.selected, []);
});

test("recupera cartões pertinentes e mantém obrigatória a fronteira de autoridade", () => {
  const decision = scoreRoadmapTask(
    "Implemente e integre o agente do IA Roadmap na extensão Firefox, recupere as regras e valide o resultado.",
    model
  );
  assert.notEqual(decision.status, "NO_MATCH");
  const retrieved = retrieveRoadmapRules(decision, knowledgeBase);
  assert.ok(retrieved.ruleIds.includes("boundary.authority-and-trust"));
  assert.ok(retrieved.cards.some((card) => card.id === "boundary.authority-and-trust" && card.always_include === true));
  assert.ok(retrieved.cards.length >= 2);
  assert.ok(retrieved.cards.every((card) => Array.isArray(card.sources) && card.sources.length > 0));
});

test("assembler preserva solicitação, proveniência e USER_PREAMBLE sem truncamento", async () => {
  const task = "Implemente e integre o agente do IA Roadmap na extensão Firefox, treine o roteador e valide os resultados.";
  const decision = scoreRoadmapTask(task, model);
  const result = await assembleRoadmapAgentContext(task, decision, knowledgeBase, { maxChars: 18000 });

  assert.ok(result.prompt.includes(task));
  assert.ok(result.prompt.includes("[[IA_ROADMAP_USER_TASK_BEGIN]]"));
  assert.ok(result.prompt.includes("USER_PREAMBLE"));
  assert.ok(result.prompt.includes(knowledgeBase.source_commit));
  assert.ok(result.ruleIds.includes("boundary.authority-and-trust"));
  assert.equal(result.trainingSteps, 3000);
  assert.equal(result.deliveryMode, "USER_PREAMBLE");
  assert.equal(result.characterCount, result.prompt.length);
});

test("assembler recusa tarefa sem correspondência suficiente", async () => {
  const task = "Pinte uma paisagem com céu azul.";
  const decision = scoreRoadmapTask(task, model);
  assert.equal(decision.status, "NO_MATCH");
  await assert.rejects(
    assembleRoadmapAgentContext(task, decision, knowledgeBase, { maxChars: 18000 }),
    /não encontrou facetas/
  );
});

test("relatório e dataset declaram separação dos splits e scores não calibrados", () => {
  assert.equal(report.source_commit, model.source_commit);
  assert.ok(report.dataset_sha256);
  assert.ok(report.knowledge_base_sha256);
  assert.ok(report.model_sha256);
  assert.equal(report.validation.sample_count, 12);
  assert.equal(report.test.sample_count, 13);
  assert.ok(report.limitations.some((item) => item.includes("probabilidades calibradas")));
});

test("o conjunto de teste contém um caso fora de escopo e o agente se abstém", () => {
  const outOfDomain = report.test.predictions.find((item) => item.id === "ood-test-landscape");
  assert.ok(outOfDomain, "caso OOD deve estar no test split");
  assert.deepEqual(outOfDomain.expected, []);
  assert.deepEqual(outOfDomain.predicted, []);
});
