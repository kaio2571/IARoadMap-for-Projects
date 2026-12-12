import { getEntryContent, loadSnapshot } from "./lib/catalog.js";
import { composeSelectedContext } from "./lib/automation.js";
import { loadRoadmapAgent, extractTaskText, scoreRoadmapTask, retrieveRoadmapRules } from "./agent/agent-runtime.js";
import { assembleRoadmapAgentContext } from "./agent/prompt-assembler.js";
import { searchEntries } from "./lib/search.js";
import { isSupportedChatGptUrl } from "./lib/platform.js";

const SETTINGS_KEY = "iaroadmap.settings.v1";
const COMMAND_STATUS_KEY = "iaroadmap.automation.command.v1";
const DEFAULT_SETTINGS = {
  query: "",
  category: "",
  type: "",
  includeDrafts: false,
  selectedIds: [],
  maxChars: 18000
};

const state = {
  snapshot: null,
  selectedIds: [],
  package: null,
  buildToken: 0,
  autoInjectionToken: 0,
  agentBundle: null,
  building: false,
  targetSupported: false,
  targetTitle: "Verificando aba ativa…"
};

const $ = (id) => document.getElementById(id);
let autoBuildTimer = null;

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

function clearPreview() {
  state.buildToken += 1;
  state.building = false;
  state.package = null;
  $("preview").value = "";
  $("package-count").textContent = "Não gerado";
  $("package-meta").textContent = "A prévia identifica revisão, entradas e integridade do conteúdo.";
  $("copy-button").disabled = true;
  $("insert-button").disabled = true;
  setActionStatus("");
  updateBuildAvailability();
}

function getEntries() {
  return state.snapshot && state.snapshot.catalog ? state.snapshot.catalog.entries : [];
}

function selectedEntries() {
  const byId = new Map(getEntries().map((entry) => [entry.id, entry]));
  return state.selectedIds.map((id) => byId.get(id)).filter(Boolean);
}

function hasDisabledDraftSelection() {
  return selectedEntries().some((entry) => entry.status === "draft") && !$("include-drafts").checked;
}

function updateBuildAvailability() {
  const entries = selectedEntries();
  $("build-button").disabled = state.building || !state.snapshot || entries.length === 0 || hasDisabledDraftSelection();
}

function scheduleAutoBuild() {
  clearTimeout(autoBuildTimer);
  autoBuildTimer = setTimeout(() => {
    void buildPreview({ automatic: true });
  }, 220);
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
  const categories = Array.from(new Set(entries.map((entry) => entry.category))).sort((a, b) => a.localeCompare(b, "pt-BR"));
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
      empty.textContent = "O catálogo atual contém " + draftCount + " rascunhos e nenhuma entrada aprovada. Ative “Incluir rascunhos” para testar o fluxo sem tratá-los como conteúdo aprovado.";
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
    const category = document.createElement("span");
    category.className = "tag";
    category.textContent = entry.category;
    const kind = document.createElement("span");
    kind.className = "tag";
    kind.textContent = entry.type;
    meta.append(category, kind);
    if (entry.status === "draft") {
      const draft = document.createElement("span");
      draft.className = "draft-badge";
      draft.textContent = "Rascunho";
      meta.append(draft);
    }
    main.append(title, description, meta);

    const label = document.createElement("label");
    label.className = "entry-select";
    label.title = "Selecionar " + entry.title;
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = state.selectedIds.includes(entry.id);
    checkbox.setAttribute("aria-label", "Selecionar " + entry.title);
    checkbox.addEventListener("change", async () => {
      if (checkbox.checked) {
        if (!state.selectedIds.includes(entry.id)) state.selectedIds = [...state.selectedIds, entry.id];
      } else {
        state.selectedIds = state.selectedIds.filter((id) => id !== entry.id);
      }
      clearPreview();
      renderSelected();
      await persistSettings();
      scheduleAutoBuild();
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
    empty.textContent = "Nenhuma entrada selecionada.";
    root.append(empty);
  } else {
    for (const item of entries) {
      const row = document.createElement("div");
      row.className = "selected-item";
      const title = document.createElement("span");
      title.className = "selected-title";
      title.textContent = item.entry ? item.entry.title : item.id + " (ausente na revisão atual)";
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "small-button";
      remove.textContent = "Remover";
      remove.setAttribute("aria-label", "Remover " + title.textContent);
      remove.addEventListener("click", async () => {
        state.selectedIds = state.selectedIds.filter((id) => id !== item.id);
        clearPreview();
        renderResults();
        renderSelected();
        await persistSettings();
        scheduleAutoBuild();
      });
      row.append(title, remove);
      root.append(row);
    }
  }
  updateBuildAvailability();
}

async function renderTarget() {
  try {
    const tabs = await browser.tabs.query({ active: true, currentWindow: true });
    const tab = tabs && tabs[0];
    state.targetSupported = Boolean(tab && isSupportedChatGptUrl(tab.url));
    state.targetTitle = state.targetSupported ? "ChatGPT detectado na aba ativa." : "A aba ativa não é uma plataforma suportada.";
    if (state.package) $("insert-button").disabled = !state.targetSupported;
  } catch {
    state.targetSupported = false;
    state.targetTitle = "Não foi possível identificar a aba ativa.";
    if (state.package) $("insert-button").disabled = true;
  }
}

async function refreshCatalog(force) {
  $("refresh-button").disabled = true;
  setConnection("Verificando catálogo…", "Obtendo a revisão publicada e validando o snapshot.", "");
  try {
    const result = await loadSnapshot(browser, { force: force === true });
    state.snapshot = result.snapshot;
    $("revision-detail").textContent = "Revisão " + state.snapshot.revision.slice(0, 12) + " · Catálogo " + state.snapshot.catalog.catalog_version;
    const fetched = state.snapshot.fetchedAt ? new Date(state.snapshot.fetchedAt).toLocaleString("pt-BR") : "data desconhecida";
    if (result.warning) {
      setConnection("Usando último catálogo íntegro", result.warning, "error");
    } else if (result.source === "remote") {
      setConnection("Catálogo atualizado", "Snapshot validado e armazenado localmente. " + fetched, "success");
    } else {
      setConnection("Catálogo em cache", "Revisão verificada anteriormente. " + fetched, "success");
    }
    if (!state.package) clearPreview();
    renderCategories();
    renderResults();
    renderSelected();
    if (!state.package && selectedEntries().length) await buildPreview({ automatic: true });
  } catch (error) {
    state.snapshot = null;
    $("revision-detail").textContent = "";
    setConnection("Catálogo indisponível", error instanceof Error ? error.message : "Falha desconhecida.", "error");
    renderResults();
    renderSelected();
  } finally {
    $("refresh-button").disabled = false;
  }
}

async function buildPreview(options = {}) {
  const automatic = options.automatic === true;
  const entries = selectedEntries();
  if (!entries.length) {
    if (!automatic) setActionStatus("Selecione ao menos uma entrada.", "error");
    return false;
  }
  if (hasDisabledDraftSelection()) {
    setActionStatus("Ative “Incluir rascunhos” para usar as entradas ainda não aprovadas.", "error");
    return false;
  }

  const requestToken = ++state.buildToken;
  state.building = true;
  $("build-button").textContent = automatic ? "Atualizando…" : "Montando…";
  setActionStatus(automatic ? "Montando a prévia automaticamente…" : "Carregando e verificando o conteúdo selecionado…");
  updateBuildAvailability();
  try {
    const result = await composeSelectedContext(state.snapshot, {
      selectedIds: state.selectedIds,
      includeDrafts: $("include-drafts").checked,
      maxChars: Number($("max-chars").value)
    }, { api: browser, getEntryContent });
    if (requestToken !== state.buildToken) return false;

    state.package = result;
    $("preview").value = result.prompt;
    $("package-count").textContent = result.characterCount.toLocaleString("pt-BR") + " caracteres";
    $("package-meta").textContent = result.entryIds.length + " entradas · SHA-256 " + result.digest + " · revisão " + result.revision.slice(0, 12);
    $("copy-button").disabled = false;
    $("insert-button").disabled = !state.targetSupported;
    $("insert-button").textContent = "Inserir no ChatGPT";
    setActionStatus(state.targetSupported ? "Prévia pronta. Revise e insira na aba atual quando desejar." : state.targetTitle + " Use “Copiar contexto” como alternativa.", state.targetSupported ? "success" : "");
    return true;
  } catch (error) {
    if (requestToken !== state.buildToken) return false;
    state.package = null;
    $("preview").value = "";
    $("package-count").textContent = "Não gerado";
    $("package-meta").textContent = "Nenhum pacote foi produzido.";
    $("copy-button").disabled = true;
    $("insert-button").disabled = true;
    setActionStatus(error instanceof Error ? error.message : "Não foi possível montar o pacote.", "error");
    return false;
  } finally {
    if (requestToken === state.buildToken) {
      state.building = false;
      $("build-button").textContent = "Atualizar prévia";
      updateBuildAvailability();
    }
  }
}

async function autoAnalyzeAndInject() {
  const requestToken = ++state.autoInjectionToken;
  $("auto-inject-button").disabled = true;
  $("auto-inject-button").textContent = "Analisando…";
  renderAutoRules([]);
  setAutoInjectionStatus("Lendo somente o texto atual do campo de mensagem…");

  try {
    setAgentStatus("Carregando o modelo neural local e a base de regras…");
    state.agentBundle = state.agentBundle || await loadRoadmapAgent(browser);
    const { model, knowledgeBase, report } = state.agentBundle;
    $("agent-training-badge").textContent = model.training_steps.toLocaleString("pt-BR") + " · " + model.refinement_cycles.toLocaleString("pt-BR") + " ciclos";
    setAgentStatus(
      "Modelo " + model.model_version + " carregado · " + model.training_steps.toLocaleString("pt-BR") +
      " atualizações Adam · " + report.refinement_events_accepted.toLocaleString("pt-BR") +
      "/" + report.refinement_cycles.toLocaleString("pt-BR") + " refinamentos aceitos · base " +
      knowledgeBase.source_commit.slice(0, 12) + " · F1 macro teste " + report.test.macro_f1.toFixed(3),
      "success"
    );

    const tabs = await browser.tabs.query({ active: true, currentWindow: true });
    const tab = tabs && tabs[0];
    if (!tab || !tab.id || !isSupportedChatGptUrl(tab.url)) {
      throw new Error("Abra uma conversa em chatgpt.com para usar a injeção contextual.");
    }

    const draft = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_READ_COMPOSER_DRAFT"
    });
    if (requestToken !== state.autoInjectionToken) return false;
    if (!draft || draft.ok !== true || typeof draft.text !== "string") {
      throw new Error(draft && draft.reason ? draft.reason : "Não foi possível ler o prompt atual.");
    }

    const taskText = extractTaskText(draft.text);
    if (!taskText.trim()) {
      throw new Error("Escreva sua solicitação no campo de mensagem antes de acionar o agente.");
    }

    const decision = scoreRoadmapTask(taskText, model);
    if (decision.status === "OUT_OF_SCOPE") {
      const reason = "A cabeça de abstenção classificou esta solicitação fora do escopo do IA Roadmap. Nenhuma regra foi injetada e o texto original foi preservado.";
      setAutoInjectionStatus(reason + " Score OOD bruto: " + decision.outOfScopeScore.toFixed(3) + ".", "warning");
      setActionStatus("Abstenção do agente; nenhuma alteração foi feita no composer.", "success");
      return false;
    }
    if (!decision.selected.length) {
      const reason = "O agente não encontrou facetas do IA Roadmap com evidência suficiente. O texto original foi mantido intacto.";
      setAutoInjectionStatus(reason, "warning");
      setActionStatus("Classificação sem correspondência; nenhuma regra foi injetada.", "error");
      return false;
    }

    const retrieved = retrieveRoadmapRules(decision, knowledgeBase);
    const matches = retrieved.cards.map((card) => ({
      card,
      score: card.label
        ? (decision.selected.find((item) => item.label === card.label)?.score || 0)
        : 1
    }));

    if (requestToken !== state.autoInjectionToken) return false;
    renderAutoRules(matches);
    setAutoInjectionStatus(
      "Identificadas " + decision.selected.length + " facetas. Recuperando " +
      retrieved.cards.length + " cartões de regra do snapshot validado…"
    );

    const result = await assembleRoadmapAgentContext(taskText, decision, knowledgeBase, {
      maxChars: Number($("max-chars").value)
    });
    if (requestToken !== state.autoInjectionToken) return false;

    const injection = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_REPLACE_COMPOSER_DRAFT",
      expectedDraft: draft.text,
      text: result.prompt,
      digest: result.digest
    });
    if (!injection || injection.ok !== true) {
      throw new Error(injection && injection.reason ? injection.reason : "A inserção não pôde ser confirmada.");
    }

    state.package = result;
    $("preview").value = result.prompt;
    $("package-count").textContent = result.characterCount.toLocaleString("pt-BR") + " caracteres";
    $("package-meta").textContent = result.ruleIds.length + " referências · " + result.modelVersion +
      " · 100.000 atualizações / 1.000 ciclos · SHA-256 " + result.digest.slice(0, 16);
    $("copy-button").disabled = false;
    $("insert-button").disabled = true;
    $("insert-button").textContent = "Contexto já inserido";

    const ruleNames = matches.map((match) => match.card.title).join("; ");
    const success = "Contexto do agente inserido e verificado. Facetas: " +
      decision.selected.map((item) => item.label).join(", ") +
      ". Regras: " + ruleNames +
      ". Referências pinadas ao commit " + result.sourceCommit.slice(0, 12) +
      ". Revise no composer antes de enviar.";
    setAutoInjectionStatus(success, "success");
    setActionStatus("Agente especializado executado; mensagem não enviada. Revise o composer.", "success");
    return true;
  } catch (error) {
    if (requestToken !== state.autoInjectionToken) return false;
    const message = error instanceof Error ? error.message : "Falha ao executar o agente.";
    setAgentStatus(message, "error");
    if (!state.agentBundle) $("agent-training-badge").textContent = "Indisponível";
    setAutoInjectionStatus(message + " O texto original não foi enviado.", "error");
    setActionStatus(message, "error");
    return false;
  } finally {
    if (requestToken === state.autoInjectionToken) {
      $("auto-inject-button").disabled = false;
      $("auto-inject-button").textContent = "Reanalisar e injetar";
    }
  }
}

async function copyPackage() {
  if (!state.package) return;
  try {
    await navigator.clipboard.writeText(state.package.prompt);
    setActionStatus("Contexto copiado. Cole-o na conversa quando desejar.", "success");
  } catch {
    $("preview").focus();
    $("preview").select();
    setActionStatus("A cópia automática foi bloqueada. O texto está selecionado; use Ctrl+C.", "error");
  }
}

async function insertPackage() {
  if (!state.package) {
    const built = await buildPreview({ automatic: true });
    if (!built || !state.package) return;
  }
  const tabs = await browser.tabs.query({ active: true, currentWindow: true });
  const tab = tabs && tabs[0];
  if (!tab || !tab.id || !isSupportedChatGptUrl(tab.url)) {
    state.targetSupported = false;
    $("insert-button").disabled = true;
    setActionStatus("Abra uma conversa no ChatGPT. Você também pode copiar o contexto manualmente.", "error");
    return;
  }

  $("insert-button").disabled = true;
  setActionStatus("Solicitando inserção na caixa de mensagem…");
  try {
    const result = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_INSERT_CONTEXT",
      text: state.package.prompt,
      digest: state.package.digest
    });
    if (!result || result.ok !== true) {
      const reason = result && result.reason ? result.reason : "Não foi possível confirmar a inserção.";
      setActionStatus(reason + " Use “Copiar contexto” e cole manualmente.", "error");
      return;
    }
    setActionStatus("Contexto inserido e verificado na caixa de mensagem. Revise antes de enviar.", "success");
  } catch {
    setActionStatus("O adaptador não respondeu. Recarregue a aba do ChatGPT e tente novamente ou copie o contexto.", "error");
  } finally {
    $("insert-button").disabled = !state.package || !state.targetSupported;
  }
}

async function initialize() {
  try {
    const stored = await browser.storage.local.get([SETTINGS_KEY, COMMAND_STATUS_KEY]);
    const settings = { ...DEFAULT_SETTINGS, ...(stored && stored[SETTINGS_KEY] ? stored[SETTINGS_KEY] : {}) };
    $("search-input").value = typeof settings.query === "string" ? settings.query : "";
    $("category-filter").dataset.savedValue = typeof settings.category === "string" ? settings.category : "";
    $("include-drafts").checked = settings.includeDrafts === true;
    $("type-filter").value = settings.type || "";
    $("max-chars").value = String([8000, 18000, 32000, 60000].includes(Number(settings.maxChars)) ? Number(settings.maxChars) : 18000);
    state.selectedIds = Array.isArray(settings.selectedIds) ? settings.selectedIds.filter((id) => typeof id === "string") : [];
    const commandStatus = stored && stored[COMMAND_STATUS_KEY];
    if (commandStatus && Number.isFinite(commandStatus.updatedAt) && Date.now() - commandStatus.updatedAt < 600000 && !state.targetSupported) {
      setActionStatus("Atalho: " + commandStatus.detail, commandStatus.status === "success" ? "success" : commandStatus.status === "error" ? "error" : "");
    }

    await renderTarget();
    await autoAnalyzeAndInject();
    void refreshCatalog(false);
  } catch (error) {
    setConnection("Falha ao iniciar", error instanceof Error ? error.message : "Erro de inicialização.", "error");
  }
}

$("search-input").addEventListener("input", () => renderResults());
$("search-input").addEventListener("change", () => { persistSettings(); });
$("category-filter").addEventListener("change", async () => {
  renderResults();
  await persistSettings();
});
$("type-filter").addEventListener("change", async () => {
  renderResults();
  await persistSettings();
});
$("include-drafts").addEventListener("change", async () => {
  clearPreview();
  renderCategories();
  renderResults();
  updateBuildAvailability();
  await persistSettings();
  scheduleAutoBuild();
});
$("max-chars").addEventListener("change", async () => {
  clearPreview();
  await persistSettings();
  scheduleAutoBuild();
});
$("refresh-button").addEventListener("click", () => refreshCatalog(true));
$("auto-inject-button").addEventListener("click", autoAnalyzeAndInject);
$("build-button").addEventListener("click", () => buildPreview());
$("copy-button").addEventListener("click", copyPackage);
$("insert-button").addEventListener("click", insertPackage);

initialize();
