# 主题手册系列（147 册）

147 册主题手册的正文版（已删去元话语与过程性说明），源工程基于统一 LaTeX 母版，按学科递进分为九卷。仓库内附一个单文件 HTML 阅读器：在 Pages 首页或本地浏览器打开 `index.html` 即可按册翻阅、全文检索，点 PDF 按钮打开对应分册。

本仓库同时是**可复现工程**：克隆后按下面的命令能把校验、构建、台账重建跑一遍并接着做。工程约定见 [AGENTS.md](AGENTS.md)。

## 5 分钟跑起来

```bash
git clone <repo-url> && cd topic-handbook-series
make setup        # 装 Python 依赖（pymupdf/ebooklib）+ 检查系统工具
make check        # 结构与清单自检，纯源码/数据，不需要 TeX/pandoc
```

- `make check` 退出码 0 即仓库内自检通过；报告在 `build/report.json`，逐册台账在 `docs/STATUS.md`。
- 需要编译 PDF 时再装 TeX Live + CJK 字体（`make check-env` 会明确报缺什么和安装命令）。

常用目标：

| 命令 | 作用 |
| --- | --- |
| `make data` | 由快照重建 `data/` 台账与单册 `book.json` |
| `make build-book SLUG=matrix-book` | 单册重编到 `build/<slug>/`，不覆盖 `pdf/` |
| `make build-all` | 全量编译并记录耗时/机器规格 |
| `make consistency` | 抽 6 册重编译，比对 CJK 与一致性 |
| `make reader` / `make catalog` / `make vault` | 重建阅读器 / 目录数据 / 星云索引 |
| `make merge BOOKS=a,b,c OUT=merged` | 合并多册为可编译工程（不产入库 PDF） |
| `make deploy-dry` | Pages 部署前检查（不推送） |
| `make release` | Release 资产打包预演（dry-run） |

## 目录导航

### 147 册清单（按九卷学科递进）

> 页数、书签只在 `docs/STATUS.md` 作为事实记录，不作为验收依据；下表按卷分组，只给分册 PDF 入口。

#### 前史六卷（6 册）

> 从数学、算法到 Transformer 的六卷前史，交代全系列的共同语言。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 00-1 | 数学 | [PDF](./pdf/pre-math.pdf) |
| 00-2 | 算法 | [PDF](./pdf/pre-algo.pdf) |
| 00-3 | 操作系统 | [PDF](./pdf/pre-os.pdf) |
| 00-4 | 人工智能 | [PDF](./pdf/pre-ai.pdf) |
| 00-5 | 卷积神经网络 | [PDF](./pdf/pre-cnn.pdf) |
| 00-6 | 从注意力到 Transformer | [PDF](./pdf/pre-combined.pdf) |

#### 数学与形式（33 册）

> 集合、数论、代数、分析、几何、拓扑、逻辑与范畴，构成后面各卷的形式底座。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 58 | 无穷 | [PDF](./pdf/infinity-book.pdf) |
| 59 | 集合 | [PDF](./pdf/set-book.pdf) |
| 45 | 数论 | [PDF](./pdf/number-book.pdf) |
| 47 | 代数 | [PDF](./pdf/algebra-book.pdf) |
| 48 | 组合与图论 | [PDF](./pdf/combgraph-book.pdf) |
| 14 | 矩阵 | [PDF](./pdf/matrix-book.pdf) |
| 15 | 概率 | [PDF](./pdf/prob-book.pdf) |
| 39 | 统计 | [PDF](./pdf/stat-book.pdf) |
| 16 | 线性与非线性 | [PDF](./pdf/nonlinear-book.pdf) |
| 17 | 测度 | [PDF](./pdf/measure-book.pdf) |
| 34 | 微积分 | [PDF](./pdf/calc-book.pdf) |
| 141 | 导数 | [PDF](./pdf/derivative-book.pdf) |
| 36 | 几何 | [PDF](./pdf/geo-book.pdf) |
| 37 | 拓扑 | [PDF](./pdf/topo-book.pdf) |
| 75 | 微分几何 | [PDF](./pdf/diffgeo-book.pdf) |
| 100 | 复分析 | [PDF](./pdf/complexanalysis-book.pdf) |
| 101 | 实分析 | [PDF](./pdf/realanalysis-book.pdf) |
| 61 | 泛函 | [PDF](./pdf/functional-book.pdf) |
| 62 | 算子 | [PDF](./pdf/operator-book.pdf) |
| 40 | 方程 | [PDF](./pdf/eqn-book.pdf) |
| 78 | 动力系统 | [PDF](./pdf/dynsys-book.pdf) |
| 76 | 随机过程 | [PDF](./pdf/stoch-book.pdf) |
| 77 | 表示论 | [PDF](./pdf/represent-book.pdf) |
| 103 | 范畴论 | [PDF](./pdf/categorytheory-book.pdf) |
| 104 | 类型论 | [PDF](./pdf/typetheory-book.pdf) |
| 105 | 证明论 | [PDF](./pdf/prooftheory-book.pdf) |
| 102 | 代数几何 | [PDF](./pdf/algebraicgeometry-book.pdf) |
| 106 | 代数拓扑 | [PDF](./pdf/algtop-book.pdf) |
| 107 | 调和分析 | [PDF](./pdf/harmonicanalysis-book.pdf) |
| 41 | 复杂性 | [PDF](./pdf/complex-book.pdf) |
| 53 | 博弈论 | [PDF](./pdf/game-book.pdf) |
| 140 | 数学建模 | [PDF](./pdf/mathmodel-book.pdf) |
| 35 | 计算科学 | [PDF](./pdf/csci-book.pdf) |

#### 语言、逻辑与符号（8 册）

> 编程语言、符号、逻辑、索引、语义学、语言学与目录学，讨论意义如何被编码与检索。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 01 | 编程语言 | [PDF](./pdf/lang-book.pdf) |
| 02 | 符号 | [PDF](./pdf/sign-book.pdf) |
| 03 | 逻辑 | [PDF](./pdf/logic-book.pdf) |
| 04 | 索引 | [PDF](./pdf/index-book.pdf) |
| 05 | 模型 | [PDF](./pdf/model-book.pdf) |
| 52 | 语义学 | [PDF](./pdf/semantics-book.pdf) |
| 91 | 语言学 | [PDF](./pdf/linguistics-book.pdf) |
| 92 | 目录学 | [PDF](./pdf/bibliography-book.pdf) |

#### 自然科学（35 册）

> 从科学总论进入物理、化学、生物、医学与心理学，按物质层次由简到繁。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 18 | 科学 | [PDF](./pdf/science-book.pdf) |
| 19 | 方法论 | [PDF](./pdf/method-book.pdf) |
| 20 | 理·工·文 | [PDF](./pdf/tri-book.pdf) |
| 21 | 工具性 | [PDF](./pdf/tool-book.pdf) |
| 57 | 物理学 | [PDF](./pdf/phys-book.pdf) |
| 93 | 力学 | [PDF](./pdf/mechanics-book.pdf) |
| 94 | 热力学与统计物理 | [PDF](./pdf/thermo-book.pdf) |
| 95 | 电动力学 | [PDF](./pdf/electro-book.pdf) |
| 96 | 光学 | [PDF](./pdf/optics-book.pdf) |
| 108 | 量子力学 | [PDF](./pdf/quantummech-book.pdf) |
| 109 | 相对论 | [PDF](./pdf/relativity-book.pdf) |
| 110 | 流体力学 | [PDF](./pdf/fluidmech-book.pdf) |
| 111 | 凝聚态物理 | [PDF](./pdf/condensedmatter-book.pdf) |
| 112 | 天体物理 | [PDF](./pdf/astrophysics-book.pdf) |
| 56 | 化学 | [PDF](./pdf/chem-book.pdf) |
| 86 | 分析化学 | [PDF](./pdf/analchem-book.pdf) |
| 97 | 有机化学 | [PDF](./pdf/orgchem-book.pdf) |
| 98 | 物理化学 | [PDF](./pdf/physchem-book.pdf) |
| 113 | 高分子化学 | [PDF](./pdf/polymerchem-book.pdf) |
| 114 | 电化学 | [PDF](./pdf/electrochem-book.pdf) |
| 115 | 化学工程 | [PDF](./pdf/chemeng-book.pdf) |
| 116 | 冶金学 | [PDF](./pdf/metallurgy-book.pdf) |
| 55 | 生物学 | [PDF](./pdf/bio-book.pdf) |
| 87 | 遗传学 | [PDF](./pdf/genetics-book.pdf) |
| 88 | 微生物学 | [PDF](./pdf/microbio-book.pdf) |
| 99 | 细胞生物学 | [PDF](./pdf/cellbio-book.pdf) |
| 117 | 分子生物学 | [PDF](./pdf/molbio-book.pdf) |
| 89 | 生态学 | [PDF](./pdf/ecology-book.pdf) |
| 54 | 神经科学 | [PDF](./pdf/neuro-book.pdf) |
| 118 | 生理学 | [PDF](./pdf/physiology-book.pdf) |
| 119 | 解剖学 | [PDF](./pdf/anatomy-book.pdf) |
| 120 | 病理学 | [PDF](./pdf/pathology-book.pdf) |
| 121 | 公共卫生 | [PDF](./pdf/publichealth-book.pdf) |
| 73 | 流行病学 | [PDF](./pdf/epi-book.pdf) |
| 90 | 心理学 | [PDF](./pdf/psych-book.pdf) |

#### 工程与建造（9 册）

> 半导体、通信、集成电路、电力、建筑、城市与交通，把原理落到可建造的系统。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 83 | 半导体器件 | [PDF](./pdf/semidevice-book.pdf) |
| 122 | 通信原理 | [PDF](./pdf/commtheory-book.pdf) |
| 123 | 集成电路设计 | [PDF](./pdf/icdesign-book.pdf) |
| 124 | 电力系统 | [PDF](./pdf/powersystem-book.pdf) |
| 125 | 建筑学 | [PDF](./pdf/archi-book.pdf) |
| 126 | 城市规划 | [PDF](./pdf/urbanplan-book.pdf) |
| 127 | 交通工程 | [PDF](./pdf/trafficeng-book.pdf) |
| 84 | 控制论 | [PDF](./pdf/cybernetics-book.pdf) |
| 85 | 机器人学 | [PDF](./pdf/robotics-book.pdf) |

#### 计算与机器（32 册）

> 处理器、系统、网络、数据库、软件工程、数据与高性能计算，构成数字机器的完整栈。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 06 | 处理器 | [PDF](./pdf/cpu-book.pdf) |
| 07 | 计算机 | [PDF](./pdf/computer-book.pdf) |
| 08 | 架构 | [PDF](./pdf/arch-book.pdf) |
| 09 | 信息 | [PDF](./pdf/info-book.pdf) |
| 10 | 反向代理 | [PDF](./pdf/proxy-book.pdf) |
| 11 | 边界 | [PDF](./pdf/boundary-book.pdf) |
| 12 | 系统 | [PDF](./pdf/sys-book.pdf) |
| 13 | 卷积 | [PDF](./pdf/conv-book.pdf) |
| 42 | 数值分析 | [PDF](./pdf/numerics-book.pdf) |
| 43 | 编译原理 | [PDF](./pdf/compiler-book.pdf) |
| 44 | 分布式系统 | [PDF](./pdf/dist-book.pdf) |
| 46 | 最优化 | [PDF](./pdf/optimization-book.pdf) |
| 49 | 形式化验证 | [PDF](./pdf/formal-book.pdf) |
| 50 | 数据 | [PDF](./pdf/data-book.pdf) |
| 51 | 检索与图谱 | [PDF](./pdf/ir-kg-book.pdf) |
| 60 | 可计算性 | [PDF](./pdf/computability-book.pdf) |
| 63 | 编码理论 | [PDF](./pdf/coding-book.pdf) |
| 64 | 并发与并行 | [PDF](./pdf/concurrency-book.pdf) |
| 65 | 存储 | [PDF](./pdf/storage-book.pdf) |
| 66 | 计算机视觉 | [PDF](./pdf/vision-book.pdf) |
| 67 | 图形学 | [PDF](./pdf/graphics-book.pdf) |
| 68 | 信号 | [PDF](./pdf/signal-book.pdf) |
| 69 | 虚拟化 | [PDF](./pdf/virtualization-book.pdf) |
| 79 | 网络协议 | [PDF](./pdf/netproto-book.pdf) |
| 80 | 数据库系统 | [PDF](./pdf/dbsys-book.pdf) |
| 81 | 软件工程 | [PDF](./pdf/se-book.pdf) |
| 82 | 程序分析 | [PDF](./pdf/proganalysis-book.pdf) |
| 128 | 网络安全 | [PDF](./pdf/netsec-book.pdf) |
| 129 | 数据挖掘 | [PDF](./pdf/datamining-book.pdf) |
| 130 | 推荐系统 | [PDF](./pdf/recsys-book.pdf) |
| 131 | 高性能计算 | [PDF](./pdf/hpc-book.pdf) |
| 22 | 量子计算 | [PDF](./pdf/quantum-book.pdf) |

#### 智能与技术社会（9 册）

> 机器学习、强化学习、大模型、智能体与开源文化，讨论智能如何被工程化。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 70 | 机器学习理论 | [PDF](./pdf/mltheory-book.pdf) |
| 71 | 强化学习 | [PDF](./pdf/rl-book.pdf) |
| 28 | 大语言模型 | [PDF](./pdf/llm-book.pdf) |
| 29 | 智能体 | [PDF](./pdf/agent-book.pdf) |
| 30 | Vibe Coding | [PDF](./pdf/vibe-book.pdf) |
| 31 | 开源 | [PDF](./pdf/oss-book.pdf) |
| 38 | 密码学 | [PDF](./pdf/crypto-book.pdf) |
| 32 | 历史 | [PDF](./pdf/hist-book.pdf) |
| 33 | 主义 | [PDF](./pdf/ism-book.pdf) |

#### 社会与人文（10 册）

> 经济、音乐、社会、人类、法律、伦理、修辞、传播、教育与金融，回到人与制度。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 72 | 经济学 | [PDF](./pdf/econ-book.pdf) |
| 74 | 音乐理论 | [PDF](./pdf/music-book.pdf) |
| 132 | 社会学 | [PDF](./pdf/sociology-book.pdf) |
| 133 | 人类学 | [PDF](./pdf/anthropology-book.pdf) |
| 134 | 法学 | [PDF](./pdf/law-book.pdf) |
| 135 | 伦理学 | [PDF](./pdf/ethics-book.pdf) |
| 136 | 修辞学 | [PDF](./pdf/rhetoric-book.pdf) |
| 137 | 传播学 | [PDF](./pdf/communication-book.pdf) |
| 138 | 教育学 | [PDF](./pdf/education-book.pdf) |
| 139 | 金融学 | [PDF](./pdf/finance-book.pdf) |

#### 哲学与存在（5 册）

> 本体论、形而上学、存在、思维与幻觉，收束全系列对“何为实在”的追问。

| 编号 | 册名 | PDF |
| --- | --- | --- |
| 23 | 本体论 | [PDF](./pdf/ontology-book.pdf) |
| 24 | 形而上学 | [PDF](./pdf/meta-book.pdf) |
| 25 | 存在 | [PDF](./pdf/being-book.pdf) |
| 26 | 思维 | [PDF](./pdf/think-book.pdf) |
| 27 | 幻觉 | [PDF](./pdf/halluc-book.pdf) |

### 文档

- [docs/SPEC.md](docs/SPEC.md)：结构规格、清洗规则、五项验收指标、口径禁令
- [docs/PIPELINE.md](docs/PIPELINE.md)：每步输入/输出/命令/耗时与机器规格
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)：目录职责、数据流、脚本分工
- [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)：需求台账（来源 + 状态）
- [docs/DECISIONS.md](docs/DECISIONS.md)：ADR 取舍记录
- [docs/HANDOFF.md](docs/HANDOFF.md)：当前状态 / 未决项 / 坑清单
- [docs/SERIES-MAP.md](docs/SERIES-MAP.md)：九卷结构、逐卷书目、前后衔接与推荐阅读路径
- [docs/STATUS.md](docs/STATUS.md)：147 册逐册台账（脚本生成；页数、书签仅作记录）
- [docs/CAPABILITY.md](docs/CAPABILITY.md)：三渠道与能力边界
- [docs/EDITING.md](docs/EDITING.md)：改版式 / 改结构 / 合并 / 换输出

## 三种获取方式

- **在线读** → Pages：https://zrx-11.github.io/topic-handbook-series/
- **下载** → Release 三类资产：分册 PDF、Markdown 星云包、可复现源码包（见 [docs/CAPABILITY.md](docs/CAPABILITY.md)）
- **要改 / 要合并** → 克隆仓库，按 [docs/EDITING.md](docs/EDITING.md) 操作

## 能力边界

1. 不提供合并总 PDF；
2. 不提供 EPUB / Word / Mobi 成品；
3. 不承诺页数、书签达标，验收只看五项质量指标；
4. 未评审结论不写成定论（如 ω=9/4 标未评审）。

## 五项验收指标

本系列**不以页数与书签数衡量**，也不以册数凑数衡量；唯一标准是知识链条完整、内容过关。验收口径为下列五项（条文与复算命令见 [docs/SPEC.md](docs/SPEC.md) 第 5 节，审计脚本可重算）：

1. **术语首现即定义**：附录术语在正文首现处有定义句；裸用率 ≤ 5%。
2. **章内链条七件齐**：每章引言 / 节 / keypoint / 算例 / 深入 / 常见误解 / 练习齐备；keypoint 主张在本章有支撑，悬空断言 0 条。
3. **前置引用不倒挂**：「见第 X 章」只指前文；指后文须带前瞻措辞，倒挂 0 处。
4. **跨册依赖成 DAG**：互引与星云链接建依赖图，前置子图无环；孤立 / 只出 / 只进册单列登记。
5. **断言有据**：每册抽样核对数字 / 年份 / 人名 / 结论；无据断言 0 条，作者判断标明为判断。

> 仓库内 `make check` 是源码 / 数据层面的结构与清单自检（结构块、章节齐备、节号有效、元话语干净、清单一致），作为构建期辅助；它不替代上述五项审计判定。

## 目录版

`catalog/catalog-147.pdf` 是全系列总编目录版（156 页，按九卷编排）：四级条目为 147 册 / 294 部 / 4536 章 / 24653 节，另附概念索引。它只承担目录与检索定位，不含分册正文。

## 本地编译

依赖：TeX Live（含 xelatex 与 Noto Serif/Sans CJK 字体）；Python 3 + pymupdf。

```bash
make check-env
make build-book SLUG=matrix-book
```

> 前史六卷共 21 处公式引用在清洗口径下被摘除；目录版个别附录子项页码回退书签页定位；老浏览器 MathML 可能降级；`file://` 下 Chromium 拦截本地 PDF 时降级 CDN 兜底。详见 [docs/HANDOFF.md](docs/HANDOFF.md)。

## 许可

正文与代码均以 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 发布：非商业使用，署名作者。全文许可条款见 `LICENSE`。
