#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""newbook.py — 从干净骨架生成一册新书的初始源码树。

纯 Python 标准库；不写正文、不编译、不改既有 43 册。
口径与仓库既有约定对齐：``--dry-run`` 只打印计划不落盘；错误定位到文件；
目标已存在且非空时拒绝覆盖（幂等保护），加 ``--force`` 才重建。

用法：
  python3 tools/newbook/newbook.py --slug crypto-book --title 密码学 \\
      --sub "一部保密与破解演化史" --category 智能与技术社会 --orders 38 \\
      [--out src/crypto-book] [--dry-run] [--force]

参数：
  --slug      目录标识，正则 ^[a-z][a-z0-9]*(-[a-z0-9]+)*$
  --title     册名（2–6 字为宜）
  --sub       可选，副题一句话
  --category  可选，六类之一：数学与形式 / 计算与机器 / 智能与技术社会 /
              语言与符号 / 科学与方法 / 哲学与存在
  --orders    可选，正编两位编号（接末册之后）
  --out       可选，输出目录；默认 <repo>/src/<slug>
  --dry-run   只打印计划写入的文件与替换项，不落盘
  --force     目标已存在时覆盖重建；否则拒绝（幂等保护）

退出码：0 成功；1 参数 / 环境错误或写入失败，错误定位到文件。
"""
import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, add_dry_run  # noqa: E402

SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
CATEGORIES = [
    "数学与形式", "计算与机器", "智能与技术社会",
    "语言与符号", "科学与方法", "哲学与存在",
]

# 模板内文件清单（相对 _template 根），由目录遍历时核对。
EXPECTED_FILES = [
    "main.tex", "preamble.tex", "book.json",
    os.path.join("cover", "cover.tex"),
] + [os.path.join("part1", f"ch{i:02d}.tex") for i in range(1, 10)] \
  + ["part1/appendix.tex"] \
  + [os.path.join("part2", f"ch{i:02d}.tex") for i in range(1, 13)] \
  + ["part2/appendix.tex"]


def template_root() -> str:
    """仓库内干净骨架目录：src/_template。"""
    return path("src", "_template")


def fail(msg: str, code: int = 1) -> int:
    print(f"[ERR] {msg}", file=sys.stderr)
    return code


def build_book_json(args, slug: str) -> dict:
    """按 CLI 参数填充 book.json 模板；未提供的字段保留 TODO 占位。"""
    return {
        "slug": slug,
        "name": args.title or "TODO-册名",
        "sub": args.sub or "TODO-副题：一句话",
        "category": args.category or "TODO-六类之一",
        "order": args.orders or "TODO-两位编号",
        "positioning": "TODO-定位一句话：本册讲什么，不讲什么",
        "parts": 2,
        "chapters": 21,
        "appendices": 11,
        "boundary": {
            "with": [],
            "note": "TODO-与既有册的分工：那册讲什么，本册讲什么；"
                    "引用其结论时只引结论、不复述推导",
        },
        "deps": [],
        "interref": [],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="从骨架生成一册新书源码树")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--sub", default="")
    ap.add_argument("--category", default="")
    ap.add_argument("--orders", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--force", action="store_true")
    add_dry_run(ap)
    args = ap.parse_args()

    slug = args.slug.strip()
    if not SLUG_RE.match(slug):
        return fail(f"slug 不合法：{slug!r}（须为小写字母开头，连字符分段，如 crypto-book）")
    if args.category and args.category not in CATEGORIES:
        return fail(f"category 须为 {CATEGORIES} 之一，收到 {args.category!r}")

    tpl = template_root()
    if not os.path.isdir(tpl):
        return fail(f"模板目录不存在：{tpl}")

    missing = [f for f in EXPECTED_FILES if not os.path.isfile(os.path.join(tpl, f))]
    if missing:
        return fail("模板缺文件：" + ", ".join(missing))

    out = os.path.normpath(args.out or path("src", slug))
    if os.path.exists(out) and os.listdir(out) and not args.force:
        return fail(f"目标已存在且非空：{out}（加 --force 重建，或换 --out）")

    # 收集模板文件（按相对路径排序，避免目录遍历顺序影响结果）
    copied = []
    for dirpath, _dirs, files in os.walk(tpl):
        for fn in files:
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, tpl)
            copied.append((src, rel))
    copied.sort(key=lambda x: x[1])

    book_json = build_book_json(args, slug)

    print(f"[plan] 模板：{tpl}")
    print(f"[plan] 输出：{out}")
    print(f"[plan] 文件 {len(copied)} 个；dry-run={args.dry_run}")
    for _src, rel in copied:
        print(f"  + {rel}")
    print("[plan] book.json 字段：")
    for k, v in book_json.items():
        print(f"      {k} = {v if not isinstance(v, (dict, list)) else '<结构>'}")

    if args.dry_run:
        print("[dry-run] 未写入任何文件。")
        return 0

    try:
        os.makedirs(out, exist_ok=True)
        for src, rel in copied:
            dst = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if rel == "book.json":
                with open(dst, "w", encoding="utf-8") as f:
                    json.dump(book_json, f, ensure_ascii=False, indent=2)
                    f.write("\n")
            else:
                shutil.copyfile(src, dst)
    except OSError as e:
        return fail(f"写入失败：{e.filename or out}: {e.strerror or e}")

    print(f"\n[ok] 已生成 {out}（{datetime.now():%Y-%m-%d %H:%M}）")
    print("\n下一步顺序（每个阶段对应一份 prompt，不依赖对话上下文）：")
    print("  1. prompts/01-outline.md   —— 定 21 章大纲、分工边界、附录选题")
    print("  2. prompts/02-part1.md    —— 写部一 9 章")
    print("  3. prompts/03-part2.md     —— 写部二 12 章（含史料注与格局判断）")
    print("  4. prompts/04-appendix.md  —— 写 11 个附录（D 恰 20 条，H 恰 21 条）")
    print("  5. prompts/05-clean.md     —— 删元话语、过清洗口径")
    print("  6. prompts/06-index.md     —— 概念索引、术语与缩写下沉到真实章节")
    print("  7. prompts/07-cards.md     —— 星云章卡 / 知识点卡 / MOC 与互引登记")
    print("  8. 验收：make newbook-check SLUG=" + slug)
    print("     （等价 python3 tools/newbook/newbook_check.py " + out + "）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
