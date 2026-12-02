#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 39 册清单（csv + md）：前史六卷 00-1…00-6 + 正编 01…33，页数/书签全部实测。"""
import csv, json, os
import pymupdf

ROOT = "/home/user/Doubao/chats/38456942179595266"


def main():
    pre = json.load(open(os.path.join(ROOT, "tools/prereq/manifest-前史.json"), encoding="utf-8"))
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
    rows = []
    for b in pre:
        d = pymupdf.open(b["pdf"]); pages = d.page_count; toc = len(d.get_toc()); d.close()
        rows.append([b["no"], b["full"], "前史六卷", pages, toc, "是"])
    for e in man:
        p = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        d = pymupdf.open(p); pages = d.page_count; toc = len(d.get_toc()); d.close()
        rows.append(["-", e["name"], e["category"], pages, toc, "是"])
    with open(os.path.join(ROOT, "39册清单.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["编号", "册名", "分类", "页数", "书签", "是否清洗"])
        w.writerows(rows)
    total = sum(r[3] for r in rows)
    md = ["# 主题手册系列 · 39 册清单（实测）\n",
          "| 编号 | 册名 | 分类 | 页数 | 书签 | 清洗 |", "|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")
    md.append(f"\n合计 **39 册 / {total} 页**；前史六卷 {sum(r[3] for r in rows[:6])} 页，"
              f"正编 33 册 {sum(r[3] for r in rows[6:])} 页。")
    open(os.path.join(ROOT, "39册清单.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(f"39 册，合计 {total} 页 → 39册清单.csv / 39册清单.md")


if __name__ == "__main__":
    main()
