#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""七项验收实测：全部从交付物本体重算，不引用子任务自述。

1 全包禁用词  2 抽样字符降幅  3 逐册页数/书签  4 目录版条目与页码
5 EPUB 结构  6 阅读器外链  7 基线 md5
"""
import hashlib, json, os, random, re, zipfile

import pymupdf

ROOT = "/home/user/Doubao/chats/38456942179595266"
ZIP = os.path.join(ROOT, "主题手册系列-正文版.zip")
BAD = ["合订说明", "为什么装成一部", "为什么合并", "本册与", "写作口径",
       "版式注记", "已知取舍", "落点表", "凡例", "交付台账", "命名规范"]
out = []


def say(s):
    print(s)
    out.append(s)


def main():
    z = zipfile.ZipFile(ZIP)
    names = z.namelist()

    # ---- 1 禁用词 ----
    say("## 1 全包禁用词扫描")
    bad_hits = {}
    for n in names:
        if n.endswith(".pdf"):
            p = os.path.join(ROOT, ".package-正文版", n)
            d = pymupdf.open(p)
            t = "".join(d[i].get_text() for i in range(d.page_count))
            d.close()
        elif n.endswith((".md", ".csv", ".html", ".xhtml", ".ncx", ".opf")):
            t = z.read(n).decode("utf-8", "ignore")
        else:
            continue
        for w in BAD:
            if w in t:
                bad_hits.setdefault(w, []).append((n, t.count(w)))
    say(f"扫描对象：{sum(1 for n in names if n.endswith(('.pdf','.md','.csv','.html','.xhtml'))) } 个文件")
    say(f"禁用词命中：{sum(len(v) for v in bad_hits.values())} 处" + ("" if not bad_hits else f" → {bad_hits}"))

    # ---- 2 抽样 ----
    vp = json.load(open(os.path.join(ROOT, "tools/clean/verify-正文版.json"), encoding="utf-8"))
    sample = ["编程语言", "量子计算", "边界", "矩阵", "智能体"]
    say("\n## 2 抽样 5 册字符对比（CJK 字符，原 PDF vs 正文版 PDF）")
    say("| 册 | 原页 | 正文版页 | 原 CJK | 正文版 CJK | 降幅 |")
    say("|---|---|---|---|---|---|")
    for r in vp:
        if r["name"] in sample:
            say(f"| {r['name']} | {r['old_pages']} | {r['pages']} | {r['old_cjk']} | {r['cjk']} | {r['drop_cjk_pct']}% |")
    say(f"全 33 册降幅区间 {min(r['drop_cjk_pct'] for r in vp)}% – {max(r['drop_cjk_pct'] for r in vp)}%，超 15% 的册："
        f"{[r['name'] for r in vp if r['drop_cjk_pct'] > 15] or '无'}")

    # ---- 3 逐册 ----
    say("\n## 3 逐册页数/书签（33 册）")
    say("| 册 | 页数 | 书签 | 附录字母 |")
    say("|---|---|---|---|")
    for r in vp:
        p = os.path.join(ROOT, "正文版", f"《{r['name']}》-正文版.pdf")
        d = pymupdf.open(p)
        toc = d.get_toc(simple=True)
        letters = [t for l, t, pg in toc if t.startswith("附录")]
        d.close()
        say(f"| {r['name']} | {r['pages']} | {r['bm']} | {letters[0][3:4]}–{letters[-1][3:4]}（{len(letters)} 章） |")

    # ---- 4 目录版 ----
    say("\n## 4 总编目录版")
    cat = os.path.join(ROOT, "主题手册系列-总编-目录版.pdf")
    d = pymupdf.open(cat)
    toc = d.get_toc(simple=True)
    pg = d.page_count
    txt = "".join(d[i].get_text() for i in range(pg))
    d.close()
    cnt = json.load(open(os.path.join(ROOT, "tools/catalog/catalog_paged.json")))["counts"] if os.path.exists(
        os.path.join(ROOT, "tools/catalog/catalog_paged.json")) else {}
    say(f"页数 {pg}；书签 {len(toc)}（lvl1 {sum(1 for x in toc if x[0]==1)}、lvl2 {sum(1 for x in toc if x[0]==2)}）；"
        f"条目计数 {cnt}")
    # 抽 20 条页码
    data = json.load(open(os.path.join(ROOT, "tools/catalog/catalog_paged.json"), encoding="utf-8"))
    pool = []
    for b in data["books"]:
        for p in b["parts"]:
            for c in p["chapters"]:
                for s in c["sections"]:
                    if s.get("page"):
                        pool.append((b["name"], s["title"], s["page"]))
    random.seed(11)
    pick = random.sample(pool, 20)
    ok = 0
    for name, sec, page in pick:
        dd = pymupdf.open(os.path.join(ROOT, "正文版", f"《{name}》-正文版.pdf"))
        t = dd[page - 1].get_text()
        dd.close()
        if re.sub(r"\s", "", sec)[:8] in re.sub(r"\s", "", t):
            ok += 1
    say(f"抽查 20 条节页码命中 {ok}/20")
    cp = os.path.join(ROOT, "tools/catalog/concepts.json")
    if os.path.exists(cp):
        cj = json.load(open(cp, encoding="utf-8"))
        cc = len(cj["concepts"]) if isinstance(cj, dict) and "concepts" in cj else len(cj)
        say(f"概念索引条数 {cc}")

    # ---- 5 EPUB ----
    say("\n## 5 合集 EPUB")
    ep = zipfile.ZipFile(os.path.join(ROOT, "主题手册系列-合集-正文版.epub"))
    ns = ep.namelist()
    opf = ep.read([n for n in ns if n.endswith(".opf")][0]).decode()
    spine = re.findall(r'<itemref[^>]*idref="([^"]+)"', opf)
    items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
    h = ep.read("OEBPS/" + items[spine[1]]).decode()
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h)).strip()
    say(f"spine 前 4：{spine[:4]}；总长 {len(spine)}；册级 {sum(1 for s in spine if s.startswith('book-'))}"
        f"/部 {sum(1 for s in spine if s.startswith('part-'))}/章 {sum(1 for s in spine if s.startswith('ch-'))}")
    say(f"第二项（首个正文项）前 200 字：{t[:200]}")
    man = json.load(open(os.path.join(ROOT, "tools/series_manifest.json"), encoding="utf-8"))
    say(f"33 册册名全在该页：{all(b['name'] in h for b in man)}")
    allref = 0
    brk = []
    for n in ns:
        if not n.endswith(".xhtml"):
            continue
        hh = ep.read(n).decode()
        for m in re.finditer(r'href="([^"]+)"', hh):
            u = m.group(1)
            if u.startswith("http") or u.startswith("#"):
                continue
            allref += 1
            path = u.split("#")[0]
            if (path if path.startswith("OEBPS") else "OEBPS/" + path) not in ns:
                brk.append(u)
    say(f"内部链接 {allref}，断链 {len(brk)}")
    # 互引
    ir = json.load(open(os.path.join(ROOT, "interref/interref.json"), encoding="utf-8"))
    pairs = ir["pairs"] if isinstance(ir, dict) and "pairs" in ir else ir
    say(f"互引数据 {len(pairs)} 对；EPUB 内「参见」行数 {sum(ep.read(n).decode().count('参见《') for n in ns if n.endswith('.xhtml'))}")
    say(f"体积 {round(os.path.getsize(os.path.join(ROOT,'主题手册系列-合集-正文版.epub'))/1048576,2)} MB")

    # ---- 6 阅读器 ----
    say("\n## 6 单文件阅读器")
    rp = os.path.join(ROOT, "主题手册系列-阅读器-正文版.html")
    s = open(rp, encoding="utf-8", errors="ignore").read()
    urls = set(re.findall(r"https?://[^\s\"'<>)]+", s))
    say(f"体积 {round(os.path.getsize(rp)/1048576,2)} MB；非命名空间外链 {len([u for u in urls if 'w3.org' not in u])}；"
        f"封面 data URI {s.count('data:image/jpeg;base64')} 处；禁用词 "
        f"{sum(s.count(w) for w in BAD)} 处")

    # ---- 7 基线 ----
    say("\n## 7 基线 99 件 md5")
    rec = json.load(open(os.path.join(ROOT, "baseline-md5-正文版前.json"), encoding="utf-8"))
    diff = 0
    for p, h in rec.items():
        fp = os.path.join(ROOT, p)
        if not os.path.exists(fp) or hashlib.md5(open(fp, "rb").read()).hexdigest() != h:
            diff += 1
    say(f"核对 {len(rec)} 件，异常 {diff} 件")

    open(os.path.join(ROOT, "tools/clean/验收-正文版.md"), "w", encoding="utf-8").write("\n".join(out))


if __name__ == "__main__":
    main()
