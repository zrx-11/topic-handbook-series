# 系列工程规范（SPEC · 唯一真源）

本文件并入并改写自旧 `spec/SERIES-SPEC.md`，约束 43 册的结构、清洗口径、五项质量指标与写作禁令。
旧文件保留在 `spec/` 作历史参照，新册与后续维护以本文件为准。

## 1. 仓库分组与册结构

- 前史六卷（group=`pre`）：`pre-math` `pre-algo` `pre-os` `pre-ai` `pre-cnn` `pre-combined`。
- 正编三十三册（group=`main`）：slug 见 `data/books.json`。
- 新四册（group=`new`）：`calc-book` `csci-book` `geo-book` `topo-book`。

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

### 3.1 正编 / 新四册（main / new）

- 固定 21 章：部一 9 章 + 部二 12 章，双附录。
- 部一每章：引言段 → 3–6 节 → `keypoint` 盒子 → `算例：…` → `深入：…` → `三个常见误解` → `五道小练习` → `在主手册里的落点` 三列表。
- 部二每章：引言段 → 3–6 节 → `keypoint` → `算例：…` → `深入：…` → `史料注：三处细节` → `格局判断` → 落点三列表。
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

## 5. 五项质量指标（`make check`）

纯源码/数据计算，不依赖 TeX、pandoc、PDF。每册给 分子/分母/百分比 + 问题条目（文件:行）。

| 指标 | 口径 | 分母 | 阈值（main/new） | 阈值（pre） |
| --- | --- | --- | ---: | ---: |
| `structure_blocks` 结构块完整率 | 每章固定板块关键词命中数 | 应有板块数 | 0.90 | 0.80 |
| `chapter_completeness` 章节齐备率 | 9+12 章 + 双附录文件齐备 | 23 | 1.00 | 1.00 |
| `section_ref_validity` 节号有效率 | 落点表单元格开头 `章.节` 且章号存在 | 识别到的引用数（无引用记 1/1） | 0.80 | 0.80 |
| `meta_discourse_clean` 元话语干净率 | 未命中禁词的行 / 扫描总行数 | tex 总行数 | 0.99 | 0.99 |
| `manifest_consistency` 清单一致率 | main/preamble/part1/part2/slug/src_hash 六项对齐 | 6 | 1.00 | 1.00 |

系列级附加校验：src 与 `books.json`/`pdf-links.json` slug 对齐；互引册名存在；星云索引内链可达。
任一指标低于阈值或存在系列级问题，`make check` 退出码非 0。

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
make check                      # 五项指标 + 结构校验（无需 TeX/pandoc）
make build-book SLUG=matrix-book
make consistency                # 抽 6 册重编译比对
```

单遍 xelatex 约 20–25 s（本机 2 vCPU），至少两遍；要求 error=0、Overfull=0。
