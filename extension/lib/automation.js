import { buildPromptPackage } from "./prompt.js";

export async function composeSelectedContext(snapshot, settings = {}, options = {}) {
  if (!snapshot || !snapshot.catalog || !/^[a-f0-9]{40}$/.test(String(snapshot.revision || ""))) {
    throw new Error("Não existe um snapshot de catálogo íntegro para compor o contexto.");
  }
  const selectedIds = Array.from(new Set(
    Array.isArray(settings.selectedIds)
      ? settings.selectedIds.filter((id) => typeof id === "string" && id.length > 0)
      : []
  ));
  if (!selectedIds.length) {
    throw new Error("Nenhuma entrada foi selecionada. Abra a extensão e escolha o conhecimento que deseja usar.");
  }
  const entriesById = new Map(
    (Array.isArray(snapshot.catalog.entries) ? snapshot.catalog.entries : []).map((entry) => [entry.id, entry])
  );
  const missing = selectedIds.filter((id) => !entriesById.has(id));
  if (missing.length) {
    throw new Error("A seleção contém entradas que não existem mais nesta revisão: " + missing.join(", ") + ". Revise a seleção.");
  }
  const entries = selectedIds.map((id) => entriesById.get(id));
  const allowDrafts = settings.includeDrafts === true;
  const blocked = entries.filter((entry) => entry.status !== "approved" && !(allowDrafts && entry.status === "draft"));
  if (blocked.length) {
    throw new Error("A seleção contém conteúdo não autorizado para uso: " + blocked.map((entry) => entry.id).join(", ") + ".");
  }
  if (typeof options.getEntryContent !== "function") {
    throw new Error("O carregador de conteúdo verificado não foi fornecido.");
  }
  const contentById = new Map();
  for (const entry of entries) {
    const payload = await options.getEntryContent(options.api, snapshot, entry);
    contentById.set(entry.id, payload);
  }
  return buildPromptPackage(entries, contentById, {
    revision: snapshot.revision,
    catalogVersion: snapshot.catalog.catalog_version,
    maxChars: Number(settings.maxChars || 18000),
    allowDrafts,
    taskText: typeof settings.taskText === "string" ? settings.taskText : ""
  });
}
