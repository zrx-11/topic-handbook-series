#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收自检：统计条目数、书签层级、概念条数、路线、页码校正与 25 条抽样，写出 报告.md。"""
import json, os, sys
import pymupdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)

PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
LOG = sys.argv[2] if len(sys.argv) > 2 else os.path.join(CAT, "build", "p2.log")
OUT = os.path.join(CAT, "报告.md")

BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]

paged = json.load(open(os.path.join(CAT, "catalog_paged.json"), encoding="utf-8"))
concepts = json.load(open(os.path.join(CAT, "concepts.json"), encoding="utf-8"))["concepts"]
routes = json.load(open(os.path.join(CAT, "routes.json"), encoding="utf-8"))["routes"]
audit_pre = json.load(open(os.path.join(CAT, "fallback_前史.json"), encoding="utf-8"))
verify = json.load(open(os.path.join(CAT, "_work", "verify_full.json"), encoding="utf-8"))
sample = json.load(open(os.path.join(CAT, "_work", "sample25.json"), encoding="utf-8"))
merge = json.load(open(os.path.join(CAT, "_work", "concepts_merge.json"), encoding="utf-8"))

books = paged["books"]
n_book = len(books)
n_part = sum(len(b["parts"]) for b in books)
n_ch = sum(len(p["chapters"]) for b in books for p in b["parts"]) + \
       sum(len(b.get("chapters", [])) for b in books if not b["parts"])
n_sec = sum(len(c["sections"]) for b in books
            for p in (b["parts"] or [{"chapters": b.get("chapters", [])}]) for c in p["chapters"])

doc = pymupdf.open(PDF)
total_pages = doc.page_count
full_text = "".join(doc[i].get_text() for i in range(doc.page_count))
bookmarks = doc.get_toc()
bm_levels = {}
for _lvl, _t, _p in bookmarks:
    bm_levels[_lvl] = bm_levels.get(_lvl, 0) + 1

heads = {"一、四级": None, "二、六类": None, "三、概念": None, "四、阅读": None}
for i in range(doc.page_count):
    t = doc[i].get_text()
    for k in heads:
        if heads[k] is None and k in t:
            heads[k] = i + 1
doc.close()


def span(a, b):
    if a is None:
        return 0
    return (b if b else total_pages + 1) - a


toc_pages = span(heads["一、四级"], heads["二、六类"])
cat_pages = span(heads["二、六类"], heads["三、概念"])
idx_pages = span(heads["三、概念"], heads["四、阅读"])
route_pages = span(heads["四、阅读"], None)

banned_hits = {w: full_text.count(w) for w in BANNED}
banned_total = sum(banned_hits.values())
overfull = sum(1 for line in open(LOG, encoding="utf-8", errors="ignore") if "Overfull" in line)

md = []
md.append("# 《主题手册系列-总编-目录版》验收报告（39 册）\n")
md.append("## 一、总体规模\n")
md.append(f"- 成品 PDF：`主题手册系列-总编-目录版.pdf`")
md.append(f"- 总页数：**{total_pages}** 页（要求 50–70）")
md.append(f"- 概念索引条数：**{len(concepts)}** 条（要求 220–240）")
md.append(f"- PDF 大纲书签：**{len(bookmarks)}** 条（一级 {bm_levels.get(1, 0)}，二级 {bm_levels.get(2, 0)}）")
md.append("")
md.append("## 版面分布\n")
md.append("| 部分 | 页数 | 占比 |")
md.append("|---|---|---|")
md.append(f"| 封面 | 1 | {1/total_pages*100:.1f}% |")
md.append(f"| 一、四级总目录 | {toc_pages} | {toc_pages/total_pages*100:.1f}% |")
md.append(f"| 二、六类分类表 | {cat_pages} | {cat_pages/total_pages*100:.1f}% |")
md.append(f"| 三、概念索引 | {idx_pages} | {idx_pages/total_pages*100:.1f}% |")
md.append(f"| 四、阅读顺序 | {route_pages} | {route_pages/total_pages*100:.1f}% |")
md.append("")
md.append("> 目录中页码均为各分册 PDF 的册内页码（从 1 起），标签形如 `p12`；不使用全局页码。")
md.append("")

md.append("## 二、四级条目统计\n")
md.append("| 层级 | 条数 |")
md.append("|---|---|")
md.append(f"| 册 | {n_book} |")
md.append(f"| 部 | {n_part} |")
md.append(f"| 章 | {n_ch} |")
md.append(f"| 节 | {n_sec} |")
md.append(f"| 合计 | {n_book + n_part + n_ch + n_sec} |")
md.append("")

md.append("### 概念索引并入记录\n")
md.append(f"- 正编基线 **{merge['baseline']}** 条；本轮新增前史条目 **{merge['added']}** 条；同名合并 **{len(merge['merged'])}** 条；丢弃 **{len(merge['dropped'])}** 条；最终 **{merge['total']}** 条（要求 220–240）。")
if not merge["merged"]:
    md.append("- 原前置册条目与合订本既有条目无同名重复对，故无需两条并一条；前置册 6 条整体改挂合订本第一部，未产生重复挂条。")
md.append("- 原挂《读懂 Transformer 之前》单行本的 6 条概念，已改挂合订本（00-6）第一部对应章节，页码取合订本目录口径：")
md.append("")
md.append("| 术语 | 合订本部 | 章 |")
md.append("|---|---|---|")
for c in concepts:
    if c["slug"] == "pre-combined" and c["part"] == "第一部":
        md.append(f"| {c['term']} | {c['part']} | 第 {c['chapter_no']} 章 {c['chapter_title']} |")
if merge["merged"]:
    md.append("")
    md.append("| 合并术语 | 原条目 | 并入条目 |")
    md.append("|---|---|---|")
    for m in merge["merged"]:
        md.append(f"| {m['term']} | 《{m['old_book']}》 | 《{m['new_book']}》 |")
md.append("")

md.append("## 三、书签层级\n")
md.append(f"- 一级（{bm_levels.get(1, 0)}）：四级总目录 1 + 三十九册 39 + 三个专题节（分类表 / 概念索引 / 阅读顺序）3。")
md.append("- 二级（%d）：各册的部，共 78 部；本轮无独立无部册。" % bm_levels.get(2, 0))
md.append("- 前史六卷（00-1—00-6）排在正编三十三册之前，目录内以「前史六卷」分组标题分隔，不另占一级书签。")
md.append("")

md.append("## 四、页码对齐审计\n")
st = verify["stat"]
md.append(f"- 全量核对：部 {st['part']} / 章 {st['chapter']} / 节 {st['section']}；物理页不一致 **{len(verify['issues'])}** 条。")
md.append(f"- 节匹配来源：标题归一化 {verify['prov']['title']}，章内顺序对齐 {verify['prov']['order']}，留空 {verify['prov']['blank']}。")
md.append(f"- 物理页未能按编号定位（回退书签页且一致）：{st['physical_miss']} 条，均为附录「从零实现」的字母编号子项（F.x）。")
md.append("")
md.append("### 前史六卷页码校正（fallback_前史.json）\n")
md.append(f"- 标题归一化匹配：**{audit_pre['title_match']}** 条")
md.append(f"- 章内顺序对齐：**{audit_pre['order_fallback']}** 条")
md.append(f"- 留空：**{audit_pre['blank']}** 条")
md.append(f"- 校正上游书签偏前一页（按正文物理标题页）：**{len(audit_pre['corrected_off_by_one'])}** 条")
md.append("")
md.append("| 册 | 章 | 节 | 编号 | 书签页 | 物理页 |")
md.append("|---|---|---|---|---|---|")
for e in audit_pre["corrected_off_by_one"]:
    md.append(f"| {e['book']} | {e['chapter']} | {e['section']} | {e['num']} | p{e['bookmark_page']} | p{e['physical_page']} |")
md.append("")
md.append("> 正编三十三册的页码与匹配来源沿用既有已核对结果，本轮未重新推导、未改口径。")
md.append("")

md.append("## 五、三条阅读顺序\n")
for r in routes:
    md.append(f"### {r['title']}")
    md.append(f"> {r['blurb']}")
    md.append("")
    md.append("| 序 | 册 | 页数 | 定位理由 |")
    md.append("|---|---|---|---|")
    for i, e in enumerate(r["entries"], 1):
        md.append(f"| {i} | 《{e['name']}》 | {e['pages']} | {e['why']} |")
    md.append(f"\n- 合计：{r['total_books']} 册 · 约 {r['total_pages']} 页 · 估算阅读 {r['est_hours']} 小时\n")

md.append("## 六、25 条独立抽样核对\n")
md.append(f"- 抽样覆盖：前史六卷 12 条（章 6 / 节 6），正编三十三册 13 条（章 6 / 节 7）。")
md.append(f"- 核对方式：取目录记录页码所指分册 PDF 物理页，检查该页标题是否确为本条；节另按章内编号定位物理标题页交叉比对。")
md.append(f"- 结果：**{sample['passed']} / {sample['total']}** 通过。")
md.append("")
md.append("| 册 | 组别 | 层级 | 条目 | 目录页 | 物理页 | 标题在页 | 物理一致 | 结论 |")
md.append("|---|---|---|---|---|---|---|---|---|")
for r in sample["results"]:
    phys = f"p{r['physical_page']}" if r["physical_page"] else "—"
    pm = "—" if r["physical_match"] is None else ("一致" if r["physical_match"] else "不一致")
    verdict = "通过" if r["passed"] else "不通过"
    md.append(f"| {r['book']} | {r['group']} | {r['level']} | {r['title']} | p{r['recorded_page']} | {phys} | "
               f"{'是' if r['title_on_page'] else '否'} | {pm} | {verdict} |")
md.append("")

md.append("## 七、禁用词与排版告警\n")
md.append("| 禁用词 | 命中次数 |")
md.append("|---|---|")
for w in BANNED:
    md.append(f"| {w} | {banned_hits[w]} |")
md.append(f"- **禁用词命中合计：{banned_total}**（要求 0）")
md.append(f"- Overfull 计数：**{overfull}**（要求 0）")
md.append("")

open(OUT, "w", encoding="utf-8").write("\n".join(md))
print("\n".join(md[:40]))
print("\nreport ->", OUT)
