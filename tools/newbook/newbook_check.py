#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""newbook_check.py — 单册生成层验收。

五项官方指标（结构块 / 章节齐备 / 节号有效 / 元话语干净 / 清单一致）
**复用 ``tools/check/check_quality.py`` 的同一套口径与阈值**，不在本文件另写一套
判定，避免两套脚本得出不同分数。本文件只保留生成层特有的附加检查：

  - 占位残留：任何 ``\\TODO`` 都算未写完，定位到 文件:行；
  - 清洗附加禁词：元话语 / 自指 / 填充句（官方禁词表以 check_quality.BANNED 为准）；
  - 附录装配：11 个附录 A–K 齐全，D 恰 20 条、H 恰 21 条；
  - 文本启发式：裸用术语、章节倒挂、keypoint 悬空断言（初筛，逐条人工复核）；
  - 编译：有 xelatex 才跑两遍；没有则明确标「未编译」；
  - 断言有据：留人工签核字段，脚本不代判。

用法：
  python3 tools/newbook/newbook_check.py <book_dir> [--slug SLUG]
      [--report PATH] [--dry-run] [--no-compile]

退出码：0 通过；1 任一官方指标低于阈值，或存在硬失败（缺文件 / 占位残留 /
附加禁词 / 附录缺字母或 D≠20 / H≠21 / 裸用 >5% / 倒挂 / 编译错误）。
空骨架上必须非 0，并指出缺哪章哪件、哪一行残留占位。
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, "check"))

import check_quality as cq  # noqa: E402

PART1_BLOCKS = ["intro", "keypoint", "算例", "深入", "误解", "练习"]
PART2_BLOCKS = PART1_BLOCKS + ["史料注", "格局判断"]
FIXED_SECTIONS = ["算例", "深入", "常见误解", "小练习", "史料注", "格局判断"]

EXPECTED_PART1 = [f"ch{i:02d}.tex" for i in range(1, 10)]
EXPECTED_PART2 = [f"ch{i:02d}.tex" for i in range(1, 13)]

# 生成层附加禁词（官方 meta_discourse_clean 口径以 check_quality.BANNED 为准，
# 本表只补过程性口语填充句，不作为五项指标的判定依据）。
FORBIDDEN = [
    "本节将讨论", "本节将介绍", "本节将阐述", "下面我们", "接下来我们",
    "综上所述", "总而言之", "众所周知", "不难看出", "值得注意的是",
    "需要指出的是", "下文将", "稍后将", "首先我们", "作为 AI", "作为AI",
    "本模型", "笔者认为", "让我们",
]

TODO_RE = re.compile(r"\\TODO\{")
REF_CH_RE = re.compile(r"第\s*([0-9]{1,2}|[一二三四五六七八九十]+)\s*章")
CUE_RE = re.compile(r"定义|是指|称为|指的是|记作|叫作|称作|即所谓|\term\{")
FORWARD_CUE_RE = re.compile(r"将在|后文|后续|后面展开|后文再|稍后展开")
CJK_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6,
           "七": 7, "八": 8, "九": 9, "十": 10}


def cjk_to_int(s: str):
    if s.isdigit():
        return int(s)
    if s == "十":
        return 10
    if s.startswith("十"):
        return 10 + CJK_NUM.get(s[1:], 0)
    if "十" in s:
        a, b = s.split("十")
        return CJK_NUM.get(a, 1) * 10 + (CJK_NUM.get(b, 0) if b else 0)
    return CJK_NUM.get(s)


def read_lines(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="ignore") as f:
        return [(i + 1, line.rstrip("\n")) for i, line in enumerate(f)]


def loc(rel, lineno):
    return f"{rel}:{lineno}"


def chapter_num(fname):
    m = re.search(r"ch(\d+)", fname)
    return int(m.group(1)) if m else None


def split_appendix_spans(path):
    """按 % @appendix X 切分附录文件，返回 {letter: [(lineno, line)]}。"""
    spans = {}
    current = None
    for lineno, line in read_lines(path):
        m = re.match(r"\s*%\s*@appendix\s+([A-K])", line)
        if m:
            current = m.group(1)
            spans[current] = []
            continue
        if current is not None:
            spans[current].append((lineno, line))
    return spans


def count_enumerate(items_lines):
    return sum(1 for _ln, l in items_lines if re.match(r"\s*\\item", l))


def rel_of(book_dir, path):
    return os.path.relpath(path, ROOT) if path.startswith(ROOT) else os.path.relpath(path, book_dir)


def main() -> int:
    ap = argparse.ArgumentParser(description="单册生成层验收")
    ap.add_argument("book_dir")
    ap.add_argument("--slug", default="")
    ap.add_argument("--report", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-compile", action="store_true")
    args = ap.parse_args()

    book_dir = os.path.abspath(args.book_dir)
    slug = args.slug or os.path.basename(book_dir.rstrip("/"))
    issues = []          # 全部问题条目
    failures = []        # 硬失败汇总

    if not os.path.isdir(book_dir):
        print(f"[ERR] 目录不存在：{book_dir}", file=sys.stderr)
        return 1

    # ---------- 官方五项指标：复用 tools/check/check_quality.py ----------
    meta = {"slug": slug, "group": "main", "src_hash": None, "name": slug}
    metric, cq_issues = cq.scan_book(slug, meta, src_dir=book_dir)
    thr = dict(cq.THRESHOLDS)
    below = [k for k, v in metric.items() if v["ratio"] < thr[k]]
    for it in cq_issues:
        issues.append({"loc": f"{it['file']}:{it['line']}",
                       "kind": it["metric"], "detail": it["message"]})
    if below:
        failures.append("官方指标低于阈值：" + ", ".join(
            f"{k}={metric[k]['ratio']:.1%}<{thr[k]:.0%}" for k in below))

    # ---------- 附加 A：必备文件 ----------
    required = ["main.tex", "preamble.tex", "book.json"]
    for rf in required:
        if not os.path.isfile(os.path.join(book_dir, rf)):
            failures.append(f"缺文件：{rf}")
            issues.append({"loc": rf, "kind": "缺文件", "detail": rf})

    # ---------- 逐章扫描：占位 / 附加禁词 / 倒挂 / 悬空断言 ----------
    body_text = {}
    todo_hits = []
    forbidden_hits = []
    chapter_reports = {}
    all_claims = []
    back_issues = []

    def scan_text(rel, lines):
        for lineno, line in lines:
            if TODO_RE.search(line):
                todo_hits.append(loc(rel, lineno))
                issues.append({"loc": loc(rel, lineno), "kind": "占位未填",
                               "detail": line.strip()[:60]})
            if line.strip().startswith("%"):
                continue
            probe = re.sub(r"\\TODO\{[^}]*\}", "", line)
            for w in FORBIDDEN:
                if w in probe:
                    forbidden_hits.append(loc(rel, lineno))
                    issues.append({"loc": loc(rel, lineno), "kind": "附加禁词", "detail": w})

    for part, expected in (("part1", EXPECTED_PART1), ("part2", EXPECTED_PART2)):
        for fn in expected:
            rel = f"{part}/{fn}"
            fpath = os.path.join(book_dir, rel)
            if not os.path.isfile(fpath):
                continue
            lines = read_lines(fpath)
            body_text[rel] = [l for _ln, l in lines]
            scan_text(rel, lines)

            # 板块命中（附加统计；官方结构块口径以 cq.metric['structure_blocks'] 为准）
            text = "\n".join(l for _ln, l in lines)
            found = set()
            in_keypoint = False
            claims = []
            body_sec = 0
            for lineno, line in lines:
                if "\\begin{keypoint}" in line:
                    found.add("keypoint"); in_keypoint = True; continue
                if "\\end{keypoint}" in line:
                    in_keypoint = False; continue
                if in_keypoint:
                    m = re.search(r"\\textbf\{(.+?)\}", line)
                    if m and "一句话" not in line:
                        claims.append((lineno, m.group(1)))
                if "\\section{" in line:
                    title = re.search(r"\\section\{(.+?)\}", line)
                    t = title.group(1) if title else ""
                    if not any(t.startswith(f) for f in FIXED_SECTIONS):
                        body_sec += 1
                    if t.startswith("算例"):
                        found.add("算例")
                    elif t.startswith("深入"):
                        found.add("深入")
                    elif "常见误解" in t:
                        found.add("误解")
                    elif "小练习" in t:
                        found.add("练习")
                    elif "史料注" in t:
                        found.add("史料注")
                    elif "格局判断" in t:
                        found.add("格局判断")
            chapter_reports[rel] = {"body_sections": body_sec, "found": sorted(found)}
            all_claims.extend((rel, c) for c in claims)

            # 倒挂：章内「第 X 章」指向后文且无改写 cue
            cur = chapter_num(fn)
            for idx, (_ln, line) in enumerate(lines):
                for m in REF_CH_RE.finditer(line):
                    target = cjk_to_int(m.group(1))
                    if target is None:
                        continue
                    if cur is not None and target > cur and not FORWARD_CUE_RE.search(line):
                        back_issues.append({"loc": loc(rel, idx + 1), "target": target})
                        issues.append({"loc": loc(rel, idx + 1), "kind": "倒挂",
                                       "detail": f"指向第 {target} 章，缺「将在/后文」改写"})

    # ---------- 附录计数与齐备 ----------
    appendix_counts = {}
    spans = {}
    for rel in ("part1/appendix.tex", "part2/appendix.tex"):
        apath = os.path.join(book_dir, rel)
        if os.path.isfile(apath):
            scan_text(rel, read_lines(apath))
            spans.update(split_appendix_spans(apath))
    for letter, items in spans.items():
        appendix_counts[letter] = count_enumerate(items)
    for letter in "ABCDEFGHIJK":
        if letter not in spans:
            failures.append(f"缺附录 {letter}")
            issues.append({"loc": "appendix", "kind": "缺附录", "detail": f"附录 {letter}"})
    if "D" in appendix_counts and appendix_counts["D"] != 20:
        failures.append(f"附录 D 条目 {appendix_counts['D']} ≠ 20")
    if "H" in appendix_counts and appendix_counts["H"] != 21:
        failures.append(f"附录 H 条目 {appendix_counts['H']} ≠ 21")

    # ---------- 裸用术语（初筛） ----------
    bare = used = 0
    bare_issues = []
    terms = []
    if "A" in spans:
        for _ln, line in spans["A"]:
            if "&" not in line or "toprule" in line or "textbf" in line:
                continue
            cells = [c.strip() for c in line.split("&")]
            if cells and cells[0]:
                t = re.sub(r"[{}]", "", cells[0]).strip()
                if t and not t.startswith("\\"):
                    terms.append(t)
    for term in terms:
        first = None
        for rel, lines in body_text.items():
            for idx, line in enumerate(lines):
                if term in line:
                    first = (rel, idx, line)
                    break
            if first:
                break
        if first is None:
            continue
        used += 1
        rel, idx, line = first
        prev = body_text[rel][idx - 1] if idx > 0 else ""
        if not (CUE_RE.search(line) or CUE_RE.search(prev)):
            bare += 1
            bare_issues.append({"loc": rel, "term": term})
            issues.append({"loc": rel, "kind": "裸用术语", "detail": term})
    bare_rate = 0.0 if used == 0 else bare / used
    if bare_rate > 0.05:
        failures.append(f"裸用率 {bare_rate:.0%} > 5%（{bare}/{used}）")

    # ---------- keypoint 悬空断言（启发式） ----------
    dangling = []
    for rel, (lineno, claim) in all_claims:
        phrase = "".join(re.findall(r"[\u4e00-\u9fff]", claim))[:4]
        if len(phrase) < 2:
            continue
        in_body = any(phrase in l for l in body_text.get(rel, []))
        if not in_body:
            dangling.append({"loc": loc(rel, lineno), "claim": claim[:40]})
            issues.append({"loc": loc(rel, lineno), "kind": "悬空断言", "detail": claim[:40]})

    # ---------- 编译（可选） ----------
    compile_status = {"status": "未编译", "errors": 0, "overfull": 0}
    if not args.no_compile:
        xelatex = shutil.which("xelatex")
        if not xelatex:
            compile_status["status"] = "未编译（环境无 xelatex）"
        else:
            try:
                for _pass in range(2):
                    subprocess.run([xelatex, "-interaction=nonstopmode", "main.tex"],
                                   cwd=book_dir, capture_output=True, text=True, timeout=300)
                log = os.path.join(book_dir, "main.log")
                if os.path.isfile(log):
                    txt = open(log, encoding="utf-8", errors="ignore").read()
                    compile_status["errors"] = len(re.findall(r"(?m)^!", txt))
                    compile_status["overfull"] = txt.count("Overfull \\hbox")
                    compile_status["status"] = "编译通过" if compile_status["errors"] == 0 else "编译错误"
                    if compile_status["errors"]:
                        failures.append(f"编译错误 {compile_status['errors']} 处")
            except (subprocess.TimeoutExpired, OSError) as e:
                compile_status["status"] = f"编译异常：{e}"
                failures.append("编译异常")

    # ---------- PDF 书签 / 页数（仅记录，不作验收口径） ----------
    pdf_info = {"pages": None, "bookmarks": None, "note": "未提取"}
    pdf_path = os.path.join(book_dir, "main.pdf")
    if os.path.isfile(pdf_path):
        try:
            import fitz  # type: ignore
            doc = fitz.open(pdf_path)
            pdf_info = {"pages": doc.page_count, "bookmarks": len(doc.get_toc()),
                        "note": "已提取（仅记录，不作验收口径）"}
        except Exception as e:  # noqa: BLE001
            pdf_info["note"] = f"未提取：{e}"

    if todo_hits:
        failures.append(f"占位残留 {len(todo_hits)} 处")
    if forbidden_hits:
        failures.append(f"清洗附加禁词 {len(forbidden_hits)} 处")
    if back_issues:
        failures.append(f"倒挂引用 {len(back_issues)} 处")

    report = {
        "slug": slug,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "book_dir": book_dir,
        "official_five": {
            "metrics": metric,
            "thresholds": thr,
            "below_threshold": below,
            "source": "tools/check/check_quality.py（同一套口径与阈值）",
        },
        "indicators": {
            "bare_terms": {"pct": round(1 - bare_rate, 4), "used": used, "bare": bare,
                           "issues": bare_issues},
            "chain_blocks": {"pct": metric["structure_blocks"]["ratio"],
                             "note": "官方结构块完整率，取自 official_five"},
            "backward_refs": {"issues": back_issues},
            "keypoint_support": {"dangling": dangling,
                                  "note": "启发式短语回查，需人工复核"},
            "claims_evidence": {"status": "待人工签核", "sample_size": 20,
                                "note": "每册抽 20 处数字/年份/人名/结论回原文与公开资料核对"},
        },
        "appendix_counts": appendix_counts,
        "forbidden": forbidden_hits,
        "todo": todo_hits,
        "compile": compile_status,
        "pdf": pdf_info,
        "failures": failures,
        "overall": "PASS" if not failures else "FAIL",
    }

    report_path = args.report or os.path.join(ROOT, "build", slug, "report.json")
    if not args.dry_run:
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    # 控制台摘要
    print(f"[check] {slug}  目录 {book_dir}")
    print("[五项] " + " ".join(f"{k}={v['ratio']:.1%}" for k, v in metric.items()))
    print(f"[结构] 附录计数 {appendix_counts}")
    print(f"[指标] 七件套 {metric['structure_blocks']['ratio']:.0%}；"
          f"裸用 {bare}/{used}（{bare_rate:.0%}）；倒挂 {len(back_issues)}；"
          f"悬空断言 {len(dangling)}")
    print(f"[清洗] 占位 {len(todo_hits)}；附加禁词 {len(forbidden_hits)}")
    print(f"[编译] {compile_status['status']}（error={compile_status['errors']}, "
          f"overfull={compile_status['overfull']}）")
    for it in issues[:50]:
        print(f"  - [{it['kind']}] {it['loc']} {it['detail']}")
    if len(issues) > 50:
        print(f"  … 其余 {len(issues) - 50} 条见报告")
    print(f"==> {report['overall']}" + (f"（报告 {report_path}）" if not args.dry_run else ""))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
