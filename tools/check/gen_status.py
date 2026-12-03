#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 build/report.json 生成 docs/STATUS.md（43 册逐册指标表）。

本文件禁止手写：每次 `make check` 后由本脚本刷新。
列：册 / 类别 / 页数 / 书签 / 五项指标百分比 / 结论。
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import path, add_dry_run  # noqa: E402

METRIC_LABELS = [
    ("structure_blocks", "结构块"),
    ("chapter_completeness", "章节齐备"),
    ("section_ref_validity", "节号有效"),
    ("meta_discourse_clean", "元话语干净"),
    ("manifest_consistency", "清单一致"),
]


def pct(x):
    return f"{x * 100:.1f}%"


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    ap.add_argument("--report", default="build/report.json")
    ap.add_argument("--out", default="docs/STATUS.md")
    args = ap.parse_args()

    report = json.load(open(path(args.report), encoding="utf-8"))
    lines = [
        "# 状态台账（自动生成，禁止手写）",
        "",
        "> 本表由 `tools/check/gen_status.py` 从 `build/report.json` 生成；"
        "改动源码或数据后重跑 `make check` 即刷新。",
        "",
        f"- 册数：{report['summary']['books']}",
        f"- 五项均值：" + "，".join(f"{label} {pct(report['summary']['means'][k])}"
                                  for k, label in METRIC_LABELS),
        "",
        "| 册 | 类别 | 页数 | 书签 | " + " | ".join(label for _, label in METRIC_LABELS) + " | 结论 |",
        "| --- | --- | ---: | ---: | " + " | ".join("---:" for _ in METRIC_LABELS) + " | --- |",
    ]
    for b in report["books"]:
        m = b["metrics"]
        verdict = "FAIL" if b["below_threshold"] else "PASS"
        row = [b["name"], b.get("category", ""), str(b.get("pages") or "-"),
               str(b.get("bookmarks") or "-")]
        row += [pct(m[k]["ratio"]) for k, _ in METRIC_LABELS]
        row.append(verdict)
        lines.append("| " + " | ".join(row) + " |")

    if report["summary"]["worst3"]:
        lines += ["", "## 最差 3 册（五项平均）", ""]
        for w in report["summary"]["worst3"]:
            lines.append(f"- {w['name']}（{w['slug']}）：{pct(w['avg'])}")
    if report.get("series_issues"):
        lines += ["", "## 系列级问题", ""]
        for it in report["series_issues"]:
            lines.append(f"- [{it['metric']}] {it['file']}:{it['line']} {it['message']}")

    text = "\n".join(lines) + "\n"
    out = path(args.out)
    if not args.dry_run:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(text)
    print(f"[status] {len(report['books'])} 册 -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
