#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""正文版清洗：从原始 LaTeX 工程生成 clean-src/<slug>/，只做删减，不改写正文。

删除白名单（33 册统一执行，逐条可审计）：
  D1  main.tex「合订说明」整章（\chapter*{合订说明…} → \mainmatter 之前）
  D2  封面页整块 → 极简封面（册名 + 一句定位），其余版式元素全删
  D3  每章末尾「在主手册里的落点」整节（含落点表）
  D4  part1 附录首章「第二部章节反查表 / 对照表」整章
  D5  vibe-book 第 12 章「本册边界：与相邻卷的分工」整节
改写（最小、逐处登记，只为避开禁用词，不改原意）：
  R1  写作口径 → 表述口径（meta 1 处、method 2 处）
  R2  命名规范 → 命名规则（science 1 处）
  R3  落点表 → 对照表（hist ch05 1 处）
  R4  vibe ch12 导语句「划清本册与相邻卷的分工」→「限定本册的覆盖范围」
连带修复：
  F1  附录字母整体前移一位（附录 B→A … 附录 K→J），正文交叉引用同步
  F2  part2 附录 \setcounter{chapter} 4→3、\theHchapter IIA→IID
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "clean-src")
MAN = json.load(open(os.path.join(ROOT, "tools", "series_manifest.json"), encoding="utf-8"))

LOCATION = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "positioning.json"), encoding="utf-8"))

BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]

MINI_HEAD = r"""% ======================= 封面 =======================
\begin{titlepage}
\thispagestyle{empty}
\vspace*{3.6cm}
\noindent{\sffamily\bfseries\fontsize{34}{44}\selectfont\color{ink}NAME\par}
\vspace{0.9cm}
{\color{rust}\rule{3.2cm}{0.9pt}\par}
\vspace{0.7cm}
\noindent{\sffamily\fontsize{12}{21}\selectfont\color{graytx}POS\par}
\vfill
\noindent{\sffamily\fontsize{8.2}{11}\selectfont\color{graytx}主题手册系列\quad·\quad 正文版\par}
\end{titlepage}
"""


def die(msg):
    print("ERROR:", msg)
    sys.exit(1)


def strip_tail(t):
    """去掉章末落点节"""
    i = t.rfind("\\section{在主手册里的落点}")
    if i < 0:
        return t, False
    return t[:i].rstrip() + "\n", True


def first_chapter(t, name_kw):
    """返回 (start, end) 删除区：首章标题含 name_kw"""
    s = t.find("\\chapter{" + name_kw) if name_kw else -1
    if s < 0:
        # 用正则找首章
        m = re.search(r"\\chapter\{[^}]*反查表\}|\\chapter\{[^}]*对照表\}", t)
        if not m:
            return None
        s = m.start()
    n = t.find("\\chapter{", s + 8)
    return (s, n if n > 0 else len(t))


def shift_letters(t):
    def rep(m):
        L = m.group(1)
        if L == "A":
            return m.group(0)          # A 已随首章删除，正文不引用
        return "附录" + m.group(2) + chr(ord(L) - 1)
    return re.sub(r"附录(\s?)([B-K])", lambda m: "附录" + m.group(1) + chr(ord(m.group(2)) - 1), t)


def main():
    rep = {}
    for e in MAN:
        slug = e["zip"].replace("-src.zip", "")
        src = os.path.join(ROOT, slug)
        dst = os.path.join(OUT, slug)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(
            "*.aux", "*.log", "*.out", "*.toc", "*.bak", "main.pdf", "_tmp.tex", "__pycache__"))
        info = {"slug": slug, "name": e["name"], "deleted": []}

        # ---- D1/D2 main.tex ----
        mt = open(os.path.join(dst, "main.tex"), encoding="utf-8").read()
        # 合订说明
        s = mt.find("\\chapter*{合订说明")
        if s < 0:
            die(f"{slug}: 找不到合订说明")
        # 向前吞掉注释分隔行
        s = mt.rfind("%", 0, s)
        s = mt.rfind("\n", 0, s) + 1
        e2 = mt.find("\\mainmatter")
        if e2 < 0:
            die(f"{slug}: 找不到 mainmatter")
        del_block = mt[s:e2]
        info["deleted"].append({"kind": "chapter", "title": "合订说明（整章）",
                                "chars": len(del_block), "file": "main.tex"})
        mt = mt[:s] + "% （原前置说明章已删）\n" + mt[e2:]
        # 封面
        a = mt.find("\\begin{titlepage}")
        b = mt.find("\\end{titlepage}")
        if a < 0 or b < 0:
            die(f"{slug}: 封面块缺失")
        old = mt[a:b + len("\\end{titlepage}")]
        info["deleted"].append({"kind": "cover", "title": "封面页（内容提要/时间轴/部数说明）",
                                "chars": len(old), "file": "main.tex"})
        pos = LOCATION[slug]
        mini = MINI_HEAD.replace("NAME", e["name"]).replace("POS", pos)
        mt = mt[:a] + mini + mt[b + len("\\end{titlepage}"):]
        open(os.path.join(dst, "main.tex"), "w", encoding="utf-8").write(mt)

        # ---- D3 落点节 + R 改写 ----
        for part in ("part1", "part2"):
            d = os.path.join(dst, part)
            for f in sorted(os.listdir(d)):
                if not f.endswith(".tex"):
                    continue
                p = os.path.join(d, f)
                t = open(p, encoding="utf-8").read()
                orig = t
                t, cut = strip_tail(t)
                if cut:
                    sec = re.search(r"\\section\{在主手册里的落点\}(.{0,120})", orig, re.S)
                    info["deleted"].append({"kind": "section", "title": f"{part}/{f} 落点节",
                                            "chars": len(orig) - len(t), "file": f"{part}/{f}"})
                t = t.replace("写作口径", "表述口径").replace("命名规范", "命名规则").replace("落点表", "对照表")
                if slug == "vibe-book" and part == "part2" and f == "ch12.tex":
                    # D5 删「本册边界：与相邻卷的分工」整节
                    s3 = t.find("\\section{本册边界：与相邻卷的分工}")
                    if s3 > 0:
                        n3 = t.find("\\section{", s3 + 8)
                        if n3 < 0:
                            n3 = t.find("\\end{document}", s3)
                        info["deleted"].append({"kind": "section", "title": "12 章「本册边界：与相邻卷的分工」",
                                                "chars": n3 - s3, "file": f"{part}/{f}"})
                        t = t[:s3] + t[n3:] if n3 > 0 else t[:s3]
                    t = t.replace("列出仍未解决的\n问题，划清本册与相邻卷的分工。", "列出仍未解决的\n问题，并限定本册的覆盖范围。")
                    t = t.replace("划清本册与相邻卷的分工", "限定本册的覆盖范围")
                if t != orig:
                    # F1 字母前移
                    t = shift_letters(t)
                    open(p, "w", encoding="utf-8").write(t)

        # ---- D4 反查表 + F1 字母前移（appendix 内） ----
        ap1 = os.path.join(dst, "part1", "appendix.tex")
        t = open(ap1, encoding="utf-8").read()
        rng = first_chapter(t, "第二部章节")
        if not rng:
            die(f"{slug}: 找不到反查表章")
        s4, e4 = rng
        info["deleted"].append({"kind": "chapter", "title": "附录 A 第二部章节反查表（整章）",
                                "chars": e4 - s4, "file": "part1/appendix.tex"})
        t = t[:s4] + t[e4:]
        t = shift_letters(t)
        open(ap1, "w", encoding="utf-8").write(t)

        # part2/appendix.tex：字母前移 + F2 计数器
        ap2 = os.path.join(dst, "part2", "appendix.tex")
        t = open(ap2, encoding="utf-8").read()
        t = shift_letters(t)
        n1 = sum(1 for l in open(ap1, encoding="utf-8") if l.startswith("\\chapter{"))
        t = t.replace("\\setcounter{chapter}{4}", "\\setcounter{chapter}{%d}" % n1)
        t = t.replace("\\renewcommand{\\theHchapter}{IIA",
                      "\\renewcommand{\\theHchapter}{II" + chr(ord("A") + n1))
        open(ap2, "w", encoding="utf-8").write(t)

        # ---- 剩余禁用词自检 ----
        hits = []
        for rel in ["main.tex", "part1/appendix.tex", "part2/appendix.tex"] + \
                   [f"{p}/{x}" for p in ("part1", "part2") for x in sorted(os.listdir(os.path.join(dst, p))) if x.endswith(".tex")]:
            tt = open(os.path.join(dst, rel), encoding="utf-8").read()
            for w in BANNED:
                if w in tt:
                    hits.append((rel, w, tt.count(w)))
        info["banned_left"] = hits
        info["deleted_chars"] = sum(x["chars"] for x in info["deleted"])
        info["deleted_items"] = len(info["deleted"])
        rep[slug] = info
        print(f"{slug:15s} 删 {info['deleted_items']:3d} 处 / {info['deleted_chars']:6d} 字符  残留禁用词 {len(hits)}")

    json.dump(rep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean-report.json"), "w"),
              ensure_ascii=False, indent=1)
    total_hits = sum(len(v["banned_left"]) for v in rep.values())
    print("\n合计:", sum(v["deleted_chars"] for v in rep.values()), "字符；禁用词残留", total_hits)
    for v in rep.values():
        if v["banned_left"]:
            print("  !!", v["slug"], v["banned_left"])


if __name__ == "__main__":
    main()
