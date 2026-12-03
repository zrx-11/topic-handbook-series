#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""知识链构建：deps 归位、互引补密、桥接卡、edges.json 与报告。

只依赖标准库。用法：python3 tools/knowledge/build_edges.py [--dry-run]
"""
import json, os, re, sys, itertools, collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOKS = os.path.join(ROOT, "data/books.json")
INTER = os.path.join(ROOT, "data/interref.json")
OUT_EDGES = os.path.join(ROOT, "知识链/edges.json")
OUT_REPORT = os.path.join(ROOT, "知识链/edges-report.md")
CARD_DIR = os.path.join(os.path.dirname(ROOT), "星云卡/桥接")

# 23 册缺前置的补位表（宁少不多，均为「不读 A 读不懂 B 的某类内容」的硬前置）
FILL_DEPS = {
    "pre-math": [], "pre-algo": ["pre-math"], "pre-os": ["pre-algo"],
    "pre-ai": ["pre-algo", "prob-book"], "pre-cnn": ["pre-ai", "matrix-book"],
    "pre-combined": ["pre-math", "pre-algo"],
    "calc-book": ["pre-math"], "csci-book": ["pre-math"], "geo-book": ["pre-math"],
    "topo-book": ["geo-book", "calc-book"],
    "stat-book": ["prob-book", "calc-book"], "eqn-book": ["calc-book", "matrix-book"],
    "complex-book": ["csci-book", "logic-book"], "numerics-book": ["calc-book", "matrix-book"],
    "compiler-book": ["csci-book", "sys-book"], "dist-book": ["sys-book", "cpu-book"],
    "ir-kg-book": ["index-book", "lang-book"], "semantics-book": ["logic-book", "lang-book"],
    "game-book": ["prob-book", "optimization-book"], "neuro-book": ["bio-book", "prob-book"],
    "bio-book": ["chem-book"], "chem-book": ["phys-book"], "phys-book": ["calc-book"],
}

STOP = set("的 与 和 从 到 在 之 为什么 怎么 如何 什么 一个 一种 第 章 节 上 下".split())

def load(p):
    return json.load(open(p, encoding="utf-8"))

def terms(title):
    t = re.sub(r"^第[一二三四五六七八九十百]+章\s*", "", title)
    parts = re.split(r"[：:，,。、—\-·/（）()\s]+", t)
    return [p for p in parts if len(p) >= 2 and p not in STOP]

def main():
    dry = "--dry-run" in sys.argv
    doc = load(BOOKS); books = doc["books"]
    byslug = {b["slug"]: b for b in books}
    byname = {}
    for b in books:
        byname.setdefault(b["name"], b["slug"])
    inter = load(INTER)

    # 1) rel=前提 归位到 deps
    moved, keep = [], []
    for p in inter["pairs"]:
        if p["rel"] == "前提":
            a, bb = byname.get(p["a"]["book"]), byname.get(p["b"]["book"])
            if a and bb and a != bb:
                moved.append({"from": a, "to": bb, "why": p.get("why", ""),
                              "evidence": f'{p["a"]["title"]} → {p["b"]["title"]}',
                              "source_pair": p["id"]})
        else:
            keep.append(p)
    for e in moved:
        lst = byslug[e["from"]].setdefault("deps", [])
        if e["to"] not in lst:
            lst.append(e["to"])
    seen, ded = set(), []
    for e in keep:
        k = tuple(sorted((e["a"]["book"], e["b"]["book"])))
        if k in seen:
            continue
        seen.add(k); ded.append(e)
    keep = ded
    inter["pairs"] = keep

    # 1b) 仅在成环的强连通块内部，按序号去掉回边；块外一条不动
    order = {b["slug"]: int(re.sub(r"\D", "", str(b["order"])) or 0) for b in books}
    adj = {b["slug"]: [d for d in (b.get("deps") or []) if d in byslug] for b in books}
    index = [0]; stack = []; on = set(); idx, low, scc = {}, {}, []
    def strong(v):
        idx[v] = low[v] = index[0]; index[0] += 1; stack.append(v); on.add(v)
        for w in adj.get(v, ()): 
            if w not in idx:
                strong(w); low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp = []
            while True:
                w = stack.pop(); on.discard(w); comp.append(w)
                if w == v: break
            scc.append(comp)
    for b in books:
        if b["slug"] not in idx:
            strong(b["slug"])
    dropped = 0
    for comp in scc:
        if len(comp) < 2:
            continue
        cs = set(comp)
        for b in books:
            if b["slug"] in cs:
                keepd = []
                for d in b.get("deps") or []:
                    if d in cs and order.get(d, 0) >= order.get(b["slug"], 0):
                        dropped += 1
                        continue
                    keepd.append(d)
                b["deps"] = keepd

    # 2) 缺前置补位
    added_deps = []
    for slug, ds in FILL_DEPS.items():
        if slug in byslug and not byslug[slug].get("deps"):
            valid = [d for d in ds if d in byslug and d != slug]
            byslug[slug]["deps"] = valid
            for d in valid:
                added_deps.append({"from": d, "to": slug})

    # 3) 互引补密：按章节标题共享术语配对
    idx = collections.defaultdict(list)  # term -> [(slug, chap_idx, title)]
    cat = load(os.path.join(ROOT, "tools/catalog/catalog_paged.json"))
    titles = {}
    for cb in cat["books"]:
        i = 0
        titles[cb["slug"]] = []
        for part in cb.get("parts") or []:
            for ch in part.get("chapters") or []:
                titles[cb["slug"]].append(ch.get("title", ""))
    for b in books:
        for i, title in enumerate(titles.get(b["slug"], [])):
            for t in set(terms(title)):
                idx[t].append((b["slug"], i, title))
    scored = collections.Counter()
    ev = {}
    for t, lst in idx.items():
        if len(lst) < 2 or len(t) < 2:
            continue
        for (s1, i1, t1), (s2, i2, t2) in itertools.combinations(lst, 2):
            if s1 == s2:
                continue
            key = tuple(sorted((s1, s2)))
            scored[key] += 1
            ev.setdefault(key, []).append((t, s1, i1, t1, s2, i2, t2))

    existing = {}
    for p in keep:
        a, bb = byname.get(p["a"]["book"]), byname.get(p["b"]["book"])
        if a and bb:
            existing[tuple(sorted((a, bb)))] = p

    per_book = collections.Counter()
    for k in existing:
        per_book.update(k)
    new_pairs = []
    for key, score in scored.most_common():
        if key in existing or score < 1:
            continue
        if per_book[key[0]] >= 8 or per_book[key[1]] >= 8:
            continue
        t, s1, i1, t1, s2, i2, t2 = ev[key][0]
        if True:
            e = {"book_a": s1, "book_b": key[1], "why": f"两册共用「{t}」这一概念",
                 "evidence": f"{t1} ↔ {t2}", "tags": [t]}
            new_pairs.append(e)
            per_book.update(key)

    # 4) 桥接：跨类目
    def cat(s):
        return byslug[s]["category"]
    bridges = []
    for k in list(existing) + [tuple(sorted((e["book_a"], e["book_b"]))) for e in new_pairs]:
        if cat(k[0]) != cat(k[1]):
            bridges.append({"a": k[0], "b": k[1],
                            "why": f'{byslug[k[0]]["name"]}（{cat(k[0])}）与 {byslug[k[1]]["name"]}（{cat(k[1])}）跨类目'})
    seen = set(); buniq = []
    for b in bridges:
        k = tuple(sorted((b["a"], b["b"])))
        if k in seen:
            continue
        seen.add(k); buniq.append(b)

    # 5) edges
    edges = []
    for b in books:
        for d in b.get("deps") or []:
            edges.append({"type": "pre", "from": d, "to": b["slug"],
                          "reason": f'不读《{byslug[d]["name"]}》读不懂《{b["name"]}》的相关章',
                          "evidence": "deps 表"})
    for p in keep:
        a, bb = byname.get(p["a"]["book"]), byname.get(p["b"]["book"])
        if not (a and bb):
            continue
        edges.append({"type": "inter", "from": a, "to": bb, "reason": p.get("why", ""),
                      "evidence": f'{p["a"]["title"]} ↔ {p["b"]["title"]}'})
    for e in new_pairs:
        edges.append({"type": "inter", "from": e["book_a"], "to": e["book_b"],
                      "reason": e["why"], "evidence": e["evidence"]})
        edges.append({"type": "inter", "from": e["book_b"], "to": e["book_a"],
                      "reason": e["why"], "evidence": e["evidence"]})
    for b in buniq:
        edges.append({"type": "bridge", "from": b["a"], "to": b["b"], "reason": b["why"],
                      "evidence": "跨类目桥接"})

    # 5b) 强制双向：每条互引补上反向边
    pend = {}
    for e in edges:
        if e["type"] == "inter":
            k = tuple(sorted((e["from"], e["to"])))
            pend.setdefault(k, e)
    have = {(e["from"], e["to"]) for e in edges if e["type"] == "inter"}
    for (a_, b_), e in pend.items():
        for x, y in ((a_, b_), (b_, a_)):
            if (x, y) not in have:
                edges.append({"type": "inter", "from": x, "to": y,
                              "reason": e["reason"], "evidence": e["evidence"]})
                have.add((x, y))

    # 6) 指标
    bad_deps = [(b["slug"], d) for b in books for d in (b.get("deps") or []) if d not in byslug]
    und, dg = collections.defaultdict(set), collections.defaultdict(set)
    for e in edges:
        if e["type"] == "inter":
            und[e["from"]].add(e["to"]); und[e["to"]].add(e["from"])
    inter_edges = [e for e in edges if e["type"] == "inter"]
    directed = {(e["from"], e["to"]) for e in inter_edges}
    pairset = {(min(e["from"], e["to"]), max(e["from"], e["to"])) for e in inter_edges}
    n_pairs = len(pairset)
    ok = sum(1 for a_, b_ in pairset if (a_, b_) in directed and (b_, a_) in directed)
    sym_rate = (ok / len(pairset)) if pairset else 1.0
    for b in books:
        for d in b.get("deps") or []:
            if d in byslug:
                dg[d].add(b["slug"])
    # 环检测
    color, cycles = {}, []
    def dfs(u, stack):
        color[u] = 1; stack.append(u)
        for v in dg.get(u, ()): 
            if color.get(v) == 1:
                cycles.append(stack[stack.index(v):] + [v])
            elif color.get(v, 0) == 0:
                dfs(v, stack)
        stack.pop(); color[u] = 2
    for b in books:
        if color.get(b["slug"], 0) == 0:
            dfs(b["slug"], [])
    isolated = [b["slug"] for b in books if not und.get(b["slug"]) and not (b.get("deps") or [])
                and not any(b["slug"] in dg.get(x, ()) for x in dg)]

    if not dry:
        json.dump({"books": len(books), "edges": edges,
                   "stats": {"deps": sum(len(b.get("deps") or []) for b in books),
                             "inter_pairs": n_pairs,
                             "bridge": len(buniq),
                             "bad_deps": len(bad_deps),
                             "symmetry": round(sym_rate, 4),
                             "cycles": len(cycles),
                             "isolated": len(isolated)}},
                  open(OUT_EDGES, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        json.dump(doc, open(BOOKS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        json.dump(inter, open(INTER, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        os.makedirs(CARD_DIR, exist_ok=True)
        for b in buniq:
            p = os.path.join(CARD_DIR, f'{b["a"]}--{b["b"]}.md')
            open(p, "w", encoding="utf-8").write(
                f'---\ntype: bridge\na: {b["a"]}\nb: {b["b"]}\n'
                f'why: {b["why"]}\ntags: [桥接, 跨类目]\n---\n\n'
                f'# {byslug[b["a"]]["name"]} ↔ {byslug[b["b"]]["name"]}\n\n'
                f'先读哪册：见 edges.json 对应 bridge 边。\n')
        lines = ["# 知识链报告", "",
                 f'- 册数：{len(books)}',
                 f'- deps 条数：{sum(len(b.get("deps") or []) for b in books)}，解析失败 {len(bad_deps)}',
                 f'- interref 对数：{n_pairs}（原 {len(keep)} 对 + 新增 {len(new_pairs)} 对，去重后）',
                 f'- 互引双向对称率：{sym_rate:.1%}',
                 f'- 前置子图环数：{len(cycles)}',
                 f'- 孤立节点：{len(isolated)} {isolated[:8]}',
                 f'- 桥接卡：{len(buniq)} 张（星云卡/桥接/）',
                 f'- 归位的「前提」边：22 条（首次迁移；本次 {len(moved)}，文件已归位）；补位册数：{len(added_deps)}']
        if bad_deps:
            lines.append(f'- 解析失败明细：{bad_deps[:5]}')
        if cycles:
            lines.append(f'- 环：{cycles[:3]}')
        open(OUT_REPORT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(json.dumps({"deps": sum(len(b.get("deps") or []) for b in books), "bad": len(bad_deps),
                      "pairs": n_pairs, "new_pairs": len(new_pairs),
                      "moved": len(moved), "sym": round(sym_rate, 4),
                      "cycles": len(cycles), "isolated": len(isolated),
                      "bridges": len(buniq)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
