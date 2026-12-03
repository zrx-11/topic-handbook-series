# 主题手册系列（43 册）

43 册主题手册的正文版（已删去元话语与过程性说明），源工程基于统一 LaTeX 母版，分为前史六卷、正编三十三册、新四册三组。仓库内附一个单文件 HTML 阅读器：在 Pages 首页或本地浏览器打开 `index.html` 即可按册翻阅、全文检索，点 PDF 按钮打开对应分册。

## 43 册清单

> 共 43 个分册文件。下表由 `data/pdf-links.json` 程序生成，页数与书签数以该表为唯一来源。

| 编号 | 册名 | 页数 | 书签 | PDF |
| --- | --- | ---: | ---: | --- |
| 00-1 | 数学 | 65 | 174 | [PDF](pdf/pre-math.pdf) |
| 00-2 | 算法 | 78 | 157 | [PDF](pdf/pre-algo.pdf) |
| 00-3 | 操作系统 | 66 | 200 | [PDF](pdf/pre-os.pdf) |
| 00-4 | 人工智能 | 66 | 184 | [PDF](pdf/pre-ai.pdf) |
| 00-5 | 卷积神经网络 | 91 | 168 | [PDF](pdf/pre-cnn.pdf) |
| 00-6 | 从注意力到 Transformer | 174 | 474 | [PDF](pdf/pre-combined.pdf) |
| 01 | 编程语言 | 78 | 201 | [PDF](pdf/lang-book.pdf) |
| 02 | 符号 | 81 | 190 | [PDF](pdf/sign-book.pdf) |
| 03 | 逻辑 | 74 | 189 | [PDF](pdf/logic-book.pdf) |
| 04 | 索引 | 74 | 188 | [PDF](pdf/index-book.pdf) |
| 05 | 模型 | 74 | 189 | [PDF](pdf/model-book.pdf) |
| 06 | 处理器 | 73 | 189 | [PDF](pdf/cpu-book.pdf) |
| 07 | 计算机 | 73 | 189 | [PDF](pdf/computer-book.pdf) |
| 08 | 架构 | 76 | 190 | [PDF](pdf/arch-book.pdf) |
| 09 | 信息 | 68 | 180 | [PDF](pdf/info-book.pdf) |
| 10 | 反向代理 | 73 | 191 | [PDF](pdf/proxy-book.pdf) |
| 11 | 边界 | 88 | 201 | [PDF](pdf/boundary-book.pdf) |
| 12 | 系统 | 72 | 180 | [PDF](pdf/sys-book.pdf) |
| 13 | 卷积 | 76 | 189 | [PDF](pdf/conv-book.pdf) |
| 14 | 矩阵 | 71 | 185 | [PDF](pdf/matrix-book.pdf) |
| 15 | 概率 | 67 | 180 | [PDF](pdf/prob-book.pdf) |
| 16 | 线性与非线性 | 76 | 180 | [PDF](pdf/nonlinear-book.pdf) |
| 17 | 测度 | 67 | 180 | [PDF](pdf/measure-book.pdf) |
| 18 | 科学 | 72 | 189 | [PDF](pdf/science-book.pdf) |
| 19 | 方法论 | 73 | 180 | [PDF](pdf/method-book.pdf) |
| 20 | 理·工·文 | 84 | 189 | [PDF](pdf/tri-book.pdf) |
| 21 | 工具性 | 87 | 201 | [PDF](pdf/tool-book.pdf) |
| 22 | 量子计算 | 65 | 191 | [PDF](pdf/quantum-book.pdf) |
| 23 | 本体论 | 78 | 190 | [PDF](pdf/ontology-book.pdf) |
| 24 | 形而上学 | 76 | 183 | [PDF](pdf/meta-book.pdf) |
| 25 | 存在 | 66 | 190 | [PDF](pdf/being-book.pdf) |
| 26 | 思维 | 76 | 184 | [PDF](pdf/think-book.pdf) |
| 27 | 幻觉 | 73 | 205 | [PDF](pdf/halluc-book.pdf) |
| 28 | 大语言模型 | 72 | 189 | [PDF](pdf/llm-book.pdf) |
| 29 | 智能体 | 89 | 189 | [PDF](pdf/agent-book.pdf) |
| 30 | Vibe Coding | 83 | 180 | [PDF](pdf/vibe-book.pdf) |
| 31 | 开源 | 86 | 190 | [PDF](pdf/oss-book.pdf) |
| 32 | 历史 | 72 | 180 | [PDF](pdf/hist-book.pdf) |
| 33 | 主义 | 70 | 181 | [PDF](pdf/ism-book.pdf) |
| 34 | 微积分 | 70 | 189 | [PDF](pdf/calc-book.pdf) |
| 35 | 计算科学 | 76 | 201 | [PDF](pdf/csci-book.pdf) |
| 36 | 几何 | 75 | 189 | [PDF](pdf/geo-book.pdf) |
| 37 | 拓扑 | 67 | 180 | [PDF](pdf/topo-book.pdf) |

## 怎么读

- 在线：直接打开本仓库的 Pages 首页，选册后翻页，顶部检索词可在正文内命中。
- 本地：把 `pdf/` 目录与 `index.html` 放在同一层目录再打开；若只单独拷贝 `index.html`，PDF 按钮的相对路径会失效，降级到链接表中的 CDN 单册地址。
- `file://` 协议下 Chromium 会拦截读取本地 `./pdf/`，此时同样走 CDN 兜底。

## 目录版

`catalog/catalog-43.pdf` 是全系列总编目录版：57 页，四级条目为 43 册 / 86 部 / 1333 章 / 6584 节，PDF 大纲书签 133 条，另附 260 条概念索引。它只承担目录与检索定位，不含分册正文。

## 怎么本地编译

依赖：TeX Live（含 xelatex 与 Noto Serif/Sans CJK 字体）；Python 3 + pymupdf。

1. 解包 `src/handbook-src-43.tar.gz`，每册对应一个 slug 目录；
2. 在某册目录下两遍编译：`xelatex -interaction=nonstopmode main.tex`；
3. 语料转换：`python3 tools/tex2html/convert.py`；验收校验：`python3 tools/check_book.py <册目录>`；
4. 目录版：`bash tools/catalog/build_all43.sh`（骨架 → 注入页码 → 并入概念/路线/分类 → 两遍 xelatex → 全量核对与抽样）。

## 可复现性

`src/handbook-src-43.tar.gz` 内 43 个 slug 目录与 `data/pdf-links.json`、`tools/repo/slug-map.json` 一一对应；`tools/` 下是清洗、转换、校验、目录版构建以及前史封面与清单脚本。解包后每册一个 slug 目录，结构为 `main.tex`、`preamble.tex`、`part1/`、`part2/`。

## 已知限制

1. 前史六卷共 21 处公式引用在清洗口径下被摘除，正文不再回链对应公式；
2. 目录版中 10 条附录 F.x 字母编号子项的页码回退到书签页定位，可能与实际正文页相差一页；
3. HTML 内复杂公式以 MathML 内嵌，未装 MathML 渲染能力的老内核浏览器可能降级显示；
4. `file://` 下 Chromium 会拦截本地 `./pdf/` 读取，PDF 按钮降级到 CDN 兜底链接；
5. 本仓库不提供任何合集/合并 PDF。

## 许可

正文与代码均以 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 发布：非商业使用，署名作者。全文许可条款见 `LICENSE`。
