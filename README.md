# 主题手册系列（43 册）

43 册主题手册的正文版（已删去元话语与过程性说明），源工程基于统一 LaTeX 母版，分为前史六卷、正编三十三册、新四册三组。仓库内附一个单文件 HTML 阅读器：在 Pages 首页或本地浏览器打开 `index.html` 即可按册翻阅、全文检索，点 PDF 按钮打开对应分册。

本仓库同时是**可复现工程**：克隆后按下面的命令能把校验、构建、台账重建跑一遍并接着做。工程约定见 [AGENTS.md](AGENTS.md)。

## 5 分钟跑起来

```bash
git clone <repo-url> && cd topic-handbook-series
make setup        # 装 Python 依赖（pymupdf/ebooklib）+ 检查系统工具
make check        # 五项指标 + 结构校验，纯源码/数据，不需要 TeX/pandoc
```

- `make check` 退出码 0 即基线通过；报告在 `build/report.json`，逐册台账在 `docs/STATUS.md`。
- 需要编译 PDF 时再装 TeX Live + CJK 字体（`make check-env` 会明确报缺什么和安装命令）。

常用目标：

| 命令 | 作用 |
| --- | --- |
| `make data` | 由快照重建 `data/` 台账与单册 `book.json` |
| `make build-book SLUG=matrix-book` | 单册重编到 `build/<slug>/`，不覆盖 `pdf/` |
| `make build-all` | 全量编译并记录耗时/机器规格 |
| `make consistency` | 抽 6 册重编译，比对页数/书签/CJK |
| `make reader` / `make catalog` / `make vault` | 重建阅读器 / 目录数据 / 星云索引 |
| `make merge BOOKS=a,b,c OUT=merged` | 合并多册为可编译工程（不产入库 PDF） |
| `make deploy-dry` | Pages 部署前检查（不推送） |
| `make release` | Release 资产打包预演（dry-run） |

## 目录导航

### 43 册清单

> 页数与书签数以 `data/pdf-links.json` 为唯一来源。

| 编号 | 册名 | 页数 | 书签 | PDF |
| --- | --- | ---: | ---: | --- |
| 00-1 | 数学 | 65 | 174 | [PDF](./pdf/pre-math.pdf) |
| 00-2 | 算法 | 78 | 157 | [PDF](./pdf/pre-algo.pdf) |
| 00-3 | 操作系统 | 66 | 200 | [PDF](./pdf/pre-os.pdf) |
| 00-4 | 人工智能 | 66 | 184 | [PDF](./pdf/pre-ai.pdf) |
| 00-5 | 卷积神经网络 | 91 | 168 | [PDF](./pdf/pre-cnn.pdf) |
| 00-6 | 从注意力到 Transformer | 174 | 474 | [PDF](./pdf/pre-combined.pdf) |
| 01 | 编程语言 | 78 | 201 | [PDF](./pdf/lang-book.pdf) |
| 02 | 符号 | 81 | 190 | [PDF](./pdf/sign-book.pdf) |
| 03 | 逻辑 | 74 | 189 | [PDF](./pdf/logic-book.pdf) |
| 04 | 索引 | 74 | 188 | [PDF](./pdf/index-book.pdf) |
| 05 | 模型 | 74 | 189 | [PDF](./pdf/model-book.pdf) |
| 06 | 处理器 | 73 | 189 | [PDF](./pdf/cpu-book.pdf) |
| 07 | 计算机 | 73 | 189 | [PDF](./pdf/computer-book.pdf) |
| 08 | 架构 | 76 | 190 | [PDF](./pdf/arch-book.pdf) |
| 09 | 信息 | 68 | 180 | [PDF](./pdf/info-book.pdf) |
| 10 | 反向代理 | 73 | 191 | [PDF](./pdf/proxy-book.pdf) |
| 11 | 边界 | 88 | 201 | [PDF](./pdf/boundary-book.pdf) |
| 12 | 系统 | 72 | 180 | [PDF](./pdf/sys-book.pdf) |
| 13 | 卷积 | 76 | 189 | [PDF](./pdf/conv-book.pdf) |
| 14 | 矩阵 | 71 | 185 | [PDF](./pdf/matrix-book.pdf) |
| 15 | 概率 | 67 | 180 | [PDF](./pdf/prob-book.pdf) |
| 16 | 线性与非线性 | 76 | 180 | [PDF](./pdf/nonlinear-book.pdf) |
| 17 | 测度 | 67 | 180 | [PDF](./pdf/measure-book.pdf) |
| 18 | 科学 | 72 | 189 | [PDF](./pdf/science-book.pdf) |
| 19 | 方法论 | 73 | 180 | [PDF](./pdf/method-book.pdf) |
| 20 | 理·工·文 | 84 | 189 | [PDF](./pdf/tri-book.pdf) |
| 21 | 工具性 | 87 | 201 | [PDF](./pdf/tool-book.pdf) |
| 22 | 量子计算 | 65 | 191 | [PDF](./pdf/quantum-book.pdf) |
| 23 | 本体论 | 78 | 190 | [PDF](./pdf/ontology-book.pdf) |
| 24 | 形而上学 | 76 | 183 | [PDF](./pdf/meta-book.pdf) |
| 25 | 存在 | 66 | 190 | [PDF](./pdf/being-book.pdf) |
| 26 | 思维 | 76 | 184 | [PDF](./pdf/think-book.pdf) |
| 27 | 幻觉 | 73 | 205 | [PDF](./pdf/halluc-book.pdf) |
| 28 | 大语言模型 | 72 | 189 | [PDF](./pdf/llm-book.pdf) |
| 29 | 智能体 | 89 | 189 | [PDF](./pdf/agent-book.pdf) |
| 30 | Vibe Coding | 83 | 180 | [PDF](./pdf/vibe-book.pdf) |
| 31 | 开源 | 86 | 190 | [PDF](./pdf/oss-book.pdf) |
| 32 | 历史 | 72 | 180 | [PDF](./pdf/hist-book.pdf) |
| 33 | 主义 | 70 | 181 | [PDF](./pdf/ism-book.pdf) |
| 34 | 微积分 | 70 | 189 | [PDF](./pdf/calc-book.pdf) |
| 35 | 计算科学 | 76 | 201 | [PDF](./pdf/csci-book.pdf) |
| 36 | 几何 | 75 | 189 | [PDF](./pdf/geo-book.pdf) |
| 37 | 拓扑 | 67 | 180 | [PDF](./pdf/topo-book.pdf) |

### 文档

- [docs/SPEC.md](docs/SPEC.md)：结构规格、清洗规则、五项指标、口径禁令
- [docs/PIPELINE.md](docs/PIPELINE.md)：每步输入/输出/命令/耗时与机器规格
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)：目录职责、数据流、脚本分工
- [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)：需求台账（来源 + 状态）
- [docs/DECISIONS.md](docs/DECISIONS.md)：ADR 取舍记录
- [docs/HANDOFF.md](docs/HANDOFF.md)：当前状态 / 未决项 / 坑清单
- [docs/STATUS.md](docs/STATUS.md)：43 册逐册指标表（脚本生成）
- [docs/CAPABILITY.md](docs/CAPABILITY.md)：三渠道与能力边界
- [docs/EDITING.md](docs/EDITING.md)：改版式 / 改结构 / 合并 / 换输出

## 三种获取方式

- **在线读** → Pages：https://zrx-11.github.io/topic-handbook-series/
- **下载** → Release 三类资产：分册 PDF、Markdown 星云包、可复现源码包（见 [docs/CAPABILITY.md](docs/CAPABILITY.md)）
- **要改 / 要合并** → 克隆仓库，按 [docs/EDITING.md](docs/EDITING.md) 操作

## 能力边界

1. 不提供合并总 PDF；
2. 不提供 EPUB / Word / Mobi 成品；
3. 不承诺页数、书签达标，验收只看五项指标；
4. 未评审结论不写成定论（如 ω=9/4 标未评审）。

## 目录版

`catalog/catalog-43.pdf` 是全系列总编目录版：四级条目为 43 册 / 86 部 / 1333 章 / 6585 节，另附概念索引。它只承担目录与检索定位，不含分册正文。

## 本地编译

依赖：TeX Live（含 xelatex 与 Noto Serif/Sans CJK 字体）；Python 3 + pymupdf。

```bash
make check-env
make build-book SLUG=matrix-book
```

> 前史六卷共 21 处公式引用在清洗口径下被摘除；目录版个别附录子项页码回退书签页定位；老浏览器 MathML 可能降级；`file://` 下 Chromium 拦截本地 PDF 时降级 CDN 兜底。详见 [docs/HANDOFF.md](docs/HANDOFF.md)。

## 许可

正文与代码均以 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 发布：非商业使用，署名作者。全文许可条款见 `LICENSE`。
