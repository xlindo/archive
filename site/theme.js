const root = document.documentElement;
const preference = window.matchMedia("(prefers-color-scheme: dark)");

try {
  const saved = localStorage.getItem("archive-theme");
  if (saved === "light" || saved === "dark") root.dataset.theme = saved;
} catch {
  // System preference remains available when storage is blocked.
}

document.addEventListener("DOMContentLoaded", () => {
  const searchBox = document.getElementById("archive-search");
  if (searchBox) searchBox.hidden = false;
  const button = document.getElementById("theme-toggle");

  function isDark() {
    return (root.dataset.theme ?? (preference.matches ? "dark" : "light")) === "dark";
  }

  function reflectTheme() {
    const dark = isDark();
    const label = dark ? "切换到浅色主题" : "切换到深色主题";
    button.dataset.dark = String(dark);
    button.setAttribute("aria-label", label);
    button.title = label;
  }

  button.addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    root.dataset.theme = next;
    try {
      localStorage.setItem("archive-theme", next);
    } catch {
      // The current page still uses the selected theme.
    }
    reflectTheme();
  });

  preference.addEventListener("change", reflectTheme);
  reflectTheme();
  button.hidden = false;
});
