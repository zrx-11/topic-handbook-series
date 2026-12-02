#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""前史五册正文版清洗：D1 合订说明 / D2 同构封面 / D3 落点节 / D4 附录前移 / D5 边界节。
只改 clean-src-prereq/pre-<slug>/ 副本，原件不动。逐条登记到 register。"""
import re, json, os, sys

ROOT = "/home/user/Doubao/chats/38456942179595266"

BOOKS = [
    dict(no="00-1", slug="pre-math", title="数学",       sub="一部证明演化史"),
    dict(no="00-2", slug="pre-algo", title="算法",       sub="一部代价演化史"),
    dict(no="00-3", slug="pre-os",   title="操作系统",   sub="一部调度与抽象史"),
    dict(no="00-4", slug="pre-ai",   title="人工智能",   sub="一部能力演化史"),
    dict(no="00-5", slug="pre-cnn",  title="卷积神经网络", sub="一部架构演化史"),
]

P1_MAP = {"B": "A", "C": "B", "D": "C"}
P2_MAP = {"E": "D", "F": "E", "G": "F", "H": "G", "I": "H", "J": "I", "K": "J"}

register = []  # 每条: book, file, lines, kind, action, excerpt, chars


def add(book, rel, lines, kind, action, excerpt, chars):
    register.append(dict(book=book, file=rel, lines=lines, kind=kind,
                         action=action, excerpt=excerpt.strip()[:80], chars=chars))


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read().splitlines(keepends=True)


def write(p, lines):
    with open(p, "w", encoding="utf-8") as f:
        f.writelines(lines)


def cover_block(no, title, sub):
    return (
        "\\begin{titlepage}\n"
        "\\thispagestyle{empty}\n"
        "\\vspace*{0.95cm}\n"
        "\n"
        "\\noindent{\\sffamily\\fontsize{8.2}{10}\\selectfont\\color{graytx}"
        f"PREHISTORY\\hspace{{0.55em}}·\\hspace{{0.55em}}{no}"
        "\\par}\n"
        "\n"
        "\\vspace{2.30cm}\n"
        "\n"
        "\\noindent{\\sffamily\\bfseries\\fontsize{30}{37}\\selectfont\\color{ink}"
        f"{title}"
        "\\par}\n"
        "\n"
        "\\vspace{0.55cm}\n"
        "\n"
        "\\noindent{\\sffamily\\fontsize{14.5}{21}\\selectfont\\color{ink}"
        f"{sub}"
        "\\par}\n"
        "\n"
        "\\vspace{0.95cm}\n"
        "\n"
        "{\\color{rust}\\rule{3.4cm}{1.1pt}}\n"
        "\n"
        "\\vspace{0.85cm}\n"
        "\n"
        "\\noindent{\\sffamily\\fontsize{11}{18}\\selectfont\\color{graytx}"
        "主题手册系列\\hspace{0.55em}·\\hspace{0.55em}前史"
        "\\par}\n"
        "\n"
        "\\vfill\n"
        "\n"
        "\\noindent{\\color{rule}\\rule{\\textwidth}{0.5pt}}\n"
        "\n"
        "\\vspace{0.30cm}\n"
        "\n"
        "\\noindent{\\sffamily\\fontsize{7.6}{11}\\selectfont\\color{graytx}"
        "主题手册系列\\hspace{0.5em}·\\hspace{0.5em}前史七卷"
        "\\hspace{0.5em}·\\hspace{0.5em}正文版"
        "\\par}\n"
        "\n"
        "\\vspace{0.70cm}\n"
        "\\end{titlepage}\n"
    )


def remap_letters(text, cmap):
    """一处一过：markboth 附录 X\\quad、section* X.n、散文 附录 X。"""
    def rep_mark(m):
        return f"附录 {cmap[m.group(1)]}\\quad"
    text = re.sub(r"附录 ([A-K])\\quad", rep_mark, text)
    def rep_sec(m):
        return f"\\section*{{{cmap[m.group(1)]}.{m.group(2)}"
    text = re.sub(r"\\section\*\{([A-K])\.([0-9])", rep_sec, text)
    def rep_prose(m):
        letter = m.group(1)
        return f"附录 {cmap.get(letter, letter)}"
    text = re.sub(r"附录 ([A-K])(?!\\quad)", rep_prose, text)
    return text


def process_book(b):
    base = os.path.join(ROOT, "clean-src-prereq", b["slug"])
    book = b["slug"]

    # ---------- main.tex: D1 + D2 ----------
    mp = os.path.join(base, "main.tex")
    lines = read(mp)

    # D1: 删合订说明章（从 \chapter*{合订说明 到 \mainmatter 前）
    i_start = next(i for i, l in enumerate(lines) if l.startswith("\\chapter*{合订说明"))
    i_main = next(i for i, l in enumerate(lines) if l.strip() == "\\mainmatter")
    block = "".join(lines[i_start:i_main])
    add(book, "main.tex", f"{i_start+1}-{i_main}", "D1",
        "删除合订说明整章（含 addcontentsline/markboth/两段约定/两种读法/一点说明）",
        lines[i_start].strip(), len(block))
    del lines[i_start:i_main]

    text = "".join(lines)
    # D2: 替换封面 titlepage
    m = re.search(r"\\begin\{titlepage\}.*?\\end\{titlepage\}", text, re.S)
    assert m, "titlepage not found"
    old = m.group(0)
    new = cover_block(b["no"], b["title"], b["sub"])
    add(book, "main.tex", "封面块", "D2",
        "整块替换为同构封面（PREHISTORY·编号/册名/副书名/赭石线/系列/正文版页脚）",
        old.strip().splitlines()[0], len(old))
    text = text[:m.start()] + new + text[m.end():]
    write(mp, [text])

    # ---------- D3: 每章末尾落点节 ----------
    chap_files = ([f"part1/ch0{i}.tex" for i in range(1, 10)] +
                  [f"part2/ch{i:02d}.tex" for i in range(1, 13)])
    for rel in chap_files:
        p = os.path.join(base, rel)
        ls = read(p)
        idx = next((i for i, l in enumerate(ls) if "\\section{在主手册里的落点}" in l), None)
        if idx is None:
            add(book, rel, "-", "D3", "未找到落点节（异常，需复查）", "", 0)
            continue
        # 上溯删除紧邻的孤立 \needspace 行
        j = idx - 1
        while j >= 0 and ls[j].strip() == "":
            j -= 1
        need = None
        if j >= 0 and ls[j].strip().startswith("\\needspace"):
            need = j
        block = "".join(ls[idx:])
        nchar = len(block)
        kind = "D3"
        action = "删除章末「在主手册里的落点」整节（表格到文件末尾）"
        if need is not None:
            block = ls[need] + block
            nchar += len(ls[need])
            action += "；连带删除其前孤立 \\needspace"
        add(book, rel, f"{idx+1}-EOF" + (f"/{need+1}" if need is not None else ""),
            kind, action, ls[idx].strip(), nchar)
        del ls[idx:]
        if need is not None:
            del ls[need]
        if ls and ls[-1].strip() != "":
            ls.append("\n")
        write(p, ls)

    # ---------- D4: part1 附录 ----------
    p1 = os.path.join(base, "part1", "appendix.tex")
    ls = read(p1)
    ch = [i for i, l in enumerate(ls) if l.startswith("\\chapter{")]
    assert len(ch) == 4, f"{book} part1 appendix chapters={len(ch)}"
    first, second = ch[0], ch[1]
    block = "".join(ls[first:second])
    # 记录被删章标题
    title_m = re.search(r"\\chapter\{([^}]*)\}", ls[first])
    add(book, "part1/appendix.tex", f"{first+1}-{second}", "D4",
        f"删除首章「{title_m.group(1)}」（反查表/对照表）整章", ls[first].strip(), len(block))
    del ls[first:second]
    text = remap_letters("".join(ls), P1_MAP)
    write(p1, [text])

    # ---------- D4: part2 附录 ----------
    p2 = os.path.join(base, "part2", "appendix.tex")
    txt = "".join(read(p2))
    # 计数器与锚点
    old_counter = "\\setcounter{chapter}{4}"
    new_counter = "\\setcounter{chapter}{3}"
    assert old_counter in txt
    add(book, "part2/appendix.tex", "计数器", "D4",
        "附录章计数器 4→3（首部由 E 前移为 D）", old_counter, len(old_counter))
    txt = txt.replace(old_counter, new_counter)
    old_h = "\\renewcommand{\\theHchapter}{IIA\\Alph{chapter}}"
    new_h = "\\renewcommand{\\theHchapter}{IID\\Alph{chapter}}"
    if old_h in txt:
        add(book, "part2/appendix.tex", "锚点", "D4",
            "书签锚点前缀 IIA→IID", old_h, len(old_h))
        txt = txt.replace(old_h, new_h)
    # 散文里 “J 与 K” 这类并列引用先整体替换，避免后半字母漏映射
    for old, new in [("附录 J 与 K", "附录 I 与 J"), ("附录 J 补", "附录 I 补")]:
        if old in txt:
            add(book, "part2/appendix.tex", "散文引用", "D4-ref",
                f"散文并列引用前移：{old} → {new}", old, len(old))
            txt = txt.replace(old, new)
    txt = remap_letters(txt, P2_MAP)
    write(p2, [txt])

    # ---------- D4: 正文里的附录字母交叉引用 ----------
    body_refs = {
        "pre-algo": [("part2/ch01.tex", "J.1", "I.1")],
        "pre-cnn": [
            ("part1/ch03.tex", "附录 J.4", "附录 I.4"),
            ("part1/ch04.tex", "附录 J.3", "附录 I.3"),
            ("part1/ch05.tex", "附录 J.6", "附录 I.6"),
            ("part1/ch09.tex", "附录 K.4", "附录 J.4"),
            ("part2/ch06.tex", "附录 K.5", "附录 J.5"),
        ],
    }
    for rel, old, new in body_refs.get(book, []):
        p = os.path.join(base, rel)
        t = "".join(read(p))
        assert old in t, f"{book} {rel} 缺 {old}"
        add(book, rel, "交叉引用", "D4-ref", f"交叉引用字母前移：{old} → {new}", old, len(old))
        t = t.replace(old, new)
        write(p, [t])

    # cnn part1 附录散文 “附录 J、K” → “附录 I、J”
    if book == "pre-cnn":
        p = os.path.join(base, "part1", "appendix.tex")
        t = "".join(read(p))
        old = "附录 J、K"
        if old in t:
            add(book, "part1/appendix.tex", "散文引用", "D4-ref",
                f"散文引用前移：{old} → 附录 I、J", old, len(old))
            t = t.replace(old, "附录 I、J")
            write(p, [t])


for b in BOOKS:
    process_book(b)

out = os.path.join(ROOT, "tools/prereq", "_register.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(register, f, ensure_ascii=False, indent=1)

# 汇总
from collections import Counter
c = Counter((r["book"], r["kind"]) for r in register)
for k, v in sorted(c.items()):
    print(k, v)
print("total entries:", len(register))
