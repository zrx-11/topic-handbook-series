#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多册合并：生成可编译的 LaTeX 工程（不产成品 PDF 进仓库）。

用法：
  python3 tools/build/merge.py --books matrix-book,measure-book --out merged [--dry-run] [--no-build]

处理：
  - 每册章节复制到 build/merge/<out>/src/<slug>/，文件名不冲突；
  - 册内章号各自重置；\\theHchapter 加 slug 前缀保证书签锚点唯一；
  - \\label / \\ref / \\eqref 按 slug 加前缀，避免跨册锚点撞名；
  - 生成合并 main.tex：册 → 部 → 章 → 节 层级，单目录、合并书签；
  - 默认两遍 xelatex 编译到 build/merge/<out>/，比对页数/书签。

已知边界（见 docs/EDITING.md）：附录字母跨册衔接、跨册 \\ref 语义对齐仍需人工复核。
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, add_dry_run, die  # noqa: E402

LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
REF_RE = re.compile(r"\\(?:ref|eqref)\{([^}]+)\}")


def prefix_text(text: str, slug: str) -> str:
    text = LABEL_RE.sub(rf"\\label{{{slug}:\1}}", text)
    text = REF_RE.sub(rf"\\ref{{{slug}:\1}}", text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", required=True, help="逗号分隔 slug")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-build", action="store_true", help="只生成工程，不编译")
    ap.add_argument("--no-parts", action="store_true", help="不生成册/部部页（仅连续章节流）")
    add_dry_run(ap)
    args = ap.parse_args()

    slugs = [s.strip() for s in args.books.split(",") if s.strip()]
    books = {b["slug"]: b for b in load_json("data/books.json")["books"]}
    paged = {b["slug"]: b for b in load_json("tools/catalog/catalog_paged.json")["books"]}
    missing = [s for s in slugs if s not in books]
    if missing:
        die(f"清单无此册：{missing}")

    out = path("build", "merge", args.out)
    if args.dry_run:
        print(f"[merge] dry-run: {slugs} -> {out}")
        return 0
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)

    # 母版 preamble 取第一册
    first = slugs[0]
    shutil.copy(path("src", first, "preamble.tex"), os.path.join(out, "preamble.tex"))

    parts_tex = []
    for idx, slug in enumerate(slugs):
        meta = books[slug]
        pg = paged.get(slug, {})
        part_titles = [pp.get("title", "") for pp in pg.get("parts", [])]
        sdir = os.path.join(out, "src", slug)
        os.makedirs(os.path.join(sdir, "part1"), exist_ok=True)
        os.makedirs(os.path.join(sdir, "part2"), exist_ok=True)
        for part in ("part1", "part2"):
            for f in sorted(glob.glob(path("src", slug, part, "ch*.tex"))) + \
                    [path("src", slug, part, "appendix.tex")]:
                txt = prefix_text(open(f, encoding="utf-8").read(), slug)
                dst = os.path.join(sdir, part, os.path.basename(f))
                open(dst, "w", encoding="utf-8").write(txt)

        t1 = part_titles[0] if len(part_titles) > 0 else "部一"
        t2 = part_titles[1] if len(part_titles) > 1 else "部二"
        block = [f"% ====== {meta['name']} ({slug}) ====="]
        if not args.no_parts:
            block += [
                f"\\part[{meta['name']}]{{{meta['name']}}}",
                f"\\part[{t1}]{{{t1}}}",
            ]
        block.append("\\clearpage")
        for f in sorted(glob.glob(os.path.join(sdir, "part1", "ch*.tex"))) + \
                [os.path.join(sdir, "part1", "appendix.tex")]:
            block.append(f"\\input{{src/{slug}/part1/{os.path.basename(f)}}}")
        block += [
            "\\clearpage", "\\setcounter{chapter}{0}",
            "\\renewcommand{\\thechapter}{\\arabic{chapter}}",
            f"\\renewcommand{{\\theHchapter}}{{{slug}-II\\arabic{{chapter}}}}",
            "\\makeatletter\\renewcommand{\\@chapapp}{Chapter}\\makeatother",
            "\\def\\CTEXthechapter{第\\chinese{chapter}章}", "\\chapstyle",
        ]
        if not args.no_parts:
            block.append(f"\\part[{t2}]{{{t2}}}")
        for f in sorted(glob.glob(os.path.join(sdir, "part2", "ch*.tex"))) + \
                [os.path.join(sdir, "part2", "appendix.tex")]:
            block.append(f"\\input{{src/{slug}/part2/{os.path.basename(f)}}}")
        parts_tex.append("\n".join(block))

    main_tex = [
        "\\documentclass[11pt,oneside,openany]{book}",
        "\\input{preamble}",
        "\\begin{document}",
        f"\\def\\CTEXthechapter{{第\\chinese{{chapter}}章}}",
        "\\frontmatter", "\\tableofcontents", "\\mainmatter", "\\pagestyle{fancy}",
        "\n".join(parts_tex),
        "\\end{document}",
    ]
    open(os.path.join(out, "main.tex"), "w", encoding="utf-8").write("\n".join(main_tex) + "\n")
    print(f"[merge] 工程已生成：{out}")

    if args.no_build:
        return 0
    for i in (1, 2):
        proc = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                              cwd=out, capture_output=True, text=True)
        if proc.returncode != 0:
            log = os.path.join(out, "main.log")
            tail = "\n".join(open(log, encoding="utf-8", errors="ignore").readlines()[-25:])
            print(f"[merge][FAIL] 第 {i} 遍编译失败\n{tail}", file=sys.stderr)
            return proc.returncode

    import pymupdf
    doc = pymupdf.open(os.path.join(out, "main.pdf"))
    toc = doc.get_toc()
    print(f"[merge] pages={doc.page_count} bookmarks={len(toc)} "
          f"levels={ {lvl: sum(1 for t in toc if t[0]==lvl) for lvl in {t[0] for t in toc}} }")
    doc.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
