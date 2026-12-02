#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把前史六卷核心概念并入 concepts.json（基线为正编 198 条备份）。

每条术语必须能在其所挂章节的 clean-src 正文中检索到（probe 为核心检索词）；
章节按 tex 文件 \\chapter{} 标题与目录标题对齐。chapter_no 为非附录章连续序号。

口径变更（39 册）：原《读懂 Transformer 之前》单行本取消独立册，其条目并入
合订本（pre-combined）第一部对应章节；与既有条目重复者合并，不重复挂条。
"""
import json, os, re, glob
from pypinyin import lazy_pinyin

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
SRC = os.path.join(ROOT, "clean-src-prereq")
BACKUP = os.path.join(CAT, "_work", "concepts-33.backup.json")

# (slug, 术语, 检索词 probe, 目标章标题)
CANDIDATES = [
    ("pre-math", "证明", "证明", "记号与语言：把话说得没有歧义"),
    ("pre-math", "量词的顺序", "量词", "记号与语言：把话说得没有歧义"),
    ("pre-math", "等价类", "等价类", "数系：从自然数到复数"),
    ("pre-math", "ε-δ 极限", "ε-δ", "极限与连续：ε-δ 之后"),
    ("pre-math", "可判定性", "可判定", "计算与可判定：数学的边界"),
    ("pre-math", "不完备定理", "不完备", "1931–1936：不完备与不可计算"),
    ("pre-algo", "代价模型", "代价", "记号与代价：先把“多快”说清楚"),
    ("pre-algo", "摊还分析", "摊还", "数据结构：代价长在形状上"),
    ("pre-algo", "算法下界", "下界", "正确性：不变式、交换与下界"),
    ("pre-algo", "复杂度类", "复杂度类", "下界与复杂度类：为什么“更快”有尽头"),
    ("pre-algo", "随机化算法", "随机化", "随机化：用掷骰子换确定性"),
    ("pre-os", "虚拟内存", "虚拟内存", "内存与虚拟地址"),
    ("pre-os", "进程与线程", "线程", "进程与线程"),
    ("pre-os", "调度与公平", "公平", "调度与公平"),
    ("pre-os", "同步与互斥", "同步", "同步与并发"),
    ("pre-os", "隔离与安全", "隔离", "隔离与安全"),
    ("pre-ai", "符号主义", "符号主义", "任务、形式化与可计算"),
    ("pre-ai", "连接主义", "连接主义", "表示：符号、向量与注意力"),
    ("pre-ai", "泛化", "泛化", "统计学习：泛化从哪来"),
    ("pre-ai", "反向传播", "反向传播", "神经网络：反向传播与训练"),
    ("pre-ai", "搜索与规划", "规划", "搜索、规划与决策"),
    ("pre-cnn", "感受野", "感受野", "信号与系统：步幅就是下采样"),
    ("pre-cnn", "卷积核", "卷积核", "记号：先把形状说清楚"),
    ("pre-cnn", "池化", "池化", "概率与统计：池化、softmax 与批归一化"),
    ("pre-cnn", "步幅", "步幅", "信号与系统：步幅就是下采样"),
    ("pre-cnn", "残差连接", "残差", "2015：批归一化与残差网络"),
    # 原前置册条目 -> 合订本第一部对应章
    ("pre-combined", "前置知识", "记号", "记号：怎么把公式读成话"),
    ("pre-combined", "交叉熵", "交叉熵", "概率与信息论：为什么训练目标是交叉熵"),
    ("pre-combined", "自动微分", "自动微分", "深度学习工程基础：张量、广播、自动微分"),
    ("pre-combined", "张量与广播", "广播", "深度学习工程基础：张量、广播、自动微分"),
    ("pre-combined", "数值稳定", "数值稳定", "数值稳定与复杂度：两条工程硬约束"),
    ("pre-combined", "浮点表示", "浮点", "计算机基础：算力、内存、浮点"),
    ("pre-combined", "注意力机制", "注意力", "2017：把循环删掉"),
    ("pre-combined", "多头注意力", "多头", "2017：把循环删掉"),
    ("pre-combined", "位置编码", "位置编码", "2017：把循环删掉"),
    ("pre-combined", "缩放点积", "缩放点积", "2017：把循环删掉"),
    ("pre-combined", "前馈网络", "前馈", "2017：把循环删掉"),
    ("pre-combined", "稀疏注意力", "稀疏注意力", "2020–2022：规模与效率的两条战线"),
]

CHAP_RE = re.compile(r"\\chapter\{([^}]*)\}")


def norm(s):
    if not s:
        return ""
    s = s.replace("--", "–")
    s = re.sub(r"[–—\-]", "", s)
    return re.sub(r"\s+", "", s)


def load_chap_files(slug):
    """返回 {目录章标题(norm): 正文文本}，按 tex \\chapter 标题对齐。"""
    base = os.path.join(SRC, slug)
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
    for slug, term, probe, chap_title in CANDIDATES:
        book = books[slug]
        # 目录非附录章，带序号与部标签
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

        texts = load_chap_files(slug)
        body = texts.get(norm(chap_title))
        if body is None or probe not in body:
            # 全册检索 probe，定位到含该词的章
            alt = next((t for t, x in texts.items() if probe in x), None)
            if alt is None:
                dropped.append((slug, term, "正文未检索到: " + probe)); continue
            target = next((c for c in chapters if norm(c["title"]) == alt), target)
            body = texts[alt]
        if norm(term) in existing:
            # 与既有条目重复：合并，不重复挂条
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
              open(os.path.join(CAT, "_work", "concepts_merge.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("added:", len(added), "merged:", len(merged), "total:", len(concepts))
    for d in dropped:
        print("  drop:", d)
    for a in added:
        print(" +", a["book"], a["part"], "第", a["chapter_no"], "章", a["chapter_title"][:18], "|", a["term"])


if __name__ == "__main__":
    main()
