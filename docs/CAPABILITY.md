# 能力边界（CAPABILITY）

本仓库只通过三条渠道对外交付；每条渠道职责单一，不交叉承担。

## 1. Pages（在线读）

- 地址：https://zrx-11.github.io/topic-handbook-series/
- 唯一职责：在线阅读。不承担下载打包、协作修改。
- 册首页有「下载本册 PDF · 页数 · 体积」按钮；章页有常驻 PDF 按钮。
- 下载走本地相对路径 `./pdf/<slug>.pdf`（Pages 直下，不依赖 CDN）。
- 验收口径：全量 N 册点一遍，每个链接 HTTP 200、`Content-Type: application/pdf`、字节数与仓库文件一致；无死链；页面不出现 CDN 兜底链接。
- CDN 兜底只在一种场景出现：本地 `file://` 打开 `index.html` 被 Chromium 拦截读取本地 `./pdf/` 时，按钮降级到 `data/pdf-links.json` 的 CDN 单册地址；Pages 在线不走 CDN。

## 2. Release（下载）

只挂三类资产：

| 类 | 资产 | 内容要求 |
| --- | --- | --- |
| 分册 PDF | `<slug>.pdf`，一册一个，不合并 | 44 个单册；不提供合集 PDF |
| Markdown 包 | `handbook-md-vault.zip`（含 `.obsidian` 最小配置与 canvas）；`handbook-md-only.zip`（去配置变体，两个算一类） | 星云卡片 Markdown |
| 可复现源码包 | `handbook-latex-src.zip` | 必须含 `src/` 全量、`tools/`、`Makefile`、`docs/`、`data/`、`requirements.txt`，缺一不算 |

- `handbook-pdf-<N>.zip`（按当前册数命名的全量 PDF 打包）可保留，标为「可选」。
- 资产命名 ASCII；notes 三行导览模板见 `docs/release-notes-template.md`。
- 当前版本：未发 v1.1.0；`make release` 仅 dry-run 预演打包内容与校验和。

## 3. 仓库本体（协作）

- 职责：存放源码、脚本、文档、数据台账，供克隆后复现与接着改。
- 不承担「直接读书」职责：仓库内 `src/` 是 LaTeX 工程，不是阅读成品。

## 能力边界之外（四条否定）

1. **不提供合并总 PDF**：不出全系列合集 / 合订大 PDF，对外只有单册。
2. **不提供 EPUB / Word / Mobi**：当前交付格式为 PDF + HTML；转换路径在 EDITING.md 留口，不产成品。
3. **不承诺页数 / 书签达标**：验收只看 `make check` 五项指标；页数、书签以已发布 PDF 台账为准，源码改动后需重编译比对。
4. **不把未评审结论写成定论**：未评审内容（如 ω=9/4）必须显式标注「未评审」。
