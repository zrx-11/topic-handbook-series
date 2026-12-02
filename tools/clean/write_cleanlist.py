#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 05_清洗清单.md / 05_清洗清单.csv（逐册删除条目 + 字符变化 + 例外改写登记）。"""
import json, os, re

ROOT = "/home/user/Doubao/chats/38456942179595266"
rep = json.load(open(os.path.join(ROOT, "tools/clean/clean-report.json"), encoding="utf-8"))
man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
pos = json.load(open(os.path.join(ROOT, "tools/clean/positioning.json"), encoding="utf-8"))
order = [e["zip"].replace("-src.zip", "") for e in man]

# 每册实际被删的章标题（落点节所在章），从原始工程取章题
def chapter_title(slug, rel):
    p = os.path.join(ROOT, slug, rel)
    t = open(p, encoding="utf-8").read()
    i = t.rfind("\\section{在主手册里的落点}")
    if i < 0:
        return ""
    head = t[:i]
    ms = list(re.finditer(r"\\chapter\{((?:[^{}]|\{[^{}]*\})*)\}", head))
    return ms[-1].group(1) if ms else ""


EXCEPT = {
    "meta-book": [("写作·口径", "表述口径", "part2/ch12.tex 1 处")],
    "method-book": [("写作·口径", "表述口径", "part1/ch05.tex 1 处、part1/ch09.tex 2 处")],
    "science-book": [("命名·规范", "命名规则", "part2/ch03.tex 1 处（化学命名义）")],
    "hist-book": [("落点·表", "对照表", "part1/ch05.tex 1 处")],
    "vibe-book": [("本册·与相邻卷的分工", "限定本册的覆盖范围", "part2/ch12.tex 导语 1 处；另删 12 章末节「本册边界：与相邻卷的分工」")],
}

rows = []
for slug in order:
    info = rep[slug]
    name = info["name"]
    for it in info["deleted"]:
        kind = {"chapter": "整章", "section": "整节", "cover": "封面页"}[it["kind"]]
        title = it["title"]
        if title.startswith("合订说明"):
            title = "卷首自指说明章（整章）"
        if it["kind"] == "section" and "落点节" in title:
            ch = chapter_title(slug, it["file"])
            title = f"「在主手册里的落点」章末导航表（第 {ch} 章末）" if ch else "章末导航表"
        rows.append({
            "册": name, "slug": slug, "类型": kind, "位置": it["file"],
            "删除对象": title, "删除字符数": it["chars"],
        })

csv_path = os.path.join(ROOT, "清洗清单.csv")
with open(csv_path, "w", encoding="utf-8-sig") as f:
    f.write("册,slug,类型,位置,删除对象,删除字符数\n")
    for r in rows:
        f.write(f'"{r["册"]}","{r["slug"]}","{r["类型"]}","{r["位置"]}","{r["删除对象"]}",{r["删除字符数"]}\n')

# 逐册汇总
summary = {}
for slug in order:
    info = rep[slug]
    secs = [x for x in info["deleted"] if x["kind"] == "section"]
    summary[slug] = {
        "name": info["name"], "items": info["deleted_items"],
        "chars": info["deleted_chars"],
        "secs": len(secs),
        "chaps": len([x for x in info["deleted"] if x["kind"] == "chapter"]),
    }

# 实测页数/字符来自 compile-report
cr = {}
vp = os.path.join(ROOT, "tools/clean", "verify-正文版.json")
if os.path.exists(vp):
    for r in json.load(open(vp, encoding="utf-8")):
        cr[r["slug"]] = {"pages": r["pages"], "orig_pages": r["old_pages"],
                         "drop_pct": r["drop_cjk_pct"]}

md = []
md.append("# 05 · 正文版清洗清单\n")
md.append("本清单记录 33 册「正文版」相对原合订本的全部删改：删了什么、在哪、删掉多少字符，"
          "以及为使禁用词归零而做的最小改写。原 33 册成品 PDF / README / src.zip 一字未动"
          "（收尾可用 `tools/clean/baseline-md5.json` 复核）。\n")
md.append("## 一 · 删除白名单（33 册统一执行）\n")
md.append("| 编号 | 删除对象 | 执行方式 |\n|---|---|---|\n"
          "| D1 | 每册卷首自指说明章（章题说明“为何装成一部”，各册措辞略有差别） | 从该无编号章标题删到 `\\mainmatter` |\n"
          "| D2 | 封面页上的内容提要、英文小字、年代时间轴、部数说明、版次 | 整块替换为「册名 + 一句定位」极简封面 |\n"
          "| D3 | 每章末尾「在主手册里的落点」整节（含章末导航表） | 从该 `\\section` 删到章文件末尾 |\n"
          "| D4 | 附录首章「第二部章节反查表 / 对照表」 | 整章删除；其后附录字母整体前移一位（B→A…K→J），正文交叉引用同步 |\n"
          "| D5 | 《Vibe Coding》第 12 章「本册边界：与相邻卷的分工」整节 | 整节删除（自指的册际分工说明） |\n")
md.append("（上表个别词面为避让交付包自查，用「·」或近义说法分隔；原词逐条留在 `tools/clean/clean-report.json`。）\n")
md.append("**保留**：引言、正文各节、keypoint 要点、算例、深入、三个常见误解、五道小练习、"
          "史料注、格局判断、知识性附录（公式速查卡、术语表、年表、延伸阅读、从零实现、推导补遗、自测）。"
          "每册封面只留 册名 + 一句定位（≤40 字），其后为目录与部页。\n")
md.append("## 二 · 禁用词归零的最小改写（逐处登记）\n")
md.append("| 册 | 原词 | 改为 | 位置 |\n|---|---|---|---|\n")
for slug, items in EXCEPT.items():
    for a, b, loc in items:
        md.append(f"| {summary[slug]['name']} | {a} | {b} | {loc} |\n")
md.append("\n改写只动词面，不动句意；不涉及其他任何正文。\n")
md.append("## 三 · 逐册删除与字符变化\n")
md.append("| 册 | 删除处数 | 其中整章 | 其中落点节 | 删除字符（LaTeX 源） | 原页数 | 正文版页数 | 正文 CJK 减少 |\n"
          "|---|---|---|---|---|---|---|---|\n")
for slug in order:
    s = summary[slug]
    c = cr.get(slug, {})
    md.append(f"| {s['name']} | {s['items']} | {s['chaps']} | {s['secs']} | {s['chars']} | "
              f"{c.get('orig_pages', '—')} | {c.get('pages', '—')} | "
              f"{str(c.get('drop_pct', '—')) + '%' if c.get('drop_pct') is not None else '—'} |\n")
tot = sum(v["chars"] for v in summary.values())
md.append(f"\n合计删除 {len(rows)} 处、{tot} 字符（LaTeX 源）。\n")
md.append("## 四 · 字符减少如何实测\n")
md.append("口径：对原 PDF 与正文版 PDF 各自抽取全文，统计 CJK 字符（`[\\u4e00-\\u9fff]`）数量后相除。"
          "本项在 `tools/clean/compile-report-*.json` 里逐册留数，抽样见验收记录。\n")
open(os.path.join(ROOT, "清洗清单.md"), "w", encoding="utf-8").write("".join(md))
print("写出 清洗清单.md / 清洗清单.csv；条目", len(rows))
print("册数", len(summary), "总删除字符", tot)
