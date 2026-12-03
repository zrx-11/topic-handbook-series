#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 lib/pdf 实况重算 pdf-links.json 的 bytes / md5 / pages / bookmarks。"""
import hashlib, json, os, sys
import pymupdf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    pl = json.load(open(path("data/pdf-links.json"), encoding="utf-8"))
    fixed = 0
    for b in pl:
        p = path("pdf", b["slug"] + ".pdf")
        if not os.path.exists(p):
            b["ok"] = False
            continue
        size, h = os.path.getsize(p), md5(p)
        doc = pymupdf.open(p); pages, marks = doc.page_count, len(doc.get_toc()); doc.close()
        if (b.get("bytes"), b.get("md5"), b.get("pages"), b.get("bookmarks")) != (size, h, pages, marks):
            fixed += 1
        b.update({"bytes": size, "md5": h, "pages": pages, "bookmarks": marks, "ok": True,
                  "file": b["slug"] + ".pdf", "path": f"./pdf/{b['slug']}.pdf"})
    json.dump(pl, open(path("data/pdf-links.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"[sync-links] {len(pl)} 条，修正 {fixed} 条")

if __name__ == "__main__":
    main()
