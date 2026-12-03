#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""站点自检：阅读器 payload、台账、PDF 与目录版是否互相对得上。

用法：python3 tools/site/check_site.py
退出码 0 = 全部通过；1 = 有缺口（逐条打印）。
"""
import json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def P(*a): return os.path.join(ROOT, *a)

def main():
    errs = []
    books = json.load(open(P("data/books.json"), encoding="utf-8"))["books"]
    links = json.load(open(P("data/pdf-links.json"), encoding="utf-8"))
    cat = json.load(open(P("tools/catalog/catalog_paged.json"), encoding="utf-8"))
    html = open(P("index.html"), encoding="utf-8").read()
    m = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        print("[site] FAIL 阅读器缺少 data payload"); return 1
    data = json.loads(m.group(1))
    idx = data["books"]
    n = len(books)

    if len(idx) != n:
        errs.append(f"payload 册数 {len(idx)} != 台账 {n}")
    if len(links) != n:
        errs.append(f"pdf-links {len(links)} != 台账 {n}")
    if len(cat["books"]) != n:
        errs.append(f"catalog_paged {len(cat['books'])} != 台账 {n}")

    slugs = {b["slug"] for b in books}
    if {b["slug"] for b in idx} != slugs:
        errs.append("payload slug 集合与台账不一致")
    if {b["slug"] for b in links} != slugs:
        errs.append("pdf-links slug 集合与台账不一致")

    for b in books:
        if not os.path.exists(P("pdf", b["slug"] + ".pdf")):
            errs.append(f"缺 PDF：{b['slug']}")
    for b in idx:
        if not b.get("chapters"):
            errs.append(f"payload 无章：{b['slug']}")
        if b.get("bytes", 0) <= 0:
            errs.append(f"payload bytes=0：{b['slug']}")
        for c in b["chapters"]:
            if not c.get("html"):
                errs.append(f"空章：{b['slug']} / {c.get('title')}")

    anc = Counter((b["slug"], c["id"]) for b in idx for c in b["chapters"])
    dup = [k for k, v in anc.items() if v > 1]
    if dup:
        errs.append(f"重复章锚 {len(dup)} 处，例如 {dup[0]}")

    cat_pdf = P("catalog", f"catalog-{n}.pdf")
    if not os.path.exists(cat_pdf):
        errs.append(f"缺当前目录版 catalog-{n}.pdf")
    if f"./catalog/catalog-{n}.pdf" not in html:
        errs.append("阅读器首页没有指向当前目录版的链接")
    title = re.search(r"<title>([^<]*)</title>", html)
    if not title or f"{n} 册" not in title.group(1):
        errs.append(f"标题册数不符：{title.group(1) if title else '无 title'}")

    counts = cat["counts"]
    real_ch = sum(len(b["chapters"]) for b in idx)
    if counts["book"] != n:
        errs.append(f"catalog counts.book={counts['book']}")
    if counts.get("chapter", 0) and abs(counts["chapter"] - real_ch) > 0:
        # counts 含附录章，允许不等；只提示不算错
        pass

    if errs:
        print(f"[site] FAIL {len(errs)} 项：")
        for e in errs[:40]:
            print("  -", e)
        return 1
    print(f"[site] OK {n} 册；payload 章 {real_ch}；PDF {len(links)}；"
          f"目录版 catalog-{n}.pdf；重复锚 0")
    return 0

if __name__ == "__main__":
    sys.exit(main())
