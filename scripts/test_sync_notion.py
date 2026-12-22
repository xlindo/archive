import copy
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from sync_notion import ARCHIVE, ARCHIVED, ROOT, SyncError, mark_archived, reader_body, synchronize
from validate_site import validate

KEWENLU = "1" * 32
FOOTBALL = "2" * 32
AI = "3" * 32
REPORT = "4353b5ad31a9817493e5ed71842fb408"
EXISTING = "4363b5ad31a9816cb591e6f722732128"
WITHDRAWN = "4343b5ad31a9816c84cfd67738845746"
NEW = "f" * 32


def row(ident, checked=True, archived=False):
    return {
        "id": ident,
        "object": "page",
        "last_edited_time": "2026-12-16T01:00:00Z",
        "properties": {
            "标题": {"title": [{"plain_text": "公开标题"}]},
            ARCHIVE: {"type": "checkbox", "checkbox": checked, "id": "requested"},
            ARCHIVED: {"type": "checkbox", "checkbox": archived, "id": "completed"},
            "发布日期": {"date": {"start": "2026-12-16"}},
            "实际发布时间": {"date": None},
            "领域": {"type": "multi_select", "multi_select": [{"name": "公开标签"}]},
            "赛事": {"type": "select", "select": None},
        },
    }


def document(body):
    return {
        "truncated": False,
        "unknown_block_ids": [],
        "markdown": f"# 标题\n\n私有前言\n\n# 正文\n\n{body}\n\n# 其他部分\n\n编辑资料\n",
    }


class Fixture:
    def __init__(self):
        self.pages = {KEWENLU: [row(EXISTING), row(NEW)], FOOTBALL: [row(WITHDRAWN, False)], AI: []}
        self.read_pages = []
        self.fail_body = False
        self.written_pages = []

    def __call__(self, path, payload=None, *, method=None):
        resource, ident, *_ = path.split("/")
        if resource == "databases":
            return {"data_sources": [{"id": ident}]}
        if resource == "pages":
            if not path.endswith("/markdown"):
                page = next(row for rows in self.pages.values() for row in rows if row["id"] == ident)
                if method == "PATCH":
                    assert payload == {"properties": {"completed": {"checkbox": True}}}
                    properties = page["properties"]
                    field = properties.get(ARCHIVED) or properties[ARCHIVED.replace(" ", "")]
                    field["checkbox"] = True
                    self.written_pages.append(ident)
                return page
            self.read_pages.append(ident)
            if self.fail_body and ident == NEW:
                raise SyncError("mock Notion HTTP failure")
            if ident == REPORT:
                return {**document(""), "markdown": (
                    "# AI × EDA 日报｜2026-12-16\n\n"
                    "覆盖时段：2026-12-15 至 2026-12-16\n\n## 要点\n\n公开日报内容 [DSO.ai](http://DSO.ai) 与 <code>projecting < 0.0</code>"
                )}
            return document("修订后的读者正文" if ident == EXISTING else "新增读者正文")
        if payload is None:
            types = {
                "标题": "title", ARCHIVE: "checkbox", ARCHIVED: "checkbox", "发布日期": "date", "领域": "multi_select",
            }
            if ident == FOOTBALL:
                types.update({"实际发布时间": "date", "赛事": "select"})
            if ident == AI:
                types.update({"报告日期": "date", "报告主题": "select"})
                types[ARCHIVED.replace(" ", "")] = types.pop(ARCHIVED)
            return {"properties": {key: {"type": value} for key, value in types.items()}}
        if ident == AI:
            assert payload["filter"] == {"property": "报告主题", "select": {"equals": "AI × EDA"}}
        else:
            assert "filter" not in payload
        assert payload["page_size"] <= 10
        date = {KEWENLU: "发布日期", FOOTBALL: "实际发布时间", AI: "报告日期"}[ident]
        assert payload["sorts"][0] == {"property": date, "direction": "descending"}
        rows = copy.deepcopy(self.pages[ident])
        position = int(payload.get("start_cursor", 0))
        more = position + 1 < len(rows)
        return {
            "results": rows[position:position + 1],
            "has_more": more,
            "next_cursor": str(position + 1) if more else None,
        }


@patch.dict(os.environ, {
    "NOTION_KEWENLU_DATABASE_ID": KEWENLU,
    "NOTION_FOOTBALL_DATABASE_ID": FOOTBALL,
    "NOTION_AI_DATABASE_ID": AI,
})
class SyncTests(unittest.TestCase):
    def test_preflight_reads_database_schema_and_query_only(self):
        fixture = Fixture()
        synchronize(fixture, "test-token", None)
        self.assertEqual(fixture.read_pages, [])

    def test_new_updated_and_preserved_articles(self):
        fixture = Fixture()
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "articles"
            pending = synchronize(fixture, "test-token", candidate)
            self.assertEqual(set(pending), {EXISTING, NEW})
            self.assertEqual(fixture.written_pages, [])
            updated = (candidate / f"{EXISTING}.md").read_text()
            self.assertIn(f"/articles/{EXISTING}/", updated)
            self.assertIn("修订后的读者正文", updated)
            self.assertNotIn("私有前言", updated)
            self.assertNotIn("编辑资料", updated)
            self.assertTrue((candidate / f"{NEW}.md").is_file())
            self.assertTrue((candidate / f"{WITHDRAWN}.md").exists())
            self.assertEqual(fixture.read_pages, [EXISTING, NEW])
            if shutil.which("hugo"):
                site = Path(directory) / "site"
                subprocess.run(["hugo", "--noBuildLock", "--panicOnWarning", "--contentDir",
                                str(candidate), "--destination", str(site)], cwd=ROOT, check=True,
                               stdout=subprocess.DEVNULL)
                pagefind_bin = shutil.which("pagefind_extended") or shutil.which("pagefind")
                if pagefind_bin:
                    subprocess.run([pagefind_bin, "--site", str(site)], check=True, stdout=subprocess.DEVNULL)
                validate(candidate, site, require_pagefind=bool(pagefind_bin))
                self.assertTrue((site / "articles" / WITHDRAWN).exists())

    def test_latest_ten_are_selected_before_checkbox_filter(self):
        fixture = Fixture()
        outside_window = "e" * 32
        fixture.pages[KEWENLU] = [
            row(EXISTING, archived=True), row(NEW),
            *(row(f"{number:032x}", checked=False) for number in range(8)),
            row(outside_window),
        ]
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "articles"
            pending = synchronize(fixture, "test-token", candidate)
            self.assertEqual(set(pending), {NEW})
            self.assertEqual(fixture.read_pages, [NEW])
            self.assertFalse((candidate / f"{outside_window}.md").exists())
            mark_archived(fixture, pending)
            self.assertEqual(fixture.written_pages, [NEW])
            mark_archived(fixture, pending)
            self.assertEqual(fixture.written_pages, [NEW])

    def test_writeback_skips_article_edited_after_selection(self):
        fixture = Fixture()
        with self.assertRaisesRegex(SyncError, "remain unmarked"):
            mark_archived(fixture, {EXISTING: "2026-12-15T01:00:00Z"})
        self.assertEqual(fixture.written_pages, [])

    def test_ai_report_reuses_route_topic_and_tags(self):
        fixture = Fixture()
        report = row(REPORT)
        report["properties"].update({
            "标题": {"title": [{"plain_text": "AI × EDA 日报｜2026-12-16"}]},
            "报告日期": {"date": {"start": "2026-12-16"}},
            "报告主题": {"type": "select", "select": {"name": "AI × EDA"}},
        })
        report["properties"]["已archive"] = report["properties"].pop(ARCHIVED)
        fixture.pages[AI] = [report]
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "articles"
            pending = synchronize(fixture, "test-token", candidate)
            self.assertIn(REPORT, pending)
            result = (candidate / f"{REPORT}.md").read_text()
            self.assertIn(f"/articles/{REPORT}/", result)
            self.assertIn("channels:\n- AI", result)
            self.assertIn("tags:\n- AI × EDA\n- 日报", result)
            self.assertIn("公开日报内容", result)
            self.assertIn("`projecting < 0.0`", result)
            self.assertNotIn("# AI × EDA 日报", result)
            mark_archived(fixture, {REPORT: pending[REPORT]})
            self.assertEqual(fixture.written_pages, [REPORT])

    def test_ai_report_line_breaks(self):
        prefix = "覆盖时段：2026-12-20\n\n## 要点\n\n第一行"
        result = {**document(""), "markdown": prefix + "<br />第二行"}
        self.assertEqual(reader_body(result, "AI"), prefix + "  \n第二行")
        for suffix in ("<br />编辑备注：内部", "<br onclick='x'>", "![图](https://example.org/x)"):
            with self.assertRaises(SyncError):
                reader_body({**result, "markdown": prefix + suffix}, "AI")

    def test_ai_report_rejects_additional_editorial_section(self):
        result = {**document(""), "markdown": (
            "覆盖时段：2026-12-16\n\n## 要点\n\n公开内容\n\n## 私有复盘\n\n内部信息"
        )}
        with self.assertRaisesRegex(SyncError, "unexpected AI × EDA daily report structure"):
            reader_body(result, "AI", "AI × EDA 日报｜2026-12-16")

    def test_failed_request_does_not_create_candidate(self):
        fixture = Fixture()
        fixture.fail_body = True
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "articles"
            with self.assertRaisesRegex(SyncError, "mock Notion HTTP failure"):
                synchronize(fixture, "test-token", candidate)
            self.assertFalse(candidate.exists())

    def test_duplicate_id_aborts_before_reading_bodies(self):
        fixture = Fixture()
        fixture.pages[FOOTBALL] = [row(EXISTING)]
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(SyncError, "duplicate article ID"):
                synchronize(fixture, "test-token", Path(directory) / "articles")
            self.assertEqual(fixture.read_pages, [])

    def test_invalid_body_boundaries_and_private_links(self):
        with self.assertRaisesRegex(SyncError, "expected one 正文 section"):
            reader_body(document("正文\n\n# 无关资料\n\n内部内容"), "kewenlu")
        with self.assertRaisesRegex(SyncError, "possible private"):
            reader_body(document("[内部页面](https://app.notion.com/p/private)"), "kewenlu")


if __name__ == "__main__":
    unittest.main()
