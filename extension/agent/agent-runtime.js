import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "../lib/task-markers.js";

const EXPECTED_AGENT_ID = "iaroadmap.policy-specialist";
const EXPECTED_MODEL_ID = "iaroadmap-policy-router";
const EXPECTED_SOURCE_COMMIT = "8a186159fd84537224e14602595cf66b5486eacb";
const EXPECTED_LABELS = [
  "domain_specialization",
  "policy_governance",
  "knowledge_retrieval",
  "task_planning",
  "code_modification",
  "generation_efficiency",
  "evidence_verification",
  "extension_delivery",
  "out_of_scope"
];

let loadPromise = null;

function normalize(text) {
  return String(text || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/\b(?:3\s*mil|3000)\b/g, "tres mil");
}

function hashText(text) {
  let hash = 0x811c9dc5;
  for (let i = 0; i < text.length; i += 1) {
    hash ^= text.charCodeAt(i);
    hash = Math.imul(hash, 0x01000193) >>> 0;
  }
  return hash >>> 0;
}

export function extractTaskText(value) {
  const source = String(value || "").trim();
  const begin = source.lastIndexOf(TASK_BEGIN_MARKER);
  if (begin < 0) return source;
  const contentStart = begin + TASK_BEGIN_MARKER.length;
  const end = source.indexOf(TASK_END_MARKER, contentStart);
  if (end < 0) return source;
  const currentTask = source.slice(contentStart, end).trim();
  const appended = source.slice(end + TASK_END_MARKER.length).trim();
  return [currentTask, appended].filter(Boolean).join("\n\n").trim();
}

export function makeFeatureVector(text, featureSize = 1024) {
  if (!Number.isInteger(featureSize) || featureSize !== 1024) {
    throw new Error("Tamanho de vetor incompatível com o modelo treinado.");
  }
  const tokens = normalize(text).match(/[a-z0-9]+/g) || [];
  const terms = [];
  for (let i = 0; i < tokens.length; i += 1) {
    terms.push("w:" + tokens[i]);
    if (i + 1 < tokens.length) terms.push("b:" + tokens[i] + "_" + tokens[i + 1]);
    const padded = "^" + tokens[i] + "$";
    for (let size = 3; size <= 5; size += 1) {
      for (let offset = 0; offset + size <= padded.length; offset += 1) {
        terms.push("c:" + padded.slice(offset, offset + size));
      }
    }
  }

  const vector = new Float64Array(featureSize);
  for (const term of terms) {
    const hash = hashText(term);
    vector[hash & (featureSize - 1)] += (hash & 0x80000000) === 0 ? 1 : -1;
  }
  let norm = 0;
  for (const value of vector) norm += value * value;
  norm = Math.sqrt(norm) || 1;
  for (let i = 0; i < vector.length; i += 1) vector[i] /= norm;
  return vector;
}

function sigmoid(value) {
  if (value < -30) return 0;
  if (value > 30) return 1;
  return 1 / (1 + Math.exp(-value));
}

function validateModel(model) {
  if (!model ||
      model.agent_id !== EXPECTED_AGENT_ID ||
      model.model_id !== EXPECTED_MODEL_ID ||
      model.model_version !== "2.4.0" ||
      model.dataset_version !== "0.3.0" ||
      model.training_steps !== 100000 ||
      model.refinement_interval !== 100 ||
      model.refinement_cycles !== 1000 ||
      model.source_commit !== EXPECTED_SOURCE_COMMIT ||
      model.feature_size !== 1024 ||
      model.hidden_size !== 32 ||
      !Array.isArray(model.labels) ||
      model.labels.length !== EXPECTED_LABELS.length ||
      model.labels.some((label, index) => label !== EXPECTED_LABELS[index])) {
    throw new Error("Modelo do agente ausente, inválido ou com identidade, treinamento ou proveniência incompatíveis.");
  }

  const expectedLengths = {
    w1: model.feature_size * model.hidden_size,
    b1: model.hidden_size,
    w2: model.hidden_size * model.labels.length,
    b2: model.labels.length
  };
  for (const [key, length] of Object.entries(expectedLengths)) {
    if (!Array.isArray(model[key]) || model[key].length !== length ||
        !model[key].every(Number.isFinite)) {
      throw new Error("Pesos inválidos no modelo treinado: " + key + ".");
    }
  }
  if (!Number.isFinite(model.threshold) || model.threshold <= 0 || model.threshold >= 1) {
    throw new Error("Threshold de classificação inválido.");
  }
}

export function scoreRoadmapTask(text, model) {
  validateModel(model);
  const input = makeFeatureVector(text, model.feature_size);
  const hidden = new Float64Array(model.hidden_size);
  for (let h = 0; h < model.hidden_size; h += 1) {
    let sum = model.b1[h];
    const offset = h * model.feature_size;
    for (let i = 0; i < model.feature_size; i += 1) {
      sum += input[i] * model.w1[offset + i];
    }
    hidden[h] = Math.tanh(sum);
  }

  const scores = [];
  for (let o = 0; o < model.labels.length; o += 1) {
    let sum = model.b2[o];
    const offset = o * model.hidden_size;
    for (let h = 0; h < model.hidden_size; h += 1) {
      sum += hidden[h] * model.w2[offset + h];
    }
    scores.push({ label: model.labels[o], score: sigmoid(sum) });
  }
  scores.sort((a, b) => b.score - a.score || a.label.localeCompare(b.label));

  const outOfScopeScore = scores.find((item) => item.label === "out_of_scope")?.score || 0;
  const policyScores = scores.filter((item) => item.label !== "out_of_scope");
  const maximumPolicyScore = policyScores.reduce((max, item) => Math.max(max, item.score), 0);
  const isOutOfScope = outOfScopeScore >= model.threshold &&
    outOfScopeScore >= maximumPolicyScore;
  const selected = isOutOfScope
    ? []
    : policyScores.filter((item) => item.score >= model.threshold);

  return {
    status: isOutOfScope
      ? "OUT_OF_SCOPE"
      : selected.length > 1 ? "MULTI_FACET" : selected.length === 1 ? "PROVISIONAL" : "NO_MATCH",
    selected,
    allScores: scores,
    outOfScopeScore,
    maximumPolicyScore,
    modelId: model.model_id,
    agentId: model.agent_id,
    modelVersion: model.model_version,
    trainingSteps: model.training_steps,
    refinementInterval: model.refinement_interval,
    refinementCycles: model.refinement_cycles,
    sourceCommit: model.source_commit,
    datasetVersion: model.dataset_version,
    threshold: model.threshold,
    scoreKind: "raw_sigmoid_score_not_calibrated_probability"
  };
}

async function sha256Hex(text) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(digest), (value) => value.toString(16).padStart(2, "0")).join("");
}

export async function loadRoadmapAgent(api) {
  if (loadPromise) return loadPromise;

  loadPromise = (async () => {
    const base = api.runtime.getURL("agent/");
    const [modelResponse, knowledgeResponse, reportResponse] = await Promise.all([
      fetch(base + "model.json", { cache: "no-store" }),
      fetch(base + "knowledge-base.json", { cache: "no-store" }),
      fetch(base + "training-report.json", { cache: "no-store" })
    ]);
    if (!modelResponse.ok) {
      throw new Error("Modelo treinado ausente. Reinstale o pacote gerado pela CI.");
    }
    if (!knowledgeResponse.ok || !reportResponse.ok) {
      throw new Error("Base de regras ou relatório de treinamento ausente no pacote.");
    }

    const [modelText, knowledgeText, reportText] = await Promise.all([
      modelResponse.text(),
      knowledgeResponse.text(),
      reportResponse.text()
    ]);
    const [model, knowledgeBase, report] = [
      JSON.parse(modelText),
      JSON.parse(knowledgeText),
      JSON.parse(reportText)
    ];

    validateModel(model);
    if (knowledgeBase.agent_version !== "0.3.0" ||
        knowledgeBase.agent_id !== model.agent_id ||
        knowledgeBase.policy_router_model_id !== model.model_id ||
        knowledgeBase.source_commit !== model.source_commit ||
        report.report_version !== "2.4.0" ||
        report.agent_id !== model.agent_id ||
        report.model_id !== model.model_id ||
        report.model_version !== model.model_version ||
        report.dataset_version !== model.dataset_version ||
        report.source_commit !== model.source_commit ||
        report.optimizer_steps !== 100000 ||
        model.input_dropout_rate !== 0.12 ||
        report.input_dropout_rate !== model.input_dropout_rate ||
        report.generated_case_count !== 1000 ||
        report.generated_seed_count !== 250 ||
        !Number.isInteger(model.selected_optimizer_step) ||
        model.selected_optimizer_step < 5000 ||
        model.selected_optimizer_step > 100000 ||
        model.selected_optimizer_step % 5000 !== 0 ||
        !Number.isFinite(model.best_validation_macro_f1) ||
        model.best_validation_macro_f1 < 0 ||
        model.best_validation_macro_f1 > 1 ||
        report.selected_optimizer_step !== model.selected_optimizer_step ||
        report.best_validation_macro_f1 !== model.best_validation_macro_f1 ||
        !Array.isArray(report.validation_checkpoints) ||
        report.validation_checkpoints.length !== 20 ||
        report.generated_split_counts?.train !== 700 ||
        report.generated_seed_split_counts?.train !== 175 ||
        report.generated_seed_split_counts?.validation !== 37 ||
        report.generated_seed_split_counts?.test !== 38 ||
        report.generated_split_counts?.validation !== 148 ||
        report.generated_split_counts?.test !== 152 ||
        report.refinement_interval !== 100 ||
        report.refinement_cycles !== 1000 ||
        !Array.isArray(report.cycle_history) ||
        report.cycle_history.length !== 1000) {
      throw new Error("Identidade do agente, ID do modelo, relatório ou snapshot de regras incompatíveis.");
    }

    const [actualModelHash, actualKnowledgeHash] = await Promise.all([
      sha256Hex(modelText.trim()),
      sha256Hex(knowledgeText)
    ]);
    if (actualModelHash !== report.model_sha256 ||
        actualKnowledgeHash !== report.knowledge_base_sha256) {
      throw new Error("A integridade do modelo ou da base de regras não foi confirmada.");
    }

    return { model, knowledgeBase, report };
  })().catch((error) => {
    loadPromise = null;
    throw error;
  });

  return loadPromise;
}

export function retrieveRoadmapRules(decision, knowledgeBase) {
  if (!decision || !knowledgeBase || decision.sourceCommit !== knowledgeBase.source_commit) {
    throw new Error("A decisão do agente não corresponde ao snapshot da base de regras.");
  }
  if (decision.status === "OUT_OF_SCOPE") {
    return { cards: [], ruleIds: [], requiredCount: 0, abstained: true };
  }

  const cards = Array.isArray(knowledgeBase.cards) ? knowledgeBase.cards : [];
  const mandatory = Array.isArray(knowledgeBase.always_include)
    ? knowledgeBase.always_include.map((card) => ({ ...card, always_include: true }))
    : [];
  const wanted = new Set(decision.selected.map((item) => item.label));
  const selected = cards.filter((card) => card.label && wanted.has(card.label));
  const byId = new Map();
  for (const card of [...mandatory, ...selected]) byId.set(card.id, card);
  return {
    cards: [...byId.values()],
    ruleIds: [...byId.keys()],
    requiredCount: mandatory.length,
    abstained: false
  };
}
