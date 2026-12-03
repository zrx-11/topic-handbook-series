#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把一册已编译的新书登记进三处台账：slug-map / catalog_paged / pdf-links。

用法：python3 tools/repo/register_book.py --slug infinity-book --no 58 --name 无穷 [--group new]
只做登记，不改 data/books.json（交给 make data 重算）。
"""
import argparse, hashlib, json, os, sys
import pymupdf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def build_parts(toc):
    parts = []
    for lvl, title, page in toc:
        if lvl == 1:
            parts.append({"title": title.strip(), "page": page, "chapters": []})
        elif lvl == 2 and parts:
            parts[-1]["chapters"].append({"title": title.strip(),
                                          "is_appendix": title.strip().startswith("附录"),
                                          "sections": []})
        elif lvl == 3 and parts and parts[-1]["chapters"]:
            parts[-1]["chapters"][-1]["sections"].append(
                {"title": title.strip(), "page": page, "match": "title"})
    return parts

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--no", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--group", default="new")
    a = ap.parse_args()
    src = path("src", a.slug)
    pdf = path("pdf", a.slug + ".pdf")
    if not os.path.isdir(src):
        sys.exit(f"[register] 缺源码目录 {src}")
    if not os.path.exists(pdf):
        sys.exit(f"[register] 缺 PDF {pdf}（先 make build-book SLUG={a.slug} 并复制到 pdf/）")
    bj = json.load(open(os.path.join(src, "book.json"), encoding="utf-8"))
    doc = pymupdf.open(pdf); toc = doc.get_toc(simple=True); pages = doc.page_count; doc.close()
    parts = build_parts(toc)
    n_ch = sum(len(p["chapters"]) for p in parts)
    n_sec = sum(len(c["sections"]) for p in parts for c in p["chapters"])

    sm = json.load(open(path("tools/repo/slug-map.json"), encoding="utf-8"))
    sm = [x for x in sm if x["slug"] != a.slug]
    sm.append({"order": a.no, "name": a.name, "slug": a.slug,
               "file": a.slug + ".pdf", "group": a.group})
    sm.sort(key=lambda x: int("".join(c for c in str(x["order"]) if c.isdigit()) or 0))
    json.dump(sm, open(path("tools/repo/slug-map.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    cat = json.load(open(path("tools/catalog/catalog_paged.json"), encoding="utf-8"))
    cat["books"] = [b for b in cat["books"] if b["slug"] != a.slug]
    cat["books"].append({"no": a.no, "group": "正编", "slug": a.slug, "name": a.name,
                         "category": bj.get("category", ""), "pdf": f"./pdf/{a.slug}.pdf",
                         "positioning": bj.get("subtitle", ""), "pages": pages,
                         "bookmarks": len(toc), "parts": parts, "chapters": [],
                         "pdf_ready": True})
    cat["books"].sort(key=lambda b: int("".join(c for c in str(b.get("no", "0")) if c.isdigit()) or 0))
    cat["counts"] = {"book": len(cat["books"]),
                     "part": sum(len(b["parts"]) for b in cat["books"]),
                     "chapter": sum(sum(len(p["chapters"]) for p in b["parts"]) for b in cat["books"]),
                     "section": sum(sum(len(c["sections"]) for p in b["parts"] for c in p["chapters"])
                                    for b in cat["books"])}
    json.dump(cat, open(path("tools/catalog/catalog_paged.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    pl = json.load(open(path("data/pdf-links.json"), encoding="utf-8"))
    pl = [x for x in pl if x["slug"] != a.slug]
    size = os.path.getsize(pdf)
    pl.append({"order": int(a.no), "no": a.no, "name": a.name, "slug": a.slug,
               "file": a.slug + ".pdf", "path": f"./pdf/{a.slug}.pdf",
               "pages": pages, "bookmarks": len(toc), "url": "", "bytes": size,
               "md5": md5(pdf), "ok": True})
    pl.sort(key=lambda x: int(x.get("order") or 0))
    json.dump(pl, open(path("data/pdf-links.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    print(f"[register] {a.slug} -> no={a.no} pages={pages} marks={len(toc)} ch={n_ch} sec={n_sec} bytes={size}")

if __name__ == "__main__":
    main()
