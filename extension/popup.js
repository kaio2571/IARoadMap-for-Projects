import { getEntryContent, loadSnapshot } from "./lib/catalog.js";
import { loadMainContext, MAIN_INGESTION_SESSION_KEY } from "./lib/main-context.js";
import { composeSelectedContext } from "./lib/automation.js";
import {
  loadRoadmapAgent,
  extractTaskText,
  scoreRoadmapTask,
  retrieveRoadmapRules
} from "./agent/agent-runtime.js";
import { assembleRoadmapAgentContext } from "./agent/prompt-assembler.js";
import { searchEntries } from "./lib/search.js";
import { isSupportedChatGptUrl } from "./lib/platform.js";

const SETTINGS_KEY = "iaroadmap.settings.v1";
const DEFAULT_SETTINGS = {
  query: "",
  category: "",
  type: "",
  includeDrafts: false,
  selectedIds: [],
  maxChars: 120000
};

const state = {
  snapshot: null,
  selectedIds: [],
  package: null,
  requestToken: 0,
  agentBundle: null,
  building: false,
  targetSupported: false,
  targetTitle: "Verificando aba ativa…",
  ingestionSession: null
};

const $ = (id) => document.getElementById(id);

function setConnection(title, detail, tone) {
  $("connection-title").textContent = title;
  $("connection-detail").textContent = detail || "";
  $("connection-dot").className = "status-dot" + (tone ? " " + tone : "");
}

function setActionStatus(message, tone) {
  const node = $("action-status");
  node.textContent = message || "";
  node.className = "action-status" + (tone ? " " + tone : "");
}

function setAgentStatus(message, tone) {
  const node = $("agent-status");
  node.textContent = message || "";
  node.className = "agent-status" + (tone ? " " + tone : "");
}

function setAutoInjectionStatus(message, tone) {
  const node = $("auto-injection-status");
  node.textContent = message || "";
  node.className = "auto-injection-status" + (tone ? " " + tone : "");
}

function renderIngestionSession() {
  const session = state.ingestionSession;
  const progress = $("repo-ingestion-progress");
  const confirmWrap = $("confirm-batch-wrap");
  const confirmText = $("confirm-batch-text");
  const resetButton = $("reset-ingestion-button");
  if (!session) {
    progress.textContent = "";
    confirmWrap.hidden = true;
    resetButton.hidden = true;
    $("confirm-batch-sent").checked = false;
    return;
  }
  confirmWrap.hidden = false;
  resetButton.hidden = false;
  if (session.lastBatchIsFinal) {
    confirmText.textContent = "Confirmo que enviei o lote final, aguardei a resposta terminar e o composer está vazio.";
  } else if (session.status === "READY_TO_INJECT") {
    confirmText.textContent = "O envio anterior já foi confirmado. O próximo lote pode ser repetido.";
  } else {
    confirmText.textContent = "Confirmo que enviei o lote anterior, aguardei a resposta terminar e o composer está vazio.";
  }
  if (session.status === "DELIVERY_PENDING" || session.status === "DELIVERY_UNCERTAIN") {
    progress.textContent = "Entrega não confirmada · lote " +
      ((session.pendingBatchIndex ?? session.lastInjectedBatchIndex ?? 0) + 1) +
      "/" + session.batchCount + ". Verifique o composer antes de reiniciar ou cancelar.";
  } else if (session.lastBatchIsFinal) {
    progress.textContent = "Último lote " + (session.lastInjectedBatchIndex + 1) +
      "/" + session.batchCount + " inserido e verificado · aguardando seu envio manual para concluir.";
  } else if (session.status === "READY_TO_INJECT") {
    progress.textContent = "Snapshot " + session.revision.slice(0, 12) + " · próximo lote " +
      (session.nextBatchIndex + 1) + "/" + session.batchCount + " · envio anterior confirmado.";
  } else {
    progress.textContent = "Snapshot " + session.revision.slice(0, 12) + " · lote " +
      (session.lastInjectedBatchIndex + 1) + "/" + session.batchCount +
      " inserido e verificado · aguardando envio manual para liberar o próximo.";
  }
}

function renderAutoRules(matches) {
  const root = $("auto-injection-rules");
  root.replaceChildren();
  for (const match of matches || []) {
    const item = document.createElement("li");
    item.textContent = match.card.title + " · score bruto " + match.score.toFixed(2) +
      " · " + match.card.authority_status;
    root.append(item);
  }
}

function getEntries() {
  return state.snapshot && state.snapshot.catalog ? state.snapshot.catalog.entries : [];
}

function selectedEntries() {
  const byId = new Map(getEntries().map((entry) => [entry.id, entry]));
  return state.selectedIds.map((id) => byId.get(id)).filter(Boolean);
}

function hasInvalidSelection(ids = state.selectedIds) {
  if (!Array.isArray(ids) || !ids.length) return false;
  if (!state.snapshot) return true;
  const available = new Set(getEntries().map((entry) => entry.id));
  return ids.some((id) => !available.has(id));
}

function hasDisabledDraftSelection(ids = state.selectedIds, includeDrafts = $("include-drafts").checked) {
  const byId = new Map(getEntries().map((entry) => [entry.id, entry]));
  return (Array.isArray(ids) ? ids : []).some((id) => {
    const entry = byId.get(id);
    return !entry || (entry.status !== "approved" &&
      !(entry.status === "draft" && includeDrafts === true));
  });
}

function updatePrimaryAction() {
  const button = $("auto-inject-button");
  if (state.building) {
    button.disabled = true;
    button.textContent = "Preparando o lote verificável…";
    return;
  }
  if (!state.agentBundle) {
    button.disabled = true;
    button.textContent = "Agente indisponível";
    return;
  }
  if (!state.targetSupported) {
    button.disabled = true;
    button.textContent = "Abra o ChatGPT para continuar";
    return;
  }
  if (state.ingestionSession) {
    const session = state.ingestionSession;
    const completingFinalBatch =
      session.status === "AWAITING_SEND" && session.lastBatchIsFinal;
    if (!state.snapshot && !completingFinalBatch) {
      button.disabled = true;
      button.textContent = "Validando snapshot da sessão…";
      return;
    }
    if (!completingFinalBatch && session.revision !== state.snapshot.revision) {
      button.disabled = true;
      button.textContent = "A main mudou — reinicie a ingestão";
      return;
    }
    if (session.status === "DELIVERY_PENDING" || session.status === "DELIVERY_UNCERTAIN") {
      button.disabled = true;
      button.textContent = "Entrega incerta — confira o composer ou cancele";
      return;
    }
    if (session.status === "AWAITING_SEND" && !$("confirm-batch-sent").checked) {
      button.disabled = true;
      button.textContent = "Confirme o envio manual do lote anterior";
      return;
    }
    button.disabled = false;
    if (session.status === "AWAITING_SEND" && session.lastBatchIsFinal) {
      button.textContent = "Confirmar envio do lote final e concluir";
    } else if (session.status === "READY_TO_INJECT") {
      button.textContent = "Repetir lote " + (session.nextBatchIndex + 1) + "/" + session.batchCount;
    } else {
      button.textContent = "Confirmar envio e injetar lote " +
        (session.nextBatchIndex + 1) + "/" + session.batchCount;
    }
    return;
  }
  if (hasInvalidSelection()) {
    button.disabled = true;
    button.textContent = "Atualize a seleção de conhecimento";
    return;
  }
  if (hasDisabledDraftSelection()) {
    button.disabled = true;
    button.textContent = "Autorize os rascunhos selecionados";
    return;
  }
  button.disabled = false;
  button.textContent = state.package ? "Executar novamente" : "Analisar e injetar repositório";
}

function persistSettings() {
  const settings = {
    query: $("search-input").value,
    category: $("category-filter").value,
    type: $("type-filter").value,
    includeDrafts: $("include-drafts").checked,
    selectedIds: state.selectedIds,
    maxChars: Number($("max-chars").value)
  };
  return browser.storage.local.set({ [SETTINGS_KEY]: settings });
}

function visibleEntries() {
  return searchEntries(getEntries(), $("search-input").value, {
    category: $("category-filter").value,
    type: $("type-filter").value,
    includeDrafts: $("include-drafts").checked
  });
}

function renderCategories() {
  const select = $("category-filter");
  const previous = select.value || select.dataset.savedValue || "";
  const entries = getEntries().filter((entry) =>
    entry.status === "approved" || ($("include-drafts").checked && entry.status === "draft")
  );
  const categories = Array.from(new Set(entries.map((entry) => entry.category)))
    .sort((a, b) => a.localeCompare(b, "pt-BR"));
  select.replaceChildren();

  const all = document.createElement("option");
  all.value = "";
  all.textContent = "Todas";
  select.append(all);

  for (const category of categories) {
    const option = document.createElement("option");
    option.value = category;
    option.textContent = category;
    select.append(option);
  }
  select.value = categories.includes(previous) ? previous : "";
  delete select.dataset.savedValue;
}

function renderResults() {
  const root = $("results");
  root.replaceChildren();
  const entries = visibleEntries();
  const approvedCount = getEntries().filter((entry) => entry.status === "approved").length;
  const draftCount = getEntries().filter((entry) => entry.status === "draft").length;

  $("catalog-count").textContent = getEntries().length + " entradas";
  if (!entries.length) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    if (!approvedCount && draftCount && !$("include-drafts").checked) {
      empty.textContent = "O catálogo contém " + draftCount +
        " rascunhos e nenhuma entrada aprovada. Ative “Incluir rascunhos” para selecionar referências experimentais.";
    } else {
      empty.textContent = "Nenhuma entrada corresponde aos filtros atuais.";
    }
    root.append(empty);
    return;
  }

  for (const entry of entries) {
    const card = document.createElement("article");
    card.className = "entry-card";

    const main = document.createElement("div");
    main.className = "entry-card-main";
    const title = document.createElement("strong");
    title.className = "entry-title";
    title.textContent = entry.title;
    const description = document.createElement("p");
    description.className = "entry-description";
    description.textContent = entry.description;
    const meta = document.createElement("div");
    meta.className = "entry-meta";

    for (const value of [entry.category, entry.type]) {
      const tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = value;
      meta.append(tag);
    }
    if (entry.status === "draft") {
      const draft = document.createElement("span");
      draft.className = "draft-badge";
      draft.textContent = "Rascunho";
      meta.append(draft);
    }
    main.append(title, description, meta);

    const label = document.createElement("label");
    label.className = "entry-select";
    label.title = "Incluir " + entry.title + " como conhecimento complementar";
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = state.selectedIds.includes(entry.id);
    checkbox.setAttribute("aria-label", "Incluir " + entry.title + " como conhecimento complementar");
    checkbox.addEventListener("change", async () => {
      if (checkbox.checked) {
        if (!state.selectedIds.includes(entry.id)) {
          state.selectedIds = [...state.selectedIds, entry.id];
        }
      } else {
        state.selectedIds = state.selectedIds.filter((id) => id !== entry.id);
      }
      state.package = null;
      renderResults();
      renderSelected();
      await persistSettings();
      updatePrimaryAction();
    });
    label.append(checkbox);
    card.append(main, label);
    root.append(card);
  }
}

function renderSelected() {
  const root = $("selected-list");
  root.replaceChildren();
  const byId = new Map(getEntries().map((entry) => [entry.id, entry]));
  const entries = state.selectedIds.map((id) => ({ id, entry: byId.get(id) }));
  $("selected-count").textContent = entries.length + " selecionados";

  if (!entries.length) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "Nenhum complemento manual. O agente fará a seleção automática das regras.";
    root.append(empty);
  } else {
    for (const item of entries) {
      const row = document.createElement("div");
      row.className = "selected-item";
      const title = document.createElement("span");
      title.className = "selected-title";
      title.textContent = item.entry ? item.entry.title : item.id + " (ausente na revisão atual)";
      const stateLabel = document.createElement("span");
      stateLabel.className = "tag";
      stateLabel.textContent = item.entry ? item.entry.status : "indisponível";
      row.append(title, stateLabel);
      root.append(row);
    }
  }
  updatePrimaryAction();
}

async function renderTarget() {
  try {
    const tabs = await browser.tabs.query({ active: true, currentWindow: true });
    const tab = tabs && tabs[0];
    state.targetSupported = Boolean(tab && isSupportedChatGptUrl(tab.url));
    state.targetTitle = state.targetSupported
      ? "ChatGPT detectado na aba ativa."
      : "Abra uma conversa em chatgpt.com ou chat.openai.com.";
  } catch {
    state.targetSupported = false;
    state.targetTitle = "Não foi possível identificar a aba ativa.";
  }
  if (!state.targetSupported) {
    setAutoInjectionStatus(state.targetTitle + " A solicitação não será lida nem modificada.", "warning");
  }
  updatePrimaryAction();
}

async function refreshCatalog(force = false) {
  setConnection("Verificando main…", "Conferindo o HEAD e o catálogo na revisão atual do repositório.", "");
  try {
    const result = await loadSnapshot(browser, { force });
    state.snapshot = result.snapshot;
    const checkedAt = state.snapshot.lastAttemptAt || state.snapshot.fetchedAt;
    const checked = checkedAt ? new Date(checkedAt).toLocaleTimeString("pt-BR") : "horário desconhecido";
    $("revision-detail").textContent = "main " + state.snapshot.revision.slice(0, 12) +
      " · Catálogo " + state.snapshot.catalog.catalog_version + " · verificada " + checked;
    if (result.warning) {
      setConnection("Main não confirmada", result.warning, "error");
    } else if (result.source === "remote") {
      setConnection("Main atualizada", "Novo snapshot validado e armazenado localmente.", "success");
    } else {
      setConnection("Main verificada", "HEAD conferido; snapshot " + state.snapshot.revision.slice(0, 12) + ".", "success");
    }
    renderCategories();
    renderResults();
    renderSelected();
    return result;
  } catch (error) {
    state.snapshot = null;
    $("revision-detail").textContent = "";
    setConnection(
      "Main indisponível",
      error instanceof Error ? error.message : "Falha desconhecida.",
      "error"
    );
    renderResults();
    renderSelected();
    return null;
  } finally {
    updatePrimaryAction();
  }
}

async function loadAgentBundle() {
  setAgentStatus("Carregando e verificando o agente local…");
  try {
    state.agentBundle = await loadRoadmapAgent(browser);
    const { model, knowledgeBase, report } = state.agentBundle;
    $("agent-training-badge").textContent =
      model.training_steps.toLocaleString("pt-BR") + " passos · " +
      model.refinement_cycles.toLocaleString("pt-BR") + " ciclos";
    setAgentStatus(
      "Modelo " + model.model_version + " validado · " +
      report.refinement_events_accepted.toLocaleString("pt-BR") + "/" +
      report.refinement_cycles.toLocaleString("pt-BR") + " refinamentos aceitos · F1 macro teste " +
      report.test.macro_f1.toFixed(3) + " · snapshot " + knowledgeBase.source_commit.slice(0, 12),
      "success"
    );
    return true;
  } catch (error) {
    state.agentBundle = null;
    $("agent-training-badge").textContent = "Indisponível";
    setAgentStatus(error instanceof Error ? error.message : "Não foi possível carregar o agente.", "error");
    return false;
  } finally {
    updatePrimaryAction();
  }
}

function showPackage(result) {
  state.package = result;
  $("preview").value = result.prompt;
  $("package-count").textContent = result.characterCount.toLocaleString("pt-BR") + " caracteres";
  const manualCount = result.additionalEntryIds ? result.additionalEntryIds.length : 0;
  const omitted = result.omittedRuleIds && result.omittedRuleIds.length
    ? " · " + result.omittedRuleIds.length + " referências opcionais omitidas pelo orçamento"
    : "";
  const coverage = result.mainCoverage || {};
  $("package-meta").textContent =
    "Lote " + ((result.mainBatchIndex || 0) + 1) + "/" + (result.mainBatchCount || 1) +
    " · " + (result.mainMode || "FCI") +
    " · " + (result.mainTrackedFileCount || 0) + " arquivos Git-tracked" +
    " · " + (result.mainEligibleTextFileCount || 0) + " arquivos textuais elegíveis" +
    " · manifesto " + (coverage.manifestPercent ?? 0) + "%" +
    " · chunks textuais " + (coverage.textChunksDelivered || 0) + "/" + (coverage.textChunksTotal || 0) +
    " · binários em Base64 " + (coverage.binaryFiles || 0) +
    " (" + (coverage.binaryOriginalBytesIncluded || 0) + " bytes)" +
    " · chunks Base64 " + (coverage.binaryBase64ChunksDelivered || 0) + "/" +
      (coverage.binaryBase64ChunksTotal || 0) +
    " · indecodificáveis " + (coverage.undecodableFiles || 0) + " codificados" +
    " · " + (coverage.symlinks || 0) + " symlinks" +
    " · " + (coverage.submodules || 0) + " submódulos" +
    " · " + (coverage.redactionOccurrences || 0) + " redações" +
    " · main " + String(result.mainRevision || "").slice(0, 12) +
    " · " + manualCount + " complementos manuais" +
    " · roteador " + result.modelVersion +
    " · SHA-256 " + result.digest.slice(0, 16) + omitted;
}

async function readComposerDraft(tab) {
  const draft = await browser.tabs.sendMessage(tab.id, {
    type: "IA_ROADMAP_READ_COMPOSER_DRAFT"
  });
  if (!draft || draft.ok !== true || typeof draft.text !== "string") {
    throw new Error(draft && draft.reason ? draft.reason : "Não foi possível ler o campo de mensagem.");
  }
  return draft;
}

async function requireEmptyComposer(tab) {
  const draft = await readComposerDraft(tab);
  if (draft.text.trim()) {
    throw new Error("O composer não está vazio. Envie o lote anterior manualmente ou limpe o campo antes de continuar; nada foi sobrescrito.");
  }
}

async function autoAnalyzeAndInject() {
  if (state.building) return false;
  const requestToken = ++state.requestToken;
  const actionSettings = {
    selectedIds: [...state.selectedIds],
    includeDrafts: $("include-drafts").checked,
    maxChars: Number($("max-chars").value)
  };
  const existingSession = state.ingestionSession ? { ...state.ingestionSession } : null;
  const sessionSettings = existingSession ? {
    selectedIds: Array.isArray(existingSession.selectedIds) ? [...existingSession.selectedIds] : [],
    includeDrafts: existingSession.includeDrafts === true,
    maxChars: Number(existingSession.maxChars)
  } : actionSettings;
  const allowedBatchBudgets = [60000, 120000, 240000, 300000, 400000, 600000];
  if (existingSession && !allowedBatchBudgets.includes(sessionSettings.maxChars)) {
    setAutoInjectionStatus("O checkpoint possui orçamento inválido. Cancele e reinicie a ingestão.", "error");
    state.building = false;
    updatePrimaryAction();
    return false;
  }
  const sessionBudget = sessionSettings.maxChars;
  let workingSession = existingSession;
  let deliveryAttempted = false;
  let deliveryVerified = false;
  let expectedDraftForInjection = "";

  state.building = true;
  state.package = null;
  $("preview").value = "";
  $("package-count").textContent = "Em processamento";
  $("package-meta").textContent = "Validando snapshot, manifesto e lote.";
  updatePrimaryAction();
  renderAutoRules([]);
  setActionStatus("");
  setAutoInjectionStatus("Preparando o snapshot integral do repositório…");

  try {
    await renderTarget();
    if (!state.targetSupported) {
      throw new Error("Abra uma conversa em chatgpt.com ou chat.openai.com antes de iniciar.");
    }
    if (!state.agentBundle && !(await loadAgentBundle())) {
      throw new Error("O agente local não pôde ser carregado e validado.");
    }

    const tabs = await browser.tabs.query({ active: true, currentWindow: true });
    const tab = tabs && tabs[0];
    if (!tab || typeof tab.id !== "number" || !isSupportedChatGptUrl(tab.url)) {
      throw new Error("A aba ativa deixou de ser uma plataforma suportada.");
    }

    if (existingSession && existingSession.status === "AWAITING_SEND" &&
        existingSession.lastBatchIsFinal) {
      if (!$("confirm-batch-sent").checked) {
        throw new Error("Confirme explicitamente o envio manual do último lote.");
      }
      setAutoInjectionStatus("Conferindo que o lote final foi enviado e que o composer está vazio…");
      await requireEmptyComposer(tab);
      await browser.storage.local.remove(MAIN_INGESTION_SESSION_KEY);
      state.ingestionSession = null;
      renderIngestionSession();
      setAutoInjectionStatus(
        "Ingestão final concluída. Todos os lotes foram inseridos; o envio do lote final foi confirmado manualmente.",
        "success"
      );
      setActionStatus("Sessão concluída · snapshot " + existingSession.revision.slice(0, 12) + ".", "success");
      return true;
    }

    setAutoInjectionStatus("Conferindo agora o HEAD da main e a revisão do catálogo…");
    const synchronized = await refreshCatalog(!existingSession);
    if (!synchronized || synchronized.warning || !state.snapshot) {
      throw new Error("Não foi possível confirmar a main atual. A inserção foi bloqueada para evitar mistura de snapshots.");
    }
    if (hasInvalidSelection(sessionSettings.selectedIds)) {
      throw new Error("A seleção complementar fixada na sessão contém referências ausentes na revisão atual.");
    }
    if (hasDisabledDraftSelection(sessionSettings.selectedIds, sessionSettings.includeDrafts)) {
      throw new Error("A sessão contém rascunhos sem consentimento fixado. Cancele e reinicie após revisar a seleção.");
    }
    if (existingSession && existingSession.revision !== state.snapshot.revision) {
      throw new Error("A main mudou desde o início da ingestão. Cancele a sessão e reinicie para não misturar revisões.");
    }

    let taskText = "";
    let decision = null;
    let batchIndex = 0;
    if (existingSession) {
      if (existingSession.status === "DELIVERY_PENDING" || existingSession.status === "DELIVERY_UNCERTAIN") {
        throw new Error("A entrega anterior ficou incerta. Verifique visualmente o composer; não repita automaticamente. Cancele a sessão para recomeçar.");
      }
      if (existingSession.status !== "AWAITING_SEND" && existingSession.status !== "READY_TO_INJECT") {
        throw new Error("Estado da sessão de ingestão desconhecido. Cancele e reinicie.");
      }
      if (existingSession.status === "AWAITING_SEND" && !$("confirm-batch-sent").checked) {
        throw new Error("Confirme explicitamente que o lote anterior foi enviado manualmente.");
      }
      setAutoInjectionStatus("Verificando que o composer está vazio antes do próximo lote…");
      await requireEmptyComposer(tab);

      if (existingSession.lastBatchIsFinal) {
        await browser.storage.local.remove(MAIN_INGESTION_SESSION_KEY);
        state.ingestionSession = null;
        renderIngestionSession();
        setAutoInjectionStatus("Ingestão final confirmada. Todos os lotes previstos foram inseridos e o envio final foi confirmado manualmente.", "success");
        setActionStatus("Sessão concluída · snapshot " + existingSession.revision.slice(0, 12) + ".", "success");
        return true;
      }

      taskText = existingSession.taskText;
      batchIndex = existingSession.nextBatchIndex;
      const { model } = state.agentBundle;
      decision = scoreRoadmapTask(taskText, model);
      const currentLabels = decision.selected.map((item) => item.label);
      if (decision.status === "OUT_OF_SCOPE" || !currentLabels.length ||
          JSON.stringify(currentLabels) !== JSON.stringify(existingSession.selectedLabels)) {
        throw new Error("O roteador não reproduziu a mesma seleção de facetas da sessão. Nenhum lote foi misturado.");
      }
      workingSession = {
        ...existingSession,
        status: "READY_TO_INJECT",
        confirmedPreviousSend: true
      };
      state.ingestionSession = workingSession;
      await browser.storage.local.set({ [MAIN_INGESTION_SESSION_KEY]: workingSession });
      renderIngestionSession();
    } else {
      setAutoInjectionStatus("Lendo somente o texto atual do campo de mensagem…");
      const draft = await readComposerDraft(tab);
      if (requestToken !== state.requestToken) return false;
      expectedDraftForInjection = draft.text;
      taskText = extractTaskText(draft.text);
      if (!taskText.trim()) {
        throw new Error("Escreva sua solicitação no campo de mensagem antes de acionar o agente.");
      }

      const { model } = state.agentBundle;
      decision = scoreRoadmapTask(taskText, model);
      if (decision.status === "OUT_OF_SCOPE") {
        $("package-count").textContent = "Não gerado";
        $("package-meta").textContent = "A solicitação foi preservada sem alteração.";
        setAutoInjectionStatus(
          "A solicitação foi classificada fora do escopo do IA Roadmap (score bruto " +
          decision.outOfScopeScore.toFixed(3) + "). Nenhum contexto foi inserido.",
          "warning"
        );
        setActionStatus("Abstenção correta: o composer não foi alterado.", "success");
        return false;
      }
      if (!decision.selected.length) {
        $("package-count").textContent = "Não gerado";
        $("package-meta").textContent = "A solicitação foi preservada sem alteração.";
        setAutoInjectionStatus("Não há facetas com evidência suficiente. O agente se absteve.", "warning");
        setActionStatus("Nenhum contexto foi inserido.", "warning");
        return false;
      }
    }

    const { model, knowledgeBase, report } = state.agentBundle;
    const retrieved = retrieveRoadmapRules(decision, knowledgeBase);
    renderAutoRules(retrieved.cards.map((card) => ({
      card,
      score: card.label
        ? (decision.selected.find((item) => item.label === card.label)?.score || 0)
        : 1
    })));

    setAutoInjectionStatus("Baixando e verificando o archive do commit; criando manifesto de todos os caminhos Git-tracked…");
    const snapshotForIngestion = existingSession
      ? { ...state.snapshot, treeSha: existingSession.treeSha }
      : state.snapshot;
    const mainContext = await loadMainContext(
      browser,
      snapshotForIngestion,
      taskText,
      decision.selected.map((item) => item.label),
      {
        maxChars: sessionBudget,
        batchIndex,
        expectedManifestDigest: existingSession ? existingSession.manifestDigest : undefined,
        expectedBatchCount: existingSession ? existingSession.batchCount : undefined
      }
    );
    if (requestToken !== state.requestToken) return false;
    setAutoInjectionStatus("Revalidando HEAD da main após a extração e antes de inserir o lote…");
    const verifiedHead = await refreshCatalog();
    if (!verifiedHead || verifiedHead.warning || !state.snapshot ||
        state.snapshot.revision !== mainContext.revision) {
      throw new Error("A main mudou durante a preparação do lote. A inserção foi bloqueada; reinicie a sessão para usar um único snapshot.");
    }
    if (existingSession && (mainContext.manifestDigest !== existingSession.manifestDigest ||
        mainContext.treeSha !== existingSession.treeSha ||
        mainContext.batchCount !== existingSession.batchCount)) {
      throw new Error("O manifesto, tree SHA ou número de lotes mudou. A ingestão foi interrompida.");
    }

    let additionalKnowledge = null;
    if (mainContext.isFinal && sessionSettings.selectedIds.length) {
      const supplemental = await composeSelectedContext(state.snapshot, {
        selectedIds: sessionSettings.selectedIds,
        includeDrafts: sessionSettings.includeDrafts,
        maxChars: sessionBudget
      }, { api: browser, getEntryContent });
      additionalKnowledge = {
        prompt: supplemental.prompt,
        digest: supplemental.digest,
        revision: supplemental.revision,
        catalogVersion: state.snapshot.catalog.catalog_version,
        entryIds: supplemental.entryIds
      };
    }

    if (requestToken !== state.requestToken) return false;
    const result = await assembleRoadmapAgentContext(taskText, decision, knowledgeBase, {
      maxChars: sessionBudget,
      additionalKnowledge,
      mainContext
    });
    if (requestToken !== state.requestToken) return false;
    showPackage(result);

    if (!workingSession) {
      workingSession = {
        schemaVersion: 1,
        status: "DELIVERY_PENDING",
        revision: mainContext.revision,
        treeSha: mainContext.treeSha,
        manifestDigest: mainContext.manifestDigest,
        batchCount: mainContext.batchCount,
        nextBatchIndex: 0,
        lastInjectedBatchIndex: null,
        lastBatchIsFinal: false,
        pendingBatchIndex: mainContext.batchIndex,
        taskText,
        selectedLabels: decision.selected.map((item) => item.label),
        maxChars: sessionBudget,
        selectedIds: [...sessionSettings.selectedIds],
        includeDrafts: sessionSettings.includeDrafts,
        createdAt: Date.now()
      };
    } else {
      workingSession = {
        ...workingSession,
        status: "DELIVERY_PENDING",
        pendingBatchIndex: mainContext.batchIndex
      };
    }
    await browser.storage.local.set({ [MAIN_INGESTION_SESSION_KEY]: workingSession });
    state.ingestionSession = workingSession;
    renderIngestionSession();

    setAutoInjectionStatus("Inserindo lote " + (mainContext.batchIndex + 1) + "/" + mainContext.batchCount +
      " no composer. A extensão não enviará a mensagem.");
    deliveryAttempted = true;
    const injection = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_REPLACE_COMPOSER_DRAFT",
      expectedDraft: expectedDraftForInjection,
      text: result.prompt,
      digest: result.digest
    });
    if (!injection || injection.ok !== true || injection.verified !== true) {
      const reason = injection && injection.reason
        ? injection.reason
        : "A inserção não pôde ser verificada.";
      const restored = injection && (injection.restored === true || injection.mutationStarted === false);
      if (restored && existingSession) {
        workingSession = {
          ...existingSession,
          status: "READY_TO_INJECT",
          confirmedPreviousSend: true
        };
        await browser.storage.local.set({ [MAIN_INGESTION_SESSION_KEY]: workingSession });
        state.ingestionSession = workingSession;
      } else if (restored) {
        await browser.storage.local.remove(MAIN_INGESTION_SESSION_KEY);
        state.ingestionSession = null;
      } else {
        workingSession = {
          ...workingSession,
          status: "DELIVERY_UNCERTAIN"
        };
        await browser.storage.local.set({ [MAIN_INGESTION_SESSION_KEY]: workingSession });
        state.ingestionSession = workingSession;
      }
      renderIngestionSession();
      $("preview").focus();
      $("preview").select();
      setAutoInjectionStatus(
        reason + (restored
          ? existingSession
            ? " O composer foi restaurado. Use o botão para repetir este mesmo lote; não envie a prévia manualmente nesta sessão."
            : " O texto original foi preservado. Execute novamente a análise para criar um checkpoint novo."
          : " O estado do composer é incerto. Confira-o e cancele a sessão antes de reiniciar.") +
        " O envio não foi realizado.",
        "warning"
      );
      setActionStatus(
        restored && existingSession
          ? "Lote não inserido · checkpoint preservado para repetição controlada."
          : "Lote não confirmado · confira o composer antes de continuar.",
        "warning"
      );
      return false;
    }

    deliveryVerified = true;
    workingSession = {
      ...workingSession,
      status: "AWAITING_SEND",
      lastInjectedBatchIndex: mainContext.batchIndex,
      nextBatchIndex: mainContext.batchIndex + 1,
      lastBatchIsFinal: mainContext.isFinal,
      pendingBatchIndex: null,
      confirmedPreviousSend: false
    };
    await browser.storage.local.set({ [MAIN_INGESTION_SESSION_KEY]: workingSession });
    state.ingestionSession = workingSession;
    $("confirm-batch-sent").checked = false;
    renderIngestionSession();

    const coverage = result.mainCoverage || {};
    const success = "Lote " + (mainContext.batchIndex + 1) + "/" + mainContext.batchCount +
      " inserido e verificado · " + result.mainTrackedFileCount + " entradas Git-tracked no manifesto · " +
      result.mainEligibleTextFileCount + " arquivos textuais elegíveis · " +
      (coverage.binaryFiles || 0) + " arquivos binários em Base64 (" +
      (coverage.binaryOriginalBytesIncluded || 0) + " bytes) · " +
      (coverage.binaryBase64ChunksDelivered || 0) + "/" +
      (coverage.binaryBase64ChunksTotal || 0) + " chunks Base64 · " +
      (coverage.symlinks || 0) + " symlinks · " + (coverage.submodules || 0) +
      " submódulos · texto " + (coverage.textChunksDelivered || 0) + "/" +
      (coverage.textChunksTotal || 0) + " chunks · manifesto " +
      (coverage.manifestPercent ?? 0) + "% acumulado · commit " +
      result.mainRevision.slice(0, 12) +
      ". Envie esta mensagem manualmente para liberar o próximo lote.";
    setAutoInjectionStatus(success, "success");
    setActionStatus(
      "Lote preparado · " + model.training_steps.toLocaleString("pt-BR") +
      " atualizações do roteador · F1 macro teste " + report.test.macro_f1.toFixed(3) +
      ". A extensão não envia mensagens.",
      "success"
    );
    return true;
  } catch (error) {
    if (deliveryAttempted && !deliveryVerified && workingSession &&
        workingSession.status === "DELIVERY_PENDING") {
      workingSession = { ...workingSession, status: "DELIVERY_UNCERTAIN" };
      try {
        await browser.storage.local.set({ [MAIN_INGESTION_SESSION_KEY]: workingSession });
        state.ingestionSession = workingSession;
        renderIngestionSession();
      } catch {
        // Falha de persistência é comunicada pelo erro original; o envio não é repetido.
      }
    } else if (existingSession && workingSession &&
        workingSession.status === "READY_TO_INJECT") {
      state.ingestionSession = workingSession;
      renderIngestionSession();
    }
    if (requestToken !== state.requestToken) return false;
    const message = error instanceof Error ? error.message : "Falha ao executar a ingestão.";
    setAutoInjectionStatus(message + " Nenhuma mensagem foi enviada automaticamente.", "error");
    setActionStatus(message, "error");
    if (state.package && $("preview").value) {
      $("preview").focus();
      $("preview").select();
    }
    return false;
  } finally {
    if (requestToken === state.requestToken) {
      state.building = false;
      renderIngestionSession();
      updatePrimaryAction();
    }
  }
}


async function initialize() {
  try {
    const stored = await browser.storage.local.get([SETTINGS_KEY, MAIN_INGESTION_SESSION_KEY]);
    state.ingestionSession = stored && stored[MAIN_INGESTION_SESSION_KEY]
      ? stored[MAIN_INGESTION_SESSION_KEY]
      : null;
    const settings = {
      ...DEFAULT_SETTINGS,
      ...(stored && stored[SETTINGS_KEY] ? stored[SETTINGS_KEY] : {})
    };

    $("search-input").value = typeof settings.query === "string" ? settings.query : "";
    $("category-filter").dataset.savedValue =
      typeof settings.category === "string" ? settings.category : "";
    $("include-drafts").checked = settings.includeDrafts === true;
    $("type-filter").value = settings.type || "";
    $("max-chars").value = String(
      [60000, 120000, 240000, 300000, 400000, 600000].includes(Number(settings.maxChars))
        ? Number(settings.maxChars)
        : 120000
    );
    state.selectedIds = Array.isArray(settings.selectedIds)
      ? settings.selectedIds.filter((id) => typeof id === "string")
      : [];

    renderSelected();
    renderIngestionSession();
    await Promise.all([
      renderTarget(),
      loadAgentBundle(),
      refreshCatalog()
    ]);
    setAutoInjectionStatus(
      state.ingestionSession
        ? "Ingestão em andamento. Envie cada lote manualmente, aguarde a resposta da IA-alvo e confirme antes de avançar."
        : state.targetSupported
          ? "Agente pronto. Escreva sua solicitação no composer e acione o botão para criar o manifesto e injetar o primeiro lote."
          : state.targetTitle,
      state.targetSupported ? "" : "warning"
    );
    updatePrimaryAction();
  } catch (error) {
    setConnection("Falha ao iniciar", error instanceof Error ? error.message : "Erro de inicialização.", "error");
    setActionStatus("Reabra o popup para tentar novamente.", "error");
  }
}

$("search-input").addEventListener("input", () => renderResults());
$("search-input").addEventListener("change", () => { void persistSettings(); });
$("category-filter").addEventListener("change", async () => {
  renderResults();
  await persistSettings();
});
$("type-filter").addEventListener("change", async () => {
  renderResults();
  await persistSettings();
});
$("include-drafts").addEventListener("change", async () => {
  renderCategories();
  renderResults();
  renderSelected();
  await persistSettings();
});
$("max-chars").addEventListener("change", async () => {
  await persistSettings();
});
$("auto-inject-button").addEventListener("click", autoAnalyzeAndInject);
$("confirm-batch-sent").addEventListener("change", updatePrimaryAction);
$("reset-ingestion-button").addEventListener("click", async () => {
  if (state.building) return;
  await browser.storage.local.remove(MAIN_INGESTION_SESSION_KEY);
  state.ingestionSession = null;
  state.package = null;
  renderIngestionSession();
  updatePrimaryAction();
  setAutoInjectionStatus("Sessão de ingestão cancelada. Inicie uma nova análise pelo composer.", "warning");
  setActionStatus("Checkpoint de progresso removido; nenhum conteúdo do repositório é mantido no storage.", "success");
});

initialize();
