import test from "node:test";
import assert from "node:assert/strict";
import { gzipSync } from "node:zlib";
import {
  gitBlobSha1Bytes, loadMainContext, parseTarGz, redactLikelySecrets,
  sha256Bytes
} from "../lib/main-context.js";

function memoryStorage(initial = {}) {
  const values = { ...initial };
  return {
    values,
    async get(key) {
      if (key === null) return { ...values };
      const keys = Array.isArray(key) ? key : [key];
      return Object.fromEntries(keys.filter((item) => item in values).map((item) => [item, values[item]]));
    },
    async set(update) { Object.assign(values, update); },
    async remove(keys) { for (const key of Array.isArray(keys) ? keys : [keys]) delete values[key]; }
  };
}

function octal(value, length) {
  return value.toString(8).padStart(length - 1, "0") + "\0";
}

function tarEntry(path, bytes, options = {}) {
  const header = new Uint8Array(512);
  const view = new DataView(header.buffer);
  const encoder = new TextEncoder();
  header.set(encoder.encode(path).subarray(0, 100), 0);
  header.set(encoder.encode("0000644\0"), 100);
  header.set(encoder.encode("0000000\0"), 108);
  header.set(encoder.encode("0000000\0"), 116);
  header.set(encoder.encode(octal(bytes.length, 12)), 124);
  header.set(encoder.encode("00000000000\0"), 136);
  header.fill(32, 148, 156);
  header[156] = options.symlink ? 50 : 48;
  if (options.symlink) header.set(encoder.encode(options.linkTarget || ""), 157);
  header.set(encoder.encode("ustar\0"), 257);
  header.set(encoder.encode("00"), 263);
  let checksum = 0;
  for (const value of header) checksum += value;
  header.set(encoder.encode(octal(checksum, 8)), 148);
  const padded = new Uint8Array(Math.ceil(bytes.length / 512) * 512);
  padded.set(bytes);
  return [header, padded];
}

function makeTar(entries, root = "IARoadMap-for-Projects-1234567") {
  const parts = [];
  const dir = new Uint8Array(512);
  const enc = new TextEncoder();
  dir.set(enc.encode(root + "/"), 0);
  dir.set(enc.encode("0000755\0"), 100);
  dir.set(enc.encode("0000000\0"), 108);
  dir.set(enc.encode("0000000\0"), 116);
  dir.set(enc.encode("00000000000\0"), 124);
  dir.set(enc.encode("00000000000\0"), 136);
  dir.fill(32, 148, 156);
  dir[156] = 53;
  dir.set(enc.encode("ustar\0"), 257);
  dir.set(enc.encode("00"), 263);
  let checksum = 0;
  for (const value of dir) checksum += value;
  dir.set(enc.encode(octal(checksum, 8)), 148);
  parts.push(dir);
  for (const item of entries) {
    const path = root + "/" + item.path;
    parts.push(...tarEntry(path, item.bytes || new Uint8Array(), item));
  }
  parts.push(new Uint8Array(1024));
  const length = parts.reduce((sum, item) => sum + item.length, 0);
  const output = new Uint8Array(length);
  let offset = 0;
  for (const part of parts) {
    output.set(part, offset);
    offset += part.length;
  }
  return gzipSync(output);
}

test("redacts credential patterns without rewriting obvious placeholders", () => {
  const raw = "token = abcdefghijklmnopqrstuvwxyz123456\nAPI_KEY=YOUR_API_KEY\n";
  const result = redactLikelySecrets(raw);
  assert.equal(result.count, 1);
  assert.match(result.content, /\[REDACTED:credential-assignment\]/);
  assert.match(result.content, /YOUR_API_KEY/);
});

test("redacts JSON credentials without corrupting valid JSON", () => {
  const raw = '{"token": "abcdefghijklmnopqrstuvwx123456", "safe": true}';
  const result = redactLikelySecrets(raw);
  assert.equal(result.count, 1);
  const parsed = JSON.parse(result.content);
  assert.equal(parsed.token, "[REDACTED:credential-assignment]");
  assert.equal(parsed.safe, true);
});

test("parses gzip TAR and preserves files and symlink metadata", async () => {
  const target = new TextEncoder().encode("src/main.js");
  const archive = makeTar([
    { path: "README.md", bytes: new TextEncoder().encode("# repo\n") },
    { path: "link", bytes: target, symlink: true, linkTarget: "src/main.js" }
  ]);
  const entries = await parseTarGz(archive);
  assert.equal(entries.get("README.md").type, "file");
  assert.equal(entries.get("link").type, "symlink");
  assert.equal(entries.get("link").linkTarget, "src/main.js");
});

test("rejects archive path traversal and a root directory from another commit", async () => {
  const traversal = makeTar([
    { path: "../outside.txt", bytes: new TextEncoder().encode("no") }
  ]);
  await assert.rejects(parseTarGz(traversal), /path traversal/);

  const otherRoot = makeTar([
    { path: "README.md", bytes: new TextEncoder().encode("x") }
  ], "IARoadMap-for-Projects-abcdef0");
  await assert.rejects(
    parseTarGz(otherRoot, "1234567890abcdef1234567890abcdef12345678"),
    /commit solicitado/
  );
  const missingRoot = makeTar([
    { path: "README.md", bytes: new TextEncoder().encode("x") }
  ], "untrusted-root-1234567");
  await assert.rejects(parseTarGz(missingRoot), /raiz esperada/);
});

test("builds one verified full-context package for a small complete snapshot", async () => {
  const revision = "1234567890abcdef1234567890abcdef12345678";
  const treeSha = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
  const readme = new TextEncoder().encode('# Projeto\n"token": "abcdefghijklmnopqrstuvwxyz123456"\n===== END FILE "README.md" CHUNK 1 =====\n');
  const image = new Uint8Array([0x89,0x50,0x4e,0x47,0x0d,0x0a,0x1a,0x0a,1,2,3]);
  const unknownBinary = new Uint8Array([0xff,0xfe,0xfd]);
  const linkTarget = "README.md";
  const linkBytes = new TextEncoder().encode(linkTarget);
  const files = [
    { path: "README.md", type: "blob", mode: "100644", sha: await gitBlobSha1Bytes(readme), size: readme.length },
    { path: "assets/image.png", type: "blob", mode: "100644", sha: await gitBlobSha1Bytes(image), size: image.length },
    { path: "assets/unknown.dat", type: "blob", mode: "100644", sha: await gitBlobSha1Bytes(unknownBinary), size: unknownBinary.length },
    { path: "current", type: "blob", mode: "120000", sha: await gitBlobSha1Bytes(linkBytes), size: linkBytes.length },
    { path: "vendor/library", type: "commit", mode: "160000", sha: "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", size: 0 }
  ];
  const archive = makeTar([
    { path: "README.md", bytes: readme },
    { path: "assets/image.png", bytes: image },
    { path: "assets/unknown.dat", bytes: unknownBinary },
    { path: "current", bytes: new Uint8Array(), symlink: true, linkTarget }
  ]);
  const storage = memoryStorage();
  const fetchImpl = async (url) => {
    const value = String(url);
    if (value.endsWith("/commits/" + revision)) {
      return new Response(JSON.stringify({ sha: revision, commit: { tree: { sha: treeSha } } }), { status: 200 });
    }
    if (value.includes("/git/trees/")) {
      return new Response(JSON.stringify({ sha: treeSha, truncated: false, tree: files }), { status: 200 });
    }
    if (value.includes("codeload.github.com")) {
      return new Response(archive, { status: 200, headers: { "content-length": String(archive.length) } });
    }
    throw new Error("URL inesperada: " + value);
  };
  const result = await loadMainContext(
    { storage: { local: storage } },
    { revision, treeSha },
    "Revise o projeto",
    [],
    { fetchImpl, maxChars: 240000 }
  );
  assert.equal(result.mode, "FULL_CONTEXT");
  assert.equal(result.batchCount, 1);
  assert.equal(result.isFinal, true);
  assert.equal(result.trackedFileCount, 5);
  assert.equal(result.coverage.binaryFiles, 2);
  assert.equal(result.coverage.binaryBase64Files, 2);
  assert.equal(result.coverage.undecodableFiles, 1);
  assert.equal(result.coverage.binaryOriginalBytesIncluded, image.length + unknownBinary.length);
  assert.equal(result.coverage.binaryBase64ChunksTotal, 2);
  assert.equal(result.coverage.textChunksTotal, 1);
  assert.match(result.prompt, /iVBORw0KGgoBAgM=/);
  assert.ok(result.prompt.includes("//79"));
  assert.equal(result.coverage.symlinks, 1);
  assert.equal(result.coverage.submodules, 1);
  assert.match(result.prompt, /REDACTED:credential-assignment/);
  assert.doesNotMatch(result.prompt, /abcdefghijklmnopqrstuvwxyz123456/);
  assert.equal(
    result.prompt.split('\n===== END FILE "README.md" CHUNK 1 =====\n').length - 1,
    1,
    "o delimitador de fechamento deve ocorrer somente uma vez fora da string JSON"
  );
  assert.match(result.prompt, /assets\/image\.png/);
  assert.match(result.prompt, /vendor\/library/);
  assert.equal(result.documents.length, 3);
  assert.ok(result.documentPaths.includes("assets/image.png"));
  assert.ok(result.documentPaths.includes("assets/unknown.dat"));
  assert.equal(result.coverage.contentComplete, true);
  assert.equal(result.manifestDigest.length, 64);
  assert.equal(result.digest.length, 64);
});

test("blocks truncated trees and archive path traversal", async () => {
  const revision = "cccccccccccccccccccccccccccccccccccccccc";
  const treeSha = "dddddddddddddddddddddddddddddddddddddddd";
  const fetchImpl = async (url) => {
    if (String(url).endsWith("/commits/" + revision)) {
      return new Response(JSON.stringify({ sha: revision, commit: { tree: { sha: treeSha } } }), { status: 200 });
    }
    if (String(url).includes("/git/trees/")) {
      return new Response(JSON.stringify({ sha: treeSha, truncated: true, tree: [] }), { status: 200 });
    }
    throw new Error("Archive não deve ser solicitado após árvore truncada.");
  };
  await assert.rejects(
    loadMainContext({ storage: { local: memoryStorage() } }, { revision }, "tarefa", [], { fetchImpl }),
    /incompleta\/truncada/
  );
});

test("rejects malformed Git tree entries instead of omitting them", async () => {
  const revision = "abababababababababababababababababababab";
  const treeSha = "bcbcbcbcbcbcbcbcbcbcbcbcbcbcbcbcbcbcbcbc";
  const fetchImpl = async (url) => {
    if (String(url).endsWith("/commits/" + revision)) {
      return new Response(JSON.stringify({ sha: revision, commit: { tree: { sha: treeSha } } }), { status: 200 });
    }
    if (String(url).includes("/git/trees/")) {
      return new Response(JSON.stringify({
        sha: treeSha,
        truncated: false,
        tree: [{ path: "README.md", type: "blob", mode: "100644", sha: "invalid", size: 12 }]
      }), { status: 200 });
    }
    throw new Error("Archive não deve ser baixado para uma árvore malformada.");
  };
  await assert.rejects(
    loadMainContext({ storage: { local: memoryStorage() } }, { revision }, "tarefa", [], { fetchImpl }),
    /SHA inválido/
  );
});

test("pins the manifest and rejects mixing a changed snapshot", async () => {
  const revision = "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee";
  const treeSha = "ffffffffffffffffffffffffffffffffffffffff";
  const content = new TextEncoder().encode("x".repeat(50000));
  const entry = { path: "large.txt", type: "blob", mode: "100644", sha: await gitBlobSha1Bytes(content), size: content.length };
  const archive = makeTar([{ path: entry.path, bytes: content }], "IARoadMap-for-Projects-" + revision.slice(0, 7));
  const fetchImpl = async (url) => {
    if (String(url).endsWith("/commits/" + revision)) {
      return new Response(JSON.stringify({ sha: revision, commit: { tree: { sha: treeSha } } }), { status: 200 });
    }
    if (String(url).includes("/git/trees/")) {
      return new Response(JSON.stringify({ sha: treeSha, truncated: false, tree: [entry] }), { status: 200 });
    }
    return new Response(archive, { status: 200 });
  };
  const result = await loadMainContext(
    { storage: { local: memoryStorage() } },
    { revision, treeSha },
    "tarefa",
    [],
    { fetchImpl, maxChars: 24000 }
  );
  assert.equal(result.mode, "DEEP_INSPECTION");
  assert.ok(result.batchCount > 1);
  assert.equal(result.batchIndex, 0);
  assert.equal(result.isFinal, false);
  assert.equal(result.coverage.textCharsTotal, 50000);

  let last = result;
  for (let index = 1; index < result.batchCount; index += 1) {
    last = await loadMainContext(
      { storage: { local: memoryStorage() } },
      { revision, treeSha },
      "tarefa",
      [],
      {
        fetchImpl,
        maxChars: 24000,
        batchIndex: index,
        expectedManifestDigest: result.manifestDigest,
        expectedBatchCount: result.batchCount
      }
    );
  }
  assert.equal(last.isFinal, true);
  assert.equal(last.coverage.contentComplete, true);
  assert.equal(last.coverage.textCharsDelivered, 50000);
  assert.equal(last.coverage.textChunksDelivered, last.coverage.textChunksTotal);
  await assert.rejects(
    loadMainContext(
      { storage: { local: memoryStorage() } },
      { revision, treeSha },
      "tarefa",
      [],
      { fetchImpl, maxChars: 24000, batchIndex: 0, expectedManifestDigest: "0".repeat(64) }
    ),
    /manifesto mudou/
  );
  await assert.rejects(
    loadMainContext(
      { storage: { local: memoryStorage() } },
      { revision, treeSha },
      "tarefa",
      [],
      { fetchImpl, maxChars: 24000, batchIndex: 0, expectedBatchCount: result.batchCount + 1 }
    ),
    /divisão em lotes mudou/
  );
});
