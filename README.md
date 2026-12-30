# 文章归档

`Publish archive` 按发布时间分别查看科文路、看川足及 Muse 每日报告库五个研究方向各自最新十篇文章，并结合 `config/sync-state.json` 的 `last_edited_time` 水位线增量检索任意历史已发布文章的修订。新文章在勾选「是否 archive」且「已 archive」未勾选时抓取正文；已发布文章修订正文或公开元数据后，无需手工清除「已 archive」，工作流会通过 `content_sha256` 内容指纹自动检测变更并重新发布（取消「是否 archive」不会自动删除已发布文章）。文章 URL 沿用 `/articles/<Notion 页面 ID>/`，五个方向沿用 AI 来源，按报告主题分栏展示，参见[研究归档与 Muse 写作约定](STUDY.md)。Hugo 候选站通过校验后，同一次 GitHub Actions 运行先把公开 Markdown 保存到 `main`，再部署到 Pages。线上发布标记和搜索索引与产物一致后，工作流才回写本批新文章的「已 archive」并更新同步状态（提交带 `[skip ci]`，避免重复触发）。北京时间每天 23:15 触发，`main` 推送也会触发。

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

科文路与看川足的正文位于一级标题「正文」和紧接的下一个一级标题「其他部分」之间。研究文章按「报告日期」排序，以「覆盖时段」开头，按主题和类型打标签。单批合计最多接受 50 篇新增或修订，超过时在写入与发布前中止。遇到正文截断、无法处理的块或疑似私有链接时，本轮在上传 Pages 产物之前停止。已有的文章保留在站内。若要更新已发布文章，直接保持「是否 archive」勾选并在 Notion 修改正文或公开元数据即可，无需清除「已 archive」。

如果 Markdown 已保存而部署或回写失败，重新发起 `deploy`。对于尚未回写的新文章，只要仍在最新十篇中且「已 archive」未勾选，就会再次进入本批清单；已保存的正文会继续参与构建。若文章在重试前移出最新十篇，正文仍会参与构建，勾选状态需要单独处理。

本地运行需要 Python、Hugo 0.170.1 和上表的环境变量。通过已有的凭据注入方式提供这些变量。

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/sync_notion.py --check
```

## 技术文章构建

写法见 [STUDY.md](STUDY.md)。发布时保留 Notion 导出的 Markdown 原文。在临时副本转换行内公式分隔符，Hugo 内置 KaTeX 生成 MathML，Mermaid 在离线 Chrome 中生成明暗两套 SVG，作为图片嵌入正文。读者无需下载渲染库。图下可展开源码。

本地完整预览需要 Chrome、Node.js、Python 依赖和 Hugo。先运行下列步骤，再为输出目录构建 Pagefind 索引并执行原有校验。

```sh
npm ci --prefix scripts/diagrams --ignore-scripts --no-audit --no-fund
work=$(mktemp -d)
python3 scripts/prepare_math.py content "$work/render"
hugo --noBuildLock --contentDir "$work/render" --destination "$work/site"
node scripts/diagrams/render.mjs "$work/site"
```

未识别的数学命令回显 TeX。图表不合法时构建会指出文章 ID 并中止，保留已发布版本和待归档标记。修正原稿后重跑。
