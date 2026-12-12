import test from "node:test";
import assert from "node:assert/strict";
import {
  ENTRY_CACHE_PREFIX,
  SNAPSHOT_KEY,
  getEntryContent,
  loadSnapshot,
  sha256Hex,
  validateCatalog
} from "../lib/catalog.js";

function sampleEntry(overrides = {}) {
  return {
    id: "core.answer-with-evidence",
    entry_version: "0.1.0",
    created_at: "2026-11-29T12:00:00Z",
    type: "prompt",
    title: "Resposta fundamentada em evidências",
    description: "Orienta respostas fundamentadas.",
    category: "core",
    tags: ["evidência"],
    keywords: ["fonte", "fato"],
    purpose: ["response"],
    content_path: "knowledge/entries/prompts/answer-with-evidence.md",
    content_sha256: "a".repeat(64),
    status: "draft",
    language: "pt-BR",
    sources: [],
    limitations: [],
    ...overrides
  };
}

function sampleCatalog(entries = [sampleEntry()]) {
  return {
    schema_version: "1.0",
    catalog_version: "0.1.0",
    published_at: "2026-11-29T12:00:00Z",
    entries
  };
}

function memoryStorage(initial = {}) {
  const values = { ...initial };
  return {
    values,
    async get(key) {
      if (key === null) return { ...values };
      if (Array.isArray(key)) return Object.fromEntries(key.filter((item) => item in values).map((item) => [item, values[item]]));
      return key in values ? { [key]: values[key] } : {};
    },
    async set(update) { Object.assign(values, update); },
    async remove(keys) {
      for (const key of Array.isArray(keys) ? keys : [keys]) delete values[key];
    }
  };
}

test("accepts catalog metadata conforming to the repository contract", () => {
  assert.equal(validateCatalog(sampleCatalog()).entries.length, 1);
});

test("rejects duplicate entry IDs", () => {
  assert.throws(() => validateCatalog(sampleCatalog([sampleEntry(), sampleEntry()])), /duplicado/);
});

test("rejects path traversal and unapproved content paths", () => {
  const entry = sampleEntry({ content_path: "knowledge/entries/prompts/../../secrets.md" });
  assert.throws(() => validateCatalog(sampleCatalog([entry])), /Caminho de conteúdo inválido/);
});

test("rejects a malformed content hash", () => {
  assert.throws(() => validateCatalog(sampleCatalog([sampleEntry({ content_sha256: "xyz" })])), /Hash SHA-256 inválido/);
});

test("returns a recent cached snapshot without network access", async () => {
  const now = 2_000_000;
  const cached = { revision: "b".repeat(40), catalog: sampleCatalog(), fetchedAt: now - 1000, lastAttemptAt: now - 1000 };
  const storage = memoryStorage({ [SNAPSHOT_KEY]: cached });
  const result = await loadSnapshot({ storage: { local: storage } }, {
    now,
    fetchImpl: async () => { throw new Error("network should not be called"); }
  });
  assert.equal(result.source, "cache");
  assert.equal(result.snapshot.revision, cached.revision);
});

test("keeps the last-known-good catalog after a network failure", async () => {
  const cached = { revision: "c".repeat(40), catalog: sampleCatalog(), fetchedAt: 1, lastAttemptAt: 1 };
  const storage = memoryStorage({ [SNAPSHOT_KEY]: cached });
  const result = await loadSnapshot({ storage: { local: storage } }, {
    now: 10_000_000,
    force: true,
    fetchImpl: async () => { throw new Error("offline"); }
  });
  assert.equal(result.source, "cache");
  assert.match(result.warning, /último catálogo armazenado/);
  assert.equal(result.snapshot.revision, cached.revision);
});

test("verifies selected Markdown content before caching it", async () => {
  const content = "# Conteúdo verificado\n";
  const hash = await sha256Hex(content);
  const entry = sampleEntry({ content_sha256: hash });
  const revision = "d".repeat(40);
  const storage = memoryStorage();
  let requests = 0;
  const api = { storage: { local: storage } };
  const fetchImpl = async () => {
    requests += 1;
    return { ok: true, status: 200, async text() { return content; } };
  };

  const first = await getEntryContent(api, { revision }, entry, fetchImpl);
  const second = await getEntryContent(api, { revision }, entry, fetchImpl);
  assert.equal(first.cached, false);
  assert.equal(second.cached, true);
  assert.equal(requests, 1);
  assert.ok(Object.keys(storage.values).some((key) => key.startsWith(ENTRY_CACHE_PREFIX)));
});

test("rejects content with a hash different from the catalog", async () => {
  const entry = sampleEntry();
  await assert.rejects(
    getEntryContent({ storage: { local: memoryStorage() } }, { revision: "e".repeat(40) }, entry, async () => ({
      ok: true,
      status: 200,
      async text() { return "conteúdo alterado"; }
    })),
    /Hash SHA-256 divergente/
  );
});
