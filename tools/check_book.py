#!/usr/bin/env python3
"""系列丛书验收脚本：python3 tools/check_book.py <book_dir>
检查：编译错误/Overfull、页数与书签、章目页码、每章固定结构块、
落点表节号与真实节号是否对齐。只读，不修改任何文件。"""
import re, sys, os, glob

def main(d):
    ok = True
    log = os.path.join(d, 'main.log')
    errs = over = under = 0
    if os.path.exists(log):
        txt = open(log, encoding='utf-8', errors='ignore').read()
        errs = len(re.findall(r'(?m)^!', txt))
        over = txt.count('Overfull \\hbox')
        under = txt.count('Underfull \\hbox')
    else:
        print('FAIL: main.log 不存在'); ok = False
    print(f'[log] error={errs} overfull={over} underfull={under}')
    if errs or over: ok = False

    pages = toc = 0
    try:
        import pymupdf
        doc = pymupdf.open(os.path.join(d, 'main.pdf'))
        pages, toc = doc.page_count, len(doc.get_toc())
    except Exception as e:
        print('FAIL: pdf 打不开', e); ok = False
    print(f'[pdf] pages={pages} bookmarks={toc}')

    chapters = []
    try:
        for lvl, t, p in doc.get_toc():
            if lvl == 2: chapters.append((t.strip(), p))
    except Exception:
        pass
    print(f'[toc] 章级条目 {len(chapters)} 个')
    for t, p in chapters: print(f'      p{p:>3}  {t}')

    # 真实节号集合
    sect = set()
    tocf = os.path.join(d, 'main.toc')
    if os.path.exists(tocf):
        raw = open(tocf, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'\\numberline \{([0-9]+(?:\.[0-9]+)+)\}', raw):
            sect.add(m.group(1))
    print(f'[sections] toc 中节号 {len(sect)} 个')

    # 每章结构块
    mark = {'part1': ['keypoint', '算例', '深入', '常见误解', '小练习', '落点'],
            'part2': ['keypoint', '算例', '深入', '史料注', '格局判断', '落点']}
    for part in ('part1', 'part2'):
        files = sorted(glob.glob(os.path.join(d, part, 'ch*.tex')))
        for f in files:
            body = open(f, encoding='utf-8', errors='ignore').read()
            miss = [k for k in mark[part] if k not in body]
            nsec = len(re.findall(r'\\section\{', body))
            own = part == 'part1'
            bad = []
            for line in body.splitlines():
                if '&' not in line or '\\\\' not in line: continue
                for cell in line.split('&'):
                    m = re.match(r'\s*(?:\\textbf\{)?\s*(\d{1,2}\.\d{1,2})(?![\d.])', cell)
                    if m and m.group(1) not in sect: bad.append(m.group(1))
            flags = []
            if miss: flags.append('缺:' + '/'.join(miss))
            if not (7 <= nsec <= 10): flags.append(f'节数={nsec}(非3-6节+4结构节)')
            if bad: flags.append('落点表节号不存在:' + ','.join(sorted(set(bad))))
            tag = 'OK  ' if not flags else 'WARN'
            if flags: ok = False
            print(f'[{tag}] {os.path.basename(f)} sections={nsec} ' + ('; '.join(flags)))
    print('==> ' + ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1

def series(d, min_pages=0, max_pages=10**9, min_bookmarks=0, expect_top=None):
    """系列级验收（总编 / 合集）：只查通用项，不套 21 章与附录 D=20 等分册专属口径。
    检查：log 中 error / Overfull、物理页区间、书签总数、一级书签数量与页码单调递增。"""
    ok = True
    log = os.path.join(d, 'main.log')
    errs = over = under = 0
    if os.path.exists(log):
        txt = open(log, encoding='utf-8', errors='ignore').read()
        errs = len(re.findall(r'(?m)^!', txt))
        over = txt.count('Overfull \\hbox')
        under = txt.count('Underfull \\hbox')
    else:
        print('FAIL: main.log 不存在'); ok = False
    print(f'[log] error={errs} overfull={over} underfull={under}')
    if errs or over: ok = False

    pages = toc = 0
    tops = []
    try:
        import pymupdf
        doc = pymupdf.open(os.path.join(d, 'main.pdf'))
        pages, toc = doc.page_count, len(doc.get_toc())
        tops = [(t.strip(), p) for lvl, t, p in doc.get_toc() if lvl == 1]
    except Exception as e:
        print('FAIL: pdf 打不开', e); ok = False
    print(f'[pdf] pages={pages} bookmarks={toc} level1={len(tops)}')

    flags = []
    if not (min_pages <= pages <= max_pages):
        flags.append(f'页数 {pages} 不在 [{min_pages},{max_pages}]')
    if toc < min_bookmarks:
        flags.append(f'书签 {toc} < {min_bookmarks}')
    if expect_top is not None and len(tops) != expect_top:
        flags.append(f'一级书签 {len(tops)} != {expect_top}')
    prev = 0
    for t, p in tops:
        if p < prev: flags.append(f'一级书签页码非递增: {t} p{p}')
        prev = p
    if flags: ok = False
    for f in flags: print('[WARN] ' + f)
    for i, (t, p) in enumerate(tops, 1):
        print(f'       L1-{i:>2} p{p:>4}  {t}')
    print('==> ' + ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('target')
    ap.add_argument('--mode', default='book', choices=['book', 'series'])
    ap.add_argument('--min-pages', type=int, default=0)
    ap.add_argument('--max-pages', type=int, default=10**9)
    ap.add_argument('--min-bookmarks', type=int, default=0)
    ap.add_argument('--expect-top', type=int, default=None)
    a = ap.parse_args()
    if a.mode == 'series':
        sys.exit(series(a.target, a.min_pages, a.max_pages, a.min_bookmarks, a.expect_top))
    sys.exit(main(a.target))
