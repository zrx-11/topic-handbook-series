# 交接（HANDOFF）

## 1. 当前状态（2026-12-03，v1.1.0）

- 44 册源码在 `src/<slug>/`，tar.gz 已删；`make check` 仓库内自检通过，逐册台账见 `docs/STATUS.md`。
- 矩阵卷源码漂移已闭环（ADR-009）：ω 一节与附录 K 回填，单册对齐 75 页 / 186 书签 / 11 附录。
- 11 册返修册正文、语料、源码与仓库 PDF 已同步；第 44 册《密码学》入册。
- 已实测：单册编译、两册合并工程、Release 三类资产打包预演；全量 `build-all` 尚未跑。

## 2. 下一步

1. 抽时间全量 `make build-all`，把实测耗时回填 PIPELINE.md 第 3.3 节（当前为单册实测 + 外推）。
2. 其余未返修册按五项指标口径逐条过审计（见 PROGRESS.json T1）。
3. 逐册把 preamble 内联宏迁到 `\input{../_shared/macros.tex}`（ADR-007）。

## 3. 未决项

| 项 | 说明 | 阻塞 |
| --- | --- | --- |
| 未返修册五项审计 | 31 册尚未逐条过 M1–M5；当前 PASS 仅代表仓库内结构/清单自检 | 语料复核 |
| 合并四级大纲 | 册/部 TOC 同级；严格册→部→章→节需调 titlesec/tocdepth | 版式人工调整 |
| 附录字母跨册衔接 | 合并工程第二册附录字母从头起，未连续编号 | 合并脚本增强 |
| HTML MathML 语料 | reader 脚本当前出纯文本兜底；MathML 转换需 pandoc 阶段 | 待接 pandoc 转换 |
| 前史板块机检 | 前史六卷只核「算例」，其余板块人工复核 | 语料异构 |

## 4. 坑清单（踩过/易踩）

1. **xelatex 挂起**：`-interaction=nonstopmode` 仍可能等输入；脚本用 `-halt-on-error`，失败读 `build/<slug>/main.log` 尾部 20 行定位。
2. **`\CTEXthechapter`**：目录里「附录 X」只由 `\CTEXthechapter` 决定，改 `\@chapapp` 无效；部二附录字母从 E 起靠 `\setcounter{chapter}{4}` + `\Alph`。
3. **两次附录重置**：部一、部二各有一套 `\appendix` + `\appstyle`；漏第二部重置，字母会接着部一排。
4. **`p{}` 宽度**：落点表总宽 15.41cm ≤ 16.0cm；改列宽先算三列 `p{}` 之和。
5. **MathML 退化**：老内核浏览器不渲染 MathML，复杂公式可能乱码；HTML 内嵌不依赖 CDN/KaTeX。
6. **`file://` 拦截**：Chromium 本地打开 `index.html` 会拦 `./pdf/`，PDF 按钮降级 CDN；Pages 在线不受影响。
7. **数据表误判节号**：校验只认单元格开头、后跟中文标题的 `章.节`；纯数字/带 k/M/% 单位的是参数表，不是引用。
8. **hash 自指**：`book.json`/`cover.json` 是生成元数据，不计入 `src_hash`，否则每次刷台账都漂移。

## 5. 复现入口

```bash
git clone <repo> && cd topic-handbook-series
make setup
make check
```
