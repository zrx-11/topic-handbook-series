#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全量核对 43 册册/部/章/节页码。

- 节页码以正文版 PDF 中按小节编号定位的物理标题页为准（章内区间扫描）；部/章与书签页比对。
- 前史六卷：PDF 取 catalog 内绝对路径；其余 37 册：PDF 在 正文版/《册名》-正文版.pdf。
- 新四册节数 156/168/156/147 全量对，不抽样。
"""
import json, os, re, pymupdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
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


def load_toc(path):
    d = pymupdf.open(path)
    toc = d.get_toc(simple=True)
    d.close()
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


def load_toc_flat(path):
    d = pymupdf.open(path)
    toc = d.get_toc(simple=True)
    d.close()
    chapters, cc = [], None
    for lvl, title, page in toc:
        if lvl == 1:
            cc = {"title": title, "page": page, "sections": []}
            chapters.append(cc)
        elif lvl == 2 and cc:
            cc["sections"].append({"title": title, "page": page})
    return chapters


def physical_map(doc, start_page, end_page):
    m = {}
    for i in range(start_page - 1, min(end_page - 1, doc.page_count)):
        for ln in doc[i].get_text().splitlines():
            mm = NUMRE.match(ln)
            if mm and mm.group(1) not in m:
                m[mm.group(1)] = i + 1
    return m


def resolve_pdf(book):
    if book.get("group") == "前史":
        return book["pdf"]
    return os.path.join(ROOT, "正文版", f"《{book['name']}》-正文版.pdf")


data = json.load(open(os.path.join(CAT, "catalog_paged.json"), encoding="utf-8"))

issues = []
stat = {"part": 0, "chapter": 0, "section": 0,
        "part_ok": 0, "chapter_ok": 0, "section_ok": 0, "physical_miss": 0}
prov = {"title": 0, "order": 0, "blank": 0}
miss_entries = []
per_book = {}

for book in data["books"]:
    pdf = resolve_pdf(book)
    book_issue = 0
    if not os.path.exists(pdf):
        issues.append((book["name"], "缺失", "", "", "PDF 不存在"))
        continue
    flat = not book["parts"]
    doc = pymupdf.open(pdf)
    if flat:
        Tchap = load_toc_flat(pdf)
        T = [{"chapters": Tchap}]
    else:
        T = load_toc(pdf)

    book_parts = book["parts"] if book["parts"] else [{"chapters": book["chapters"]}]
    if len(T) != len(book_parts):
        issues.append((book["name"], "部数", f"src {len(book_parts)}", f"pdf {len(T)}", "部数不一致"))

    for pi, sp in enumerate(book_parts):
        tp = T[pi] if pi < len(T) else None
        if not tp:
            continue
        if not flat:
            stat["part"] += 1
            if sp["page"] == T[pi]["page"]:
                stat["part_ok"] += 1
            else:
                issues.append((book["name"], "部", sp["title"], f"src {sp['page']}",
                               f"pdf {T[pi]['page']}"))
                book_issue += 1
        if len(sp["chapters"]) != len(tp["chapters"]):
            issues.append((book["name"], "章数", sp["title"] if not flat else "—",
                           f"src {len(sp['chapters'])}", f"pdf {len(tp['chapters'])}"))
        for ci, sc in enumerate(sp["chapters"]):
            tc = tp["chapters"][ci] if ci < len(tp["chapters"]) else None
            if not tc:
                continue
            stat["chapter"] += 1
            if sc["page"] == tc["page"]:
                stat["chapter_ok"] += 1
            else:
                issues.append((book["name"], "章", sc["title"], f"src {sc['page']}",
                               f"pdf {tc['page']}"))
                book_issue += 1
            if len(sc["sections"]) != len(tc["sections"]):
                issues.append((book["name"], "节数", sc["title"], f"src {len(sc['sections'])}",
                               f"pdf {len(tc['sections'])}"))
            next_page = (tp["chapters"][ci + 1]["page"] if ci + 1 < len(tp["chapters"])
                         else doc.page_count + 1)
            pmap = physical_map(doc, tc["page"], next_page)
            for si, ss in enumerate(sc["sections"]):
                ts = tc["sections"][si] if si < len(tc["sections"]) else None
                if not ts:
                    continue
                stat["section"] += 1
                p = ss.get("match")
                prov[p if p in prov else "blank"] += 1
                mm = NUMRE.match(ts["title"])
                phys = pmap.get(mm.group(1)) if mm else None
                if phys is None:
                    stat["physical_miss"] += 1
                    miss_entries.append((book["name"], sc["title"][:18], ss["title"][:24],
                                         f"src {ss['page']}", f"bm {ts['page']}"))
                    if ss["page"] != ts["page"]:
                        issues.append((book["name"], "节(物理缺失)", ss["title"][:24],
                                       f"src {ss['page']}", f"bm {ts['page']}"))
                    continue
                if ss["page"] == phys:
                    stat["section_ok"] += 1
                else:
                    issues.append((book["name"], "节", ss["title"][:24],
                                   f"src {ss['page']}", f"phys {phys}"))
                    book_issue += 1
    per_book[book["slug"]] = {"name": book["name"], "issues": book_issue}
    doc.close()

print("统计:", stat)
print("匹配来源:", prov)
print("问题数:", len(issues))
for i in issues[:80]:
    print(i)

print("physical_miss 条目:")
for e in miss_entries:
    print(" ", e)

json.dump({"stat": stat, "prov": prov, "issues": issues, "physical_miss": miss_entries,
           "per_book": per_book},
          open(os.path.join(CAT, "_work", "verify_full43.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
