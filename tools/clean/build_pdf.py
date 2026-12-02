#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""编译 clean-src/<slug> → 正文版/《册名》-正文版.pdf，两遍 xelatex，出实测报告。

用法：python3 tools/clean/build_pdf.py <slug> [...] [--report=路径]
"""
import json, os, re, shutil, subprocess, sys, time

ROOT = "/home/user/Doubao/chats/38456942179595266"
OUT = os.path.join(ROOT, "正文版")
MAN = {e["zip"].replace("-src.zip", ""): e for e in
       json.load(open(os.path.join(ROOT, "tools", "series_manifest.json"), encoding="utf-8"))}
BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]


def cjk_of(path):
    import pymupdf
    d = pymupdf.open(path)
    t = "".join(d[i].get_text() for i in range(d.page_count))
    n = len(re.findall(r"[\u4e00-\u9fff]", t))
    d.close()
    return n


def run(slug):
    src = os.path.join(ROOT, "clean-src", slug)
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
            return {"slug": slug, "ok": False, "err": logs + [tail]}
    import pymupdf
    doc = pymupdf.open(pdf)
    pages = doc.page_count
    toc = doc.get_toc(simple=True)
    text = "".join(doc[i].get_text() for i in range(pages))
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    hits = {w: text.count(w) for w in BANNED if w in text}
    log = open(os.path.join(src, "main.log"), encoding="utf-8", errors="ignore").read()
    overfull = log.count("Overfull \\hbox")
    os.makedirs(OUT, exist_ok=True)
    newpdf = os.path.join(OUT, f"《{MAN[slug]['name']}》-正文版.pdf")
    doc.close()
    shutil.copy2(pdf, newpdf)
    return {"slug": slug, "ok": True, "pages": pages, "bookmarks": len(toc),
            "cjk_chars": cjk, "banned": hits, "overfull": overfull,
            "pdf": newpdf, "size": os.path.getsize(newpdf), "logs": logs,
            "toc_head": [t[1] for t in toc[:8]]}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compile-report.json")
    for a in sys.argv[1:]:
        if a.startswith("--report="):
            rpath = a.split("=", 1)[1]
    res = []
    for slug in args:
        r = run(slug)
        if r.get("ok"):
            r["cjk_before"] = cjk_of(os.path.join(ROOT, MAN[slug]["pdf"]))
            r["orig_pages"] = MAN[slug]["pages"]
            r["drop_pct"] = round(100 * (1 - r["cjk_chars"] / max(1, r["cjk_before"])), 1)
        print(json.dumps(r, ensure_ascii=False)[:700])
        res.append(r)
    old = {}
    if os.path.exists(rpath):
        old = json.load(open(rpath, encoding="utf-8"))
    for r in res:
        old[r["slug"]] = r
    json.dump(old, open(rpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("SUMMARY", [(r["slug"], r.get("pages"), r.get("bookmarks"), r.get("drop_pct")) for r in res])
