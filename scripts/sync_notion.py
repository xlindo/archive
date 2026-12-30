"""Preflight the approved Notion databases or create a fresh Hugo content tree."""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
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
MAX_BATCH = 50
STATE_VERSION = 1
STATE_PATH = ROOT / "config/sync-state.json"
REPORT_KINDS = ("日报", "周报", "月报", "经典回顾", "技术精读")
REPORT_SECTIONS = {"历史回顾", "基础巩固", "业界观点", "核心推导", "算例与反例", "复习题", "参考资料", "趋势与分歧", "要点", "产业动态", "学术研究", "开源生态", "产品与开发者", "社区热议", "本期小结"}
MARKDOWN = MarkdownIt("commonmark").enable("table")
PRIVATE = re.compile(
    r"(?i)(?:https?://[^\s<>]*\b(?:app\.notion\.com|notion\.so|notion\.site|notionusercontent\.com|notion-static\.com)\b"
    r"|\b(?:secret_|ntn_)[a-z0-9]{20,}|[?&](?:x-amz-|x-goog-|signature=)"
    r"|file://|(?:^|[\s(])/(?:Users|Volumes|private|home)/)"
)
EDITORIAL = re.compile(
    r"(?m)^\s*(?:[>#*\-]+\s*)*(?:其他部分|非正文|编辑资料|编辑备注|内部备注|插图建议|📷\s*插图建议|核验记录|往期阅读)(?:\s*[:：]|\s*$)"
)
REMOVABLE = re.compile(
    r"(?m)^ *(?:>\s*科文路[｜|].*|科文路[｜|]\d{4}年\d{1,2}月\d{1,2}日|\d{4}-\d{2}-\d{2}\s+科文路|文\s*[｜|/]\s*看川足\s*|"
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
        if "topics" in settings:
            expected["报告主题"] = {"select"}
            for field, kind in (("技术标签", "multi_select"), ("报告类型", "select")):
                if field in schema:
                    expected[field] = {kind}
        if len(titles) != 1 or any(schema.get(name, {}).get("type") not in types
                                   for name, types in expected.items()):
            raise SyncError(f"G2 {channel}: unexpected title, archive checkboxes, date or tags schema")
        names = [titles[0], *expected]
        query = urlencode([("filter_properties", name) for name in names])
        path = f"data_sources/{source_id}/query?{query}"
        for topic in settings.get("topics", [None]):
            yield channel, settings, titles[0], path, topic


def checkbox(properties, name):
    # Accept the existing label with or without a space before "archive".
    field = properties.get(name) or properties[name.replace(" ", "")]
    if field["type"] != "checkbox" or type(field["checkbox"]) is not bool:
        raise SyncError("archive property is not a checkbox")
    return field


def _effective_sort_key(page, date_fields):
    props = page.get("properties") or {}
    for field in date_fields:
        entry = (props.get(field) or {}).get("date")
        if entry and entry.get("start"):
            raw = entry["start"]
            parsed = parse_timestamp(raw)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            break
    else:
        parsed = datetime.min.replace(tzinfo=timezone.utc)
    created_raw = page.get("created_time")
    created = parse_timestamp(created_raw) if created_raw else datetime.min.replace(tzinfo=timezone.utc)
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    return (parsed, created)


def _query_window(get, path, sorts, remaining, topic=None):
    request = {"sorts": sorts}
    if topic:
        request["filter"] = {"property": "报告主题", "select": {"equals": topic}}
    cursors = set()
    seen = set()
    rows_out = []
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
                value = page["properties"]["报告主题"]["select"]
                if not value or value["name"] != topic:
                    raise SyncError("G3: Notion returned a report outside the configured topic")
            ident = UUID(page["id"]).hex
            if ident in seen:
                raise SyncError("G3: duplicate article ID")
            seen.add(ident)
            rows_out.append((page, ident))
        remaining -= len(rows)
        cursor = batch["next_cursor"]
        if not batch["has_more"]:
            if cursor is not None:
                raise SyncError("G3: inconsistent pagination")
            return rows_out
        if not cursor or cursor in cursors or not rows:
            raise SyncError("G3: invalid pagination in the latest article window")
        cursors.add(cursor)
        request["start_cursor"] = cursor
    return rows_out


def latest_pages(get, path, date_fields, preflight=False, topic=None):
    remaining = 1 if preflight else WINDOW_SIZE
    if preflight or len(date_fields) == 1:
        sorts = [
            *({"property": date, "direction": "descending"} for date in date_fields),
            {"timestamp": "created_time", "direction": "descending"},
        ]
        yield from _query_window(get, path, sorts, remaining, topic=topic)
        return
    # Multi-date sources (e.g., football: 实际发布时间 fallback 发布日期) cannot
    # rely on a single multi-column Notion sort because NULL primary dates always
    # sink below older non-NULL rows. Merge each field's top WINDOW_SIZE window
    # and keep strictly the top WINDOW_SIZE by effective publication date.
    merged = {}
    for field in date_fields:
        sorts = [
            {"property": field, "direction": "descending"},
            {"timestamp": "created_time", "direction": "descending"},
        ]
        for page, ident in _query_window(get, path, sorts, WINDOW_SIZE, topic=topic):
            merged.setdefault(ident, page)
    ranked = sorted(
        merged.items(),
        key=lambda item: _effective_sort_key(item[1], date_fields),
        reverse=True,
    )
    for ident, page in ranked[:WINDOW_SIZE]:
        yield page, ident


def content_hash(text):
    parts = text.split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
    meta = yaml.safe_load(parts[1])
    if not isinstance(meta, dict):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
    date_val = meta.get("date")
    if hasattr(date_val, "isoformat"):
        date_val = date_val.isoformat()
    payload = {
        "title": str(meta.get("title", "")).strip(),
        "date": str(date_val if date_val is not None else "").strip(),
        "channels": list(meta.get("channels") or []),
        "tags": list(meta.get("tags") or []),
        "body": parts[2].strip(),
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def load_state(path):
    if path is None or not path.is_file():
        return {"version": STATE_VERSION, "watermarks": {}, "articles": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != STATE_VERSION:
        raise SyncError("G3: unsupported sync state format")
    return {
        "version": STATE_VERSION,
        "watermarks": dict(data.get("watermarks") or {}),
        "articles": dict(data.get("articles") or {}),
    }


def save_state(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def max_timestamp(left, right):
    if not left:
        return right
    if not right:
        return left
    return right if parse_timestamp(right) > parse_timestamp(left) else left


def init_state(state_path, baseline_dir, watermark):
    # Validate timestamp format early.
    parse_timestamp(watermark)
    config = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
    watermarks = {}
    for channel, settings in config.items():
        for topic in settings.get("topics", [None]):
            watermarks[topic or channel] = watermark
    articles = {}
    if baseline_dir.is_dir():
        for md in sorted(baseline_dir.glob("*.md")):
            articles[md.stem] = {
                "content_sha256": content_hash(md.read_text(encoding="utf-8")),
                "edited_at": None,
            }
    save_state(state_path, {"version": STATE_VERSION, "watermarks": watermarks, "articles": articles})
    print(f"Initialized sync state with {len(articles)} baseline articles and {len(watermarks)} watermarks")


def edited_pages(get, path, watermark, topic=None):
    filters = [
        {"timestamp": "last_edited_time", "last_edited_time": {"on_or_after": watermark}},
        {"property": ARCHIVE, "checkbox": {"equals": True}},
    ]
    if topic:
        filters.append({"property": "报告主题", "select": {"equals": topic}})
    request = {
        "filter": {"and": filters},
        "sorts": [{"timestamp": "last_edited_time", "direction": "ascending"}],
        "page_size": 100,
    }
    cursors = set()
    seen = set()
    while True:
        batch = get(path, request)
        if batch.get("request_status", {}).get("type") == "incomplete":
            raise SyncError("G3: Notion incremental query exceeded its result limit")
        rows = batch["results"]
        for page in rows:
            if (page["object"] != "page" or page.get("in_trash") or page.get("is_archived")
                    or page.get("archived")):
                continue
            if topic:
                value = page["properties"]["报告主题"]["select"]
                if not value or value["name"] != topic:
                    raise SyncError("G3: Notion returned a report outside the configured topic")
            ident = UUID(page["id"]).hex
            if ident in seen:
                raise SyncError("G3: duplicate article ID in incremental query")
            seen.add(ident)
            yield page, ident
        cursor = batch["next_cursor"]
        if not batch["has_more"]:
            if cursor is not None:
                raise SyncError("G3: inconsistent pagination in incremental query")
            return
        if not cursor or cursor in cursors or not rows:
            raise SyncError("G3: invalid pagination in incremental query")
        cursors.add(cursor)
        request["start_cursor"] = cursor


def mark_archived(notion, pending, state_path=None):
    legacy = bool(pending) and all(isinstance(v, str) for v in pending.values())
    if legacy:
        articles = {ident: {"edited_at": ts, "needs_mark": True} for ident, ts in pending.items()}
        noop_articles = {}
        watermarks = {}
    else:
        articles = pending.get("articles") or {}
        noop_articles = pending.get("noop_articles") or {}
        watermarks = pending.get("watermarks") or {}

    marked = 0
    stale = []
    updated_entries = {}
    for raw_id, meta in articles.items():
        ident = UUID(raw_id).hex
        expected_at = meta["edited_at"]
        path = f"pages/{ident}"
        page = notion(path)
        props = page["properties"]
        done = checkbox(props, ARCHIVED)
        if (page.get("in_trash") or page.get("is_archived") or page.get("archived")
                or not checkbox(props, ARCHIVE)["checkbox"] or page["last_edited_time"] != expected_at):
            stale.append(ident)
            continue
        post_edited_at = page["last_edited_time"]
        if meta.get("needs_mark", True) and not done["checkbox"]:
            result = notion(path, {"properties": {done["id"]: {"checkbox": True}}}, method="PATCH")
            if not checkbox(result["properties"], ARCHIVED)["checkbox"]:
                raise SyncError("Notion did not confirm the archive checkbox update")
            post_edited_at = result.get("last_edited_time", post_edited_at)
            marked += 1
        updated_entries[ident] = {
            "edited_at": post_edited_at,
            **({"content_sha256": meta["content_sha256"]} if "content_sha256" in meta else {}),
        }
    print(f"Marked {marked} Notion articles as archived")
    if stale:
        raise SyncError(f"{len(stale)} articles changed after selection and remain unmarked")

    if state_path is not None and not legacy:
        state = load_state(state_path)
        changed = False
        for ident, entry in noop_articles.items():
            if state["articles"].get(ident) != entry:
                state["articles"][ident] = entry
                changed = True
        for ident, entry in updated_entries.items():
            if state["articles"].get(ident) != entry:
                state["articles"][ident] = entry
                changed = True
        for scope, candidate in watermarks.items():
            merged = max_timestamp(state["watermarks"].get(scope), candidate)
            if merged != state["watermarks"].get(scope):
                state["watermarks"][scope] = merged
                changed = True
        if changed:
            save_state(state_path, state)
            print(f"Updated sync state: {len(updated_entries)} published, {len(noop_articles)} unchanged")


def report_body(raw, title, report_kind=None):
    lines = raw.splitlines(keepends=True)
    tokens = MARKDOWN.parse(raw)
    heading_levels = [
        (token.tag, token.map, tokens[index + 1].content.strip())
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.level == 0
    ]
    # Always truncate at the first H1 "# 非正文" (or "# 其他部分") without requiring "# 正文".
    cut = next(
        (span[0] for tag, span, name in heading_levels if tag == "h1" and name in ("非正文", "其他部分")),
        None,
    )
    if cut is not None:
        lines = lines[:cut]
        raw = "".join(lines)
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
    elif heading_levels and heading_levels[0][0] == "h1" and heading_levels[0][2] == "正文":
        _, (first, start), _ = heading_levels.pop(0)
        if "".join(lines[:first]).strip():
            raise SyncError("unexpected material before the 正文 heading")
    sections = [name for tag, _, name in heading_levels if tag == "h2"]
    body = "".join(lines[start:]).lstrip()
    if any(tag == "h1" for tag, _, _ in heading_levels):
        raise SyncError("unexpected research report structure")
    if report_kind == "技术精读":
        if not body or not sections:
            raise SyncError("unexpected research report structure")
        return body
    if (not body.startswith(("覆盖时段：", "覆盖时段:")) or not sections or sections[0] != "要点"
            or any(name not in REPORT_SECTIONS and not name.startswith(("历史回顾：", "历史回顾:", "基础巩固：", "基础巩固:"))
                   for name in sections)):
        raise SyncError("unexpected research report structure")
    return body


def inline_code(match):
    code = match[1]
    ticks = re.findall(r"`+", code)
    fence = "`" * (max(map(len, ticks), default=0) + 1)
    if code.strip() and (code.startswith(("`", " ")) or code.endswith(("`", " "))):
        code = f" {code} "
    return f"{fence}{code}{fence}"


def reader_body(result, channel, title=None, report_kind=None):
    if result["truncated"] or result["unknown_block_ids"] or result.get("warnings"):
        raise SyncError("incomplete Notion Markdown")
    raw = re.sub(r"(?m)^ *<p\s*/> *\r?\n?", "", result["markdown"])
    if channel == "AI":
        body = report_body(re.sub(r"<br ?/?>", "  \n", raw), title, report_kind=report_kind)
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
    for tag in ("b", "i"):
        body = re.sub(fr"</{tag}><{tag}>", "", body)
    for tag, marker in (("b", "**"), ("i", "*")):
        body = re.sub(fr"<{tag}>((?:`[^`\n]*`|[^<\n])+?)</{tag}>", lambda match: marker + match[1] + marker, body)
    if not body or PRIVATE.search(body) or EDITORIAL.search(body):
        raise SyncError("empty body or possible private/editorial material")
    plain_body = re.sub(r"(?ms)^(?:```|~~~).*?^(?:```|~~~)\s*$", "", body)
    plain_body = re.sub(r"`+[^`\n]+`+", "", plain_body)
    if r"\*\*" in plain_body:
        raise SyncError("escaped bold marker in reader body")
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
    raw_title = "".join(span["plain_text"] for span in props[title_name]["title"]).strip()
    title = re.sub(r"\s+\|\s+", "｜", raw_title)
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
    kind = None
    if channel == "AI":
        explicit = (props.get("报告类型", {}).get("select") or {}).get("name")
        matches = [item for item in REPORT_KINDS if item in re.split(r"[｜|]", title)[0]]
        kind = explicit or (matches[0] if len(matches) == 1 else None)
        if kind not in REPORT_KINDS or (matches and kind not in matches):
            raise SyncError("missing or inconsistent report type")
        tags.append(kind)
        for item in props.get("技术标签", {}).get("multi_select", []):
            tag = item["name"].strip()
            if tag and tag not in (*settings["topics"], *REPORT_KINDS):
                tags.append(tag)
    metadata = {
        "title": title, "date": date.date().isoformat(), "channels": [channel],
        "tags": list(dict.fromkeys(tags)), "url": f"/articles/{ident}/",
    }
    body = reader_body(get(f"pages/{ident}/markdown"), channel, raw_title, report_kind=kind)
    header = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False)
    return f"---\n{header}---\n\n{body}\n"


def page_title_text(properties, title_name):
    return "".join(span["plain_text"] for span in properties[title_name]["title"]).strip()


def log_candidates(candidates):
    for item in candidates:
        print(
            f"  - {item['id']} | {item['scope']} | in_baseline={item['in_baseline']} "
            f"| in_latest_10={item['in_latest_10']} | reason={item['reason']} "
            f"| change={item['change_type']} | {item['title']}",
            flush=True,
        )


def synchronize(get, token, destination, baseline=None, state_path=None, dry_run=False):
    inspect_mode = destination is not None or dry_run
    state = load_state(state_path) if inspect_mode else {"version": STATE_VERSION, "watermarks": {}, "articles": {}}
    known_articles = state["articles"]
    baseline = baseline or ROOT / "content"
    approved = {}
    anomalies = []
    candidate_watermarks = {}
    for channel, settings, title, query, topic in sources(get):
        scope = topic or channel
        scope_pages = []
        seen_scope = set()
        for page, ident in latest_pages(
            get, query, settings["dates"], preflight=not inspect_mode, topic=topic
        ):
            seen_scope.add(ident)
            scope_pages.append((page, ident, True))
        if inspect_mode:
            watermark = state["watermarks"].get(scope)
            if watermark:
                for page, ident in edited_pages(get, query, watermark, topic=topic):
                    if ident not in seen_scope:
                        seen_scope.add(ident)
                        scope_pages.append((page, ident, False))
        max_seen_edit = state["watermarks"].get(scope)
        for page, ident, in_latest_10 in scope_pages:
            if not inspect_mode:
                continue
            props = page["properties"]
            requested = checkbox(props, ARCHIVE)["checkbox"]
            done = checkbox(props, ARCHIVED)["checkbox"]
            edited_at = page["last_edited_time"]
            if not requested:
                # Never auto-delete already published articles when unchecked.
                continue
            in_baseline = (baseline / f"{ident}.md").is_file()
            if not in_baseline:
                if done:
                    label = page_title_text(props, title)
                    msg = f"G3 anomaly: {scope} /articles/{ident}/ ({label}) has 已archive=true but is absent from public baseline; skipped"
                    anomalies.append(msg)
                    print(msg, flush=True)
                    continue
                if not in_latest_10:
                    # Historical revision channel must NEVER publish never-published articles.
                    continue
            max_seen_edit = max_timestamp(max_seen_edit, edited_at)
            if ident in approved:
                raise SyncError(f"G3 {channel}: duplicate article ID")
            known = known_articles.get(ident)
            if done and in_baseline and known and known.get("edited_at") == edited_at:
                # Unchanged since last verified sync/writeback; avoid refetching body.
                continue
            reason = "new_in_latest_10" if (in_latest_10 and not done) else "historical_revision"
            if in_latest_10 and done:
                reason = "latest_10_revision"
            approved[ident] = (channel, settings, title, page, done, scope, in_baseline, in_latest_10, reason)
        if inspect_mode and max_seen_edit:
            candidate_watermarks[scope] = max_seen_edit
        print(f"G1–G2 {scope}: database schema and latest-article query OK", flush=True)
    if not inspect_mode:
        return {}

    articles = {}
    pending_articles = {}
    noop_articles = {}
    candidate_log = []
    for ident, (channel, settings, title, page, done, scope, in_baseline, in_latest_10, reason) in approved.items():
        existing = baseline / f"{ident}.md"
        existing_sha = None
        existing_meta = None
        existing_body = None
        if existing.is_file():
            existing_text = existing.read_text(encoding="utf-8")
            parts = existing_text.split("---", 2)
            existing_meta = yaml.safe_load(parts[1])
            existing_body = parts[2].strip()
            if existing_meta["channels"] != [channel]:
                raise SyncError(f"G3 {channel}: article ID collides with another channel")
            existing_sha = content_hash(existing_text)
        try:
            contents = article(get, channel, settings, title, page, ident)
            if token in contents or PRIVATE.search(contents):
                raise SyncError("possible credential or private URL")
        except SyncError as error:
            raise SyncError(f"G4 {channel} /articles/{ident}/: {error}") from None
        sha = content_hash(contents)
        known_sha = (known_articles.get(ident) or {}).get("content_sha256") or existing_sha
        if done and in_baseline and known_sha == sha:
            # Only non-public metadata changed; refresh edited_at without republishing.
            noop_articles[ident] = {"edited_at": page["last_edited_time"], "content_sha256": sha}
            continue
        new_parts = contents.split("---", 2)
        new_meta = yaml.safe_load(new_parts[1])
        new_body = new_parts[2].strip()
        if not in_baseline:
            change_type = "new"
        else:
            changes = []
            if existing_body != new_body:
                changes.append("body")
            if str(existing_meta.get("title", "")).strip() != str(new_meta.get("title", "")).strip():
                changes.append("title")
            old_date = existing_meta.get("date").isoformat() if hasattr(existing_meta.get("date"), "isoformat") else str(existing_meta.get("date", ""))
            new_date = new_meta.get("date").isoformat() if hasattr(new_meta.get("date"), "isoformat") else str(new_meta.get("date", ""))
            if old_date != new_date:
                changes.append("date")
            if list(existing_meta.get("tags") or []) != list(new_meta.get("tags") or []):
                changes.append("tags")
            change_type = "+".join(changes) if changes else "unmarked_resync"
        candidate_log.append({
            "id": ident,
            "scope": scope,
            "title": str(new_meta.get("title", "")).strip(),
            "in_baseline": in_baseline,
            "in_latest_10": in_latest_10,
            "reason": reason,
            "change_type": change_type,
        })
        articles[ident] = contents
        pending_articles[ident] = {
            "edited_at": page["last_edited_time"],
            "content_sha256": sha,
            "needs_mark": not done,
            "scope": scope,
        }

    print(f"G3–G4: {len(articles)} eligible Notion articles to publish ({len(noop_articles)} unchanged metadata edits, {len(anomalies)} anomalies)", flush=True)
    if candidate_log:
        log_candidates(candidate_log)
    if len(articles) > MAX_BATCH:
        raise SyncError(f"G3: {len(articles)} changed articles exceed batch limit {MAX_BATCH}")

    if not dry_run:
        shutil.copytree(baseline, destination)
        for ident, contents in sorted(articles.items()):
            (destination / f"{ident}.md").write_text(contents, encoding="utf-8")
    return {
        "version": STATE_VERSION,
        "articles": pending_articles,
        "noop_articles": noop_articles,
        "watermarks": candidate_watermarks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dry-run", action="store_true", help="read-only candidate report without writing files or Notion")
    mode.add_argument("--output", type=Path, help="new directory for the candidate content")
    mode.add_argument("--mark-published", type=Path, help="mark the verified deployment's pending pages")
    mode.add_argument("--init-state", type=Path, help="create initial sync state from existing content without Notion calls")
    parser.add_argument("--pending", type=Path, help="write pending checkbox updates outside the candidate site")
    parser.add_argument("--state", type=Path, default=None, help="sync state JSON path")
    parser.add_argument("--baseline", type=Path, default=ROOT / "content", help="baseline content directory for --init-state")
    parser.add_argument("--watermark", type=str, default=None, help="initial ISO-8601 UTC watermark for --init-state")
    args = parser.parse_args()
    if args.pending and not args.output:
        parser.error("--pending requires --output")
    if args.init_state:
        watermark = args.watermark or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            init_state(args.init_state, args.baseline, watermark)
        except (ValueError, OSError, json.JSONDecodeError, SyncError) as error:
            parser.exit(1, f"{error}\n")
        return
    token = os.environ.get("NOTION_TOKEN", "").strip()
    if not token:
        parser.exit(1, "G1: NOTION_TOKEN is missing\n")
    try:
        notion = Notion(token)
        if args.mark_published:
            mark_archived(notion, json.loads(args.mark_published.read_text(encoding="utf-8")), state_path=args.state)
        elif args.dry_run:
            synchronize(notion, token, None, state_path=args.state, dry_run=True)
        else:
            pending = synchronize(notion, token, args.output, state_path=args.state)
            if args.pending:
                args.pending.write_text(json.dumps(pending), encoding="utf-8")
    except SyncError as error:
        parser.exit(1, f"{error}\n")
    except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError):
        parser.exit(1, "Sync stopped: unexpected Notion response or unreadable local content\n")


if __name__ == "__main__":
    main()
