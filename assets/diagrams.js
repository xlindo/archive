(() => {
  const modal = () => {
    let dialog = document.getElementById("diagram-modal");
    if (dialog) return dialog;
    dialog = document.createElement("dialog");
    dialog.id = "diagram-modal";
    dialog.className = "diagram-modal";
    dialog.setAttribute("aria-label", "图表放大查看");
    dialog.innerHTML =
      '<div class="diagram-modal-bar">' +
      '<div class="diagram-modal-actions">' +
      '<button type="button" data-zoom="out" aria-label="缩小">−</button>' +
      '<span class="diagram-zoom-level" aria-live="polite">适应</span>' +
      '<button type="button" data-zoom="in" aria-label="放大">+</button>' +
      '<button type="button" data-zoom="fit">适应窗口</button>' +
      '<button type="button" data-zoom="actual">原始尺寸</button>' +
      '</div>' +
      '<button type="button" data-close aria-label="关闭">关闭</button>' +
      '</div>' +
      '<div class="diagram-modal-stage"><img alt="Mermaid 图表"></div>';
    document.body.appendChild(dialog);
    dialog.addEventListener("click", event => {
      if (event.target === dialog || event.target.closest("[data-close]")) dialog.close();
    });
    return dialog;
  };

  const currentTheme = () => {
    const saved = document.documentElement.dataset.theme;
    if (saved === "light" || saved === "dark") return saved;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  };

  const openViewer = figure => {
    const dialog = modal();
    const light = figure.querySelector(".chart-light");
    const dark = figure.querySelector(".chart-dark");
    const source = (currentTheme() === "dark" && dark) ? dark : (light || dark);
    if (!source) return;

    const img = dialog.querySelector("img");
    const stage = dialog.querySelector(".diagram-modal-stage");
    const level = dialog.querySelector(".diagram-zoom-level");
    img.src = source.src;
    img.alt = source.alt || "Mermaid 图表";

    let mode = "fit";
    let scale = 1;
    let naturalWidth = source.naturalWidth || 0;

    const apply = () => {
      if (mode === "fit") {
        img.style.width = "auto";
        img.style.height = "auto";
        img.style.maxWidth = "100%";
        img.style.maxHeight = "100%";
        level.textContent = "适应";
      } else {
        const base = naturalWidth || img.naturalWidth || stage.clientWidth || 720;
        img.style.width = Math.round(base * scale) + "px";
        img.style.maxWidth = "none";
        img.style.maxHeight = "none";
        img.style.height = "auto";
        level.textContent = Math.round(scale * 100) + "%";
      }
    };

    const setScale = next => {
      mode = "manual";
      scale = Math.min(4, Math.max(0.4, Math.round(next * 10) / 10));
      apply();
    };

    img.onload = () => {
      naturalWidth = img.naturalWidth || naturalWidth;
      apply();
    };

    dialog.querySelector("[data-zoom=in]").onclick = () => setScale(mode === "fit" ? 1.2 : scale + 0.2);
    dialog.querySelector("[data-zoom=out]").onclick = () => setScale(mode === "fit" ? 0.8 : scale - 0.2);
    dialog.querySelector("[data-zoom=fit]").onclick = () => { mode = "fit"; scale = 1; apply(); };
    dialog.querySelector("[data-zoom=actual]").onclick = () => setScale(1);

    if (!dialog.open) dialog.showModal();
    apply();
  };

  const copyText = async text => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    area.remove();
  };

  document.addEventListener("click", event => {
    const zoomBtn = event.target.closest(".diagram-zoom");
    if (zoomBtn) {
      const figure = zoomBtn.closest(".diagram");
      if (figure) openViewer(figure);
      return;
    }
    const img = event.target.closest(".diagram-scroll img");
    if (img) {
      const figure = img.closest(".diagram");
      if (figure) openViewer(figure);
      return;
    }
    const copyBtn = event.target.closest(".diagram-copy");
    if (copyBtn) {
      const figure = copyBtn.closest(".diagram");
      const code = figure && figure.querySelector("pre code");
      if (!code) return;
      copyText(code.textContent).then(() => {
        const prev = copyBtn.textContent;
        copyBtn.textContent = "已复制";
        copyBtn.disabled = true;
        setTimeout(() => {
          copyBtn.textContent = prev;
          copyBtn.disabled = false;
        }, 1600);
      }).catch(() => {
        copyBtn.textContent = "复制失败";
        setTimeout(() => { copyBtn.textContent = "复制源码"; }, 1600);
      });
    }
  });
})();
