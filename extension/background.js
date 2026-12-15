import { loadSnapshot } from "./lib/catalog.js";
import { loadMainContext } from "./lib/main-context.js";
import {
  extractTaskText,
  loadRoadmapAgent,
  scoreRoadmapTask
} from "./agent/agent-runtime.js";
import {\n  assembleRoadmapAgentContext,\n  assembleGeneralFallbackContext,\n  GENERAL_FALLBACK_POLICY_VERSION\n} from "./agent/prompt-assembler.js";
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

async function buildGeneralFallback(taskText, reason) {
  const policyUrl = browser.runtime.getURL("agent/general-fallback-policy.md");
  const response = await fetch(policyUrl, { cache: "no-store" });
  if (!response || !response.ok) {
    throw new Error("O resumo geral local do IA Roadmap não pôde ser carregado.");
  }

  const policyText = await response.text();
  const prompt = assembleGeneralFallbackContext(taskText, policyText, reason);
  const attachment = await createContextAttachment(prompt, taskText);
  return {
    ok: true,
    status: "READY",
    contextMode: "GENERAL_FALLBACK",
    fallbackReason: reason,
    policyVersion: GENERAL_FALLBACK_POLICY_VERSION,
    fileName: attachment.fileName,
    fileContent: attachment.content,
    digest: attachment.digest,
    byteLength: attachment.byteLength,
    characterCount: attachment.characterCount,
    taskText,
    selectedLabels: [],
    mainRevision: null,
    mainDocumentCount: 0
  };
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
  if (!taskText.trim()) return { ok: true, status: "TOO_SHORT", taskText };

  // A short pause can happen while the user is still composing the request.
  // Never skip policy delivery solely because the draft has fewer than 12 chars.
  if (taskText.length < 12) {
    return buildGeneralFallback(taskText, "INCOMPLETE_PROMPT");
  }

  let agentBundle;
  let decision;
  try {
    agentBundle = await loadRoadmapAgent(browser);
    decision = scoreRoadmapTask(taskText, agentBundle.model);
  } catch {
    return buildGeneralFallback(taskText, "MODEL_UNAVAILABLE");
  }

  if (!decision || decision.status === "OUT_OF_SCOPE" ||
      decision.status === "NO_MATCH" || !Array.isArray(decision.selected) ||
      decision.selected.length === 0) {
    return buildGeneralFallback(taskText, "CLASSIFIER_ABSTAIN");
  }

  try {
    const synchronized = await syncCatalog(false);
    if (!synchronized || synchronized.warning || !synchronized.snapshot) {
      throw new Error("A revisão atual da main não pôde ser confirmada.");
    }

    // Normal path: all indexed main documents plus task-specific documents.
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
      contextMode: "SPECIALIZED",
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
  } catch {
    // If the specialized current-main package cannot be built, use the
    // self-contained bundled general summary rather than sending no rules.
    return buildGeneralFallback(taskText, "MAIN_CONTEXT_UNAVAILABLE");
  }
}


const MAX_PAGE_ATTACHMENT_CHARACTERS = 2000000;
const MAX_PAGE_ATTACHMENT_BYTES = 10 * 1024 * 1024;

async function attachGeneratedFileInMainWorld(message, sender) {
  if (!sender || sender.id !== browser.runtime.id ||
      !sender.tab || !Number.isInteger(sender.tab.id) ||
      !isSupportedChatGptUrl(sender.tab.url)) {
    return { ok: false, reason: "Origem ou aba não autorizada para anexar o arquivo." };
  }

  const { fileName, fileContent, digest } = message || {};
  if (typeof fileName !== "string" ||
      typeof fileContent !== "string" ||
      fileContent.length === 0 ||
      fileContent.length > MAX_PAGE_ATTACHMENT_CHARACTERS ||
      new TextEncoder().encode(fileContent).byteLength > MAX_PAGE_ATTACHMENT_BYTES ||
      typeof digest !== "string" || !/^[a-f0-9]{64}$/.test(digest)) {
    return { ok: false, reason: "O arquivo de contexto excede os limites ou possui metadados inválidos." };
  }

  const digestBytes = new TextEncoder().encode(fileContent);
  const digestBuffer = await globalThis.crypto.subtle.digest("SHA-256", digestBytes);
  const actualDigest = Array.from(new Uint8Array(digestBuffer),
    (byte) => byte.toString(16).padStart(2, "0")).join("");
  if (actualDigest !== digest ||
      fileName !== "IA-Roadmap-Contexto-" + actualDigest.slice(0, 16) + ".md") {
    return { ok: false, reason: "O digest ou o nome do arquivo não corresponde ao conteúdo." };
  }

  if (!browser.scripting || typeof browser.scripting.executeScript !== "function") {
    return { ok: false, reason: "O Firefox não disponibiliza a API scripting necessária para anexar no contexto da página." };
  }

  let injections;
  try {
    injections = await browser.scripting.executeScript({
      target: { tabId: sender.tab.id },
      world: "MAIN",
      func: (name, content) => {
        try {
          const primary = document.querySelector('#upload-files[type="file"]');
          let input = primary && !primary.disabled ? primary : null;

          if (!input) {
            const candidates = [...document.querySelectorAll(
              'input[type="file"]:not(#upload-photos):not(#upload-camera)'
            )].filter((candidate) => !candidate.disabled);
            const scored = candidates.map((candidate) => {
              const accept = String(candidate.accept || "").toLowerCase();
              if (accept && !/\.md|\.txt|text\/|\*\//.test(accept)) {
                return { candidate, score: -1 };
              }
              const score = /\.md/.test(accept) ? 12 :
                /\.txt/.test(accept) ? 11 :
                /text\//.test(accept) ? 10 :
                accept.includes("*/*") ? 8 : accept ? 2 : 5;
              return { candidate, score };
            }).filter((item) => item.score >= 0)
              .sort((a, b) => b.score - a.score);
            input = scored.length ? scored[0].candidate : null;
          }

          if (!input) {
            return { ok: false, reason: "O input de arquivos gerais do ChatGPT não foi encontrado na página." };
          }
          if (typeof DataTransfer !== "function" || typeof File !== "function") {
            return { ok: false, reason: "O contexto da página não disponibiliza File/DataTransfer." };
          }

          const file = new File([content], name, {
            type: "text/markdown;charset=utf-8",
            lastModified: Date.now()
          });
          const transfer = new DataTransfer();
          transfer.items.add(file);
          const descriptor = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "files");
          if (!descriptor || typeof descriptor.set !== "function") {
            return { ok: false, reason: "O input de arquivos não aceita atribuição de FileList." };
          }

          descriptor.set.call(input, transfer.files);
          const selectedBeforeEvents = Boolean(
            input.files && input.files.length === 1 &&
            input.files[0].name === name && input.files[0].size === file.size
          );
          input.dispatchEvent(new Event("input", { bubbles: true }));
          input.dispatchEvent(new Event("change", { bubbles: true }));

          return {
            ok: selectedBeforeEvents,
            fileName: name,
            byteLength: file.size,
            inputId: input.id || null,
            inputAccept: input.accept || "",
            selectedBeforeEvents,
            selectedAfterEvents: Boolean(
              input.files && [...input.files].some((entry) => entry.name === name)
            )
          };
        } catch (error) {
          return {
            ok: false,
            reason: error instanceof Error ? error.message : "Falha ao preparar o FileList no contexto da página."
          };
        }
      },
      args: [fileName, fileContent]
    });
  } catch (error) {
    return {
      ok: false,
      reason: error instanceof Error ? error.message : "Falha ao executar a ponte de anexação na página."
    };
  }

  const mainFrame = Array.isArray(injections)
    ? injections.find((item) => item && item.frameId === 0)
    : null;
  if (!mainFrame || mainFrame.error || !mainFrame.result) {
    const detail = mainFrame && mainFrame.error
      ? String(mainFrame.error.message || mainFrame.error)
      : "A página não retornou confirmação do input de arquivos.";
    return { ok: false, reason: detail };
  }
  return mainFrame.result;
}

browser.runtime.onInstalled.addListener(() => { void initializeBackground(true); });
browser.runtime.onStartup.addListener(() => { void initializeBackground(false); });
browser.alarms.onAlarm.addListener((alarm) => {
  if (alarm && alarm.name === SYNC_ALARM) {
    void syncCatalog(true).catch(() => {});
  }
});
browser.runtime.onMessage.addListener((message, sender) => {
  if (!message) return undefined;
  if (message.type === "IA_ROADMAP_SET_FILE_IN_PAGE") {
    return attachGeneratedFileInMainWorld(message, sender).catch((error) => ({
      ok: false,
      reason: error instanceof Error ? error.message : "Falha desconhecida ao anexar o arquivo."
    }));
  }
  if (message.type !== "IA_ROADMAP_LIVE_COMPLETE") return undefined;
  return buildLiveCompletion(message.draft, sender).catch((error) => ({
    ok: false,
    status: "ERROR",
    reason: error instanceof Error ? error.message : "Falha desconhecida ao compor as regras do IA Roadmap."
  }));
});
void ensureSyncAlarm().catch(() => {});
