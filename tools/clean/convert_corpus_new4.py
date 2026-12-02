#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新四册清洗后语料：clean-src/<slug>-book + 新编译 PDF 书签 → tex2html-clean/<corpus>/book.json。

复用 tools/tex2html/convert.py 的 convert_book，schema 与既有 33 册 clean 语料逐字段对齐；
元话语章 / 落点节已在源工程层删除，转换后再扫一遍 11 个禁用词确保 0 残留。
"""
import importlib.util, json, os, re, shutil

ROOT = "/home/user/Doubao/chats/38456942179595266"
CONV = os.path.join(ROOT, "tools", "tex2html", "convert.py")
REPORT = os.path.join(ROOT, "tools", "clean", "compile-report-新四册.json")
CORPUS = os.path.join(ROOT, "new4-corpus")
OUT = os.path.join(ROOT, "tex2html-clean")

BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]


def load_conv():
    spec = importlib.util.spec_from_file_location("conv", CONV)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    con = load_conv()
    report = json.load(open(REPORT, encoding="utf-8"))
    summary = []
    for r in report:
        corpus = r["corpus"]
        raw = json.load(open(os.path.join(CORPUS, corpus, "book.json"), encoding="utf-8"))
        book_dir = os.path.join(ROOT, "clean-src", r["slug"])
        meta = {"category": raw["category"], "pdf": r["pdf"], "pages": r["pages"],
                "name": r["name"]}
        slugmap = {r["slug"]: r["name"]}
        book = con.convert_book(book_dir, meta, r["toc"], slugmap)

        # 与既有 33 册顶层字段对齐，并保留原始册别信息
        book["slug"] = corpus
        book["src_slug"] = r["slug"]
        book["positioning"] = raw["positioning"]
        book["name"] = r["name"]
        book["no"] = r["no"]
        book["group"] = raw.get("group", "main")
        book["book_sub"] = raw.get("book_sub", "")
        book["full"] = r["name"]
        book["cover"] = raw.get("cover")

        # 禁用词全文扫描（JSON 序列化后）
        text = json.dumps(book, ensure_ascii=False)
        hits = {w: text.count(w) for w in BANNED if w in text}

        outdir = os.path.join(OUT, corpus)
        if os.path.exists(outdir):
            shutil.rmtree(outdir)
        os.makedirs(outdir, exist_ok=True)
        json.dump(book, open(os.path.join(outdir, "book.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        st = book["stats"]
        summary.append({"corpus": corpus, "name": r["name"], "no": r["no"],
                        "chapters": st["chapters"], "sections": st["sections"],
                        "subsections": st["subsections"], "formulas": st["formulas"],
                        "tables": st["tables"], "chars": st["chars"], "anchors": st["anchors"],
                        "logs": len(book["logs"]), "banned": hits})
        print(f"{r['name']}: 章 {st['chapters']} 节 {st['sections']} 子节 {st['subsections']} "
              f"公式 {st['formulas']} 表 {st['tables']} 字 {st['chars']} 告警 {len(book['logs'])} "
              f"禁用词 {hits}")
        for lg in book["logs"][:5]:
            print("   ", lg)

    json.dump(summary, open(os.path.join(ROOT, "tools", "clean", "corpus-report-新四册.json"),
                            "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
