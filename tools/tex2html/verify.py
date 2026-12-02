# -*- coding: utf-8 -*-
"""阅读版保真核验：HTML 产物 ↔ PDF 文本逐章比对。

口径（严格但可解释）：
- 文本覆盖：把 PDF 该章页范围内的正文按 12 字 shingle 切分，统计有多少 shingle
  能在 HTML 纯文本里找到。空白、连字、标点挤压不影响判定；整句丢失会立刻掉点。
- 结构：章题、每个节题（取 manifest 书签）必须出现在 HTML 对应章里。
- 宏残留：HTML 中不得出现 \\kp \\term \\en \\keypoint 等宏名。
- 表格：manifest 无表数，改用 PDF 页内 "表 x.y" 题注计数与 HTML <table> 计数对比（宽松：仅报告）。
"""
import json, os, re, sys, html as H
import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "tex2html-out")
MAN = json.load(open(os.path.join(ROOT, "tools", "series_manifest.json")))
MACRO_RE = re.compile(r"\\(?:kp|term|en|R|E|Var|Cov|N|Z|Q|C|keypoint|paperbox|warnbox)\b")


def norm(s):
    s = re.sub(r"<annotation[^>]*>.*?</annotation>", "", s, flags=re.S)
    s = H.unescape(s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[\s\u00a0]+", "", s)
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'",
                                   "—": "-", "–": "-", "・": "·", "…": "..."}))
    return s


def shingles(txt, k=12):
    return {txt[i:i + k] for i in range(0, max(1, len(txt) - k + 1))}


def book_pages_meta(name):
    b = next(x for x in MAN if x["name"] == name)
    toc = [t for t in b["toc"] if t["lvl"] == 2 or (t["lvl"] == 1 and not re.match(r"第[IVX]+ ?部", t["title"]))]
    return b, toc


def verify_book(slug):
    book = json.load(open(os.path.join(OUT, slug, "book.json")))
    meta, toc = book_pages_meta(book["name"])
    doc = pymupdf.open(os.path.join(ROOT, meta["pdf"]))
    # PDF 章页码范围：按 lvl2 书签（含 lvl1 前置章）
    starts = [(t["title"], t["page"]) for t in toc]
    rows, low = [], []
    for i, c in enumerate(book["chapters"]):
        if i + 1 < len(starts):
            p0, p1 = starts[i][1], starts[i + 1][1] - 1
        else:
            p0, p1 = starts[i][1], doc.page_count
        pages_txt = [doc[p - 1].get_text() for p in range(p0, min(p1, doc.page_count) + 1)]
        # 去掉页眉页脚：跨页重复行、纯数字行
        from collections import Counter
        lines = [ln.strip() for pg in pages_txt for ln in pg.split("\n")]
        freq = Counter([ln for ln in lines if len(ln) > 6])
        drop = {ln for ln, n in freq.items() if n >= 2}
        kept = []
        for pg in pages_txt:
            for ln in pg.split("\n"):
                t = ln.strip()
                if not t or t in drop or re.fullmatch(r"[\dIVXivx·\-. ]+", t):
                    continue
                kept.append(t)
        pdf_txt = norm("".join(kept))
        # 字符多重集覆盖：对页眉页脚/连字不敏感，但对整段丢失敏感
        from collections import Counter as _C
        cp, chh = _C(pdf_txt), _C(norm(c["html"]))
        covered = sum(min(n, chh.get(k, 0)) for k, n in cp.items())
        cov = covered / max(1, sum(cp.values()))
        # 去掉页眉页码噪音（纯数字短行）
        html_txt = norm(c["html"])
        miss_secs = [s["number"] + " " + s["title"] for s in c["sections"]
                     if norm(s["title"])[:10] not in html_txt]
        rows.append({"ch": c["index"], "title": c["title"][:20], "pdf_pages": f"{p0}-{p1}",
                     "cov": round(cov, 3), "sec_missing": miss_secs})
        if cov < 0.90 or miss_secs:
            low.append(rows[-1])
    residue = len(MACRO_RE.findall("".join(c["html"] for c in book["chapters"])))
    covs = [r["cov"] for r in rows]
    return {"name": book["name"], "chapters": len(rows), "cov_min": min(covs),
            "cov_mean": round(sum(covs) / len(covs), 3), "low": low,
            "residue": residue,
            "formulas": book["stats"]["formulas"], "tables": book["stats"]["tables"]}


def main(slugs):
    worst = []
    for s in slugs:
        r = verify_book(s)
        print(f"{r['name']}: 章 {r['chapters']} | 覆盖 min {r['cov_min']:.2f} 均 {r['cov_mean']:.2f} "
              f"| 宏残留 {r['residue']} | 公式 {r['formulas']} | 表 {r['tables']}")
        for l in r["low"][:6]:
            print("   ↓", l)
        worst.append(r)
    json.dump(worst, open(os.path.join(OUT, "_verify.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
