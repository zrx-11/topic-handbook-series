# 决策记录（ADR）

按日期记取舍；每条给背景、决定、代价/备选。日期为本次工程化落地日 2026-12-03。

## ADR-001 保留 `pdf/` 目录名，不改为 `.pdf/`

- **背景**：任务草稿写的是 `.pdf/`，判断为笔误。
- **决定**：沿用现有 `pdf/` 目录名。
- **理由**：GitHub Pages 的 `/pdf/<slug>.pdf` 已上线；`data/pdf-links.json` 的 `path` 字段、README 43 条链接、`index.html` 内 PDF 按钮三条引用链都指着它。
- **代价**：若将来确要改名，必须同步三处：① `data/pdf-links.json` 的 `path`；② README / `index.html` 链接；③ Pages 实际目录。漏一处即断链。

## ADR-002 正文删元话语与过程性说明

- **背景**：早期稿含合订说明、写作口径、版式注记、交付台账等过程文字。
- **决定**：正文版统一摘除；禁词表固化在 `tools/check/check_quality.py` `BANNED`，`make check` 扫描残留。
- **代价**：部分背景信息从正文移到仓库文档（docs/），不再随书分发。

## ADR-003 合集 EPUB 下线，ebooklib 仅留兼容

- **背景**：历史上出过单册/合集 EPUB；当前对外只提供 PDF + HTML 阅读器。
- **决定**：流水线不再产 EPUB；`ebooklib` 保留在 requirements.txt 标为可选，不装不影响 `make check`。
- **备选**：将来恢复 EPUB 走 `tools/` 既有脚本，输入仍为 `src/`。

## ADR-004 前史六卷结构口径从宽，pre-combined 结构块豁免

- **背景**：前史六卷章末板块不统一（无固定「误解/练习/史料注/格局判断」）；`pre-combined` 是两史合订卷，模板完全不同。
- **决定**：前史结构块只核稳定的「算例」，阈值 0.80；`pre-combined` 不参与结构块评分。
- **代价**：前史册的板块完整性不如正编可机检，需人工复核；豁免名单硬编码在 `check_quality.py` `STRUCTURE_EXEMPT`。

## ADR-005 `src_hash` 排除生成元数据

- **背景**：每册 `book.json`、`cover/cover.json` 由脚本生成；若计入 hash，每次重新生成台账都会造成 hash 漂移。
- **决定**：`src_hash` 只统计 tex 等源码文件，排除 `book.json` 与 `cover/`。
- **代价**：封面元数据改动不触发 hash 告警；正文 tex 改动必触发。

## ADR-006 标题页暂留 main.tex 内联，`cover/` 只放元数据

- **背景**：要求每册有 `cover/` 目录；现存 43 册标题页（titlepage）正文内联在 `main.tex`。
- **决定**：本轮不把标题页逐册拆成 `cover/cover.tex`（避免 43 处正文级改动）；`cover/cover.json` 记录标题/副题/分类；`_template` 给出可拆分的目标布局。
- **代价**：单册自足程度低于理想态；全局换封面版式仍需改各册 main.tex（见 EDITING.md 已知人工项）。

## ADR-007 宏定义双轨过渡

- **背景**：要求 `src/_shared/macros.tex` 作宏单一真源；现存 43 册 preamble 各自内联同名宏。
- **决定**：新增 `_shared/macros.tex`；旧 preamble 暂保留内联副本（保证单册独立可编译）；新册从 `_template` 复制后 `\input{../_shared/macros.tex}`。
- **代价**：两套宏并存期间，改宏要两处同步；后续逐册迁移到 `\input`。

## ADR-008 合并工程：册/部在 PDF 大纲同级，严格四级嵌套未自动实现

- **背景**：`make merge` 要求书签层级「册→部→章→节」。
- **决定**：合并工程外层册 `\part` 与内层部 `\part` 在 book 类大纲中同为一级；章二级、节三级。
- **代价**：未做到册嵌套部的四级大纲；需要时人工在合并 preamble 调 `titlesec`/`tocdepth`。附录字母跨册衔接、跨册 `\ref` 重写脚本已做 slug 前缀，语义对齐仍需人工复核。

## ADR-009 矩阵卷源码滞后于已发布 PDF（已知漂移）

- **背景**：已发布 `pdf/matrix-book.pdf` 71 页含 ω 一节；`src/matrix-book/` 解包源码不含该节（tar 包早于那次补节提交）。
- **决定**：本轮不改正文，不把 ω 节回填源码；一致性抽检如实报矩阵卷 CJK 偏差，列入 HANDOFF 未决项。
- **代价**：`make consistency` 矩阵卷一项不达标；其余 5 册精确一致。

## ADR-010 未评审结论必须标注，不写成定论

- **背景**：如 ω=9/4 一类结论尚未评审。
- **决定**：口径禁令写入 SPEC 第 6 节；未评审内容在正文/索引中显式标「未评审」。
- **代价**：无（写作约束）。

## ADR-011 `make check` 不依赖 TeX/pandoc

- **背景**：干净机器常无 TeX 发行版；校验必须能从仓库自带 `src/`+`data/` 算出。
- **决定**：五项指标纯标准库实现；pymupdf 只用于一致性抽检与 Release 校验；TeX/pandoc 仅在 build/reader 阶段调用。
- **代价**：源码级校验看不到编译后的真实页数/书签/Overfull，这些以已发布 PDF 台账为准。

## ADR-012 外部源缺失时回退仓库快照

- **背景**：星云库、互引目录在仓库外；干净克隆拿不到。
- **决定**：生成脚本检测外部目录，缺失则沿用仓库内已提交的 `data/*.json`，不报错、不伪造。
- **代价**：仓库外新增卡片/互引在克隆环境不可见，需在有外部源的机器上 `make data` 刷新后提交。
