# 交接（HANDOFF）

## 1. 当前状态（2026-12-04，v1.2.0）

- 全系列 **146 册**源码、PDF、阅读器与目录版均已上线（`catalog/catalog-146.pdf`，155 页）。
- 100–140 共 41 册全部完成；58–99 共 42 册、51–57 七册返修均已入册，逐册台账见 `docs/STATUS.md`。
- `make check` 146 册 PASS：结构块 100%、章节齐备 100%、节号有效 99.8%、元话语干净 100%、清单一致 100%。
- 知识链：146 册、deps 99、互引 408 对（双向 100%）、前置环 0、孤立 0、桥接卡 207 张；`make graph` 146 节点。
- `make audit` 覆盖 146 册；`tools/site/check_site.py` 报 146 册、payload 4505 章、重复锚 0。
- 单册编译实测约 35–40 秒（两遍 xelatex）；全量 `build-all` 仍未整批跑过。

## 2. 下一步

1. 若要把「2000–2600 字/章」卡死，需对 100–140 中约 300 余章做压缩回改；当前 verify 不设上限，属可选精修。
2. `newbook_check` 的 H=21 硬编码与 chapter_completeness 分母 23 仍属已知口径偏差，未改 tools。
3. 术语首现治理：100–140 共 41 册已从均值 14.6% 压到 2.8%，28 册达标；余 13 册（100/101/102/109/114/116/117/118/119/121/125/133/136）在 5.4%–10.4%，继续补定义。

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
