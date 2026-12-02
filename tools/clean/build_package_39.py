#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""组装 主题手册系列-39册.zip：
00_交付说明.md
01_总编目录版/      目录版 PDF（39 册）
02_前史六卷/        00-1…00-6 正文版 PDF（6）
03_分册正文版/      33 册正文版 PDF
06_清单与验收/      39 册清单 csv/md、清洗清单、验收记录
07_封面-前史/       六册封面 JPEG（1200×1800）

口径：自本轮起只出 HTML + PDF 两版，EPUB 不再更新，故不入包。
"""
import csv, json, os, shutil, sys, zipfile

ROOT = "/home/user/Doubao/chats/38456942179595266"
STAGE = os.path.join(ROOT, ".package-39")
ZIP = os.path.join(ROOT, "主题手册系列-39册.zip")
BAD_EXT = (".aux", ".log", ".out", ".toc", ".bak", ".synctex.gz")


def main():
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    d1 = os.path.join(STAGE, "01_总编目录版")
    d2 = os.path.join(STAGE, "02_前史六卷")
    d3 = os.path.join(STAGE, "03_分册正文版")
    d6 = os.path.join(STAGE, "06_清单与验收")
    d7 = os.path.join(STAGE, "07_封面-前史")
    for d in (d1, d2, d3, d6, d7):
        os.makedirs(d, exist_ok=True)

    cat = os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
    if not os.path.exists(cat):
        sys.exit("缺总编目录版 PDF")
    shutil.copy2(cat, os.path.join(d1, os.path.basename(cat)))

    pre = json.load(open(os.path.join(ROOT, "tools/prereq/manifest-前史.json"), encoding="utf-8"))
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
    miss = []
    for e in pre:
        p = e["pdf"]
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(d2, os.path.basename(p)))
        else:
            miss.append(p)
    for e in man:
        p = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(d3, os.path.basename(p)))
        else:
            miss.append(p)
    if miss:
        sys.exit("缺分册：" + str(miss))

    for src in ["清洗清单.md", "清洗清单.csv", "清洗清单-前史.md",
                "tools/clean/验收-正文版.md", "tools/prereq/验收-39册.md",
                "39册清单.csv", "39册清单.md"]:
        p = os.path.join(ROOT, src)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(d6, os.path.basename(p)))

    cd = os.path.join(ROOT, "封面-前史")
    for f in sorted(os.listdir(cd)):
        if f.lower().endswith(".jpg"):
            shutil.copy2(os.path.join(cd, f), os.path.join(d7, f))

    dl = os.path.join(ROOT, "DELIVERED-39册.md")
    if os.path.exists(dl):
        shutil.copy2(dl, os.path.join(STAGE, "00_交付说明.md"))

    if os.path.exists(ZIP):
        os.remove(ZIP)
    n = 0
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for base, dirs, files in os.walk(STAGE):
            for f in sorted(files):
                full = os.path.join(base, f)
                z.write(full, os.path.relpath(full, STAGE))
                n += 1
    bad = [r for r in zipfile.ZipFile(ZIP).namelist() if r.lower().endswith(BAD_EXT)]
    print("打包文件数", n, "体积", round(os.path.getsize(ZIP) / 1048576, 1), "MB")
    print("残留编译垃圾", len(bad), bad[:5])
    for r in zipfile.ZipFile(ZIP).namelist():
        if r.endswith((".pdf",)):
            if not (r.startswith(("02_前史六卷/", "03_分册正文版/", "01_总编目录版/"))):
                print("!! 非交付 PDF:", r)


if __name__ == "__main__":
    main()
