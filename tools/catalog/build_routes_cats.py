#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重排三条阅读路线、并入前史六卷分类表；保留正编三十三册条目与页码。"""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)

paged = json.load(open(os.path.join(CAT, "catalog_paged.json"), encoding="utf-8"))
cat_by_slug = {b["slug"]: b for b in paged["books"]}
manifest = json.load(open(os.path.join(ROOT, "tools", "series_manifest.json"), encoding="utf-8"))
pages_by_slug = {b["zip"].replace("-src.zip", ""): b["pages"] for b in manifest}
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
            ("hist-book", "把上述变化放回叙事与证据的长时段。"),
            ("ism-book", "最后看观念标签如何塑造技术社会的话语。"),
        ],
    },
    {
        "title": "路线乙 · 数学线：从证明到形式追问",
        "blurb": "从证明与记号出发，经代价与边界，到逻辑、结构工具与哲学追问，看抽象如何逼近问题本身。",
        "entries": [
            ("pre-math", "从证明与记号出发，建立形式推理的基本语言。"),
            ("pre-algo", "接着看代价、下界与可计算边界，把形式工具接到可行性。"),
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
        "title": "路线丙 · 系统线：从硬件抽象到整体反馈",
        "blurb": "先补齐工程与模型所需的前置知识，再沿硬件抽象、整机组织到信息与方法的顺序，看系统如何被层层搭建。",
        "entries": [
            ("pre-os", "先看硬件如何被包装成进程、内存与调度的抽象。"),
            ("pre-combined", "把读后续工程与模型手册所需的记号、线代、微积分与浮点基础补齐。"),
            ("cpu-book", "先看算力在器件层面如何被组织。"),
            ("computer-book", "再看整机形态如何把器件连成可运行的机器。"),
            ("arch-book", "理解在取舍之间如何安排指令、存储与层次。"),
            ("sys-book", "进入整体调度、反馈与部件之间的协作。"),
            ("info-book", "把握度量与传递，为后续智能处理打底。"),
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

# 分类表：前史六卷单列一节在前，原六类保留
old_cats = json.load(open(os.path.join(CAT, "_work", "categories-33.backup.json"), encoding="utf-8"))["categories"]
pre_books = [{"slug": s, "name": prereq[s]["name"], "positioning": prereq[s]["positioning"]}
             for s in ["pre-math", "pre-algo", "pre-os", "pre-ai", "pre-cnn",
                       "pre-combined"]]
new_cat = {"name": "前史六卷（00-1—00-6）",
           "note": "进入正编三十三册之前的前置脉络：数学、算法、系统、智能、卷积与 Transformer 合订本。",
           "books": pre_books}
categories = [new_cat] + old_cats

json.dump({"routes": routes}, open(os.path.join(CAT, "routes.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
json.dump({"categories": categories}, open(os.path.join(CAT, "categories.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

for r in routes:
    print(r["title"], r["total_books"], "册", r["total_pages"], "页", r["est_hours"], "小时")
print("categories:", [(c["name"], len(c["books"])) for c in categories])
