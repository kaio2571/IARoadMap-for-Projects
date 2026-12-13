export const REPOSITORY = "kaio2571/IARoadMap-for-Projects";
export const SNAPSHOT_KEY = "iaroadmap.snapshot.v1";
export const ENTRY_CACHE_PREFIX = "iaroadmap.entry.";
export const REFRESH_INTERVAL_MS = 5 * 60 * 1000;

const API_COMMIT_URL = "https://api.github.com/repos/" + REPOSITORY + "/commits/main";
const RAW_BASE = "https://raw.githubusercontent.com/" + REPOSITORY + "/";
const SHA_PATTERN = /^[a-f0-9]{40}$/;
const HASH_PATTERN = /^[a-f0-9]{64}$/;
const VERSION_PATTERN = /^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?$/;
const ENTRY_PATH_PATTERN = /^knowledge\/entries\/(answers|instructions|prompts|procedures|references)\/[a-z0-9_-]+(?:\/[a-z0-9_-]+)*\.md$/;
const ENTRY_TYPES = new Set(["answer", "instruction", "prompt", "procedure", "reference"]);
const ENTRY_STATES = new Set(["draft", "approved", "deprecated", "withdrawn"]);
const PURPOSES = new Set(["response", "reference", "workflow", "instruction", "analysis"]);

export function validateCatalog(catalog) {
  if (!catalog || typeof catalog !== "object" || Array.isArray(catalog)) {
    throw new Error("Catálogo inválido: esperado um objeto JSON.");
  }
  if (catalog.schema_version !== "1.0" || !VERSION_PATTERN.test(String(catalog.catalog_version || ""))) {
    throw new Error("Versão ou schema do catálogo não suportado.");
  }
  if (!Number.isFinite(Date.parse(catalog.published_at))) {
    throw new Error("Data de publicação do catálogo inválida.");
  }
  if (!Array.isArray(catalog.entries) || catalog.entries.length > 500) {
    throw new Error("Lista de entradas inválida ou acima do limite de 500.");
  }

  const ids = new Set();
  for (const entry of catalog.entries) {
    if (!entry || typeof entry !== "object" || Array.isArray(entry)) {
      throw new Error("Entrada de catálogo inválida.");
    }
    if (typeof entry.id !== "string" || !/^[a-z0-9]+([._-][a-z0-9]+)*$/.test(entry.id) || ids.has(entry.id)) {
      throw new Error("ID inválido ou duplicado: " + String(entry.id));
    }
    ids.add(entry.id);
    if (!ENTRY_TYPES.has(entry.type) || !ENTRY_STATES.has(entry.status)) {
      throw new Error("Tipo ou estado inválido na entrada " + entry.id + ".");
    }
    if (typeof entry.title !== "string" || !entry.title.trim() || entry.title.length > 160) {
      throw new Error("Título inválido na entrada " + entry.id + ".");
    }
    if (typeof entry.description !== "string" || entry.description.length > 500) {
      throw new Error("Descrição inválida na entrada " + entry.id + ".");
    }
    if (typeof entry.category !== "string" || !/^[a-z0-9]+([._-][a-z0-9]+)*$/.test(entry.category)) {
      throw new Error("Categoria inválida na entrada " + entry.id + ".");
    }
    if (!Array.isArray(entry.tags) || !Array.isArray(entry.keywords) || !Array.isArray(entry.purpose)) {
      throw new Error("Metadados de pesquisa inválidos na entrada " + entry.id + ".");
    }
    if (!entry.purpose.every((value) => PURPOSES.has(value))) {
      throw new Error("Finalidade inválida na entrada " + entry.id + ".");
    }
    if (typeof entry.content_path !== "string" || !ENTRY_PATH_PATTERN.test(entry.content_path) || entry.content_path.includes("..")) {
      throw new Error("Caminho de conteúdo inválido na entrada " + entry.id + ".");
    }
    if (!HASH_PATTERN.test(String(entry.content_sha256 || ""))) {
      throw new Error("Hash SHA-256 inválido na entrada " + entry.id + ".");
    }
    if (!VERSION_PATTERN.test(String(entry.entry_version || "")) || !Number.isFinite(Date.parse(entry.created_at))) {
      throw new Error("Versão ou data inválida na entrada " + entry.id + ".");
    }
    if (typeof entry.language !== "string" || !/^[a-z]{2,3}(-[A-Z]{2})?$/.test(entry.language)) {
      throw new Error("Idioma inválido na entrada " + entry.id + ".");
    }
    if (!Array.isArray(entry.sources) || !Array.isArray(entry.limitations)) {
      throw new Error("Fontes ou limitações inválidas na entrada " + entry.id + ".");
    }
    if (entry.status === "approved" && !/^\d{4}-\d{2}-\d{2}$/.test(String(entry.verified_at || ""))) {
      throw new Error("Entrada aprovada sem data de verificação: " + entry.id + ".");
    }
  }
  return catalog;
}

export async function sha256Hex(value) {
  const bytes = new TextEncoder().encode(value);
  const digest = await globalThis.crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
}

async function request(url, fetchImpl, accept) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 12000);
  try {
    const response = await fetchImpl(url, {
      signal: controller.signal,
      headers: { Accept: accept || "application/vnd.github+json" }
    });
    if (!response || !response.ok) {
      const status = response ? response.status : "sem resposta";
      throw new Error("Falha HTTP " + status + " ao consultar o catálogo.");
    }
    return response;
  } finally {
    clearTimeout(timer);
  }
}

async function clearOldEntryCache(storage) {
  try {
    const all = await storage.get(null);
    const keys = Object.keys(all || {}).filter((key) => key.startsWith(ENTRY_CACHE_PREFIX));
    if (keys.length) await storage.remove(keys);
  } catch {
    // O cache antigo não pode impedir o uso do novo snapshot íntegro.
  }
}

export async function loadSnapshot(api, options = {}) {
  const fetchImpl = options.fetchImpl || globalThis.fetch;
  const now = Number.isFinite(options.now) ? options.now : Date.now();
  const force = options.force === true;
  const stored = await api.storage.local.get(SNAPSHOT_KEY);
  const cached = stored ? stored[SNAPSHOT_KEY] : null;

  if (cached && cached.catalog && !force && now - Number(cached.lastAttemptAt || 0) < REFRESH_INTERVAL_MS) {
    return { snapshot: cached, source: "cache", warning: cached.lastSyncError || null };
  }

  try {
    const commitResponse = await request(API_COMMIT_URL, fetchImpl, "application/vnd.github+json");
    const commitInfo = await commitResponse.json();
    const revision = commitInfo && commitInfo.sha;
    if (typeof revision !== "string" || !SHA_PATTERN.test(revision)) {
      throw new Error("O GitHub não retornou um SHA de commit válido.");
    }
    const treeSha = commitInfo && commitInfo.commit && commitInfo.commit.tree &&
      commitInfo.commit.tree.sha;
    const verifiedTreeSha = typeof treeSha === "string" && SHA_PATTERN.test(treeSha)
      ? treeSha
      : (cached && cached.revision === revision ? cached.treeSha || null : null);

    if (cached && cached.revision === revision) {
      const refreshed = {
        ...cached,
        treeSha: verifiedTreeSha,
        lastAttemptAt: now,
        lastSyncError: null
      };
      await api.storage.local.set({ [SNAPSHOT_KEY]: refreshed });
      return { snapshot: refreshed, source: "cache", warning: null };
    }

    const catalogUrl = RAW_BASE + revision + "/knowledge/catalog.json";
    const catalogResponse = await request(catalogUrl, fetchImpl, "text/plain");
    const catalog = validateCatalog(await catalogResponse.json());
    const snapshot = {
      revision,
      treeSha: verifiedTreeSha,
      catalog,
      fetchedAt: now,
      lastAttemptAt: now,
      lastSyncError: null
    };

    await api.storage.local.set({ [SNAPSHOT_KEY]: snapshot });
    await clearOldEntryCache(api.storage.local);
    return { snapshot, source: "remote", warning: null };
  } catch (error) {
    const message = error instanceof Error ? error.message : "Falha desconhecida ao atualizar.";
    if (cached && cached.catalog) {
      const fallback = { ...cached, lastAttemptAt: now, lastSyncError: message };
      await api.storage.local.set({ [SNAPSHOT_KEY]: fallback });
      return { snapshot: fallback, source: "cache", warning: "Atualização indisponível; usando o último catálogo armazenado. " + message };
    }
    throw error;
  }
}

export async function getEntryContent(api, snapshot, entry, fetchImpl = globalThis.fetch) {
  if (!snapshot || !SHA_PATTERN.test(String(snapshot.revision || ""))) {
    throw new Error("Snapshot sem revisão Git íntegra.");
  }
  if (!entry || typeof entry.id !== "string" || !ENTRY_PATH_PATTERN.test(String(entry.content_path || ""))) {
    throw new Error("Referência de entrada inválida.");
  }

  const cacheKey = ENTRY_CACHE_PREFIX + snapshot.revision + "." + entry.id;
  const stored = await api.storage.local.get(cacheKey);
  const cached = stored ? stored[cacheKey] : null;
  if (cached && typeof cached.content === "string" && cached.sha256 === entry.content_sha256) {
    const cachedHash = await sha256Hex(cached.content);
    if (cachedHash === entry.content_sha256) return { content: cached.content, sha256: cachedHash, cached: true };
    await api.storage.local.remove(cacheKey);
  }

  const encodedPath = entry.content_path.split("/").map(encodeURIComponent).join("/");
  const url = RAW_BASE + snapshot.revision + "/" + encodedPath;
  const response = await request(url, fetchImpl, "text/plain");
  const content = await response.text();
  const actualHash = await sha256Hex(content);
  if (actualHash !== entry.content_sha256) {
    throw new Error("Hash SHA-256 divergente para " + entry.id + ". O conteúdo foi rejeitado.");
  }

  await api.storage.local.set({
    [cacheKey]: { content, sha256: actualHash, cachedAt: Date.now() }
  });
  return { content, sha256: actualHash, cached: false };
}
