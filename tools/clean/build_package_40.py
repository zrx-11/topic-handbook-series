#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""组装 40 册版交付包 主题手册系列-40册.zip：

00_交付说明.md
01_总编目录版/            目录版 PDF（40 册）
02_前史七卷/              00-1…00-7 正文版 PDF（7）
03_分册正文版/            33 册正文版 PDF
04_合集正文版/            合集 EPUB
05_阅读器正文版/          单文件 HTML
06_清单与验收/            40 册清单 csv/md、清洗清单 md/csv、验收报告
07_封面-前史/             七册封面 JPEG（1200×1800）

打包前逐项校验；打包后扫残留扩展名与非交付 PDF。
"""
import csv, json, os, shutil, sys, zipfile

ROOT = "/home/user/Doubao/chats/38456942179595266"
STAGE = os.path.join(ROOT, ".package-40")
ZIP = os.path.join(ROOT, "主题手册系列-40册.zip")
BAD_EXT = (".aux", ".log", ".out", ".toc", ".bak", ".synctex.gz")


def main():
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    d1 = os.path.join(STAGE, "01_总编目录版")
    d2 = os.path.join(STAGE, "02_前史七卷")
    d3 = os.path.join(STAGE, "03_分册正文版")
    d4 = os.path.join(STAGE, "04_合集正文版")
    d5 = os.path.join(STAGE, "05_阅读器正文版")
    d6 = os.path.join(STAGE, "06_清单与验收")
    d7 = os.path.join(STAGE, "07_封面-前史")
    for d in (d1, d2, d3, d4, d5, d6, d7):
        os.makedirs(d, exist_ok=True)

    # 01 目录版
    cat = os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
    if not os.path.exists(cat):
        sys.exit("缺总编目录版 PDF")
    shutil.copy2(cat, os.path.join(d1, os.path.basename(cat)))

    # 02 前史七卷
    pre = json.load(open(os.path.join(ROOT, "tools/prereq/manifest-前史.json"), encoding="utf-8"))
    miss = []
    for e in pre:
        p = e["pdf"]
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(d2, os.path.basename(p)))
        else:
            miss.append(p)
    if miss:
        sys.exit("缺前史分册：" + str(miss))

    # 03 33 册
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
    for e in man:
        p = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        if not os.path.exists(p):
            miss.append(p)
            continue
        shutil.copy2(p, os.path.join(d3, os.path.basename(p)))
    if miss:
        sys.exit("缺分册：" + str(miss))

    # 04/05
    for src, dst in [("主题手册系列-合集-正文版.epub", d4),
                     ("主题手册系列-阅读器-正文版.html", d5)]:
        p = os.path.join(ROOT, src)
        if not os.path.exists(p):
            sys.exit("缺 " + src)
        shutil.copy2(p, os.path.join(dst, os.path.basename(p)))

    # 06 清单与验收
    for src in ["清洗清单.md", "清洗清单.csv", "清洗清单-前史.md",
                "tools/clean/验收-正文版.md", "tools/prereq/验收-40册.md"]:
        p = os.path.join(ROOT, src)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(d6, os.path.basename(p)))
    tbl = os.path.join(ROOT, "tools/catalog/_work/table40.md")
    if os.path.exists(tbl):
        shutil.copy2(tbl, os.path.join(d6, "40册对照表.md"))

    # 33 册清洗后实测页数/书签（verify-正文版.json），不用原始 manifest 旧值
    vp = {x["name"]: x for x in json.load(
        open(os.path.join(ROOT, "tools/clean/verify-正文版.json"), encoding="utf-8"))}
    rows = []
    for e in pre:
        rows.append([e["no"], e["full"], "前史七卷", e["pages"], e["bookmarks"], "是"])
    for e in man:
        rec = vp.get(e["name"], {})
        rows.append(["-", e["name"], e["category"], rec.get("pages", ""),
                     rec.get("bm", ""), "是"])
    with open(os.path.join(d6, "40册清单.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["编号", "册名", "分类", "清洗后页数", "清洗后书签", "是否清洗"])
        w.writerows(rows)

    # 07 封面
    cd = os.path.join(ROOT, "封面-前史")
    if os.path.isdir(cd):
        for f in sorted(os.listdir(cd)):
            if f.lower().endswith(".jpg"):
                shutil.copy2(os.path.join(cd, f), os.path.join(d7, f))

    dl = os.path.join(ROOT, "DELIVERED-40册.md")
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
        if r.endswith(".pdf") and not (r.startswith("02_前史七卷/") or r.startswith("03_分册正文版/")
                                       or r.startswith("01_总编目录版/")):
            print("!! 非交付 PDF:", r)


if __name__ == "__main__":
    main()
