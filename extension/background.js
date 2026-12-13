import { loadSnapshot, sha256Hex } from "./lib/catalog.js";
import { loadMainContext } from "./lib/main-context.js";
import {
  extractTaskText,
  loadRoadmapAgent,
  scoreRoadmapTask
} from "./agent/agent-runtime.js";
import { assembleRoadmapAgentContext } from "./agent/prompt-assembler.js";
import { isSupportedChatGptUrl } from "./lib/platform.js";
import { createContextAttachment } from "./lib/context-attachment.js";

const SYNC_STATUS_KEY = "iaroadmap.automation.sync.v1";
const SETTINGS_KEY = "iaroadmap.settings.v1";
const SYNC_ALARM = "iaroadmap.catalog.sync";
const SYNC_INTERVAL_MINUTES = 5;
const LIVE_MAX_CHARACTERS = 2000000;
const MAX_DRAFT_CHARACTERS = 600000;
let syncInFlight = null;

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
      await recordSync(
        result.warning ? "degraded" : "ready",
        result.warning || "HEAD da main e catálogo verificados.",
        result.snapshot
      );
      return result;
    } catch (error) {
      await recordSync(
        "error",
        error instanceof Error ? error.message : "Falha desconhecida.",
        null
      );
      throw error;
    } finally {
      syncInFlight = null;
    }
  })();
  return syncInFlight;
}

async function ensureSyncAlarm() {
  const current = await browser.alarms.get(SYNC_ALARM);
  if (!current) {
    await browser.alarms.create(SYNC_ALARM, { periodInMinutes: SYNC_INTERVAL_MINUTES });
  }
}

async function initializeBackground(force = false) {
  try {
    await ensureSyncAlarm();
    await syncCatalog(force);
  } catch {
    // O último snapshot íntegro permanece disponível em caso de falha de rede.
  }
}

async function buildLiveCompletion(draft, sender) {
  if (!sender || sender.id !== browser.runtime.id ||
      !sender.tab || !isSupportedChatGptUrl(sender.tab.url)) {
    return { ok: false, status: "REJECTED", reason: "Origem ou plataforma não autorizada." };
  }

  const settingsResult = await browser.storage.local.get(SETTINGS_KEY);
  const settings = settingsResult && settingsResult[SETTINGS_KEY];
  if (settings && settings.liveCompletionEnabled === false) {
    return { ok: true, status: "DISABLED" };
  }

  if (typeof draft !== "string" || draft.length > MAX_DRAFT_CHARACTERS) {
    return { ok: false, status: "ERROR", reason: "O rascunho está inválido ou excede o limite da extensão." };
  }

  const taskText = extractTaskText(draft);
  if (taskText.length < 12) {
    return { ok: true, status: "TOO_SHORT", taskText };
  }

  const agentBundle = await loadRoadmapAgent(browser);
  const decision = scoreRoadmapTask(taskText, agentBundle.model);
  if (decision.status === "OUT_OF_SCOPE" || !decision.selected.length) {
    return {
      ok: true,
      status: "ABSTAIN",
      taskText,
      decisionStatus: decision.status
    };
  }

  const synchronized = await syncCatalog(false);
  if (!synchronized || synchronized.warning || !synchronized.snapshot) {
    throw new Error(
      "A revisão atual da main não pôde ser confirmada. A complementação foi suspensa para não inserir regras desatualizadas."
    );
  }

  // The complete indexed Markdown policy set is attached as one file. The
  // composer keeps only the user's original task, avoiding its text limit.
  const mainContext = await loadMainContext(
    browser,
    synchronized.snapshot,
    taskText,
    decision.selected.map((item) => item.label),
    { includeAllIndexedDocuments: true }
  );

  const assembled = await assembleRoadmapAgentContext(
    taskText,
    decision,
    agentBundle.knowledgeBase,
    { maxChars: LIVE_MAX_CHARACTERS, mainContext }
  );
  const attachment = await createContextAttachment(assembled.prompt, taskText);
  return {
    ok: true,
    status: "READY",
    fileName: attachment.fileName,
    fileContent: attachment.content,
    digest: attachment.digest,
    byteLength: attachment.byteLength,
    characterCount: attachment.characterCount,
    taskText,
    selectedLabels: assembled.selectedLabels,
    mainRevision: assembled.mainRevision,
    mainDocumentCount: assembled.mainDocumentCount
  };
}

browser.runtime.onInstalled.addListener(() => { void initializeBackground(true); });
browser.runtime.onStartup.addListener(() => { void initializeBackground(false); });
browser.alarms.onAlarm.addListener((alarm) => {
  if (alarm && alarm.name === SYNC_ALARM) {
    void syncCatalog(true).catch(() => {});
  }
});
browser.runtime.onMessage.addListener((message, sender) => {
  if (!message || message.type !== "IA_ROADMAP_LIVE_COMPLETE") return undefined;
  return buildLiveCompletion(message.draft, sender).catch((error) => ({
    ok: false,
    status: "ERROR",
    reason: error instanceof Error ? error.message : "Falha desconhecida ao compor as regras do IA Roadmap."
  }));
});
void ensureSyncAlarm().catch(() => {});
