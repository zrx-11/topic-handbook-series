#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建单文件 HTML 阅读器：输入只依赖 src/ 与 data/，产物落 build/reader/。

说明：
  - 本脚本做骨架装配：册 / 部 / 章 / 节目录 + 去宏后的纯文本正文 + PDF 链接；
  - 复杂公式的 MathML 内嵌由 pandoc 转换阶段负责（见 docs/PIPELINE.md），
    纯文本兜底不依赖 pandoc；
  - 已发布的根目录 index.html 不被本目标覆盖。

用法：python3 tools/reader/build_reader.py [--dry-run]
"""
import argparse
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json, add_dry_run  # noqa: E402

CHAPTER_RE = re.compile(r"\\chapter\{([^}]+)\}")
SECTION_RE = re.compile(r"\\section\{([^}]+)\}")
STRIP_RE = re.compile(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^}]*\})*")
COMMENT_RE = re.compile(r"(?m)^\s*%.*$")


def plain(tex: str) -> str:
    tex = COMMENT_RE.sub("", tex)
    tex = STRIP_RE.sub("", tex)
    tex = tex.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", tex).strip()


def book_outline(slug: str):
    chapters = []
    for part in ("part1", "part2"):
        for f in sorted(glob.glob(path("src", slug, part, "ch*.tex"))):
            text = open(f, encoding="utf-8", errors="ignore").read()
            m = CHAPTER_RE.search(text)
            title = m.group(1) if m else os.path.basename(f)
            secs = [s for s in SECTION_RE.findall(text)]
            chapters.append({"part": part, "title": title, "sections": secs,
                             "text": plain(text)[:4000]})
    return chapters


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    args = ap.parse_args()

    books = load_json("data/books.json")["books"]
    links = {b["slug"]: b for b in load_json("data/pdf-links.json")}
    corpus = []
    for b in books:
        chapters = book_outline(b["slug"])
        link = links.get(b["slug"], {})
        corpus.append({"slug": b["slug"], "name": b["name"], "category": b["category"],
                       "pdf": link.get("path", f"./pdf/{b['slug']}.pdf"),
                       "url": link.get("url", ""), "chapters": chapters})

    payload = json.dumps(corpus, ensure_ascii=False)
    page = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>主题手册系列（本地重建版）</title>
<style>
body{{font-family:system-ui,"Noto Sans CJK SC",sans-serif;max-width:960px;margin:0 auto;padding:1.5em;line-height:1.7}}
input#q{{width:100%;padding:.5em;font-size:1em}}
.book{{border-top:1px solid #ccc;margin-top:1.5em}}
h2{{margin-bottom:.2em}}
.meta{{color:#5A6169;font-size:.9em}}
ul{{margin:.3em 0}}
</style></head>
<body>
<h1>主题手册系列（本地重建版）</h1>
<p class="meta">由 tools/reader/build_reader.py 从 src/ 与 data/ 生成；已发布线上版以根目录 index.html 为准。</p>
<input id="q" placeholder="检索册名 / 章 / 节 / 正文">
<div id="app"></div>
<script>
const DATA = {payload};
const q = document.getElementById('q'), app = document.getElementById('app');
function render(filter=""){{
  app.innerHTML = DATA.filter(b=>!filter||JSON.stringify(b).includes(filter)).map(b=>`
  <div class="book"><h2>${{b.name}} <span class="meta">${{b.category}} · <a href="${{b.pdf}}">PDF</a></span></h2>
  ${{b.chapters.map(c=>`<ul><li><b>${{c.title}}</b><br><span class="meta">${{c.sections.join(' / ')}}</span></li></ul>`).join('')}}
  </div>`).join('');
}}
q.oninput = ()=>render(q.value.trim()); render();
</script></body></html>"""

    out = path("build", "reader", "index.html")
    if not args.dry_run:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(page)
    print(f"[reader] {len(corpus)} 册 -> {out}")


if __name__ == "__main__":
    main()
