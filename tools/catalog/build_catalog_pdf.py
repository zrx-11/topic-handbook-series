#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 tools/catalog/catalog_paged.json 生成目录版 PDF（册 / 部 / 章 / 节 + 页码）。

与 build_catalog43.py 的区别：不写死册号清单，按快照全量生成，文件名随册数。
用法：python3 tools/catalog/build_catalog_pdf.py [--dry-run]
"""
import argparse, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, add_dry_run

def esc(s):
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"),
                 ("_", r"\_"), ("$", r"\$"), ("{", r"\{"), ("}", r"\}")):
        s = s.replace(a, b)
    return s

def main():
    ap = argparse.ArgumentParser(); add_dry_run(ap); args = ap.parse_args()
    doc = load_json("tools/catalog/catalog_paged.json")
    smap = load_json("data/series-map.json")
    vmap = smap["books"]
    def _k(b):
        v = vmap.get(b.get("slug"), {})
        return (v.get("volume_order", 99), v.get("seq", 999), str(b.get("no", "")))
    books = sorted([b for b in doc["books"] if b.get("parts")], key=_k)
    n = len(books)
    out = path("catalog", f"catalog-{n}.pdf")

    L = [r"\documentclass[10pt]{article}", r"\usepackage[a4paper,margin=2cm]{geometry}",
         r"\usepackage{ctex}", r"\usepackage{xcolor}", r"\usepackage{titlesec}",
         r"\definecolor{ink}{HTML}{1B1A17}", r"\definecolor{mute}{HTML}{6B675C}",
         r"\titleformat{\section}{\normalfont\large\bfseries\color{ink}}{\thesection}{0.6em}{}",
         r"\setlength{\parindent}{0pt}", r"\setlength{\parskip}{2pt}",
         r"\usepackage{newunicodechar}"
         r"\newunicodechar{α}{\ensuremath{\alpha}}"
         r"\newunicodechar{β}{\ensuremath{\beta}}"
         r"\newunicodechar{γ}{\ensuremath{\gamma}}"
         r"\newunicodechar{δ}{\ensuremath{\delta}}"
         r"\newunicodechar{ε}{\ensuremath{\varepsilon}}"
         r"\newunicodechar{ζ}{\ensuremath{\zeta}}"
         r"\newunicodechar{η}{\ensuremath{\eta}}"
         r"\newunicodechar{θ}{\ensuremath{\theta}}"
         r"\newunicodechar{ι}{\ensuremath{\iota}}"
         r"\newunicodechar{κ}{\ensuremath{\kappa}}"
         r"\newunicodechar{λ}{\ensuremath{\lambda}}"
         r"\newunicodechar{μ}{\ensuremath{\mu}}"
         r"\newunicodechar{ν}{\ensuremath{\nu}}"
         r"\newunicodechar{ξ}{\ensuremath{\xi}}"
         r"\newunicodechar{π}{\ensuremath{\pi}}"
         r"\newunicodechar{ρ}{\ensuremath{\rho}}"
         r"\newunicodechar{σ}{\ensuremath{\sigma}}"
         r"\newunicodechar{τ}{\ensuremath{\tau}}"
         r"\newunicodechar{υ}{\ensuremath{\upsilon}}"
         r"\newunicodechar{φ}{\ensuremath{\varphi}}"
         r"\newunicodechar{χ}{\ensuremath{\chi}}"
         r"\newunicodechar{ψ}{\ensuremath{\psi}}"
         r"\newunicodechar{ω}{\ensuremath{\omega}}"
         r"\newunicodechar{Γ}{\ensuremath{\Gamma}}"
         r"\newunicodechar{Δ}{\ensuremath{\Delta}}"
         r"\newunicodechar{Θ}{\ensuremath{\Theta}}"
         r"\newunicodechar{Λ}{\ensuremath{\Lambda}}"
         r"\newunicodechar{Ξ}{\ensuremath{\Xi}}"
         r"\newunicodechar{Π}{\ensuremath{\Pi}}"
         r"\newunicodechar{Σ}{\ensuremath{\Sigma}}"
         r"\newunicodechar{Φ}{\ensuremath{\Phi}}"
         r"\newunicodechar{Ψ}{\ensuremath{\Psi}}"
         r"\newunicodechar{Ω}{\ensuremath{\Omega}}",
         r"\begin{document}",
         r"\begin{center}{\Huge\bfseries 主题手册系列}\\[6pt]",
         rf"{{\large 目录版 · {len(smap['volumes'])} 卷 {n} 册}}\\[2pt]{{\small 按学科递进编排 · 册 / 部 / 章 / 节与页码}}\end{{center}}",
         r"\vspace{6pt}\hrule\vspace{10pt}"]
    cur_vol = None
    for b in books:
        vv = vmap.get(b.get("slug"), {})
        vol = vv.get("volume", "")
        if vol != cur_vol:
            cur_vol = vol
            vt = next((v["title"] for v in smap["volumes"] if v["id"] == vol), "")
            L.append(rf"\vspace{{10pt}}{{\Large\bfseries {esc(vt)}}}\par\vspace{{2pt}}")
        L.append(rf"\textbf{{第 {esc(str(b.get('no','')))} 册\quad {esc(b.get('name',''))}}}"
                 rf"\hfill{{\small\color{{mute}}{esc(str(b.get('pages','')))} 页 · {esc(str(b.get('bookmarks','')))} 书签}}")
        for pi, part in enumerate(b.get("parts", []), 1):
            t = esc(part.get("title", "") or f"第 {pi} 部")
            L.append(rf"\hspace{{1em}}{{\small\bfseries {t}}}")
            for ch in part.get("chapters", []):
                L.append(rf"\hspace{{2em}}{esc(ch.get('title',''))}\hfill{{\small {esc(str(ch.get('page','')))}}}")
                secs = [f"{esc(s.get('title',''))}·{s.get('page','')}" for s in (ch.get("sections") or [])]
                if secs:
                    L.append(rf"\hspace{{3em}}{{\footnotesize\color{{mute}} {'；'.join(secs)}}}")
        L.append(r"\vspace{4pt}")
    L.append(r"\end{document}")
    tex = "\n".join(L)
    if args.dry_run:
        print(f"[catalog-pdf] dry-run {n} 册 -> {out}"); return
    os.makedirs(path("catalog"), exist_ok=True)
    os.makedirs(path("build"), exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path("build")) as td:
        tp = os.path.join(td, "c.tex"); open(tp, "w", encoding="utf-8").write(tex)
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "c.tex"],
                               cwd=td, capture_output=True, text=True)
            if r.returncode != 0:
                open("/tmp/catalog_debug.tex","w",encoding="utf-8").write(tex)
                log=open(os.path.join(td,"c.log"),encoding="utf-8",errors="ignore").read()
                lines=[l for l in log.splitlines() if l.startswith("!") or "Error" in l][:8]
                print("\n".join(lines)); raise SystemExit("xelatex 失败")
        os.replace(os.path.join(td, "c.pdf"), out)
    print(f"[catalog-pdf] {n} 册 -> {out}")

if __name__ == "__main__":
    main()
