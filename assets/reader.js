(() => {
  const root = document.documentElement;
  const FONT_KEY = "archive-font-scale";
  const POS_KEY = "archive-read-positions";
  const SCALES = [0.92, 1, 1.1, 1.22];
  const MAX_SAVED = 80;

  const readJson = (key, fallback) => {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  };

  const writeJson = (key, value) => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // Storage may be unavailable in private browsing.
    }
  };

  const nearestScaleIndex = (value) => {
    const num = Number(value);
    let best = 1;
    let diff = Infinity;
    SCALES.forEach((scale, idx) => {
      const d = Math.abs(scale - num);
      if (d < diff) {
        diff = d;
        best = idx;
      }
    });
    return best;
  };

  let scaleIndex = 1;
  try {
    const saved = localStorage.getItem(FONT_KEY);
    if (saved) scaleIndex = nearestScaleIndex(saved);
  } catch {
    // Ignore storage errors.
  }
  root.style.setProperty("--article-scale", String(SCALES[scaleIndex]));

  document.addEventListener("DOMContentLoaded", () => {
    const article = document.querySelector("#archive-entries article");
    if (!article) return;

    // 1. Reading progress bar (fixed top 2px)
    const bar = document.createElement("div");
    bar.id = "read-progress";
    bar.setAttribute("aria-hidden", "true");
    bar.setAttribute("data-pagefind-ignore", "all");
    document.body.appendChild(bar);

    // 2. Floating mobile reader controls (A- / A+ / TOC / Top)
    const tocSource = document.querySelector(".article-toc #TableOfContents");
    const fab = document.createElement("div");
    fab.className = "reader-fab";
    fab.setAttribute("role", "toolbar");
    fab.setAttribute("aria-label", "阅读工具");
    fab.setAttribute("data-pagefind-ignore", "all");

    const smallerBtn = document.createElement("button");
    smallerBtn.type = "button";
    smallerBtn.textContent = "A-";
    smallerBtn.setAttribute("aria-label", "减小字号");

    const largerBtn = document.createElement("button");
    largerBtn.type = "button";
    largerBtn.textContent = "A+";
    largerBtn.setAttribute("aria-label", "增大字号");

    const syncScaleButtons = () => {
      smallerBtn.disabled = scaleIndex <= 0;
      largerBtn.disabled = scaleIndex >= SCALES.length - 1;
    };

    const setScale = (nextIdx) => {
      scaleIndex = Math.min(SCALES.length - 1, Math.max(0, nextIdx));
      const scale = SCALES[scaleIndex];
      root.style.setProperty("--article-scale", String(scale));
      try {
        localStorage.setItem(FONT_KEY, String(scale));
      } catch {
        // Ignore storage errors.
      }
      syncScaleButtons();
    };

    smallerBtn.addEventListener("click", () => setScale(scaleIndex - 1));
    largerBtn.addEventListener("click", () => setScale(scaleIndex + 1));
    syncScaleButtons();

    fab.appendChild(smallerBtn);
    fab.appendChild(largerBtn);

    if (tocSource) {
      const tocBtn = document.createElement("button");
      tocBtn.type = "button";
      tocBtn.className = "reader-fab-toc";
      tocBtn.textContent = "目录";
      tocBtn.setAttribute("aria-label", "打开文章目录");

      const tocDialog = document.createElement("dialog");
      tocDialog.id = "toc-modal";
      tocDialog.className = "toc-modal";
      tocDialog.setAttribute("aria-label", "文章目录");
      tocDialog.setAttribute("data-pagefind-ignore", "all");
      tocDialog.innerHTML =
        '<div class="toc-modal-bar"><strong>目录</strong>' +
        '<button type="button" data-close aria-label="关闭">关闭</button></div>' +
        '<div class="toc-modal-body"></div>';
      const tocClone = tocSource.cloneNode(true);
      tocClone.removeAttribute("id");
      tocDialog.querySelector(".toc-modal-body").appendChild(tocClone);
      document.body.appendChild(tocDialog);

      tocDialog.addEventListener("click", (event) => {
        if (event.target === tocDialog || event.target.closest("[data-close]")) {
          tocDialog.close();
          return;
        }
        if (event.target.closest("a")) tocDialog.close();
      });
      tocBtn.addEventListener("click", () => {
        if (!tocDialog.open) tocDialog.showModal();
      });
      fab.appendChild(tocBtn);
    }

    const topBtn = document.createElement("button");
    topBtn.type = "button";
    topBtn.className = "reader-fab-top";
    topBtn.textContent = "↑";
    topBtn.setAttribute("aria-label", "回到顶部");
    topBtn.hidden = true;
    topBtn.addEventListener("click", () => {
      const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
    });
    fab.appendChild(topBtn);
    document.body.appendChild(fab);

    // 3. Resume reading position per article (skip when explicit hash anchor is present)
    const pathKey = location.pathname;
    const savedMap = readJson(POS_KEY, {});
    const savedEntry = savedMap && typeof savedMap === "object" ? savedMap[pathKey] : null;
    if (!location.hash && savedEntry && typeof savedEntry.ratio === "number" && savedEntry.ratio > 0.03 && savedEntry.ratio < 0.96) {
      requestAnimationFrame(() => {
        const scrollable = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
        if (scrollable > 180) {
          window.scrollTo({ top: Math.round(scrollable * savedEntry.ratio), behavior: "auto" });
        }
      });
    }

    let saveTimer;
    let idleTimer;
    let lastScrollY = window.scrollY || 0;

    const scheduleIdle = () => {
      clearTimeout(idleTimer);
      idleTimer = setTimeout(() => {
        const y = window.scrollY || 0;
        const scrollable = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
        if (y > 40 && y < scrollable - 40 && !fab.matches(":hover") && !fab.contains(document.activeElement)) {
          fab.classList.add("is-idle");
        }
      }, 1800);
    };

    const revealFab = () => {
      fab.classList.remove("is-hidden", "is-idle");
      scheduleIdle();
    };

    fab.addEventListener("pointerenter", revealFab);
    fab.addEventListener("focusin", revealFab);
    fab.addEventListener("touchstart", revealFab, { passive: true });

    const updateProgress = () => {
      const scrollable = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
      const y = window.scrollY || 0;
      const ratio = scrollable > 0 ? Math.min(1, Math.max(0, y / scrollable)) : 0;
      bar.style.transform = `scaleX(${ratio.toFixed(4)})`;
      topBtn.hidden = y < 240;

      const delta = y - lastScrollY;
      if (y <= 40 || y >= scrollable - 40) {
        fab.classList.remove("is-hidden", "is-idle");
        clearTimeout(idleTimer);
      } else if (delta > 8) {
        fab.classList.add("is-hidden");
        fab.classList.remove("is-idle");
        clearTimeout(idleTimer);
      } else if (delta < -8) {
        revealFab();
      }
      lastScrollY = y;

      if (scrollable > 180) {
        clearTimeout(saveTimer);
        saveTimer = setTimeout(() => {
          const map = readJson(POS_KEY, {});
          if (ratio >= 0.96 || ratio <= 0.02) {
            delete map[pathKey];
          } else {
            map[pathKey] = { ratio: Number(ratio.toFixed(4)), t: Date.now() };
            const keys = Object.keys(map);
            if (keys.length > MAX_SAVED) {
              keys
                .sort((a, b) => (map[a]?.t || 0) - (map[b]?.t || 0))
                .slice(0, keys.length - MAX_SAVED)
                .forEach((k) => delete map[k]);
            }
          }
          writeJson(POS_KEY, map);
        }, 250);
      }
    };

    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
    updateProgress();
    scheduleIdle();
  });
})();
