#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新四册（微积分/计算科学/几何/拓扑）正文版清洗：从原始 zip 工程生成 clean-src/<slug>-book/。

规则与 33 册既有 build_clean.py 同一套口径：
  D1  main.tex「合订说明」整章（\\chapter*{合订说明…} → \\mainmatter 之前）
  D2  封面页整块 → 极简封面（册名 + 一句定位）
  D3  每章末尾「在主手册里的落点」整节（含落点表）
  D4  part1 附录首章「第二部章节反查表」整章删除
  F1  附录字母整体前移一位（B→A … K→J），正文/附录内交叉引用同步
  F2  part2 附录 \\setcounter{chapter} 4→剩余 part1 附录数；\\theHchapter IIA→IID
  R   最小改写：写作口径→表述口径；命名规范→命名规则；落点表→对照表
只改副本；根目录 *-book-src.zip 保持原样。
"""
import json, os, re, shutil, sys, zipfile

ROOT = "/home/user/Doubao/chats/38456942179595266"
OUT = os.path.join(ROOT, "clean-src")
CORPUS = os.path.join(ROOT, "new4-corpus")

BANNED = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
          "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]

BOOKS = [
    {"slug": "calc-book", "zip": "calc-book-src.zip", "name": "微积分", "corpus": "calc", "no": "34"},
    {"slug": "csci-book", "zip": "csci-book-src.zip", "name": "计算科学", "corpus": "csci", "no": "35"},
    {"slug": "geo-book",  "zip": "geo-book-src.zip",  "name": "几何",   "corpus": "geo",  "no": "36"},
    {"slug": "topo-book", "zip": "topo-book-src.zip", "name": "拓扑",   "corpus": "topo", "no": "37"},
]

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


def strip_tail(t):
    i = t.rfind("\\section{在主手册里的落点}")
    if i < 0:
        return t, False
    return t[:i].rstrip() + "\n", True


def shift_letters(t):
    return re.sub(r"附录(\s?)([B-K])",
                  lambda m: "附录" + m.group(1) + chr(ord(m.group(2)) - 1), t)


def main():
    rep = {}
    for b in BOOKS:
        slug, zipname, name = b["slug"], b["zip"], b["name"]
        pos = json.load(open(os.path.join(CORPUS, b["corpus"], "book.json"),
                             encoding="utf-8"))["positioning"]
        dst = os.path.join(OUT, slug)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        # 从 zip 解包到副本（根目录 zip 不写入）
        with zipfile.ZipFile(os.path.join(ROOT, zipname)) as z:
            z.extractall(dst)
        info = {"slug": slug, "name": name, "no": b["no"], "corpus": b["corpus"],
                "positioning": pos, "deleted": []}

        # ---- D1 / D2 main.tex ----
        mt_p = os.path.join(dst, "main.tex")
        mt = open(mt_p, encoding="utf-8").read()
        s = mt.find("\\chapter*{合订说明")
        if s < 0:
            sys.exit(f"{slug}: 找不到合订说明")
        s = mt.rfind("%", 0, s)
        s = mt.rfind("\n", 0, s) + 1
        e2 = mt.find("\\mainmatter")
        if e2 < 0:
            sys.exit(f"{slug}: 找不到 mainmatter")
        del_block = mt[s:e2]
        info["deleted"].append({"kind": "chapter", "title": "合订说明（整章）",
                                "chars": len(del_block), "file": "main.tex"})
        mt = mt[:s] + "% （原前置说明章已删）\n" + mt[e2:]

        a = mt.find("\\begin{titlepage}")
        bb = mt.find("\\end{titlepage}")
        if a < 0 or bb < 0:
            sys.exit(f"{slug}: 封面块缺失")
        old = mt[a:bb + len("\\end{titlepage}")]
        info["deleted"].append({"kind": "cover", "title": "封面页（内容提要/时间轴/部数说明）",
                                "chars": len(old), "file": "main.tex"})
        mini = MINI_HEAD.replace("NAME", name).replace("POS", pos)
        mt = mt[:a] + mini + mt[bb + len("\\end{titlepage}"):]
        open(mt_p, "w", encoding="utf-8").write(mt)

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
                    info["deleted"].append({"kind": "section",
                                            "title": f"{part}/{f} 落点节",
                                            "chars": len(orig) - len(t),
                                            "file": f"{part}/{f}"})
                t = (t.replace("写作口径", "表述口径")
                      .replace("命名规范", "命名规则")
                      .replace("落点表", "对照表"))
                if t != orig:
                    t = shift_letters(t)
                    open(p, "w", encoding="utf-8").write(t)

        # ---- D4 part1 附录首章反查表 + F1 字母前移 ----
        ap1 = os.path.join(dst, "part1", "appendix.tex")
        t = open(ap1, encoding="utf-8").read()
        m = re.search(r"\\chapter\{[^}]*反查表[^}]*\}", t)
        if not m:
            sys.exit(f"{slug}: 找不到反查表章")
        s4 = m.start()
        n4 = t.find("\\chapter{", s4 + 8)
        e4 = n4 if n4 > 0 else len(t)
        info["deleted"].append({"kind": "chapter", "title": "附录 A 第二部章节反查表（整章）",
                                "chars": e4 - s4, "file": "part1/appendix.tex"})
        t = t[:s4] + t[e4:]
        t = shift_letters(t)
        open(ap1, "w", encoding="utf-8").write(t)

        # ---- F2 part2 附录计数器 ----
        ap2 = os.path.join(dst, "part2", "appendix.tex")
        t = open(ap2, encoding="utf-8").read()
        n1 = sum(1 for line in open(ap1, encoding="utf-8") if line.startswith("\\chapter{"))
        t = shift_letters(t)
        t = t.replace("\\setcounter{chapter}{4}", "\\setcounter{chapter}{%d}" % n1)
        t = t.replace("\\renewcommand{\\theHchapter}{IIA",
                      "\\renewcommand{\\theHchapter}{II" + chr(ord("A") + n1))
        open(ap2, "w", encoding="utf-8").write(t)

        # ---- 剩余禁用词自检 ----
        hits = []
        rels = ["main.tex", "part1/appendix.tex", "part2/appendix.tex"] + \
               [f"{p}/{x}" for p in ("part1", "part2")
                for x in sorted(os.listdir(os.path.join(dst, p))) if x.endswith(".tex")]
        for rel in rels:
            tt = open(os.path.join(dst, rel), encoding="utf-8").read()
            for w in BANNED:
                if w in tt:
                    hits.append((rel, w, tt.count(w)))
        info["banned_left"] = hits
        info["deleted_chars"] = sum(x["chars"] for x in info["deleted"])
        info["deleted_items"] = len(info["deleted"])
        rep[slug] = info
        print(f"{slug:11s} 删 {info['deleted_items']:3d} 处 / {info['deleted_chars']:6d} 字符  残留禁用词 {len(hits)}")

    out_p = os.path.join(ROOT, "tools", "clean", "clean-report-新四册.json")
    json.dump(rep, open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = sum(v["deleted_chars"] for v in rep.values())
    thits = sum(len(v["banned_left"]) for v in rep.values())
    print("\n合计:", total, "字符；禁用词残留", thits)
    for v in rep.values():
        if v["banned_left"]:
            print("  !!", v["slug"], v["banned_left"])


if __name__ == "__main__":
    main()
