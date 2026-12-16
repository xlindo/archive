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


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(value for name, value in attrs if name in {"href", "src"} and value)


def validate(content, site):
    expected = {f"{BASE_PATH}/articles/{path.stem}/" for path in content.glob("*.md")}
    index = json.loads((site / "index.json").read_text())
    urls = [item["url"] for item in index]
    if (set(urls) != expected or len(urls) != len(expected)
            or any(not ARTICLE.fullmatch(url) for url in urls)
            or any(not item["title"] or not item["body"] for item in index)):
        raise ValueError("search index differs from candidate articles or has incomplete entries")
    rendered = {f"{BASE_PATH}/articles/{page.parent.name}/" for page in site.glob("articles/*/index.html")}
    if rendered != expected:
        raise ValueError("rendered article URLs differ from the candidate content")
    for asset in (".nojekyll", "index.html", "style.css", "theme.js", "search.js"):
        if not (site / asset).is_file():
            raise ValueError(f"missing site asset {asset}")
    for path in site.rglob("*"):
        if path.is_symlink() or (path.is_file() and path.suffix not in {".html", ".json", ".js", ".css"}
                                 and path.name != ".nojekyll"):
            raise ValueError("site contains a non-public file type or symbolic link")
        if not path.is_file():
            continue
        text = path.read_text()
        if PRIVATE.search(text):
            raise ValueError(f"possible private URL or credential in {path.relative_to(site)}")
        if path.suffix != ".html":
            continue
        links = Links()
        links.feed(text)
        origin = f"{BASE_PATH}/" + path.relative_to(site).as_posix()
        for url in links.urls:
            target = urlsplit(urljoin(f"https://xlindo.com{origin}", url))
            if target.hostname != "xlindo.com":
                continue
            target_path = unquote(target.path)
            if not (target_path == BASE_PATH or target_path.startswith(f"{BASE_PATH}/")):
                continue
            rel = target_path[len(BASE_PATH):].lstrip("/")
            local = site / rel
            if not local.is_file() and not (local / "index.html").is_file():
                raise ValueError(f"broken local link in {path.relative_to(site)}")
    print(f"G5: {len(expected)} articles, search index and local links verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("content", type=Path)
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    try:
        validate(args.content, args.site)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"G5: {error}\n")
