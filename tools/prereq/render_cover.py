#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""前史七卷封面：按 cover_template.tex 填占位符 → xelatex → 1200×1800 JPEG。
用法：python3 render_cover.py            # 全部 7 张
      python3 render_cover.py 00-5       # 单张
"""
import json, os, re, subprocess, sys
import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cover_template.tex")
OUTDIR = os.path.join(ROOT, "封面-前史")
WORK = os.path.join(ROOT, "tools", "prereq", "_coverwork")

COVERS = [
    ("00-1", "数学", "一部证明演化史"),
    ("00-2", "算法", "一部代价演化史"),
    ("00-3", "操作系统", "一部调度与抽象史"),
    ("00-4", "人工智能", "一部能力演化史"),
    ("00-5", "卷积神经网络", "一部架构演化史"),
    ("00-6", "从注意力到 Transformer", "合订本"),
]


def build(no, t1, t2):
    src = open(TPL, encoding="utf-8").read()
    src = src.replace("00-NO", no).replace("TITLEA", t1).replace("TITLEB", t2)
    os.makedirs(WORK, exist_ok=True)
    tex = os.path.join(WORK, f"cover-{no}.tex")
    open(tex, "w", encoding="utf-8").write(src)
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex],
                           cwd=WORK, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout[-1500:]); raise SystemExit(f"xelatex 失败 {no}")
    pdf = os.path.join(WORK, f"cover-{no}.pdf")
    d = pymupdf.open(pdf)
    zoom = 2400 / (12 / 2.54 * 72)          # 先按 2 倍渲染，再降到 1200×1800
    pix = d[0].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    os.makedirs(OUTDIR, exist_ok=True)
    jpg = os.path.join(OUTDIR, f"{no}-{t1.replace(' ', '')}.jpg")
    from PIL import Image
    raw = f"/tmp/_cover_{no}.png"
    pix.save(raw)
    Image.open(raw).convert("RGB").resize((1200, 1800), Image.LANCZOS).save(jpg, quality=92, subsampling=0)
    d.close()
    from PIL import Image as I2
    im = I2.open(jpg)
    return jpg, im.width, im.height


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    rep = []
    for no, t1, t2 in COVERS:
        if only and no != only:
            continue
        jpg, w, h = build(no, t1, t2)
        print(f"{no}\t{t1}\t{jpg}\t{w}×{h}\t{os.path.getsize(jpg)//1024}KB")
        rep.append({"no": no, "title": t1, "sub": t2, "jpg": jpg, "w": w, "h": h})
    json.dump(rep, open(os.path.join(ROOT, "tools", "prereq", "covers.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1)
