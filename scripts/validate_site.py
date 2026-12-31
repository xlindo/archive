"""Check the Hugo candidate before it becomes a Pages artifact."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit

from sync_notion import PRIVATE

BASE_PATH = "/archive"
ARTICLE = re.compile(rf"{BASE_PATH}/articles/[0-9a-f]{{32}}/")
PAGEFIND_SUFFIXES = {".html", ".json", ".js", ".css", ".pf_meta", ".pf_filter", ".pf_fragment", ".pf_index", ".pagefind", ".wasm"}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(value for name, value in attrs if name in {"href", "src"} and value)


def validate_search_index(site, expected, require_pagefind=True):
    index = json.loads((site / "index.json").read_text())
    if not isinstance(index, list):
        raise ValueError("expected index.json to be a JSON list")
    urls = [item.get("url", "") for item in index]
    if (set(urls) != expected or len(urls) != len(expected)
            or any(not ARTICLE.fullmatch(url) for url in urls)
            or any(not item.get("title") for item in index)):
        raise ValueError("search index differs from candidate articles or has incomplete entries")

    if not require_pagefind:
        return

    pagefind_dir = site / "pagefind"
    if not (pagefind_dir / "pagefind.js").is_file() or not (pagefind_dir / "pagefind-entry.json").is_file():
        raise ValueError("missing Pagefind bundle in pagefind/")
    entry = json.loads((pagefind_dir / "pagefind-entry.json").read_text())
    total_pages = sum(lang.get("page_count", 0) for lang in (entry.get("languages") or {}).values())
    if total_pages != len(expected):
        raise ValueError(f"Pagefind indexed {total_pages} pages, expected {len(expected)}")


def validate(content, site, require_pagefind=True):
    expected = {f"{BASE_PATH}/articles/{path.stem}/" for path in content.glob("*.md")}
    validate_search_index(site, expected, require_pagefind=require_pagefind)
    rendered = {f"{BASE_PATH}/articles/{page.parent.name}/" for page in site.glob("articles/*/index.html")}
    if rendered != expected:
        raise ValueError("rendered article URLs differ from the candidate content")
    for asset in (".nojekyll", "index.html", "search.js"):
        if not (site / asset).is_file():
            raise ValueError(f"missing site asset {asset}")
    for path in site.rglob("*"):
        if path.is_symlink():
            raise ValueError("site contains a symbolic link")
        if not path.is_file():
            continue
        rel = path.relative_to(site)
        allowed_suffixes = (
            PAGEFIND_SUFFIXES
            if rel.parts[0] == "pagefind"
            else {".html", ".json", ".js", ".css", ".svg", ".png", ".webmanifest"}
        )
        if path.suffix not in allowed_suffixes and path.name != ".nojekyll":
            raise ValueError(f"site contains a non-public file type: {rel}")
        if path.suffix not in {".html", ".json", ".js", ".css", ".svg", ".webmanifest"}:
            continue
        text = path.read_text()
        if rel.parts[0] != "pagefind" and PRIVATE.search(text):
            raise ValueError(f"possible private URL or credential in {rel}")
        if path.suffix != ".html":
            continue
        links = Links()
        links.feed(text)
        origin = f"{BASE_PATH}/" + rel.as_posix()
        for url in links.urls:
            target = urlsplit(urljoin(f"https://xlindo.com{origin}", url))
            if target.hostname != "xlindo.com":
                continue
            target_path = unquote(target.path)
            if not (target_path == BASE_PATH or target_path.startswith(f"{BASE_PATH}/")):
                continue
            target_rel = target_path[len(BASE_PATH):].lstrip("/")
            local = site / target_rel
            if not local.is_file() and not (local / "index.html").is_file():
                raise ValueError(f"broken local link in {rel}")
    print(f"G5: {len(expected)} articles, Pagefind index and local links verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("content", type=Path)
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    try:
        validate(args.content, args.site)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"G5: {error}\n")
