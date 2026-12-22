"""Preflight the approved Notion databases or create a fresh Hugo content tree."""

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from uuid import UUID

from markdown_it import MarkdownIt
import yaml

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "是否 archive"
ARCHIVED = "已 archive"
WINDOW_SIZE = 10
REPORT_SECTIONS = {"要点", "产业动态", "学术研究", "开源生态", "产品与开发者", "社区热议", "本期小结"}
MARKDOWN = MarkdownIt("commonmark").enable("table")
PRIVATE = re.compile(
    r"(?i)(?:https?://[^\s<>]*\b(?:app\.notion\.com|notion\.so|notion\.site|notionusercontent\.com|notion-static\.com)\b"
    r"|\b(?:secret_|ntn_)[a-z0-9]{20,}|[?&](?:x-amz-|x-goog-|signature=)"
    r"|file://|(?:^|[\s(])/(?:Users|Volumes|private|home)/)"
)
EDITORIAL = re.compile(
    r"(?m)^\s*(?:[>#*\-]+\s*)*(?:其他部分|编辑资料|编辑备注|内部备注|插图建议|📷\s*插图建议|核验记录|往期阅读)(?:\s*[:：]|\s*$)"
)
REMOVABLE = re.compile(
    r"(?m)^ *(?:>\s*科文路[｜|].*|文\s*[｜|/]\s*看川足\s*|"
    r"(?:>\s*)?📷\s*插图建议.*|(?:资料来源|编辑|图)\s*[:：｜].*|"
    r"看川足｜和四川一起上场[！!]?|和四川一起上场[！!]?|关注四川足球，记录四川体育。) *$"
)


class SyncError(Exception):
    pass


class Notion:
    def __init__(self, token):
        self.token = token
        self.next_request = 0

    def __call__(self, path, payload=None, *, method=None):
        request = Request(
            f"https://api.notion.com/v1/{path}",
            method=method,
            data=None if payload is None else json.dumps(payload).encode(),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Notion-Version": "2026-12-01",
                "Content-Type": "application/json",
            },
        )
        for attempt in range(4):
            time.sleep(max(0, self.next_request - time.monotonic()))
            self.next_request = time.monotonic() + 0.36
            try:
                with urlopen(request, timeout=30) as response:
                    return json.load(response)
            except HTTPError as error:
                if error.code not in {429, 500, 502, 503, 504, 529} or attempt == 3:
                    raise SyncError(f"Notion returned HTTP {error.code}") from None
                retry_after = error.headers.get("Retry-After", "")
                time.sleep(int(retry_after) if retry_after.isdecimal() else 2 ** attempt)
            except (URLError, TimeoutError):
                raise SyncError("Notion connection failed") from None


def sources(get):
    config = json.loads((ROOT / "config/sources.json").read_text())
    seen_databases = set()
    for channel, settings in config.items():
        try:
            database_id = UUID(os.environ.get(settings["database_env"], "")).hex
        except ValueError:
            raise SyncError(f"G1 {channel}: configure {settings['database_env']} with the database UUID") from None
        if database_id in seen_databases:
            raise SyncError("G2: the channels must use distinct databases")
        seen_databases.add(database_id)
        try:
            database = get(f"databases/{database_id}")
            links = database["data_sources"]
            if len(links) != 1:
                raise SyncError("expected one data source in the approved database")
            source_id = UUID(links[0]["id"]).hex
            schema = get(f"data_sources/{source_id}")["properties"]
        except SyncError as error:
            raise SyncError(f"G1 {channel}: {error}") from None
        titles = [name for name, value in schema.items() if value["type"] == "title"]
        checkbox_names = [name if name in schema else name.replace(" ", "") for name in (ARCHIVE, ARCHIVED)]
        expected = dict.fromkeys(checkbox_names, {"checkbox"})
        expected.update({name: {"date"} for name in settings["dates"]})
        expected.update({name: {"select", "multi_select"} for name in settings["tags"]})
        if "topic" in settings:
            expected[settings["topic"]["property"]] = {"select"}
        if len(titles) != 1 or any(schema.get(name, {}).get("type") not in types
                                   for name, types in expected.items()):
            raise SyncError(f"G2 {channel}: unexpected title, archive checkboxes, date or tags schema")
        names = [titles[0], *expected]
        query = urlencode([("filter_properties", name) for name in names])
        yield channel, settings, titles[0], f"data_sources/{source_id}/query?{query}"


def checkbox(properties, name):
    # Accept the existing label with or without a space before "archive".
    field = properties.get(name) or properties[name.replace(" ", "")]
    if field["type"] != "checkbox" or type(field["checkbox"]) is not bool:
        raise SyncError("archive property is not a checkbox")
    return field


def latest_pages(get, path, date_fields, preflight=False, topic=None):
    remaining = 1 if preflight else WINDOW_SIZE
    request = {
        "sorts": [
            *({"property": date, "direction": "descending"} for date in date_fields),
            {"timestamp": "created_time", "direction": "descending"},
        ],
    }
    if topic:
        request["filter"] = {"property": topic["property"], "select": {"equals": topic["equals"]}}
    cursors = set()
    seen = set()
    while remaining:
        batch = get(path, {**request, "page_size": remaining})
        if batch.get("request_status", {}).get("type") == "incomplete":
            raise SyncError("G3: Notion query exceeded its result limit")
        rows = batch["results"]
        if len(rows) > remaining:
            raise SyncError("G3: Notion returned more pages than requested")
        for page in rows:
            if (page["object"] != "page" or page.get("in_trash") or page.get("is_archived")
                    or page.get("archived")):
                raise SyncError("G3: Notion returned an inactive article")
            if topic:
                value = page["properties"][topic["property"]]["select"]
                if not value or value["name"] != topic["equals"]:
                    raise SyncError("G3: Notion returned a report outside the configured topic")
            ident = UUID(page["id"]).hex
            if ident in seen:
                raise SyncError("G3: duplicate article ID")
            seen.add(ident)
            yield page, ident
        remaining -= len(rows)
        cursor = batch["next_cursor"]
        if not batch["has_more"]:
            if cursor is not None:
                raise SyncError("G3: inconsistent pagination")
            return
        if not cursor or cursor in cursors or not rows:
            raise SyncError("G3: invalid pagination in the latest article window")
        cursors.add(cursor)
        request["start_cursor"] = cursor


def mark_archived(notion, pending):
    marked = 0
    stale = []
    for raw_id, updated_at in pending.items():
        ident = UUID(raw_id).hex
        path = f"pages/{ident}"
        page = notion(path)
        props = page["properties"]
        done = checkbox(props, ARCHIVED)
        if done["checkbox"]:
            continue
        if (page.get("in_trash") or page.get("is_archived") or page.get("archived")
                or not checkbox(props, ARCHIVE)["checkbox"] or page["last_edited_time"] != updated_at):
            stale.append(ident)
            continue
        result = notion(path, {"properties": {done["id"]: {"checkbox": True}}}, method="PATCH")
        if not checkbox(result["properties"], ARCHIVED)["checkbox"]:
            raise SyncError("Notion did not confirm the archive checkbox update")
        marked += 1
    print(f"Marked {marked} Notion articles as archived")
    if stale:
        raise SyncError(f"{len(stale)} articles changed after selection and remain unmarked")


def report_body(raw, title):
    lines = raw.splitlines(keepends=True)
    tokens = MARKDOWN.parse(raw)
    heading_levels = [
        (token.tag, token.map, tokens[index + 1].content.strip())
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.level == 0
    ]
    start = 0
    if heading_levels and heading_levels[0][0] == "h1" and heading_levels[0][2] == title:
        _, (first, start), _ = heading_levels.pop(0)
        if "".join(lines[:first]).strip():
            raise SyncError("unexpected material before the daily report title")
    sections = [name for tag, _, name in heading_levels if tag == "h2"]
    body = "".join(lines[start:]).lstrip()
    if (not body.startswith(("覆盖时段：", "覆盖时段:")) or not sections or sections[0] != "要点"
            or any(tag == "h1" for tag, _, _ in heading_levels)
            or any(name not in REPORT_SECTIONS and not name.startswith(("历史回顾：", "历史回顾:"))
                   for name in sections)):
        raise SyncError("unexpected AI × EDA daily report structure")
    return body


def inline_code(match):
    code = match[1]
    ticks = re.findall(r"`+", code)
    fence = "`" * (max(map(len, ticks), default=0) + 1)
    if code.strip() and (code.startswith(("`", " ")) or code.endswith(("`", " "))):
        code = f" {code} "
    return f"{fence}{code}{fence}"


def reader_body(result, channel, title=None):
    if result["truncated"] or result["unknown_block_ids"] or result.get("warnings"):
        raise SyncError("incomplete Notion Markdown")
    raw = result["markdown"]
    if channel == "AI":
        body = report_body(re.sub(r"<br ?/?>", "  \n", raw), title)
    else:
        lines = raw.splitlines(keepends=True)
        tokens = MARKDOWN.parse(raw)
        headings = [
            (token.map[0], token.map[1], tokens[index + 1].content.strip())
            for index, token in enumerate(tokens)
            if token.type == "heading_open" and token.tag == "h1" and token.level == 0
        ]
        starts = [index for index, heading in enumerate(headings) if heading[2] == "正文"]
        if len(starts) != 1 or starts[0] + 1 == len(headings) or headings[starts[0] + 1][2] != "其他部分":
            raise SyncError("expected one 正文 section followed by 其他部分")
        start = headings[starts[0]][1]
        end = headings[starts[0] + 1][0]
        body = "".join(lines[start:end])
    # The football edition is text-only. Drop standalone Notion image blocks.
    if channel == "football":
        body = re.sub(r"(?ms)^ *<image\b[^>]*>.*?</image> *$", "", body)
        body = re.sub(r"(?m)^ *!\[[^\n]*\]\([^\n]*\) *$", "", body)
    body = REMOVABLE.sub("", body).strip()
    body = re.sub(r"(?m)^导语[｜|]\s*", "", body)
    body = re.sub(r"(?m)^•\s+", "- ", body)
    body = re.sub(r"<code>([^\n]+?)</code>", inline_code, body)
    for tag, marker in (("b", "**"), ("i", "*")):
        body = re.sub(fr"<{tag}>([^<>\n]+)</{tag}>", lambda match: marker + match[1] + marker, body)
    if not body or PRIVATE.search(body) or EDITORIAL.search(body):
        raise SyncError("empty body or possible private/editorial material")
    # Existing reports include HTTP citations and Notion-linked product names.
    schemes = {"https", "http"} if channel == "AI" else {"https"}
    for token in MARKDOWN.parse(body):
        if token.type == "html_block":
            raise SyncError("unsupported Notion block in reader body")
        for inline in token.children or ():
            if inline.type in {"html_inline", "image"}:
                raise SyncError("unsupported inline HTML or attachment in reader body")
            if inline.type == "link_open":
                href = inline.attrGet("href")
                target = urlsplit(href)
                if not href.startswith("#") and (target.scheme not in schemes or not target.hostname):
                    raise SyncError("unsupported or private article link")
    return body


def article(get, channel, settings, title_name, page, ident):
    props = page["properties"]
    title = "".join(span["plain_text"] for span in props[title_name]["title"]).strip()
    dates = [props[name]["date"] for name in settings["dates"]]
    date = next((entry["start"] for entry in dates if entry), None)
    date = settings.get("date_overrides", {}).get(ident, date)
    if not title or not date:
        raise SyncError("missing public title or publication date")
    date = datetime.fromisoformat(date)
    if date.tzinfo is not None:
        date = date.astimezone(timezone(timedelta(hours=8)))
    tags = []
    for name in settings["tags"]:
        field = props[name]
        values = field["multi_select"] if field["type"] == "multi_select" else [field["select"]]
        tags.extend(item["name"] for item in values if item)
    metadata = {
        "title": title, "date": date.date().isoformat(), "channels": [channel],
        "tags": list(dict.fromkeys([*tags, *settings.get("fixed_tags", [])])), "url": f"/articles/{ident}/",
    }
    body = reader_body(get(f"pages/{ident}/markdown"), channel, title)
    header = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False)
    return f"---\n{header}---\n\n{body}\n"


def synchronize(get, token, destination, baseline=None):
    approved = {}
    for channel, settings, title, query in sources(get):
        for page, ident in latest_pages(
            get, query, settings["dates"], preflight=destination is None, topic=settings.get("topic")
        ):
            props = page["properties"]
            requested = checkbox(props, ARCHIVE)["checkbox"]
            done = checkbox(props, ARCHIVED)["checkbox"]
            if destination is None or not requested or done:
                continue
            if ident in approved:
                raise SyncError(f"G3 {channel}: duplicate article ID")
            approved[ident] = channel, settings, title, page
        print(f"G1–G2 {channel}: database schema and latest-article query OK", flush=True)
    if destination is None:
        return {}

    baseline = baseline or ROOT / "content"
    articles = {}
    for ident, (channel, settings, title, page) in approved.items():
        existing = baseline / f"{ident}.md"
        if existing.is_file():
            head = yaml.safe_load(existing.read_text(encoding="utf-8").split("---", 2)[1])
            if head["channels"] != [channel]:
                raise SyncError(f"G3 {channel}: article ID collides with another channel")
        try:
            contents = article(get, channel, settings, title, page, ident)
            if token in contents or PRIVATE.search(contents):
                raise SyncError("possible credential or private URL")
        except SyncError as error:
            raise SyncError(f"G4 {channel} /articles/{ident}/: {error}") from None
        articles[ident] = contents

    pending = {ident: page["last_edited_time"] for ident, (_, _, _, page) in approved.items()}
    shutil.copytree(baseline, destination)
    for ident, contents in sorted(articles.items()):
        (destination / f"{ident}.md").write_text(contents, encoding="utf-8")
    print(f"G3–G4: {len(approved)} eligible Notion articles in the latest windows")
    return pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--output", type=Path, help="new directory for the candidate content")
    mode.add_argument("--mark-published", type=Path, help="mark the verified deployment's pending pages")
    parser.add_argument("--pending", type=Path, help="write pending checkbox updates outside the candidate site")
    args = parser.parse_args()
    if args.pending and not args.output:
        parser.error("--pending requires --output")
    token = os.environ.get("NOTION_TOKEN", "").strip()
    if not token:
        parser.exit(1, "G1: NOTION_TOKEN is missing\n")
    try:
        notion = Notion(token)
        if args.mark_published:
            mark_archived(notion, json.loads(args.mark_published.read_text()))
        else:
            pending = synchronize(notion, token, args.output)
            if args.pending:
                args.pending.write_text(json.dumps(pending), encoding="utf-8")
    except SyncError as error:
        parser.exit(1, f"{error}\n")
    except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError):
        parser.exit(1, "Sync stopped: unexpected Notion response or unreadable local content\n")


if __name__ == "__main__":
    main()
