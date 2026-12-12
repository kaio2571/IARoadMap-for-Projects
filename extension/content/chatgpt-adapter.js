(() => {
  "use strict";

  const SUPPORTED_HOSTS = new Set(["chatgpt.com", "chat.openai.com"]);
  const MAX_CONTEXT_CHARACTERS = 60000;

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
    if (!composer) return { ok: false, reason: "Campo de mensagem não detectado. Recarregue a aba do ChatGPT." };
    const text = readText(composer);
    if (text.length > MAX_CONTEXT_CHARACTERS) {
      return { ok: false, reason: "O texto do composer excede o limite de 60.000 caracteres." };
    }
    if (!text.trim()) return { ok: false, reason: "Escreva sua solicitação no campo de mensagem antes de acionar o injetor." };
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

  async function replaceComposerDraft(expectedDraft, text, digest) {
    if (!SUPPORTED_HOSTS.has(window.location.hostname) || window.location.protocol !== "https:") {
      return { ok: false, reason: "Esta página não é um destino permitido." };
    }
    if (typeof expectedDraft !== "string" || !expectedDraft.trim()) {
      return { ok: false, reason: "A solicitação original está vazia ou inválida." };
    }
    if (typeof text !== "string" || !text.trim() || text.length > MAX_CONTEXT_CHARACTERS) {
      return { ok: false, reason: "O pacote está vazio ou excede o limite de 60.000 caracteres." };
    }
    if (typeof digest !== "string" || !/^[a-f0-9]{64}$/.test(digest) || await sha256Hex(text) !== digest) {
      return { ok: false, reason: "A integridade do pacote não pôde ser confirmada." };
    }

    const composer = findComposer();
    if (!composer) return { ok: false, reason: "Campo de mensagem não detectado. Use a cópia manual." };
    if (readText(composer) !== expectedDraft) {
      return { ok: false, reason: "O texto do prompt mudou durante a análise. Nada foi substituído; clique novamente para reanalisar." };
    }

    try {
      if (composer.tagName && composer.tagName.toLowerCase() === "textarea") {
        replaceTextareaValue(composer, text);
      } else {
        replaceContentEditable(composer, text);
      }
      await new Promise((resolve) => requestAnimationFrame(() => resolve()));

      const current = readText(composer);
      const verified = current === text ||
        normalizeForVerification(current) === normalizeForVerification(text);
      if (!verified) {
        return { ok: false, reason: "A substituição não foi verificada. Revise o campo de mensagem antes de continuar." };
      }
      return { ok: true, digest, verified: true };
    } catch (error) {
      return {
        ok: false,
        reason: error instanceof Error ? error.message : "O editor rejeitou a substituição. Use a cópia manual."
      };
    }
  }

  function insertIntoTextArea(element, text) {
    const current = element.value || "";
    const start = Number.isInteger(element.selectionStart) ? element.selectionStart : current.length;
    const end = Number.isInteger(element.selectionEnd) ? element.selectionEnd : start;
    const prefix = start > 0 && !current.slice(0, start).endsWith("\n") ? "\n\n" : "";
    const suffix = end < current.length && !current.slice(end).startsWith("\n") ? "\n\n" : "";
    const insertion = prefix + text + suffix;
    const next = current.slice(0, start) + insertion + current.slice(end);
    const setter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set;
    setter.call(element, next);
    const cursor = start + insertion.length;
    element.setSelectionRange(cursor, cursor);
    element.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: insertion }));
    element.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function insertIntoContentEditable(element, text) {
    element.focus();
    const selection = window.getSelection();
    let range = null;

    if (selection && selection.rangeCount > 0) {
      const currentRange = selection.getRangeAt(0);
      if (element.contains(currentRange.startContainer)) range = currentRange.cloneRange();
    }

    if (!range) {
      range = document.createRange();
      range.selectNodeContents(element);
      range.collapse(false);
    }

    const insertion = "\n\n" + text + "\n\n";
    if (typeof document.execCommand === "function" && selection) {
      selection.removeAllRanges();
      selection.addRange(range);
      const inserted = document.execCommand("insertText", false, insertion);
      if (inserted) return;
    }

    range.deleteContents();
    const node = document.createTextNode(insertion);
    range.insertNode(node);
    range.setStartAfter(node);
    range.collapse(true);
    if (selection) {
      selection.removeAllRanges();
      selection.addRange(range);
    }
    element.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: insertion }));
  }

  async function insertContext(text, digest) {
    if (!SUPPORTED_HOSTS.has(window.location.hostname) || window.location.protocol !== "https:") {
      return { ok: false, reason: "Esta página não é um destino permitido." };
    }
    if (typeof text !== "string" || !text.trim() || text.length > MAX_CONTEXT_CHARACTERS) {
      return { ok: false, reason: "O conteúdo está vazio ou excede o limite de 60.000 caracteres." };
    }
    if (typeof digest !== "string" || !/^[a-f0-9]{64}$/.test(digest)) {
      return { ok: false, reason: "O pacote não possui identificador de integridade válido." };
    }

    const composer = findComposer();
    if (!composer) return { ok: false, reason: "Campo de mensagem não detectado. A página pode ter mudado; use a cópia manual." };

    try {
      composer.focus();
      if (composer.tagName && composer.tagName.toLowerCase() === "textarea") {
        insertIntoTextArea(composer, text);
      } else {
        insertIntoContentEditable(composer, text);
      }
      await new Promise((resolve) => requestAnimationFrame(() => resolve()));

      const current = normalizeForVerification(readText(composer));
      const expected = normalizeForVerification(text);
      const firstProbe = expected.slice(0, Math.min(96, expected.length));
      const lastProbe = expected.slice(-Math.min(96, expected.length));
      const verified = firstProbe.length > 0 && current.includes(firstProbe) && current.includes(lastProbe);

      if (!verified) {
        return { ok: false, reason: "A inserção não pôde ser verificada. Nenhuma confirmação de sucesso foi emitida." };
      }
      return { ok: true, digest, verified: true };
    } catch {
      return { ok: false, reason: "O editor rejeitou a inserção. Use a cópia manual." };
    }
  }

  if (typeof browser === "undefined" || !browser.runtime || !browser.runtime.onMessage) return;

  browser.runtime.onMessage.addListener((message, sender) => {
    if (!message || ![
      "IA_ROADMAP_READ_COMPOSER_DRAFT",
      "IA_ROADMAP_REPLACE_COMPOSER_DRAFT",
      "IA_ROADMAP_INSERT_CONTEXT"
    ].includes(message.type)) return undefined;
    if (!sender || sender.id !== browser.runtime.id) {
      return Promise.resolve({ ok: false, reason: "Solicitação de origem não autorizada." });
    }
    if (message.type === "IA_ROADMAP_READ_COMPOSER_DRAFT") {
      return Promise.resolve(readComposerDraft());
    }
    if (message.type === "IA_ROADMAP_REPLACE_COMPOSER_DRAFT") {
      return replaceComposerDraft(message.expectedDraft, message.text, message.digest);
    }
    return insertContext(message.text, message.digest);
  });
})();
