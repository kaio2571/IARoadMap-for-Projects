import { TASK_BEGIN_MARKER } from "./task-markers.js";

export const LIVE_CONTEXT_BEGIN = "[[IA_ROADMAP_LIVE_CONTEXT_BEGIN]]";
export const LIVE_CONTEXT_END = "[[IA_ROADMAP_LIVE_CONTEXT_END]]";

export function hasLiveContext(value) {
  const source = String(value || "");
  const begin = source.indexOf(LIVE_CONTEXT_BEGIN);
  if (begin < 0) return false;
  return source.indexOf(LIVE_CONTEXT_END, begin + LIVE_CONTEXT_BEGIN.length) >= 0;
}

export function wrapLiveContext(prompt) {
  const source = String(prompt || "");
  if (!source.trim()) throw new Error("O contexto do IA Roadmap está vazio.");
  if (hasLiveContext(source)) throw new Error("O contexto já contém os marcadores de complementação automática.");

  const taskHeading = source.lastIndexOf("## Solicitação original do usuário");
  if (taskHeading < 0 || !source.includes(TASK_BEGIN_MARKER, taskHeading)) {
    throw new Error("O pacote não contém a seção delimitada da solicitação original.");
  }

  const context = source.slice(0, taskHeading).trimEnd();
  const task = source.slice(taskHeading);
  return [
    LIVE_CONTEXT_BEGIN,
    context,
    LIVE_CONTEXT_END,
    "",
    task
  ].join("\n");
}
