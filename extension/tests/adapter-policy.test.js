import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const manifest = JSON.parse(await readFile(new URL("../manifest.json", import.meta.url), "utf8"));
const adapter = await readFile(new URL("../content/chatgpt-adapter.js", import.meta.url), "utf8");
const popupHtml = await readFile(new URL("../popup.html", import.meta.url), "utf8");
const popupScript = await readFile(new URL("../popup.js", import.meta.url), "utf8");
const background = await readFile(new URL("../background.js", import.meta.url), "utf8");

test("manifest limits page integration to supported ChatGPT hosts and avoids unused permissions", () => {
  assert.deepEqual(manifest.content_scripts[0].matches, [
    "https://chatgpt.com/*",
    "https://chat.openai.com/*"
  ]);
  assert.ok(!manifest.permissions.includes("<all_urls>"));
  assert.ok(!manifest.permissions.includes("clipboardWrite"));
  assert.equal(manifest.commands, undefined);
});

test("popup exposes exactly one action button for the complete workflow", () => {
  const buttons = popupHtml.match(/<button\b/gi) || [];
  assert.equal(buttons.length, 1);
  assert.match(popupHtml, /id="auto-inject-button"/);
  assert.doesNotMatch(popupHtml, /id="(?:refresh|build|copy|insert)-button"/);
  assert.match(popupScript, /\$\("auto-inject-button"\)\.addEventListener\("click", autoAnalyzeAndInject\)/);
});

test("opening the popup does not read or replace the composer before explicit activation", () => {
  assert.doesNotMatch(popupScript, /await\s+autoAnalyzeAndInject\s*\(/);
  assert.match(popupScript, /type:\s*"IA_ROADMAP_READ_COMPOSER_DRAFT"/);
  assert.match(popupScript, /type:\s*"IA_ROADMAP_REPLACE_COMPOSER_DRAFT"/);
  assert.match(popupScript, /composeSelectedContext\(/);
  assert.match(popupScript, /assembleRoadmapAgentContext\(/);
});

test("adapter only reads and replaces the current draft; it never submits", () => {
  assert.doesNotMatch(adapter, /sendButton|submitButton|\.click\(\)|KeyboardEvent\(["']Enter/);
  assert.doesNotMatch(adapter, /IA_ROADMAP_INSERT_CONTEXT/);
  assert.match(adapter, /IA_ROADMAP_READ_COMPOSER_DRAFT/);
  assert.match(adapter, /IA_ROADMAP_REPLACE_COMPOSER_DRAFT/);
  assert.match(adapter, /verified: true/);
  assert.match(adapter, /readText\(composer\) !== expectedDraft/);
});

test("adapter restaura o rascunho original quando a substituição falha e evita sobrescrever edição concorrente", () => {
  assert.match(adapter, /async function restoreOriginalDraft/);
  assert.match(adapter, /mutationStarted: false/);
  assert.match(adapter, /restored,/);
  assert.match(adapter, /rascunho original foi restaurado/);
  assert.match(adapter, /não foi feita outra escrita/);
});

test("adapter accepts messages only from this extension", () => {
  assert.match(adapter, /sender\.id !== browser\.runtime\.id/);
});

test("catalog synchronization runs in the background without a separate popup action or keyboard shortcut", () => {
  assert.match(background, /browser\.alarms\.onAlarm/);
  assert.match(background, /SYNC_INTERVAL_MINUTES = 5/);
  assert.doesNotMatch(background, /browser\.commands|insertSavedSelection|composeSelectedContext/);
});


test("live completion is debounced, opt-out aware, and never submits or reads conversation history", () => {
  assert.match(popupHtml, /id="live-completion-enabled"[^>]*checked/);
  assert.match(popupScript, /liveCompletionEnabled: true/);
  assert.match(popupScript, /live-completion-enabled.*addEventListener\("change"/s);
  assert.match(adapter, /LIVE_DEBOUNCE_MS = 900/);
  assert.match(adapter, /IA_ROADMAP_LIVE_COMPLETE/);
  assert.match(adapter, /caretIsAtEnd\(target\)/);
  assert.match(adapter, /browser\.storage\.onChanged\.addListener\(onSettingsChanged\)/);
  assert.match(background, /includeAllIndexedDocuments: false/);
  assert.match(background, /IA_ROADMAP_LIVE_COMPLETE/);
  assert.doesNotMatch(adapter, /sendButton|submitButton|\.click\(\)|KeyboardEvent\(["']Enter/);
  assert.doesNotMatch(adapter, /conversation-history|chat-history|message-list/);
});

test("remote content is fetched only from GitHub origins declared in the manifest", () => {
  assert.ok(manifest.host_permissions.includes("https://api.github.com/*"));
  assert.ok(manifest.host_permissions.includes("https://raw.githubusercontent.com/*"));
  assert.ok(!manifest.host_permissions.some((host) => host.includes("*://*")));
});
