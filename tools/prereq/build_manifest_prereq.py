#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""拼 tools/prereq/manifest-前史.json：编号 + 册名 + 页数 + 书签树 + 定位句。
页数与书签取自各册编译后的实测 toc-<slug>.json / report-*.json。
"""
import glob, json, os

ROOT = "/home/user/Doubao/chats/38456942179595266"
PR = os.path.join(ROOT, "tools", "prereq")

BOOKS = [
    ("00-1", "数学", "一部证明演化史", "pre-math"),
    ("00-2", "算法", "一部代价演化史", "pre-algo"),
    ("00-3", "操作系统", "一部调度与抽象史", "pre-os"),
    ("00-4", "人工智能", "一部能力演化史", "pre-ai"),
    ("00-5", "卷积神经网络", "一部架构演化史", "pre-cnn"),
    ("00-6", "从注意力到 Transformer", "合订本", "pre-combined"),
]


def main():
    pos = json.load(open(os.path.join(PR, "positioning-前史.json"), encoding="utf-8"))
    pages = {}
    for p in glob.glob(os.path.join(PR, "report-*.json")):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for k, v in (d.items() if isinstance(d, dict) else []):
            if isinstance(v, dict) and v.get("pages"):
                pages[k] = v["pages"]
        for item in (d.get("books", []) if isinstance(d, dict) else []):
            if isinstance(item, dict) and item.get("slug") and item.get("pages"):
                pages[item["slug"]] = item["pages"]
    out = []
    for no, name, sub, slug in BOOKS:
        g = glob.glob(os.path.join(ROOT, "正文版-前史", f"{no}-《*-正文版.pdf"))
        assert len(g) == 1, (no, g)
        pdf = g[0]
        toc = json.load(open(os.path.join(PR, f"toc-{slug}.json"), encoding="utf-8"))
        import pymupdf
        pg = pymupdf.open(pdf).page_count
        full = f"{name}·{sub}"
        out.append({
            "no": no, "name": name, "sub": sub, "full": full, "slug": slug,
            "zip": slug + "-src.zip", "category": "前史", "pdf": pdf,
            "pages": pg, "bookmarks": len(toc), "toc": toc,
            "positioning": pos[name],
        })
        print(f"{no} {name}: {pg} 页 {len(toc)} 书签")
    json.dump(out, open(os.path.join(PR, "manifest-前史.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("→", os.path.join(PR, "manifest-前史.json"))


if __name__ == "__main__":
    main()
