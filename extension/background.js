import { loadSnapshot } from "./lib/catalog.js";

const SYNC_STATUS_KEY = "iaroadmap.automation.sync.v1";
const SYNC_ALARM = "iaroadmap.catalog.sync";
const SYNC_INTERVAL_MINUTES = 5;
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

browser.runtime.onInstalled.addListener(() => { void initializeBackground(true); });
browser.runtime.onStartup.addListener(() => { void initializeBackground(false); });
browser.alarms.onAlarm.addListener((alarm) => {
  if (alarm && alarm.name === SYNC_ALARM) {
    void syncCatalog(true).catch(() => {});
  }
});
void ensureSyncAlarm().catch(() => {});
