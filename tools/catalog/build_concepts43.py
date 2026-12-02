#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 39 册 236 条概念索引基础上，并入新四册（calc/csci/geo/topo）核心概念。

口径与 39 册一致：
- 每条术语必须能在其所挂章节的 clean-src 正文中检索到 probe；
- 章节按 tex \\chapter{} 标题与目录标题对齐；chapter_no 为非附录章连续序号；
- 与既有条目同名者合并，不重复挂条；正文检索不到则丢弃并留痕；四册之外不新增。
"""
import json, os, re, glob
from pypinyin import lazy_pinyin

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
SRC = os.path.join(ROOT, "clean-src")
BACKUP = os.path.join(CAT, "_work", "concepts-39.backup.json")

# (slug, src_slug, 术语, 检索词 probe, 目标章标题)
CANDIDATES = [
    ("calc", "calc-book", "极限", "极限", "极限的直观与量词顺序"),
    ("calc", "calc-book", "导数", "导数", "导数作为变化率与线性化"),
    ("calc", "calc-book", "定积分", "积分", "定积分的分割与累积"),
    ("calc", "calc-book", "微积分基本定理", "基本定理", "微积分基本定理"),
    ("calc", "calc-book", "级数", "级数", "级数与收敛半径"),
    ("calc", "calc-book", "微分方程", "微分方程", "微分方程入门"),
    ("csci", "csci-book", "条件数", "条件数", "误差、条件数与舍入"),
    ("csci", "csci-book", "离散化", "离散化", "离散化、网格与基函数"),
    ("csci", "csci-book", "迭代法", "迭代", "迭代法与 Krylov 子空间"),
    ("csci", "csci-book", "特征值", "特征值", "特征值问题"),
    ("csci", "csci-book", "稳定性", "稳定性", "稳定性、刚性与收敛"),
    ("csci", "csci-book", "并行计算", "并行", "并行、验证与不确定度量化"),
    ("geo", "geo-book", "曲率", "曲率", "曲率与曲面"),
    ("geo", "geo-book", "公理", "公理", "公理、定义与模型"),
    ("geo", "geo-book", "全等", "全等", "全等、相似与面积"),
    ("geo", "geo-book", "圆锥曲线", "圆锥曲线", "圆与圆锥曲线"),
    ("geo", "geo-book", "射影几何", "射影", "射影平面与无穷远元素"),
    ("geo", "geo-book", "非欧几何", "非欧", "非欧几何的两种模型"),
    ("topo", "topo-book", "同调", "同调", "同调群与链复形"),
    ("topo", "topo-book", "同胚", "同胚", "连续与同胚"),
    ("topo", "topo-book", "紧致性", "紧致", "紧致性"),
    ("topo", "topo-book", "连通性", "连通", "连通与道路连通"),
    ("topo", "topo-book", "基本群", "基本群", "基本群"),
    ("topo", "topo-book", "流形", "流形", "流形与坐标卡"),
]

CHAP_RE = re.compile(r"\\chapter\{([^}]*)\}")


def norm(s):
    if not s:
        return ""
    s = s.replace("--", "–")
    s = re.sub(r"[–—\-]", "", s)
    return re.sub(r"\s+", "", s)


def load_chap_files(src_slug):
    base = os.path.join(SRC, src_slug)
    files = sorted(glob.glob(os.path.join(base, "part1", "ch*.tex")) +
                   glob.glob(os.path.join(base, "part2", "ch*.tex")) +
                   glob.glob(os.path.join(base, "ch*.tex")))
    out = {}
    for f in files:
        txt = open(f, encoding="utf-8").read()
        m = CHAP_RE.search(txt)
        if m:
            out[norm(m.group(1))] = txt
    return out


def main():
    paged = json.load(open(os.path.join(CAT, "catalog_paged.json"), encoding="utf-8"))
    books = {b["slug"]: b for b in paged["books"]}
    concepts = json.load(open(BACKUP, encoding="utf-8"))["concepts"]
    existing = {norm(c["term"]) for c in concepts}

    added, dropped, merged = [], [], []
    for slug, src_slug, term, probe, chap_title in CANDIDATES:
        book = books[slug]
        chapters, ordinal = [], 0
        for pi, p in enumerate(book["parts"] if book["parts"] else [{"chapters": book["chapters"]}]):
            plabel = "第一部" if pi == 0 else "第二部"
            for c in p["chapters"]:
                if c["is_appendix"]:
                    continue
                ordinal += 1
                chapters.append({"title": c["title"], "part": plabel, "no": ordinal})
        target = next((c for c in chapters if norm(c["title"]) == norm(chap_title)), None)
        if target is None:
            dropped.append((slug, term, "目录章未找到: " + chap_title)); continue

        texts = load_chap_files(src_slug)
        body = texts.get(norm(chap_title))
        if body is None or probe not in body:
            alt = next((t for t, x in texts.items() if probe in x), None)
            if alt is None:
                dropped.append((slug, term, "正文未检索到: " + probe)); continue
            target = next((c for c in chapters if norm(c["title"]) == alt), target)
            body = texts[alt]
        if norm(term) in existing:
            old = next(c for c in concepts if norm(c["term"]) == norm(term))
            merged.append({"term": term, "old_slug": old["slug"], "old_book": old["book"],
                           "new_slug": slug, "new_book": book["name"], "reason": "同名合并"})
            continue

        added.append({
            "term": term, "slug": slug, "book": book["name"],
            "part": target["part"], "chapter_no": target["no"],
            "chapter_title": target["title"],
        })
        existing.add(norm(term))

    concepts.extend(added)
    concepts.sort(key=lambda c: "".join(lazy_pinyin(c["term"])))
    json.dump({"concepts": concepts},
              open(os.path.join(CAT, "concepts.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump({"baseline": len(concepts) - len(added), "added": len(added),
               "merged": merged, "dropped": dropped, "total": len(concepts)},
              open(os.path.join(CAT, "_work", "concepts_merge43.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("added:", len(added), "merged:", len(merged), "dropped:", len(dropped),
          "total:", len(concepts))
    for d in dropped:
        print("  drop:", d)
    for a in added:
        print(" +", a["book"], a["part"], "第", a["chapter_no"], "章",
              a["chapter_title"][:18], "|", a["term"])


if __name__ == "__main__":
    main()
