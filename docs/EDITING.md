# 编辑指南（EDITING）

四类常见改动的命令、影响面与实测结果。原则：先读 SPEC.md 口径禁令；不改段落/公式/标题文字，除非任务明确要求。

## 1. 全局改版式

**改哪里**

- 版式常量（页边距、行距、配色、字体、标题样式）：各册 `src/<slug>/preamble.tex`；新真源候选 `src/_shared/macros.tex`（目前只收语义/数学宏，见 ADR-007）。
- 宏定义：`src/_shared/macros.tex`。

**命令**

```bash
# 改完后重编受影响分册（all = 全量）
make restyle BOOKS=all
# 或单册
make restyle BOOKS=matrix-book
# 校验
make check
```

**影响面**

| 产物 | 是否受影响 | 说明 |
| --- | --- | --- |
| PDF | 是 | 必须重编译分册，页数/书签可能变，重跑 `make consistency` 比对 |
| HTML 阅读器 | 部分 | 版式样式不进纯文本语料；公式/标题结构变化后需 `make reader` 重建 |
| 星云卡片 | 否 | 卡片来自 frontmatter 与正文概念，版式改动不触发重建 |

**实测**：`make restyle BOOKS=matrix-book` 即单册两遍 xelatex，本机 43.7 s；全量未逐册跑（见 PIPELINE.md）。

## 2. 改单册结构（节号 / 落点表 / 书签 / 目录页码 / 概念索引）

**命令**

```bash
make renumber SLUG=matrix-book     # 审计现状，列出五处同步点
make build-book SLUG=matrix-book
make check
```

**五处必须同步**

1. 节号：`part1/part2` 各 `ch*.tex` 内 `\section` 顺序与编号；
2. 落点表：跨部/跨册引用的 `X.Y` 节号必须指向真实存在的节；
3. 书签：编译后 PDF 大纲层级（章/节）与标题一致；
4. 目录页码：两遍 xelatex 后 TOC 页码对齐；
5. 概念索引：`data/vault-index.json` 与星云卡标题随章名同步（在有星云库的机器上 `make vault`）。

**实测**：`renumber` 为只读审计，列出本册章/节清单与同步点；自动重排章号脚本替不了，需人工改 tex。

## 3. 合并多册

**命令**

```bash
make merge BOOKS=matrix-book,measure-book OUT=matrix-measure
# 只生成工程不编译：
python3 tools/build/merge.py --books matrix-book,measure-book --out matrix-measure --no-build
# 不生成册/部部页，仅连续章节流：
python3 tools/build/merge.py --books matrix-book,measure-book --out matrix-measure --no-build --no-parts
```

**产物**：`build/merge/<out>/` 可编译 LaTeX 工程；**不产成品 PDF 进仓库**，对外仍不提供合并 PDF。

**脚本已处理**

- 页码跨册连续（不再每册重置到 1）；章号册内各自重置；`\theHchapter` 加 slug 前缀保证书签锚点唯一；
- `\label` / `\ref` / `\eqref` 按 slug 加前缀，避免跨册锚点撞名；
- 单目录、合并书签；册页（`\part`）按册生成，可用 `--no-parts` 关闭。

**仍需人工处理**

- 附录字母跨册衔接：第二册附录字母当前从头起，未连续编号；
- 跨册 `\ref` 语义对齐：前缀已加，指向是否正确需人工复核；
- 严格四级大纲（册→部→章→节）：当前册/部在大纲同级，需在合并 preamble 调 `titlesec`/`tocdepth`。

**实测（矩阵 + 测度，本机）**

| 项 | 矩阵 | 测度 | 两册基线和 | 合并实测 | 偏差 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 页数 | 71 | 67 | 138 | 140 | +2（±2 容差内） |
| 书签 | 185 | 180 | 365 | 366 | +1 |

书签层级实测：一级 6（2 册 × 册/部条目）、二级 62（章+附录）、三级 298（节）；跨册引用编译无 halt-on-error 报错。

## 4. 换输出格式

同一份 `src/` 出多端：

| 输出 | 命令 | 说明 |
| --- | --- | --- |
| HTML 阅读器 | `make reader` | 纯文本兜底版落 `build/reader/`；MathML 语料转换接 pandoc 阶段 |
| 星云 Markdown 索引 | `make vault` | 只读扫描星云库 frontmatter，出 `data/vault-index.json` |
| EPUB / Word | （未实现） | 转换入口预留：EPUB 历史脚本在 `tools/`；Word 走 pandoc `--docx`。只给路径，不产成品 |

将来加 EPUB/Word：在 `tools/` 下新增阶段脚本，输入仍为 `src/`，产物落 `build/`，不回写仓库成品目录。

## 仍需人工、脚本替不了的操作（实话）

1. 章节文字、公式、标题的增删改写；
2. 章号/节号自动重排与落点表跨册对齐；
3. 封面标题页从 main.tex 拆到 `cover/cover.tex`；
4. 合并工程的附录字母连续编号与四级大纲嵌套；
5. 未评审结论的判定与标注。
