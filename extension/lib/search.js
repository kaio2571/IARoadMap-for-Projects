function normalize(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLocaleLowerCase("pt-BR")
    .trim();
}

function scoreEntry(entry, query) {
  if (!query) return 0;
  const title = normalize(entry.title);
  const description = normalize(entry.description);
  const tags = normalize((entry.tags || []).join(" "));
  const keywords = normalize((entry.keywords || []).join(" "));
  const haystack = [title, description, tags, keywords].join(" ");
  if (title === query) return 1000;
  if (title.startsWith(query)) return 700;
  if (title.includes(query)) return 500;
  if (keywords.split(/\s+/).some((word) => word === query)) return 350;
  if (tags.includes(query)) return 250;
  if (description.includes(query)) return 150;

  const terms = query.split(/\s+/).filter(Boolean);
  const matched = terms.filter((term) => haystack.includes(term));
  return terms.length && matched.length === terms.length ? 100 : matched.length * 10;
}

export function searchEntries(entries, query, filters = {}) {
  const normalizedQuery = normalize(query);
  const category = filters.category || "";
  const type = filters.type || "";
  const includeDrafts = filters.includeDrafts === true;

  return (Array.isArray(entries) ? entries : [])
    .filter((entry) => {
      if (entry.status !== "approved" && !(includeDrafts && entry.status === "draft")) return false;
      if (category && entry.category !== category) return false;
      if (type && entry.type !== type) return false;
      return true;
    })
    .map((entry) => ({ entry, score: scoreEntry(entry, normalizedQuery) }))
    .filter((item) => !normalizedQuery || item.score > 0)
    .sort((a, b) => b.score - a.score || a.entry.title.localeCompare(b.entry.title, "pt-BR"))
    .map((item) => item.entry);
}
