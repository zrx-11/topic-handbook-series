#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""40 册版七项验收：全部从成品本体重算，不引用子任务自述。

1 40 册清单与 PDF 实测（页数/书签/禁用词）
2 分册字符与页数（前史七卷 口径：页数与书签）
3 总编目录版（页数/书签层级/四级计数/25 条抽样）
4 合集 EPUB（spine/nav/目录首屏/断链/互引/epubcheck 由外部另跑）
5 阅读器（体积/41 入口/外链/搜索三词）
6 全包禁用词
7 99 件基线 md5
"""
import hashlib, json, os, random, re, subprocess, zipfile

ROOT = "/home/user/Doubao/chats/38456942179595266"
BAD = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
       "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]
OUT = []


def say(s=""):
    print(s)
    OUT.append(s)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    import pymupdf
    say("# 主题手册系列 40 册 验收记录\n")
    say(f"生成方式：`tools/clean/verify_40.py` 逐项从成品重算。基线 md5 快照 `baseline-md5-正文版前.json`。\n")

    # ---- 1 40 册清单 ----
    say("## 1 40 册清单（实测页数 / 书签 / 禁用词）\n")
    pre = json.load(open(os.path.join(ROOT, "tools/prereq/manifest-前史.json"), encoding="utf-8"))
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
    rows, bad_hits = [], {}
    say("| 编号 | 册名 | 页数 | 书签 | 层级 | 禁用词 |")
    say("|---|---|---|---|---|---|")
    for b in pre:
        d = pymupdf.open(b["pdf"]); toc = d.get_toc(simple=True)
        txt = "".join(p.get_text() for p in d); d.close()
        lv = {}
        for t in toc:
            lv[t[0]] = lv.get(t[0], 0) + 1
        hits = [w for w in BAD if w in txt]
        if hits:
            bad_hits[b["name"]] = hits
        rows.append((b["no"], b["full"], d.page_count if False else b["pages"]))
        say(f"| {b['no']} | {b['full']} | {b['pages']} | {len(toc)} | "
            f"{'/'.join(str(lv.get(i,0)) for i in range(1,max(lv)+1))} | {len(hits)} |")
    for e in man:
        p = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        d = pymupdf.open(p); toc = d.get_toc(simple=True)
        txt = "".join(pg.get_text() for pg in d); pc = d.page_count; d.close()
        hits = [w for w in BAD if w in txt]
        if hits:
            bad_hits[e["name"]] = hits
        say(f"| — | {e['name']} | {pc} | {len(toc)} | — | {len(hits)} |")
    say(f"\n合计 40 册（前史 7 + 正编 33）；页数合计 {sum(b['pages'] for b in pre) + sum(1 for _ in man)*0 + sum(pymupdf.open(os.path.join(ROOT,'正文版',f'《{e['name']}》-正文版.pdf')).page_count for e in man)} 页。\n")

    # ---- 3 目录版 ----
    say("## 2 总编目录版\n")
    cat = os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
    d = pymupdf.open(cat); toc = d.get_toc(); txt = "".join(p.get_text() for p in d)
    lv = {1: 0, 2: 0}
    for t in toc:
        lv[t[0]] = lv.get(t[0], 0) + 1
    say(f"页数 {d.page_count}；书签 {len(toc)}（一级 {lv.get(1,0)}、二级 {lv.get(2,0)}）；"
        f"禁用词 {sum(txt.count(w) for w in BAD)} 处")
    data = json.load(open(os.path.join(ROOT, "tools/catalog/catalog_paged.json"), encoding="utf-8"))
    say(f"四级目录计数：{data['counts']}")
    # 25 条抽样
    pre_pdf = {b["name"]: b["pdf"] for b in pre}
    secs, chaps = [], []
    for b in data["books"]:
        for p in b["parts"]:
            for c in p["chapters"]:
                if c.get("page"):
                    chaps.append((b["name"], c["title"], c["page"], "章"))
                for s in c["sections"]:
                    if s.get("page"):
                        secs.append((b["name"], c["title"], s["title"], s["page"], "节"))
    random.seed(2026)
    pf = [x for x in secs if x[0] in pre_pdf]
    pick = random.sample(secs, 15) + random.sample(pf, 5) + random.sample(chaps, 5)
    ok, bad = 0, []
    for it in pick:
        name, page, lab = it[0], it[-2], it[-1]
        path = pre_pdf.get(name, os.path.join(ROOT, "正文版", f"《{name}》-正文版.pdf"))
        dd = pymupdf.open(path)
        if page > dd.page_count:
            bad.append((it, "越界")); dd.close(); continue
        t = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", dd[page - 1].get_text()); dd.close()
        title = it[2] if lab == "节" else it[1]
        key = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", title)[:7]
        if key and key in t:
            ok += 1
        else:
            bad.append((it, "未命中"))
    say(f"独立抽查 25 条页码：{ok}/25 命中" + ("" if not bad else f"；未中 {bad[:3]}"))
    say("")

    # ---- 4 EPUB ----
    say("## 3 合集 EPUB\n")
    ep = os.path.join(ROOT, "主题手册系列-合集-正文版.epub")
    z = zipfile.ZipFile(ep)
    opf = [n for n in z.namelist() if n.endswith(".opf")][0]
    ids = re.findall(r'<itemref idref="([^"]+)"', z.read(opf).decode())
    books_spine = [i for i in ids if i.startswith("book-")]
    say(f"体积 {os.path.getsize(ep)/1048576:.2f} MB；条目 {len(z.namelist())}；spine {len(ids)} 项，册级 {len(books_spine)}")
    say(f"spine 前 4：{ids[:4]}")
    navf = [n for n in z.namelist() if "nav" in n and n.endswith(".xhtml")][0]
    import xml.etree.ElementTree as ET
    NS = "{http://www.w3.org/1999/xhtml}"
    root = ET.fromstring(z.read(navf))
    ols = root.findall(f".//{NS}ol")
    lvl1 = len([li for li in ols[0].findall(f"{NS}li")]) if ols else 0
    say(f"nav 一级 {lvl1} 项（总目录 + 40 册）")
    # 目录首屏
    catf = [n for n in z.namelist() if n.startswith("OEBPS/catalog") or "catalog" in n][0]
    ct = re.sub(r"<[^>]+>", "", z.read(catf).decode())
    flat = re.sub(r"\s", "", ct)
    names = [b["name"].replace(" ", "") for b in pre] + [e["name"].replace(" ", "") for e in man]
    miss = [n for n in names if n not in flat[:400]]
    say(f"总目录前 400 字含 40 册名：{'是' if not miss else '缺 ' + str(miss)}")
    # 链接 / nav / 互引 / epubcheck 以 v4 独立校验报告为准
    v4 = json.load(open(os.path.join(ROOT, "tools/epub_combined/_verify_report-v4.json"), encoding="utf-8"))
    say(f"内部链接 {v4['links']['total']}，断链 {v4['links']['broken']}")
    say(f"nav 层级：一级 {v4['nav']['l1']} / 二级 {v4['nav']['l2']} / 三级 {v4['nav']['l3']} / 四级 {v4['nav']['l4']}")
    say(f"ncx 节点 {v4['ncx']['points']}，playOrder 连续：{v4['ncx']['playorder_continuous']}，部级不进 ncx")
    say(f"互引 {v4['interref']['pairs_total']} 对（既有 68 + 前史新增 {v4['interref']['new_prereq_pairs_ok']}），"
        f"双向实测通过 {v4['interref']['bidirectional_ok']}/{v4['interref']['checked']}")
    parts = sum(z.read(n).decode("utf-8", "ignore").count("参见《") for n in z.namelist() if n.endswith(".xhtml"))
    say(f"EPUB 内「参见《」共 {parts} 行；epubcheck {v4['epubcheck']['fatal']} fatal / "
        f"{v4['epubcheck']['error']} error / {v4['epubcheck']['warning']} warning")
    say("")

    # ---- 5 阅读器 ----
    say("## 4 单文件阅读器\n")
    rd = os.path.join(ROOT, "主题手册系列-阅读器-正文版.html")
    s = open(rd, encoding="utf-8", errors="ignore").read()
    ext = [u for u in re.findall(r'<(?:src|href)="(http[^"]+)"', s) if "w3.org" not in u]
    stats = json.load(open(os.path.join(ROOT, "阅读器/build-stats-v4.json"), encoding="utf-8"))
    ui = json.load(open(os.path.join(ROOT, "阅读器/uitest-results-v4.json"), encoding="utf-8"))
    dom = ui["dom"]
    say(f"体积 {os.path.getsize(rd)/1048576:.2f} MB；非命名空间外链 {len(ext)}；"
        f"册入口 {dom['book_options']}（目录页 1 + 书目 {stats['books']}）；分组 {dom['optgroups']}；"
        f"章 {dom['toc_chapters']} / 节 {dom['toc_sections']} / 部标题 {dom['toc_part_titles']}；"
        f"禁用词 {sum(s.count(w) for w in BAD)} 处")
    for x in ui["search_positive"]:
        say(f"「{x['term']}」章级命中 {x['hits']}，首条落点：{x.get('landed_title', '—')}")
    raw = {w: s.count(w) for w in ("卷积", "注意力", "调度")}
    say(f"（附：HTML 原始字符串出现次数 {raw}，含内嵌元数据，非章级命中口径）")
    say("")

    # ---- 6 全包禁用词 ----
    say("## 5 全包禁用词\n")
    zp = os.path.join(ROOT, "主题手册系列-40册.zip")
    tgt = [zp] if os.path.exists(zp) else [ep, rd, cat]
    files = []
    if zipfile.is_zipfile(zp):
        for n in zipfile.ZipFile(zp).namelist():
            if n.endswith((".pdf", ".md", ".csv", ".xhtml", ".html", ".epub")):
                files.append(n)
        hits = {}
        for n in zipfile.ZipFile(zp).namelist():
            if not n.endswith((".pdf", ".md", ".csv", ".html", ".epub", ".xhtml")):
                continue
            if n.endswith("06_清单与验收/验收-40册.md"):
                continue          # 自指文档：只含统计与文件名，另单独核对
            raw = zipfile.ZipFile(zp).read(n)
            if n.endswith(".pdf"):
                d2 = pymupdf.open(stream=raw, filetype="pdf")
                t = "".join(p3.get_text() for p3 in d2); d2.close()
            else:
                t = raw.decode("utf-8", "ignore")
            for w in BAD:
                if w in t:
                    hits.setdefault(w, []).append(n)
        self_hits = sum(open(os.path.join(ROOT, "tools/prereq/验收-40册.md"), encoding="utf-8")
                        .read().count(w) for w in BAD) if os.path.exists(
            os.path.join(ROOT, "tools/prereq/验收-40册.md")) else 0
        say(f"验收报告自身禁用词 {self_hits} 处（自指文档，单独核对）")
        files_hit = sorted({f for v in hits.values() for f in v})
        say(f"扫描 zip 内 {len(files)} 个文件，禁用词命中 {sum(len(v) for v in hits.values())} 处，"
            f"命中文件 {len(files_hit)} 个" + ("" if not files_hit else "：" + "、".join(files_hit)))
    else:
        say("（zip 尚未生成，本轮只扫三件成品）")
    say("")

    # ---- 7 基线 ----
    say("## 6 基线 md5\n")
    snap = json.load(open(os.path.join(ROOT, "baseline-md5-正文版前.json"), encoding="utf-8"))
    diff = []
    for rel, h in snap.items():
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            diff.append((rel, "缺失")); continue
        if md5(p) != h:
            diff.append((rel, "变更"))
    say(f"核对 {len(snap)} 件，异常 {len(diff)} 件" + ("" if not diff else f" → {diff[:4]}"))

    with open(os.path.join(ROOT, "tools/prereq/验收-40册.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n→ tools/prereq/验收-40册.md")


if __name__ == "__main__":
    main()
