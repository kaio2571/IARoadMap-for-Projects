import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { buildTrainingCorpus } from "./training-corpus.mjs";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const DATASET_PATH = path.join(ROOT, "training-data.json");
const GENERATED_DATASET_PATH = path.join(ROOT, "training-corpus.generated.json");
const KNOWLEDGE_PATH = path.join(ROOT, "knowledge-base.json");
const MODEL_PATH = path.join(ROOT, "model.json");
const REPORT_PATH = path.join(ROOT, "training-report.json");

const STEPS = 100000;
const REFINEMENT_INTERVAL = 100;
const REFINEMENT_CYCLES = STEPS / REFINEMENT_INTERVAL;
const BATCH_SIZE = 4;
const REFINEMENT_BATCH_SIZE = 8;
const FEATURE_SIZE = 1024;
const HIDDEN_SIZE = 32;
const INITIAL_THRESHOLD = 0.45;
const LEARNING_RATE = 0.0035;
const MIN_LEARNING_RATE = 0.00035;
const WEIGHT_DECAY = 0.0001;
const LABEL_SMOOTHING = 0.04;
const INPUT_DROPOUT_RATE = 0.12;
const REFINEMENT_RATES = [2, 1, 0.5, 0.25, 0.125, 0.0625, 0.03125, 0.015625, 0.0078125, 0.00390625, 0.001953125, 0.0009765625, 0.00048828125, 0.000244140625, 0.0001220703125, 0.00006103515625];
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
    vector[hash & (FEATURE_SIZE - 1)] += (hash & 0x80000000) === 0 ? 1 : -1;
  }
  let norm = 0;
  for (const value of vector) norm += value * value;
  norm = Math.sqrt(norm) || 1;
  for (let i = 0; i < vector.length; i += 1) vector[i] /= norm;
  return vector;
}

function dropoutVector(vector, rng, rate) {
  const output = new Float64Array(vector.length);
  let squaredNorm = 0;
  for (let i = 0; i < vector.length; i += 1) {
    if (vector[i] !== 0 && rng() >= rate) {
      output[i] = vector[i];
      squaredNorm += vector[i] * vector[i];
    }
  }
  const norm = Math.sqrt(squaredNorm) || 1;
  for (let i = 0; i < output.length; i += 1) output[i] /= norm;
  return output;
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
  const isOutOfScope = item.labels.includes("out_of_scope");
  const prefixes = isOutOfScope
    ? ["Por favor, ", "Considere a seguinte solicitação: ", "Preciso de ajuda com isto: "]
    : [
        "No contexto do IA Roadmap, ",
        "Preciso que o agente ",
        "Para esta tarefa, ",
        "Considere o objetivo solicitado: ",
        "Analise esta solicitação: "
      ];
  const suffixes = isOutOfScope
    ? [
        " Explique de forma simples.",
        " Responda de maneira direta.",
        " Considere apenas as informações fornecidas."
      ]
    : [
        " Preserve a proveniência e valide o resultado.",
        " Identifique riscos, limites e critérios de aceitação.",
        " Faça isso sem ultrapassar as permissões disponíveis.",
        " Separe fatos confirmados de hipóteses.",
        " Não presuma recursos que não foram verificados."
      ];
  const replacements = [
    [/implementar/gi, "desenvolver"],
    [/implemente/gi, "construa"],
    [/validar/gi, "verificar"],
    [/verificação/gi, "checagem"],
    [/recuperar/gi, "buscar"],
    [/planejar/gi, "estruturar"],
    [/regras/gi, "normas"],
    [/agente/gi, "especialista"],
    [/integração/gi, "conexão"],
    [/integrar/gi, "conectar"]
  ];
  let prompt = item.prompt;
  const [pattern, replacement] = replacements[variant % replacements.length];
  prompt = prompt.replace(pattern, replacement);
  if (variant % 2 === 0) prompt = prefixes[variant % prefixes.length] + prompt;
  else prompt = prompt + suffixes[variant % suffixes.length];
  return { id: item.id + ":aug" + variant, prompt, labels: item.labels };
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

function forward(input, model) {
  const hidden = new Float64Array(model.hidden_size);
  for (let h = 0; h < model.hidden_size; h += 1) {
    let sum = model.b1[h];
    const offset = h * model.feature_size;
    for (let i = 0; i < model.feature_size; i += 1) {
      sum += input[i] * model.w1[offset + i];
    }
    hidden[h] = Math.tanh(sum);
  }

  const output = new Float64Array(model.labels.length);
  for (let o = 0; o < model.labels.length; o += 1) {
    let sum = model.b2[o];
    const offset = o * model.hidden_size;
    for (let h = 0; h < model.hidden_size; h += 1) {
      sum += hidden[h] * model.w2[offset + h];
    }
    output[o] = sigmoid(sum);
  }
  return { hidden, output };
}

function smoothedTarget(sample, label) {
  return sample.labels.includes(label) ? 1 - LABEL_SMOOTHING : LABEL_SMOOTHING;
}

function learningRateAt(step) {
  const progress = (step - 1) / Math.max(1, STEPS - 1);
  return MIN_LEARNING_RATE + 0.5 * (LEARNING_RATE - MIN_LEARNING_RATE) *
    (1 + Math.cos(Math.PI * progress));
}

function crossEntropy(probability, expected) {
  const safe = Math.min(1 - 1e-9, Math.max(1e-9, probability));
  return -(expected * Math.log(safe) + (1 - expected) * Math.log(1 - safe));
}

function batchLoss(batch, model, outputIndex = null) {
  let loss = 0;
  let terms = 0;
  for (const sample of batch) {
    const { output } = forward(sample.vector, model);
    const indices = outputIndex === null ? model.labels.map((_, index) => index) : [outputIndex];
    for (const index of indices) {
      loss += crossEntropy(output[index], smoothedTarget(sample, model.labels[index]));
      terms += 1;
    }
  }
  return loss / Math.max(1, terms);
}

function computeGradients(batch, model, outputIndex = null) {
  const gW1 = new Float64Array(model.w1.length);
  const gB1 = new Float64Array(model.b1.length);
  const gW2 = new Float64Array(model.w2.length);
  const gB2 = new Float64Array(model.b2.length);
  const indices = outputIndex === null ? model.labels.map((_, index) => index) : [outputIndex];
  let loss = 0;
  const denominator = batch.length * indices.length;

  for (const sample of batch) {
    const { hidden, output } = forward(sample.vector, model);
    const dOutput = new Float64Array(model.labels.length);

    for (const o of indices) {
      const expected = smoothedTarget(sample, model.labels[o]);
      loss += crossEntropy(output[o], expected) / denominator;
      dOutput[o] = (output[o] - expected) / denominator;
      gB2[o] += dOutput[o];
      const offset = o * model.hidden_size;
      for (let h = 0; h < model.hidden_size; h += 1) {
        gW2[offset + h] += dOutput[o] * hidden[h];
      }
    }

    if (outputIndex === null) {
      for (let h = 0; h < model.hidden_size; h += 1) {
        let sum = 0;
        for (const o of indices) sum += dOutput[o] * model.w2[o * model.hidden_size + h];
        const dHidden = sum * (1 - hidden[h] * hidden[h]);
        gB1[h] += dHidden;
        const offset = h * model.feature_size;
        for (let i = 0; i < model.feature_size; i += 1) {
          gW1[offset + i] += dHidden * sample.vector[i];
        }
      }
    }
  }

  return { loss, gW1, gB1, gW2, gB2 };
}

function evaluate(cases, model) {
  const labelIds = model.labels;
  const oodIndex = labelIds.indexOf("out_of_scope");
  const policyIds = labelIds.filter((id) => id !== "out_of_scope");
  let tp = 0, fp = 0, fn = 0, exact = 0;
  const perLabel = {};
  for (const id of labelIds) perLabel[id] = { tp: 0, fp: 0, fn: 0 };
  const predictions = [];

  for (const item of cases) {
    const { output } = forward(item.vector, model);
    const scores = Object.fromEntries(labelIds.map((id, index) => [id, output[index]]));
    const maximumPolicyScore = Math.max(...policyIds.map((id) => scores[id]));
    const isOod = oodIndex >= 0 &&
      scores.out_of_scope >= model.threshold &&
      scores.out_of_scope >= maximumPolicyScore;
    const predicted = new Set(isOod
      ? ["out_of_scope"]
      : policyIds.filter((id) => scores[id] >= model.threshold));
    const expected = new Set(item.labels);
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
      raw_scores: Object.fromEntries(labelIds.map((id, index) => [id, Number(output[index].toFixed(4))])),
      exact_match: exactMatch
    });
  }

  const precision = tp + fp ? tp / (tp + fp) : 0;
  const recall = tp + fn ? tp / (tp + fn) : 0;
  const f1 = precision + recall ? 2 * precision * recall / (precision + recall) : 0;
  const macroF1 = labelIds.reduce((sum, id) => {
    const value = perLabel[id];
    const p = value.tp + value.fp ? value.tp / (value.tp + value.fp) : 0;
    const r = value.tp + value.fn ? value.tp / (value.tp + value.fn) : 0;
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
  for (let candidate = 0.1; candidate <= 0.901; candidate += 0.025) {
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

function rotatingSample(items, count, offset) {
  if (!items.length) throw new Error("Amostra de refinamento vazia.");
  const result = [];
  for (let i = 0; i < count; i += 1) {
    result.push(items[(offset + i) % items.length]);
  }
  return result;
}

function hardestSamples(candidates, count, model, outputIndex = null) {
  return candidates
    .map((sample) => ({ sample, loss: batchLoss([sample], model, outputIndex) }))
    .sort((a, b) => b.loss - a.loss || a.sample.id.localeCompare(b.sample.id))
    .slice(0, count)
    .map((item) => item.sample);
}

function buildRefinementBatch(component, augmented, cycle, model) {
  if (component.outputIndex === null) {
    const candidates = rotatingSample(
      augmented,
      Math.min(32, augmented.length),
      (cycle * 17) % augmented.length
    );
    return hardestSamples(candidates, REFINEMENT_BATCH_SIZE, model, null);
  }

  const targetLabel = component.label;
  const positive = augmented.filter((sample) => sample.labels.includes(targetLabel));
  const negative = augmented.filter((sample) => !sample.labels.includes(targetLabel));
  if (!positive.length || !negative.length) {
    throw new Error("Não há exemplos positivos e negativos suficientes para " + component.name);
  }
  const half = REFINEMENT_BATCH_SIZE / 2;
  const positivePool = rotatingSample(positive, Math.min(32, positive.length), (cycle * 7) % positive.length);
  const negativePool = rotatingSample(negative, Math.min(32, negative.length), (cycle * 11) % negative.length);
  return [
    ...hardestSamples(positivePool, half, model, component.outputIndex),
    ...hardestSamples(negativePool, half, model, component.outputIndex)
  ];
}

function tryRefinement(batch, model, component, gradients) {
  const outputIndex = component.outputIndex;
  const before = batchLoss(batch, model, outputIndex);
  const targets = [];

  if (outputIndex === null) {
    targets.push({ params: model.w1, grads: gradients.gW1, start: 0, end: model.w1.length });
    targets.push({ params: model.b1, grads: gradients.gB1, start: 0, end: model.b1.length });
  } else {
    const start = outputIndex * model.hidden_size;
    targets.push({ params: model.w2, grads: gradients.gW2, start, end: start + model.hidden_size });
    targets.push({ params: model.b2, grads: gradients.gB2, start: outputIndex, end: outputIndex + 1 });
  }

  const backups = targets.map((target) =>
    Array.from(target.params.slice(target.start, target.end))
  );
  let accepted = false;
  let after = before;
  let usedScale = 0;

  for (const scale of REFINEMENT_RATES) {
    for (let groupIndex = 0; groupIndex < targets.length; groupIndex += 1) {
      const target = targets[groupIndex];
      const backup = backups[groupIndex];
      for (let i = target.start; i < target.end; i += 1) {
        target.params[i] = backup[i - target.start] - scale * target.grads[i];
      }
    }

    after = batchLoss(batch, model, outputIndex);
    if (Number.isFinite(after) && after < before - 1e-12) {
      accepted = true;
      usedScale = scale;
      break;
    }

    for (let groupIndex = 0; groupIndex < targets.length; groupIndex += 1) {
      const target = targets[groupIndex];
      const backup = backups[groupIndex];
      for (let i = target.start; i < target.end; i += 1) {
        target.params[i] = backup[i - target.start];
      }
    }
  }

  return {
    accepted,
    lossBefore: before,
    lossAfter: accepted ? after : before,
    improvement: accepted ? before - after : 0,
    improvementPercent: accepted && before > 0 ? ((before - after) / before) * 100 : 0,
    stepScale: usedScale
  };
}

function cloneTrainableWeights(model) {
  return {
    w1: [...model.w1],
    b1: [...model.b1],
    w2: [...model.w2],
    b2: [...model.b2]
  };
}

function restoreTrainableWeights(model, snapshot) {
  for (const key of ["w1", "b1", "w2", "b2"]) {
    model[key] = [...snapshot[key]];
  }
}

function train(dataset, knowledgeBase) {
  const labelIds = dataset.labels;
  if (labelIds.length !== 9 ||
      labelIds[8] !== "out_of_scope" ||
      JSON.stringify(knowledgeBase.output_labels) !== JSON.stringify(labelIds) ||
      labelIds.slice(0, 8).some((label) => !knowledgeBase.cards.some((card) => card.label === label))) {
    throw new Error("Dataset e base de regras precisam conter oito facetas Roadmap e o rótulo out_of_scope na mesma ordem.");
  }
  if (dataset.source_commit !== SOURCE_COMMIT ||
      knowledgeBase.source_commit !== SOURCE_COMMIT ||
      knowledgeBase.agent_id !== "iaroadmap.policy-specialist" ||
      knowledgeBase.policy_router_model_id !== "iaroadmap-policy-router") {
    throw new Error("Dataset, base de regras ou identidade do agente apontam para snapshots incompatíveis.");
  }
  if (dataset.cases.some((item) => !["train", "validation", "test"].includes(item.split))) {
    throw new Error("Split inválido no dataset.");
  }
  for (const item of dataset.cases) {
    if (!item.prompt || !Array.isArray(item.labels) ||
        item.labels.some((id) => !labelIds.includes(id))) {
      throw new Error("Caso de treinamento inválido: " + item.id);
    }
  }

  const trainCases = dataset.cases.filter((item) => item.split === "train");
  const validationCases = dataset.cases.filter((item) => item.split === "validation");
  const testCases = dataset.cases.filter((item) => item.split === "test");
  if (!trainCases.length || !validationCases.length || !testCases.length) {
    throw new Error("Dataset precisa conter train, validation e test separados.");
  }

  const augmented = trainCases.flatMap((item) => [
    { ...item, vector: features(item.prompt) },
    ...[1, 2, 3].map((variant) => {
      const changed = augmentCase(item, variant);
      return { ...changed, split: "train", vector: features(changed.prompt) };
    })
  ]);
  const preparedValidation = validationCases.map((item) => ({ ...item, vector: features(item.prompt) }));
  const preparedTest = testCases.map((item) => ({ ...item, vector: features(item.prompt) }));

  const rng = makeRng(0x1A202612);
  const dropoutRng = makeRng(0x1D09A712);
  const model = {
    agent_id: knowledgeBase.agent_id,
    model_id: knowledgeBase.policy_router_model_id,
    model_version: "2.4.0",
    source_commit: SOURCE_COMMIT,
    dataset_version: dataset.dataset_version,
    feature_size: FEATURE_SIZE,
    hidden_size: HIDDEN_SIZE,
    labels: labelIds,
    threshold: INITIAL_THRESHOLD,
    training_steps: STEPS,
    refinement_interval: REFINEMENT_INTERVAL,
    refinement_cycles: REFINEMENT_CYCLES,
    optimizer: "Adam",
    learning_rate: LEARNING_RATE,
    batch_size: BATCH_SIZE,
    label_smoothing: LABEL_SMOOTHING,
    input_dropout_rate: INPUT_DROPOUT_RATE,
    weight_decay: WEIGHT_DECAY,
    minimum_learning_rate: MIN_LEARNING_RATE,
    learning_rate_schedule: "cosine_decay",
    refinement_method: "hardest_example_component_refinement_with_backtracking",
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

  const components = [
    { name: "shared_representation", label: null, outputIndex: null },
    ...labelIds.map((label, outputIndex) => ({ name: "policy_head:" + label, label, outputIndex }))
  ];
  let lastLoss = 0;
  let order = [];
  let acceptedRefinements = 0;
  const cycleHistory = [];
  const stepsPerEpoch = Math.ceil(augmented.length / BATCH_SIZE);
  const validationCheckpointInterval = 5000;
  let bestValidationMacroF1 = evaluate(preparedValidation, model).macro_f1;
  let selectedOptimizerStep = 0;
  let bestWeights = cloneTrainableWeights(model);
  const validationCheckpoints = [];

  for (let step = 1; step <= STEPS; step += 1) {
    if ((step - 1) % stepsPerEpoch === 0) order = shuffle(augmented, rng);
    const batchStart = ((step - 1) * BATCH_SIZE) % order.length;
    const batch = [];
    for (let j = 0; j < BATCH_SIZE; j += 1) {
      const sample = order[(batchStart + j) % order.length];
      batch.push({
        ...sample,
        vector: dropoutVector(sample.vector, dropoutRng, INPUT_DROPOUT_RATE)
      });
    }

    const gradients = computeGradients(batch, model);
    lastLoss = gradients.loss;

    for (const group of parameterGroups) {
      const params = model[group.key];
      const values = gradients[group.key === "w1" ? "gW1" :
        group.key === "b1" ? "gB1" :
        group.key === "w2" ? "gW2" : "gB2"];
      for (let i = 0; i < params.length; i += 1) {
        const grad = values[i];
        group.m[i] = 0.9 * group.m[i] + 0.1 * grad;
        group.v[i] = 0.999 * group.v[i] + 0.001 * grad * grad;
        const mHat = group.m[i] / (1 - Math.pow(0.9, step));
        const vHat = group.v[i] / (1 - Math.pow(0.999, step));
        const currentLearningRate = learningRateAt(step);
        params[i] -= currentLearningRate *
          (mHat / (Math.sqrt(vHat) + 1e-8) + WEIGHT_DECAY * params[i]);
      }
    }

    if (step % REFINEMENT_INTERVAL === 0) {
      const cycle = step / REFINEMENT_INTERVAL;
      const component = components[(cycle - 1) % components.length];
      const focusBatch = buildRefinementBatch(component, augmented, cycle, model);
      const focusedGradients = computeGradients(focusBatch, model, component.outputIndex);
      const result = tryRefinement(focusBatch, model, component, focusedGradients);
      if (result.accepted) acceptedRefinements += 1;
      cycleHistory.push({
        cycle,
        optimizer_step: step,
        component: component.name,
        label: component.label,
        sample_count: focusBatch.length,
        sample_ids: focusBatch.map((sample) => sample.id),
        loss_before: Number(result.lossBefore.toFixed(8)),
        loss_after: Number(result.lossAfter.toFixed(8)),
        improvement: Number(result.improvement.toFixed(8)),
        improvement_percent: Number(result.improvementPercent.toFixed(4)),
        accepted: result.accepted,
        step_scale: result.stepScale
      });

      process.stdout.write(
        "REFINEMENT_CYCLE " + String(cycle).padStart(4, "0") + "/" + REFINEMENT_CYCLES +
        " component=" + component.name +
        " accepted=" + result.accepted +
        " loss=" + result.lossBefore.toFixed(6) + "->" + result.lossAfter.toFixed(6) +
        " gain_pct=" + result.improvementPercent.toFixed(3) + "\n"
      );
    }

    if (step % validationCheckpointInterval === 0) {
      const checkpointValidation = evaluate(preparedValidation, model);
      validationCheckpoints.push({
        optimizer_step: step,
        macro_f1: checkpointValidation.macro_f1,
        micro_f1: checkpointValidation.micro_f1,
        exact_match_accuracy: checkpointValidation.exact_match_accuracy
      });
      if (checkpointValidation.macro_f1 > bestValidationMacroF1 + 1e-8) {
        bestValidationMacroF1 = checkpointValidation.macro_f1;
        selectedOptimizerStep = step;
        bestWeights = cloneTrainableWeights(model);
      }
      process.stdout.write(
        "VALIDATION_CHECKPOINT step=" + step +
        " macro_f1=" + checkpointValidation.macro_f1.toFixed(4) +
        " selected_step=" + selectedOptimizerStep +
        " selected_macro_f1=" + bestValidationMacroF1.toFixed(4) + "\n"
      );
    }

    if (step % 10000 === 0) {
      process.stdout.write(
        "TRAIN_PROGRESS " + step + "/" + STEPS +
        " last_batch_loss=" + lastLoss.toFixed(6) +
        " refinements=" + acceptedRefinements + "/" + cycleHistory.length + "\n"
      );
    }
  }

  const refinementAcceptanceRate = acceptedRefinements / REFINEMENT_CYCLES;
  if (refinementAcceptanceRate < 0.8) {
    throw new Error("Taxa de refinamento aceito abaixo de 80%: " + (refinementAcceptanceRate * 100).toFixed(1) + "%.");
  }
  restoreTrainableWeights(model, bestWeights);
  model.selected_optimizer_step = selectedOptimizerStep;
  model.best_validation_macro_f1 = bestValidationMacroF1;
  process.stdout.write(
    "SELECTED_CHECKPOINT optimizer_step=" + selectedOptimizerStep +
    " validation_macro_f1=" + bestValidationMacroF1.toFixed(4) + "\n"
  );
  if (selectedOptimizerStep === 0) {
    throw new Error("Nenhum checkpoint após treinamento superou a inicialização na validação.");
  }
  const thresholdSelection = chooseThreshold(preparedValidation, model);
  const training = evaluate(augmented, model);
  const validation = evaluate(preparedValidation, model);
  const test = evaluate(preparedTest, model);
  model.training_metrics = {
    training_macro_f1: training.macro_f1,
    training_micro_f1: training.micro_f1,
    validation_macro_f1: validation.macro_f1,
    validation_micro_f1: validation.micro_f1,
    test_macro_f1: test.macro_f1,
    test_micro_f1: test.micro_f1,
    test_exact_match_accuracy: test.exact_match_accuracy,
    selected_threshold: model.threshold,
    refinement_acceptance_rate: refinementAcceptanceRate,
    label_smoothing: LABEL_SMOOTHING,
    weight_decay: WEIGHT_DECAY
  };

  return {
    model,
    train_count: trainCases.length,
    augmented_count: augmented.length,
    validation_count: validationCases.length,
    test_count: testCases.length,
    last_loss: lastLoss,
    training,
    validation,
    test,
    thresholdSelection,
    cycleHistory,
    acceptedRefinements,
    selectedOptimizerStep,
    bestValidationMacroF1,
    validationCheckpoints
  };
}

const [baseDatasetText, knowledgeText] = await Promise.all([
  readFile(DATASET_PATH, "utf8"),
  readFile(KNOWLEDGE_PATH, "utf8")
]);
const baseDataset = JSON.parse(baseDatasetText);
const dataset = buildTrainingCorpus(baseDataset);
const datasetText = JSON.stringify(dataset, null, 2) + "\n";
await writeFile(GENERATED_DATASET_PATH, datasetText, "utf8");
process.stdout.write(
  "CORPUS generated=" + dataset.generated_case_count +
  " semantic_seeds=" + dataset.generated_seed_count +
  " train=" + dataset.generated_split_counts.train +
  " validation=" + dataset.generated_split_counts.validation +
  " test=" + dataset.generated_split_counts.test + "\n"
);
const knowledgeBase = JSON.parse(knowledgeText);
const trained = train(dataset, knowledgeBase);

const modelText = JSON.stringify(trained.model);
const datasetHash = createHash("sha256").update(datasetText).digest("hex");
const knowledgeBaseHash = createHash("sha256").update(knowledgeText).digest("hex");
const modelHash = createHash("sha256").update(modelText).digest("hex");
const report = {
  report_version: "2.4.0",
  agent_id: trained.model.agent_id,
  model_id: trained.model.model_id,
  model_version: trained.model.model_version,
  selected_optimizer_step: trained.model.selected_optimizer_step,
  best_validation_macro_f1: trained.model.best_validation_macro_f1,
  validation_checkpoints: trained.validationCheckpoints,
  source_commit: trained.model.source_commit,
  dataset_version: trained.model.dataset_version,
  dataset_sha256: datasetHash,
  base_dataset_sha256: createHash("sha256").update(baseDatasetText).digest("hex"),
  knowledge_base_sha256: knowledgeBaseHash,
  model_sha256: modelHash,
  optimizer: trained.model.optimizer,
  model_label_smoothing: trained.model.label_smoothing,
  input_dropout_rate: trained.model.input_dropout_rate,
  model_weight_decay: trained.model.weight_decay,
  optimizer_steps: STEPS,
  refinement_interval: REFINEMENT_INTERVAL,
  refinement_cycles: REFINEMENT_CYCLES,
  refinement_events_accepted: trained.acceptedRefinements,
  refinement_acceptance_rate: trained.acceptedRefinements / REFINEMENT_CYCLES,
  refinement_method: trained.model.refinement_method,
  label_smoothing: LABEL_SMOOTHING,
  weight_decay: WEIGHT_DECAY,
  learning_rate_schedule: "cosine_decay",
  refinement_components: [
    "shared_representation",
    ...trained.model.labels.map((label) => "policy_head:" + label)
  ],
  cycle_history: trained.cycleHistory,
  train_cases: trained.train_count,
  augmented_train_cases: trained.augmented_count,
  validation_cases: trained.validation_count,
  test_cases: trained.test_count,
  generated_case_count: dataset.generated_case_count,
  generated_seed_count: dataset.generated_seed_count,
  generated_split_counts: dataset.generated_split_counts,
  generated_seed_split_counts: dataset.generated_seed_split_counts,
  final_training_batch_loss: trained.last_loss,
  training: trained.training,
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
    "O corpus contém 1.000 variações determinísticas de 250 solicitações-base curadas (180 monofaceta e 70 multidomínio), com quatro enunciados por grupo; todos os enunciados de um grupo permanecem no mesmo split. Os dados são sintéticos e não representam tráfego real.",
    "São executadas 100.000 atualizações Adam e 1.000 refinamentos; os pesos entregues são selecionados entre checkpoints de 5.000 passos pelo macro-F1 de validação, sem consultar o split de teste.",
    "As saídas sigmoid são scores brutos, não probabilidades calibradas.",
    "Os refinamentos por ciclo são atualizações supervisionadas de subcomponentes, com backtracking no mesmo minibatch; não são reescritas autônomas do código-fonte.",
    "O treinamento aplica input dropout determinístico de 12% e renormalização das características para reduzir dependência excessiva de palavras específicas.",
    "O modelo roteia famílias de políticas; não gera texto livre nem substitui um LLM.",
    "As regras incluídas são resumos de documentos pinados, não um manifesto de políticas aprovado por trust store."
  ]
};

await writeFile(MODEL_PATH, modelText + "\n", "utf8");
await writeFile(REPORT_PATH, JSON.stringify(report, null, 2) + "\n", "utf8");

const targetCase = preparedTargetCase(dataset, trained.model);
const targetScores = predictOutput(targetCase.prompt, trained.model);
const targetOutOfScope = targetScores.find((item) => item.label === "out_of_scope");
const maximumTargetPolicyScore = Math.max(...targetScores
  .filter((item) => item.label !== "out_of_scope")
  .map((item) => item.score));
const targetIsOutOfScope = targetOutOfScope.score >= trained.model.threshold &&
  targetOutOfScope.score >= maximumTargetPolicyScore;
const targetSelection = targetIsOutOfScope ? [] : targetScores
  .filter((item) => item.label !== "out_of_scope" && item.score >= trained.model.threshold)
  .map((item) => item.label);
const oodCase = dataset.cases.find((item) => item.id === "ood-test-landscape");
const oodScores = predictOutput(oodCase.prompt, trained.model);
const oodScore = oodScores.find((item) => item.label === "out_of_scope");
const maxOodPolicyScore = Math.max(...oodScores.filter((item) => item.label !== "out_of_scope").map((item) => item.score));
const oodAbstained = oodScore.score >= trained.model.threshold && oodScore.score >= maxOodPolicyScore;

process.stdout.write("TRAINING_COMPLETE steps=" + STEPS + " model_sha256=" + modelHash + "\n");
process.stdout.write("REFINEMENT_SUMMARY cycles=" + REFINEMENT_CYCLES +
  " accepted=" + trained.acceptedRefinements + "\n");
process.stdout.write("THRESHOLD selected=" + trained.model.threshold.toFixed(3) +
  " method=" + trained.model.threshold_method + "\n");
process.stdout.write("VALIDATION macro_f1=" + trained.validation.macro_f1.toFixed(4) +
  " micro_f1=" + trained.validation.micro_f1.toFixed(4) + "\n");
process.stdout.write("TRAINING macro_f1=" + trained.training.macro_f1.toFixed(4) +
  " micro_f1=" + trained.training.micro_f1.toFixed(4) + "\n");
process.stdout.write("TEST macro_f1=" + trained.test.macro_f1.toFixed(4) +
  " micro_f1=" + trained.test.micro_f1.toFixed(4) +
  " exact_match=" + trained.test.exact_match_accuracy.toFixed(4) + "\n");
for (const [label, counts] of Object.entries(trained.test.per_label)) {
  const precision = counts.tp + counts.fp ? counts.tp / (counts.tp + counts.fp) : 0;
  const recall = counts.tp + counts.fn ? counts.tp / (counts.tp + counts.fn) : 0;
  const f1 = precision + recall ? 2 * precision * recall / (precision + recall) : 0;
  process.stdout.write("TEST_LABEL " + label + " f1=" + f1.toFixed(4) +
    " tp=" + counts.tp + " fp=" + counts.fp + " fn=" + counts.fn + "\n");
}
process.stdout.write("TARGET_PROMPT_SELECTED " + targetSelection.join(",") + "\n");
process.stdout.write("TARGET_PROMPT_SCORES " + JSON.stringify(Object.fromEntries(targetScores.map((item) => [item.label, Number(item.score.toFixed(4))]))) + "\n");
process.stdout.write("TARGET_PROMPT_OOD_SCORE " + targetOutOfScope.score.toFixed(4) + "\n");
process.stdout.write("OOD_LANDSCAPE_ABSTAINED " + oodAbstained + "\n");

function predictOutput(text, model) {
  const { output } = forward(features(text), model);
  return model.labels.map((label, index) => ({ label, score: output[index] }));
}

function preparedTargetCase(data, model) {
  const item = data.cases.find((sample) => sample.id === "test-agent-task-exact");
  if (!item) throw new Error("Solicitação-alvo ausente do split de teste.");
  return item;
}
