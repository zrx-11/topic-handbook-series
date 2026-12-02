#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""组装 主题手册系列-正文版.zip：01 总编目录版 / 02 分册正文版(33) / 03 合集正文版.epub
/ 04 阅读器正文版.html / 05 清洗清单（md+csv）。

打包前逐项校验存在性；打包后扫描残留扩展名（aux/log/out/toc/bak/pdf，分册 PDF 除外）。
"""
import json, os, shutil, sys, zipfile

ROOT = "/home/user/Doubao/chats/38456942179595266"
STAGE = os.path.join(ROOT, ".package-正文版")
ZIP = os.path.join(ROOT, "主题手册系列-正文版.zip")
BAD_EXT = (".aux", ".log", ".out", ".toc", ".bak", ".synctex.gz")


def main():
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    d1 = os.path.join(STAGE, "01_总编目录版")
    d2 = os.path.join(STAGE, "02_分册正文版")
    d3 = os.path.join(STAGE, "03_合集正文版")
    d4 = os.path.join(STAGE, "04_阅读器正文版")
    d5 = os.path.join(STAGE, "05_清洗清单")
    for d in (d1, d2, d3, d4, d5):
        os.makedirs(d, exist_ok=True)

    cat = os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
    if not os.path.exists(cat):
        sys.exit("缺总编目录版 PDF")
    shutil.copy2(cat, os.path.join(d1, "主题手册系列-总编-目录版.pdf"))

    miss = []
    for e in man:
        p = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(d2, os.path.basename(p)))
        else:
            miss.append(p)
    if miss:
        sys.exit("缺分册：" + str(miss))

    for src, dst in [("主题手册系列-合集-正文版.epub", d3),
                     ("主题手册系列-阅读器-正文版.html", d4),
                     ("清洗清单.md", d5), ("清洗清单.csv", d5)]:
        p = os.path.join(ROOT, src)
        if not os.path.exists(p):
            sys.exit("缺 " + src)
        shutil.copy2(p, os.path.join(dst, os.path.basename(p)))

    dl = os.path.join(ROOT, "DELIVERED-正文版.md")
    if os.path.exists(dl):
        shutil.copy2(dl, os.path.join(STAGE, "00_交付说明.md"))

    # 打包
    if os.path.exists(ZIP):
        os.remove(ZIP)
    n = 0
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for base, dirs, files in os.walk(STAGE):
            for f in sorted(files):
                full = os.path.join(base, f)
                rel = os.path.relpath(full, STAGE)
                z.write(full, rel)
                n += 1
    # 残留检查
    bad = [r for r in zipfile.ZipFile(ZIP).namelist()
           if r.lower().endswith(BAD_EXT)]
    print("打包文件数", n, "体积", round(os.path.getsize(ZIP) / 1048576, 1), "MB")
    print("残留编译垃圾", len(bad), bad[:5])
    for r in zipfile.ZipFile(ZIP).namelist():
        if r.endswith(".pdf") and not r.startswith("02_分册正文版/"):
            print("!! 非交付 PDF:", r)


if __name__ == "__main__":
    main()
