#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单册重编：src/<slug> -> build/<slug>/，两遍 xelatex。

约束：
  - 产物只落 build/<slug>/，绝不直接覆盖 pdf/；
  - 缺 xelatex / 字体时明确报错并给安装命令，不静默跳过；
  - --dry-run 只打印计划动作；
  - 失败打印 册 / 文件 / 日志尾部。

用法：
  python3 tools/build/build_book.py matrix-book [--dry-run]
"""
import argparse
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, add_dry_run, die  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    add_dry_run(ap)
    ap.add_argument("--passes", type=int, default=2)
    args = ap.parse_args()

    src = path("src", args.slug)
    out = path("build", args.slug)
    if not os.path.isdir(src):
        die(f"源码目录不存在：{src}")
    if shutil.which("xelatex") is None:
        die("未找到 xelatex；安装：sudo apt-get install texlive-xetex texlive-lang-chinese "
            "texlive-fonts-recommended fonts-noto-cjk")

    print(f"[build-book] {args.slug}: {src} -> {out}")
    if args.dry_run:
        print(f"[build-book] dry-run: 复制源码并执行 {args.passes} 遍 xelatex -interaction=nonstopmode main.tex")
        return 0

    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(src, out)

    for i in range(1, args.passes + 1):
        print(f"[build-book] 第 {i} 遍 xelatex …")
        proc = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=out, capture_output=True, text=True)
        if proc.returncode != 0:
            log = os.path.join(out, "main.log")
            tail = ""
            if os.path.exists(log):
                tail = "\n".join(open(log, encoding="utf-8", errors="ignore").readlines()[-20:])
            print(f"[build-book][FAIL] {args.slug} 第 {i} 遍编译失败", file=sys.stderr)
            print(tail, file=sys.stderr)
            return proc.returncode

    pdf = os.path.join(out, "main.pdf")
    if not os.path.exists(pdf):
        die(f"{args.slug} 编译结束但无 main.pdf")
    try:
        import pymupdf
        doc = pymupdf.open(pdf)
        print(f"[build-book] {args.slug} pages={doc.page_count} bookmarks={len(doc.get_toc())}")
        doc.close()
    except Exception as e:
        print(f"[build-book][WARN] PDF 元数据读取失败：{e}")
    print(f"[build-book] ==> 产物在 {out}（未写入 pdf/）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
