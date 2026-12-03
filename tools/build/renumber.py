#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单册结构改动后的同步审计（只读，不自动改号）。

改了节号 / 落点表 / 书签 / 目录页码 / 概念索引后，跑本脚本列出本册现状与
需要人工复核的五处同步点；自动重排章号仍需人工改 tex（见 docs/EDITING.md）。

用法：python3 tools/build/renumber.py SLUG [--dry-run]
"""
import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import path, load_json, add_dry_run  # noqa: E402

SEC_RE = re.compile(r"\\section\{([^}]+)\}")
CH_RE = re.compile(r"\\chapter\{([^}]+)\}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    add_dry_run(ap)
    args = ap.parse_args()

    books = {b["slug"]: b for b in load_json("data/books.json")["books"]}
    if args.slug not in books:
        print(f"[renumber] 清单无此册：{args.slug}", file=sys.stderr)
        return 2
    meta = books[args.slug]
    print(f"[renumber] 《{meta['name']}》({args.slug}) 现状：")

    for part in ("part1", "part2"):
        files = sorted(glob.glob(path("src", args.slug, part, "ch*.tex")))
        for i, f in enumerate(files, 1):
            text = open(f, encoding="utf-8", errors="ignore").read()
            ch = CH_RE.search(text)
            secs = SEC_RE.findall(text)
            print(f"  {part} ch{i:02d} {ch.group(1) if ch else '?'} — {len(secs)} 节")

    print("""
需要人工同步的五处：
  1. 节号：part1/part2 各 ch*.tex 内 \\section 顺序与编号；
  2. 落点表：跨部 / 跨册引用的 X.Y 节号必须指向真实存在的节；
  3. 书签：编译后 PDF 大纲层级（章 / 节）与标题一致；
  4. 目录页码：两遍 xelatex 后 TOC 页码对齐；
  5. 概念索引：data/vault-index.json 与星云卡标题随章名同步。
改完跑：make check SLUG=%s && make consistency SLUGS=%s
""" % (args.slug, args.slug))
    return 0


if __name__ == "__main__":
    sys.exit(main())
