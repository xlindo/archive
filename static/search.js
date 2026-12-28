const archiveSearch = document.getElementById("archive-search");
const archiveQuery = document.getElementById("archive-query");
const archiveStatus = document.getElementById("archive-search-status");
const archiveResults = document.getElementById("archive-search-results");
const archiveSearchPagination = document.getElementById("archive-search-pagination");
const archiveEntries = document.getElementById("archive-entries");

const SEARCH_PAGE_SIZE = 15;
const CJK_PHRASE_RE = /[\u4e00-\u9fff\u3400-\u4dbf]{2,}/;
let pagefindPromise;
let searchRevision = 0;
let debounceTimer;
let isComposing = false;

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

function parseMetaList(raw) {
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function appendExcerptMarkup(container, excerptHtml) {
  if (!excerptHtml) return;
  const doc = new DOMParser().parseFromString(excerptHtml, "text/html");
  for (const node of doc.body.childNodes) {
    if (node.nodeType === Node.TEXT_NODE) {
      container.append(node.textContent);
    } else if (node.nodeName === "MARK") {
      const mark = document.createElement("mark");
      mark.textContent = node.textContent;
      container.append(mark);
    } else if (node.textContent) {
      container.append(node.textContent);
    }
  }
}

function buildMetaElement(channels, date, pattern) {
  const meta = document.createElement("div");
  meta.className = "meta";
  for (const ch of channels) {
    const badge = document.createElement("a");
    badge.className = "channel";
    badge.href = ch.url;
    appendHighlighted(badge, ch.title, pattern);
    meta.append(badge);
  }
  if (date) {
    const time = document.createElement("time");
    time.dateTime = date;
    time.textContent = date;
    meta.append(time);
  }
  return meta;
}

function buildTagList(tags, pattern) {
  if (!tags.length) return null;
  const list = document.createElement("ul");
  list.className = "tag-list";
  list.setAttribute("aria-label", "文章标签");
  for (const tag of tags) {
    const li = document.createElement("li");
    const node = document.createElement(tag.url ? "a" : "span");
    if (tag.url) node.href = tag.url;
    appendHighlighted(node, tag.title, pattern);
    li.append(node);
    list.append(li);
  }
  return list;
}

function loadPagefind() {
  const pagefindUrl = archiveSearch?.dataset.pagefind;
  if (!pagefindUrl) return Promise.reject(new Error("Pagefind unavailable"));
  pagefindPromise ??= import(pagefindUrl)
    .then(async pf => {
      const basePath = pagefindUrl.replace(/[^/]+$/, "");
      const baseUrl = archiveSearch.dataset.baseurl || "/";
      const metaCacheTag = String(Math.floor(Date.now() / 300000));
      await pf.options({ basePath, baseUrl, metaCacheTag });
      await pf.init();
      return pf;
    })
    .catch(error => {
      pagefindPromise = undefined;
      throw error;
    });
  return pagefindPromise;
}

async function runPagefindSearch(pf, query, filters) {
  const options = { filters };
  if (!query) return (await pf.search(null, { filters, sort: { published: "desc" } })).results;
  const trimmed = query.trim();
  if (/^"[^"]+"$/.test(trimmed)) {
    const search = await pf.search(trimmed, options);
    return search.results ?? [];
  }

  const words = [...new Set(trimmed.split(/\s+/).filter(Boolean))];
  if (!words.length) return [];

  if (words.length === 1) {
    const term = CJK_PHRASE_RE.test(words[0]) ? `"${words[0]}"` : words[0];
    const search = await pf.search(term, options);
    return search.results ?? [];
  }

  if (!words.some(word => CJK_PHRASE_RE.test(word))) {
    const search = await pf.search(trimmed, options);
    return search.results ?? [];
  }

  const perWord = await Promise.all(
    words.map(word => {
      const term = CJK_PHRASE_RE.test(word) ? `"${word}"` : word;
      return pf.search(term, options).then(search => search.results ?? []);
    })
  );
  const maps = perWord.map(list => new Map(list.map(result => [result.id, result])));
  const intersected = [];
  for (const [id, result] of maps[0]) {
    if (maps.every(map => map.has(id))) {
      const score = maps.reduce((sum, map) => sum + (map.get(id).score || 0), 0);
      intersected.push({ ...result, score });
    }
  }
  return intersected.sort((a, b) => b.score - a.score);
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

async function renderSearchPage(results, words, pattern, page, revision) {
  const total = results.length;
  if (!total) {
    archiveResults.replaceChildren();
    archiveStatus.textContent = "没有找到匹配的文章。";
    archiveResults.hidden = true;
    if (archiveSearchPagination) {
      archiveSearchPagination.replaceChildren();
      archiveSearchPagination.hidden = true;
    }
    return;
  }

  const totalPages = Math.max(1, Math.ceil(total / SEARCH_PAGE_SIZE));
  const safePage = Math.min(Math.max(1, page), totalPages);
  const start = (safePage - 1) * SEARCH_PAGE_SIZE;
  const pageItems = await Promise.all(results.slice(start, start + SEARCH_PAGE_SIZE).map(item => item.data()));
  if (revision !== searchRevision) return;

  archiveResults.replaceChildren();
  archiveStatus.textContent = totalPages > 1
    ? `找到 ${total} 篇文章（第 ${safePage} / ${totalPages} 页）`
    : `找到 ${total} 篇文章`;

  const fragment = document.createDocumentFragment();
  for (const data of pageItems) {
    const item = document.createElement("li");
    const channels = parseMetaList(data.meta?.channels);
    const tags = parseMetaList(data.meta?.tags);
    const title = data.meta?.title || data.url;
    const meta = buildMetaElement(channels, data.meta?.date, pattern);

    const heading = document.createElement("h2");
    const link = document.createElement("a");
    link.href = data.url;
    appendHighlighted(link, title, pattern);
    heading.append(link);

    item.append(meta, heading);

    if (data.meta?.sections) {
      const section = JSON.parse(data.meta.sections)[studyFilters().section || "历史回顾"];
      if (section?.id) {
        const jump = document.createElement("a");
        jump.href = data.url + "#" + encodeURIComponent(section.id);
        jump.className = "study-jump";
        appendHighlighted(jump, section.title, pattern);
        item.append(jump);
      }
    }

    if (data.excerpt) {
      const snippet = document.createElement("p");
      snippet.className = "search-snippet";
      appendExcerptMarkup(snippet, data.excerpt);
      item.append(snippet);
    }

    const tagList = buildTagList(tags, pattern);
    if (tagList) item.append(tagList);

    fragment.append(item);
  }

  archiveResults.append(fragment);
  archiveResults.hidden = false;
  renderSearchPagination(total, safePage, async nextPage => {
    try {
      await renderSearchPage(results, words, pattern, nextPage, revision);
      if (revision === searchRevision) {
        archiveStatus.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    } catch {
      if (revision === searchRevision) archiveStatus.textContent = "暂时无法载入搜索结果，请稍后重试。";
    }
  });
}

const study = document.getElementById("study");
const studyForm = study?.querySelector("form");
function studyFilters() {
  if (!studyForm) return {};
  const filters = Object.fromEntries([...new FormData(studyForm)].filter(([, value]) => value));
  return filters;
}

function initStudy() {
  if (!studyForm) return;
  const params = new URLSearchParams(location.search);
  const selects = [...studyForm.querySelectorAll("select")];
  for (const select of selects) select.value = params.get(select.name) || "";
  for (const select of selects) if (select.selectedIndex < 0) select.selectedIndex = 0;
  if (params.has("q")) archiveQuery.value = params.get("q");
  const toggle = document.getElementById("filter-toggle");
  const expand = open => {
    study.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
  };
  toggle.hidden = false;
  toggle.addEventListener("click", () => expand(study.hidden));
  study.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      expand(false);
      toggle.focus();
    }
  });
  const current = document.querySelector(".channels [aria-current]");
  if (current) {
    const strip = current.parentElement;
    strip.scrollLeft = current.offsetLeft - strip.offsetLeft - (strip.clientWidth - current.offsetWidth) / 2;
  }
  studyForm.addEventListener("change", searchArchive);
  studyForm.addEventListener("reset", event => {
    event.preventDefault();
    for (const select of selects) select.selectedIndex = 0;
    archiveQuery.value = "";
    searchArchive();
  });
}

async function searchArchive() {
  const revision = ++searchRevision;
  const query = String(archiveQuery.value ?? "").normalize("NFKC").trim();
  const filters = studyFilters();
  const active = Boolean(query || Object.keys(filters).length);
  if (study) {
    document.getElementById("filter-toggle").classList.toggle("filtered", Object.keys(filters).length > 0);
    const url = new URL(location.href);
    for (const key of ["domain", "kind", "section", "month", "q"]) url.searchParams.delete(key);
    for (const [key, value] of Object.entries(filters)) url.searchParams.set(key, value);
    if (query) url.searchParams.set("q", query);
    history.replaceState(history.state, "", url);
    if (study.dataset.scope) filters.scope = study.dataset.scope;
  }
  if (archiveEntries) archiveEntries.hidden = active;
  archiveResults.hidden = true;
  archiveResults.replaceChildren();
  if (archiveSearchPagination) {
    archiveSearchPagination.replaceChildren();
    archiveSearchPagination.hidden = true;
  }
  archiveStatus.textContent = "";
  if (!active) return;

  archiveStatus.textContent = "正在搜索…";
  try {
    const pf = await loadPagefind();
    const results = await runPagefindSearch(pf, query, filters);
    if (revision !== searchRevision) return;

    const words = [...new Set(query.split(/\s+/).filter(Boolean).map(w => w.replace(/^"+|"+$/g, "")).filter(Boolean))];
    const pattern = buildHighlightPattern(words);
    await renderSearchPage(results, words, pattern, 1, revision);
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
  debounceTimer = setTimeout(searchArchive, 80);
}

function initArchiveSearch() {
  if (!archiveSearch || !archiveQuery || !archiveStatus || !archiveResults) return;

  archiveQuery.addEventListener("focus", () => { loadPagefind().catch(() => {}); }, { once: true });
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
  initStudy();
  if (archiveQuery.value.trim() || Object.keys(studyFilters()).length) {
    searchArchive();
  }
  window.addEventListener("pageshow", event => {
    if (event.persisted && archiveQuery.value.trim() && archiveResults.hidden) {
      searchArchive();
    }
  });
}

initArchiveSearch();
