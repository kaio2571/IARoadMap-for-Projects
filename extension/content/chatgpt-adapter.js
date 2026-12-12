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
    if (!message || message.type !== "IA_ROADMAP_INSERT_CONTEXT") return undefined;
    if (!sender || sender.id !== browser.runtime.id) {
      return Promise.resolve({ ok: false, reason: "Solicitação de origem não autorizada." });
    }
    return insertContext(message.text, message.digest);
  });
})();
