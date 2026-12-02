# 阅读版语料规格（tex2html-out/<slug>/book.json）

本目录是「从 LaTeX 源重新排」的中间语料，HTML / EPUB / Markdown 三种产物都从这里出发，
**不要回头重转 LaTeX，也不要用 PDF 页面截图或 PDF 抽文本**。

## 语料位置

- 33 册：`tex2html-out/<slug>/book.json`
- 《总编》：`tex2html-out/series-master/book.json`（EPUB / Markdown 需要，阅读器不含）

## book.json 字段

```
{
  "slug": "halluc",            // 目录名
  "name": "幻觉",              // 册名（与交付 PDF / 互引数据一致）
  "category": "哲学与存在",
  "pdf": "幻觉-一部生成与误信演化史.pdf",
  "pages": 89,
  "parts": ["读幻觉之前", "幻觉的演化"],   // 部标题，按顺序；可能为空
  "chapters": [
    {
      "index": 1,              // 1 起；index=1 通常是前置「合订说明」（number 为空）
      "number": "第一章",       // 直接来自成品 PDF 书签，勿改写
      "title": "三类幻觉：感知、认知与生成",
      "appendix": false,
      "part": 0,               // 对应 parts 的下标
      "part_title": "读幻觉之前",
      "sections":   [{"number":"1.1","title":"感知层面…","kind":"section","anchor":"sec-2-1"}],
      "subsections":[{"number":"1.1.1","title":"…","kind":"subsection","anchor":"sub-2-1-1"}],
      "html": "<p>…</p><h3 class=\"sec\" id=\"sec-2-1\"><span class=\"secno\">1.1</span> 感知层面…</h3>…"
    }
  ],
  "stats": {"chapters":33,"sections":177,"subsections":…,"chars":52529,"formulas":119,"tables":27},
  "logs": []
}
```

## html 片段约定

| 元素 | 语义 | 样式要求 |
| --- | --- | --- |
| `<div class="keypoint">` | 原 `\begin{keypoint}` 要点框 | 浅底 + 左侧色条 |
| `<div class="warnbox">` | 原 `\begin{warnbox}` 警告框 | 左侧红色条 + 浅底 |
| `<h3 class="sec" id="sec-N-M">` | 节标题，`<span class="secno">1.1</span>` 是节号 | 字号差建立层级，不用装饰线 |
| `<h4 class="subsec" id="sub-N-M-K">` | 子节 | 同上，低一级 |
| `<table>` | 原 tabular/longtable，已还原为单表 | 窄屏横滑，不截断 |
| `<math …>` | MathML，含 `<annotation encoding="application/x-tex">` 原始 TeX | 原样保留，离线渲染 |
| `<a class="secref" href="#sec-N-M">` | 落点表里的节号链接 | 可点击 |

章级锚点由下游自建：`ch-<index>`（`ch-1` 是前置合订说明）。

## 互引数据

`interref/interref.json`，68 对：

```
{"id":1,"a":{"book":"符号","idx":0,"title":"第一章  符号与意义"},
 "b":{"book":"思维","idx":5,"title":"第六章  语言与思维：符号怎样参与思考"},
 "rel":"共用概念","first":"a","why":"…","tags":["符号与意义"]}
```

`idx` 是**该册 lvl2 章节的 0 基序号**；语料里对应 `chapters[idx + 1]`（因为 `chapters[0]` 是前置合订说明）。
另有 `tensions[3]`（张力三组，含 `split` / `verdict`）。

## 硬约束

1. 不得出现宏残留：`\kp` `\term` `\en` `\keypoint` `\paperbox` `\warnbox`、`\R` `\E` `\Var` `\Cov` 等。
2. 章号 / 部号 / 附录字母 / 节号一律照 `number` 字段，不重算、不改写。
3. 公式不得转成图片（本语料已是 MathML）；不得删 `<annotation>`（它保存原始 TeX，便于追溯）。
4. 既有 99 件成品（33 册 PDF/README/源包）与 v1/v2 三件一律只读，md5 基线 `tools/baseline_md5.json`。
5. 产物一律新建目录，不改 `tex2html-out/` 里的语料。
