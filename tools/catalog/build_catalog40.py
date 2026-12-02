#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 39 册目录骨架 catalog.json（无页码）。

- 正编 33 册：原样保留既有 catalog.json 结构。
- 前史六卷：层级与标题以正文版 PDF 书签为准（已逐章对齐 0 告警），
  book.json 仅用于标定附录章与交叉核对节数；部归属按书签部界，不依赖 book.json 的 part 字段。
"""
import json, os, re
import pymupdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
PREREQ_MANIFEST = os.path.join(ROOT, "tools", "prereq", "manifest-前史.json")
CLEAN = os.path.join(ROOT, "tex2html-prereq")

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
    num = m.group(1) if m else ""
    title = NUM_RE.sub("", t).strip()
    return num, title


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


def parse_flat(path):
    doc = pymupdf.open(path)
    toc = doc.get_toc(simple=True)
    doc.close()
    chapters, cc = [], None
    for lvl, title, page in toc:
        if lvl == 1:
            cc = {"title": title, "page": page, "sections": []}
            chapters.append(cc)
        elif lvl == 2 and cc:
            cc["sections"].append({"title": title, "page": page})
    return chapters


def build_prereq_book(mitem):
    slug = mitem["slug"]
    bj = json.load(open(os.path.join(CLEAN, slug, "book.json"), encoding="utf-8"))
    flat = not bj["parts"]  # 00-6 无部
    appendix_flags = [bool(c.get("appendix", False)) for c in bj["chapters"]]

    book = {
        "no": mitem["no"],
        "group": "前史",
        "slug": slug,
        "name": mitem["name"],
        "category": "前史六卷",
        "pdf": mitem["pdf"],
        "positioning": mitem["positioning"],
        "pages": mitem["pages"],
        "bookmarks": mitem["bookmarks"],
        "parts": [],
        "chapters": [],
    }

    if flat:
        tchaps = parse_flat(mitem["pdf"])
        out_chaps = []
        for i, tc in enumerate(tchaps):
            is_app = is_appendix_title(tc["title"])
            secs = []
            for ts in tc["sections"]:
                _, title = clean_sec(ts["title"])
                secs.append({"title": title})
            out_chaps.append({"title": clean_chap(tc["title"]), "is_appendix": is_app,
                              "sections": secs, "file": None})
        book["chapters"] = out_chaps
    else:
        tparts = parse_pdf(mitem["pdf"])
        gi = 0
        for tp in tparts:
            chaps = []
            for tc in tp["chapters"]:
                is_app = is_appendix_title(tc["title"])
                secs = []
                for ts in tc["sections"]:
                    _, title = clean_sec(ts["title"])
                    secs.append({"title": title})
                chaps.append({"title": clean_chap(tc["title"]), "is_appendix": is_app,
                              "sections": secs, "file": None})
                gi += 1
            book["parts"].append({"title": clean_part(tp["title"]), "chapters": chaps})
    return book


def main():
    base = json.load(open(os.path.join(CAT, "catalog.json"), encoding="utf-8"))
    # 注意：catalog.json 此时可能已是 40 册；从备份恢复 33 册正编
    old_books = []
    backup = os.path.join(CAT, "_work", "catalog-33.backup.json")
    if os.path.exists(backup):
        old_books = json.load(open(backup, encoding="utf-8"))["books"]
    else:
        old_books = [b for b in base["books"] if b.get("group") != "前史"]
    for b in old_books:
        b.setdefault("group", "正编")
        b.setdefault("no", "")

    manifest = json.load(open(PREREQ_MANIFEST, encoding="utf-8"))
    prereq = [build_prereq_book(m) for m in manifest]
    books = prereq + old_books

    n_part = n_ch = n_sec = 0
    for b in books:
        parts = b["parts"] if b["parts"] else [{"chapters": b.get("chapters", [])}]
        if b["parts"]:
            n_part += len(b["parts"])
        for p in parts:
            for c in p["chapters"]:
                n_ch += 1
                n_sec += len(c["sections"])
    counts = {"book": len(books), "part": n_part, "chapter": n_ch, "section": n_sec}

    json.dump({"books": books, "counts": counts},
              open(os.path.join(CAT, "catalog.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("books:", len(books), "counts:", counts)
    for b in books:
        np_ = len(b["parts"])
        nc = sum(len(p["chapters"]) for p in b["parts"]) if b["parts"] else len(b.get("chapters", []))
        ns = sum(len(c["sections"]) for p in (b["parts"] or [{"chapters": b.get("chapters", [])}]) for c in p["chapters"])
        print(f"  {b['no'] or '  '} {b['name']:<12} 部 {np_} 章 {nc} 节 {ns}")


if __name__ == "__main__":
    main()
