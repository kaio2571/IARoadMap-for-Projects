"use strict";

const button = document.getElementById("inspect");
const state = document.getElementById("state");
const details = document.getElementById("details");

button.addEventListener("click", async () => {
  button.disabled = true;
  state.textContent = "Conectando ao agente local…";
  details.textContent = "";
  try {
    const response = await browser.runtime.sendMessage({ type: "GET_PROJECT_STATUS" });
    if (!response || response.status !== "ok" || !response.result) {
      const code = response?.error?.code || "INVALID_AGENT_RESPONSE";
      throw new Error(code);
    }
    state.textContent = "Conectado · somente leitura";
    details.textContent = [
      `Projeto: ${response.result.root_display_name}`,
      `Git HEAD: ${response.result.git_head || "não disponível"}`,
      `Estado: ${response.result.dirty_state}`,
      `Snapshot: ${response.result.snapshot_id}`
    ].join("\n");
  } catch (error) {
    state.textContent = "Falha na conexão";
    details.textContent = String(error?.message || error);
  } finally {
    button.disabled = false;
  }
});
