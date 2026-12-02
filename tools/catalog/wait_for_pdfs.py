#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每 60 秒轮询一次正文版 PDF，最多等 25 分钟；齐全或超时后退出。"""
import json, os, time, sys, subprocess, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAT = os.path.dirname(__file__)
manifest = json.load(open(os.path.join(ROOT, "tools", "series_manifest.json"), encoding="utf-8"))
names = [b["name"] for b in manifest]
PDFDIR = os.path.join(ROOT, "正文版")

DEADLINE = 25 * 60
INTERVAL = 60
start = time.time()
arrival = {}

def missing():
    out = []
    for n in names:
        p = os.path.join(PDFDIR, f"《{n}》-正文版.pdf")
        if not os.path.exists(p):
            out.append(n)
    return out

while True:
    miss = missing()
    present = len(names) - len(miss)
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 已到 {present}/33 缺 {len(miss)}: {miss}", flush=True)
    if not miss:
        print("ALL READY", flush=True)
        break
    if time.time() - start > DEADLINE:
        print("TIMEOUT missing:", miss, flush=True)
        break
    time.sleep(INTERVAL)

# 注入页码
subprocess.run([sys.executable, os.path.join(CAT, "inject_pages.py")], check=True)
