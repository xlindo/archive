import { chromium } from "playwright-core";
import { readFile, writeFile, readdir } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(process.argv[2], "articles");
const bundle = fileURLToPath(new URL("./node_modules/mermaid/dist/mermaid.min.js", import.meta.url));
const charts = /<figure class="?diagram"? data-diagram="?([A-Za-z0-9+/=]+)"?>(<pre>[\s\S]*?<\/pre>)<\/figure>/g;
let browser;
let count = 0;

async function render(source) {
  // Only the diagram text enters an isolated, offline page. Never insert SVG as active page markup.
  if (/%%\s*\{|^\s*---|^\s*click\s/im.test(source)) throw Error("directives and interactions are disabled");
  browser ??= await chromium.launch({ channel: "chrome" });
  const page = await browser.newPage({ offline: true });
  try {
    await page.route("**/*", route => route.abort());
    await page.addScriptTag({ path: bundle });
    return await page.evaluate(async text => {
      const results = [];
      for (const theme of ["default", "dark"]) {
        mermaid.initialize({ startOnLoad: false, securityLevel: "strict", theme,
          htmlLabels: false, flowchart: { htmlLabels: false }, suppressErrorRendering: true });
        const { svg } = await mermaid.render("chart-" + theme, text);
        const doc = new DOMParser().parseFromString(svg, "image/svg+xml");
        if (doc.querySelector("parsererror, script")) throw Error("invalid SVG");
        const box = doc.documentElement.viewBox.baseVal;
        if (!(box.width > 0 && box.height > 0)) throw Error("missing viewBox");
        doc.documentElement.setAttribute("width", Math.ceil(box.width));
        doc.documentElement.setAttribute("height", Math.ceil(box.height));
        results.push(new XMLSerializer().serializeToString(doc.documentElement));
      }
      return results;
    }, source);
  } finally {
    await page.close();
  }
}

try {
  for (const folder of await readdir(root)) {
    if (!/^[a-f0-9]{32}$/.test(folder)) continue;
    const path = join(root, folder, "index.html");
    const html = await readFile(path, "utf8");
    if (!html.includes("<figure class=diagram ") && !html.includes('<figure class="diagram" ')) continue;
    let output = html;
    for (const [match, encoded, code] of html.matchAll(charts)) {
      const source = Buffer.from(encoded, "base64").toString("utf8");
      const images = await render(source).catch(error => {
        throw Error("Mermaid render failed for " + folder, { cause: error });
      });
      const pictures = images.map((svg, i) =>
        '<img class="chart-' + (i ? "dark" : "light") + '" alt="Mermaid 图表" src="data:image/svg+xml;base64,' +
        Buffer.from(svg).toString("base64") + '">').join("");
      output = output.replace(match, () => '<figure class="diagram"><div class="diagram-scroll">' +
        pictures + '</div><div class="diagram-toolbar">' +
        '<button type="button" class="diagram-zoom">放大查看</button>' +
        '<button type="button" class="diagram-copy">复制源码</button>' +
        '</div><details><summary>Mermaid 源码</summary>' + code + '</details></figure>');
      count++;
    }
    if (/<figure [^>]*data-diagram=/.test(output)) throw Error("Unprocessed diagram in " + folder);
    await writeFile(path, output);
  }
} finally {
  await browser?.close();
}
console.log("Rendered " + count + " Mermaid diagrams");
