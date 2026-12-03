#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""目录版重建：先出目录数据 build/catalog/catalog.json，PDF 编译可选。

输入只依赖 data/ 与 tools/catalog/catalog_paged.json 快照；
PDF 版（catalog/catalog-43.pdf）沿用 tools/catalog/build_catalog43.py，
需要 xelatex；本脚本默认只重建目录数据，不覆盖已发布 catalog/ 产物。

用法：
  python3 tools/catalog/build_catalog.py [--with-pdf] [--dry-run]
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json, add_dry_run  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-pdf", action="store_true", help="追加 xelatex 编译目录版 PDF")
    add_dry_run(ap)
    args = ap.parse_args()

    books = load_json("data/books.json")["books"]
    paged_doc = load_json("tools/catalog/catalog_paged.json")
    paged = {b["slug"]: b for b in paged_doc["books"]}
    outline = []
    for b in books:
        p = paged.get(b["slug"], {})
        parts = p.get("parts", [])
        if not parts:
            parts = [{"title": "", "chapters": [{"title": c} for c in p.get("chapters", [])]}]
        outline.append({"slug": b["slug"], "name": b["name"], "category": b["category"],
                        "parts": [{"title": pp.get("title", ""),
                                   "chapters": [c["title"] for c in pp.get("chapters", [])]}
                                  for pp in parts]})
    result = {"counts": paged_doc.get("counts", {"book": len(outline)}),
              "books": outline}
    dump_json(result, "build/catalog/catalog.json", dry_run=args.dry_run)
    print(f"[catalog] {result['counts']} -> build/catalog/catalog.json")

    if args.with_pdf:
        if args.dry_run:
            print("[catalog] dry-run: 调用 tools/catalog/build_catalog43.py 编译目录版 PDF")
            return 0
        rc = subprocess.run([sys.executable, path("tools", "catalog", "build_catalog43.py")]).returncode
        return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
