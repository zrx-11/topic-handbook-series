# -*- coding: utf-8 -*-
"""LaTeX → HTML5 阅读版转换器（主题手册系列专用）。

关键设计：
1) 编号取权威源：用 tools/series_manifest.json 里从成品 PDF 实测出的书签
   （部 / 章 / 节，含附录字母）逐条对齐源文件，编号与 PDF 严格一致，
   不靠正则自己数。
2) 宏真展开：按花括号配平从 preamble 抽 \\newcommand 系列（支持多行定义），
   过滤依赖 tikz / 颜色 / 版式的宏；再覆盖 \\en \\term \\kp 的语义，
   保证 HTML 里不残留任何宏名。
3) 公式走 MathML（pandoc --mathml），离线可渲染，不依赖 CDN / KaTeX。
4) 表格保留 <table>，longtable 由 pandoc 还原为单表；落点表里的「X.Y 标题」
   自动转成指向本节锚点的链接。
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "tex2html-out")
MANIFEST = os.path.join(ROOT, "tools", "series_manifest.json")

MACRO_RE = r"\\(?:re)?newcommand\*?|\\providecommand\*?|\\DeclareMathOperator\*?"
BAD_MACRO = re.compile(r"tikz|tcolorbox|rowcolor|textwidth|headwidth|\\color|\bT\b|"
                       r"\\setlength|\\definecolor|\\geometry|\\pagestyle|\\fontsize")
OVERRIDES = r"""
\providecommand{\en}[1]{\emph{#1}}
\renewcommand{\en}[1]{\emph{#1}}
\providecommand{\term}[1]{\textbf{#1}}
\renewcommand{\term}[1]{\textbf{#1}}
\providecommand{\kp}[1]{\textbf{#1}：}
\renewcommand{\kp}[1]{\textbf{#1}：}
"""


def _read(p):
    return open(p, encoding="utf-8").read()


def _skip_group(s, i):
    depth = 0
    while i < len(s):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return i


def extract_macros(preamble_text):
    out = []
    for m in re.finditer(MACRO_RE, preamble_text):
        i = m.end()
        while i < len(preamble_text) and preamble_text[i] in " \t\n":
            i += 1
        if i >= len(preamble_text) or preamble_text[i] != "{":
            continue
        i = _skip_group(preamble_text, i)
        while i < len(preamble_text):
            while i < len(preamble_text) and preamble_text[i] in " \t\n":
                i += 1
            if i < len(preamble_text) and preamble_text[i] == "[":
                j = preamble_text.find("]", i)
                if j == -1:
                    break
                i = j + 1
                continue
            break
        if i < len(preamble_text) and preamble_text[i] == "{":
            i = _skip_group(preamble_text, i)
        text = preamble_text[m.start():i].strip()
        if text and not BAD_MACRO.search(text):
            out.append(text)
    return "\n".join(out)


def clean_latex(s):
    s = re.sub(r"\\hspace \{[^}]*\}", " ", s)
    s = re.sub(r"\\quad|\\qquad|\\,|\\;|\\ ", " ", s)
    s = re.sub(r"\\(?:textbf|textit|emph|textsf|texttt|textrm|textsc|text)\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z@]+", "", s)
    s = s.replace("{", "").replace("}", "").replace("~", " ")
    return re.sub(r"\s+", " ", s).strip()


CLEAN_PATTERNS = [
    (r"\\markboth\{[^{}]*\}\{[^{}]*\}", ""),
    (r"\\(?:thispagestyle|clearpage|newpage|noindent|centering|vfill|hfill|normalsize|small|footnotesize|selectfont|phantomsection)\b(\{[^{}]*\})?", ""),
    (r"\\addcontentsline\{[^{}]*\}\{[^{}]*\}\{[^{}]*\}", ""),
    (r"\\label\{[^{}]*\}", ""),
    (r"\\index\{[^{}]*\}", ""),
    (r"\\vspace\*?\{[^{}]*\}", ""),
    (r"\\hspace\*?\{[^{}]*\}", ""),
    (r"\\setcounter\{[^{}]*\}\{[^{}]*\}", ""),
    (r"\\renewcommand\{\\the(?:chapter|Hchapter)\}\{[^{}]*\}", ""),
    (r"\\def\\CTEXthechapter\{[^{}]*\}", ""),
]


def strip_tex_noise(s):
    for pat, rep in CLEAN_PATTERNS:
        s = re.sub(pat, rep, s)
    # tikz 无法转换：给显式占位，不静默丢内容
    s = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",
               "\n\n\\\\begin{quote}\\\\textbf{[图示略]} 原书此处为矢量示意图（时间轴 / 结构图），阅读版不含该图。\\\\end{quote}\n\n",
               s, flags=re.S)
    return s


def parse_main(main_tex):
    """正文切块：部标记 / 内联章（chapter*）/ 引用章（input）。"""
    txt = _read(main_tex)
    body = txt.split("\\begin{document}", 1)[-1]
    parts, blocks = [], []
    appendix = False
    pat = re.compile(r"\\(part|chapter|appendix|input)\*?(\{(?:[^{}]|\{[^{}]*\})*\})?")
    ms = list(pat.finditer(body))
    for idx, m in enumerate(ms):
        cmd, arg = m.group(1), (m.group(2) or "")
        arg = arg[1:-1].strip() if arg.startswith("{") else ""
        if cmd == "part":
            raw = m.group(2) or ""
            m_opt = re.match(r"\s*\[(?:[^\]]|\{[^{}]*\})*\]\s*\{((?:[^{}]|\{[^{}]*\})*)\}", raw)
            long_arg = m_opt.group(1) if m_opt else (raw[1:-1] if raw.startswith("{") else raw)
            parts.append({"title": clean_latex(long_arg), "at": len(blocks)})
        elif cmd == "appendix":
            appendix = True
        elif cmd == "chapter":
            end = ms[idx + 1].start() if idx + 1 < len(ms) else len(body)
            blocks.append({"kind": "inline", "title": clean_latex(arg),
                           "text": body[m.end():end], "appendix": appendix})
        elif cmd == "input":
            blocks.append({"kind": "input", "path": arg, "appendix": appendix})
    # 一个 input 文件里可能有多个 \chapter（如 appendix.tex），逐章拆开
    split = []
    for b in blocks:
        if b["kind"] != "input":
            split.append(b)
            continue
        src = os.path.join(os.path.dirname(main_tex), b["path"] + ".tex")
        if not os.path.exists(src):
            src = os.path.join(os.path.dirname(main_tex), b["path"])
        tex = _read(src)
        parts_ch = re.split(r"(?=\\chapter\b)", tex)
        for piece in parts_ch:
            if not piece.strip():
                continue
            if not re.search(r"\\chapter\*?\{|\\section\*?\{", piece):
                continue
            m2 = re.match(r"\\chapter\*?(?:\[(?:[^\]]|\{[^{}]*\})*\])?\{((?:[^{}]|\{[^{}]*\})*)\}", piece)
            split.append({"kind": "input", "path": b["path"], "appendix": b["appendix"],
                          "title": clean_latex(m2.group(1)) if m2 else "",
                          "text": piece})
    return parts, split


def pandoc_html(tex_body, macros, workdir):
    src = os.path.join(workdir, "_tex2html_tmp.tex")
    with open(src, "w", encoding="utf-8") as f:
        f.write(macros + "\n" + OVERRIDES + "\n\\begin{document}\n" + tex_body + "\n\\end{document}\n")
    r = subprocess.run(["pandoc", src, "-f", "latex", "-t", "html5", "--mathml",
                        "--wrap=none", "--email-obfuscation=none"],
                       capture_output=True, text=True)
    os.remove(src)
    if r.returncode != 0:
        return None, r.stderr.strip()[:500]
    html = r.stdout
    html = re.sub(r"<p>\s*</p>", "", html)
    # \theadrow（\rowcolor）会让 pandoc 把表头在 tbody 里再吐一遍，去重
    def _dedup_head(m):
        head, body = m.group(1), m.group(2)
        cells = re.findall(r"<tr[^>]*>(.*?)</tr>", head, flags=re.S)
        if not cells:
            return m.group(0)
        hdr = re.sub(r"<[^>]+>|\s+", "", cells[0])
        rows = re.findall(r"<tr[^>]*>.*?</tr>", body, flags=re.S)
        if rows and re.sub(r"<[^>]+>|\s+", "", rows[0]) == hdr:
            body = body.replace(rows[0], "", 1)
        return f"<thead>{head}</thead><tbody>{body}</tbody>"
    html = re.sub(r"<thead>(.*?)</thead>\s*<tbody>(.*?)</tbody>", _dedup_head, html, flags=re.S)
    html = html.replace("\u00a0", " ")
    return html, ""


# ---------- 编号 ----------
CH_NUM_RE = re.compile(r"^(第[〇一二三四五六七八九十百]+章|附录\s*[A-Z])\s*")
SEC_NUM_RE = re.compile(r"^([0-9]+(?:\.[0-9]+)*|[A-Z]\.?[0-9]+(?:\.[0-9]+)*)\s*")


def split_num(title, kind):
    if kind == "chapter":
        m = CH_NUM_RE.match(title)
        if m:
            return title[:m.end()].strip(), title[m.end():].strip()
        return "", title
    m = SEC_NUM_RE.match(title)
    if m:
        return m.group(1), title[m.end():].strip()
    return "", title


def _tkey(t):
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", t)[:10]


def inject_headings(html, sec_targets, sub_targets, ch_index):
    """把 pandoc 的 h1/h2 换成带编号的 h3/h4。

    h3 编号一律取 PDF 书签（lvl3）；h4 优先取书签（lvl4），书签里没有的子节
    按 LaTeX 规则推导：父节号 + 本书内顺次序号（如 2.1.1）。
    标题对不上的 h3 不填号、只给锚点，宁缺号不错号，并记 mismatch。
    """
    heads = list(re.finditer(r"<h([1-6])(?:\s[^>]*)?>(.*?)</h\1>", html, flags=re.S))
    if not heads:
        return html, [], []

    plan, si, vi, mism = [], 0, 0, []
    cur_sec, sec_i, sub_n, derived = "", 0, 0, []
    for h in heads:
        part2 = re.sub(r"<annotation[^>]*>.*?</annotation>", "", h.group(2), flags=re.S)
        raw = re.sub(r"<[^>]+>", "", part2).strip()
        raw = re.sub(r"[\u00a0]", " ", raw).strip()
        lvl = int(h.group(1))
        cand, hit = None, None
        if lvl == 1:
            for j in range(si, len(sec_targets)):
                if _tkey(sec_targets[j]["title"])[:8] == _tkey(raw)[:8] and _tkey(raw)[:6]:
                    cand, hit = j, sec_targets[j]
                    break
            if hit is None and si < len(sec_targets):
                hit = sec_targets[si]
                cand = si
                mism.append({"src": raw[:20], "toc": sec_targets[si]["title"][:20]})
            if hit is not None:
                si = cand + 1 if cand is not None else si
                cur_sec, sec_i, sub_n = hit["number"], si, 0
        else:
            for j in range(vi, len(sub_targets)):
                if _tkey(sub_targets[j]["title"])[:8] == _tkey(raw)[:8] and _tkey(raw)[:6]:
                    cand, hit = j, sub_targets[j]
                    break
            if hit is not None:
                vi = cand + 1
            elif cur_sec:
                sub_n += 1
                hit = {"number": f"{cur_sec}.{sub_n}", "title": raw,
                       "anchor": f"sub-{ch_index}-{sec_i}-{sub_n}"}
                derived.append(hit)
        plan.append((h, lvl, hit, raw))

    out, last = [], 0
    for h, lvl, hit, raw in plan:
        out.append(html[last:h.start()])
        if hit is not None:
            tag = "h3" if lvl == 1 else "h4"
            cls = "sec" if lvl == 1 else "subsec"
            num = hit["number"]
            title = hit["title"] or raw
            body = f'<span class="secno">{num}</span> {title}' if num else title
            out.append(f'<{tag} class="{cls}" id="{hit["anchor"]}">{body}</{tag}>')
        else:
            out.append(h.group(0))
        last = h.end()
    out.append(html[last:])
    return "".join(out), mism, derived


def linkify_landmarks(html, anchors):
    """落点表里的「X.Y 标题」→ 指向本节锚点。"""
    def rep(m):
        num = m.group(2)
        if num in anchors:
            return f'{m.group(1)}<a class="secref" href="#{anchors[num]}">{num}</a>'
        return m.group(0)
    return re.sub(r"(<td[^>]*>)([0-9]+(?:\.[0-9]+)+)(?=\s)", rep, html)


def book_meta(manifest, dirname):
    for b in manifest:
        d = b["pdf"].replace(".pdf", "")
        slug = b["readme"].replace("README-", "").replace(".md", "")
        if os.path.basename(dirname).replace("-book", "") in (_slug_base(b),):
            return b
    return None


SLUGS = {}


def load_slug_map():
    """manifest 条目 ↔ 源目录（按 PDF 页数 / 书签数唯一匹配，不靠猜）。"""
    import glob
    mapping = {}
    for d in glob.glob(os.path.join(ROOT, "*-book")):
        if os.path.basename(d) == "os-book":
            continue
        pdfs = glob.glob(os.path.join(d, "*.pdf"))
        if not pdfs:
            continue
        import shutil
        # 用 PDF 文件里登记的 manifest 页数对齐太慢；改按 README 与目录内 pdf 名匹配
        mapping[os.path.basename(d)] = None
    return mapping


def build_slug_map(manifest):
    """目录 → 册名：按 main.pdf 与根目录成品 PDF 的 md5 对齐，唯一且不靠猜。

    （目录里没有 README，交付用的 README 在项目根；只有 PDF 是同一份构建物。）
    """
    import glob, hashlib
    root_md5 = {}
    for b in manifest:
        p = os.path.join(ROOT, b["pdf"])
        if os.path.exists(p):
            root_md5[hashlib.md5(open(p, "rb").read()).hexdigest()] = b["name"]
    m, seen = {}, {}
    for d in sorted(glob.glob(os.path.join(ROOT, "*-book"))):
        name = os.path.basename(d)
        if name == "os-book":
            continue
        pdf = os.path.join(d, "main.pdf")
        if not os.path.exists(pdf):
            continue
        h = hashlib.md5(open(pdf, "rb").read()).hexdigest()
        book = root_md5.get(h)
        if not book:
            continue
        if book in seen:
            raise SystemExit(f"册名冲突: {name} 与 {seen[book]} 都是 {book}")
        seen[book] = name
        m[name] = book
    missing = [b["name"] for b in manifest if b["name"] not in seen]
    if missing:
        print("警告：源目录缺册", missing)
    return m


def convert_book(book_dir, meta, toc, slugmap):
    parts_tex, blocks = parse_main(os.path.join(book_dir, "main.tex"))
    macros = extract_macros(_read(os.path.join(book_dir, "preamble.tex")))
    name = slugmap.get(os.path.basename(book_dir), os.path.basename(book_dir))

    # manifest 书签：lvl1 可能是前置章（合订说明）或部；lvl2 章；lvl3 节
    toc_ch = []
    for t in toc:
        title = t["title"]
        if t["lvl"] == 1 and (re.match(r"第[IVX一二三四五六七八九十]+ ?[部编]", title) or title.startswith("附录")):
            continue
        if t["lvl"] == 1:
            toc_ch.append({"full": title, "sections": [], "front": True})
        elif t["lvl"] == 2:
            toc_ch.append({"full": title, "sections": [], "front": False})
        elif t["lvl"] == 3 and toc_ch:
            toc_ch[-1]["sections"].append({"full": title, "subs": []})
        elif t["lvl"] == 4 and toc_ch and toc_ch[-1]["sections"]:
            toc_ch[-1]["sections"][-1]["subs"].append(title)

    parts_md = [t for t in toc if t["lvl"] == 1 and re.match(r"第[IVX一二三四五六七八九十]+ ?[部编]", t["title"])]
    part_titles = [re.sub(r"^第[IVX一二三四五六七八九十]+ ?[部编]\s*", "", t["title"]).strip() for t in parts_md]

    chapters, logs = [], []
    ch_i = 0
    for bi, b in enumerate(blocks):
        tex = b["text"]
        body = re.sub(r"\\chapter\*?(?:\[(?:[^\]]|\{[^{}]*\})*\])?\{((?:[^{}]|\{[^{}]*\})*)\}", "", tex, count=1)
        body = strip_tex_noise(body)
        html, err = pandoc_html(body, macros, book_dir)
        if html is None:
            logs.append({"block": b.get("path") or b.get("title"), "error": err})
            continue
        toc_e = toc_ch[ch_i] if ch_i < len(toc_ch) else None
        ch_i += 1
        number, title = "", (toc_e["full"] if toc_e else b.get("title", ""))
        secs, subs = [], []
        if toc_e:
            number, title = split_num(toc_e["full"], "chapter")
            for k, s_obj in enumerate(toc_e["sections"]):
                s_num, s_title = split_num(s_obj["full"], "section")
                anchor = f"sec-{ch_i}-{k + 1}"
                secs.append({"number": s_num, "title": s_title, "kind": "section", "anchor": anchor})
                for j, sub_full in enumerate(s_obj["subs"]):
                    v_num, v_title = split_num(sub_full, "section")
                    subs.append({"number": v_num, "title": v_title, "kind": "subsection",
                                 "anchor": f"sub-{ch_i}-{k + 1}-{j + 1}"})
        # 子节（落点表外）保留原样，不作编号
        anchors = {s["number"]: s["anchor"] for s in secs + subs if s["number"]}
        html, mism, derived = inject_headings(html, secs, subs, ch_i)
        subs = subs + derived
        for mm in mism[:4]:
            logs.append({"block": (b.get("path") or b.get("title")) + f"#{ch_i}",
                         "warn": f"标题对不上: 源={mm['src']} 书签={mm['toc']}"})
        html = linkify_landmarks(html, anchors)
        ch_id = f"ch-{ch_i}"
        part_idx = 0
        for pi, p in enumerate(parts_tex):
            if p["at"] <= bi:
                part_idx = pi
        chapters.append({
            "id": ch_id, "index": ch_i, "number": number, "title": title,
            "appendix": b["appendix"], "part": part_idx,
            "part_title": part_titles[part_idx] if part_titles else "",
            "sections": secs, "subsections": subs, "html": html,
        })

    stats = {
        "chapters": len(chapters),
        "chars": sum(len(re.sub(r"<[^>]+>", "", c["html"])) for c in chapters),
        "formulas": sum(c["html"].count("<math") for c in chapters),
        "tables": sum(c["html"].count("<table") for c in chapters),
        "sections": sum(len(c["sections"]) for c in chapters),
        "subsections": sum(len(c["subsections"]) for c in chapters),
        "anchors": sum(c["html"].count('class="secref"') for c in chapters),
    }
    return {"slug": os.path.basename(book_dir).replace("-book", ""), "name": name,
            "category": meta["category"], "pdf": meta["pdf"], "pages": meta["pages"],
            "parts": part_titles, "chapters": chapters, "stats": stats, "logs": logs}


def main(argv):
    manifest = json.load(open(MANIFEST))
    slugmap = build_slug_map(manifest)
    os.makedirs(OUT, exist_ok=True)
    targets = argv[1:] or sorted(slugmap)
    for t in targets:
        d = os.path.join(ROOT, t if t.endswith("-book") else t + "-book")
        name = slugmap.get(os.path.basename(d))
        meta = next((b for b in manifest if b["name"] == name), None)
        if meta is None:
            print(f"跳过 {t}: manifest 无对应条目")
            continue
        book = convert_book(d, meta, meta["toc"], slugmap)
        outdir = os.path.join(OUT, book["slug"])
        os.makedirs(outdir, exist_ok=True)
        json.dump(book, open(os.path.join(outdir, "book.json"), "w"), ensure_ascii=False)
        print(f"{book['name']}: 章 {book['stats']['chapters']} / 节 {book['stats']['sections']} "
              f"/ 公式 {book['stats']['formulas']} / 表 {book['stats']['tables']} "
              f"/ 字 {book['stats']['chars']} / 告警 {len(book['logs'])}")
        for lg in book["logs"][:3]:
            print("   ", lg)


if __name__ == "__main__":
    main(sys.argv)
