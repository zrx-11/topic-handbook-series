#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 data/books.json + data/interref.json + 知识链/edges.json 生成知识链图。

产出：知识链/dag.json（节点 + 三类边 + 统计）、知识链/graph.html（自包含 SVG）。
只依赖 Python3 标准库。
"""
import json, math, os, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "知识链")
GROUP_COLOR = {"数学": "#2563eb", "计算": "#7c3aed", "科学": "#059669",
               "哲学": "#d97706", "社会": "#dc2626", "工程": "#0891b2"}


def load(p):
    return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))


def main():
    books = load("data/books.json")["books"]
    nodes = {b["slug"]: {"slug": b["slug"], "name": b["name"], "no": b.get("no"),
                         "category": b.get("category", "")} for b in books}
    edges = load("知识链/edges.json")["edges"] if os.path.exists(
        os.path.join(ROOT, "知识链/edges.json")) else []
    stats = Counter(e["type"] for e in edges)
    bad = [e for e in edges if e["from"] not in nodes or e["to"] not in nodes]
    edges = [e for e in edges if e["from"] in nodes and e["to"] in nodes]

    # 布局：按册序排成环形，同类目相邻
    def _no(x):
        d = "".join(c for c in str(x.get("no") or "0") if c.isdigit())
        return int(d or 0)
    items = sorted(nodes.values(), key=_no)
    W, H = 1400, 1000
    cx, cy, r = W / 2, H / 2, 420
    pos = {}
    for i, b in enumerate(items):
        ang = 2 * math.pi * i / max(1, len(items)) - math.pi / 2
        pos[b["slug"]] = (cx + r * math.cos(ang), cy + r * math.sin(ang))

    dag = {"nodes": list(nodes.values()),
           "edges": [{"from": e["from"], "to": e["to"], "type": e["type"],
                      "reason": e.get("reason", ""), "evidence": e.get("evidence", "")} for e in edges],
           "stats": {"node": len(nodes), "pre": stats["pre"], "inter": stats["inter"],
                     "bridge": stats["bridge"], "dropped_unknown_slug": len(bad)}}
    json.dump(dag, open(os.path.join(OUT, "dag.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    color = {"pre": "#f59e0b", "inter": "#94a3b8", "bridge": "#ec4899"}
    parts = []
    for e in edges:
        x1, y1 = pos[e["from"]]
        x2, y2 = pos[e["to"]]
        op = {"pre": 0.75, "inter": 0.25, "bridge": 0.6}[e["type"]]
        wdt = {"pre": 1.4, "inter": 0.7, "bridge": 1.2}[e["type"]]
        parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="{color[e["type"]]}" stroke-opacity="{op}" stroke-width="{wdt}"/>')
    for b in items:
        x, y = pos[b["slug"]]
        c = GROUP_COLOR.get(b["category"], "#475569")
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{c}"/>')
        parts.append(f'<text x="{x + 8:.1f}" y="{y + 4:.1f}" font-size="11" fill="#1e293b">'
                     f'{b["no"]} {b["name"]}</text>')
    legend = "".join(f'<span style="color:{c}">■ {g}</span> ' for g, c in GROUP_COLOR.items())
    html = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<title>知识链 · {len(nodes)} 册</title>
<style>body{{font:14px/1.6 -apple-system,"Noto Sans CJK SC",sans-serif;margin:24px;color:#0f172a}}
svg{{border:1px solid #e2e8f0;border-radius:12px;background:#fff}}</style>
<h1>知识链图谱 · {len(nodes)} 册</h1>
<p>前置 {stats['pre']} · 互引 {stats['inter']} · 桥接 {stats['bridge']}；悬空边 {len(bad)}。
线色：<b style="color:#f59e0b">橙=前置</b> <b style="color:#94a3b8">灰=互引</b>
<b style="color:#ec4899">粉=桥接</b></p>
<p>{legend}</p>
<svg viewBox="0 0 {W} {H}" width="100%">{''.join(parts)}</svg>
</html>"""
    open(os.path.join(OUT, "graph.html"), "w", encoding="utf-8").write(html)
    print(f"[graph] {len(nodes)} 节点 / pre {stats['pre']} inter {stats['inter']} "
          f"bridge {stats['bridge']}；未知 slug 边 {len(bad)} -> 知识链/dag.json, graph.html")


if __name__ == "__main__":
    main()
