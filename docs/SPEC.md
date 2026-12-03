# 系列工程规范（SPEC · 唯一真源）

本文件并入并改写自旧 `spec/SERIES-SPEC.md`，约束 44 册的结构、清洗口径、五项验收指标与写作禁令。
旧文件保留在 `spec/` 作历史参照，新册与后续维护以本文件为准。

> **口径变更**：页数、书签、册数都不再是验收标准；旧规格中「页数区间」「书签 ≥200」「节数固定结构」等物理量口径作废，只作为事实记录在 `docs/STATUS.md`。唯一验收标准是第 5 节的五项知识链指标。

## 1. 仓库分组与册结构

- 前史六卷（group=`pre`）：`pre-math` `pre-algo` `pre-os` `pre-ai` `pre-cnn` `pre-combined`。
- 正编三十三册（group=`main`）：slug 见 `data/books.json`。
- 新五册（group=`new`）：`calc-book` `csci-book` `geo-book` `topo-book` `crypto-book`。

每册源码目录 `src/<slug>/`：

```
src/<slug>/
├── main.tex            # 文档装配：封面 / 目录 / 两部 \input 清单
├── preamble.tex        # 版式、字体、颜色、宏包（每册一份，单册可独立编译）
├── book.json           # 生成元数据：title/subtitle/category/chapters/deps/metrics/src_hash
├── cover/cover.json    # 封面元数据（标题页正文现内联 main.tex，见 DECISIONS）
├── part1/  ch01..ch09.tex + appendix.tex
└── part2/  ch01..ch12.tex + appendix.tex
```

## 2. 版式常量（禁改）

A4；top 2.55 / bottom 2.6 / left·right 2.35 cm；`\linespread{1.33}`；`\parindent 2em`；`\parskip 0.3em`；`\tabcolsep 6pt`；`\arraystretch 1.28`。
颜色 ink=1B3A57、rust=8C4B2F、mist=EDF1F5、graytx=5A6169、rule=C9D1D9、tabrule=9BA7B0、covpanel=E6ECF2。
字体 TeX Gyre Termes / Noto Serif CJK SC + TeX Gyre Heros / Noto Sans CJK SC。

`preamble.tex` 只允许改四处：页眉书名简称、`pdftitle`、`pdfsubject`、`pdfkeywords`；其余章节样式、目录、盒子、表格、listings、hyperref、部页/附录样式一行不改。

## 3. 章节结构规格

### 3.1 正编 / 新五册（main / new）

- 固定 21 章：部一 9 章 + 部二 12 章，双附录。
- 部一每章：引言段 → 正文节 → `keypoint` 盒子 → `算例：…` → `深入：…` → `三个常见误解` → `五道小练习` → `在主手册里的落点` 三列表。
- 部二每章：引言段 → 正文节 → `keypoint` → `算例：…` → `深入：…` → `史料注：三处细节` → `格局判断` → 落点三列表。
- 落点表：`\begin{tabular}{@{}p{4.43cm}p{4.43cm}p{6.55cm}@{}}`，三列「本部节号+标题 / 另一部节号+标题 / 需要什么」；节号必须真实存在。

### 3.2 前史六卷（pre）

模板异构，源码级只稳定要求每章有 `算例：…`；其余板块（练习/深入/史料注）按各卷既有体例，不套正编口径。`pre-combined` 为合订卷，结构块指标豁免（见 DECISIONS ADR-004）。

### 3.3 附录装配

- 部一附录：`\appendix` + `\def\CTEXthechapter{附录\ \thechapter}` + `\appstyle`。
- 部二附录：`\appendix` + `\setcounter{chapter}{4}` + `\renewcommand{\thechapter}{\Alph{chapter}}` + `\renewcommand{\theHchapter}{IIA\Alph{chapter}}` + `\setcounter{section}{0}` + 附录名重置 + `\appstyle`，字母从 E 起。

## 4. 清洗规则（正文版口径）

1. 删去元话语与过程性说明：合订说明、为什么装成一部、写作口径、版式注记、已知取舍、凡例、交付台账、命名规范等（禁词表见 `tools/check/check_quality.py` `BANNED`）。
2. 不出现作者自指：「作为 AI」「本模型」「我是一个」等；「成本模型」「规模模型」等复合词不算自指。
3. 前史六卷共 21 处公式引用在清洗口径下摘除，正文不回链对应公式（已知限制）。
4. 复杂公式以 MathML 内嵌；老内核浏览器可能降级（已知限制）。
5. 不改段落、公式、章节标题文字；工程改造只动路径/目录/装配。

## 5. 五项验收指标（审计口径）

纯语料 / 源码 / 数据可复算，不依赖 TeX、pandoc、PDF。每册给分子 / 分母 / 百分比，问题条目定位到册 / 章 / 节 / 句子原文片段。任一册任一指标不合格，该册即不合格；不用系列平均数掩盖单册失败。

| 指标 | 判定口径 | 阈值 |
| --- | --- | --- |
| M1 术语首现即定义（裸用率） | 术语表条目在非参考性章正文首现句（或紧邻句）有显式定义；裸用 = 出现但不满足定义判定。裸用率 = 裸用术语数 / 术语表条目数 | **裸用率 ≤ 5%**；分母为 0 记 `None`，不参与均值 |
| M2 章内链条七件齐 + 主张支撑 | 每章比对引言 / 节 / keypoint / 算例 / 深入 / 常见误解 / 练习七件，缺件逐章登记；keypoint 主张句的内容词须在本章其它节字面命中支撑，全部命中不到记悬空断言 | **七件不缺；悬空断言 0 条** |
| M3 前置引用不倒挂 | 章 / 节引用解析目标章号；目标章 index > 当前章 index 记倒挂；指后文须带「将在 / 后文」前瞻措辞 | **倒挂 0 处** |
| M4 跨册依赖 DAG | 前置 / 互引 / 桥接三类边建图；环只在「前置」子图上用 Tarjan SCC 判定；孤立、只出不进、只进不出单列登记 | **前置子图无环** |
| M5 断言有据 | 每册抽 20 处数字 / 年份 / 人名 / 结论，归入自带出处 `cited`、公开可核 `verified`、无据 `unsourced`、作者判断 `judgment`；有据 = `cited` + `verified`，`judgment` 不计无据 | **无据 0 条** |

### 5.1 判定与复算

- 复算命令（审计目录下，仅用 Python3 标准库，只读语料 / 源码 / 星云卡）：

```bash
make audit     # 等价于 python3 tools/audit/run_all.py
# 产出 审计/metrics.json 与 审计/原始命中明细/<slug>.json
```

- 参考性章（术语表 / 速查卡 / 年表 / 补遗 / 延伸阅读 / 习题 / 答案等）不参与论证链条判定；术语条目只从术语附录章解析。
- M5 每册只抽 20 处，无据率是样本点估计，**不许外推为全书断言占比**；扩大抽样或改配额后册级无据率可能变动，本口径只对当批样本负责。
- 字面回查不做语义复述判定；换词表述的主张可能被判悬空，候选条目带原句供人工复核。

### 5.2 仓库内自检与审计口径的关系

`make check`（`tools/check/check_quality.py`）是源码 / 数据层面的构建期辅助自检：结构块完整率、章节齐备率、节号有效率、元话语干净率、清单一致率。章节齐备率的分母自 2026-12-04 起改为 `main.tex` 实际声明的章数 + 双附录（此前写死 21+2，导致 18–21 章册被系统性判低）；`src/stat-book` 等旧册同口径复算后为 100%。它在干净机器上无需 TeX/pandoc 即可跑通，**不替代** 5.1 节五项审计判定；两项口径的问题都要定位到文件 / 行。

### 5.3 复算（干净 clone 可重跑）

五项指标与图谱生成器都在仓库内，只依赖 Python3 标准库，不读 TeX 中间件、不读 PDF：

```bash
make setup          # 建 venv、装 pymupdf 等构建依赖（审计本身不需要）
make audit          # -> 审计/metrics.json、审计/原始命中明细/<slug>.json
make graph          # -> 知识链/dag.json、知识链/graph.html
```

分子 / 分母定义（逐册，不取系列均值）：

| 指标 | 分子 | 分母 | 判定 |
|---|---|---|---|
| M1 裸用率 | 术语表条目在非参考章正文首现（跳过章/节标题）后 160 字内无「是指/指的是/定义为/称为/记作/即/是/所谓」且非括号英文名的条数 | 术语表条目数（`术语表` 章 longtable 行数） | ≤5%，分母 0 记 None |
| M2 缺件 / 悬空 | 缺件：引言/节≥3/keypoint/算例/深入/误解/练习 七件中缺的件数；悬空：keypoint 每句取 3 字以上中文串，在本章正文（去 keypoint）无一命中 | 章数 / keypoint 句数 | 缺件 0；悬空 0 |
| M3 倒挂 | 「第 N 章」且 N>当前章序，前 14 字内无「将在/后文/后面/下一章/后续/留待」的处数 | 全册「第 N 章」引用总处数 | 0 |
| M4 环 / 孤立 | 前置子图 Tarjan SCC 中 size>1 或自环的块数；入度出度皆 0 的册数 | — | 环 0 |
| M5 无据率 | 抽 20 处含四位年份 / 百分数 / 书名号的句子，无「见/据/参考/引自/摘自/文献」、无「笔者/本书认为」、非定理公式、非年份事实的条数 | 20（不足则实际条数） | 0；只对样本负责 |

图的口径：桥接卡从 `星云卡/桥接/*.md` 的 frontmatter（`a` / `b`）解析；`interref` 只收双向对，
单边由 `tools/knowledge/build_edges.py` 补反向并计入 `sym`；`rel=前提` 的边一律归位到 `deps`，
不留在互引里。

## 6. 口径禁令（写作与结论）

1. 每个「更快/更好/更安全」写清模型、规模、区间；失败与代价必写。
2. 时间线章节只做格局判断，不做趋势预言；闭源或未披露标「据公开披露」。
3. 2020s 及以后只写已观测事实；未评审结论必须显式标注「未评审」，不得写成定论（例：ω=9/4 标未评审）。
4. 中文，本科高年级可读；正文不出现自指。
5. 不提供合并总 PDF；不提供 EPUB/Word/Mobi 成品（见 CAPABILITY.md）。

## 7. 编译与核验

```bash
make setup                      # 装 Python 依赖 + 宽松环境检查
make check-env                  # 严格环境检查
make check                      # 仓库内结构 / 清单自检（无需 TeX/pandoc）
make build-book SLUG=matrix-book
make consistency                # 抽 6 册重编译比对
```

单遍 xelatex 约 20–25 s（本机 2 vCPU），至少两遍；要求 error=0、Overfull 尽量为 0。
