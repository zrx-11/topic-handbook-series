#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""源码—成品一致性抽检：抽 N 册重编译，比对页数 / 书签 / 正文 CJK 字符数。

基线来自 data/books.json（pages / bookmarks / cjk_chars，取自已发布 PDF）。
重编译产物在 build/<slug>/，不写回 pdf/。
容差：页数 ±2、书签 ±2、CJK 字符 ±1%；超出即报错，退出码非 0。

用法：
  python3 tools/build/check_consistency.py [--slugs matrix-book,measure-book,...]
                                           [--dry-run] [--report build/consistency.json]
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json, add_dry_run  # noqa: E402

CJK = re.compile(r"[\u4e00-\u9fff]")
DEFAULT_SLUGS = ["matrix-book", "lang-book", "prob-book", "calc-book", "geo-book", "vibe-book"]
PAGE_TOL, BM_TOL, CJK_REL = 2, 2, 0.01


def measure(pdf: str):
    import pymupdf
    doc = pymupdf.open(pdf)
    text = "".join(p.get_text() for p in doc)
    res = {"pages": doc.page_count, "bookmarks": len(doc.get_toc()),
           "cjk_chars": len(CJK.findall(text))}
    doc.close()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slugs", default=",".join(DEFAULT_SLUGS))
    ap.add_argument("--report", default="build/consistency.json")
    add_dry_run(ap)
    args = ap.parse_args()

    books = {b["slug"]: b for b in load_json("data/books.json")["books"]}
    slugs = [s.strip() for s in args.slugs.split(",") if s.strip()]
    results = []
    fail = False

    for slug in slugs:
        base = books.get(slug)
        if not base:
            print(f"[consistency][FAIL] 清单无此册：{slug}", file=sys.stderr)
            fail = True
            continue
        print(f"\n=== 一致性抽检 {slug} 《{base['name']}》 ===")
        if args.dry_run:
            results.append({"slug": slug, "dry_run": True})
            continue
        rc = subprocess.run([sys.executable, path("tools", "build", "build_book.py"), slug]).returncode
        if rc != 0:
            results.append({"slug": slug, "rc": rc, "ok": False, "reason": "编译失败"})
            fail = True
            continue
        actual = measure(path("build", slug, "main.pdf"))
        exp = {"pages": base["pages"], "bookmarks": base["bookmarks"], "cjk_chars": base["cjk_chars"]}
        checks = {}
        for k, tol in (("pages", PAGE_TOL), ("bookmarks", BM_TOL)):
            diff = abs(actual[k] - exp[k])
            checks[k] = {"expected": exp[k], "actual": actual[k], "diff": diff, "ok": diff <= tol}
        cjk_diff = abs(actual["cjk_chars"] - exp["cjk_chars"])
        checks["cjk_chars"] = {"expected": exp["cjk_chars"], "actual": actual["cjk_chars"],
                               "diff": cjk_diff,
                               "ok": exp["cjk_chars"] == 0 or cjk_diff / exp["cjk_chars"] <= CJK_REL}
        ok = all(v["ok"] for v in checks.values())
        fail = fail or not ok
        results.append({"slug": slug, "name": base["name"], "rc": rc, "ok": ok, "checks": checks})
        print(f"[consistency] {'OK  ' if ok else 'FAIL'} " +
              " ".join(f"{k}: {v['actual']}/{v['expected']}" for k, v in checks.items()))

    report = {"tolerance": {"pages": PAGE_TOL, "bookmarks": BM_TOL, "cjk_rel": CJK_REL},
              "results": results}
    dump_json(report, args.report, dry_run=args.dry_run)
    print(f"\n[consistency] -> {args.report}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
