#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""39 册版验收：全部从成品本体重算。

1 39 册清单（页数/书签/禁用词）
2 总编目录版（页数/书签/四级计数/25 条抽样/旧编号残留）
3 阅读器 HTML（体积/册数/外链/PDF 链接/旧口径残留）
4 pdf-links.json（39 条 + 验证状态）
5 全包禁用词（39 册包 + HTML 包）
6 99 件基线 md5
7 EPUB 留档状态（不再更新）
"""
import datetime, hashlib, json, os, random, re, zipfile
import pymupdf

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
    say("# 主题手册系列 39 册 验收记录\n")
    say("口径：前史六卷 00-1…00-6（前置册已并入合订本）+ 正编 33 册；本轮起只出 HTML + PDF，EPUB 不再更新。\n")

    pre = json.load(open(os.path.join(ROOT, "tools/prereq/manifest-前史.json"), encoding="utf-8"))
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))

    say("## 1 39 册清单\n")
    say("| 编号 | 册名 | 页数 | 书签 | 层级 | 禁用词 |")
    say("|---|---|---|---|---|---|")
    total = 0
    for b in pre:
        d = pymupdf.open(b["pdf"]); toc = d.get_toc(simple=True)
        pages = d.page_count; txt = "".join(p.get_text() for p in d); d.close()
        lv = {}
        for t in toc:
            lv[t[0]] = lv.get(t[0], 0) + 1
        total += pages
        say(f"| {b['no']} | {b['full']} | {pages} | {len(toc)} | "
            f"{'/'.join(str(lv.get(i, 0)) for i in range(1, max(lv) + 1))} | "
            f"{sum(txt.count(w) for w in BAD)} |")
    for e in man:
        p = os.path.join(ROOT, "正文版", f"《{e['name']}》-正文版.pdf")
        d = pymupdf.open(p); toc = len(d.get_toc()); pages = d.page_count
        txt = "".join(pg.get_text() for pg in d); d.close()
        total += pages
        say(f"| — | {e['name']} | {pages} | {toc} | — | {sum(txt.count(w) for w in BAD)} |")
    say(f"\n合计 39 册 / {total} 页。\n")

    say("## 2 总编目录版\n")
    cat = os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
    d = pymupdf.open(cat); toc = d.get_toc(); txt = "".join(p.get_text() for p in d)
    lv = {}
    for t in toc:
        lv[t[0]] = lv.get(t[0], 0) + 1
    data = json.load(open(os.path.join(ROOT, "tools/catalog/catalog_paged.json"), encoding="utf-8"))
    say(f"页数 {d.page_count}；书签 {len(toc)}（一级 {lv.get(1, 0)}、二级 {lv.get(2, 0)}）；四级计数 {data['counts']}")
    say(f"旧口径残留：00-7 {txt.count('00-7')} 处、七卷 {txt.count('七卷')} 处、"
        f"四十册 {txt.count('四十册')} 处、读懂 Transformer 之前 {txt.count('读懂 Transformer 之前')} 处")
    pre_pdf = {b["name"]: b["pdf"] for b in pre}
    secs, chaps = [], []
    for b in data["books"]:
        for p in b["parts"]:
            for c in p["chapters"]:
                if c.get("page"):
                    chaps.append((b["name"], c["title"], c["page"]))
                for s in c["sections"]:
                    if s.get("page"):
                        secs.append((b["name"], s["title"], s["page"]))
    random.seed(39)
    pf = [x for x in secs if x[0] in pre_pdf]
    pick = random.sample(secs, 15) + random.sample(pf, 5) + random.sample(chaps, 5)
    ok, bad = 0, []
    for name, title, page in pick:
        path = pre_pdf.get(name, os.path.join(ROOT, "正文版", f"《{name}》-正文版.pdf"))
        dd = pymupdf.open(path)
        if page > dd.page_count:
            dd.close(); bad.append((name, title, page)); continue
        t = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", dd[page - 1].get_text()); dd.close()
        k = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", title)[:7]
        if k and k in t:
            ok += 1
        else:
            bad.append((name, title, page))
    say(f"独立抽查 25 条页码：{ok}/25" + ("" if not bad else f"；未中 {bad[:3]}"))
    say("")

    say("## 3 阅读器 HTML\n")
    rd = None
    for f in ("主题手册系列-阅读器-39册.html", "主题手册系列-阅读器-40册.html"):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            rd = p
            break
    s = open(rd, encoding="utf-8", errors="ignore").read()
    ext = [u for u in re.findall(r'<(?:src|href)="(http[^"]+)"', s) if "w3.org" not in u]
    urls = len(re.findall(r"https://aka\.doubaocdn\.com/s/", s))
    say(f"成品 {os.path.basename(rd)}；体积 {os.path.getsize(rd)/1048576:.2f} MB；"
        f"内嵌 PDF 链接 {urls} 条；静态外链 {len(ext)}；禁用词 {sum(s.count(w) for w in BAD)} 处")
    for w in ("40 册", "40册", "四十册", "00-7"):
        if s.count(w):
            say(f"!! 残留「{w}」{s.count(w)} 处")
    say("")

    say("## 4 pdf-links.json\n")
    links = json.load(open(os.path.join(ROOT, "pdf-links.json"), encoding="utf-8"))
    badlinks = [x for x in links if not x.get("ok")]
    say(f"{len(links)} 条；ok={len(links) - len(badlinks)}；失败 {len(badlinks)}；"
        f"页数合计 {sum(x['pages'] for x in links)}；首末编号 {links[0]['no']}…{links[-1]['no']}")
    say("")

    say("## 5 全包禁用词\n")
    for path in (os.path.join(ROOT, "主题手册系列-39册.zip"),
                 os.path.join(ROOT, "主题手册系列-HTML版.zip")):
        if not os.path.exists(path):
            say(f"（{os.path.basename(path)} 尚未生成）")
            continue
        z = zipfile.ZipFile(path)
        hits, files = {}, 0
        for n in z.namelist():
            if not n.endswith((".pdf", ".md", ".csv", ".html", ".xhtml", ".json")):
                continue
            if n.endswith("验收-39册.md"):
                continue
            files += 1
            raw = z.read(n)
            if n.endswith(".pdf"):
                d2 = pymupdf.open(stream=raw, filetype="pdf")
                t = "".join(p3.get_text() for p3 in d2); d2.close()
            else:
                t = raw.decode("utf-8", "ignore")
            for w in BAD:
                if w in t:
                    hits.setdefault(w, []).append(n)
        say(f"{os.path.basename(path)}：扫 {files} 个文件，命中 {sum(len(v) for v in hits.values())} 处"
            + ("" if not hits else " → " + "、".join(sorted({f for v in hits.values() for f in v}))))
    rpt = os.path.join(ROOT, "tools/prereq/验收-39册.md")
    self_hits = sum(open(rpt, encoding="utf-8").read().count(w) for w in BAD) if os.path.exists(rpt) else 0
    say(f"验收报告自身禁用词 {self_hits} 处（自指文档，单独核对）")
    say("")

    say("## 6 基线 md5\n")
    snap = json.load(open(os.path.join(ROOT, "baseline-md5-正文版前.json"), encoding="utf-8"))
    diff = []
    for rel, h in snap.items():
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            diff.append((rel, "缺失"))
        elif md5(p) != h:
            diff.append((rel, "变更"))
    say(f"核对 {len(snap)} 件，异常 {len(diff)} 件" + ("" if not diff else f" → {diff[:4]}"))
    say("")

    say("## 7 EPUB 留档\n")
    ep = os.path.join(ROOT, "主题手册系列-合集-正文版.epub")
    if os.path.exists(ep):
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(ep)).strftime("%Y-%m-%d %H:%M")
        say(f"`主题手册系列-合集-正文版.epub` 作为 40 册存档保留（{os.path.getsize(ep)/1048576:.2f} MB，mtime {mt}），"
            "按新口径不再更新，也不进 39 册交付包。")
    else:
        say("EPUB 已移除。")

    open(os.path.join(ROOT, "tools/prereq/验收-39册.md"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
    print("\n→ tools/prereq/验收-39册.md")


if __name__ == "__main__":
    main()
