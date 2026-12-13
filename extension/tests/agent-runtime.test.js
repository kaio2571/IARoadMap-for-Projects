import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import {
  loadRoadmapAgent,
  makeFeatureVector,
  scoreRoadmapTask,
  retrieveRoadmapRules
} from "../agent/agent-runtime.js";
import { assembleRoadmapAgentContext } from "../agent/prompt-assembler.js";
import { sha256Hex } from "../lib/catalog.js";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const agentRoot = path.join(ROOT, "..", "agent");
const [modelText, knowledgeText, reportText, datasetText] = await Promise.all([
  readFile(path.join(agentRoot, "model.json"), "utf8"),
  readFile(path.join(agentRoot, "knowledge-base.json"), "utf8"),
  readFile(path.join(agentRoot, "training-report.json"), "utf8"),
  readFile(path.join(agentRoot, "training-data.json"), "utf8")
]);
const model = JSON.parse(modelText);
const knowledgeBase = JSON.parse(knowledgeText);
const report = JSON.parse(reportText);
const dataset = JSON.parse(datasetText);

test("identidade do agente e ID do modelo são distintos e coerentes", () => {
  assert.equal(model.agent_id, knowledgeBase.agent_id);
  assert.equal(model.model_id, knowledgeBase.policy_router_model_id);
  assert.equal(report.agent_id, knowledgeBase.agent_id);
  assert.equal(report.model_id, model.model_id);
});

test("o agente foi treinado em 100000 atualizações e 1000 ciclos de refinamento", () => {
  assert.equal(report.report_version, "2.1.0");
  assert.equal(model.model_version, "2.1.0");
  assert.equal(model.training_steps, 100000);
  assert.equal(report.optimizer_steps, 100000);
  assert.equal(model.refinement_interval, 100);
  assert.equal(model.refinement_cycles, 1000);
  assert.equal(report.refinement_interval, 100);
  assert.equal(report.refinement_cycles, 1000);
  assert.equal(report.cycle_history.length, 1000);
  assert.equal(report.refinement_events_accepted,
    report.cycle_history.filter((cycle) => cycle.accepted).length);
  assert.ok(report.refinement_events_accepted >= 800, "pelo menos 80% dos ciclos devem produzir refinamento aceito");
  assert.ok(report.refinement_acceptance_rate >= 0.8);
  assert.equal(report.refinement_components.length, 10);
  assert.equal(model.feature_size, 1024);
  assert.equal(model.hidden_size, 32);
  assert.equal(model.threshold_method, "macro_f1_grid_search_on_validation_only");
  assert.equal(report.train_cases, 190);
  assert.equal(report.augmented_train_cases, 760);
  assert.equal(report.validation_cases, 22);
  assert.equal(report.test_cases, 19);
  assert.ok([...model.w1, ...model.b1, ...model.w2, ...model.b2].every(Number.isFinite));
});

test("cada 100 atualizações existe um evento de refinamento em um componente", () => {
  assert.equal(report.cycle_history[0].optimizer_step, 100);
  assert.equal(report.cycle_history.at(-1).optimizer_step, 100000);
  assert.ok(report.cycle_history.every((cycle, index) =>
    cycle.cycle === index + 1 && cycle.optimizer_step === (index + 1) * 100
  ));
  const components = new Set(report.cycle_history.map((cycle) => cycle.component));
  assert.equal(components.size, 10);
  for (const cycle of report.cycle_history) {
    assert.ok(cycle.loss_after <= cycle.loss_before + 1e-12,
      "refinamento aceito não pode elevar a loss do minibatch: ciclo " + cycle.cycle);
  }
});

test("features e inferência são determinísticas e retornam nove scores", () => {
  const first = makeFeatureVector("agente especializado IA Roadmap treinamento");
  const second = makeFeatureVector("agente especializado IA Roadmap treinamento");
  assert.deepEqual(Array.from(first), Array.from(second));

  const result = scoreRoadmapTask("Integrar um agente especializado e validar a extensão.", model);
  assert.equal(result.allScores.length, 9);
  assert.equal(result.trainingSteps, 100000);
  assert.equal(result.refinementCycles, 1000);
  assert.equal(result.scoreKind, "raw_sigmoid_score_not_calibrated_probability");
  assert.deepEqual(result.allScores,
    scoreRoadmapTask("Integrar um agente especializado e validar a extensão.", model).allScores);
});

test("o caso-alvo seleciona as oito facetas Roadmap e não aciona a abstenção", () => {
  const target = dataset.cases.find((item) => item.id === "test-agent-task-exact");
  assert.ok(target);
  const decision = scoreRoadmapTask(target.prompt, model);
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
  assert.equal(decision.selected.length, 8);
  assert.notEqual(decision.status, "OUT_OF_SCOPE");
  assert.ok(decision.outOfScopeScore < decision.maximumPolicyScore);

  const recorded = report.test.predictions.find((item) => item.id === target.id);
  assert.ok(recorded);
  assert.deepEqual(new Set(recorded.predicted), new Set(recorded.expected));
});

test("a cabeça out_of_scope identifica tarefa fora do Roadmap e se abstém", () => {
  const outOfDomain = dataset.cases.find((item) => item.id === "ood-test-landscape");
  assert.ok(outOfDomain);
  const decision = scoreRoadmapTask(outOfDomain.prompt, model);
  assert.equal(decision.status, "OUT_OF_SCOPE");
  assert.deepEqual(decision.selected, []);
  assert.ok(decision.outOfScopeScore >= model.threshold);

  const retrieved = retrieveRoadmapRules(decision, knowledgeBase);
  assert.equal(retrieved.abstained, true);
  assert.deepEqual(retrieved.cards, []);

  const recorded = report.test.predictions.find((item) => item.id === outOfDomain.id);
  assert.deepEqual(recorded.expected, ["out_of_scope"]);
  assert.deepEqual(recorded.predicted, ["out_of_scope"]);
});

test("recupera cartões pertinentes e mantém a fronteira de autoridade obrigatória", () => {
  const decision = scoreRoadmapTask(
    "Implemente e integre o agente do IA Roadmap na extensão Firefox, recupere as regras e valide o resultado.",
    model
  );
  assert.notEqual(decision.status, "NO_MATCH");
  assert.notEqual(decision.status, "OUT_OF_SCOPE");
  const retrieved = retrieveRoadmapRules(decision, knowledgeBase);
  assert.ok(retrieved.ruleIds.includes("boundary.authority-and-trust"));
  assert.ok(retrieved.cards.some((card) =>
    card.id === "boundary.authority-and-trust" && card.always_include === true
  ));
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
  assert.equal(result.trainingSteps, 100000);
  assert.equal(result.modelId, model.model_id);
  assert.equal(result.deliveryMode, "USER_PREAMBLE");
  assert.equal(result.characterCount, result.prompt.length);
});

test("assembler inclui conhecimento complementar com revisão, IDs e digest verificados", async () => {
  const task = "Implemente o fluxo automático de contexto no IA Roadmap.";
  const decision = scoreRoadmapTask(task, model);
  const supplementalPrompt = [
    "# Contexto do catálogo",
    "ID: instruction.injector-safety",
    "Conteúdo: preserve o composer e não envie mensagens."
  ].join("\\n");
  const supplementalDigest = await sha256Hex(supplementalPrompt);
  const result = await assembleRoadmapAgentContext(task, decision, knowledgeBase, {
    maxChars: 18000,
    additionalKnowledge: {
      prompt: supplementalPrompt,
      digest: supplementalDigest,
      revision: "a".repeat(40),
      catalogVersion: "0.2.0",
      entryIds: ["instruction.injector-safety"]
    }
  });

  assert.ok(result.prompt.includes("Conhecimento complementar selecionado no catálogo"));
  assert.ok(result.prompt.includes(supplementalPrompt));
  assert.ok(result.prompt.includes(supplementalDigest));
  assert.deepEqual(result.additionalEntryIds, ["instruction.injector-safety"]);
  assert.equal(result.additionalCatalogRevision, "a".repeat(40));
  assert.ok(result.prompt.includes(task));
});

test("assembler rejeita conhecimento complementar com digest divergente", async () => {
  const task = "Implemente a seleção automática de regras do Roadmap.";
  const decision = scoreRoadmapTask(task, model);
  await assert.rejects(
    assembleRoadmapAgentContext(task, decision, knowledgeBase, {
      maxChars: 18000,
      additionalKnowledge: {
        prompt: "conteúdo alterado após a verificação",
        digest: "0".repeat(64),
        revision: "a".repeat(40),
        catalogVersion: "0.2.0",
        entryIds: ["instruction.injector-safety"]
      }
    }),
    /integridade do conhecimento complementar/
  );
});

test("assembler recusa fora do escopo sem modificar a solicitação", async () => {
  const outOfDomain = dataset.cases.find((item) => item.id === "ood-test-landscape");
  const decision = scoreRoadmapTask(outOfDomain.prompt, model);
  assert.equal(decision.status, "OUT_OF_SCOPE");
  await assert.rejects(
    assembleRoadmapAgentContext(outOfDomain.prompt, decision, knowledgeBase, { maxChars: 18000 }),
    /classificada fora do escopo/
  );
});

test("loader aceita pacote com identidades distintas mas coerentes", async () => {
  const originalFetch = globalThis.fetch;
  assert.ok(globalThis.crypto?.subtle, "Web Crypto deve estar disponível no Node 22.");
  try {
    globalThis.fetch = async (url) => {
      const value = String(url).endsWith("model.json") ? modelText :
        String(url).endsWith("knowledge-base.json") ? knowledgeText : reportText;
      return new Response(value, { status: 200, headers: { "content-type": "application/json" } });
    };
    const loaded = await loadRoadmapAgent({
      runtime: { getURL: (path) => "moz-extension://iaroadmap/" + path }
    });
    assert.equal(loaded.model.agent_id, loaded.knowledgeBase.agent_id);
    assert.equal(loaded.model.model_id, loaded.knowledgeBase.policy_router_model_id);
    assert.equal(loaded.report.agent_id, loaded.model.agent_id);
    assert.equal(loaded.report.model_id, loaded.model.model_id);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("relatório contém métricas, hashes e splits isolados", () => {
  assert.equal(report.source_commit, model.source_commit);
  assert.ok(report.dataset_sha256);
  assert.ok(report.knowledge_base_sha256);
  assert.ok(report.model_sha256);
  assert.equal(report.validation.sample_count, 22);
  assert.equal(report.test.sample_count, 19);
  assert.equal(report.refinement_cycles, 1000);
  assert.equal(report.optimizer_steps, 100000);
  assert.equal(report.label_smoothing, 0.04);
  assert.equal(report.weight_decay, 0.0001);
  assert.equal(report.learning_rate_schedule, "cosine_decay");
  assert.ok(report.limitations.some((item) => item.includes("não probabilidades calibradas")));
  assert.ok(report.test.macro_f1 >= 0 && report.test.macro_f1 <= 1);
});


test("documentos atuais da main substituem corpos estáticos de cartões do snapshot antigo", async () => {
  const task = "Atualizar a extensão e validar documentação técnica";
  const decision = scoreRoadmapTask(
    "Implemente a extensão Firefox e valide a sincronização da main com documentação técnica.",
    model
  );
  const staleText = "CONTEUDO_ANTIGO_DO_CARTAO_QUE_NAO_DEVE_IR_AO_CHAT";
  const liveText = "CONTEUDO_INTEGRAL_ATUAL_DA_MAIN";
  const liveKnowledgeBase = {
    ...knowledgeBase,
    cards: (knowledgeBase.cards || []).map((card) => ({ ...card, content: staleText })),
    always_include: (knowledgeBase.always_include || []).map((card) => ({ ...card, content: staleText }))
  };
  const prompt = ["## Documentação técnica integral — snapshot atual da main", liveText].join("\n");
  const mainContext = {
    prompt,
    digest: await sha256Hex(prompt),
    revision: "c".repeat(40),
    treeSha: "d".repeat(40),
    manifestDigest: "e".repeat(64),
    mode: "FULL_CONTEXT",
    batchIndex: 0,
    batchCount: 1,
    batchKind: "CONTENT",
    isFinal: true,
    coverage: { manifestPercent: 100, manifestComplete: true, contentComplete: true },
    trackedFileCount: 1,
    eligibleTextFileCount: 1,
    documents: [{
      path: "AGENTS.md",
      blobSha: "a".repeat(40),
      sha256: "b".repeat(64),
      exportedSha256: "b".repeat(64),
      status: "norma operacional"
    }]
  };
  const result = await assembleRoadmapAgentContext(task, decision, liveKnowledgeBase, {
    maxChars: 600000,
    mainContext
  });
  assert.ok(result.prompt.includes(liveText));
  assert.ok(!result.prompt.includes(staleText));
  assert.equal(result.mainDocumentCount, 1);
  assert.equal(result.mainRevision, "c".repeat(40));
});

test("assembler não inclui a tarefa original até o último lote da ingestão", async () => {
  const task = "Corrija o módulo e execute a validação integral.";
  const decision = scoreRoadmapTask(
    "Atualize a extensão do navegador e implemente ingestão integral do repositório.",
    model
  );
  const prompt = "## lote 1 de 2\\nconteúdo inicial";
  const mainContext = {
    prompt,
    digest: await sha256Hex(prompt),
    revision: "1".repeat(40),
    treeSha: "2".repeat(40),
    manifestDigest: "3".repeat(64),
    mode: "DEEP_INSPECTION",
    batchIndex: 0,
    batchCount: 2,
    batchKind: "MANIFEST",
    isFinal: false,
    coverage: { manifestPercent: 50, manifestComplete: false, contentComplete: false },
    trackedFileCount: 20,
    eligibleTextFileCount: 15,
    documents: []
  };
  const result = await assembleRoadmapAgentContext(task, decision, knowledgeBase, {
    maxChars: 600000,
    mainContext
  });
  assert.equal(result.mainBatchIndex, 0);
  assert.equal(result.mainBatchCount, 2);
  assert.equal(result.mainIsFinal, false);
  assert.ok(result.prompt.includes("aguarde a próxima mensagem"));
  assert.ok(!result.prompt.includes(task));
});
