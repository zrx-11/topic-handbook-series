#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""注入册内页码（43 册口径）。

- 原 39 册：沿用 catalog_paged-39.backup.json 中已核对的页码与匹配来源，不重新推导。
- 新四册（calc/csci/geo/topo）：从正文版 PDF 书签取部/章/节，标题归一化匹配 ->
  章内顺序对齐 -> 按章内小节编号在正文页定位物理标题页，校正上游书签偏前一页的条目；
  对不上留空不猜。审计写入 fallback-新四册.json。

输出：catalog_paged.json。
"""
import json, os, re
import pymupdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
SRC = os.path.join(CAT, "catalog.json")
OUT = os.path.join(CAT, "catalog_paged.json")
BACKUP_PAGED = os.path.join(CAT, "_work", "catalog_paged-39.backup.json")
REPORT_NEW = os.path.join(CAT, "fallback-新四册.json")

NEW_SLUGS = {"calc", "csci", "geo", "topo"}
NUMRE = re.compile(r"^\s*(\d+\.\d+)")


def strip_math(s: str) -> str:
    s = re.sub(r"\$[^$]*\$", "", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    return s


def norm(s: str) -> str:
    if not s:
        return ""
    s = strip_math(s)
    s = re.sub(r"^第\s*[IVX]+\s*部\s*", "", s)
    s = re.sub(r"^附录\s*[A-Z]\s*", "", s)
    s = re.sub(r"^第\s*[一二三四五六七八九十百零〇0-9]+\s*章\s*", "", s)
    s = re.sub(r"^\d+\.\d+(?:\.\d+)*\s*", "", s)
    s = re.sub(r"[–—\-]{1,2}", "", s)
    return re.sub(r"\s+", "", s)


def parse_toc(path):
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


def physical_map(doc, start_page, end_page):
    m = {}
    for i in range(start_page - 1, min(end_page - 1, doc.page_count)):
        for ln in doc[i].get_text().splitlines():
            mm = NUMRE.match(ln)
            if mm and mm.group(1) not in m:
                m[mm.group(1)] = i + 1
    return m


def inject_new(book, audit):
    path = book["pdf"]
    doc = pymupdf.open(path)
    tparts = parse_toc(path)

    for pi, sp in enumerate(book["parts"]):
        tp = tparts[pi] if pi < len(tparts) else None
        if tp:
            sp["page"] = tp["page"]
        tchaps = tp["chapters"] if tp else []

        for ci, sc in enumerate(sp["chapters"]):
            tc = tchaps[ci] if ci < len(tchaps) else None
            if tc:
                sc["page"] = tc["page"]
            tsecs = tc["sections"] if tc else []
            next_chap_page = (tchaps[ci + 1]["page"] if ci + 1 < len(tchaps)
                              else doc.page_count + 1)
            pmap = physical_map(doc, tc["page"] if tc else 1, next_chap_page)

            for si, ss in enumerate(sc["sections"]):
                hit = None
                for ts in tsecs:
                    if norm(ts["title"]) == norm(ss["title"]):
                        hit = ts; prov = "title"; break
                if hit is None:
                    if len(sc["sections"]) == len(tsecs):
                        hit = tsecs[si]; prov = "order"
                    else:
                        hit = None; prov = "blank"
                if hit is None:
                    ss["page"] = None; ss["match"] = "blank"
                    audit["blank"] += 1
                    audit["blank_entries"].append({
                        "book": book["name"], "chapter": sc["title"], "section": ss["title"],
                        "catalog_page": None, "physical_page": None, "consistent": None})
                    continue
                mm = NUMRE.match(hit["title"])
                phys = pmap.get(mm.group(1)) if mm else None
                if phys is not None and phys != hit["page"]:
                    audit["corrected_off_by_one"].append({
                        "book": book["name"], "chapter": sc["title"], "section": ss["title"],
                        "num": mm.group(1), "bookmark_page": hit["page"], "physical_page": phys})
                    ss["page"] = phys
                else:
                    ss["page"] = hit["page"]
                ss["match"] = prov
                key = {"title": "title_match", "order": "order_fallback"}.get(prov, "blank")
                audit[key] += 1
                if prov == "order":
                    audit["order_entries"].append({
                        "book": book["name"], "chapter": sc["title"], "section": ss["title"],
                        "num": mm.group(1) if mm else "", "catalog_page": ss["page"],
                        "physical_page": phys, "consistent": phys is None or ss["page"] == phys})
    doc.close()


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    old_paged = {b["slug"]: b for b in json.load(open(BACKUP_PAGED, encoding="utf-8"))["books"]}

    audit = {"present": [], "missing": [], "title_match": 0, "order_fallback": 0,
             "blank": 0, "corrected_off_by_one": [], "order_entries": [], "blank_entries": [],
             "per_book": {}}

    out_books = []
    for book in data["books"]:
        if book["slug"] in NEW_SLUGS:
            if not os.path.exists(book["pdf"]):
                book["pdf_ready"] = False
                audit["missing"].append(book["name"])
            else:
                book["pdf_ready"] = True
                audit["present"].append(book["name"])
                before = (audit["title_match"], audit["order_fallback"], audit["blank"])
                inject_new(book, audit)
                after = (audit["title_match"], audit["order_fallback"], audit["blank"])
                audit["per_book"][book["slug"]] = {
                    "name": book["name"],
                    "title_match": after[0] - before[0],
                    "order_fallback": after[1] - before[1],
                    "blank": after[2] - before[2],
                }
            out_books.append(book)
        else:
            old = old_paged.get(book["slug"])
            out_books.append(old if old is not None else book)

    json.dump({"books": out_books, "counts": data["counts"]},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(audit, open(REPORT_NEW, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("new present:", len(audit["present"]), "missing:", len(audit["missing"]))
    print("title:", audit["title_match"], "order:", audit["order_fallback"], "blank:", audit["blank"])
    print("corrected off-by-one:", len(audit["corrected_off_by_one"]))
    for slug, a in audit["per_book"].items():
        print(" ", slug, a)


if __name__ == "__main__":
    main()
