(() => {
  "use strict";

  const SUPPORTED_HOSTS = new Set(["chatgpt.com", "chat.openai.com"]);
  const MAX_CONTEXT_CHARACTERS = 600000;
  const SETTINGS_KEY = "iaroadmap.settings.v1";
  const LIVE_CONTEXT_BEGIN = "[[IA_ROADMAP_LIVE_CONTEXT_BEGIN]]";
  const LIVE_CONTEXT_END = "[[IA_ROADMAP_LIVE_CONTEXT_END]]";
  const TASK_BEGIN_MARKER = "[[IA_ROADMAP_USER_TASK_BEGIN]]";
  const TASK_END_MARKER = "[[IA_ROADMAP_USER_TASK_END]]";
  const LIVE_DEBOUNCE_MS = 900;
  const MIN_TASK_CHARACTERS = 12;

  let liveCompletionEnabled = false;
  let liveSettingsLoaded = false;
  let liveCompletionTimer = null;
  let liveRequestId = 0;
  let lastProcessedTask = null;
  let applyingLiveCompletion = false;

  function normalizeForVerification(value) {
    return String(value || "").replace(/\s+/g, " ").trim();
  }

  function isVisible(element) {
    if (!element || !element.isConnected) return false;
    const rect = element.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return false;
    const style = window.getComputedStyle(element);
    return style.visibility !== "hidden" && style.display !== "none";
  }

  function isEditable(element) {
    if (!isVisible(element) || element.disabled || element.readOnly) return false;
    const tag = element.tagName ? element.tagName.toLowerCase() : "";
    return tag === "textarea" || element.isContentEditable === true;
  }

  function findComposer() {
    const selectors = [
      "#prompt-textarea",
      '[data-testid="prompt-textarea"]',
      'div[contenteditable="true"][role="textbox"]',
      '[contenteditable="true"][data-placeholder]',
      "textarea[placeholder]"
    ];

    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (isEditable(element)) return element;
    }

    const candidates = document.querySelectorAll('textarea, [contenteditable="true"]');
    for (const element of candidates) {
      if (isEditable(element)) return element;
    }
    return null;
  }

  function readText(element) {
    if (typeof element.value === "string") return element.value;
    return element.innerText || element.textContent || "";
  }

  function readComposerDraft() {
    if (!SUPPORTED_HOSTS.has(window.location.hostname) || window.location.protocol !== "https:") {
      return { ok: false, reason: "Esta página não é um destino permitido." };
    }
    const composer = findComposer();
    if (!composer) {
      return { ok: false, reason: "Campo de mensagem não detectado. Recarregue a aba do ChatGPT." };
    }
    const text = readText(composer);
    if (text.length > MAX_CONTEXT_CHARACTERS) {
      return { ok: false, reason: "O texto do composer excede o limite de 600.000 caracteres." };
    }
    if (!text.trim()) {
      return { ok: false, reason: "Escreva sua solicitação no campo de mensagem antes de acionar o injetor." };
    }
    return { ok: true, text };
  }

  function replaceTextareaValue(element, text) {
    const descriptor = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value");
    if (!descriptor || typeof descriptor.set !== "function") {
      throw new Error("O editor de texto não disponibiliza o setter esperado.");
    }
    descriptor.set.call(element, text);
    element.setSelectionRange(text.length, text.length);
    element.dispatchEvent(new InputEvent("input", {
      bubbles: true,
      inputType: "insertReplacementText",
      data: text
    }));
    element.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function replaceContentEditable(element, text) {
    element.focus();
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(element);
    if (selection) {
      selection.removeAllRanges();
      selection.addRange(range);
    }

    const inserted = Boolean(
      selection &&
      typeof document.execCommand === "function" &&
      document.execCommand("insertText", false, text)
    );

    if (!inserted) {
      const fallbackRange = document.createRange();
      fallbackRange.selectNodeContents(element);
      fallbackRange.deleteContents();
      const node = document.createTextNode(text);
      fallbackRange.insertNode(node);
      fallbackRange.setStartAfter(node);
      fallbackRange.collapse(true);
      if (selection) {
        selection.removeAllRanges();
        selection.addRange(fallbackRange);
      }
    }

    element.dispatchEvent(new InputEvent("input", {
      bubbles: true,
      inputType: "insertReplacementText",
      data: text
    }));
  }

  async function sha256Hex(value) {
    const bytes = new TextEncoder().encode(value);
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
  }

  function setComposerText(composer, text) {
    if (composer.tagName && composer.tagName.toLowerCase() === "textarea") {
      replaceTextareaValue(composer, text);
    } else {
      replaceContentEditable(composer, text);
    }
  }

  function sameComposerText(actual, expected) {
    return actual === expected ||
      normalizeForVerification(actual) === normalizeForVerification(expected);
  }

  async function restoreOriginalDraft(composer, expectedDraft, replacementText) {
    if (!composer.isConnected) return false;
    const current = readText(composer);
    if (sameComposerText(current, expectedDraft)) return true;
    if (!sameComposerText(current, replacementText)) return false;

    const wasApplying = applyingLiveCompletion;
    applyingLiveCompletion = true;
    try {
      setComposerText(composer, expectedDraft);
    } finally {
      applyingLiveCompletion = wasApplying;
    }
    await new Promise((resolve) => requestAnimationFrame(() => resolve()));
    return sameComposerText(readText(composer), expectedDraft);
  }

  async function replaceComposerDraft(expectedDraft, text, digest) {
    const unchangedFailure = (reason) => ({
      ok: false,
      mutationStarted: false,
      restored: true,
      reason
    });
    if (!SUPPORTED_HOSTS.has(window.location.hostname) || window.location.protocol !== "https:") {
      return unchangedFailure("Esta página não é um destino permitido.");
    }
    if (typeof expectedDraft !== "string" || !expectedDraft.trim()) {
      return unchangedFailure("A solicitação original está vazia ou inválida.");
    }
    if (typeof text !== "string" || !text.trim() || text.length > MAX_CONTEXT_CHARACTERS) {
      return unchangedFailure("O pacote está vazio ou excede o limite de 60.000 caracteres.");
    }
    if (typeof digest !== "string" || !/^[a-f0-9]{64}$/.test(digest) || await sha256Hex(text) !== digest) {
      return unchangedFailure("A integridade do pacote não pôde ser confirmada.");
    }

    const composer = findComposer();
    if (!composer) {
      return unchangedFailure("Campo de mensagem não detectado. Use a prévia para copiar manualmente.");
    }
    if (readText(composer) !== expectedDraft) {
      return unchangedFailure("O texto do prompt mudou durante a análise. Nada foi substituído; clique novamente para reanalisar.");
    }

    try {
      const wasApplying = applyingLiveCompletion;
      applyingLiveCompletion = true;
      try {
        setComposerText(composer, text);
      } finally {
        applyingLiveCompletion = wasApplying;
      }
      await new Promise((resolve) => requestAnimationFrame(() => resolve()));
      if (sameComposerText(readText(composer), text)) {
        return { ok: true, digest, verified: true, mutationStarted: true, restored: false };
      }

      const restored = await restoreOriginalDraft(composer, expectedDraft, text);
      return {
        ok: false,
        mutationStarted: true,
        restored,
        reason: restored
          ? "A substituição não foi verificada; o rascunho original foi restaurado."
          : "A verificação falhou e o composer divergiu do texto esperado. Para não sobrescrever uma edição concorrente, não foi feita outra escrita; confira o rascunho."
      };
    } catch (error) {
      let restored = false;
      try {
        restored = await restoreOriginalDraft(composer, expectedDraft, text);
      } catch {
        restored = false;
      }
      return {
        ok: false,
        mutationStarted: true,
        restored,
        reason: (error instanceof Error ? error.message : "O editor rejeitou a substituição.") +
          (restored
            ? " O rascunho original foi restaurado."
            : " A restauração não pôde ser confirmada; confira o composer antes de continuar.")
      };
    }
  }

  if (typeof browser === "undefined" || !browser.runtime || !browser.runtime.onMessage) return;


  function hasLiveContext(value) {
    const source = String(value || "");
    const begin = source.indexOf(LIVE_CONTEXT_BEGIN);
    return begin >= 0 &&
      source.indexOf(LIVE_CONTEXT_END, begin + LIVE_CONTEXT_BEGIN.length) >= 0;
  }

  function extractTaskTextFromDraft(value) {
    const source = String(value || "").trim();
    const begin = source.lastIndexOf(TASK_BEGIN_MARKER);
    if (begin < 0) return hasLiveContext(source) ? "" : source;
    const contentStart = begin + TASK_BEGIN_MARKER.length;
    const end = source.indexOf(TASK_END_MARKER, contentStart);
    if (end < 0) return hasLiveContext(source) ? "" : source;
    const currentTask = source.slice(contentStart, end).trim();
    const appended = source.slice(end + TASK_END_MARKER.length).trim();
    return [currentTask, appended].filter(Boolean).join("\n\n").trim();
  }

  function caretIsAtEnd(element) {
    if (element && typeof element.value === "string") {
      return element.selectionStart === element.value.length &&
        element.selectionEnd === element.value.length;
    }
    const selection = window.getSelection();
    if (!selection || !selection.isCollapsed || !selection.focusNode ||
        !element.contains(selection.focusNode)) return false;
    const focus = document.createRange();
    focus.setStart(selection.focusNode, selection.focusOffset);
    focus.collapse(true);
    const end = document.createRange();
    end.selectNodeContents(element);
    end.collapse(false);
    return focus.compareBoundaryPoints(Range.START_TO_START, end) === 0;
  }

  async function restoreManagedContext(expectedDraft, taskText) {
    if (!hasLiveContext(expectedDraft)) return false;
    const composer = findComposer();
    if (!composer || readText(composer) !== expectedDraft) return false;
    const restoredText = String(taskText || "").trim();
    const wasApplying = applyingLiveCompletion;
    applyingLiveCompletion = true;
    try {
      setComposerText(composer, restoredText);
      await new Promise((resolve) => requestAnimationFrame(() => resolve()));
      const restored = sameComposerText(readText(composer), restoredText);
      if (restored) lastProcessedTask = restoredText;
      return restored;
    } catch {
      return false;
    } finally {
      applyingLiveCompletion = wasApplying;
    }
  }

  async function runLiveCompletion(composer, expectedDraft, taskText, requestId) {
    if (requestId !== liveRequestId || !liveCompletionEnabled || applyingLiveCompletion) return;
    if (!composer || !composer.isConnected || readText(composer) !== expectedDraft) return;

    try {
      const reply = await browser.runtime.sendMessage({
        type: "IA_ROADMAP_LIVE_COMPLETE",
        draft: expectedDraft
      });
      if (requestId !== liveRequestId || !liveCompletionEnabled) return;

      const currentComposer = findComposer();
      if (!currentComposer || currentComposer !== composer ||
          readText(currentComposer) !== expectedDraft) return;

      if (!reply || reply.ok !== true || reply.status === "ERROR" ||
          reply.status === "REJECTED") {
        if (hasLiveContext(expectedDraft)) {
          await restoreManagedContext(expectedDraft, taskText);
        }
        return;
      }

      if (reply.status === "READY" && typeof reply.text === "string" &&
          typeof reply.digest === "string" && reply.taskText === taskText) {
        const result = await replaceComposerDraft(expectedDraft, reply.text, reply.digest);
        if (result.ok === true && result.verified === true) {
          lastProcessedTask = taskText;
        } else if (readText(composer) !== expectedDraft) {
          scheduleLiveCompletion(composer);
        } else {
          lastProcessedTask = taskText;
        }
        return;
      }

      if (reply.status === "ABSTAIN" || reply.status === "TOO_SHORT" ||
          reply.status === "DISABLED") {
        if (hasLiveContext(expectedDraft)) {
          await restoreManagedContext(expectedDraft, reply.taskText || taskText);
        } else {
          lastProcessedTask = taskText;
        }
      }
    } catch {
      if (requestId === liveRequestId && hasLiveContext(expectedDraft)) {
        await restoreManagedContext(expectedDraft, taskText);
      }
    }
  }

  function scheduleLiveCompletion(composer) {
    if (!liveSettingsLoaded || !liveCompletionEnabled || applyingLiveCompletion) return;
    const target = composer || findComposer();
    if (!target || !target.isConnected) return;

    if (liveCompletionTimer !== null) {
      clearTimeout(liveCompletionTimer);
      liveCompletionTimer = null;
    }

    const draft = readText(target);
    const taskText = extractTaskTextFromDraft(draft);
    const requestId = ++liveRequestId;

    if (taskText.length < MIN_TASK_CHARACTERS) {
      if (hasLiveContext(draft)) {
        liveCompletionTimer = setTimeout(() => {
          liveCompletionTimer = null;
          void restoreManagedContext(draft, taskText);
        }, LIVE_DEBOUNCE_MS);
      }
      return;
    }

    if (taskText === lastProcessedTask || !caretIsAtEnd(target)) return;
    liveCompletionTimer = setTimeout(() => {
      liveCompletionTimer = null;
      void runLiveCompletion(target, draft, taskText, requestId);
    }, LIVE_DEBOUNCE_MS);
  }

  function handleComposerInput(event) {
    if (applyingLiveCompletion || !liveSettingsLoaded || !liveCompletionEnabled) return;
    const composer = findComposer();
    if (!composer || !(event.target === composer || composer.contains(event.target))) return;
    scheduleLiveCompletion(composer);
  }

  async function loadLiveCompletionSetting() {
    try {
      const stored = await browser.storage.local.get(SETTINGS_KEY);
      const settings = stored && stored[SETTINGS_KEY];
      liveCompletionEnabled = !(settings && settings.liveCompletionEnabled === false);
      liveSettingsLoaded = true;
      if (liveCompletionEnabled) scheduleLiveCompletion(findComposer());
    } catch {
      liveCompletionEnabled = true;
      liveSettingsLoaded = true;
      scheduleLiveCompletion(findComposer());
    }
  }

  function onSettingsChanged(changes, areaName) {
    if (areaName !== "local" || !changes || !changes[SETTINGS_KEY]) return;
    const settings = changes[SETTINGS_KEY].newValue;
    liveCompletionEnabled = !(settings && settings.liveCompletionEnabled === false);
    liveSettingsLoaded = true;
    if (!liveCompletionEnabled) {
      if (liveCompletionTimer !== null) clearTimeout(liveCompletionTimer);
      liveCompletionTimer = null;
      liveRequestId += 1;
      const composer = findComposer();
      if (composer) {
        const draft = readText(composer);
        if (hasLiveContext(draft)) {
          void restoreManagedContext(draft, extractTaskTextFromDraft(draft));
        }
      }
    }
  }

  browser.runtime.onMessage.addListener((message, sender) => {
    if (!message || ![
      "IA_ROADMAP_READ_COMPOSER_DRAFT",
      "IA_ROADMAP_REPLACE_COMPOSER_DRAFT"
    ].includes(message.type)) return undefined;

    if (!sender || sender.id !== browser.runtime.id) {
      return Promise.resolve({ ok: false, reason: "Solicitação de origem não autorizada." });
    }

    if (message.type === "IA_ROADMAP_READ_COMPOSER_DRAFT") {
      return Promise.resolve(readComposerDraft());
    }
    return replaceComposerDraft(message.expectedDraft, message.text, message.digest);
  });

  document.addEventListener("input", handleComposerInput, true);
  document.addEventListener("compositionend", handleComposerInput, true);
  if (browser.storage && browser.storage.onChanged) {
    browser.storage.onChanged.addListener(onSettingsChanged);
  }
  void loadLiveCompletionSetting();
})();
