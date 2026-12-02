#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成六类分类表、三条阅读路线、概念索引数据（不含页码）。"""
import json, os, re, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
catalog = json.load(open(os.path.join(CAT, "catalog.json"), encoding="utf-8"))
manifest = json.load(open(os.path.join(ROOT, "tools", "series_manifest.json"), encoding="utf-8"))
pages_by_slug = {b["zip"].replace("-src.zip", ""): b["pages"] for b in manifest}

BOOKS = {b["slug"]: b for b in catalog["books"]}

CATEGORY_ORDER = ["语言与符号", "计算与机器", "数学与形式", "科学与方法", "哲学与存在", "智能与技术社会"]
CATEGORY_NOTE = {
    "语言与符号": "处理记号如何承载意义、如何被形式化与检索。",
    "计算与机器": "处理信息从器件、结构到系统的实现与组织方式。",
    "数学与形式": "处理刻画结构、不确定性与近似的形式工具。",
    "科学与方法": "处理经验知识的获取、检验与学科分工。",
    "哲学与存在": "处理对存在、思维与生成之误的追问。",
    "智能与技术社会": "处理智能系统的工程形态及其社会协作背景。",
}

# ---------- 六类分类表 ----------
categories = []
for cat in CATEGORY_ORDER:
    members = [b for b in catalog["books"] if b["category"] == cat]
    categories.append({
        "name": cat,
        "note": CATEGORY_NOTE[cat],
        "books": [{"slug": b["slug"], "name": b["name"], "positioning": b["positioning"]} for b in members],
    })

# ---------- 阅读路线 ----------
ROUTES = [
    {
        "title": "路线甲 · 从机器到社会",
        "blurb": "沿器件、整机、系统到智能与社会话语的顺序，看技术如何逐层外扩。",
        "entries": [
            ("cpu-book", "先看算力在器件层面如何被组织。"),
            ("computer-book", "再看整机形态如何把器件连成可运行的机器。"),
            ("arch-book", "理解在取舍之间如何安排指令、存储与层次。"),
            ("sys-book", "进入整体调度、反馈与部件之间的协作。"),
            ("info-book", "把握度量与传递，为后续智能处理打底。"),
            ("llm-book", "从机器走向规模驱动的语言智能。"),
            ("agent-book", "看模型如何被编排为可行动的主体。"),
            ("vibe-book", "观察意图驱动下编程方式的演化。"),
            ("oss-book", "理解协作与许可如何支撑技术生产。"),
            ("hist-book", "把上述变化放回叙事与证据的长时段。"),
            ("ism-book", "最后看观念标签如何塑造技术社会的话语。"),
        ],
    },
    {
        "title": "路线乙 · 从形式到存在",
        "blurb": "沿记号、逻辑、形式工具到哲学追问的顺序，看抽象如何逼近问题本身。",
        "entries": [
            ("sign-book", "从记号与意义的基本关系出发。"),
            ("logic-book", "进入形式化刻画与推理规则。"),
            ("matrix-book", "用结构语言刻画对象之间的关系。"),
            ("prob-book", "处理不确定性下的量化。"),
            ("measure-book", "补足积分与公理化的形式基础。"),
            ("method-book", "把形式工具接到经验研究的操作流程。"),
            ("ontology-book", "追问存在者被表示与归类的方式。"),
            ("meta-book", "进入更基本的问题结构。"),
            ("being-book", "直面追问本身的历史。"),
            ("think-book", "回到推理与表征这一认知环节。"),
        ],
    },
    {
        "title": "路线丙 · 最短入门",
        "blurb": "六类各取一册主线，用最少篇幅了解系列的覆盖面。",
        "entries": [
            ("lang-book", "语言与符号类入口，看抽象如何换控制。"),
            ("cpu-book", "计算与机器类入口，看算力如何落地。"),
            ("matrix-book", "数学与形式类入口，看结构如何被表示。"),
            ("science-book", "科学与方法类入口，看方法如何支撑检验。"),
            ("being-book", "哲学与存在类入口，看追问如何展开。"),
            ("llm-book", "智能与技术社会类入口，看规模智能的形态。"),
        ],
    },
]

routes = []
for r in ROUTES:
    entries = []
    total_pages = 0
    for slug, why in r["entries"]:
        b = BOOKS[slug]
        pages = pages_by_slug.get(slug, 0)
        total_pages += pages
        entries.append({"slug": slug, "name": b["name"], "why": why, "pages": pages})
    routes.append({
        "title": r["title"],
        "blurb": r["blurb"],
        "entries": entries,
        "total_books": len(entries),
        "total_pages": total_pages,
        "est_hours": round(total_pages * 1.5 / 60, 1),
    })

# ---------- 概念索引 ----------
CJK = re.compile(r"[一-鿿]")

def glossary_terms(slug):
    """从两部附录术语表抽取候选中文术语。"""
    base = os.path.join(ROOT, "clean-src", slug)
    terms = []
    for part in ("part1", "part2"):
        ap = os.path.join(base, part, "appendix.tex")
        if not os.path.exists(ap):
            continue
        s = open(ap, encoding="utf-8").read()
        # 定位术语表章
        for m in re.finditer(r"\\chapter\{([^}]*术语表[^}]*)\}", s):
            block = s[m.end():]
            nxt = re.search(r"\\chapter\{", block)
            if nxt:
                block = block[:nxt.start()]
            for line in block.splitlines():
                line = line.strip()
                if not line.endswith("\\\\"):
                    continue
                if "&" not in line:
                    continue
                col0 = line.split("&")[0].strip().rstrip("\\").strip()
                if "$" in col0:  # 含数学符号的术语不进索引，避免清洗残留
                    continue
                col0 = col0.replace("**", "").strip()
                # 取首尾均为 CJK/字母数字的片段，去掉边缘残留符号
                mm = re.search(r"[一-鿿A-Za-z0-9][一-鿿A-Za-z0-9·\-]*[一-鿿A-Za-z0-9]|[一-鿿]", col0)
                col0 = mm.group(0) if mm else ""
                if col0 and CJK.search(col0):
                    terms.append(col0)
    # 去重保序
    seen = set()
    out = []
    for t in terms:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def body_chapters(slug):
    """返回常规章（排除附录）：[{part, ordinal, title, file}]。"""
    base = os.path.join(ROOT, "clean-src", slug)
    chapters = []
    ordinal = 0
    for pi, part in enumerate(("part1", "part2")):
        for b in BOOKS[slug]["parts"][pi]["chapters"]:
            if b["is_appendix"]:
                continue
            ordinal += 1
            fp = os.path.join(base, b["file"])
            chapters.append({"part": "第一部" if pi == 0 else "第二部",
                             "ordinal": ordinal, "title": b["title"], "file": fp})
    return chapters


concepts = []
for b in catalog["books"]:
    slug = b["slug"]
    chapters = body_chapters(slug)
    chap_text = []
    for c in chapters:
        txt = open(c["file"], encoding="utf-8").read() if os.path.exists(c["file"]) else ""
        chap_text.append((c, txt))
    picked = []
    used = set()
    for term in glossary_terms(slug):
        if len(term) < 2 or term in used:
            continue
        if "$" in term or "{" in term or "}" in term:
            continue
        hit = None
        for c, txt in chap_text:
            if term in txt:
                hit = c
                break
        if hit is None:
            continue
        used.add(term)
        picked.append({"term": term, "slug": slug, "book": b["name"],
                       "part": hit["part"], "chapter_no": hit["ordinal"],
                       "chapter_title": hit["title"]})
        if len(picked) >= 6:
            break
    concepts.extend(picked)

# 拼音排序
from pypinyin import lazy_pinyin
def keyfn(c):
    return "".join(lazy_pinyin(c["term"]))
concepts.sort(key=keyfn)

json.dump({"categories": categories}, open(os.path.join(CAT, "categories.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"routes": routes}, open(os.path.join(CAT, "routes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"concepts": concepts}, open(os.path.join(CAT, "concepts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("categories:", [(c["name"], len(c["books"])) for c in categories])
print("routes:", [(r["title"], r["total_books"], r["total_pages"]) for r in routes])
print("concepts:", len(concepts))
per = {}
for c in concepts:
    per[c["slug"]] = per.get(c["slug"], 0) + 1
print("per-book min/max:", min(per.values()), max(per.values()))
missing = [b["slug"] for b in catalog["books"] if per.get(b["slug"], 0) == 0]
print("books with no concept:", missing)
