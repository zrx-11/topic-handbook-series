# 装配手册：从「src 多了一册」到「Pages 能点开」

一条命令：`make assemble SLUG=<slug> NO=<序号> NAME=<中文名>`

它把下面九步串起来，任一步失败即中止（make 的默认 -e 行为），并留下当步日志。
**根目录 `index.html`、`catalog/`、`pdf/` 不在自动覆盖范围**：`make assemble` 只写
`build/`、`data/`、`tools/` 台账与 `pdf-links.json`，最后一关是 `make deploy-dry`
（只校验、不推送）。要真正上线，见文末「人工确认」。

## 前置条件

- `pdf/<slug>.pdf` 已存在（先 `make build-book SLUG=<slug>`，再把 `build/<slug>/main.pdf` 复制进 `pdf/`）；
- `src/<slug>/book.json` 里有 `name` / `subtitle` / `category`；
- 环境有 `xelatex`、`pandoc`、Noto CJK（`make check-env`）。

## 九步

| # | 步骤 | 输入 | 输出 | 失败时看 |
|---|---|---|---|---|
| 1 | `register_book.py` | `src/<slug>/book.json`、`pdf/<slug>.pdf`（取页数/书签/部章节） | `tools/repo/slug-map.json`、`tools/catalog/catalog_paged.json`、`data/pdf-links.json` 各加/覆盖一条 | 报错直接说明缺源码或缺 PDF；页数取自 PDF，编译没成功会先卡在这里 |
| 2 | `sync_pdf_links.py` | `pdf/*.pdf` 实况 | 重算 `data/pdf-links.json` 的 bytes / md5 / pages / bookmarks | `[sync-links] 修正 N 条`；N 异常大说明有 PDF 被重编过 |
| 3 | `make data` | `src/*/book.json` | `data/books.json` 的 chapters / deps / cjk_chars、`src_hash` | `build/book-meta.log`；`src 与 books.json slug 不一致` 会在这里暴露 |
| 4 | `make catalog` | `catalog_paged.json` | `build/catalog/catalog.json`（册/部/章/节计数） | `build/catalog/catalog.json` 的 `counts`；章数没涨说明第 1 步 parts 解析为空 |
| 5 | `build_catalog_pdf.py` | `catalog_paged.json` | `catalog/catalog-<N>.pdf`（两遍 xelatex） | `build/catalog/catalog-<N>.log`，查 `Undefined control sequence` 与缺字 |
| 6 | `make reader` | `data/books.json` + `src/*` | `build/reader/index.html` | `[reader] N 册`；字节数应随册数单调增长 |
| 7 | `make vault` | 星云库目录（`../obsidian-手册星云`） | `build/vault-index.json`；库不存在则沿用已提交索引 | `[vault] 星云库不存在 … 沿用 2952 条`，此时孤立节点判定不可信 |
| 8 | `make consistency` | `src/*` + `pdf/*` | `build/consistency.json`（抽样 6 册重编译比对页数/书签/字数） | 单册 `pages: x/y` 不一致即停，看 `build/consistency/<slug>.log` |
| 9 | `make deploy-dry` | 根目录 `index.html`、`catalog-<N>.pdf`、`pdf-links.json` | 部署前检查（字节、md5、条数） | `[deploy-dry][FAIL]` 行直接点名缺哪个交付物或哪册 md5 不符 |

`make release`（dry-run）跟在第 9 步后跑，核对资产清单：只允许「分册 PDF + 当前目录版」与「源码包」两个 zip，**不出现合集 PDF**。

## 人工确认（不在 `make assemble` 职权内）

`make deploy-dry` 全绿后，根目录仍是上一版。要用新产物覆盖根目录，必须由人确认后执行：

```bash
cp build/reader/index.html index.html     # 阅读器
cp catalog/catalog-<N>.pdf catalog/       # 目录版（旧版保留可回溯）
git add -A && git commit -m "release: <N> 册"
git push "https://oauth2:<PAT>@github.com/zrx-11/topic-handbook-series.git" main
```

推送后等 Pages 构建，打开站点核对标题里的册数与新册目录项。

## 当前已知口径项

- `make vault` 的星云库在仓库外（`../obsidian-手册星云`），干净 clone 下必定走「沿用旧索引」分支，孤立节点数仅供参考；
- `make consistency` 只抽 6 册，不覆盖全量；全量比对要另跑 `tools/check/check_quality.py`；
- `check_quality.py` 的 `chapter_completeness` 分母写死 9+12、附录 H 写死 21，18–21 章的册会天然判低，属口径项而非内容缺陷。
