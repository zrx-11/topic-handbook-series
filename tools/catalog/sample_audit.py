#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立抽样 25 条：跨前史七卷与正编三十三册，覆盖章 / 节两级。

核对口径：取目录记录页码所指的分册 PDF 物理页，检查该页正文标题是否确为本条；
节另按章内编号定位物理标题页交叉比对。输出 _work/sample25.json 与 Markdown 表。
"""
import json, os, re, random, pymupdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
NUMRE = re.compile(r"^\s*(\d+\.\d+)")


def strip_math(s):
    s = re.sub(r"\$[^$]*\$", "", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    return s


def norm(s):
    if not s:
        return ""
    s = strip_math(s)
    s = re.sub(r"^第\s*[IVX]+\s*部\s*", "", s)
    s = re.sub(r"^附录\s*[A-Z]\s*", "", s)
    s = re.sub(r"^第\s*[一二三四五六七八九十百零〇0-9]+\s*章\s*", "", s)
    s = re.sub(r"^\d+\.\d+(?:\.\d+)*\s*", "", s)
    s = re.sub(r"[–—\-]{1,2}", "", s)
    return re.sub(r"\s+", "", s)


def resolve_pdf(book):
    if book.get("group") == "前史":
        return book["pdf"]
    return os.path.join(ROOT, "正文版", f"《{book['name']}》-正文版.pdf")


def physical_map(doc, a, z):
    m = {}
    for i in range(a - 1, min(z - 1, doc.page_count)):
        for ln in doc[i].get_text().splitlines():
            mm = NUMRE.match(ln)
            if mm and mm.group(1) not in m:
                m[mm.group(1)] = i + 1
    return m


def main():
    data = json.load(open(os.path.join(CAT, "catalog_paged.json"), encoding="utf-8"))
    rng = random.Random(20261201)

    prereq = [b for b in data["books"] if b.get("group") == "前史"]
    old = [b for b in data["books"] if b.get("group") != "前史"]

    # 收集候选：(book, level, title, recorded_page, chapter_title)
    cand = {"prereq_ch": [], "prereq_sec": [], "old_ch": [], "old_sec": []}
    for b in prereq:
        parts = b["parts"] if b["parts"] else [{"chapters": b["chapters"]}]
        for p in parts:
            for c in p["chapters"]:
                cand["prereq_ch"].append((b, "章", c["title"], c.get("page"), None))
                for s in c["sections"]:
                    cand["prereq_sec"].append((b, "节", s["title"], s.get("page"), c["title"]))
    for b in old:
        for p in b["parts"]:
            for c in p["chapters"]:
                cand["old_ch"].append((b, "章", c["title"], c.get("page"), None))
                for s in c["sections"]:
                    cand["old_sec"].append((b, "节", s["title"], s.get("page"), c["title"]))

    # 分层定额：前史 12（章 6 / 节 6），正编 13（章 6 / 节 7），共 25
    picks = []
    picks += rng.sample(cand["prereq_ch"], 6)
    picks += rng.sample(cand["prereq_sec"], 6)
    picks += rng.sample(cand["old_ch"], 6)
    picks += rng.sample(cand["old_sec"], 7)

    results = []
    ok = 0
    for book, level, title, rec_page, chap_title in picks:
        pdf = resolve_pdf(book)
        doc = pymupdf.open(pdf)
        page_text = doc[rec_page - 1].get_text() if rec_page else ""
        title_on_page = norm(title) in norm(page_text)

        # 节：物理标题页交叉比对
        phys_page = None
        phys_match = None
        if level == "节":
            toc = doc.get_toc(simple=True)
            # 本节书签条目
            sec_entry = next(((t, p) for l, t, p in toc
                              if norm(t) == norm(title) and p == rec_page), None)
            if sec_entry:
                sec_t, sec_p = sec_entry
                mm = NUMRE.match(sec_t)
                # 定位所属章书签区间
                ch_pages = [p for l, t, p in toc if l == 2]
                # 找本章：取本章书签页 <= sec_p 的最后一个章
                chap_p = None
                for l, t, p in toc:
                    if l == 2 and p <= sec_p:
                        chap_p = p
                    elif l == 2:
                        break
                if chap_p is not None:
                    idx = ch_pages.index(chap_p)
                    nz = ch_pages[idx + 1] if idx + 1 < len(ch_pages) else doc.page_count + 1
                    pm = physical_map(doc, chap_p, nz)
                    phys_page = pm.get(mm.group(1)) if mm else None
                    phys_match = (phys_page == rec_page) if phys_page else None
        doc.close()

        passed = title_on_page and (level == "章" or phys_match is not False)
        if passed:
            ok += 1
        results.append({
            "book": book["name"], "group": book.get("group", "正编"),
            "level": level, "title": title, "chapter": chap_title or "",
            "recorded_page": rec_page, "physical_page": phys_page,
            "title_on_page": title_on_page, "physical_match": phys_match,
            "passed": passed,
        })

    json.dump({"results": results, "passed": ok, "total": len(results)},
              open(os.path.join(CAT, "_work", "sample25.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"抽样 {len(results)} 条，通过 {ok}/{len(results)}")
    for r in results:
        print(f"  [{r['group']}] {r['level']} {r['book']} | {r['title'][:22]} | p{r['recorded_page']} "
              f"标题在页:{r['title_on_page']} 物理一致:{r['physical_match']} -> {'过' if r['passed'] else '不过'}")


if __name__ == "__main__":
    main()
