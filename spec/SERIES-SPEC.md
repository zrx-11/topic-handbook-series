# 六部丛书 · 工程规范（唯一真源）

本文件是 6 部书的共同约束。每部在自己的子任务里只读本文件中「共同规则」+「本部 brief」，独立建目录、独立编译、独立交付，**不得改动 `os-book/` 母版，也不得读写他部目录**。

## 一、母版与目录

母版：`/home/user/Doubao/chats/38456942179595266/os-book/`（只读，禁止修改）。
建工：`cd /home/user/Doubao/chats/38456942179595266 && cp -r os-book <slug> && cd <slug> && rm -f part1/ch*.tex part2/ch*.tex`（附录也清空重写：`rm -f part1/appendix.tex part2/appendix.tex`，再新建）。

母版已含 `\N\Z\Q\C`、`\argmin`、`\argmax` 宏与 `\setcounter{page}{1}` 修正，**不要删**。

## 二、禁改的版式常量

A4；top 2.55 / bottom 2.6 / left·right 2.35 cm；`\linespread{1.33}`；`\parindent 2em`；`\parskip 0.3em`；`\tabcolsep 6pt`；`\arraystretch 1.28`。
颜色 ink=1B3A57、rust=8C4B2F、mist=EDF1F5、graytx=5A6169、rule=C9D1D9、tabrule=9BA7B0、covpanel=E6ECF2。
字体 TeX Gyre Termes / Noto Serif CJK SC + TeX Gyre Heros / Noto Sans CJK SC。
`preamble.tex` **只改四处**：`\fancyhead[R]`（页眉书名简称）、`pdftitle`、`pdfsubject`、`pdfkeywords`。其余（章节样式、目录、盒子、表格、listings、hyperref 参数、部页样式、附录样式、`\chapstyle`、`\appstyle`）一行不改。

封面必须 A 式纯白：标签行、主标题（40pt）、副题、书名线、内容提要、时间轴、页脚；**禁止满幅色块**（`tikz remember picture/overlay` 会被裁，别试；满幅底色只能用 `eso-pic` 的 `\AddToShipoutPictureBG*`）。时间轴用 `tikzpicture[x=1cm,y=1cm]` 六个节点，同上体例。

## 三、main.tex 改造清单

1. 封面：标签（英文主题 + 合订本）、主标题两行、`\rule` 书名线、副题（年份区间 + 一句话）、合订两部说明、内容提要（约 200 字，写清两部各讲什么 + 「全书 21 章 + 11 个附录」）、六点时间轴、页脚（年月 · 合订本第一版 · 两部 21 章 11 附录）。
2. 目录：保持母版的 `\frontmatter` + 压缩行距设置。
3. 合订说明：改写为本书两部的分工与三个约定（章号各自独立 / 记号统一 / 数字给口径），两种读法。
4. 第一部 `\part[...]`：标题「读××之前」，副行「主题词 · 9 章 + 4 附录」，题记一句；**部页后必须 `\clearpage` + `\setcounter{page}{1}`**，否则第一章从 2 起。
5. 第二部前重置块照母版：`\clearpage \setcounter{chapter}{0} \renewcommand{\thechapter}{\arabic{chapter}} \renewcommand{\theHchapter}{II\arabic{chapter}} \makeatletter\renewcommand{\@chapapp}{Chapter}\makeatother \def\CTEXthechapter{第\chinese{chapter}章} \chapstyle`，然后 `\part`，再 `\clearpage`，再 `\input`。
6. `\input` 装配：part1/ch01–ch09、part1/appendix、part2/ch01–ch12、part2/appendix。

## 四、附录装配（两处，母版已验证，照抄改文案）

- 第一部附录：`\appendix` + `\def\CTEXthechapter{附录\ \thechapter}` + `\appstyle`。目录里的「附录 X」只由 `\CTEXthechapter` 决定，改 `\@chapapp` 无效。
- 第二部附录：`\appendix` + `\setcounter{chapter}{4}` + `\renewcommand{\thechapter}{\Alph{chapter}}` + `\renewcommand{\theHchapter}{IIA\Alph{chapter}}` + `\setcounter{section}{0}` + `\makeatletter\renewcommand{\@chapapp}{\appendixname}\makeatother` + `\def\CTEXthechapter{附录\ \thechapter}` + `\appstyle`，字母才从 E 起。

## 五、结构规格（验收标准）

- 21 章 + 11 附录；目标 **86–96 页**（低于 86 必须补，高于 96 必须删），**≥200 条三级书签**。
- 第一部 9 章，页码从 1 起，每章：引言（不编号的起首段，交代本章问题与代价）→ 3–6 节（`\section`，编号 1.1 式）→ `keypoint` 盒子至少一个 → `\section{算例：…}`（带具体数字）→ `\section{深入：…}` → `\section{三个常见误解}`（三条，每条先立靶再拆）→ `\section{五道小练习}`（`enumerate` 五条，每条带「提示：」）→ `\section{在主手册里的落点}` + 三列表。
- 第二部 12 章，页码接第一部连续，每章：引言 → 3–6 节 → `keypoint` → `\section{算例：…}` → `\section{深入：…}` → `\section{史料注：三处细节}`（三条，给年份/人名/原始表述）→ `\section{格局判断}`（当时为何这样选，不做趋势预言）→ `\section{在主手册里的落点}` + 三列表。
- 落点表：`\begin{tabular}{@{}p{4.43cm}p{4.43cm}p{6.55cm}@{}}`，三列「本部节号+标题 / 另一部节号+标题 / 需要什么」，**节号必须是真实存在的节号**（`8.2` 之类，不能写 `8.0`、不能写不存在的节）。总宽 15.41cm ≤ 16.0cm，稳。
- 每章正文量约 100–115 行 tex（母版 21 章 86 页可作标尺）；补页只允许加算例、扩 J/K，禁止注水段落。

## 六、附录规格

- **A** 第二部反查表：`longtable`，17–26 行，`p{2.5}p{6.25}p{6.35}`，按第二部节号排。
- **B** 公式/定义/复杂度速查：18 行两列 `p{4.1}p{11.2}`。
- **C** 25 题：概念 10 / 计算 10 / 推导 5，分三节，题后给答案要点。
- **D** 第一部术语 20 条，中英对照，两列或三列。
- **E** 年表 26 行，`p{1.6}p{8.9}p{4.85}`，年 / 事件 / 意义。
- **F** 延伸阅读 6–7 组，每组标「必读」或「选读/动手」。
- **G** 从零实现 5–7 个可跑脚本（`lstlisting[style=py]`，Python 或 Bash，必须逻辑自洽、能真跑）。
- **H** 第二部术语 17 条。
- **I** 5 题，带提示与要点。
- **J** 推导补遗 15 处；**K** 12 处。每条五段小标题：**要证什么 / 怎么证 / 数值核对 / 用在正文哪节 / 常见错解**。
- 附录里凡引用正文节号，必须是真实节号。

## 七、编译与核验（每部必做）

```bash
cd /home/user/Doubao/chats/38456942179595266/<slug>
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
python3 ../tools/check_book.py .
```
单遍 50–70 s，至少两遍（目录/书签需要第二遍；异常时 3–5 遍）。要求：error=0、overfull=0、pages 86–96、bookmarks ≥200、`check_book.py` 全部 OK。长公式拆 `align`，不缩字号；标题含数学符号用 `\texorpdfstring`。

## 八、交付文件

1. 根目录 `<书名>.pdf`（`cp main.pdf "<书名>.pdf"`）。
2. 根目录 `README-<主题>.md`，必含：规格表（页数/书签/章数/附录/编译/告警）、分部页码、两张章-页结构表（第一部 9 章 + 附录 A–D、第二部 12 章 + 附录 E–K）、编号约定、写作口径、版式注记、编译命令、目录树、已知取舍（3–6 条）。**所有数字必须与成品一致。**
3. 根目录 `<slug>-src.zip`：`cd <slug> && zip -r ../<slug>-src.zip . -x "*.aux" "*.log" "*.out" "*.toc" "*.pdf"`。
4. 不要自行上传；把 3 个绝对路径回传，由组织者统一上传。

## 九、写作口径

客观、带批判。每个「更快/更好/更安全」都写清模型、规模、区间；失败与代价必写。时间线章节只做「格局判断」，不做趋势预言。闭源或未披露标「据公开披露」。中文，本科高年级可读。正文里不要出现「作为 AI」「本模型」之类自指。

## 十、六部 brief

### 1. lang-book 《编程语言：一部抽象演化史》
- 文件名：`编程语言-一部抽象演化史.pdf` / `README-编程语言.md` / `lang-book-src.zip`
- 第一部《读编程语言之前》9 章：语法与语义、类型系统、作用域与绑定、求值与归约、内存模型、并发模型、编译与解释这条链、错误处理、可组合性。
- 第二部《编程语言的演化》12 章，锚点：1945 机器码与符号汇编 → 1957 Fortran → 1958 Lisp → 1960s ALGOL/结构化 → 1972 C → 1980s 面向对象/C++ → 1990s 函数式与脚本/Python/Java → 2000s 泛型与类型系统 → 2010s Rust/所有权 → 2020s 类型驱动与 WASM → 2026 截点（可拆成 12 章，自行补齐中间两章，例如 1960s 之后补「1970s 过程式与 Pascal/Modula」、2000s 补「语言工程：包管理与编译器基础设施」）。
- 封面时间轴：1957 Fortran / 1958 Lisp / 1972 C / 1985 C++ / 1991 Python / 2010 Rust。
- 核心叙事「抽象换控制」：每加一层抽象，多一分安全、少一分可控；代价写清（GC 停顿、零成本抽象的边界、借用检查学习成本、动态类型的运行时成本）。
- 页眉简称：编程语言。

### 2. llm-book 《大语言模型：一部规模演化史》
- 文件名：`大语言模型-一部规模演化史.pdf` / `README-大语言模型.md` / `llm-book-src.zip`
- 第一部《读大模型之前》9 章：tokenization、embedding、注意力、预训练目标、解码、缩放定律、对齐与评测、幻觉、推理成本。
- 第二部《大模型的演化》12 章，锚点：1948 n-gram → 2003 NNLM → 2013 word2vec/seq2seq → 2017 Transformer → 2018 GPT/BERT → 2020 scaling → 2022 RLHF → 2023 开源与 MoE → 2024 长上下文与推理模型 → 2026（自行补 2 章，如 1990s 统计机器翻译与 IBM 模型、2021 稀疏专家/检索增强）。
- 封面时间轴：1948 / 2013 / 2017 / 2020 / 2022 / 2024。
- 核心叙事「规模与对齐」：能力来自规模，可用性来自对齐，代价是算力、数据与评测失真。
- **必须在合订说明或第二部开头写明与已交付《从注意力到Transformer：一部架构演化史》的分工：那本讲架构内部（注意力/位置编码/FFN 的演化），本书讲规模、数据、对齐与成本；不复述架构细节。不得改动已交付工程。**
- 页眉简称：大语言模型。

### 3. cpu-book 《处理器：一部算力演化史》
- 文件名：`处理器-一部算力演化史.pdf` / `README-处理器.md` / `cpu-book-src.zip`
- 第一部《读处理器之前》9 章：流水线、乱序、缓存一致性、SIMD、多核互连、功耗墙、内存墙 + 自补 2 章（指令集与寻址、分支预测/推测执行）。
- 第二部《算力的演化》12 章，锚点：1945 ENIAC → 1965 摩尔 → 1971 微处理器 → 1978 x86 → 1985 RISC → 1990s 超标量 → 1999 GPU → 2006 CUDA → 2012 加速器 → 2017 TPU → 2020 Apple Silicon → 2026 chiplet/HBM。
- 封面时间轴：1945 / 1971 / 1985 / 1999 / 2006 / 2020。
- 核心叙事「三道墙（频率、功耗、内存）与每次绕行」：每次绕行都是换维度，不是加速。
- 页眉简称：处理器。

### 4. quantum-book 《量子计算：一部实现演化史》
- 文件名：`量子计算-一部实现演化史.pdf` / `README-量子计算.md` / `quantum-book-src.zip`
- 第一部《读量子计算之前》9 章：态矢、算符与测量、纠缠、门与线路、退相干、纠错雏形、复杂度 + 自补 2 章（多比特张量与密度矩阵、实现平台与保真度）。
- 第二部《量子计算的演化》12 章，锚点：1935 EPR → 1980 Feynman → 1985 Deutsch → 1994 Shor → 1996 Grover → 2000s 离子阱/超导/光量子 → 2011 D-Wave 争议 → 2019 优越性 → 2023 纠错 → 2026（补 2 章）。
- 封面时间轴：1935 / 1985 / 1994 / 1996 / 2019 / 2023。
- 核心叙事「不是更快，是换模型；只有少数问题可证加速」：写清 BQP 边界与纠错开销。
- 页眉简称：量子计算。

### 5. matrix-book 《矩阵：一部结构演化史》
- 文件名：`矩阵-一部结构演化史.pdf` / `README-矩阵.md` / `matrix-book-src.zip`
- 第一部《读矩阵之前》9 章：向量空间与线性映射、秩与四子空间、特征值、SVD、条件数、稀疏、分解与求解 + 自补 2 章（范数与内积、浮点与数值稳定）。
- 第二部《矩阵的演化》12 章，锚点：古代解方程 → 1545 Cardano → 1750 Euler/行列式 → 1822 Gauss → 1858 Cayley → 1873–1889 特征值/SVD 前身 → 20 世纪算子 → 1950s Golub 数值分析 → 1970s BLAS → 1990s LAPACK/稀疏 → 2000s 张量/低秩 → 2017 Tensor Core → 2026（13 锚点合并为 12 章）。
- 封面时间轴：1822 / 1858 / 1873 / 1976 / 1992 / 2017。
- 核心叙事「矩阵是变换的坐标表示，最后变成硬件」：同一对象的四次重写（方程组→变换→算子→硬件指令）。
- 页眉简称：矩阵。

### 6. prob-book 《概率：一部不确定性演化史》
- 文件名：`概率-一部不确定性演化史.pdf` / `README-概率.md` / `prob-book-src.zip`
- 第一部《读概率之前》9 章：样本空间、条件与独立、随机变量、期望方差、大数律与 CLT、贝叶斯、马尔可夫链、集中不等式、蒙特卡洛。
- 第二部《概率的演化》12 章，锚点：1654 Pascal–Fermat → 1713 Bernoulli → 1763 Bayes → 1812 Laplace → 1830s 最小二乘 → 1906 Markov → 1933 Kolmogorov → 1950s 鞅/随机过程 → 1980s MCMC → 2000s 机器学习 → 2026（补 1 章，如 1930s 频率学派与 Fisher）。
- 封面时间轴：1654 / 1713 / 1763 / 1933 / 1987 / 2014。
- 核心叙事「三次重写：赌桌频率 → 测度公理 → 计算采样」。
- 页眉简称：概率。
