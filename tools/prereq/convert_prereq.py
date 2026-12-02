#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""前史七卷 → 阅读版语料 tex2html-prereq/<slug>/book.json。

比 tools/clean/convert_corpus.py 多做一步：**书签层级归一化**。
七卷的 PDF 书签层级不统一：五卷「第 I 部 / 第 II 部」（罗马数字前后各一空格）、
前置册无部（章直接是 lvl1）、合订本「第I 部」。转换器只认「部=lvl1、章=lvl2、节=lvl3」，
故先把每册的部/章/节/子节统一映射成 1/2/3/4，再交给 convert.py。
"""
import importlib.util, json, os, re, sys

ROOT = "/home/user/Doubao/chats/38456942179595266"
CONV = os.path.join(ROOT, "tools", "tex2html", "convert.py")
MANP = os.path.join(ROOT, "tools", "prereq", "manifest-前史.json")
SRCROOT = os.path.join(ROOT, "clean-src-prereq")
OUT = os.path.join(ROOT, "tex2html-prereq")

PART_RE = re.compile(r"^第\s*([IVX]+|[一二三四五六七八九十]+)\s*(部|编)")

CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8}


def norm_part_title(t):
    """『第 I 部 读数学之前』→『第I 部 读数学之前』（只规范罗马数字前的空格）"""
    m = PART_RE.match(t)
    if not m:
        return t
    core = m.group(1)
    kind = m.group(2)
    return f"第{core} {kind}" + t[m.end():]


def normalize_toc(toc):
    """把书签映射成 部=lvl1 / 章=lvl2 / 节=lvl3 / 子节=lvl4。返回 (新 toc, 说明)"""
    part_levels = [t["lvl"] for t in toc if PART_RE.match(t["title"])]
    out = []
    if part_levels:
        L = min(part_levels)
        shift = 1 - L
        for t in toc:
            out.append({"lvl": t["lvl"] + shift, "title": norm_part_title(t["title"]),
                        "page": t["page"]})
        return out, f"有部，部在 lvl{L}，整体平移 {shift:+d}"
    # 无部：章在 lvl1，整体下移一层，使其落到 lvl2
    for t in toc:
        out.append({"lvl": t["lvl"] + 1, "title": t["title"], "page": t["page"]})
    return out, "无部，层级整体统一下移一层"


def load_conv():
    spec = importlib.util.spec_from_file_location("conv", CONV)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main(argv):
    con = load_conv()
    man = json.load(open(MANP, encoding="utf-8"))
    slugmap = {b["zip"].replace("-src.zip", ""): b["name"] for b in man}
    for b in man:
        slugmap[b["slug"]] = b["name"]
    targets = argv[1:] or [b["slug"] for b in man]
    os.makedirs(OUT, exist_ok=True)
    ok = fail = 0
    for b in man:
        if b["slug"] not in targets:
            continue
        toc, note = normalize_toc(b["toc"])
        b2 = dict(b)
        b2["toc"] = toc
        d = os.path.join(SRCROOT, b["zip"].replace("-src.zip", ""))
        try:
            book = con.convert_book(d, b2, toc, slugmap)
        except Exception as e:
            import traceback
            print("FAIL", b["slug"], repr(e))
            traceback.print_exc()
            fail += 1
            continue
        book["slug"] = b["slug"]
        book["pages"] = b["pages"]
        book["positioning"] = b.get("positioning", "")
        book["no"] = b.get("no", "")
        book["sub"] = b.get("sub", "")
        book["full"] = b.get("full", b["name"])
        outdir = os.path.join(OUT, b["slug"])
        os.makedirs(outdir, exist_ok=True)
        json.dump(book, open(os.path.join(outdir, "book.json"), "w", encoding="utf-8"),
                  ensure_ascii=False)
        st = book["stats"]
        print(f"{b['name']}: {note}｜部 {len(book['parts'])} 章 {st['chapters']} "
              f"节 {st['sections']} 子节 {st['subsections']} 字 {st['chars']} 告警 {len(book['logs'])}")
        for lg in book["logs"][:4]:
            print("   ", lg)
        ok += 1
    print(f"\n完成 {ok} 册，失败 {fail} 册")


if __name__ == "__main__":
    main(sys.argv[1:])
