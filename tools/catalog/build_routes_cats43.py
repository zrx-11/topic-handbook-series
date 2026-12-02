#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重排三条阅读路线、更新分类表（43 册口径）；保留原 39 册条目与页码。

- 数学线（乙）在测度之后接入 微积分 → 计算科学 → 几何 → 拓扑；
- 技术线（甲）与系统线（丙）各接入计算科学，作为工程求解层的参照；
- 分类表：数学与形式补 微积分、计算科学；新增「数学与空间」一组收 几何、拓扑。
"""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)

paged = json.load(open(os.path.join(CAT, "catalog_paged.json"), encoding="utf-8"))
cat_by_slug = {b["slug"]: b for b in paged["books"]}
manifest = json.load(open(os.path.join(ROOT, "tools", "series_manifest.json"), encoding="utf-8"))
pages_by_slug = {}
for b in manifest:
    key = b.get("slug") or b.get("zip", "").replace("-src.zip", "")
    if key:
        pages_by_slug[key] = b.get("pages", 0)
prereq = {b["slug"]: b for b in json.load(
    open(os.path.join(ROOT, "tools", "prereq", "manifest-前史.json"), encoding="utf-8"))}


def resolve(slug, why):
    if slug in prereq:
        m = prereq[slug]
        return {"slug": slug, "name": m["name"], "why": why, "pages": m["pages"]}
    b = cat_by_slug[slug]
    return {"slug": slug, "name": b["name"], "why": why,
            "pages": pages_by_slug.get(slug, 0)}


ROUTES = [
    {
        "title": "路线甲 · 技术线：从注意力到社会",
        "blurb": "以前史合订本为起点，沿智能架构、模型编排到技术与社会话语的顺序，看技术如何逐层外扩。",
        "entries": [
            ("pre-combined", "先把注意力算子与 Transformer 骨架的十三年读透，作为进入技术主线的起点。"),
            ("pre-cnn", "补视觉通路里卷积核、感受野到注意力接管的脉络。"),
            ("pre-ai", "对照智能问题从感知机到预训练的任务拆分与评测。"),
            ("llm-book", "从架构落到规模驱动的语言智能。"),
            ("agent-book", "看模型如何被编排为可行动的主体。"),
            ("vibe-book", "观察意图驱动下编程方式的演化。"),
            ("oss-book", "理解协作与许可如何支撑技术生产。"),
            ("csci", "工程问题落到模拟与求解时，误差、条件数、稳定性与并行如何被组织。"),
            ("hist-book", "把上述变化放回叙事与证据的长时段。"),
            ("ism-book", "最后看观念标签如何塑造技术社会的话语。"),
        ],
    },
    {
        "title": "路线乙 · 数学线：从证明到形式追问",
        "blurb": "从证明与记号出发，经代价与边界，到逻辑、结构工具、连续数学与空间结构，再到哲学追问，看抽象如何逼近问题本身。",
        "entries": [
            ("pre-math", "从证明与记号出发，建立形式推理的基本语言。"),
            ("pre-algo", "接着看代价、下界与可计算边界，把形式工具接到可行性。"),
            ("sign-book", "从记号与意义的基本关系出发。"),
            ("logic-book", "进入形式化刻画与推理规则。"),
            ("matrix-book", "用结构语言刻画对象之间的关系。"),
            ("prob-book", "处理不确定性下的量化。"),
            ("measure-book", "补足积分与公理化的形式基础。"),
            ("calc", "在积分地基上，用极限、导数与积分处理变化快慢与累积多少。"),
            ("csci", "把连续问题切成有限步，盯住误差、条件数与稳定性。"),
            ("geo", "从公理与变换刻画空间形状，看曲率与不变量如何记账。"),
            ("topo", "抽掉度量，只保留连续性与同调等不变量，回答两个空间何时可分开。"),
            ("method-book", "把形式工具接到经验研究的操作流程。"),
            ("ontology-book", "追问存在者被表示与归类的方式。"),
            ("meta-book", "进入更基本的问题结构。"),
            ("being-book", "直面追问本身的历史。"),
            ("think-book", "回到推理与表征这一认知环节。"),
        ],
    },
    {
        "title": "路线丙 · 系统线：从硬件抽象到整体反馈",
        "blurb": "先补齐工程与模型所需的前置知识，再沿硬件抽象、整机组织到信息、求解与方法的顺序，看系统如何被层层搭建。",
        "entries": [
            ("pre-os", "先看硬件如何被包装成进程、内存与调度的抽象。"),
            ("pre-combined", "把读后续工程与模型手册所需的记号、线代、微积分与浮点基础补齐。"),
            ("cpu-book", "先看算力在器件层面如何被组织。"),
            ("computer-book", "再看整机形态如何把器件连成可运行的机器。"),
            ("arch-book", "理解在取舍之间如何安排指令、存储与层次。"),
            ("sys-book", "进入整体调度、反馈与部件之间的协作。"),
            ("info-book", "把握度量与传递，为后续智能处理打底。"),
            ("csci", "看连续问题如何被离散化、推进并给出误差与稳定性保证，作为工程系统的求解层。"),
            ("science-book", "看经验方法如何支撑检验与学科分工。"),
        ],
    },
]

routes = []
for r in ROUTES:
    entries = [resolve(s, w) for s, w in r["entries"]]
    total_pages = sum(e["pages"] for e in entries)
    routes.append({
        "title": r["title"], "blurb": r["blurb"], "entries": entries,
        "total_books": len(entries), "total_pages": total_pages,
        "est_hours": round(total_pages * 1.5 / 60, 1),
    })

# 分类表：原六类保留；数学与形式补两册，新增「数学与空间」一组
old_cats = json.load(open(os.path.join(CAT, "_work", "categories-39.backup.json"), encoding="utf-8"))["categories"]
by_name = {c["name"]: c for c in old_cats}

math_form = by_name["数学与形式"]
math_form["books"].append({"slug": "calc", "name": "微积分",
                           "positioning": "极限把“变化多快”与“累积多少”接成一套可计算的运算。"})
math_form["books"].append({"slug": "csci", "name": "计算科学",
                           "positioning": "把连续问题切成有限步，并给每一步标出误差与稳定性。"})

space_cat = {"name": "数学与空间",
             "note": "从公理、变换到连续不变量，刻画空间形状、度量与拓扑结构。",
             "books": [
                 {"slug": "geo", "name": "几何",
                  "positioning": "给“同一个图形”定口径：公理、变换与曲率各自记账。"},
                 {"slug": "topo", "name": "拓扑",
                  "positioning": "只保留连续性与不变量，回答“什么能把两个空间分开”。"},
             ]}

# 插入位置：紧跟数学与形式之后
categories = []
for c in old_cats:
    categories.append(c)
    if c["name"] == "数学与形式":
        categories.append(space_cat)

json.dump({"routes": routes}, open(os.path.join(CAT, "routes.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
json.dump({"categories": categories}, open(os.path.join(CAT, "categories.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

for r in routes:
    print(r["title"], r["total_books"], "册", r["total_pages"], "页", r["est_hours"], "小时")
print("categories:", [(c["name"], len(c["books"])) for c in categories])

# 悬挂引用检查：路线 / 分类表引用的 slug 必须在目录册内
known = set(cat_by_slug) | set(prereq)
for r in routes:
    for e in r["entries"]:
        assert e["slug"] in known, f"悬挂路线引用: {e['slug']}"
for c in categories:
    for b in c["books"]:
        assert b["slug"] in known, f"悬挂分类引用: {b['slug']}"
print("悬挂引用检查通过")
