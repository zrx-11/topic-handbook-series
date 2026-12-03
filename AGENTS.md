# AGENTS.md — AI 接手协议

给后续 AI 协作者：动手前先按顺序读完本文件列出的材料，再遵守下面的约束、流程与交接格式。

## ① 阅读顺序

1. `README.md` — 是什么、怎么跑、目录导航；
2. `docs/SPEC.md` — 结构规格、清洗规则、五项指标、口径禁令；
3. `docs/PIPELINE.md` — 每步输入/输出/命令/工具依赖；
4. `docs/GENERATE.md` — 生成层入口：从零起一册的骨架命令、八阶段 `prompts/` 与验收口径；
5. `docs/HANDOFF.md` — 当前状态、未决项、坑清单；
6. `PROGRESS.json` — 机器可读的阶段、里程碑、待办、阻塞。

## ② 不许动的约束

- 不改 `src/` 既有正文（段落、公式、章节标题文字），除非任务明确要求；tex 只允许改路径/目录/装配。
- 不合并总 PDF；仓库不出现全系列合集 PDF。
- 2020s 及以后只写已观测事实，不做趋势预言；闭源/未披露标「据公开披露」。
- 未评审结论必须显式标注「未评审」，不得写成定论（例：ω=9/4）。
- 不回写已发布成品目录 `pdf/`、`catalog/`、根目录 `index.html`；构建产物只落 `build/`。
- 不推送 Pages、不改 Release、不碰 `正文版/`、不写星云库正文（只读生成索引）。

## ③ 怎么加一册新书

入口先读 `docs/GENERATE.md`；八阶段分步模板在 `prompts/01-outline.md` … `prompts/08-accept.md`，陌生模型只读本文件 + 对应 prompt 即可开工。

1. 起骨架：`make newbook SLUG=<slug> TITLE=<册名> SUB=<副题> CATEGORY=<六类>`（默认落 `src/<slug>/`；等价 `python3 tools/newbook/newbook.py ...`）。填 `cover/cover.tex` 封面、`main.tex` 部页题记与 `\input` 清单。
2. 改元数据：
   - `tools/repo/slug-map.json` 加一条（order/name/slug/file/group）；
   - `tools/catalog/catalog_paged.json` 快照补该册部/章/节目录；
   - 重跑 `make data` 合成 `data/books.json` 与单册 `book.json`。
3. 写正文：按 `prompts/02–04` 写部一 9 章、部二 12 章 + 双附录，结构块按 SPEC 第 3 节。
4. 跑命令：

```bash
make newbook-check SLUG=<slug>   # 单册生成层验收（五项口径复用 make check）
make data
make build-book SLUG=<slug>
make consistency SLUGS=<slug>
make check
```

5. 验收看哪几个数：`build/report.json` 该册五项全过阈值；重编译页数/书签/CJK 在容差内；`make check` 退出码 0。

## ④ 怎么判断做完

- 五项指标全部过阈值（见 SPEC 第 5 节）；
- `make check` 退出码 0，`docs/STATUS.md` 已刷新；
- 涉及 PDF 的改动：`make consistency` 对应册达标；
- 涉及 Pages：`make deploy-dry` 通过；线上 Pages 构建成功、链接 200。

## ⑤ 常见坑

1. **xelatex 挂起**：用 `-interaction=nonstopmode -halt-on-error`；失败读 `build/<slug>/main.log` 尾部定位。
2. **`\CTEXthechapter`**：目录「附录 X」只由它决定，改 `\@chapapp` 无效。
3. **两次 appendix 重置**：部一、部二各一套 `\appendix`+`\appstyle`；部二字母从 E 起靠 `\setcounter{chapter}{4}`+`\Alph`。
4. **`p{}` 宽度**：落点表三列总宽 15.41cm ≤ 16.0cm，改列宽先算和。
5. **MathML 退化**：老内核浏览器可能不渲染内嵌 MathML；HTML 不依赖 CDN/KaTeX。
6. 其余见 `docs/HANDOFF.md` 第 4 节坑清单。

## ⑥ 交接格式

改完必须：

1. 更新 `PROGRESS.json`：阶段、里程碑、待办、阻塞状态；
2. 重跑 `make check` 刷新 `docs/STATUS.md`；
3. 在 `docs/DECISIONS.md` 按 ADR 格式记一条取舍（背景/决定/代价）；
4. 提交信息按前缀 `feat:` `fix:` `docs:` `build:` `chore:` `data:`，一提交只做一件事，PDF 与代码不混提。
