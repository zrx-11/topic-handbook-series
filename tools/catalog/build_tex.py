#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 catalog_paged.json / categories.json / routes.json / concepts.json 生成 main.tex（39 册）。"""
import json, os, re

CAT = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(CAT, "..", ".."))


def load(name):
    return json.load(open(os.path.join(CAT, name), encoding="utf-8"))


paged_path = os.path.join(CAT, "catalog_paged.json")
src = load("catalog_paged.json" if os.path.exists(paged_path) else "catalog.json")
categories = load("categories.json")["categories"]
routes = load("routes.json")["routes"]
concepts = load("concepts.json")["concepts"]
books = src["books"]

MATH = re.compile(r"\$[^$]*\$")
ESC_SEQ = re.compile(r"\\[&%#_{}~^]")
ESCAPE = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_",
          "{": r"\{", "}": r"\}", "~": r"\~", "^": r"\^"}


def esc(t: str) -> str:
    if t is None:
        return ""
    math_ph, seq_ph = [], []
    def stash(ph, lst, m):
        lst.append(m.group(0))
        return f"\x00{len(lst)-1}\x00"
    t = MATH.sub(lambda m: stash(m, math_ph, m), t)
    t = ESC_SEQ.sub(lambda m: stash(m, seq_ph, m), t)
    out = []
    for ch in t:
        out.append(ESCAPE.get(ch, ch))
    t = "".join(out)
    for i, v in enumerate(math_ph):
        t = t.replace(f"\x00{i}\x00", v)
    for i, v in enumerate(seq_ph):
        t = t.replace(f"\x00{i}\x00", v)
    return t


def pg(page):
    return f"p{page}" if page else "待补"


def book_start(b):
    for p in b["parts"]:
        if p.get("page"):
            return p["page"]
    for c in b.get("chapters", []):
        if c.get("page"):
            return c["page"]
    return None


def chapter_label(chapters, idx, ch):
    """与正编口径一致：非附录章顺序编号，附录按字母。"""
    if not ch["is_appendix"]:
        return str(sum(1 for x in chapters[:idx + 1] if not x["is_appendix"]))
    app_idx = sum(1 for x in chapters[:idx] if x["is_appendix"])
    return f"附录{chr(65 + app_idx)}"


# ---------------- 组装四级目录 ----------------
toc_blocks = []
prereq_done = False
for b in books:
    lines = []
    if b.get("group") == "前史" and not prereq_done:
        lines.append("\\grouphead{前史六卷（00-1—00-6）}")
        prereq_done = True
    start = book_start(b)
    no = b.get("no", "")
    head_name = f"{no} {b['name']}".strip() if no else b["name"]
    lines.append(f"\\pdfbookmark[1]{{{esc(head_name)}}}{{bk-{b['slug']}}}%")
    lines.append(f"\\bookhead{{{esc(head_name)}}}{{{esc(b['positioning'])}}}{{{pg(start)}}}")

    if b["parts"]:
        for pi, p in enumerate(b["parts"]):
            lines.append(f"\\pdfbookmark[2]{{{esc(p['title'])}}}{{pt-{b['slug']}-{pi}}}%")
            lines.append(f"\\partline{{{esc(p['title'])}}}{{{pg(p.get('page'))}}}")
            chapters = p["chapters"]
            for ci, ch in enumerate(chapters):
                label = chapter_label(chapters, ci, ch)
                lines.append(f"\\chapline{{{esc(ch['title'])}}}{{{pg(ch.get('page'))}}}")
                secs = []
                for si, s in enumerate(ch["sections"], 1):
                    secs.append(f"\\secline{{{label}.{si}}}{{{esc(s['title'])}}}{{{pg(s.get('page'))}}}")
                if secs:
                    lines.append("\\secpar " + "；".join(secs))
    else:
        chapters = b.get("chapters", [])
        for ci, ch in enumerate(chapters):
            label = chapter_label(chapters, ci, ch)
            lines.append(f"\\pdfbookmark[2]{{{esc(ch['title'])}}}{{pt-{b['slug']}-{ci}}}%")
            lines.append(f"\\chapline{{{esc(ch['title'])}}}{{{pg(ch.get('page'))}}}")
            secs = []
            for si, s in enumerate(ch["sections"], 1):
                secs.append(f"\\secline{{{label}.{si}}}{{{esc(s['title'])}}}{{{pg(s.get('page'))}}}")
            if secs:
                lines.append("\\secpar " + "；".join(secs))
    toc_blocks.append("\n".join(lines))

toc_body = "\n\n".join(toc_blocks)

# ---------------- 分类表 ----------------
cat_blocks = []
for c in categories:
    rows = []
    for b in c["books"]:
        rows.append(f"\\rowcell{{{esc(b['name'])}}}{{{esc(b['positioning'])}}}")
    cat_blocks.append(
        f"\\cathead{{{esc(c['name'])}}}{{{esc(c['note'])}}}\n"
        f"\\begin{{catlist}}\n" + "\n".join(rows) + "\n\\end{catlist}")
cat_body = "\n\n".join(cat_blocks)

# ---------------- 概念索引 ----------------
idx_rows = []
for c in concepts:
    idx_rows.append(
        f"\\idxline{{{esc(c['term'])}}}{{{esc(c['book'])}}}{{{c['chapter_no']}}}{{{esc(c['chapter_title'])}}}")
idx_body = "\n".join(idx_rows)

# ---------------- 阅读路线 ----------------
route_blocks = []
for r in routes:
    entries = []
    for e in r["entries"]:
        entries.append(f"\\routeitem{{{esc(e['name'])}}}{{{e['pages']}}}{{{esc(e['why'])}}}")
    route_blocks.append(
        f"\\routehead{{{esc(r['title'])}}}{{{esc(r['blurb'])}}}\n"
        f"\\begin{{routelist}}\n" + "\n".join(entries) +
        f"\n\\end{{routelist}}\n"
        f"\\routestat{{共 {r['total_books']} 册 · 约 {r['total_pages']} 页 · 估算阅读 {r['est_hours']} 小时}}")
route_body = "\n\n".join(route_blocks)

n_book = len(books)
n_part = sum(len(b["parts"]) for b in books)
n_ch = sum(len(p["chapters"]) for b in books for p in b["parts"]) + \
       sum(len(b.get("chapters", [])) for b in books if not b["parts"])
n_sec = sum(len(c["sections"]) for b in books for p in (b["parts"] or [{"chapters": b.get("chapters", [])}]) for c in p["chapters"])

tex = rf"""\documentclass[11pt,a4paper,oneside]{{book}}
\usepackage{{fontspec}}
\setmainfont{{TeX Gyre Termes}}
\setsansfont{{TeX Gyre Heros}}
\usepackage[UTF8, heading=true]{{ctex}}
\setCJKmainfont{{Noto Serif CJK SC}}
\setCJKsansfont{{Noto Sans CJK SC}}
\usepackage[a4paper,top=2.3cm,bottom=2.3cm,left=2.0cm,right=2.0cm,
            headheight=16pt,headsep=10pt,footskip=20pt]{{geometry}}
\usepackage{{amsmath,amssymb}}
\usepackage{{xcolor}}
\usepackage{{booktabs}}
\usepackage{{multicol}}
\usepackage{{enumitem}}
\usepackage{{fancyhdr}}
\usepackage{{titlesec}}
\usepackage{{microtype}}
\usepackage[hidelinks,bookmarks=true,bookmarksopen=true,bookmarksdepth=2]{{hyperref}}

\definecolor{{ink}}{{HTML}}{{1B3A57}}
\definecolor{{rust}}{{HTML}}{{8C4B2F}}
\definecolor{{mist}}{{HTML}}{{EDF1F5}}
\definecolor{{graytx}}{{HTML}}{{5A6169}}
\definecolor{{rule}}{{HTML}}{{C9D1D9}}

\linespread{{1.19}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{0.34em}}
\setlength{{\emergencystretch}}{{1.2em}}

\newcommand{{\sectionhead}}[1]{{%
  \vspace*{{0.6em}}\noindent{{\sffamily\bfseries\fontsize{{15}}{{19}}\selectfont\color{{ink}}#1}}\par
  \vspace{{0.25em}}{{\color{{ink}}\rule{{\linewidth}}{{1.1pt}}}}\par\vspace{{0.4em}}}}

% ---------- 目录条目宏 ----------
\newcommand{{\grouphead}}[1]{{%
  \vspace{{0.7em}}\noindent{{\sffamily\bfseries\fontsize{{10.6}}{{13}}\selectfont\color{{rust}}#1}}\par
  \vspace{{0.2em}}{{\color{{rule}}\rule{{\linewidth}}{{0.6pt}}}}\par\vspace{{0.3em}}}}
\newcommand{{\bookhead}}[3]{{%
  \vspace{{0.65em}}\noindent{{\sffamily\bfseries\fontsize{{11.2}}{{14}}\selectfont\color{{ink}}《#1》}}%
  \quad{{\fontsize{{8.0}}{{10.4}}\selectfont\color{{graytx}}#2}}%
  \hfill{{\fontsize{{8.0}}{{10.4}}\selectfont\color{{rust}}#3}}\par}}
\newcommand{{\partline}}[2]{{%
  \vspace{{0.30em}}\noindent{{\sffamily\bfseries\fontsize{{9.2}}{{11.4}}\selectfont\color{{rust}}#1}}%
  \hfill{{\fontsize{{7.8}}{{10}}\selectfont\color{{graytx}}#2}}\par}}
\newcommand{{\chapline}}[2]{{%
  \vspace{{0.20em}}\noindent{{\sffamily\bfseries\fontsize{{8.6}}{{10.8}}\selectfont\color{{ink}}#1}}%
  \hfill{{\fontsize{{7.8}}{{10}}\selectfont\color{{graytx}}#2}}\par}}
\newcommand{{\secpar}}{{\par\vspace{{0.12em}}\noindent\fontsize{{7.8}}{{10.6}}\selectfont\color{{graytx}}}}
\newcommand{{\secline}}[3]{{\textbf{{\color{{ink!85}}#1}} #2{{\,\color{{rust}}#3}}}}

% ---------- 分类表 ----------
\newcommand{{\cathead}}[2]{{%
  \vspace{{0.8em}}\noindent{{\sffamily\bfseries\fontsize{{11.6}}{{14.6}}\selectfont\color{{ink}}#1}}%
  \quad{{\fontsize{{8.4}}{{11}}\selectfont\color{{graytx}}#2}}\par
  \vspace{{0.25em}}\noindent{{\color{{ink}}\rule{{\linewidth}}{{0.8pt}}}}\par}}
\newenvironment{{catlist}}{{%
  \renewcommand{{\arraystretch}}{{1.9}}%
  \begin{{tabular}}{{@{{}}p{{3.4cm}}p{{12.1cm}}@{{}}}}}}{{\end{{tabular}}}}
\newcommand{{\rowcell}}[2]{{\sffamily\bfseries\fontsize{{9.0}}{{11.6}}\selectfont\color{{ink}}#1 &
  \fontsize{{8.8}}{{11.6}}\selectfont\color{{graytx}}#2\\}}

% ---------- 概念索引 ----------
\newcommand{{\idxline}}[4]{{\noindent\fontsize{{8.8}}{{13.4}}\selectfont
  \textbf{{\color{{ink}}#1}}\textcolor{{graytx}}{{ — 《#2》第 #3 章}}{{\color{{graytx}}「#4」}}\par}}

% ---------- 路线 ----------
\newcommand{{\routehead}}[2]{{%
  \vspace{{0.9em}}\noindent{{\sffamily\bfseries\fontsize{{11.8}}{{15}}\selectfont\color{{ink}}#1}}%
  \par\noindent{{\fontsize{{8.6}}{{11.4}}\selectfont\color{{graytx}}#2}}\par}}
\newenvironment{{routelist}}{{%
  \begin{{enumerate}}[leftmargin=2.2em,itemsep=0.85em,topsep=0.5em]}}{{\end{{enumerate}}}}
\newcommand{{\routeitem}}[3]{{\item\textbf{{\color{{ink}}#1}}{{\fontsize{{8.0}}{{10.4}}\selectfont\color{{graytx}}（#2 页）}}
  \ {{#3}}}}
\newcommand{{\routestat}}[1]{{\vspace{{0.4em}}\noindent\fontsize{{8.6}}{{11.4}}\selectfont\color{{rust}}#1\par}}

% ---------- 页眉页脚 ----------
\pagestyle{{fancy}}
\fancyhf{{}}
\fancyhead[L]{{\footnotesize\sffamily\color{{graytx}}主题手册系列 · 总编目录版}}
\fancyhead[R]{{\footnotesize\sffamily\color{{graytx}}\thepage}}
\renewcommand{{\headrulewidth}}{{0.4pt}}
\renewcommand{{\footrulewidth}}{{0pt}}

\hypersetup{{pdftitle={{主题手册系列-总编-目录版}}}}

\begin{{document}}

% ===================== 封面 =====================
\begin{{titlepage}}
\thispagestyle{{empty}}
\vspace*{{4.2cm}}
\centering
{{\sffamily\bfseries\fontsize{{36}}{{46}}\selectfont\color{{ink}}主题手册系列\par}}
\vspace{{1.1cm}}
{{\color{{rust}}\rule{{3.4cm}}{{1pt}}\par}}
\vspace{{1.0cm}}
{{\sffamily\fontsize{{18}}{{26}}\selectfont\color{{graytx}}总编 · 目录版\par}}
\vspace{{2.2cm}}
{{\fontsize{{11.5}}{{16}}\selectfont\color{{graytx}}三十九册 · 四级总目录\par}}
\vfill
{{\fontsize{{8.6}}{{12}}\selectfont\color{{graytx}}本册仅作导航：册 / 部 / 章 / 节 目录、分类表、概念索引与阅读顺序\par}}
\end{{titlepage}}

% ===================== 一、四级总目录 =====================
\pdfbookmark[1]{{一、四级总目录}}{{sec-toc}}
\sectionhead{{一、四级总目录}}
\begin{{multicols}}{{2}}
\fontsize{{8.0}}{{10.6}}\selectfont
{toc_body}
\end{{multicols}}

% ===================== 二、六类分类表 =====================
\clearpage
\pdfbookmark[1]{{二、六类分类表}}{{sec-cat}}
\sectionhead{{二、六类分类表}}
{cat_body}

% ===================== 三、概念索引 =====================
\clearpage
\pdfbookmark[1]{{三、概念索引}}{{sec-idx}}
\sectionhead{{三、概念索引}}
\begin{{multicols}}{{2}}
{idx_body}
\end{{multicols}}

% ===================== 四、阅读顺序 =====================
\clearpage
\pdfbookmark[1]{{四、阅读顺序}}{{sec-route}}
\sectionhead{{四、阅读顺序}}
{route_body}

\end{{document}}
"""

out = os.path.join(CAT, "main.tex")
open(out, "w", encoding="utf-8").write(tex)
print("written", out, len(tex), "chars")
print("counts:", {"book": n_book, "part": n_part, "chapter": n_ch, "section": n_sec,
                   "concept": len(concepts)})
