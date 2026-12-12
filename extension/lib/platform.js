const SUPPORTED_HOSTS = new Set(["chatgpt.com", "chat.openai.com"]);

export function isSupportedChatGptUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === "https:" && SUPPORTED_HOSTS.has(url.hostname.toLowerCase());
  } catch {
    return false;
  }
}
