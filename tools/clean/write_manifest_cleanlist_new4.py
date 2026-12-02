#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新四册：追加 series_manifest.json 4 条；写 manifest-新四册.json；生成清洗清单 md/csv。

口径与 33 册既有产物一致：
- 清单 CSV 列：册,slug,类型,位置,删除对象,删除字符数
- 页数 / 书签 / 字节全部取自新编译 PDF 本体（compile-report-新四册.json）
- CJK 减少：原册根目录 PDF 与正文版 PDF 各自抽全文统计 CJK 后相除
"""
import json, os, re, shutil

ROOT = "/home/user/Doubao/chats/38456942179595266"
REP = json.load(open(os.path.join(ROOT, "tools", "clean", "clean-report-新四册.json"), encoding="utf-8"))
CR = json.load(open(os.path.join(ROOT, "tools", "clean", "compile-report-新四册.json"), encoding="utf-8"))
CORPUS = os.path.join(ROOT, "new4-corpus")

BOOKS = [
    {"slug": "calc-book", "corpus": "calc", "no": "34", "orig_pdf": "微积分-一部极限与累积演化史.pdf"},
    {"slug": "csci-book", "corpus": "csci", "no": "35", "orig_pdf": "计算科学-一部模拟与求解演化史.pdf"},
    {"slug": "geo-book",  "corpus": "geo",  "no": "36", "orig_pdf": "几何-一部空间与公理演化史.pdf"},
    {"slug": "topo-book", "corpus": "topo", "no": "37", "orig_pdf": "拓扑-一部连续与不变量演化史.pdf"},
]


def cjk_of(path):
    import pymupdf
    d = pymupdf.open(path)
    t = "".join(d[i].get_text() for i in range(d.page_count))
    n = len(re.findall(r"[\u4e00-\u9fff]", t))
    d.close()
    return n


def chapter_title(slug, rel):
    p = os.path.join(ROOT, "clean-src", slug, rel)
    t = open(p, encoding="utf-8").read()
    i = t.rfind("\\section{在主手册里的落点}")
    head = t[:i] if i > 0 else t
    ms = list(re.finditer(r"\\chapter\{((?:[^{}]|\{[^{}]*\})*)\}", head))
    return ms[-1].group(1) if ms else ""


cr_by = {r["slug"]: r for r in CR}
rows, summary = [], []
manifest_new = []

for b in BOOKS:
    slug, corpus = b["slug"], b["corpus"]
    info = REP[slug]
    r = cr_by[slug]
    raw = json.load(open(os.path.join(CORPUS, corpus, "book.json"), encoding="utf-8"))
    secs = [x for x in info["deleted"] if x["kind"] == "section"]
    chaps = [x for x in info["deleted"] if x["kind"] == "chapter"]

    for it in info["deleted"]:
        kind = {"chapter": "整章", "section": "整节", "cover": "封面页"}[it["kind"]]
        title = it["title"]
        if title.startswith("合订说明"):
            title = "卷首自指说明章（整章）"
        if it["kind"] == "section" and "落点节" in title:
            ch = chapter_title(slug, it["file"])
            title = f"「在主手册里的落点」章末导航表（第 {ch} 章末）" if ch else "章末导航表"
        rows.append({"册": info["name"], "slug": slug, "类型": kind, "位置": it["file"],
                     "删除对象": title, "删除字符数": it["chars"]})

    cjk_before = cjk_of(os.path.join(ROOT, b["orig_pdf"]))
    cjk_after = cjk_of(r["pdf"])
    drop = round(100 * (1 - cjk_after / max(1, cjk_before)), 2)
    summary.append({
        "name": info["name"], "slug": slug, "corpus": corpus, "no": b["no"],
        "items": info["deleted_items"], "chaps": len(chaps), "secs": len(secs),
        "chars": info["deleted_chars"], "orig_pages": r["orig_pages"], "pages": r["pages"],
        "orig_bookmarks": r["orig_bookmarks"], "bookmarks": r["bookmarks"],
        "cjk_before": cjk_before, "cjk_after": cjk_after, "drop_pct": drop,
        "size": r["size"], "pdf": r["pdf"], "category": raw["category"],
        "positioning": raw["positioning"], "book_sub": raw["book_sub"],
    })

    manifest_new.append({
        "name": info["name"], "category": raw["category"],
        "pdf": b["orig_pdf"], "readme": f"README-{info['name']}.md",
        "zip": f"{corpus}-book-src.zip", "pages": r["pages"], "bookmarks": len(r["toc"]),
        "size": r["size"], "toc": r["toc"], "slug": corpus, "no": b["no"],
        "src_slug": slug, "cjk": cjk_after, "positioning": raw["positioning"],
        "book_sub": raw["book_sub"], "full": info["name"],
    })

# ---- CSV ----
csv_path = os.path.join(ROOT, "清洗清单-新四册.csv")
with open(csv_path, "w", encoding="utf-8-sig") as f:
    f.write("册,slug,类型,位置,删除对象,删除字符数\n")
    for x in rows:
        f.write(f'"{x["册"]}","{x["slug"]}","{x["类型"]}","{x["位置"]}","{x["删除对象"]}",{x["删除字符数"]}\n')

# ---- 追加 series_manifest.json（只增 4 条） ----
man_path = os.path.join(ROOT, "tools", "series_manifest.json")
man = json.load(open(man_path, encoding="utf-8"))
assert len(man) == 33, f"基线条目数异常: {len(man)}"
existing = {e["zip"] for e in man}
for m in manifest_new:
    entry = {
        "name": m["name"], "category": m["category"], "pdf": os.path.basename(m["pdf"]),
        "readme": m["readme"], "zip": m["zip"], "pages": m["pages"],
        "bookmarks": m["bookmarks"], "size": m["size"], "toc": m["toc"],
        "slug": m["slug"], "no": m["no"],
    }
    if entry["zip"] not in existing:
        man.append(entry)
json.dump(man, open(man_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- manifest-新四册.json（清洗后登记册，结构同 manifest-正文版.json） ----
json.dump(manifest_new, open(os.path.join(ROOT, "tools", "clean", "manifest-新四册.json"), "w",
                             encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- MD ----
md = []
md.append("# 新四册 · 正文版清洗清单（34 微积分 / 35 计算科学 / 36 几何 / 37 拓扑）\n")
md.append("本清单记录新四册「正文版」相对原合订本的全部删改，规则与 33 册既有 `清洗清单.md` 同一套口径；"
          "原始 PDF 与 `*-book-src.zip` 一字未动，清洗只发生在 `clean-src/<slug>-book/` 副本。\n")
md.append("## 一 · 删除白名单（与 33 册统一执行）\n")
md.append("| 编号 | 删除对象 | 执行方式 |\n|---|---|---|\n"
          "| D1 | 卷首自指说明章（章题“为什么装成一部”） | 从该无编号章标题删到 `\\mainmatter` |\n"
          "| D2 | 封面页内容提要、英文小字、年代时间轴、部数说明、版次 | 整块替换为「册名 + 一句定位」极简封面 |\n"
          "| D3 | 每章末尾「在主手册里的落点」整节（含章末导航表） | 从该 `\\section` 删到章文件末尾 |\n"
          "| D4 | 附录首章「第二部章节反查表」整章 | 整章删除；其后附录字母整体前移一位（B→A…K→J） |\n")
md.append("**保留**：引言、正文各节、keypoint 要点、算例、深入、常见误解、小练习、史料注、格局判断、"
          "知识性附录（速查卡、自测、术语表、年表、延伸阅读、从零实现、推导补遗）。\n")
md.append("## 二 · 禁用词归零的最小改写\n")
md.append("四册无需词面改写：11 个禁用词只出现在被 D1/D3/D4 删除的块内；清洗后 LaTeX 源码、成品 PDF 全文、"
          "阅读语料 JSON 全文逐词扫描均为 0 处。\n")
md.append("## 三 · 逐册删除与字符变化\n")
md.append("| 册 | 编号 | 删除处数 | 其中整章 | 其中落点节 | 删除字符（LaTeX 源） | 原页数 | 正文版页数 | 原书签 | 新书签 | 正文 CJK 减少 |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|\n")
for s in summary:
    md.append(f"| {s['name']} | {s['no']} | {s['items']} | {s['chaps']} | {s['secs']} | {s['chars']} | "
              f"{s['orig_pages']} | {s['pages']} | {s['orig_bookmarks']} | {s['bookmarks']} | {s['drop_pct']}% |\n")
tot = sum(s["chars"] for s in summary)
md.append(f"\n合计删除 {len(rows)} 处、{tot} 字符（LaTeX 源）。\n")
md.append("## 四 · 字符减少如何实测\n")
md.append("口径：对原册根目录 PDF 与正文版 PDF 各自抽取全文，统计 CJK 字符（`[\\u4e00-\\u9fff]`）数量后相除；"
          "逐册留数见 `tools/clean/compile-report-新四册.json` 与 `tools/clean/clean-report-新四册.json`。\n")
open(os.path.join(ROOT, "清洗清单-新四册.md"), "w", encoding="utf-8").write("".join(md))

print("清单条目:", len(rows), "；manifest 条目:", len(man), "；删除字符合计:", tot)
for s in summary:
    print(f"  {s['name']}: {s['items']} 处 / {s['chars']} 字符, 页 {s['orig_pages']}→{s['pages']}, "
          f"书签 {s['orig_bookmarks']}→{s['bookmarks']}, CJK {s['cjk_before']}→{s['cjk_after']} ({s['drop_pct']}%)")
