#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新四册正文版 PDF 编译：clean-src/<slug>-book → 正文版/《册名》-正文版.pdf。

两遍 xelatex；从新编译 PDF 本体读取页数 / 书签 / 全文禁用词计数；
输出 tools/clean/compile-report-新四册.json，并把 PDF 书签落盘供语料转换。
"""
import json, os, re, shutil, subprocess, time

ROOT = "/home/user/Doubao/chats/38456942179595266"
OUT = os.path.join(ROOT, "正文版")
REPORT = os.path.join(ROOT, "tools", "clean", "compile-report-新四册.json")

BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]

BOOKS = [
    {"slug": "calc-book", "name": "微积分", "corpus": "calc", "no": "34", "orig_pages": 90, "orig_bookmarks": 212},
    {"slug": "csci-book", "name": "计算科学", "corpus": "csci", "no": "35", "orig_pages": 94, "orig_bookmarks": 224},
    {"slug": "geo-book",  "name": "几何",   "corpus": "geo",  "no": "36", "orig_pages": 93, "orig_bookmarks": 212},
    {"slug": "topo-book", "name": "拓扑",   "corpus": "topo", "no": "37", "orig_pages": 91, "orig_bookmarks": 203},
]


def run(b):
    src = os.path.join(ROOT, "clean-src", b["slug"])
    pdf = os.path.join(src, "main.pdf")
    if os.path.exists(pdf):
        os.remove(pdf)
    logs = []
    for i in (1, 2):
        t0 = time.time()
        p = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                           cwd=src, capture_output=True, text=True, timeout=900)
        logs.append(f"pass{i} rc={p.returncode} {time.time()-t0:.0f}s")
        if p.returncode != 0:
            tail = "\n".join(p.stdout.splitlines()[-45:])
            return {"slug": b["slug"], "name": b["name"], "ok": False, "err": logs + [tail]}

    import pymupdf
    doc = pymupdf.open(pdf)
    pages = doc.page_count
    toc = doc.get_toc(simple=True)  # [lvl, title, page]
    text = "".join(doc[i].get_text() for i in range(pages))
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    banned = {w: text.count(w) for w in BANNED}
    banned = {w: n for w, n in banned.items() if n}
    log = open(os.path.join(src, "main.log"), encoding="utf-8", errors="ignore").read()
    errs = len(re.findall(r"(?m)^!", log))
    overfull = log.count("Overfull \\hbox")
    underfull = log.count("Underfull \\hbox")
    os.makedirs(OUT, exist_ok=True)
    newpdf = os.path.join(OUT, f"《{b['name']}》-正文版.pdf")
    shutil.copy2(pdf, newpdf)
    toc_out = [{"lvl": l, "title": t.strip(), "page": pg} for l, t, pg in toc]
    doc.close()
    return {"slug": b["slug"], "name": b["name"], "corpus": b["corpus"], "no": b["no"],
            "ok": True, "pages": pages, "bookmarks": len(toc), "cjk_chars": cjk,
            "banned": banned, "errors": errs, "overfull": overfull, "underfull": underfull,
            "orig_pages": b["orig_pages"], "orig_bookmarks": b["orig_bookmarks"],
            "pdf": newpdf, "size": os.path.getsize(newpdf), "logs": logs, "toc": toc_out}


def main():
    res = []
    for b in BOOKS:
        r = run(b)
        res.append(r)
        if r.get("ok"):
            print(f"{r['name']}: 页 {r['pages']} (原 {r['orig_pages']}) 书签 {r['bookmarks']} "
                  f"(原 {r['orig_bookmarks']}) err={r['errors']} overfull={r['overfull']} "
                  f"禁用词={r['banned']}")
        else:
            print("FAIL", b["slug"], r.get("err", [])[-1][:400])
    json.dump(res, open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("report →", REPORT)


if __name__ == "__main__":
    main()
