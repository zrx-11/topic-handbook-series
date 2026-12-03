#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合成 data/books.json。

输入（仓库内快照，可复跑）：
  - tools/repo/slug-map.json        册序 / slug / 文件名 / 分组
  - tools/catalog/catalog_paged.json  分类 / 部章节目数 / 定位语 / 页数 / 书签
  - data/pdf-links.json             页数 / 书签 / md5 / CDN（实测值，唯一来源）
  - data/interref.json              跨册互引，用于推导 dep 列表

输出：data/books.json，字段 slug/name/category/group/parts/chapters/sections/
      pages/bookmarks/positioning/deps。
幂等：重复运行结果一致；--dry-run 不落盘。
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import load_json, dump_json, add_dry_run, path, die  # noqa: E402


def count_sections(book):
    parts = book.get("parts") or []
    chapters = []
    for p in parts:
        chapters.extend(p.get("chapters", []))
    if not chapters:
        chapters = book.get("chapters", [])
    sec = sum(len(c.get("sections", [])) for c in chapters)
    return len(parts), len(chapters), sec


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    args = ap.parse_args()

    slug_map = load_json("tools/repo/slug-map.json")
    paged = load_json("tools/catalog/catalog_paged.json")
    links = {b["slug"]: b for b in load_json("data/pdf-links.json")}
    interref = load_json("data/interref.json")

    name2slug = {m["name"]: m["slug"] for m in slug_map}
    # 由互引推导 dep：本册与哪些册存在共用概念 / 张力对照
    deps = {m["slug"]: set() for m in slug_map}
    for pair in interref.get("pairs", []):
        a, b = pair.get("a", {}), pair.get("b", {})
        sa, sb = name2slug.get(a.get("book", "")), name2slug.get(b.get("book", ""))
        if sa and sb:
            deps[sa].add(sb)
            deps[sb].add(sa)
    for t in interref.get("tensions", []):
        books = [name2slug.get(x.get("book", "")) for x in t.get("chapters", [])]
        books = [x for x in books if x]
        for x in books:
            for y in books:
                if x != y:
                    deps[x].add(y)

    paged_by_slug = {b["slug"]: b for b in paged["books"]}
    out_books = []
    for m in slug_map:
        slug = m["slug"]
        p = paged_by_slug.get(slug, {})
        link = links.get(slug, {})
        n_parts, n_ch, n_sec = count_sections(p)
        out_books.append({
            "order": m["order"],
            "no": p.get("no", m["order"]),
            "slug": slug,
            "name": m["name"],
            "category": p.get("category", ""),
            "group": m["group"],
            "parts": n_parts,
            "chapters": n_ch,
            "sections": n_sec,
            "pages": link.get("pages", p.get("pages")),
            "bookmarks": link.get("bookmarks", p.get("bookmarks")),
            "positioning": p.get("positioning", ""),
            "deps": sorted(deps.get(slug, set())),
        })

    result = {
        "sources": [
            "tools/repo/slug-map.json",
            "tools/catalog/catalog_paged.json",
            "data/pdf-links.json",
            "data/interref.json",
        ],
        "count": len(out_books),
        "books": out_books,
    }
    target = dump_json(result, "data/books.json", dry_run=args.dry_run)
    print(f"[books] {len(out_books)} 册 -> {target}")
    if len(out_books) != len(slug_map):
        die(f"books.json 册数 {len(out_books)} != slug-map {len(slug_map)}")


if __name__ == "__main__":
    main()
