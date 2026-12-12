import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const DATASET_PATH = path.join(ROOT, "training-data.json");
const KNOWLEDGE_PATH = path.join(ROOT, "knowledge-base.json");
const MODEL_PATH = path.join(ROOT, "model.json");
const REPORT_PATH = path.join(ROOT, "training-report.json");
const STEPS = 3000;
const BATCH_SIZE = 4;
const FEATURE_SIZE = 1024;
const HIDDEN_SIZE = 32;
const THRESHOLD = 0.45;
const LEARNING_RATE = 0.009;
const SOURCE_COMMIT = "8a186159fd84537224e14602595cf66b5486eacb";

function hashText(text) {
  let hash = 0x811c9dc5;
  for (let i = 0; i < text.length; i += 1) {
    hash ^= text.charCodeAt(i);
    hash = Math.imul(hash, 0x01000193) >>> 0;
  }
  return hash >>> 0;
}

function normalize(text) {
  return String(text || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/\b(?:3\s*mil|3000)\b/g, "tres mil");
}

function features(text) {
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
  const vector = new Float64Array(FEATURE_SIZE);
  for (const term of terms) {
    const hash = hashText(term);
    const index = hash & (FEATURE_SIZE - 1);
    vector[index] += (hash & 0x80000000) === 0 ? 1 : -1;
  }
  let norm = 0;
  for (const value of vector) norm += value * value;
  norm = Math.sqrt(norm) || 1;
  for (let i = 0; i < vector.length; i += 1) vector[i] /= norm;
  return vector;
}

function makeRng(seed) {
  let state = seed >>> 0;
  return () => {
    state += 0x6D2B79F5;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffle(items, rng) {
  const result = [...items];
  for (let i = result.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [result[i], result[j]] = [result[j], result[i]];
  }
  return result;
}

function augmentCase(item, variant) {
  const prefixes = [
    "No contexto do IA Roadmap, ",
    "Preciso que o agente ",
    "Para esta tarefa, "
  ];
  const suffixes = [
    " Preserve a proveniência e valide o resultado.",
    " Identifique riscos, limites e critérios de aceitação.",
    " Faça isso sem ultrapassar as permissões disponíveis."
  ];
  const replacements = [
    [/implementar/gi, "desenvolver"],
    [/implemente/gi, "construa"],
    [/validar/gi, "verificar"],
    [/verificação/gi, "checagem"],
    [/recuperar/gi, "buscar"],
    [/planejar/gi, "estruturar"],
    [/regras/gi, "normas"],
    [/agente/gi, "especialista"]
  ];
  let prompt = item.prompt;
  const [pattern, replacement] = replacements[variant % replacements.length];
  prompt = prompt.replace(pattern, replacement);
  if (variant % 2 === 0) prompt = prefixes[variant % prefixes.length] + prompt;
  else prompt = prompt + suffixes[variant % suffixes.length];
  return { prompt, labels: item.labels };
}

function sigmoid(value) {
  if (value < -30) return 0;
  if (value > 30) return 1;
  return 1 / (1 + Math.exp(-value));
}

function initWeights(rng, fanIn, fanOut) {
  const limit = Math.sqrt(6 / (fanIn + fanOut));
  const weights = new Float64Array(fanIn * fanOut);
  for (let i = 0; i < weights.length; i += 1) {
    weights[i] = (rng() * 2 - 1) * limit;
  }
  return weights;
}

function predictVector(input, model) {
  const featureSize = model.feature_size;
  const hiddenSize = model.hidden_size;
  const hidden = new Float64Array(hiddenSize);
  for (let h = 0; h < hiddenSize; h += 1) {
    let sum = model.b1[h];
    const offset = h * featureSize;
    for (let i = 0; i < featureSize; i += 1) sum += input[i] * model.w1[offset + i];
    hidden[h] = Math.tanh(sum);
  }
  const scores = new Float64Array(model.labels.length);
  for (let o = 0; o < model.labels.length; o += 1) {
    let sum = model.b2[o];
    const offset = o * hiddenSize;
    for (let h = 0; h < hiddenSize; h += 1) sum += hidden[h] * model.w2[offset + h];
    scores[o] = sigmoid(sum);
  }
  return Array.from(scores);
}

function evaluate(cases, model) {
  const labelIds = model.labels;
  let tp = 0, fp = 0, fn = 0, exact = 0;
  const perLabel = {};
  for (const id of labelIds) perLabel[id] = { tp: 0, fp: 0, fn: 0 };
  const predictions = [];

  for (const item of cases) {
    const scores = predictVector(features(item.prompt), model);
    const expected = new Set(item.labels);
    const predicted = new Set(labelIds.filter((id, i) => scores[i] >= model.threshold));
    let exactMatch = true;

    for (const id of labelIds) {
      const yes = expected.has(id), guess = predicted.has(id);
      if (yes && guess) { tp++; perLabel[id].tp++; }
      else if (!yes && guess) { fp++; perLabel[id].fp++; exactMatch = false; }
      else if (yes && !guess) { fn++; perLabel[id].fn++; exactMatch = false; }
    }
    if (exactMatch) exact++;

    predictions.push({
      id: item.id,
      expected: item.labels,
      predicted: [...predicted],
      raw_scores: Object.fromEntries(labelIds.map((id, i) => [id, Number(scores[i].toFixed(4))])),
      exact_match: exactMatch
    });
  }

  const precision = tp + fp ? tp / (tp + fp) : 0;
  const recall = tp + fn ? tp / (tp + fn) : 0;
  const f1 = precision + recall ? 2 * precision * recall / (precision + recall) : 0;
  const macroF1 = labelIds.reduce((sum, id) => {
    const v = perLabel[id];
    const p = v.tp + v.fp ? v.tp / (v.tp + v.fp) : 0;
    const r = v.tp + v.fn ? v.tp / (v.tp + v.fn) : 0;
    return sum + (p + r ? 2 * p * r / (p + r) : 0);
  }, 0) / labelIds.length;

  return {
    sample_count: cases.length,
    exact_match_accuracy: exact / (cases.length || 1),
    micro_precision: precision,
    micro_recall: recall,
    micro_f1: f1,
    macro_f1: macroF1,
    per_label: perLabel,
    predictions
  };
}

function chooseThreshold(validationCases, model) {
  let best = { threshold: model.threshold, macroF1: -1, precision: -1 };
  for (let candidate = 0.15; candidate <= 0.801; candidate += 0.025) {
    model.threshold = Number(candidate.toFixed(3));
    const metrics = evaluate(validationCases, model);
    if (metrics.macro_f1 > best.macroF1 + 1e-9 ||
        (Math.abs(metrics.macro_f1 - best.macroF1) <= 1e-9 && metrics.micro_precision > best.precision)) {
      best = {
        threshold: model.threshold,
        macroF1: metrics.macro_f1,
        precision: metrics.micro_precision
      };
    }
  }
  model.threshold = best.threshold;
  model.threshold_method = "macro_f1_grid_search_on_validation_only";
  return best;
}

function train(dataset) {
  const labelIds = dataset.labels;
  if (labelIds.length !== 8) throw new Error("Esperadas exatamente oito famílias de regras.");
  if (dataset.source_commit !== SOURCE_COMMIT) throw new Error("Dataset aponta para um commit-fonte inesperado.");
  if (dataset.cases.some((item) => !["train", "validation", "test"].includes(item.split))) {
    throw new Error("Split inválido no dataset.");
  }
  for (const item of dataset.cases) {
    if (!item.prompt || !Array.isArray(item.labels) || item.labels.some((id) => !labelIds.includes(id))) {
      throw new Error("Caso de treino inválido: " + item.id);
    }
  }

  const trainCases = dataset.cases.filter((item) => item.split === "train");
  const validationCases = dataset.cases.filter((item) => item.split === "validation");
  const testCases = dataset.cases.filter((item) => item.split === "test");
  if (!trainCases.length || !validationCases.length || !testCases.length) {
    throw new Error("Dataset precisa conter train, validation e test separados.");
  }

  const augmented = trainCases.flatMap((item) => [
    item,
    augmentCase(item, 1),
    augmentCase(item, 2)
  ]);
  const rng = makeRng(0x1A202612);
  const model = {
    model_id: "iaroadmap-policy-router",
    model_version: "1.0.0",
    source_commit: SOURCE_COMMIT,
    dataset_version: dataset.dataset_version,
    feature_size: FEATURE_SIZE,
    hidden_size: HIDDEN_SIZE,
    labels: labelIds,
    threshold: THRESHOLD,
    training_steps: STEPS,
    optimizer: "Adam",
    learning_rate: LEARNING_RATE,
    batch_size: BATCH_SIZE,
    w1: Array.from(initWeights(rng, FEATURE_SIZE, HIDDEN_SIZE)),
    b1: Array(HIDDEN_SIZE).fill(0),
    w2: Array.from(initWeights(rng, HIDDEN_SIZE, labelIds.length)),
    b2: Array(labelIds.length).fill(0)
  };

  const parameterGroups = [
    { key: "w1", m: new Float64Array(model.w1.length), v: new Float64Array(model.w1.length) },
    { key: "b1", m: new Float64Array(model.b1.length), v: new Float64Array(model.b1.length) },
    { key: "w2", m: new Float64Array(model.w2.length), v: new Float64Array(model.w2.length) },
    { key: "b2", m: new Float64Array(model.b2.length), v: new Float64Array(model.b2.length) }
  ];
  let lastLoss = 0;
  let order = [];
  const stepsPerEpoch = Math.ceil(augmented.length / BATCH_SIZE);

  for (let step = 1; step <= STEPS; step += 1) {
    if ((step - 1) % stepsPerEpoch === 0) order = shuffle(augmented, rng);
    const batchStart = ((step - 1) * BATCH_SIZE) % order.length;
    const batch = [];
    for (let j = 0; j < BATCH_SIZE; j += 1) batch.push(order[(batchStart + j) % order.length]);

    const gW1 = new Float64Array(model.w1.length);
    const gB1 = new Float64Array(model.b1.length);
    const gW2 = new Float64Array(model.w2.length);
    const gB2 = new Float64Array(model.b2.length);
    let loss = 0;

    for (const sample of batch) {
      const x = features(sample.prompt);
      const y = labelIds.map((id) => sample.labels.includes(id) ? 1 : 0);
      const hidden = new Float64Array(HIDDEN_SIZE);

      for (let h = 0; h < HIDDEN_SIZE; h += 1) {
        let sum = model.b1[h];
        const offset = h * FEATURE_SIZE;
        for (let i = 0; i < FEATURE_SIZE; i += 1) sum += x[i] * model.w1[offset + i];
        hidden[h] = Math.tanh(sum);
      }

      const output = new Float64Array(labelIds.length);
      const dOutput = new Float64Array(labelIds.length);
      for (let o = 0; o < labelIds.length; o += 1) {
        let sum = model.b2[o];
        const offset = o * HIDDEN_SIZE;
        for (let h = 0; h < HIDDEN_SIZE; h += 1) sum += hidden[h] * model.w2[offset + h];
        output[o] = sigmoid(sum);
        const safe = Math.min(1 - 1e-9, Math.max(1e-9, output[o]));
        loss += -(y[o] * Math.log(safe) + (1 - y[o]) * Math.log(1 - safe)) / labelIds.length;
        dOutput[o] = (output[o] - y[o]) / (BATCH_SIZE * labelIds.length);
        gB2[o] += dOutput[o];
        const offset2 = o * HIDDEN_SIZE;
        for (let h = 0; h < HIDDEN_SIZE; h += 1) gW2[offset2 + h] += dOutput[o] * hidden[h];
      }

      for (let h = 0; h < HIDDEN_SIZE; h += 1) {
        let sum = 0;
        for (let o = 0; o < labelIds.length; o += 1) sum += dOutput[o] * model.w2[o * HIDDEN_SIZE + h];
        const dHidden = sum * (1 - hidden[h] * hidden[h]);
        gB1[h] += dHidden;
        const offset = h * FEATURE_SIZE;
        for (let i = 0; i < FEATURE_SIZE; i += 1) gW1[offset + i] += dHidden * x[i];
      }
    }
    lastLoss = loss / BATCH_SIZE;

    for (const group of parameterGroups) {
      const params = model[group.key];
      const gradients = group.key === "w1" ? gW1 : group.key === "b1" ? gB1 :
        group.key === "w2" ? gW2 : gB2;
      for (let i = 0; i < params.length; i += 1) {
        const grad = gradients[i];
        group.m[i] = 0.9 * group.m[i] + 0.1 * grad;
        group.v[i] = 0.999 * group.v[i] + 0.001 * grad * grad;
        const mHat = group.m[i] / (1 - Math.pow(0.9, step));
        const vHat = group.v[i] / (1 - Math.pow(0.999, step));
        params[i] -= LEARNING_RATE * mHat / (Math.sqrt(vHat) + 1e-8);
      }
    }

    if (step % 500 === 0) {
      process.stdout.write("TRAIN_STEP " + step + "/" + STEPS + " loss=" + lastLoss.toFixed(6) + "\n");
    }
  }

  const thresholdSelection = chooseThreshold(validationCases, model);
  const validation = evaluate(validationCases, model);
  const test = evaluate(testCases, model);
  model.training_metrics = {
    validation_macro_f1: validation.macro_f1,
    validation_micro_f1: validation.micro_f1,
    test_macro_f1: test.macro_f1,
    test_micro_f1: test.micro_f1,
    selected_threshold: model.threshold
  };
  return { model, train_count: trainCases.length, augmented_count: augmented.length, last_loss: lastLoss, validation, test, thresholdSelection };
}

const [datasetText, knowledgeText] = await Promise.all([
  readFile(DATASET_PATH, "utf8"),
  readFile(KNOWLEDGE_PATH, "utf8")
]);
const dataset = JSON.parse(datasetText);
const knowledgeBase = JSON.parse(knowledgeText);
if (knowledgeBase.source_commit !== SOURCE_COMMIT || knowledgeBase.agent_id !== "iaroadmap.policy-specialist") {
  throw new Error("Knowledge base is not pinned to the expected Roadmap source snapshot.");
}
const trained = train(dataset);
const modelText = JSON.stringify(trained.model);
const datasetHash = createHash("sha256").update(datasetText).digest("hex");
const knowledgeBaseHash = createHash("sha256").update(knowledgeText).digest("hex");
const modelHash = createHash("sha256").update(modelText).digest("hex");
const report = {
  report_version: "1.0.0",
  agent_id: trained.model.model_id,
  model_version: trained.model.model_version,
  source_commit: trained.model.source_commit,
  dataset_version: trained.model.dataset_version,
  dataset_sha256: datasetHash,
  knowledge_base_sha256: knowledgeBaseHash,
  model_sha256: modelHash,
  optimizer_steps: STEPS,
  train_cases: trained.train_count,
  augmented_train_cases: trained.augmented_count,
  validation: trained.validation,
  test: trained.test,
  threshold: trained.model.threshold,
  threshold_selection: {
    method: trained.model.threshold_method,
    validation_macro_f1: trained.thresholdSelection.macroF1,
    validation_precision: trained.thresholdSelection.precision
  },
  trained_at: new Date().toISOString(),
  limitations: [
    "Corpus pequeno, curado e sintético a partir dos contratos declarados; não representa tráfego real.",
    "As saídas sigmoid são scores brutos, não probabilidades calibradas.",
    "O modelo roteia famílias de políticas; não gera texto livre nem substitui um LLM.",
    "As regras incluídas são resumos de documentos pinados, não um manifesto de políticas aprovado por trust store."
  ]
};
await writeFile(MODEL_PATH, modelText + "\n", "utf8");
await writeFile(REPORT_PATH, JSON.stringify(report, null, 2) + "\n", "utf8");

const targetCase = dataset.cases.find((item) => item.id === "test-agent-task-exact");
const targetScores = predictVector(features(targetCase.prompt), trained.model);
const targetSelected = trained.model.labels.filter((id, index) => targetScores[index] >= trained.model.threshold);
process.stdout.write("TRAINING_COMPLETE steps=" + STEPS + " model_sha256=" + modelHash + "\n");
process.stdout.write("THRESHOLD selected=" + trained.model.threshold.toFixed(3) +
  " method=" + trained.model.threshold_method + "\n");
process.stdout.write("VALIDATION macro_f1=" + trained.validation.macro_f1.toFixed(4) +
  " micro_f1=" + trained.validation.micro_f1.toFixed(4) + "\n");
process.stdout.write("TEST macro_f1=" + trained.test.macro_f1.toFixed(4) +
  " micro_f1=" + trained.test.micro_f1.toFixed(4) +
  " exact_match=" + trained.test.exact_match_accuracy.toFixed(4) + "\n");
process.stdout.write("TARGET_PROMPT_SELECTED " + targetSelected.join(",") + "\n");
process.stdout.write("TARGET_PROMPT_SCORES " + JSON.stringify(Object.fromEntries(trained.model.labels.map((label, index) => [label, Number(targetScores[index].toFixed(4))]))) + "\n");
