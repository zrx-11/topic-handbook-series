#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全量构建：逐册调用 build_book，记录耗时与机器规格到 build/build-all.json。

用法：
  python3 tools/build/build_all.py [--dry-run] [--only slug1,slug2]
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json, add_dry_run  # noqa: E402


def machine_spec():
    spec = {"platform": platform.platform(), "python": platform.python_version()}
    for tool in ("xelatex", "pandoc"):
        try:
            v = subprocess.run([tool, "--version"], capture_output=True, text=True, timeout=15)
            spec[tool] = v.stdout.splitlines()[0] if v.stdout.strip() else "?"
        except Exception:
            spec[tool] = "未安装"
    try:
        mem = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        spec["memory_gb"] = round(mem / 1e9, 1)
    except Exception:
        spec["memory_gb"] = None
    return spec


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    ap.add_argument("--only", default="", help="逗号分隔的 slug 子集")
    args = ap.parse_args()

    books = load_json("data/books.json")["books"]
    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        books = [b for b in books if b["slug"] in wanted]

    spec = machine_spec()
    results, t0 = [], time.time()
    for b in books:
        slug = b["slug"]
        bt = time.time()
        print(f"\n=== {b['order']} {b['name']} ({slug}) ===")
        rc = subprocess.run(
            [sys.executable, path("tools", "build", "build_book.py"), slug]
            + (["--dry-run"] if args.dry_run else [])).returncode
        results.append({"slug": slug, "name": b["name"], "rc": rc,
                        "seconds": round(time.time() - bt, 1)})
        if rc != 0:
            print(f"[build-all][FAIL] {slug}", file=sys.stderr)

    elapsed = round(time.time() - t0, 1)
    report = {"machine": spec, "elapsed_seconds": elapsed,
              "books": results, "dry_run": args.dry_run}
    dump_json(report, "build/build-all.json", dry_run=args.dry_run)
    print(f"\n[build-all] {len(results)} 册，总耗时 {elapsed}s -> build/build-all.json")
    return 0 if all(r["rc"] == 0 for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
