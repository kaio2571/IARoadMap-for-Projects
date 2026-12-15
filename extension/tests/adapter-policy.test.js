import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const manifest = JSON.parse(await readFile(new URL("../manifest.json", import.meta.url), "utf8"));
const adapter = await readFile(new URL("../content/chatgpt-adapter.js", import.meta.url), "utf8");
const popupHtml = await readFile(new URL("../popup.html", import.meta.url), "utf8");
const popupScript = await readFile(new URL("../popup.js", import.meta.url), "utf8");
const background = await readFile(new URL("../background.js", import.meta.url), "utf8");

test("manifest limits page integration to supported ChatGPT hosts and avoids broad permissions", () => {
  assert.deepEqual(manifest.content_scripts[0].matches, [
    "https://chatgpt.com/*",
    "https://chat.openai.com/*"
  ]);
  assert.ok(!manifest.permissions.includes("<all_urls>"));
  assert.ok(!manifest.permissions.includes("clipboardWrite"));
  assert.ok(manifest.permissions.includes("scripting"));
  assert.equal(manifest.commands, undefined);
});

test("popup exposes one action and a non-button download fallback", () => {
  const buttons = popupHtml.match(/<button\b/gi) || [];
  assert.equal(buttons.length, 1);
  assert.match(popupHtml, /id="auto-inject-button"/);
  assert.match(popupHtml, /id="download-context-file"/);
  assert.doesNotMatch(popupHtml, /id="(?:refresh|build|copy|insert)-button"/);
  assert.match(popupScript, /\$\("auto-inject-button"\)\.addEventListener\("click", autoAnalyzeAndInject\)/);
});

test("opening the popup does not read or attach a file to the composer before explicit activation", () => {
  assert.doesNotMatch(popupScript, /await\s+autoAnalyzeAndInject\s*\(/);
  assert.match(popupScript, /type:\s*"IA_ROADMAP_READ_COMPOSER_DRAFT"/);
  assert.match(popupScript, /type:\s*"IA_ROADMAP_ATTACH_CONTEXT_FILE"/);
  assert.match(popupScript, /createContextAttachment\(result\.prompt, taskText\)/);
  assert.doesNotMatch(popupScript, /type:\s*"IA_ROADMAP_REPLACE_COMPOSER_DRAFT"/);
  assert.match(popupScript, /assembleRoadmapAgentContext\(/);
});

test("adapter delegates File construction to the ChatGPT page realm and preserves the typed prompt", () => {
  assert.match(adapter, /input\[type="file"\]/);
  assert.match(adapter, /IA_ROADMAP_SET_FILE_IN_PAGE/);
  assert.match(adapter, /readText\(composer\) !== expectedDraft/);
  assert.match(adapter, /waitForAttachmentPreview\(fileName\)/);
  assert.match(adapter, /function showLiveDownloadFallback/);
  assert.doesNotMatch(adapter, /new DataTransfer\(\)/);
});

test("background validates and assigns the context File in Firefox MAIN world", () => {
  assert.match(background, /IA_ROADMAP_SET_FILE_IN_PAGE/);
  assert.match(background, /browser\.scripting\.executeScript/);
  assert.match(background, /world:\s*"MAIN"/);
  assert.match(background, /sender\.id !== browser\.runtime\.id/);
  assert.match(background, /actualDigest !== digest/);
  assert.match(background, /selectedBeforeEvents/);
});

test("adapter only removes extension-owned context attachments and never submits the prompt", () => {
  assert.match(adapter, /IA-Roadmap-Contexto-\[a-f0-9\]\{16\}\\.md/);
  assert.match(adapter, /removeManagedAttachment\(filename\)/);
  assert.match(adapter, /composerAttachmentRoot\(\)/);
  assert.doesNotMatch(adapter, /sendButton|submitButton|send-button|submit-button|KeyboardEvent\(["']Enter/);
  assert.doesNotMatch(adapter, /conversation-history|chat-history|message-list/);
});

test("adapter accepts file attachment messages only from this extension", () => {
  assert.match(adapter, /sender\.id !== browser\.runtime\.id/);
  assert.match(adapter, /"IA_ROADMAP_ATTACH_CONTEXT_FILE"/);
});

test("catalog synchronization runs in the background without a separate popup action or keyboard shortcut", () => {
  assert.match(background, /browser\.alarms\.onAlarm/);
  assert.match(background, /SYNC_INTERVAL_MINUTES = 5/);
  assert.doesNotMatch(background, /browser\.commands|insertSavedSelection|composeSelectedContext/);
});

test("live completion is debounced, attaches the full indexed Roadmap context, and preserves the message field", () => {
  assert.match(popupHtml, /id="live-completion-enabled"[^>]*checked/);
  assert.match(popupScript, /liveCompletionEnabled: true/);
  assert.match(popupScript, /live-completion-enabled.*addEventListener\("change"/s);
  assert.match(adapter, /LIVE_DEBOUNCE_MS = 2200/);
  assert.match(adapter, /IA_ROADMAP_LIVE_COMPLETE/);
  assert.match(adapter, /IA_ROADMAP_ATTACH_CONTEXT_FILE/);
  assert.match(adapter, /caretIsAtEnd\(target\)/);
  assert.match(adapter, /browser\.storage\.onChanged\.addListener\(onSettingsChanged\)/);
  assert.match(background, /includeAllIndexedDocuments: true/);
  assert.match(background, /createContextAttachment\(assembled\.prompt, taskText\)/);
  assert.match(background, /fileContent:\s*attachment\.content/);
  assert.doesNotMatch(background, /wrapLiveContext/);
});

test("attachment budgets stay below ChatGPT's documented text-file token ceiling", async () => {
  const helper = await readFile(new URL("../lib/context-attachment.js", import.meta.url), "utf8");
  const assembler = await readFile(new URL("../agent/prompt-assembler.js", import.meta.url), "utf8");
  assert.match(helper, /MAX_CONTEXT_ATTACHMENT_CHARACTERS = 2_000_000/);
  assert.match(helper, /MAX_ATTACHMENT|10 \* 1024 \* 1024/);
  assert.match(assembler, /maximum > 2000000/);
});


test("general fallback covers short drafts, model failures, classifier abstention, and unavailable main context", async () => {
  const policy = await readFile(new URL("../agent/general-fallback-policy.md", import.meta.url), "utf8");
  assert.ok(policy.includes("**Versão do resumo:** 1.0.0"));
  assert.ok(background.includes('browser.runtime.getURL("agent/general-fallback-policy.md")'));
  assert.ok(background.includes('return buildGeneralFallback(taskText, "INCOMPLETE_PROMPT");'));
  assert.ok(background.includes('return buildGeneralFallback(taskText, "MODEL_UNAVAILABLE");'));
  assert.ok(background.includes('return buildGeneralFallback(taskText, "CLASSIFIER_ABSTAIN");'));
  assert.ok(background.includes('return buildGeneralFallback(taskText, "MAIN_CONTEXT_UNAVAILABLE");'));
  assert.ok(background.includes('contextMode: "GENERAL_FALLBACK"'));
  assert.ok(!background.includes('status: "ABSTAIN"'));
  assert.ok(background.includes("{ includeAllIndexedDocuments: true }"));
});

test("every nonempty draft reaches the debounced flow, including short or incomplete text", () => {
  assert.ok(!adapter.includes("MIN_TASK_CHARACTERS"));
  assert.ok(adapter.includes("if (!taskText.trim())"));
  assert.ok(adapter.includes("LIVE_DEBOUNCE_MS = 2200"));
  assert.ok(adapter.includes("IA_ROADMAP_LIVE_COMPLETE"));
  assert.ok(adapter.includes('reply.contextMode === "GENERAL_FALLBACK"'));
});

test("remote content is fetched only from GitHub origins declared in the manifest", () => {
  assert.ok(manifest.host_permissions.includes("https://api.github.com/*"));
  assert.ok(manifest.host_permissions.includes("https://raw.githubusercontent.com/*"));
  assert.ok(!manifest.host_permissions.some((host) => host.includes("*://*")));
});


test("general fallback covers short drafts, model failures, classifier abstention, and unavailable main context", async () => {
  const policy = await readFile(new URL("../agent/general-fallback-policy.md", import.meta.url), "utf8");
  assert.match(policy, /Versão do resumo:\\*\\* 1\\.0\\.0/);
  assert.match(background, /agent\\/general-fallback-policy\\.md/);
  assert.match(background, /taskText\\.length < 12[\\s\\S]*INCOMPLETE_PROMPT/);
  assert.match(background, /MODEL_UNAVAILABLE/);
  assert.match(background, /CLASSIFIER_ABSTAIN/);
  assert.match(background, /MAIN_CONTEXT_UNAVAILABLE/);
  assert.match(background, /contextMode: "GENERAL_FALLBACK"/);
  assert.doesNotMatch(background, /status: "ABSTAIN"/);
  assert.match(background, /assembleRoadmapAgentContext\\([\\s\\S]*includeAllIndexedDocuments: true/);
});

test("every nonempty draft reaches the debounced flow, including short or incomplete text", () => {
  assert.doesNotMatch(adapter, /MIN_TASK_CHARACTERS/);
  assert.match(adapter, /if \\(!taskText\\.trim\\(\\)\\)/);
  assert.match(adapter, /LIVE_DEBOUNCE_MS = 2200/);
  assert.match(adapter, /IA_ROADMAP_LIVE_COMPLETE/);
  assert.match(adapter, /reply\\.contextMode === "GENERAL_FALLBACK"/);
});
