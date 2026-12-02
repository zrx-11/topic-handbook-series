#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 正文版/《册名》-正文版.pdf 的实际书签重建系列清单（供语料转换/EPUB/阅读器使用）。

输出 tools/clean/manifest-正文版.json：结构同 tools/series_manifest.json，
但 pages / bookmarks / toc 全部取自正文版 PDF 实测值。
"""
import json, os, re, sys

ROOT = "/home/user/Doubao/chats/38456942179595266"
SRC = os.path.join(ROOT, "tools", "series_manifest.json")
OUTP = os.path.join(ROOT, "tools", "clean", "manifest-正文版.json")


def main():
    import pymupdf
    man = json.load(open(SRC, encoding="utf-8"))
    out, missing = [], []
    for e in man:
        slug = e["zip"].replace("-src.zip", "")
        pdf = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        if not os.path.exists(pdf):
            missing.append(slug)
            continue
        d = pymupdf.open(pdf)
        toc = d.get_toc(simple=True)
        text = "".join(d[i].get_text() for i in range(d.page_count))
        new = dict(e)
        new["pages"] = d.page_count
        new["bookmarks"] = len(toc)
        new["size"] = os.path.getsize(pdf)
        new["toc"] = [{"lvl": l, "title": t.strip(), "page": p} for l, t, p in toc]
        new["pdf"] = pdf
        new["slug"] = slug
        new["cjk"] = len(re.findall(r"[\u4e00-\u9fff]", text))
        d.close()
        out.append(new)
    json.dump(out, open(OUTP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("写出", len(out), "册；缺", len(missing), missing)
    if out:
        print("页数区间", min(x["pages"] for x in out), "-", max(x["pages"] for x in out))


if __name__ == "__main__":
    main()
