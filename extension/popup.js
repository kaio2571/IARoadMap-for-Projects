import { getEntryContent, loadSnapshot } from "./lib/catalog.js";
import { loadMainContext } from "./lib/main-context.js";
import { composeSelectedContext } from "./lib/automation.js";
import {
  loadRoadmapAgent,
  extractTaskText,
  scoreRoadmapTask,
  retrieveRoadmapRules
} from "./agent/agent-runtime.js";
import {
  assembleRoadmapAgentContext,
  assembleGeneralFallbackContext,
  GENERAL_FALLBACK_POLICY_VERSION
} from "./agent/prompt-assembler.js";
import { searchEntries } from "./lib/search.js";
import { isSupportedChatGptUrl } from "./lib/platform.js";
import { createContextAttachment } from "./lib/context-attachment.js";

const SETTINGS_KEY = "iaroadmap.settings.v1";
const DEFAULT_SETTINGS = {
  query: "",
  category: "",
  type: "",
  includeDrafts: false,
  selectedIds: [],
  maxChars: 2000000,
  liveCompletionEnabled: true
};

const state = {
  snapshot: null,
  selectedIds: [],
  package: null,
  requestToken: 0,
  agentBundle: null,
  building: false,
  targetSupported: false,
  targetTitle: "Verificando aba ativa…"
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

function hasInvalidSelection() {
  if (!state.selectedIds.length) return false;
  if (!state.snapshot) return true;
  const available = new Set(getEntries().map((entry) => entry.id));
  return state.selectedIds.some((id) => !available.has(id));
}

function hasDisabledDraftSelection() {
  return selectedEntries().some((entry) =>
    entry.status !== "approved" &&
    !(entry.status === "draft" && $("include-drafts").checked)
  );
}

function updatePrimaryAction() {
  const button = $("auto-inject-button");
  if (state.building) {
    button.disabled = true;
    button.textContent = "Analisando e preparando contexto…";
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
  button.textContent = state.package ? "Anexar contexto atualizado" : "Analisar e anexar arquivo";
}

function persistSettings() {
  const settings = {
    query: $("search-input").value,
    category: $("category-filter").value,
    type: $("type-filter").value,
    includeDrafts: $("include-drafts").checked,
    selectedIds: state.selectedIds,
    maxChars: Number($("max-chars").value),
    liveCompletionEnabled: $("live-completion-enabled").checked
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
  $("package-meta").textContent =
    result.selectedLabels.length + " facetas do roteador · " + manualCount +
    " complementos manuais · main " + result.mainRevision.slice(0, 12) +
    " · " + result.mainDocumentCount + " documentos integrais" +
    " · roteador " + result.modelVersion +
    " · SHA-256 " + result.digest.slice(0, 16) + omitted;
  $("download-context-file").hidden = true;
}

function exposeAttachmentFallback(attachment) {
  const link = $("download-context-file");
  if (link.dataset.objectUrl) URL.revokeObjectURL(link.dataset.objectUrl);
  const blob = new Blob([attachment.content], { type: "text/markdown;charset=utf-8" });
  const objectUrl = URL.createObjectURL(blob);
  link.href = objectUrl;
  link.download = attachment.fileName;
  link.textContent = "Baixar " + attachment.fileName + " para anexar manualmente";
  link.dataset.objectUrl = objectUrl;
  link.hidden = false;
}

async function attachGeneralFallbackInPopup(taskText, expectedDraft, tabId, reason, requestToken) {
  const response = await fetch(browser.runtime.getURL("agent/general-fallback-policy.md"), {
    cache: "no-store"
  });
  if (!response || !response.ok) {
    throw new Error("O resumo geral local do IA Roadmap não pôde ser carregado.");
  }
  const policyText = await response.text();
  const prompt = assembleGeneralFallbackContext(taskText, policyText, reason);
  const attachment = await createContextAttachment(prompt, taskText);

  if (requestToken !== state.requestToken) return false;
  $("preview").value = attachment.content;
  $("package-count").textContent = attachment.characterCount.toLocaleString("pt-BR") + " caracteres";
  $("package-meta").textContent =
    "Resumo geral v" + GENERAL_FALLBACK_POLICY_VERSION +
    " · contingência: " + reason +
    " · SHA-256 " + attachment.digest.slice(0, 16);
  setAutoInjectionStatus("Anexando o resumo geral de regras do IA Roadmap…");

  const attached = await browser.tabs.sendMessage(tabId, {
    type: "IA_ROADMAP_ATTACH_CONTEXT_FILE",
    expectedDraft,
    cleanDraft: taskText,
    fileName: attachment.fileName,
    fileContent: attachment.content,
    digest: attachment.digest
  });
  if (requestToken !== state.requestToken) return false;

  if (!attached || attached.ok !== true || attached.verified !== true) {
    const detail = attached && attached.reason
      ? attached.reason
      : "O ChatGPT não confirmou a anexação do resumo geral.";
    exposeAttachmentFallback(attachment);
    setAutoInjectionStatus(
      detail + " O texto original permaneceu no composer. Use o link para anexar o resumo manualmente.",
      "warning"
    );
    setActionStatus("Resumo geral gerado; anexação automática não confirmada. Download manual disponível.", "warning");
    return false;
  }

  $("download-context-file").hidden = true;
  setAutoInjectionStatus(
    "Resumo geral v" + GENERAL_FALLBACK_POLICY_VERSION +
    " anexado e verificado. Sua solicitação original continua no composer.",
    "success"
  );
  setActionStatus("Contingência aplicada; revise o anexo e envie manualmente quando estiver pronto.", "success");
  return true;
}

async function autoAnalyzeAndInject() {
  if (state.building) return false;
  const requestToken = ++state.requestToken;
  const actionSettings = {
    selectedIds: [...state.selectedIds],
    includeDrafts: $("include-drafts").checked,
    maxChars: Number($("max-chars").value)
  };
  state.building = true;
  state.package = null;
  $("preview").value = "";
  $("package-count").textContent = "Em processamento";
  $("package-meta").textContent = "O pacote será exibido aqui após a composição.";
  $("auto-inject-button").disabled = true;
  updatePrimaryAction();
  renderAutoRules([]);
  setActionStatus("");
  setAutoInjectionStatus("Lendo a solicitação e preparando as regras aplicáveis…");

  try {
    await renderTarget();
    if (!state.targetSupported) {
      throw new Error("Abra uma conversa em chatgpt.com ou chat.openai.com antes de iniciar.");
    }

    const tabs = await browser.tabs.query({ active: true, currentWindow: true });
    const tab = tabs && tabs[0];
    if (!tab || typeof tab.id !== "number" || !isSupportedChatGptUrl(tab.url)) {
      throw new Error("A aba ativa deixou de ser uma plataforma suportada.");
    }

    setAutoInjectionStatus("Lendo somente o texto atual do campo de mensagem…");
    const draft = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_READ_COMPOSER_DRAFT"
    });
    if (requestToken !== state.requestToken) return false;
    if (!draft || draft.ok !== true || typeof draft.text !== "string") {
      throw new Error(draft && draft.reason ? draft.reason : "Não foi possível ler o prompt atual.");
    }

    const taskText = extractTaskText(draft.text);
    if (!taskText.trim()) {
      throw new Error("Escreva sua solicitação no campo de mensagem antes de acionar o agente.");
    }

    if (taskText.length < 12) {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "INCOMPLETE_PROMPT", requestToken
      );
    }

    if (!state.agentBundle && !(await loadAgentBundle())) {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "MODEL_UNAVAILABLE", requestToken
      );
    }

    const { model, knowledgeBase, report } = state.agentBundle;
    let decision;
    try {
      decision = scoreRoadmapTask(taskText, model);
    } catch {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "MODEL_UNAVAILABLE", requestToken
      );
    }

    if (!decision || decision.status === "OUT_OF_SCOPE" ||
        decision.status === "NO_MATCH" || !Array.isArray(decision.selected) ||
        decision.selected.length === 0) {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "CLASSIFIER_ABSTAIN", requestToken
      );
    }

    setAutoInjectionStatus("Conferindo agora o HEAD da main e sincronizando o catálogo…");
    let synchronized;
    try {
      synchronized = await refreshCatalog(true);
    } catch {
      synchronized = null;
    }
    if (!synchronized || synchronized.warning || !state.snapshot || hasInvalidSelection()) {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "MAIN_CONTEXT_UNAVAILABLE", requestToken
      );
    }

    const retrieved = retrieveRoadmapRules(decision, knowledgeBase);
    const matches = retrieved.cards.map((card) => ({
      card,
      score: card.label
        ? (decision.selected.find((item) => item.label === card.label)?.score || 0)
        : 1
    }));
    renderAutoRules(matches);

    setAutoInjectionStatus("Carregando os documentos técnicos integrais da revisão atual da main…");
    let mainContext;
    try {
      mainContext = await loadMainContext(
        browser,
        state.snapshot,
        taskText,
        decision.selected.map((item) => item.label),
        { maxChars: actionSettings.maxChars }
      );
    } catch {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "MAIN_CONTEXT_UNAVAILABLE", requestToken
      );
    }

    let additionalKnowledge = null;
    if (actionSettings.selectedIds.length) {
      const supplemental = await composeSelectedContext(state.snapshot, {
        selectedIds: actionSettings.selectedIds,
        includeDrafts: actionSettings.includeDrafts,
        maxChars: actionSettings.maxChars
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
    setAutoInjectionStatus(
      "Identificadas " + decision.selected.length + " facetas e " +
      retrieved.cards.length + " referências do agente. Montando o pacote verificável…"
    );

    let result;
    try {
      result = await assembleRoadmapAgentContext(taskText, decision, knowledgeBase, {
        maxChars: actionSettings.maxChars,
        additionalKnowledge,
        mainContext
      });
    } catch {
      return await attachGeneralFallbackInPopup(
        taskText, draft.text, tab.id, "MAIN_CONTEXT_UNAVAILABLE", requestToken
      );
    }
    if (requestToken !== state.requestToken) return false;
    showPackage(result);

    const attachment = await createContextAttachment(result.prompt, taskText);
    const attached = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_ATTACH_CONTEXT_FILE",
      expectedDraft: draft.text,
      cleanDraft: taskText,
      fileName: attachment.fileName,
      fileContent: attachment.content,
      digest: attachment.digest
    });
    if (!attached || attached.ok !== true || attached.verified !== true) {
      const reason = attached && attached.reason
        ? attached.reason
        : "O ChatGPT não confirmou a anexação do arquivo.";
      exposeAttachmentFallback(attachment);
      setAutoInjectionStatus(
        reason + " Sua solicitação permaneceu no composer. Use o link de download para anexar o arquivo manualmente.",
        "warning"
      );
      setActionStatus("Anexo automático não confirmado; fallback de download disponível.", "warning");
      return false;
    }

    $("download-context-file").hidden = true;
    const success = "Arquivo " + attachment.fileName + " anexado e verificado. Facetas: " +
      decision.selected.map((item) => item.label).join(", ") +
      ". Documentação integral: " + result.mainDocumentCount +
      " documentos da main · commit " + result.mainRevision.slice(0, 12) +
      ". Sua solicitação original continua no composer; revise o anexo antes de enviar.";
    setAutoInjectionStatus(success, "success");
    setActionStatus(
      "Fluxo concluído · " + model.training_steps.toLocaleString("pt-BR") +
      " atualizações · F1 macro teste " + report.test.macro_f1.toFixed(3) +
      ". A mensagem continua sob seu controle.",
      "success"
    );
    return true;
  } catch (error) {
    if (requestToken !== state.requestToken) return false;
    const message = error instanceof Error ? error.message : "Falha ao executar o agente.";
    setAutoInjectionStatus(message + " O texto original não foi enviado.", "error");
    setActionStatus(message, "error");
    if (state.package && $("preview").value) {
      $("preview").focus();
      $("preview").select();
    }
    return false;
  } finally {
    if (requestToken === state.requestToken) {
      state.building = false;
      updatePrimaryAction();
    }
  }
}
async function initialize() {
  try {
    const stored = await browser.storage.local.get(SETTINGS_KEY);
    const settings = {
      ...DEFAULT_SETTINGS,
      ...(stored && stored[SETTINGS_KEY] ? stored[SETTINGS_KEY] : {})
    };

    $("search-input").value = typeof settings.query === "string" ? settings.query : "";
    $("category-filter").dataset.savedValue =
      typeof settings.category === "string" ? settings.category : "";
    $("include-drafts").checked = settings.includeDrafts === true;
    $("live-completion-enabled").checked = settings.liveCompletionEnabled !== false;
    $("type-filter").value = settings.type || "";
    $("max-chars").value = String(
      [8000, 18000, 32000, 60000, 120000, 240000, 300000, 400000, 600000, 800000, 1000000, 1500000, 2000000].includes(Number(settings.maxChars))
        ? Number(settings.maxChars)
        : 2000000
    );
    state.selectedIds = Array.isArray(settings.selectedIds)
      ? settings.selectedIds.filter((id) => typeof id === "string")
      : [];

    renderSelected();
    await Promise.all([
      renderTarget(),
      loadAgentBundle(),
      refreshCatalog()
    ]);
    setAutoInjectionStatus(
      state.targetSupported
        ? (settings.liveCompletionEnabled === false
          ? "Agente pronto. A complementação automática está desativada; use o botão manual ou reative a opção."
          : "Complementação automática ativa. Digite no composer e aguarde uma breve pausa para anexar o arquivo de regras.")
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
$("live-completion-enabled").addEventListener("change", async () => {
  await persistSettings();
  setAutoInjectionStatus(
    $("live-completion-enabled").checked
      ? "Complementação automática ativada. A extensão atualiza as regras após uma breve pausa na digitação."
      : "Complementação automática desativada. O texto permanece intacto até uma ação manual.",
    "success"
  );
});
$("auto-inject-button").addEventListener("click", autoAnalyzeAndInject);

initialize();
