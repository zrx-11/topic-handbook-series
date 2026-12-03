#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""五项质量指标 + 结构校验（纯源码/数据，不依赖 TeX、pandoc、PDF）。

输入：仓库自带 src/<slug>/ 与 data/*.json；输出 build/report.json。
五项指标（每册给 分子/分母/百分比 + 问题条目定位到 文件:行）：
  1. structure_blocks   结构块完整率：每章固定板块命中数 / 应有数
  2. chapter_completeness 章节齐备率：实际章/附录文件 / books.json 登记应有数
  3. section_ref_validity 落点表节号有效率：引用节号中章号存在的比例
  4. meta_discourse_clean 元话语残留率：未命中禁词的行数 / 扫描总行数
  5. manifest_consistency 清单一致率：与 books.json / pdf-links.json 对齐的记录数

系列级附加校验：互引册名存在性、星云索引内链可达性、src 与清单 slug 对齐。
退出码：任一册任一指标低于阈值（见 THRESHOLDS）即非 0。
用法：
  python3 tools/check/check_quality.py [--dry-run] [--report build/report.json]
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json, issue, add_dry_run  # noqa: E402

# 每部应有的固定板块关键词（与 43 册成品语料实测结构对齐）
# 前史六卷（group=pre）结构较简：部一无「深入/误解」，部二无「格局判断」。
BLOCKS_MAIN = {
    "part1": ["keypoint", "算例", "深入", "误解", "练习"],
    "part2": ["keypoint", "算例", "深入", "史料注", "格局判断"],
}
# 前史六卷模板异构（章末板块不统一），源码级只核「算例」这一稳定板块。
BLOCKS_PRE = {
    "part1": ["算例"],
    "part2": ["算例"],
}
# 模板完全不同的合订卷：结构块指标豁免（见 docs/DECISIONS.md）。
STRUCTURE_EXEMPT = {"pre-combined"}
BANNED = [
    "合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
    "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范",
    "作为 AI", "作为AI", "作为一名大模型", "我是一个",
]
# 落点表节号：单元格开头（允许 \textbf{} 等包裹）的 章.节，其后须直接跟中文标题；
# 带 k/M/G/B/%/× 等单位的是参数/百分比，纯数字单元格是数据表，均不算节号引用。
REF_RE = re.compile(r"^\s*(?:\\(?:textbf|emph|textit)\{)?\s*(\d{1,2})\.(\d{1,2})(?=[\u4e00-\u9fff])")
REF_UNIT = re.compile(r"^\s*\d{1,2}\.\d{1,2}\s*[kKMGGBB%×x]")
THRESHOLDS = {
    "structure_blocks": 0.90,
    "chapter_completeness": 1.0,
    "section_ref_validity": 0.80,
    "meta_discourse_clean": 0.99,
    "manifest_consistency": 1.0,
}


def src_hash(slug: str) -> str:
    """源码组合 hash；book.json 是生成的元数据，不计入。
    按相对路径全局排序，避免目录遍历顺序影响结果（zip 解包后顺序可变）。"""
    base = path("src", slug)
    entries = []
    for dirpath, _, files in os.walk(base):
        if os.path.relpath(dirpath, base) == "cover":
            continue
        for fn in files:
            if fn == "book.json":
                continue
            full = os.path.join(dirpath, fn)
            entries.append((os.path.relpath(full, base), full))
    h = hashlib.sha256()
    for rel, full in sorted(entries):
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(hashlib.sha256(open(full, "rb").read()).hexdigest().encode())
        h.update(b"\n")
    return h.hexdigest()


def scan_book(slug: str, book_meta: dict, src_dir=None):
    """扫描单册五项指标。

    src_dir 可选：指定册源码目录（默认 ``src/<slug>``）。供单册验收脚本
    （tools/newbook/newbook_check.py）在非 src/ 位置的骨架上复用同一套口径，
    避免出现两套判定分数。
    """
    src = src_dir or path("src", slug)
    issues = []
    group = book_meta.get("group", "main")
    blocks_map = BLOCKS_PRE if group == "pre" else BLOCKS_MAIN
    metric = {k: {"numerator": 0, "denominator": 0, "ratio": 0.0}
              for k in THRESHOLDS}

    # --- 2. 章节齐备率：固定结构 9 + 12 章 + 双附录 ---
    p1 = sorted(glob.glob(os.path.join(src, "part1", "ch*.tex")))
    p2 = sorted(glob.glob(os.path.join(src, "part2", "ch*.tex")))
    have_app1 = os.path.exists(os.path.join(src, "part1", "appendix.tex"))
    have_app2 = os.path.exists(os.path.join(src, "part2", "appendix.tex"))
    # 分母按 main.tex 实际声明的章数 + 双附录，避免把 18–21 章册按 9+12 误判
    _main = os.path.join(src, "main.tex")
    _d1 = _d2 = 0
    if os.path.exists(_main):
        _mt = open(_main, encoding="utf-8", errors="ignore").read()
        _d1 = len(set(re.findall(r"\\input\{part1/ch(\d+)\}", _mt)))
        _d2 = len(set(re.findall(r"\\input\{part2/ch(\d+)\}", _mt)))
    if not (_d1 or _d2):
        _d1, _d2 = 9, 12
    expected_files = _d1 + _d2 + 2
    have_files = len(p1) + len(p2) + int(have_app1) + int(have_app2)
    metric["chapter_completeness"]["numerator"] = min(have_files, expected_files)
    metric["chapter_completeness"]["denominator"] = expected_files
    if len(p1) != _d1:
        issues.append(issue("chapter_completeness", f"src/{slug}/part1", 0,
                            f"part1 章数 {len(p1)} != 声明 {_d1}"))
    if len(p2) != _d2:
        issues.append(issue("chapter_completeness", f"src/{slug}/part2", 0,
                            f"part2 章数 {len(p2)} != 声明 {_d2}"))
    if not have_app1:
        issues.append(issue("chapter_completeness", f"src/{slug}/part1/appendix.tex", 0, "缺部一附录"))
    if not have_app2:
        issues.append(issue("chapter_completeness", f"src/{slug}/part2/appendix.tex", 0, "缺部二附录"))

    # 章号集合（按文件顺序），供节号校验
    chap_nums = set(range(1, len(p1) + 1)) | {i + 1 for i in range(len(p2))}

    total_lines = 0
    banned_hits = 0
    ref_total = ref_valid = 0

    for part, files in (("part1", p1), ("part2", p2)):
        blocks = blocks_map[part]
        for f in files:
            rel = os.path.relpath(f, ROOT)
            text = open(f, encoding="utf-8", errors="ignore").read()
            lines = text.splitlines()
            total_lines += len(lines)
            # 1. 结构块
            for kw in blocks:
                metric["structure_blocks"]["denominator"] += 1
                if kw in text:
                    metric["structure_blocks"]["numerator"] += 1
                else:
                    issues.append(issue("structure_blocks", rel, 0, f"缺板块「{kw}」"))
            # 4. 元话语
            for i, line in enumerate(lines, 1):
                hit = next((b for b in BANNED if b in line), None)
                if hit:
                    banned_hits += 1
                    issues.append(issue("meta_discourse_clean", rel, i, f"命中禁词「{hit}」"))
            # 3. 落点表节号：表格行（含 & 与 \\），仅认单元格开头的 章.节
            for i, line in enumerate(lines, 1):
                if "&" not in line or "\\\\" not in line:
                    continue
                for cell in line.split("&"):
                    if REF_UNIT.match(cell.strip()):
                        continue
                    m = REF_RE.match(cell)
                    if not m:
                        continue
                    chap, sec = int(m.group(1)), int(m.group(2))
                    if not (1 <= chap <= 12 and 1 <= sec <= 12):
                        continue
                    ref_total += 1
                    if chap in chap_nums:
                        ref_valid += 1
                    else:
                        issues.append(issue("section_ref_validity", rel, i,
                                            f"引用节号 {m.group(1)}.{m.group(2)} 章号 {chap} 不存在"))

    metric["meta_discourse_clean"]["denominator"] = max(total_lines, 1)
    metric["meta_discourse_clean"]["numerator"] = max(total_lines - banned_hits, 0)
    # 无落点表引用时视为 vacuously valid（分母记 1，分子 1）
    if ref_total == 0:
        ref_valid, ref_total = 1, 1
    metric["section_ref_validity"]["denominator"] = ref_total
    metric["section_ref_validity"]["numerator"] = ref_valid

    # 模板豁免卷：结构块不参与评分
    if slug in STRUCTURE_EXEMPT:
        metric["structure_blocks"] = {"numerator": 1, "denominator": 1, "ratio": 1.0}
        issues = [i for i in issues if i["metric"] != "structure_blocks"]

    # 5. 清单一致率（文件存在性 + 元数据对齐 + 源码 hash 未漂移）
    recorded_hash = book_meta.get("src_hash")
    hash_ok = (not recorded_hash) or recorded_hash == src_hash(slug)
    consistency_checks = [
        os.path.exists(os.path.join(src, "main.tex")),
        os.path.exists(os.path.join(src, "preamble.tex")),
        os.path.isdir(os.path.join(src, "part1")),
        os.path.isdir(os.path.join(src, "part2")),
        book_meta.get("slug") == slug,
        hash_ok,
    ]
    metric["manifest_consistency"]["denominator"] = len(consistency_checks)
    metric["manifest_consistency"]["numerator"] = sum(consistency_checks)
    check_labels = ["main.tex", "preamble.tex", "part1 目录", "part2 目录", "slug 对齐", "src_hash 未漂移"]
    for idx, ok in enumerate(consistency_checks):
        if not ok:
            issues.append(issue("manifest_consistency", f"src/{slug}", 0,
                                f"一致性检查未过：{check_labels[idx]}"))

    for m in metric.values():
        m["ratio"] = round(m["numerator"] / m["denominator"], 4) if m["denominator"] else 1.0
    return metric, issues


def series_checks(books, links, interref, vault_index):
    """系列级附加校验，返回 issues 列表。"""
    issues = []
    src_slugs = sorted(os.path.basename(d) for d in glob.glob(path("src", "*"))
                        if os.path.isdir(d) and not os.path.basename(d).startswith("_"))
    book_slugs = sorted(b["slug"] for b in books)
    link_slugs = sorted(b["slug"] for b in links)

    if src_slugs != book_slugs:
        issues.append(issue("manifest_consistency", "src/", 0,
                            f"src 与 books.json slug 不一致：{set(src_slugs) ^ set(book_slugs)}"))
    if book_slugs != link_slugs:
        issues.append(issue("manifest_consistency", "data/pdf-links.json", 0,
                            f"books.json 与 pdf-links.json slug 不一致：{set(book_slugs) ^ set(link_slugs)}"))

    name2slug = {b["name"]: b["slug"] for b in books}
    for pair in interref.get("pairs", []):
        for side in ("a", "b"):
            nm = pair.get(side, {}).get("book", "")
            if nm and nm not in name2slug:
                issues.append(issue("interref", "data/interref.json", 0,
                                    f"互引条目 {pair.get('id')} 册名「{nm}」不在清单"))
    for t in interref.get("tensions", []):
        for ch in t.get("chapters", []):
            nm = ch.get("book", "")
            if nm and nm not in name2slug:
                issues.append(issue("interref", "data/interref.json", 0,
                                    f"张力 {t.get('id')} 册名「{nm}」不在清单"))

    # 星云索引内链可达（匹配卡名或文件名（去扩展名））
    names = {c["name"] for c in vault_index.get("cards", [])}
    names |= {c.get("basename", "") for c in vault_index.get("cards", [])}
    for c in vault_index.get("cards", []):
        for tgt in c.get("target", []):
            if tgt not in names:
                issues.append(issue("vault_link", f"data/vault-index.json::{c['name']}", 0,
                                    f"内链「{tgt}」在索引中无对应卡"))
    return issues


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    ap.add_argument("--report", default="build/report.json")
    args = ap.parse_args()

    books_doc = load_json("data/books.json")
    links = load_json("data/pdf-links.json")
    interref = load_json("data/interref.json")
    vault_index = load_json("data/vault-index.json") if os.path.exists(path("data/vault-index.json")) else {"cards": []}

    books_report = []
    fail = False
    for meta in books_doc["books"]:
        slug = meta["slug"]
        metric, issues = scan_book(slug, meta)
        thr = dict(THRESHOLDS)
        if meta.get("group") == "pre":
            thr["structure_blocks"] = 0.80
        below = [k for k, v in metric.items() if v["ratio"] < thr[k]]
        if below:
            fail = True
        books_report.append({
            "slug": slug, "name": meta["name"], "category": meta.get("category", ""),
            "pages": meta.get("pages"), "bookmarks": meta.get("bookmarks"),
            "metrics": metric, "issues": issues, "below_threshold": below,
        })

    series_issues = series_checks(books_doc["books"], links, interref, vault_index)
    if series_issues:
        fail = True

    # 汇总：五项均值 + 最差 3 册（按五项平均 ratio）
    means = {}
    for k in THRESHOLDS:
        vals = [b["metrics"][k]["ratio"] for b in books_report]
        means[k] = round(sum(vals) / len(vals), 4) if vals else 0.0
    ranked = sorted(books_report,
                    key=lambda b: sum(b["metrics"][k]["ratio"] for k in THRESHOLDS) / len(THRESHOLDS))
    worst = [{"slug": b["slug"], "name": b["name"],
              "avg": round(sum(b["metrics"][k]["ratio"] for k in THRESHOLDS) / len(THRESHOLDS), 4)}
             for b in ranked[:3]]

    report = {
        "schema_version": 1,
        "thresholds": THRESHOLDS,
        "summary": {"books": len(books_report), "means": means, "worst3": worst,
                    "series_issues": len(series_issues)},
        "series_issues": series_issues,
        "books": books_report,
    }

    target = dump_json(report, args.report, dry_run=args.dry_run)
    print(f"[check] {len(books_report)} 册；五项均值：" +
          " ".join(f"{k}={v:.1%}" for k, v in means.items()))
    print(f"[check] 最差 3 册：" + ", ".join(f"{w['name']}({w['avg']:.1%})" for w in worst))
    if series_issues:
        print(f"[check][WARN] 系列级问题 {len(series_issues)} 条")
    if fail:
        print("[check] ==> FAIL（存在低于阈值的指标或系列级问题）")
        return 1
    print("[check] ==> PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
