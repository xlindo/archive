const archiveSearch = document.getElementById("archive-search");
const archiveQuery = document.getElementById("archive-query");
const archiveStatus = document.getElementById("archive-search-status");
const archiveResults = document.getElementById("archive-search-results");
const archiveSearchPagination = document.getElementById("archive-search-pagination");
const archiveEntries = document.getElementById("archive-entries");

const SEARCH_PAGE_SIZE = 15;
let searchIndex;
let searchRevision = 0;
let debounceTimer;
let isComposing = false;

function normalizeSearch(text) {
  return String(text ?? "").normalize("NFKC").toLowerCase();
}

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function buildHighlightPattern(words) {
  const unique = [...new Set(words.filter(Boolean))].sort((a, b) => b.length - a.length);
  if (!unique.length) return null;
  return new RegExp(unique.map(escapeRegExp).join("|"), "gi");
}

function appendHighlighted(container, text, pattern) {
  const display = String(text ?? "").normalize("NFKC");
  if (!pattern || !display) {
    container.append(display);
    return;
  }
  pattern.lastIndex = 0;
  let cursor = 0;
  let match;
  while ((match = pattern.exec(display)) !== null) {
    if (!match[0].length) break;
    if (match.index > cursor) {
      container.append(display.slice(cursor, match.index));
    }
    const mark = document.createElement("mark");
    mark.textContent = match[0];
    container.append(mark);
    cursor = match.index + match[0].length;
  }
  if (cursor < display.length) {
    container.append(display.slice(cursor));
  }
}

function extractMatchedSnippet(article, words, pattern, leadBase, maxLength = 200) {
  const bodyDisplay = article.bodyDisplay;
  if (!bodyDisplay || !pattern) return null;

  const leadNorm = normalizeSearch(leadBase.slice(0, 180));
  const unseenInLead = words.filter(word => !leadNorm.includes(word) && article.bodyNorm.includes(word));
  if (!unseenInLead.length && !article.summary) return null;

  const targetPattern = unseenInLead.length ? buildHighlightPattern(unseenInLead) : pattern;
  targetPattern.lastIndex = 0;
  const match = targetPattern.exec(bodyDisplay);
  if (!match) return null;
  if (!article.summary && match.index + match[0].length <= 180) return null;

  const halfBefore = 55;
  let start = Math.max(0, match.index - halfBefore);
  let end = Math.min(bodyDisplay.length, start + maxLength);
  if (end - start < maxLength && start > 0) {
    start = Math.max(0, end - maxLength);
  }

  if (start > 0) {
    const spaceAhead = bodyDisplay.indexOf(" ", start);
    if (spaceAhead !== -1 && spaceAhead - start <= 12 && spaceAhead < match.index) {
      start = spaceAhead + 1;
    }
  }
  if (end < bodyDisplay.length) {
    const spaceBack = bodyDisplay.lastIndexOf(" ", end);
    if (spaceBack !== -1 && end - spaceBack <= 12 && spaceBack > match.index + match[0].length) {
      end = spaceBack;
    }
  }

  const prefix = start > 0 ? "…" : "";
  const suffix = end < bodyDisplay.length ? "…" : "";
  return {
    text: `${prefix}${bodyDisplay.slice(start, end).trim()}${suffix}`,
  };
}

function buildMetaElement(article, pattern) {
  const meta = document.createElement("div");
  meta.className = "meta";
  for (const ch of article.channels ?? []) {
    const badge = document.createElement("a");
    badge.className = "channel";
    badge.href = ch.url;
    appendHighlighted(badge, ch.title, pattern);
    meta.append(badge);
  }
  if (article.date) {
    const time = document.createElement("time");
    time.dateTime = article.date;
    time.textContent = article.date;
    meta.append(time);
  }
  return meta;
}

function buildTagList(tags, pattern) {
  if (!tags?.length) return null;
  const list = document.createElement("ul");
  list.className = "tag-list";
  list.setAttribute("aria-label", "文章标签");
  for (const tag of tags) {
    const title = typeof tag === "string" ? tag : tag.title;
    const url = typeof tag === "string" ? null : tag.url;
    const li = document.createElement("li");
    const node = document.createElement(url ? "a" : "span");
    if (url) node.href = url;
    appendHighlighted(node, title, pattern);
    li.append(node);
    list.append(li);
  }
  return list;
}

function loadIndex() {
  searchIndex ??= fetch(archiveSearch.dataset.index)
    .then(response => {
      if (!response.ok) throw new Error("Search index unavailable");
      return response.json();
    })
    .then(articles => articles.map((article, index) => {
      const titleNorm = normalizeSearch(article.title);
      const tagsNorm = normalizeSearch((article.tags ?? []).map(t => (typeof t === "string" ? t : t.title)).join(" "));
      const channelsNorm = normalizeSearch((article.channels ?? []).map(c => c.title).join(" "));
      const summaryNorm = normalizeSearch(article.summary);
      const bodyDisplay = String(article.body ?? "").normalize("NFKC");
      const bodyNorm = bodyDisplay.toLowerCase();
      return {
        ...article,
        order: index,
        titleNorm,
        tagsNorm,
        channelsNorm,
        summaryNorm,
        bodyDisplay,
        bodyNorm,
        keywords: `${titleNorm} ${channelsNorm} ${tagsNorm} ${summaryNorm} ${bodyNorm}`,
      };
    }))
    .catch(error => {
      searchIndex = undefined;
      throw error;
    });
  return searchIndex;
}

function scoreArticle(article, words, fullQuery) {
  let score = article.titleNorm.includes(fullQuery) ? 5 : 0;
  for (const word of words) {
    if (article.titleNorm.includes(word)) score += 10;
    if (article.tagsNorm.includes(word) || article.channelsNorm.includes(word)) score += 5;
    if (article.summaryNorm.includes(word)) score += 3;
    if (article.bodyNorm.includes(word)) score += 1;
  }
  return score;
}

function renderSearchPagination(totalItems, currentPage, onPageChange) {
  if (!archiveSearchPagination) return;
  archiveSearchPagination.replaceChildren();
  const totalPages = Math.ceil(totalItems / SEARCH_PAGE_SIZE);
  if (totalPages <= 1) {
    archiveSearchPagination.hidden = true;
    return;
  }

  const makeButton = (label, targetPage, { disabled = false, current = false } = {}) => {
    if (current) {
      const span = document.createElement("span");
      span.className = "page-current";
      span.setAttribute("aria-current", "page");
      span.textContent = label;
      return span;
    }
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = label;
    btn.disabled = disabled;
    if (!disabled) {
      btn.addEventListener("click", () => onPageChange(targetPage));
    }
    return btn;
  };

  const makeEllipsis = () => {
    const span = document.createElement("span");
    span.className = "page-ellipsis";
    span.setAttribute("aria-hidden", "true");
    span.textContent = "…";
    return span;
  };

  let start = Math.max(2, currentPage - 1);
  let end = Math.min(totalPages - 1, currentPage + 1);
  if (start === 3) start = 2;
  if (end === totalPages - 2) end = totalPages - 1;

  archiveSearchPagination.append(makeButton("上一页", currentPage - 1, { disabled: currentPage <= 1 }));
  archiveSearchPagination.append(makeButton("1", 1, { current: currentPage === 1 }));
  if (start > 2) archiveSearchPagination.append(makeEllipsis());
  for (let p = start; p <= end; p++) {
    archiveSearchPagination.append(makeButton(String(p), p, { current: p === currentPage }));
  }
  if (end < totalPages - 1) archiveSearchPagination.append(makeEllipsis());
  archiveSearchPagination.append(makeButton(String(totalPages), totalPages, { current: currentPage === totalPages }));
  archiveSearchPagination.append(makeButton("下一页", currentPage + 1, { disabled: currentPage >= totalPages }));

  const summary = document.createElement("span");
  summary.className = "page-summary";
  summary.textContent = `第 ${currentPage} / ${totalPages} 页 · 共 ${totalItems} 篇`;
  archiveSearchPagination.append(summary);
  archiveSearchPagination.hidden = false;
}

function renderSearchPage(matches, words, pattern, page) {
  const totalPages = Math.max(1, Math.ceil(matches.length / SEARCH_PAGE_SIZE));
  const safePage = Math.min(Math.max(1, page), totalPages);
  archiveResults.replaceChildren();

  if (!matches.length) {
    archiveStatus.textContent = "没有找到匹配的文章。";
    archiveResults.hidden = true;
    if (archiveSearchPagination) {
      archiveSearchPagination.replaceChildren();
      archiveSearchPagination.hidden = true;
    }
    return;
  }

  archiveStatus.textContent = totalPages > 1
    ? `找到 ${matches.length} 篇文章（第 ${safePage} / ${totalPages} 页）`
    : `找到 ${matches.length} 篇文章`;

  const start = (safePage - 1) * SEARCH_PAGE_SIZE;
  const pageMatches = matches.slice(start, start + SEARCH_PAGE_SIZE);
  const fragment = document.createDocumentFragment();

  for (const { article } of pageMatches) {
    const item = document.createElement("li");
    const meta = buildMetaElement(article, pattern);

    const heading = document.createElement("h2");
    const link = document.createElement("a");
    link.href = article.url;
    appendHighlighted(link, article.title, pattern);
    heading.append(link);

    const leadBase = String(article.summary || article.bodyDisplay || "").normalize("NFKC");
    const snippetInfo = extractMatchedSnippet(article, words, pattern, leadBase);

    item.append(meta, heading);

    if (leadBase) {
      const summaryEl = document.createElement("p");
      summaryEl.className = "search-summary";
      const limit = snippetInfo ? 140 : 200;
      const leadText = leadBase.length > limit ? `${leadBase.slice(0, limit)}…` : leadBase;
      appendHighlighted(summaryEl, leadText, pattern);
      item.append(summaryEl);
    }

    if (snippetInfo) {
      const snippetEl = document.createElement("p");
      snippetEl.className = "search-snippet";
      appendHighlighted(snippetEl, snippetInfo.text, pattern);
      item.append(snippetEl);
    }

    const tagList = buildTagList(article.tags, pattern);
    if (tagList) item.append(tagList);

    fragment.append(item);
  }

  archiveResults.append(fragment);
  archiveResults.hidden = false;
  renderSearchPagination(matches.length, safePage, nextPage => {
    renderSearchPage(matches, words, pattern, nextPage);
    archiveStatus.scrollIntoView({ behavior: "smooth", block: "nearest" });
  });
}

async function searchArchive() {
  const revision = ++searchRevision;
  const query = normalizeSearch(archiveQuery.value).trim();
  if (archiveEntries) archiveEntries.hidden = Boolean(query);
  archiveResults.hidden = true;
  archiveResults.replaceChildren();
  if (archiveSearchPagination) {
    archiveSearchPagination.replaceChildren();
    archiveSearchPagination.hidden = true;
  }
  archiveStatus.textContent = "";
  if (!query) return;

  archiveStatus.textContent = "正在搜索…";
  try {
    const articles = await loadIndex();
    if (revision !== searchRevision) return;

    const words = [...new Set(query.split(/\s+/).filter(Boolean))];
    const pattern = buildHighlightPattern(words);
    const matches = articles
      .filter(article => words.every(word => article.keywords.includes(word)))
      .map(article => ({ article, score: scoreArticle(article, words, query) }))
      .sort((a, b) => (b.score - a.score) || (a.article.order - b.article.order));

    renderSearchPage(matches, words, pattern, 1);
  } catch {
    if (revision === searchRevision) archiveStatus.textContent = "暂时无法载入搜索索引，请稍后重试。";
  }
}

function scheduleSearch() {
  if (isComposing) return;
  clearTimeout(debounceTimer);
  if (!archiveQuery.value.trim()) {
    searchArchive();
    return;
  }
  debounceTimer = setTimeout(searchArchive, 120);
}

function initArchiveSearch() {
  if (!archiveSearch || !archiveQuery || !archiveStatus || !archiveResults) return;

  archiveQuery.addEventListener("focus", () => { loadIndex().catch(() => {}); }, { once: true });
  archiveQuery.addEventListener("pointerenter", () => { loadIndex().catch(() => {}); }, { once: true });
  archiveQuery.addEventListener("compositionstart", () => {
    isComposing = true;
    clearTimeout(debounceTimer);
  });
  archiveQuery.addEventListener("compositionend", () => {
    isComposing = false;
    scheduleSearch();
  });
  archiveQuery.addEventListener("input", scheduleSearch);
  archiveQuery.addEventListener("keydown", event => {
    if (event.key === "Escape" && archiveQuery.value) {
      event.preventDefault();
      clearTimeout(debounceTimer);
      archiveQuery.value = "";
      searchArchive();
    }
  });
  archiveQuery.addEventListener("search", () => {
    clearTimeout(debounceTimer);
    searchArchive();
  });
  archiveSearch.hidden = false;
  if (archiveQuery.value.trim()) {
    searchArchive();
  }
  window.addEventListener("pageshow", event => {
    if (event.persisted && archiveQuery.value.trim() && archiveResults.hidden) {
      searchArchive();
    }
  });
}

initArchiveSearch();
