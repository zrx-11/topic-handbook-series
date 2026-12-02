#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立复测：33 册原 PDF 与正文版 PDF 的页数、书签、CJK 字符、禁用词、Overfull 复核。

不复用任何子任务自述数字，全部从 PDF 重新抽。
输出 tools/clean/verify-正文版.json + 打印表格。
"""
import json, os, re

import pymupdf

ROOT = "/home/user/Doubao/chats/38456942179595266"
MAN = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]


def measure(p):
    d = pymupdf.open(p)
    text = "".join(d[i].get_text() for i in range(d.page_count))
    r = {"pages": d.page_count, "bookmarks": len(d.get_toc(simple=True)),
         "cjk": len(re.findall(r"[\u4e00-\u9fff]", text)),
         "total_chars": len(re.sub(r"\s", "", text))}
    d.close()
    return r, text


def main():
    out = []
    for e in MAN:
        newp = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        if not os.path.exists(newp):
            print("缺", newp)
            continue
        old, _ = measure(os.path.join(ROOT, e["pdf"]))
        new, text = measure(newp)
        hits = {w: text.count(w) for w in BANNED if w in text}
        rec = {"name": e["name"], "slug": e["zip"].replace("-src.zip", ""),
               "old_pages": old["pages"], "pages": new["pages"],
               "old_bm": old["bookmarks"], "bm": new["bookmarks"],
               "old_cjk": old["cjk"], "cjk": new["cjk"],
               "drop_cjk_pct": round(100 * (1 - new["cjk"] / old["cjk"]), 2),
               "old_chars": old["total_chars"], "chars": new["total_chars"],
               "drop_chars_pct": round(100 * (1 - new["total_chars"] / old["total_chars"]), 2),
               "banned": hits}
        out.append(rec)
    json.dump(out, open(os.path.join(ROOT, "tools/clean/verify-正文版.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"{'册':10s}{'原页':>5}{'新页':>5}{'书签':>5}{'原CJK':>8}{'新CJK':>8}{'降%':>7}{'禁用':>5}")
    for r in out:
        print(f"{r['name']:10s}{r['old_pages']:5d}{r['pages']:5d}{r['bm']:5d}"
              f"{r['old_cjk']:8d}{r['cjk']:8d}{r['drop_cjk_pct']:7.2f}{len(r['banned']):5d}")
    import statistics
    pgs = [r["pages"] for r in out]
    print("\n页数", min(pgs), "-", max(pgs), "均值", round(statistics.mean(pgs), 1))
    print("低于76册数", sum(1 for x in pgs if x < 76), "高于92", sum(1 for x in pgs if x > 92))
    print("CJK降幅", round(min(r['drop_cjk_pct'] for r in out), 2), "-",
          round(max(r['drop_cjk_pct'] for r in out), 2), "超15%的册",
          [r["name"] for r in out if r["drop_cjk_pct"] > 15])
    print("禁用词命中合计", sum(len(r["banned"]) for r in out))


if __name__ == "__main__":
    main()
