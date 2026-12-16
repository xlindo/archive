# 文章归档

`Publish archive` 按发布时间分别查看科文路、看川足及 Muse 每日报告库中 AI × EDA 主题的最新十篇文章。只有「是否 archive」已勾选且「已 archive」未勾选的文章会抓取正文。文章 URL 沿用 `/articles/<Notion 页面 ID>/`，AI × EDA 日报沿用 AI 栏目。Hugo 候选站通过校验后，同一次 GitHub Actions 运行先把公开 Markdown 保存到 `main`，再部署到 Pages。线上发布标记和搜索索引与产物一致后，工作流才勾选本批文章的「已 archive」。北京时间每天 23:15 触发，`main` 推送也会触发。

## 首次验证

由仓库维护者在 Actions secrets 中配置以下值，并在三个来源库的 Connections 中确认 Token 对应的 Integration 具有读取权限。发布后回写还需要 Integration 的更新内容权限。仓库的 `main` 需要允许 Actions 自带的 `GITHUB_TOKEN` 推送公开 Markdown。

| Secret | 值 |
| --- | --- |
| `NOTION_TOKEN` | 现有 Notion Integration Token |
| `NOTION_KEWENLU_DATABASE_ID` | 科文路正式文章数据库 UUID |
| `NOTION_FOOTBALL_DATABASE_ID` | 看川足正式文章数据库 UUID |
| `NOTION_AI_DATABASE_ID` | Muse 每日报告数据库 UUID |

使用原始数据库 UUID。带 `?v=` 的链接中的 `v` 值是视图 ID。每个配置的数据库应有一个数据源。脚本期望「是否 archive」与「已 archive」均为 checkbox（兼容属性名中没有空格），「发布日期」和「实际发布时间」为 date，「领域」与「赛事」为 select 或 multi_select，具体栏目映射见 [config/sources.json](config/sources.json)。

接入时先用这套 Integration 在本地执行只读预检，或在 Actions 的手动运行中选 `preflight`。它验证三个数据源的 schema 和归档查询。选 `validate` 可运行增量抓取及 Hugo 校验，不上传候选产物。选 `deploy` 运行发布与回写。要用真实数据验收，依次运行这三个模式，并在发布后确认相同 URL 可访问、对应 Notion 条目已勾选。

科文路与看川足的正文位于一级标题「正文」和紧接的下一个一级标题「其他部分」之间。AI × EDA 日报按「报告日期」排序，使用「覆盖时段」开头的日报正文模板，并沿用「AI × EDA」「日报」标签。遇到正文截断、无法处理的块或疑似私有链接时，本轮在上传 Pages 产物之前停止。已有的文章保留在站内。若要再次同步一篇已有文章，需保持「是否 archive」勾选，清除「已 archive」，并确保文章仍在最新十篇中。

如果 Markdown 已保存而部署或回写失败，重新发起 `deploy`。只要文章仍在最新十篇中且「已 archive」未勾选，就会再次进入本批清单；已保存的正文会继续参与构建。若文章在重试前移出最新十篇，正文仍会参与构建，勾选状态需要单独处理。

本地运行需要 Python、Hugo 0.170.1 和上表的环境变量。通过已有的凭据注入方式提供这些变量。

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/sync_notion.py --check
```
