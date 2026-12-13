(() => {
  "use strict";

  const SUPPORTED_HOSTS = new Set(["chatgpt.com", "chat.openai.com"]);
  const MAX_CONTEXT_CHARACTERS = 600000;
  const MAX_ATTACHMENT_CHARACTERS = 2000000;
  const MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024;
  const ATTACHMENT_PREFIX = "IA-Roadmap-Contexto-";
  const SETTINGS_KEY = "iaroadmap.settings.v1";
  const LIVE_CONTEXT_BEGIN = "[[IA_ROADMAP_LIVE_CONTEXT_BEGIN]]";
  const LIVE_CONTEXT_END = "[[IA_ROADMAP_LIVE_CONTEXT_END]]";
  const TASK_BEGIN_MARKER = "[[IA_ROADMAP_USER_TASK_BEGIN]]";
  const TASK_END_MARKER = "[[IA_ROADMAP_USER_TASK_END]]";
  const LIVE_DEBOUNCE_MS = 2200;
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

  let statusToastTimer = null;
  let liveDownloadObjectUrl = null;

  function showLiveDownloadFallback(fileName, fileContent) {
    let link = document.getElementById("ia-roadmap-live-download");
    if (!link) {
      link = document.createElement("a");
      link.id = "ia-roadmap-live-download";
      Object.assign(link.style, {
        position: "fixed",
        right: "18px",
        bottom: "92px",
        zIndex: "2147483647",
        maxWidth: "min(440px, calc(100vw - 36px))",
        padding: "10px 14px",
        borderRadius: "10px",
        background: "#e8f1ff",
        color: "#153b70",
        font: "600 13px/1.4 system-ui, sans-serif",
        boxShadow: "0 8px 28px rgba(0,0,0,.22)"
      });
      document.documentElement.append(link);
    }
    if (liveDownloadObjectUrl) URL.revokeObjectURL(liveDownloadObjectUrl);
    liveDownloadObjectUrl = URL.createObjectURL(
      new Blob([fileContent], { type: "text/markdown;charset=utf-8" })
    );
    link.href = liveDownloadObjectUrl;
    link.download = fileName;
    link.textContent = "Baixar arquivo de contexto: " + fileName;
    link.style.display = "block";
  }

  function hideLiveDownloadFallback() {
    const link = document.getElementById("ia-roadmap-live-download");
    if (link) link.style.display = "none";
    if (liveDownloadObjectUrl) URL.revokeObjectURL(liveDownloadObjectUrl);
    liveDownloadObjectUrl = null;
  }

  function showLiveStatus(message, tone = "info") {
    let toast = document.getElementById("ia-roadmap-live-status");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "ia-roadmap-live-status";
      toast.setAttribute("role", "status");
      toast.setAttribute("aria-live", "polite");
      Object.assign(toast.style, {
        position: "fixed",
        right: "18px",
        bottom: "18px",
        zIndex: "2147483647",
        maxWidth: "min(440px, calc(100vw - 36px))",
        padding: "12px 16px",
        borderRadius: "12px",
        background: "rgba(18, 20, 25, 0.96)",
        color: "#fff",
        font: "13px/1.45 system-ui, sans-serif",
        boxShadow: "0 8px 28px rgba(0,0,0,.28)",
        border: "1px solid rgba(255,255,255,.16)"
      });
      document.documentElement.append(toast);
    }
    toast.textContent = "IA Roadmap · " + message;
    toast.style.borderColor = tone === "error" ? "#d95f68" :
      tone === "success" ? "#55b889" : tone === "warning" ? "#d8a34e" : "rgba(255,255,255,.16)";
    toast.style.display = "block";
    if (statusToastTimer !== null) clearTimeout(statusToastTimer);
    statusToastTimer = setTimeout(() => {
      toast.style.display = "none";
      statusToastTimer = null;
    }, 6500);
  }

  function composerAttachmentRoot() {
    const composer = findComposer();
    if (!composer) return null;
    const form = composer.closest("form");
    if (form) return form;

    let node = composer.parentElement;
    let fallback = node;
    for (let depth = 0; node && depth < 7; depth += 1, node = node.parentElement) {
      fallback = node;
      if (node.querySelector('input[type="file"], [data-testid*="attachment"], [data-testid*="file"]')) {
        return node;
      }
    }
    return fallback || document.body;
  }

  function getManagedAttachmentNames() {
    const names = new Set();
    const root = composerAttachmentRoot();
    if (!root) return [];
    const matcher = /IA-Roadmap-Contexto-[a-f0-9]{16}\.md/g;
    for (const element of root.querySelectorAll("*")) {
      if (element.closest("#ia-roadmap-live-status, #ia-roadmap-live-download")) continue;
      const values = [
        element.textContent || "",
        element.getAttribute("aria-label") || "",
        element.getAttribute("title") || ""
      ];
      for (const value of values) {
        const matches = value.match(matcher);
        for (const name of matches || []) names.add(name);
      }
    }
    return [...names];
  }

  function findRemoveButtonForAttachment(filename) {
    const root = composerAttachmentRoot();
    if (!root) return null;
    const matches = [];
    for (const element of root.querySelectorAll("*")) {
      if (element.closest("#ia-roadmap-live-status, #ia-roadmap-live-download")) continue;
      const values = [
        element.textContent || "",
        element.getAttribute("aria-label") || "",
        element.getAttribute("title") || ""
      ];
      if (values.some((value) => value.includes(filename)) && isVisible(element)) {
        matches.push(element);
      }
    }

    for (const match of matches) {
      let container = match;
      for (let depth = 0; container && depth < 8; depth += 1, container = container.parentElement) {
        const controls = container.querySelectorAll('button, [role="button"]');
        for (const control of controls) {
          const label = [
            control.getAttribute("aria-label") || "",
            control.getAttribute("title") || "",
            control.getAttribute("data-testid") || ""
          ].join(" ").toLowerCase();
          if (isVisible(control) && !control.disabled &&
              /remove|delete|remover|excluir|descartar/.test(label)) {
            return control;
          }
        }
      }
    }
    return null;
  }

  async function removeManagedAttachment(filename) {
    if (!/^IA-Roadmap-Contexto-[a-f0-9]{16}\.md$/.test(String(filename || ""))) return false;
    if (!getManagedAttachmentNames().includes(filename)) return true;
    const button = findRemoveButtonForAttachment(filename);
    if (!button) return false;
    button.click();
    await new Promise((resolve) => setTimeout(resolve, 300));
    return !getManagedAttachmentNames().includes(filename);
  }

  async function removeAllManagedAttachments() {
    let complete = true;
    for (const filename of getManagedAttachmentNames()) {
      const removed = await removeManagedAttachment(filename);
      if (!removed) complete = false;
    }
    return complete;
  }

  function findContextFileInput() {
    const inputs = [...document.querySelectorAll('input[type="file"]')]
      .filter((input) => !input.disabled);
    const scored = inputs.map((input) => {
      const accept = String(input.accept || "").toLowerCase();
      if (accept && !/\.md|\.txt|text\/|\*\//.test(accept)) return { input, score: -1 };
      const score = /\.md/.test(accept) ? 12 :
        /\.txt/.test(accept) ? 11 :
        /text\//.test(accept) ? 10 :
        accept.includes("*/*") ? 8 :
        accept ? 2 : 5;
      return { input, score };
    }).filter((item) => item.score >= 0)
      .sort((a, b) => b.score - a.score);
    return scored.length ? scored[0].input : null;
  }

  function visibleFilename(filename) {
    const root = composerAttachmentRoot();
    if (!root) return false;
    for (const element of root.querySelectorAll("*")) {
      if (element.closest("#ia-roadmap-live-status, #ia-roadmap-live-download")) continue;
      if (!isVisible(element)) continue;
      if ((element.textContent || "").includes(filename) ||
          (element.getAttribute("aria-label") || "").includes(filename) ||
          (element.getAttribute("title") || "").includes(filename)) {
        return true;
      }
    }
    return false;
  }

  async function waitForAttachmentPreview(filename) {
    for (let attempt = 0; attempt < 35; attempt += 1) {
      if (visibleFilename(filename)) return true;
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
    return visibleFilename(filename);
  }

  async function setComposerFile(input, file) {
    if (typeof DataTransfer !== "function") {
      throw new Error("Este Firefox não disponibiliza DataTransfer para anexar arquivos automaticamente.");
    }
    const transfer = new DataTransfer();
    transfer.items.add(file);
    const descriptor = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "files");
    if (!descriptor || typeof descriptor.set !== "function") {
      throw new Error("O campo de arquivos do ChatGPT não permite a atribuição segura do anexo.");
    }
    descriptor.set.call(input, transfer.files);
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
  }

  async function attachContextFile(expectedDraft, fileName, fileContent, digest, cleanDraft) {
    const failure = (reason) => ({ ok: false, verified: false, reason });
    if (!SUPPORTED_HOSTS.has(window.location.hostname) || window.location.protocol !== "https:") {
      return failure("Esta página não é um destino permitido.");
    }
    if (typeof expectedDraft !== "string" || !expectedDraft.trim() ||
        typeof fileContent !== "string" || !fileContent.trim() ||
        fileContent.length > MAX_ATTACHMENT_CHARACTERS ||
        new TextEncoder().encode(fileContent).length > MAX_ATTACHMENT_BYTES) {
      return failure("A solicitação ou o arquivo está vazio ou excede o limite seguro de 2.000.000 caracteres / 10 MiB.");
    }
    if (typeof digest !== "string" || !/^[a-f0-9]{64}$/.test(digest) ||
        await sha256Hex(fileContent) !== digest ||
        fileName !== ATTACHMENT_PREFIX + digest.slice(0, 16) + ".md") {
      return failure("A integridade ou a identidade do arquivo de contexto não foi confirmada.");
    }

    const composer = findComposer();
    if (!composer || readText(composer) !== expectedDraft) {
      return failure("O texto do prompt mudou durante a preparação. Nada foi anexado.");
    }

    const taskText = extractTaskTextFromDraft(expectedDraft);
    const expectedCleanDraft = typeof cleanDraft === "string" ? cleanDraft : taskText;
    if (!taskText || expectedCleanDraft.trim() !== taskText) {
      return failure("A solicitação original mudou entre o prompt e o conteúdo do arquivo.");
    }
    const taskBegin = fileContent.lastIndexOf(TASK_BEGIN_MARKER);
    const taskEnd = taskBegin >= 0
      ? fileContent.indexOf(TASK_END_MARKER, taskBegin + TASK_BEGIN_MARKER.length)
      : -1;
    const embeddedTask = taskEnd >= 0
      ? fileContent.slice(taskBegin + TASK_BEGIN_MARKER.length, taskEnd).trim()
      : "";
    if (embeddedTask !== taskText) {
      return failure("O arquivo não contém exatamente a solicitação original digitada.");
    }

    const existingNames = getManagedAttachmentNames();
    const olderNames = existingNames.filter((name) => name !== fileName);
    if (existingNames.includes(fileName) && visibleFilename(fileName)) {
      const removedPrevious = await Promise.all(olderNames.map(removeManagedAttachment));
      if (removedPrevious.every(Boolean)) {
        if (hasLiveContext(expectedDraft) && readText(composer) === expectedDraft) {
          const wasApplying = applyingLiveCompletion;
          applyingLiveCompletion = true;
          try {
            setComposerText(composer, taskText);
          } finally {
            applyingLiveCompletion = wasApplying;
          }
        }
        return { ok: true, verified: true, fileName, digest, reused: true };
      }
      return failure("O arquivo atual já está anexado, mas não consegui retirar uma versão anterior. Remova manualmente os anexos antigos do IA Roadmap.");
    }

    const input = findContextFileInput();
    if (!input) {
      return failure("Não encontrei o campo de anexos do ChatGPT. Recarregue a conversa e tente novamente; seu texto permaneceu intacto.");
    }

    const file = new File([fileContent], fileName, {
      type: "text/markdown;charset=utf-8",
      lastModified: Date.now()
    });
    try {
      await setComposerFile(input, file);
    } catch (error) {
      return failure(error instanceof Error ? error.message : "Não foi possível preparar o arquivo.");
    }

    const previewVerified = await waitForAttachmentPreview(fileName);
    if (!previewVerified) {
      return failure("O ChatGPT não confirmou visualmente o novo anexo. O composer não foi alterado; confira se o arquivo apareceu antes de enviar.");
    }
    if (readText(composer) !== expectedDraft) {
      await removeManagedAttachment(fileName);
      return failure("O prompt foi editado enquanto o arquivo era anexado. A nova anexação foi cancelada.");
    }

    for (const oldName of olderNames) {
      const removed = await removeManagedAttachment(oldName);
      if (!removed) {
        await removeManagedAttachment(fileName);
        return failure("Não consegui substituir com segurança o anexo anterior do IA Roadmap. Nenhuma versão nova foi mantida.");
      }
    }

    if (hasLiveContext(expectedDraft)) {
      const wasApplying = applyingLiveCompletion;
      applyingLiveCompletion = true;
      try {
        setComposerText(composer, taskText);
      } finally {
        applyingLiveCompletion = wasApplying;
      }
      await new Promise((resolve) => requestAnimationFrame(() => resolve()));
      if (!sameComposerText(readText(composer), taskText)) {
        return failure("O arquivo foi anexado, mas não consegui remover com segurança o bloco de texto antigo do composer. Revise o campo antes de enviar.");
      }
    }

    return {
      ok: true,
      verified: true,
      fileName,
      digest,
      byteLength: file.size,
      reused: false
    };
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
        const removed = await removeAllManagedAttachments();
        showLiveStatus(
          (reply && reply.reason ? reply.reason : "Não foi possível preparar o arquivo de regras.") +
          (removed ? " Anexos automáticos anteriores foram retirados." : " Remova manualmente o anexo automático antigo antes de enviar."),
          "warning"
        );
        return;
      }

      if (reply.status === "READY" &&
          typeof reply.fileName === "string" &&
          typeof reply.fileContent === "string" &&
          typeof reply.digest === "string" &&
          reply.taskText === taskText) {
        showLiveStatus("Preparando o arquivo com as regras e sua solicitação…", "info");
        const result = await attachContextFile(
          expectedDraft,
          reply.fileName,
          reply.fileContent,
          reply.digest,
          taskText
        );
        if (requestId !== liveRequestId) {
          if (result.ok) await removeManagedAttachment(reply.fileName);
          return;
        }
        if (result.ok === true && result.verified === true) {
          lastProcessedTask = taskText;
          hideLiveDownloadFallback();
          showLiveStatus(
            "Arquivo " + reply.fileName + " anexado e verificado. Sua solicitação continua no campo de mensagem.",
            "success"
          );
        } else {
          const removed = await removeAllManagedAttachments();
          showLiveDownloadFallback(reply.fileName, reply.fileContent);
          showLiveStatus(
            (result.reason || "O arquivo não foi anexado. Seu texto permaneceu no campo de mensagem.") +
            (removed ? "" : " Remova anexos automáticos anteriores antes de enviar."),
            "warning"
          );
        }
        return;
      }

      if (reply.status === "ABSTAIN") {
        const removed = await removeAllManagedAttachments();
        lastProcessedTask = taskText;
        showLiveStatus(
          removed
            ? "Esta solicitação não corresponde às regras do IA Roadmap; os anexos automáticos anteriores foram retirados."
            : "Solicitação fora do escopo. Remova manualmente qualquer anexo IA-Roadmap-Contexto antigo.",
          removed ? "info" : "warning"
        );
        return;
      }

      if (reply.status === "TOO_SHORT" || reply.status === "DISABLED") return;
    } catch (error) {
      if (requestId === liveRequestId) {
        showLiveStatus(
          error instanceof Error ? error.message : "Falha ao gerar/anexar o arquivo de contexto.",
          "error"
        );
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
      void removeAllManagedAttachments().then((removed) => {
        showLiveStatus(
          removed ? "Complementação automática desativada; anexos automáticos removidos." :
            "Complementação automática desativada. Remova manualmente os anexos automáticos que permanecerem.",
          removed ? "info" : "warning"
        );
      });
    }
  }

  browser.runtime.onMessage.addListener((message, sender) => {
    if (!message || ![
      "IA_ROADMAP_READ_COMPOSER_DRAFT",
      "IA_ROADMAP_REPLACE_COMPOSER_DRAFT",
      "IA_ROADMAP_ATTACH_CONTEXT_FILE"
    ].includes(message.type)) return undefined;

    if (!sender || sender.id !== browser.runtime.id) {
      return Promise.resolve({ ok: false, reason: "Solicitação de origem não autorizada." });
    }

    if (message.type === "IA_ROADMAP_READ_COMPOSER_DRAFT") {
      return Promise.resolve(readComposerDraft());
    }
    if (message.type === "IA_ROADMAP_ATTACH_CONTEXT_FILE") {
      return attachContextFile(
        message.expectedDraft, message.fileName, message.fileContent,
        message.digest, message.cleanDraft
      );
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
