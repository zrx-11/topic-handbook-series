#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 43 册目录骨架 catalog.json（在 39 册已核对口径上并入新四册）。

- 原 39 册：沿用 catalog_paged-39.backup.json 中已核对的部/章/节标题与页码，不改口径。
- 新四册（calc/csci/geo/topo，no 34–37）：层级与标题以正文版 PDF 书签为准，
  book.json 用于交叉核对章数 / 节数；部归属按书签部界。
- 附录章（速查卡 / 自测 / 术语表 / 年表 / 延伸阅读 / 从零实现 / 练习 / 补遗）标记 is_appendix。
"""
import json, os, re
import pymupdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
MANIFEST = os.path.join(ROOT, "tools", "series_manifest.json")
CLEAN = os.path.join(ROOT, "tex2html-clean")
BACKUP_PAGED = os.path.join(CAT, "_work", "catalog_paged-39.backup.json")

NEW_SLUGS = ["calc", "csci", "geo", "topo"]

PART_RE = re.compile(r"^第\s*[IVX]+\s*部\s*")
CHAP_RE = re.compile(r"^第\s*[一二三四五六七八九十百零〇0-9]+\s*章\s*")
APP_RE = re.compile(r"^附录\s*[A-Z]\s*")
NUM_RE = re.compile(r"^(\d+\.\d+(?:\.\d+)*)\s*")


def clean_part(t):
    return PART_RE.sub("", t).strip()


def clean_chap(t):
    return CHAP_RE.sub("", APP_RE.sub("", t)).strip()


def is_appendix_title(t):
    return t.strip().startswith("附录")


def clean_sec(t):
    m = NUM_RE.match(t)
    return NUM_RE.sub("", t).strip()


def parse_pdf(path):
    doc = pymupdf.open(path)
    toc = doc.get_toc(simple=True)
    doc.close()
    parts, cp, cc = [], None, None
    for lvl, title, page in toc:
        if lvl == 1:
            cp = {"title": title, "page": page, "chapters": []}
            parts.append(cp); cc = None
        elif lvl == 2:
            cc = {"title": title, "page": page, "sections": []}
            if cp:
                cp["chapters"].append(cc)
        elif lvl == 3 and cc:
            cc["sections"].append({"title": title, "page": page})
    return parts


def main():
    manifest = {b["slug"]: b for b in json.load(open(MANIFEST, encoding="utf-8")) if "slug" in b}
    base = json.load(open(BACKUP_PAGED, encoding="utf-8"))["books"]

    audit = {"new_books": [], "mismatches": []}
    new_books = []

    for slug in NEW_SLUGS:
        m = manifest[slug]
        bj = json.load(open(os.path.join(CLEAN, slug, "book.json"), encoding="utf-8"))
        pdf = bj["pdf"]
        if not os.path.exists(pdf):
            raise FileNotFoundError(pdf)

        tparts = parse_pdf(pdf)
        parts_out = []
        n_sec = 0
        for tp in tparts:
            chaps_out = []
            for tc in tp["chapters"]:
                secs = [{"title": clean_sec(ts["title"]), "page": ts["page"]}
                        for ts in tc["sections"]]
                n_sec += len(secs)
                chaps_out.append({
                    "title": clean_chap(tc["title"]),
                    "is_appendix": is_appendix_title(tc["title"]),
                    "sections": secs,
                    "file": None,
                    "page": tc["page"],
                })
            parts_out.append({"title": clean_part(tp["title"]), "page": tp["page"],
                              "chapters": chaps_out})

        book = {
            "no": str(m["no"]),
            "group": "正编",
            "slug": slug,
            "name": m["name"],
            "category": bj.get("category", m.get("category", "数学与形式")),
            "pdf": pdf,
            "positioning": bj["positioning"],
            "pages": m["pages"],
            "bookmarks": m["bookmarks"],
            "parts": parts_out,
            "chapters": [],
            "pdf_ready": True,
        }
        new_books.append(book)

        # 与 book.json 交叉核对章 / 节数
        bj_ch = len(bj["chapters"])
        bj_sec = sum(len(c["sections"]) for c in bj["chapters"])
        pdf_ch = sum(len(p["chapters"]) for p in parts_out)
        audit["new_books"].append({
            "slug": slug, "name": m["name"], "pdf_pages": m["pages"],
            "pdf_bookmarks": m["bookmarks"], "chapters": pdf_ch, "sections": n_sec,
            "json_chapters": bj_ch, "json_sections": bj_sec,
        })
        if pdf_ch != bj_ch or n_sec != bj_sec:
            audit["mismatches"].append({"slug": slug, "chapters": (pdf_ch, bj_ch),
                                       "sections": (n_sec, bj_sec)})

    books = base + new_books

    n_part = n_ch = n_sec = 0
    for b in books:
        parts = b["parts"] if b["parts"] else [{"chapters": b.get("chapters", [])}]
        n_part += len(b["parts"])
        for p in parts:
            for c in p["chapters"]:
                n_ch += 1
                n_sec += len(c["sections"])
    counts = {"book": len(books), "part": n_part, "chapter": n_ch, "section": n_sec}

    json.dump({"books": books, "counts": counts},
              open(os.path.join(CAT, "catalog.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(audit, open(os.path.join(CAT, "_work", "catalog43_audit.json"), "w",
                           encoding="utf-8"), ensure_ascii=False, indent=1)

    print("books:", len(books), "counts:", counts)
    for a in audit["new_books"]:
        print(f"  {a['slug']:<6} {a['name']:<6} 章 {a['chapters']} 节 {a['sections']} "
              f"(json {a['json_chapters']}/{a['json_sections']})")
    if audit["mismatches"]:
        print("MISMATCH:", audit["mismatches"])


if __name__ == "__main__":
    main()
