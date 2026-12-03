#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""为每册生成 src/<slug>/book.json，并把 src_hash / cjk_chars 写回 data/books.json。

- src_hash：对 src/<slug>/ 全部文件按相对路径排序，逐文件 sha256 组合；
- cjk_chars：优先取已发布 pdf/<slug>.pdf 正文 CJK 字符数（pymupdf），
  取不到则退回 tex 源码统计；
- book.json 字段：title / subtitle / category / chapters / deps / metrics / src_hash。

幂等；--dry-run 不落盘。
"""
import argparse
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json, add_dry_run  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")


def src_hash(slug: str) -> str:
    base = path("src", slug)
    entries = []
    for dirpath, _, files in os.walk(base):
        if os.path.relpath(dirpath, base) == "cover":
            continue
        for fn in files:
            if fn == "book.json":
                continue
            full = os.path.join(dirpath, fn)
            entries.append((os.path.relpath(full, base), full))
    h = hashlib.sha256()
    for rel, full in sorted(entries):
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(hashlib.sha256(open(full, "rb").read()).hexdigest().encode())
        h.update(b"\n")
    return h.hexdigest()


def cjk_from_pdf(slug: str) -> int | None:
    pdf = path("pdf", f"{slug}.pdf")
    if not os.path.exists(pdf):
        return None
    try:
        import pymupdf
        doc = pymupdf.open(pdf)
        text = "".join(p.get_text() for p in doc)
        doc.close()
        return len(CJK.findall(text))
    except Exception:
        return None


def cjk_from_tex(slug: str) -> int:
    base = path("src", slug)
    n = 0
    for dirpath, _, files in os.walk(base):
        for fn in files:
            if fn.endswith(".tex"):
                n += len(CJK.findall(open(os.path.join(dirpath, fn), encoding="utf-8",
                                          errors="ignore").read()))
    return n


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    args = ap.parse_args()

    books_doc = load_json("data/books.json")
    for b in books_doc["books"]:
        slug = b["slug"]
        h = src_hash(slug)
        cjk = cjk_from_pdf(slug)
        cjk_source = cjk_from_tex(slug)
        cjk = cjk if cjk is not None else cjk_source
        b["src_hash"] = h
        b["cjk_chars"] = cjk

        book_meta = {
            "slug": slug,
            "title": b["name"],
            "subtitle": b.get("positioning", ""),
            "category": b.get("category", ""),
            "group": b.get("group", ""),
            "chapters": b.get("chapters"),
            "parts": b.get("parts"),
            "deps": b.get("deps", []),
            "metrics": {"pages": b.get("pages"), "bookmarks": b.get("bookmarks"),
                        "cjk_chars": cjk},
            "src_hash": h,
        }
        if not args.dry_run:
            os.makedirs(path("src", slug, "cover"), exist_ok=True)
            with open(path("src", slug, "book.json"), "w", encoding="utf-8") as f:
                json.dump(book_meta, f, ensure_ascii=False, indent=2)
                f.write("\n")
            cover = {"title": b["name"], "subtitle": b.get("positioning", ""),
                     "group": b.get("group", ""), "category": b.get("category", ""),
                     "note": "标题页正文现内联于 main.tex（legacy）；封面元数据以本文件为准。"}
            with open(path("src", slug, "cover", "cover.json"), "w", encoding="utf-8") as f:
                json.dump(cover, f, ensure_ascii=False, indent=2)
                f.write("\n")

    dump_json(books_doc, "data/books.json", dry_run=args.dry_run)
    print(f"[book-meta] {len(books_doc['books'])} 册 book.json + src_hash 已更新")


if __name__ == "__main__":
    main()
