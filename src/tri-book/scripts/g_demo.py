# -*- coding: utf-8 -*-
# 附录 G 演示脚本合集（合成数据，无真实机构信息）
import random
import statistics

# ---- G1 三种形态任务分类 ----
def classify(task):
    purpose = task.get("purpose")
    return {"truth": "理", "utility": "工", "meaning": "文"}[purpose]

tasks = [
    {"name": "测量材料强度分布", "purpose": "truth"},
    {"name": "设计降噪屏障方案", "purpose": "utility"},
    {"name": "解读历史文本语境", "purpose": "meaning"},
]
for t in tasks:
    print(t["name"], "->", classify(t))

# ---- G2 指标错配合成数据演示（pandas + matplotlib） ----
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(7)
rows = []
forms = ["理", "工", "文"]
for i in range(12):
    form = forms[i % 3]
    papers = random.randint(0, 6)
    patents = random.randint(0, 3)
    works = random.randint(0, 3)
    expert = random.randint(40, 95)  # 同行定性评分（合成）
    rows.append(dict(id=i + 1, form=form, papers=papers,
                      patents=patents, works=works, expert=expert))
df = pd.DataFrame(rows)
# 论文计数口径（只看 papers）
df["paper_only"] = df["papers"]
# 多形态口径：三类产出各计 1 分，再加专家分标准化
df["balanced"] = (df["papers"] + df["patents"] + df["works"]) * 10 + df["expert"]
df["rank_paper"] = df["paper_only"].rank(ascending=False).astype(int)
df["rank_balanced"] = df["balanced"].rank(ascending=False).astype(int)
df["rank_gap"] = df["rank_paper"] - df["rank_balanced"]

print("\n按形态平均排名差（论文口径 - 综合口径）:")
print(df.groupby("form")["rank_gap"].mean().round(2).to_string())
print("\n排名差最大的三项:")
print(df.reindex(df["rank_gap"].abs().sort_values(ascending=False).index)
        .head(3)[["id", "form", "papers", "patents", "works", "rank_gap"]]
        .to_string(index=False))

fig, ax = plt.subplots(figsize=(6.2, 3.2))
for form, color in zip(forms, ["#1B3A57", "#8C4B2F", "#5A6169"]):
    sub = df[df["form"] == form]
    ax.scatter(sub["paper_only"], sub["expert"], label=form, color=color)
ax.set_xlabel("paper count (synthetic)")
ax.set_ylabel("expert score (synthetic)")
ax.legend()
fig.tight_layout()
fig.savefig("g_mismatch.png", dpi=120)
print("\nfigure saved: g_mismatch.png")

# ---- G3 评审流转环节计数 ----
stages = ["投稿", "送审", "意见返回", "修订答复", "发表归档"]
print("\n评审环节数:", len(stages))

# ---- G4 培养周期对照（一般机制，单位：学期） ----
paths = {"学位路径": (8, 12), "学徒路径": (6, 10), "执照路径": (7, 12)}
for name, (lo, hi) in paths.items():
    print(f"{name}: {lo}-{hi} 学期（机制对照，非具体规定）")

# ---- G5 跨学科课题归属判定 ----
def owner(problem):
    tags = problem["forms"]
    return "联合评审" if len(tags) > 1 else tags[0]

p = {"name": "材料降解与公众接受", "forms": ["理", "工", "文"]}
print("\n课题归属:", p["name"], "->", owner(p))

# ---- G6 串联可靠度 ----
R = [0.995, 0.990, 0.997]
rel = 1.0
for r in R:
    rel *= r
print("\n串联可靠度:", round(rel, 4))

# ---- G7 自动化开放程度定性分级 ----
level = {"理": ["数据整理", "问题提出"], "工": ["样板代码", "取舍负责"],
         "文": ["资料汇编", "价值权衡"]}
for form, (easy, hard) in level.items():
    print(f"{form}: 易辅助={easy} 仍需人={hard}")
