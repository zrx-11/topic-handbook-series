#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pages 部署前检查（不实际推送）。

校验：
  - index.html / catalog/ / data/pdf-links.json 在位；
  - pdf-links.json 每条 path 指向的本地文件存在，字节数与 md5 一致；
  - git remote / config 无 token 残留；
  - 不出现合集 / 合并 PDF 入口。
用法：python3 tools/deploy/deploy_dry.py [--dry-run]
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, add_dry_run, die  # noqa: E402

# 总集合集入口（pre-combined 是正式分册 slug，不在此列）
FORBIDDEN_FILES = ["合集", "all.pdf", "collected.pdf", "series.pdf"]


def md5(p: str) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    args = ap.parse_args()

    problems = []
    n_books = len(load_json("data/books.json")["books"])
    for rel in ("index.html", f"catalog/catalog-{n_books}.pdf", "data/pdf-links.json"):
        if not os.path.exists(path(rel)):
            problems.append(f"缺交付物：{rel}")

    links = load_json("data/pdf-links.json")
    checked = 0
    for b in links:
        local = path(b["path"].lstrip("./"))
        if not os.path.exists(local):
            problems.append(f"{b['slug']} 本地 PDF 缺失：{b['path']}")
            continue
        if os.path.getsize(local) != b.get("bytes"):
            problems.append(f"{b['slug']} 字节数不一致：{os.path.getsize(local)} != {b.get('bytes')}")
        if md5(local) != b.get("md5"):
            problems.append(f"{b['slug']} md5 不一致")
        checked += 1

    # 仓库内不得有合并总 PDF 入口
    for fn in os.listdir(path("pdf")):
        if any(k in fn for k in FORBIDDEN_FILES):
            problems.append(f"pdf/ 出现合并类文件：{fn}")

    # git 凭证残留
    cfg = subprocess.run(["git", "config", "--list"], capture_output=True, text=True, cwd=ROOT)
    for line in cfg.stdout.splitlines():
        if "token" in line.lower() or re_token(line):
            problems.append(f"git config 疑似凭证残留：{line}")

    print(f"[deploy-dry] 校验 PDF {checked}/{len(links)} 条")
    if problems:
        for p in problems:
            print(f"[deploy-dry][FAIL] {p}", file=sys.stderr)
        return 1
    print("[deploy-dry] ==> 部署前检查通过（未推送）")
    return 0


def re_token(line: str) -> bool:
    return "ghp_" in line or "gho_" in line or "oauth2:" in line


if __name__ == "__main__":
    sys.exit(main())
