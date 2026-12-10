/* Firefox MV3 background adapter. Only the extension popup may request status. */
"use strict";

const HOST_NAME = "com.kaio.browser_repository_bridge";
const MAX_WAIT_MS = 10000;

browser.runtime.onMessage.addListener((message, sender) => {
  if (sender.id !== browser.runtime.id ||
      !sender.url ||
      !sender.url.startsWith(browser.runtime.getURL(""))) {
    return Promise.reject(new Error("UNTRUSTED_EXTENSION_SENDER"));
  }
  if (!message || message.type !== "GET_PROJECT_STATUS" ||
      Object.keys(message).length !== 1) {
    return Promise.reject(new Error("INVALID_EXTENSION_MESSAGE"));
  }

  return new Promise((resolve, reject) => {
    const port = browser.runtime.connectNative(HOST_NAME);
    let settled = false;
    const timeout = setTimeout(() => finish(new Error("NATIVE_HOST_TIMEOUT")), MAX_WAIT_MS);

    function finish(error, value) {
      if (settled) return;
      settled = true;
      clearTimeout(timeout);
      try { port.disconnect(); } catch (_) {}
      if (error) reject(error);
      else resolve(value);
    }

    port.onMessage.addListener((response) => finish(null, response));
    port.onDisconnect.addListener(() => {
      const reason = browser.runtime.lastError?.message || "NATIVE_HOST_DISCONNECTED";
      finish(new Error(reason));
    });

    port.postMessage({
      protocol: "ba-bridge/0",
      kind: "request",
      request_id: crypto.randomUUID(),
      operation: "project.status",
      args: {}
    });
  });
});
