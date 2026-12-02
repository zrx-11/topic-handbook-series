#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 clean-src/<slug>/ 抽取 部/章/节 结构，生成 catalog.json（不含页码）。"""
import json, re, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST = os.path.join(ROOT, "tools", "series_manifest.json")
POSITION = os.path.join(ROOT, "tools", "clean", "positioning.json")
SRCDIR = os.path.join(ROOT, "clean-src")
OUT = os.path.join(os.path.dirname(__file__), "catalog.json")


def clean_latex(s: str) -> str:
    """去掉常见 LaTeX 装饰，保留可读纯文本。"""
    if s is None:
        return ""
    # \texorpdfstring{display}{plain} -> plain
    def texo(m):
        return m.group(2)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\\texorpdfstring\s*\{(.*?)\}\s*\{(.*?)\}", texo, s, flags=re.S)
    # 去掉 \\ 换行与后续尺寸装饰
    s = re.sub(r"\\\\\[.*?\]", "", s)
    s = s.replace("\\\\", " ")
    # 命令参数内的字体装饰：\fontsize{..}{..} 等整体去掉
    s = re.sub(r"\\(fontsize|selectfont|sffamily|bfseries|mdseries|itshape|color|colorbox|emph|textit|textbf|large|small|footnotesize|Huge|huge|normalsize)\b(\[[^\]]*\])?(\{[^{}]*\})?", "", s)
    for _ in range(3):
        s = re.sub(r"\{[^{}]*\}", lambda m: m.group(0)[1:-1], s)
    s = s.replace("{", "").replace("}", "")
    s = s.replace("~", " ").replace("\\,", " ").replace("\\ ", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def grab(s: str, cmd: str):
    """按顺序取 \\cmd[opt]{title} 或 \\cmd{title}，返回 (opt, title, start,end)。"""
    res = []
    for m in re.finditer(r"%\s*\\?" + cmd + r"\*?\s*(?:\[[^\]]*\])?\{", s):
        pass
    return res


def split_title(block: str):
    r"""从 \part[..]{...} 或 \chapter{...} 文本里抽出 opt 与 title 裸内容。"""
    return block


def read_file(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def parse_main(main_tex: str):
    """返回 parts: [{title, inputs:[relpath]}]，按 main.tex 顺序。"""
    parts = []
    # 切分：以 \part 为界
    part_iter = list(re.finditer(r"\\part\*?\s*(?:\[([^\]]*)\])?\{", main_tex))
    input_iter = list(re.finditer(r"\\input\{([^}]+)\}", main_tex))
    for i, pm in enumerate(part_iter):
        opt = pm.group(1)
        # title 括号配平
        depth = 1
        j = pm.end()
        tstart = j
        while j < len(main_tex) and depth:
            if main_tex[j] == "{":
                depth += 1
            elif main_tex[j] == "}":
                depth -= 1
            j += 1
        raw_title = main_tex[tstart:j - 1]
        title = clean_latex(opt if opt else raw_title)
        # 该 part 之后、下一个 part 之前的 input
        end = part_iter[i + 1].start() if i + 1 < len(part_iter) else len(main_tex)
        inputs = [m.group(1) for m in input_iter if pm.start() < m.start() < end]
        parts.append({"title": title, "inputs": inputs})
    return parts


CHAPTER_RE = re.compile(r"\\chapter\*?\s*(?:\[[^\]]*\])?\{")
SECTION_RE = re.compile(r"\\section\*?\s*\{")


def brace_title(s, start):
    # start 指向 { 之后
    depth = 1
    j = start
    while j < len(s) and depth:
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
        j += 1
    return clean_latex(s[start:j - 1]), j


def parse_chapter_file(path: str):
    s = read_file(path)
    chapters = []
    matches = list(CHAPTER_RE.finditer(s))
    for i, cm in enumerate(matches):
        title, _ = brace_title(s, cm.end())
        end = matches[i + 1].start() if i + 1 < len(matches) else len(s)
        sections = []
        for sm in SECTION_RE.finditer(s, cm.end(), end):
            stitle, _ = brace_title(s, sm.end())
            sections.append({"title": stitle})
        chapters.append({"title": title, "sections": sections,
                         "is_appendix": "appendix" in os.path.basename(path)})
    return chapters


def main():
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    positioning = json.load(open(POSITION, encoding="utf-8"))
    books = []
    for b in manifest:
        slug = b["zip"].replace("-src.zip", "")
        base = os.path.join(SRCDIR, slug)
        main_tex = read_file(os.path.join(base, "main.tex"))
        parts_raw = parse_main(main_tex)
        parts = []
        for pi, p in enumerate(parts_raw):
            chapters = []
            for rel in p["inputs"]:
                if not rel.endswith(".tex"):
                    rel += ".tex"
                fp = os.path.join(base, rel)
                if not os.path.exists(fp):
                    continue
                for ch in parse_chapter_file(fp):
                    ch["file"] = rel
                    chapters.append(ch)
            parts.append({"title": p["title"], "chapters": chapters})
        books.append({
            "slug": slug,
            "name": b["name"],
            "category": b["category"],
            "pdf": b["pdf"],
            "positioning": positioning.get(slug, ""),
            "parts": parts,
        })

    # 统计
    n_book = len(books)
    n_part = sum(len(x["parts"]) for x in books)
    n_ch = sum(len(pa["chapters"]) for x in books for pa in x["parts"])
    n_sec = sum(len(c["sections"]) for x in books for pa in x["parts"] for c in pa["chapters"])
    data = {"books": books, "counts": {"book": n_book, "part": n_part, "chapter": n_ch, "section": n_sec}}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(json.dumps(data["counts"], ensure_ascii=False))
    # 简单校验：每册至少 1 part、1 chapter
    for x in books:
        if not x["parts"] or not x["parts"][0]["chapters"]:
            print("WARN empty:", x["slug"])


if __name__ == "__main__":
    main()
