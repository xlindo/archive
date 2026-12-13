const archiveSearch = document.getElementById("archive-search");
const archiveQuery = document.getElementById("archive-query");
const archiveStatus = document.getElementById("archive-search-status");
const archiveResults = document.getElementById("archive-search-results");
const archiveEntries = document.getElementById("archive-entries");
let searchIndex;
let searchRevision = 0;

function normalizeSearch(text) {
  return text.normalize("NFKC").toLowerCase();
}

async function searchArchive() {
  const revision = ++searchRevision;
  const query = normalizeSearch(archiveQuery.value).trim();
  archiveEntries.hidden = Boolean(query);
  archiveResults.hidden = true;
  archiveResults.replaceChildren();
  archiveStatus.textContent = "";
  if (!query) return;

  archiveStatus.textContent = "正在搜索…";
  searchIndex ??= fetch(archiveSearch.dataset.index)
    .then(response => {
      if (!response.ok) throw new Error("Search index unavailable");
      return response.json();
    })
    .then(articles => articles.map(article => ({
      ...article,
      keywords: normalizeSearch([article.title, ...article.tags, article.summary, article.body].join(" ")),
    })))
    .catch(error => {
      searchIndex = undefined;
      throw error;
    });

  try {
    const articles = await searchIndex;
    if (revision !== searchRevision) return;
    const words = query.split(/\s+/);
    const matches = articles.filter(article => words.every(word => article.keywords.includes(word)));
    archiveStatus.textContent = matches.length ? `找到 ${matches.length} 篇文章` : "没有找到匹配的文章。";
    for (const article of matches) {
      const item = document.createElement("li");
      const heading = document.createElement("h2");
      const link = document.createElement("a");
      link.href = article.url;
      link.textContent = article.title;
      heading.append(link);
      const detail = document.createElement("p");
      detail.textContent = [article.date, ...article.tags].join(" · ");
      item.append(heading, detail);
      archiveResults.append(item);
    }
    archiveResults.hidden = matches.length === 0;
  } catch {
    if (revision === searchRevision) archiveStatus.textContent = "暂时无法载入搜索索引，请稍后重试。";
  }
}

archiveQuery.addEventListener("input", searchArchive);
archiveSearch.hidden = false;
