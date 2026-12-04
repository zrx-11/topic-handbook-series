#!/usr/bin/env python3
import sys, os, re, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools", "audit"))
import run_all as R

slug = "harmonicanalysis-book"
files = R.book_files(slug)
res, terms = R.m1(slug, files)
bare = [d["term"] for d in res["detail"]]

body_files = [(fn, raw) for kind, fn, title, raw in files if kind == "body"]
body = "\n".join(raw for _, raw in body_files)
# part prefix from path
import os
paths = [(os.path.basename(os.path.dirname(os.path.join(R.SRC, slug, f[1]))), f[1]) for f in files]
partmap = {fn: p for p, fn in paths}

offsets = []
acc = 0
for fn, raw in body_files:
    offsets.append((fn, acc, acc + len(raw)))
    acc += len(raw) + 1

def locate(i):
    for fn, a, b in offsets:
        if a <= i < b:
            raw = dict(body_files)[fn]
            line = raw[: i - a].count("\n") + 1
            return f"{partmap.get(fn,'?')}/{fn}", line
    return "?", -1

for zh in bare:
    pos = -1; start = 0
    while True:
        i = body.find(zh, start)
        if i < 0:
            break
        line_start = body.rfind("\n", 0, i) + 1
        line = body[line_start: body.find("\n", i) if body.find("\n", i) > 0 else len(body)]
        head = line[: i - line_start]
        if ("\\markboth" not in line and "\\caption" not in line
                and not re.search(r"\\(chapter|section|subsection)\*?\{[^}]*$", head)):
            pos = i
            break
        start = i + len(zh)
    fn, ln = locate(pos)
    seg = R.strip_tex(body[max(0, pos - 100): pos + len(zh) + 200])
    print(f"=== {zh} | {fn}:{ln}")
    print("   ", seg[:170])
