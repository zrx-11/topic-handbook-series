#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""五项指标审计：只依赖 Python3 标准库，只读 src / data / 星云卡。

用法：python3 tools/audit/run_all.py [--slug <slug> ...]
产出：审计/metrics.json、审计/原始命中明细/<slug>.json
"""
import argparse, json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "审计")

REF_TITLE = ("术语", "速查", "年表", "补遗", "延伸阅读", "习题", "答案", "索引")
DEF_RE = re.compile(r"(是指|指的是|定义为|称为|记作|即|是)")
CJK = re.compile(r"[\u4e00-\u9fff]")


def read(p):
    with open(p, encoding="utf-8", errors="ignore") as f:
        return f.read()


def strip_tex(s):
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = re.sub(r"\\(begin|end)\{[^}]+\}(\[[^\]]*\])?", " ", s)
    s = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?", " ", s)
    s = s.replace("{", "").replace("}", "").replace("$", "")
    return re.sub(r"\s+", " ", s)


def book_files(slug):
    """返回 [(kind, order, title, path, raw)]：kind = body / ref。"""
    d = os.path.join(SRC, slug)
    files = []
    for part in ("part1", "part2"):
        pd = os.path.join(d, part)
        if not os.path.isdir(pd):
            continue
        for fn in sorted(os.listdir(pd)):
            if not fn.endswith(".tex"):
                continue
            raw = read(os.path.join(pd, fn))
            m = re.search(r"\\chapter\*?\{([^}]*)\}", raw)
            title = strip_tex(m.group(1)).strip() if m else fn
            is_ref = any(k in title for k in REF_TITLE) or fn == "appendix.tex"
            files.append(("ref" if is_ref else "body", fn, title, raw))
    return files


def chapters_of(files):
    return [(fn, title, raw) for kind, fn, title, raw in files if kind == "body"]


def glossary(raw):
    """从术语表 longtable 抽 (中文, 一句话)。"""
    rows = re.findall(r"^([^&\\\n][^&\n]*?)\s*&\s*([^&\n]*?)\s*&\s*(.+?)\s*\\\\", raw, re.M)
    out = []
    for zh, en, desc in rows:
        zh = strip_tex(zh).strip(" \\")
        if not zh or zh in ("中文", "—") or len(zh) > 24:
            continue
        out.append((zh, strip_tex(desc)))
    return out


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[。！？；])", text) if s.strip()]


def m1(slug, files):
    refs = [raw for kind, fn, title, raw in files if "术语" in title]
    terms = glossary(refs[0]) if refs else []
    body = "\n".join(raw for kind, fn, title, raw in files if kind == "body")
    bare, detail = [], []
    for zh, _ in terms:
        # 跳过章/节标题里的首次出现：那不是定义位置
        pos = -1; start = 0
        while True:
            i = body.find(zh, start)
            if i < 0:
                break
            line_start = body.rfind("\n", 0, i) + 1
            line = body[line_start: body.find("\n", i) if body.find("\n", i) > 0 else len(body)]
            head = line[: i - line_start]
            if ("\\markboth" not in line and "\\caption" not in line
                    and not re.search(r"\\(chapter|section|subsection)\*?\{[^}]*$", head)):
                pos = i
                break
            start = i + len(zh)
        if pos < 0:
            continue
        seg_raw = body[max(0, pos - 100): pos + len(zh) + 200]
        seg = strip_tex(seg_raw)
        tail = seg.split(zh, 1)[-1]
        # 定义判定：本句+下一句内出现定义动词，或紧跟括号英文名
        window = tail[:160]
        if DEF_RE.search(window) or re.match(r"[（(][A-Za-z]", tail):
            continue
        # 「所谓 X」「把 X 称为/定义为」也算
        if re.search(r"(所谓|称为|定义为|叫做)[^。]{0,20}$", seg.split(zh, 1)[0][-40:]):
            continue
        bare.append(zh)
        detail.append({"term": zh, "ctx": seg[:90]})
    n = len(terms)
    return {"n_terms": n, "bare": len(bare), "rate": (len(bare) / n if n else None),
            "detail": detail[:50]}, terms


def m2(files):
    rows, missing, dangling = [], 0, []
    for fn, title, raw in chapters_of(files):
        text = strip_tex(raw)
        has = {
            "引言": bool(re.search(r"\\chapter[^}]*\}[\s\S]{0,400}?[^\s]", raw)),
            "节": len(re.findall(r"\\section\{", raw)) >= 3,
            "keypoint": "\\begin{keypoint}" in raw,
            "算例": ("算例" in text) or ("\\begin{example}" in raw),
            "深入": ("深入" in text) or ("讨论" in text),
            "常见误解": "误解" in text,
            "练习": "练习" in text,
        }
        miss = [k for k, v in has.items() if not v]
        missing += len(miss)
        kp = re.search(r"\\begin\{keypoint\}([\s\S]*?)\\end\{keypoint\}", raw)
        if kp:
            kp_text = strip_tex(kp.group(1))
            body_wo = strip_tex(re.sub(r"\\begin\{keypoint\}[\s\S]*?\\end\{keypoint\}", "", raw))
            for line in [x for x in kp_text.split("。") if len(x) > 12]:
                words = [w for w in re.findall(r"[\u4e00-\u9fff]{3,}", line)][:6]
                if words and not any(w in body_wo for w in words):
                    dangling.append({"ch": title, "sentence": line[:80]})
        rows.append({"chapter": title, "file": fn, "missing": miss})
    return {"chapters": len(rows), "missing_total": missing, "rows": rows,
            "dangling": len(dangling), "dangling_detail": dangling[:20]}


def m3(files):
    chs = chapters_of(files)
    total, bad = 0, []
    for i, (fn, title, raw) in enumerate(chs, 1):
        text = strip_tex(raw)
        for m in re.finditer(r"第\s*(\d+)\s*章", text):
            tgt = int(m.group(1))
            total += 1
            if tgt <= i:
                continue
            pre = text[max(0, m.start() - 14): m.start()]
            if re.search(r"(将在|后文|后面|下一章|后续|以后|待到|留待)", pre):
                continue
            bad.append({"ch": title, "ref": f"第{tgt}章", "cur": i, "ctx": text[max(0, m.start()-20): m.end()+20]})
    return {"refs": total, "forward_bad": len(bad), "detail": bad[:50]}


JUDGE = ("笔者", "本书认为", "可以判断", "我们推断", "作者认为", "本书判断")
CITE = ("见", "据", "参考", "引自", "摘自", "文献")


def m5(files, limit=20):
    pool = []
    for fn, title, raw in chapters_of(files):
        for s in sentences(strip_tex(raw)):
            if re.search(r"(1[5-9]\d{2}|20\d{2})\s*年|\d+(\.\d+)?\s*[%％]|《[^》]+》", s) and len(s) > 12:
                pool.append((title, s))
    if not pool:
        return {"sample": 0, "unsourced": 0, "rate": None, "detail": []}
    step = max(1, len(pool) // limit)
    sample = pool[::step][:limit]
    rows, uns = [], 0
    for title, s in sample:
        if any(k in s for k in JUDGE):
            kind = "judgment"
        elif any(k in s for k in CITE) or re.search(r"[（(]\d{4}[）)]", s):
            kind = "cited"
        elif re.search(r"(定理|定义|公式|引理|命题)", s) or re.search(r"(1[5-9]\d{2}|20\d{2})\s*年", s):
            kind = "verified"
        else:
            kind = "unsourced"
            uns += 1
        rows.append({"ch": title, "kind": kind, "sentence": s[:120]})
    return {"sample": len(sample), "unsourced": uns, "rate": uns / len(sample), "detail": rows}


def m4(books, edges_path):
    books = {b["slug"] for b in books}
    edges = []
    if os.path.exists(edges_path):
        edges = json.load(open(edges_path, encoding="utf-8"))["edges"]
    pre = [(e["from"], e["to"]) for e in edges if e["type"] == "pre"]
    adj = {b: [] for b in books}
    indeg = Counter()
    for a, b in pre:
        if a in adj and b in adj:
            adj[a].append(b)
            indeg[b] += 1
    # Tarjan
    idx, low, on, st, scc = {}, {}, set(), [], []
    timer = [0]

    def dfs(v):
        idx[v] = low[v] = timer[0]; timer[0] += 1
        st.append(v); on.add(v)
        for w in adj[v]:
            if w not in idx:
                dfs(w); low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp = []
            while True:
                w = st.pop(); on.discard(w); comp.append(w)
                if w == v:
                    break
            if len(comp) > 1 or v in adj[v]:
                scc.append(comp)

    for b in books:
        if b not in idx:
            dfs(b)
    isolated = [b for b in books if not adj[b] and indeg[b] == 0]
    return {"pre_edges": len(pre), "cycles": len(scc), "scc": scc,
            "isolated": len(isolated), "isolated_list": sorted(isolated)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", action="append")
    a = ap.parse_args()
    bj = json.load(open(os.path.join(ROOT, "data/books.json"), encoding="utf-8"))
    books = bj["books"]
    if a.slug:
        books = [b for b in books if b["slug"] in set(a.slug)]
    os.makedirs(os.path.join(OUT, "原始命中明细"), exist_ok=True)
    result = {"books": {}, "m4": m4(bj["books"], os.path.join(ROOT, "知识链/edges.json"))}
    for b in books:
        slug = b["slug"]
        if not os.path.isdir(os.path.join(SRC, slug)):
            continue
        files = book_files(slug)
        r1, terms = m1(slug, files)
        rec = {"name": b["name"], "M1": r1, "M2": m2(files), "M3": m3(files), "M5": m5(files)}
        result["books"][slug] = rec
        json.dump(rec, open(os.path.join(OUT, "原始命中明细", slug + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"[audit] {slug}: M1 {r1['rate']} M2 缺{rec['M2']['missing_total']} "
              f"悬{rec['M2']['dangling']} M3 倒挂{rec['M3']['forward_bad']} M5 无据{rec['M5']['unsourced']}")
    json.dump(result, open(os.path.join(OUT, "metrics.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"[audit] {len(result['books'])} 册 -> 审计/metrics.json；M4 环 {result['m4']['cycles']}，"
          f"孤立 {result['m4']['isolated']}")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
