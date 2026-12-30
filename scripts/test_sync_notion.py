import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from sync_notion import (
    ARCHIVE, ARCHIVED, ROOT, SyncError, article, content_hash, init_state, load_state, mark_archived, reader_body, save_state, synchronize
)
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
        self.patch_edited_at = None
        self.body_overrides = {}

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
                    if self.patch_edited_at:
                        page["last_edited_time"] = self.patch_edited_at
                    self.written_pages.append(ident)
                return page
            self.read_pages.append(ident)
            if self.fail_body and ident == NEW:
                raise SyncError("mock Notion HTTP failure")
            if ident in self.body_overrides:
                return self.body_overrides[ident]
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
                types.update({"报告日期": "date", "报告主题": "select", "技术标签": "multi_select"})
                types[ARCHIVED.replace(" ", "")] = types.pop(ARCHIVED)
            return {"properties": {key: {"type": value} for key, value in types.items()}}
        if payload["sorts"][0].get("timestamp") == "last_edited_time":
            clauses = payload["filter"]["and"]
            watermark = next(c["last_edited_time"]["on_or_after"] for c in clauses if c.get("timestamp") == "last_edited_time")
            topic = next((c["select"]["equals"] for c in clauses if c.get("property") == "报告主题"), None)
            rows = copy.deepcopy(self.pages[ident])
            rows = [
                r for r in rows
                if r["properties"][ARCHIVE]["checkbox"]
                and r["last_edited_time"] >= watermark
                and (topic is None or r["properties"]["报告主题"]["select"]["name"] == topic)
            ]
            rows.sort(key=lambda r: r["last_edited_time"])
            return {"results": rows, "has_more": False, "next_cursor": None}
        if ident == AI:
            topic = payload["filter"]["select"]["equals"]
            assert payload["filter"]["property"] == "报告主题"
            assert topic in ("EDA", "AI × EDA", "AI", "机器人", "RC 提取")
        else:
            assert "filter" not in payload
        assert payload["page_size"] <= 10
        if ident == FOOTBALL:
            assert payload["sorts"][0]["property"] in ("实际发布时间", "发布日期")
            assert payload["sorts"][0]["direction"] == "descending"
        else:
            date = {KEWENLU: "发布日期", AI: "报告日期"}[ident]
            assert payload["sorts"][0] == {"property": date, "direction": "descending"}
        rows = copy.deepcopy(self.pages[ident])
        if ident == FOOTBALL:
            sort_field = payload["sorts"][0]["property"]
            rows.sort(
                key=lambda r: (
                    bool((r["properties"].get(sort_field) or {}).get("date")),
                    ((r["properties"].get(sort_field) or {}).get("date") or {}).get("start", ""),
                ),
                reverse=True,
            )
        if ident == AI:
            rows = [row for row in rows if row["properties"]["报告主题"]["select"]["name"] == topic]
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
            self.assertEqual(set(pending["articles"]), {EXISTING, NEW})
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
            base = Path(directory) / "baseline"
            base.mkdir()
            (base / f"{EXISTING}.md").write_text("---\ntitle: 公开标题\ndate: '2026-12-16'\nchannels:\n- kewenlu\ntags:\n- 公开标签\nurl: /articles/" + EXISTING + "/\n---\n\n修订后的读者正文\n", encoding="utf-8")
            state_path = Path(directory) / "sync-state.json"
            save_state(state_path, {
                "version": 1,
                "watermarks": {},
                "articles": {EXISTING: {"edited_at": "2026-12-16T01:00:00Z", "content_sha256": "baseline"}},
            })
            candidate = Path(directory) / "articles"
            pending = synchronize(fixture, "test-token", candidate, baseline=base, state_path=state_path)
            self.assertEqual(set(pending["articles"]), {NEW})
            self.assertEqual(fixture.read_pages, [NEW])
            self.assertFalse((candidate / f"{outside_window}.md").exists())
            mark_archived(fixture, pending, state_path=state_path)
            self.assertEqual(fixture.written_pages, [NEW])
            mark_archived(fixture, pending, state_path=state_path)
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
            self.assertIn(REPORT, pending["articles"])
            result = (candidate / f"{REPORT}.md").read_text()
            self.assertIn(f"/articles/{REPORT}/", result)
            self.assertIn("channels:\n- AI", result)
            self.assertIn("tags:\n- AI × EDA\n- 日报", result)
            self.assertIn("公开日报内容", result)
            self.assertIn("`projecting < 0.0`", result)
            self.assertNotIn("# AI × EDA 日报", result)
            mark_archived(fixture, {REPORT: pending["articles"][REPORT]["edited_at"]})
            self.assertEqual(fixture.written_pages, [REPORT])

    def test_eda_classic_has_its_own_topic(self):
        fixture = Fixture()
        report = row(REPORT)
        report["properties"].update({
            "标题": {"title": [{"plain_text": "EDA 经典回顾｜建立时间与保持时间"}]},
            "报告日期": {"date": {"start": "2026-12-28"}},
            "报告主题": {"type": "select", "select": {"name": "EDA"}},
            "技术标签": {"multi_select": [{"name": "时序分析"}, {"name": "AI × EDA"}]},
        })
        fixture.pages[AI] = [report]

        def get(path, payload=None):
            result = fixture(path, payload)
            if path == f"pages/{REPORT}/markdown":
                result["markdown"] = "覆盖时段：经典回顾\n\n## 要点\n\n时序\n\n## 历史回顾：保持时间\n\n分析"
            return result

        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "articles"
            pending = synchronize(get, "test-token", candidate)
            self.assertIn(REPORT, pending["articles"])
            result = (candidate / f"{REPORT}.md").read_text()
            self.assertIn("tags:\n- EDA\n- 经典回顾\n- 时序分析", result)
            self.assertNotIn("AI × EDA", result)

    def test_robotics_weekly(self):
        fixture = Fixture()
        report = row(REPORT)
        report["properties"].update({
            "标题": {"title": [{"plain_text": "机器人周报｜2026-W51"}]},
            "报告日期": {"date": {"start": "2026-12-16"}},
            "报告主题": {"type": "select", "select": {"name": "机器人"}},
            "技术标签": {"multi_select": [{"name": "控制理论"}]},
        })
        fixture.pages[AI] = [report]

        def get(path, payload=None):
            result = fixture(path, payload)
            if path == f"pages/{REPORT}/markdown":
                result["markdown"] = "覆盖时段：本周\n\n## 要点\n\n反馈\n\n## 基础巩固\n\n稳定性"
            return result

        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "articles"
            synchronize(get, "test-token", candidate)
            result = (candidate / f"{REPORT}.md").read_text()
            self.assertIn("tags:\n- 机器人\n- 周报", result)
            self.assertIn("- 周报\n- 控制理论", result)
            self.assertNotIn("日报", result)

    def test_ai_report_line_breaks(self):
        prefix = "覆盖时段：2026-12-20\n\n## 要点\n\n第一行"
        result = {**document(""), "markdown": prefix + "<br />第二行"}
        self.assertEqual(reader_body(result, "AI"), prefix + "  \n第二行")
        cli_bold = {**document(""), "markdown": prefix + "\n\n<b>新增 </b><b><code>gds stripglob <string></code></b><b> 命令</b>\n\n<b>宽（>64 位）修复</b>"}
        cleaned = reader_body(cli_bold, "AI")
        self.assertIn("**新增 `gds stripglob <string>` 命令**", cleaned)
        self.assertIn("**宽（>64 位）修复**", cleaned)
        for suffix in ("<br />编辑备注：内部", "<br onclick='x'>", "![图](https://example.org/x)"):
            with self.assertRaises(SyncError):
                reader_body({**result, "markdown": prefix + suffix}, "AI")

    def test_ai_report_rejects_additional_editorial_section(self):
        result = {**document(""), "markdown": (
            "覆盖时段：2026-12-16\n\n## 要点\n\n公开内容\n\n## 私有复盘\n\n内部信息"
        )}
        with self.assertRaisesRegex(SyncError, "unexpected research report structure"):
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

    def test_incremental_sync_republishes_old_revision_without_self_loop(self):
        fixture = Fixture()
        old_id = "a" * 32
        old_page = row(old_id, checked=True, archived=True)
        old_page["last_edited_time"] = "2026-12-20T05:00:00Z"
        fixture.pages[KEWENLU] = [
            *(row(f"{n:032x}", checked=False) for n in range(10)),
            old_page,
        ]
        fixture.body_overrides[old_id] = document("旧版正文")
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            old_md = (
                "---\n"
                "title: 公开标题\n"
                "date: '2026-12-16'\n"
                "channels:\n- kewenlu\n"
                "tags:\n- 公开标签\n"
                f"url: /articles/{old_id}/\n"
                "---\n\n旧版正文\n"
            )
            (base / f"{old_id}.md").write_text(old_md, encoding="utf-8")
            state_path = Path(directory) / "sync-state.json"
            init_state(state_path, base, "2026-12-20T00:00:00Z")

            # Metadata-only edit after watermark: content hash matches -> no republish, record edited_at.
            c1 = Path(directory) / "c1"
            p1 = synchronize(fixture, "test-token", c1, baseline=base, state_path=state_path)
            self.assertEqual(p1["articles"], {})
            self.assertIn(old_id, p1["noop_articles"])
            mark_archived(fixture, p1, state_path=state_path)
            self.assertEqual(fixture.written_pages, [])

            # Re-run with unchanged edited_at: skips reading body altogether.
            fixture.read_pages.clear()
            c2 = Path(directory) / "c2"
            p2 = synchronize(fixture, "test-token", c2, baseline=base, state_path=state_path)
            self.assertEqual(fixture.read_pages, [])
            self.assertEqual(p2["articles"], {})

            # Revise body of old article beyond latest-10 window while 已archive stays True.
            old_page["last_edited_time"] = "2026-12-21T08:00:00Z"
            fixture.body_overrides[old_id] = document("修订后的历史正文")
            c3 = Path(directory) / "c3"
            p3 = synchronize(fixture, "test-token", c3, baseline=base, state_path=state_path)
            self.assertEqual(set(p3["articles"]), {old_id})
            self.assertFalse(p3["articles"][old_id]["needs_mark"])
            self.assertIn("修订后的历史正文", (c3 / f"{old_id}.md").read_text(encoding="utf-8"))
            # Watermark on disk must not advance until mark_archived succeeds.
            self.assertEqual(load_state(state_path)["watermarks"]["kewenlu"], "2026-12-20T05:00:00Z")
            mark_archived(fixture, p3, state_path=state_path)
            self.assertEqual(load_state(state_path)["watermarks"]["kewenlu"], "2026-12-21T08:00:00Z")

    def test_writeback_records_post_patch_timestamp_and_prevents_self_loop(self):
        fixture = Fixture()
        fixture.patch_edited_at = "2026-12-28T09:05:00Z"
        fixture.pages[KEWENLU] = [row(NEW, checked=True, archived=False)]
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            state_path = Path(directory) / "sync-state.json"
            save_state(state_path, {"version": 1, "watermarks": {"kewenlu": "2026-12-16T00:00:00Z"}, "articles": {}})
            c1 = Path(directory) / "c1"
            p1 = synchronize(fixture, "test-token", c1, baseline=base, state_path=state_path)
            self.assertEqual(set(p1["articles"]), {NEW})
            mark_archived(fixture, p1, state_path=state_path)
            state = load_state(state_path)
            self.assertEqual(state["articles"][NEW]["edited_at"], "2026-12-28T09:05:00Z")

            # Next run sees post-PATCH edited_at and skips body read completely.
            fixture.read_pages.clear()
            c2 = Path(directory) / "c2"
            p2 = synchronize(fixture, "test-token", c2, baseline=base, state_path=state_path)
            self.assertEqual(fixture.read_pages, [])
            self.assertEqual(p2["articles"], {})

    def test_metadata_change_updates_content_hash(self):
        fixture = Fixture()
        fixture.pages[KEWENLU] = [row(EXISTING, checked=True, archived=True)]
        fixture.body_overrides[EXISTING] = document("相同正文")
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            state_path = Path(directory) / "sync-state.json"
            initial_md = (
                "---\n"
                "title: 旧标题\n"
                "date: '2026-12-16'\n"
                "channels:\n- kewenlu\n"
                "tags:\n- 公开标签\n"
                f"url: /articles/{EXISTING}/\n"
                "---\n\n相同正文\n"
            )
            (base / f"{EXISTING}.md").write_text(initial_md, encoding="utf-8")
            init_state(state_path, base, "2026-12-16T00:00:00Z")
            c1 = Path(directory) / "c1"
            p1 = synchronize(fixture, "test-token", c1, baseline=base, state_path=state_path)
            self.assertEqual(set(p1["articles"]), {EXISTING})
            self.assertNotEqual(p1["articles"][EXISTING]["content_sha256"], content_hash(initial_md))

    def test_batch_limit_protects_against_mass_rewrite(self):
        fixture = Fixture()
        pages = []
        for n in range(51):
            p = row(f"{n:032x}", checked=True, archived=True)
            p["last_edited_time"] = f"2026-12-28T01:{n:02d}:00Z"
            pages.append(p)
        fixture.pages[KEWENLU] = pages
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            for n in range(51):
                pid = f"{n:032x}"
                (base / f"{pid}.md").write_text(
                    "---\n"
                    "title: 公开标题\n"
                    "date: '2026-12-16'\n"
                    "channels:\n- kewenlu\n"
                    "tags:\n- 公开标签\n"
                    f"url: /articles/{pid}/\n"
                    "---\n\n旧正文\n",
                    encoding="utf-8",
                )
            state_path = Path(directory) / "sync-state.json"
            init_state(state_path, base, "2026-12-28T00:00:00Z")
            with self.assertRaisesRegex(SyncError, "exceed batch limit"):
                synchronize(fixture, "test-token", Path(directory) / "c1", baseline=base, state_path=state_path)
            self.assertFalse((Path(directory) / "c1").exists())

    def test_historical_never_published_articles_are_skipped_before_reading_body(self):
        fixture = Fixture()
        hist_unmarked = "b" * 32
        hist_marked = "c" * 32
        p_unmarked = row(hist_unmarked, checked=True, archived=False)
        p_unmarked["last_edited_time"] = "2026-12-28T02:00:00Z"
        p_marked = row(hist_marked, checked=True, archived=True)
        p_marked["last_edited_time"] = "2026-12-28T03:00:00Z"
        fixture.pages[KEWENLU] = [
            *(row(f"{n:032x}", checked=False) for n in range(10)),
            p_unmarked,
            p_marked,
        ]
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            state_path = Path(directory) / "sync-state.json"
            save_state(state_path, {"version": 1, "watermarks": {"kewenlu": "2026-12-28T00:00:00Z"}, "articles": {}})
            import io
            from contextlib import redirect_stdout
            buf = io.StringIO()
            with redirect_stdout(buf):
                pending = synchronize(fixture, "test-token", Path(directory) / "c1", baseline=base, state_path=state_path)
            self.assertEqual(pending["articles"], {})
            self.assertEqual(fixture.read_pages, [])
            out = buf.getvalue()
            self.assertIn("G3 anomaly:", out)
            self.assertIn(hist_marked, out)

    def test_latest_10_marked_but_missing_from_baseline_is_skipped_with_anomaly(self):
        fixture = Fixture()
        ghost = "d" * 32
        fixture.pages[KEWENLU] = [row(ghost, checked=True, archived=True)]
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            state_path = Path(directory) / "sync-state.json"
            save_state(state_path, {"version": 1, "watermarks": {}, "articles": {}})
            import io
            from contextlib import redirect_stdout
            buf = io.StringIO()
            with redirect_stdout(buf):
                pending = synchronize(fixture, "test-token", Path(directory) / "c1", baseline=base, state_path=state_path)
            self.assertEqual(pending["articles"], {})
            self.assertEqual(fixture.read_pages, [])
            self.assertIn("G3 anomaly:", buf.getvalue())
            self.assertIn(ghost, buf.getvalue())

    def test_canonical_hash_ignores_yaml_quote_style(self):
        double_quoted = (
            '---\n'
            'title: "公开标题"\n'
            'date: "2026-12-03"\n'
            'channels: ["football"]\n'
            'tags:\n'
            '- "足球"\n'
            'url: "/articles/abc/"\n'
            '---\n\n'
            '正文内容\n\n'
        )
        single_quoted = (
            "---\n"
            "title: 公开标题\n"
            "date: '2026-12-03'\n"
            "channels:\n"
            "- football\n"
            "tags:\n"
            "- 足球\n"
            "url: /articles/abc/\n"
            "---\n\n"
            "正文内容\n"
        )
        self.assertEqual(content_hash(double_quoted), content_hash(single_quoted))

    def test_unchecked_article_remains_preserved(self):
        fixture = Fixture()
        fixture.pages[KEWENLU] = [row(WITHDRAWN, checked=False, archived=True)]
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            (base / f"{WITHDRAWN}.md").write_text("---\ntitle: t\ndate: '2026-12-16'\nchannels:\n- kewenlu\ntags: []\nurl: /articles/" + WITHDRAWN + "/\n---\n\n保留\n", encoding="utf-8")
            state_path = Path(directory) / "sync-state.json"
            init_state(state_path, base, "2026-12-16T00:00:00Z")
            c1 = Path(directory) / "c1"
            p1 = synchronize(fixture, "test-token", c1, baseline=base, state_path=state_path)
            self.assertEqual(p1["articles"], {})
            self.assertTrue((c1 / f"{WITHDRAWN}.md").is_file())

    def test_multi_date_source_merges_fallback_date_into_latest_ten(self):
        fixture = Fixture()
        fixture.pages[KEWENLU] = []
        older_actual = []
        for idx in range(10):
            r = row(f"a{idx:031x}", checked=True, archived=True)
            r["properties"]["实际发布时间"] = {"date": {"start": f"2026-11-{20 - idx:02d}T10:00:00Z"}}
            r["properties"]["发布日期"] = {"date": None}
            older_actual.append(r)
        newer_fallback = row("b" * 32, checked=True, archived=False)
        newer_fallback["properties"]["实际发布时间"] = {"date": None}
        newer_fallback["properties"]["发布日期"] = {"date": {"start": "2026-12-27"}}
        oldest_fallback = row("c" * 32, checked=True, archived=False)
        oldest_fallback["properties"]["实际发布时间"] = {"date": None}
        oldest_fallback["properties"]["发布日期"] = {"date": {"start": "2026-07-10"}}
        fixture.pages[FOOTBALL] = older_actual + [newer_fallback, oldest_fallback]
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "baseline"
            base.mkdir()
            for r in older_actual:
                fid = r["id"]
                (base / f"{fid}.md").write_text(
                    f"---\ntitle: 公开标题\ndate: '{r['properties']['实际发布时间']['date']['start'][:10]}'\nchannels:\n- football\ntags:\n- 公开标签\nurl: /articles/{fid}/\n---\n\n新增读者正文\n",
                    encoding="utf-8",
                )
            state_path = Path(directory) / "sync-state.json"
            init_state(state_path, base, "2026-12-20T00:00:00Z")
            candidate = Path(directory) / "candidate"
            pending = synchronize(fixture, "test-token", candidate, baseline=base, state_path=state_path)
            self.assertEqual(set(pending["articles"]), {"b" * 32})
            self.assertTrue((candidate / f"{'b' * 32}.md").is_file())
            self.assertFalse((candidate / f"{'c' * 32}.md").exists())

    def test_ai_report_truncates_at_non_body_without_body_marker(self):
        md = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": (
                "覆盖时段：2026-12-27\n\n"
                "## 要点\n\n公开导语。\n\n"
                "## 一 · 中文全译\n\n公开正文。\n\n"
                "<p />\n\n"
                "## 二 · 英文原文\n\nPublic text.\n\n"
                "# 非正文\n\n"
                "## 三 · 解读\n\n私密解读内容不得泄露。\n"
            ),
        }
        cleaned = reader_body(md, "AI", "AI｜测试精读", report_kind="技术精读")
        self.assertIn("公开导语。", cleaned)
        self.assertIn("公开正文。", cleaned)
        self.assertIn("Public text.", cleaned)
        self.assertNotIn("非正文", cleaned)
        self.assertNotIn("私密解读", cleaned)
        self.assertNotIn("<p />", cleaned)

    def test_ai_daily_truncates_non_body_but_still_rejects_custom_h2(self):
        ok_md = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": "覆盖时段：2026-12-27\n\n## 要点\n\n公开要点。\n\n# 非正文\n\n私有备注。\n",
        }
        cleaned = reader_body(ok_md, "AI", "AI｜测试日报", report_kind="日报")
        self.assertIn("公开要点。", cleaned)
        self.assertNotIn("私有备注", cleaned)
        bad_md = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": "覆盖时段：2026-12-27\n\n## 要点\n\n公开要点。\n\n## 非白名单标题\n\n内容。\n",
        }
        with self.assertRaisesRegex(SyncError, "unexpected research report structure"):
            reader_body(bad_md, "AI", "AI｜测试日报", report_kind="日报")

    def test_lightweight_formatting_guards(self):
        # Dated kewenlu signature is stripped automatically.
        kw_md = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": "# 正文\n\n第一段。\n\n科文路｜2026年11月3日\n\n# 其他部分\n\n参考资料\n",
        }
        cleaned_kw = reader_body(kw_md, "kewenlu")
        self.assertEqual(cleaned_kw, "第一段。")
        kw_md_iso = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": "# 正文\n\n第一段。\n\n2026-11-03 科文路\n\n# 其他部分\n\n参考资料\n",
        }
        self.assertEqual(reader_body(kw_md_iso, "kewenlu"), "第一段。")

        # Escaped bold outside code is rejected; inside inline/fenced code is allowed.
        ok_code_md = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": (
                "覆盖时段：2026-12-30\n\n## 要点\n\n"
                "示例 `\\*\\*` 正常。\n\n```\n\\*\\*\n```\n"
            ),
        }
        self.assertIn("`\\*\\*`", reader_body(ok_code_md, "AI", "AI｜测试", report_kind="日报"))
        bad_bold_md = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": "覆盖时段：2026-12-30\n\n## 要点\n\n\\*\\*损坏粗体\\*\\*\n",
        }
        with self.assertRaisesRegex(SyncError, "escaped bold marker"):
            reader_body(bad_bold_md, "AI", "AI｜测试", report_kind="日报")

        # ASCII pipe separator in title is normalized to fullwidth ｜ while matching raw H1.
        fixture = Fixture()
        ai_id = "e" * 32
        fixture.body_overrides[ai_id] = {
            "truncated": False,
            "unknown_block_ids": [],
            "markdown": "# EDA | 测试标题\n\n覆盖时段：2026-12-30\n\n## 要点\n\n正文。\n",
        }
        out_ai = article(
            fixture,
            "AI",
            {"dates": ["报告日期"], "tags": ["报告主题"], "topics": ["EDA"]},
            "标题",
            {
                "id": ai_id,
                "properties": {
                    "标题": {"title": [{"plain_text": "EDA | 测试标题"}]},
                    "报告日期": {"date": {"start": "2026-12-30"}},
                    "报告主题": {"type": "select", "select": {"name": "EDA"}},
                    "报告类型": {"select": {"name": "日报"}},
                },
            },
            ai_id,
        )
        self.assertIn("title: EDA｜测试标题", out_ai)
        self.assertNotIn("# EDA | 测试标题", out_ai)


if __name__ == "__main__":
    unittest.main()
