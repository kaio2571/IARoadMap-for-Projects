import { sha256Hex } from "./catalog.js";
import { TASK_BEGIN_MARKER, TASK_END_MARKER } from "./task-markers.js";

export const MAX_CONTEXT_ATTACHMENT_CHARACTERS = 2_000_000;
export const CONTEXT_ATTACHMENT_PREFIX = "IA-Roadmap-Contexto-";

export async function createContextAttachment(prompt, taskText) {
  const content = String(prompt || "");
  const expectedTask = String(taskText || "").trim();
  if (!content.trim()) throw new Error("O conteúdo do arquivo de contexto está vazio.");
  if (content.length > MAX_CONTEXT_ATTACHMENT_CHARACTERS) {
    throw new Error(
      "O arquivo excede o limite seguro de " +
      MAX_CONTEXT_ATTACHMENT_CHARACTERS.toLocaleString("pt-BR") +
      " caracteres. Reduza o escopo documental; nada foi truncado."
    );
  }
  if (!expectedTask) throw new Error("A solicitação original não pode ficar vazia.");

  const begin = content.lastIndexOf(TASK_BEGIN_MARKER);
  const end = begin >= 0 ? content.indexOf(TASK_END_MARKER, begin + TASK_BEGIN_MARKER.length) : -1;
  if (begin < 0 || end < 0) {
    throw new Error("O pacote não contém os marcadores íntegros da solicitação original.");
  }
  const embeddedTask = content.slice(begin + TASK_BEGIN_MARKER.length, end).trim();
  if (embeddedTask !== expectedTask) {
    throw new Error("A solicitação dentro do arquivo diverge do texto que será enviado no composer.");
  }

  const [digest] = await Promise.all([sha256Hex(content)]);
  const byteLength = new TextEncoder().encode(content).length;
  if (byteLength > 10 * 1024 * 1024) {
    throw new Error("O arquivo excede o limite local de 10 MiB. Nada foi anexado.");
  }

  return {
    fileName: CONTEXT_ATTACHMENT_PREFIX + digest.slice(0, 16) + ".md",
    content,
    digest,
    characterCount: content.length,
    byteLength,
    taskCharacterCount: expectedTask.length,
    mimeType: "text/markdown;charset=utf-8"
  };
}
