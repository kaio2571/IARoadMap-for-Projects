import { getEntryContent, loadSnapshot } from "./lib/catalog.js";
import { composeSelectedContext } from "./lib/automation.js";

const SETTINGS_KEY = "iaroadmap.settings.v1";
const COMMAND_STATUS_KEY = "iaroadmap.automation.command.v1";
const SYNC_STATUS_KEY = "iaroadmap.automation.sync.v1";
const SYNC_ALARM = "iaroadmap.catalog.sync";
const SYNC_INTERVAL_MINUTES = 360;
const INSERT_COMMAND = "insert-selected-context";
let syncInFlight = null;
let commandInFlight = false;

async function recordSync(status, detail, snapshot) {
  await browser.storage.local.set({
    [SYNC_STATUS_KEY]: {
      status,
      detail,
      checkedAt: Date.now(),
      revision: snapshot && snapshot.revision ? snapshot.revision : null,
      fetchedAt: snapshot && snapshot.fetchedAt ? snapshot.fetchedAt : null
    }
  });
}

async function syncCatalog(force = false) {
  if (syncInFlight) return syncInFlight;
  syncInFlight = (async () => {
    try {
      const result = await loadSnapshot(browser, { force });
      await recordSync(result.warning ? "degraded" : "ready", result.warning || "Catálogo validado.", result.snapshot);
      return result;
    } catch (error) {
      await recordSync("error", error instanceof Error ? error.message : "Falha desconhecida.", null);
      throw error;
    } finally {
      syncInFlight = null;
    }
  })();
  return syncInFlight;
}

async function ensureSyncAlarm() {
  const current = await browser.alarms.get(SYNC_ALARM);
  if (!current) await browser.alarms.create(SYNC_ALARM, { periodInMinutes: SYNC_INTERVAL_MINUTES });
}

async function initializeBackground(force = false) {
  try {
    await ensureSyncAlarm();
    await syncCatalog(force);
  } catch {
    // O último snapshot íntegro permanece disponível em caso de falha de rede.
  }
}

browser.runtime.onInstalled.addListener(() => { void initializeBackground(true); });
browser.runtime.onStartup.addListener(() => { void initializeBackground(false); });
browser.alarms.onAlarm.addListener((alarm) => {
  if (alarm && alarm.name === SYNC_ALARM) void syncCatalog(true).catch(() => {});
});
browser.commands.onCommand.addListener((command) => {
  if (command === INSERT_COMMAND) void insertSavedSelection();
});
void ensureSyncAlarm().catch(() => {});

async function saveCommandStatus(status, detail) {
  const record = { status, detail, updatedAt: Date.now() };
  try {
    await browser.storage.local.set({ [COMMAND_STATUS_KEY]: record });
  } catch {
    // A falha ao persistir feedback não deve travar a ação do usuário.
  }
  try {
    await browser.action.setBadgeText({ text: status === "success" ? "✓" : status === "error" ? "!" : "" });
  } catch {
    // O badge é apenas feedback complementar; a inserção não depende dele.
  }
}

async function insertSavedSelection() {
  if (commandInFlight) return;
  commandInFlight = true;
  try {
    await saveCommandStatus("running", "Preparando o contexto salvo…");
    const [tab] = await browser.tabs.query({ active: true, lastFocusedWindow: true });
    if (!tab || typeof tab.id !== "number") throw new Error("Não foi possível identificar a aba ativa.");
    const stored = await browser.storage.local.get(SETTINGS_KEY);
    const settings = stored && stored[SETTINGS_KEY] ? stored[SETTINGS_KEY] : {};
    const syncResult = await syncCatalog(false);
    const promptPackage = await composeSelectedContext(syncResult.snapshot, settings, {
      api: browser,
      getEntryContent
    });
    const insertion = await browser.tabs.sendMessage(tab.id, {
      type: "IA_ROADMAP_INSERT_CONTEXT",
      text: promptPackage.prompt,
      digest: promptPackage.digest
    });
    if (!insertion || insertion.ok !== true) {
      throw new Error(insertion && insertion.reason ? insertion.reason : "A inserção não foi confirmada.");
    }
    await saveCommandStatus("success", "Contexto inserido e verificado. Revise a mensagem antes de enviar.");
  } catch (error) {
    await saveCommandStatus("error", error instanceof Error ? error.message : "Falha ao inserir o contexto.");
  } finally {
    commandInFlight = false;
  }
}
