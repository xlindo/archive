(() => {
  const ALLOWED_HOSTS = new Set(["xlindo.com", "www.xlindo.com", "localhost", "127.0.0.1"]);
  const API_BASE = "/api/archive/favorites";
  const TOKEN_KEYS = ["kewenlu_token", "marktutu_token"];
  const USER_KEYS = ["kewenlu_user", "marktutu_user"];

  const isSupportedHost = () => ALLOWED_HOSTS.has(location.hostname);

  const readSession = () => {
    try {
      for (let i = 0; i < TOKEN_KEYS.length; i++) {
        const token = localStorage.getItem(TOKEN_KEYS[i]);
        if (token) {
          let user = null;
          const rawUser = localStorage.getItem(USER_KEYS[i]);
          if (rawUser) {
            try {
              user = JSON.parse(rawUser);
            } catch {
              user = null;
            }
          }
          return { token, user, tokenKey: TOKEN_KEYS[i], userKey: USER_KEYS[i] };
        }
      }
    } catch {
      return null;
    }
    return null;
  };

  const clearSession = (session) => {
    try {
      if (session) {
        localStorage.removeItem(session.tokenKey);
        localStorage.removeItem(session.userKey);
      }
    } catch {
      // Ignore storage errors.
    }
  };

  const authUrl = () => {
    const redirect = location.pathname + location.search;
    return `/auth?appId=kewenlu&redirect=${encodeURIComponent(redirect)}`;
  };

  const apiFetch = async (path, options, token) => {
    const headers = Object.assign({}, options && options.headers, {
      Authorization: `Bearer ${token}`,
    });
    if (options && options.body && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }
    return fetch(path, Object.assign({}, options, { headers, cache: "no-store" }));
  };

  const setFavButtonState = (btn, saved, busy) => {
    btn.setAttribute("aria-pressed", saved ? "true" : "false");
    const label = btn.querySelector(".fav-label");
    const text = busy ? "处理中…" : saved ? "已收藏" : "收藏";
    if (label) {
      label.textContent = text;
    } else {
      btn.textContent = text;
    }
    btn.disabled = Boolean(busy);
  };

  const initArticleButton = () => {
    const btn = document.querySelector(".fav-btn");
    if (!btn) return;
    if (!isSupportedHost()) return;

    const statusEl = document.querySelector(".fav-status");
    const showStatus = (msg, withFavoritesLink) => {
      if (!statusEl) return;
      statusEl.textContent = "";
      if (withFavoritesLink) {
        statusEl.appendChild(document.createTextNode("已加入"));
        const link = document.createElement("a");
        link.className = "fav-status-link";
        link.href = "/archive/favorites/";
        link.textContent = "我的收藏";
        statusEl.appendChild(link);
        statusEl.appendChild(document.createTextNode("。"));
        statusEl.hidden = false;
        return;
      }
      statusEl.textContent = msg;
      statusEl.hidden = !msg;
    };

    const articleId = (btn.dataset.articleId || "").trim().toLowerCase();
    const title = (btn.dataset.articleTitle || "").trim();
    const channel = (btn.dataset.articleChannel || "").trim();
    const url = (btn.dataset.articleUrl || "").trim();
    if (!/^[0-9a-f]{32}$/.test(articleId)) return;

    btn.hidden = false;
    let saved = false;
    let session = readSession();
    setFavButtonState(btn, false, false);

    if (session) {
      apiFetch(API_BASE, { method: "GET" }, session.token)
        .then(async (res) => {
          if (res.status === 401) {
            session = null;
            return;
          }
          if (!res.ok) return;
          const data = await res.json();
          const list = Array.isArray(data.favorites) ? data.favorites : [];
          saved = list.some((item) => item && item.articleId === articleId);
          setFavButtonState(btn, saved, false);
        })
        .catch(() => {
          // Leave button interactive as un-synced state.
        });
    }

    btn.addEventListener("click", async () => {
      session = readSession();
      if (!session) {
        location.href = authUrl();
        return;
      }
      const nextSaved = !saved;
      showStatus("");
      setFavButtonState(btn, nextSaved, true);
      try {
        const res = nextSaved
          ? await apiFetch(
              API_BASE,
              {
                method: "POST",
                body: JSON.stringify({ articleId, title, channel, url }),
              },
              session.token
            )
          : await apiFetch(
              `${API_BASE}/${encodeURIComponent(articleId)}`,
              { method: "DELETE" },
              session.token
            );
        if (res.status === 401) {
          location.href = authUrl();
          return;
        }
        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          setFavButtonState(btn, saved, false);
          showStatus(
            res.status === 409 ? "收藏数量已达上限。" : errData.error || "操作失败，请稍后重试。"
          );
          return;
        }
        saved = nextSaved;
        setFavButtonState(btn, saved, false);
        if (saved) {
          showStatus("", true);
        } else {
          showStatus("已取消收藏。", false);
        }
      } catch {
        setFavButtonState(btn, saved, false);
        showStatus("网络异常，请稍后重试。");
      }
    });
  };

  const formatDate = (value) => {
    if (!value) return "";
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return String(value).slice(0, 10);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(
      d.getDate()
    ).padStart(2, "0")}`;
  };

  const initFavoritesPage = () => {
    const root = document.getElementById("favorites-page");
    if (!root) return;

    const barEl = document.getElementById("favorites-account");
    const statusEl = document.getElementById("favorites-status");
    const listEl = document.getElementById("favorites-list");

    const setStatus = (text, withLogin) => {
      statusEl.textContent = "";
      statusEl.hidden = !text && !withLogin;
      if (text) {
        const p = document.createElement("p");
        p.textContent = text;
        statusEl.appendChild(p);
      }
      if (withLogin) {
        const a = document.createElement("a");
        a.className = "fav-login-btn";
        a.href = authUrl();
        a.textContent = "登录查看我的收藏";
        statusEl.appendChild(a);
      }
    };

    const renderAccount = (session) => {
      barEl.textContent = "";
      barEl.hidden = !session;
      if (!session) return;
      const name =
        (session.user && (session.user.name || session.user.nickname || session.user.login)) ||
        "已登录用户";
      const span = document.createElement("span");
      span.className = "favorites-user";
      span.textContent = `当前账号：${name}`;
      const logoutBtn = document.createElement("button");
      logoutBtn.type = "button";
      logoutBtn.className = "fav-btn";
      logoutBtn.textContent = "退出";
      logoutBtn.addEventListener("click", () => {
        clearSession(session);
        renderAccount(null);
        listEl.textContent = "";
        setStatus("已退出登录。", true);
      });
      barEl.appendChild(span);
      barEl.appendChild(logoutBtn);
    };

    const renderList = (items, session) => {
      listEl.textContent = "";
      if (!items.length) {
        setStatus("暂无收藏文章。打开任意文章后点击「收藏」即可保存到这里。", false);
        return;
      }
      setStatus("", false);
      items.forEach((item) => {
        if (!item || !/^[0-9a-f]{32}$/.test(item.articleId || "")) return;
        const li = document.createElement("li");
        li.className = "favorites-item";

        const meta = document.createElement("div");
        meta.className = "meta";
        const parts = [];
        if (item.channel) parts.push(item.channel);
        const dateStr = formatDate(item.createdAt);
        if (dateStr) parts.push(`收藏于 ${dateStr}`);
        meta.textContent = parts.join(" · ");

        const row = document.createElement("div");
        row.className = "favorites-row";

        const h2 = document.createElement("h2");
        const link = document.createElement("a");
        link.href = `/archive/articles/${item.articleId}/`;
        link.textContent = item.title || item.articleId;
        h2.appendChild(link);

        const removeBtn = document.createElement("button");
        removeBtn.type = "button";
        removeBtn.className = "fav-remove-btn";
        removeBtn.textContent = "取消收藏";
        removeBtn.addEventListener("click", async () => {
          removeBtn.disabled = true;
          removeBtn.textContent = "处理中…";
          try {
            const res = await apiFetch(
              `${API_BASE}/${encodeURIComponent(item.articleId)}`,
              { method: "DELETE" },
              session.token
            );
            if (res.status === 401) {
              renderAccount(null);
              listEl.textContent = "";
              setStatus("登录状态已过期，请重新登录。", true);
              return;
            }
            if (!res.ok) {
              removeBtn.disabled = false;
              removeBtn.textContent = "取消收藏";
              return;
            }
            const remaining = items.filter((entry) => entry.articleId !== item.articleId);
            items.length = 0;
            remaining.forEach((entry) => items.push(entry));
            renderList(items, session);
          } catch {
            removeBtn.disabled = false;
            removeBtn.textContent = "取消收藏";
          }
        });

        row.appendChild(h2);
        row.appendChild(removeBtn);
        if (meta.textContent) li.appendChild(meta);
        li.appendChild(row);
        listEl.appendChild(li);
      });
    };

    if (!isSupportedHost()) {
      setStatus("收藏功能仅在 https://xlindo.com/archive/ 域名下可用。", false);
      return;
    }

    const session = readSession();
    if (!session) {
      setStatus("登录后可将文章收藏到你的统一账号中。", true);
      return;
    }

    renderAccount(session);
    setStatus("正在加载收藏…", false);
    apiFetch(API_BASE, { method: "GET" }, session.token)
      .then(async (res) => {
        if (res.status === 401) {
          renderAccount(null);
          setStatus("登录状态已过期，请重新登录。", true);
          return;
        }
        if (!res.ok) {
          setStatus("加载收藏失败，请稍后刷新重试。", false);
          return;
        }
        const data = await res.json();
        const items = Array.isArray(data.favorites) ? data.favorites : [];
        renderList(items, session);
      })
      .catch(() => {
        setStatus("网络异常，暂时无法加载收藏。", false);
      });
  };

  document.addEventListener("DOMContentLoaded", () => {
    initArticleButton();
    initFavoritesPage();
  });
})();
