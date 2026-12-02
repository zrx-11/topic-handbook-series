#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用清洗后的源工程 + 正文版 PDF 书签，重建阅读版语料 tex2html-clean/<slug>/book.json。

复用 tools/tex2html/convert.py 的转换能力（宏展开、pandoc MathML、表格），
只替换：源目录根（clean-src）、清单（tools/clean/manifest-正文版.json）、输出目录。
"""
import importlib.util, json, os, sys

ROOT = "/home/user/Doubao/chats/38456942179595266"
CONV = os.path.join(ROOT, "tools", "tex2html", "convert.py")
MANP = os.path.join(ROOT, "tools", "clean", "manifest-正文版.json")
SRCROOT = os.path.join(ROOT, "clean-src")
OUT = os.path.join(ROOT, "tex2html-clean")


def load_conv():
    spec = importlib.util.spec_from_file_location("conv", CONV)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(argv):
    con = load_conv()
    man = json.load(open(MANP, encoding="utf-8"))
    slugmap = {b["zip"].replace("-src.zip", "") + "-book": b["name"] for b in man}
    targets = argv[1:] or [b["slug"] for b in man]
    os.makedirs(OUT, exist_ok=True)
    for b in man:
        if b["slug"] not in targets:
            continue
        d = os.path.join(SRCROOT, b["zip"].replace("-src.zip", ""))
        try:
            book = con.convert_book(d, b, b["toc"], slugmap)
        except Exception as e:
            import traceback
            print("FAIL", b["slug"], repr(e))
            traceback.print_exc()
            continue
        book["slug"] = b["slug"]
        book["pages"] = b["pages"]
        outdir = os.path.join(OUT, b["slug"])
        os.makedirs(outdir, exist_ok=True)
        json.dump(book, open(os.path.join(outdir, "book.json"), "w", encoding="utf-8"),
                  ensure_ascii=False)
        st = book["stats"]
        print(f"{b['name']}: 章 {st['chapters']} 节 {st['sections']} 子节 {st['subsections']} "
              f"公式 {st['formulas']} 表 {st['tables']} 字 {st['chars']} 告警 {len(book['logs'])}")
        for lg in book["logs"][:3]:
            print("   ", lg)


if __name__ == "__main__":
    main(sys.argv[1:])
