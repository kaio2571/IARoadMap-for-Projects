import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const manifest = JSON.parse(await readFile(new URL("../manifest.json", import.meta.url), "utf8"));
const adapter = await readFile(new URL("../content/chatgpt-adapter.js", import.meta.url), "utf8");

test("manifest limits page integration to ChatGPT hosts", () => {
  assert.deepEqual(manifest.content_scripts[0].matches, [
    "https://chatgpt.com/*",
    "https://chat.openai.com/*"
  ]);
  assert.ok(!manifest.permissions.includes("<all_urls>"));
});

test("adapter does not implement automatic message submission", () => {
  assert.doesNotMatch(adapter, /sendButton|submitButton|\.click\(\)|KeyboardEvent\(["']Enter/);
  assert.match(adapter, /IA_ROADMAP_INSERT_CONTEXT/);
  assert.match(adapter, /verified: true/);
});

test("adapter accepts only messages from this extension", () => {
  assert.match(adapter, /sender\.id !== browser\.runtime\.id/);
});

test("remote content is fetched only from GitHub origins declared in the manifest", () => {
  assert.ok(manifest.host_permissions.includes("https://api.github.com/*"));
  assert.ok(manifest.host_permissions.includes("https://raw.githubusercontent.com/*"));
  assert.ok(!manifest.host_permissions.some((host) => host.includes("*://*")));
});
