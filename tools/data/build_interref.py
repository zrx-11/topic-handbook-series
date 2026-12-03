#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 data/interref.json（跨册互引）。

来源默认为仓库外快照 `../interref/interref.json`（R/interref/interref.json）；
若干净克隆中该外部目录不存在，则保留仓库内已提交的 data/interref.json，
不报错、不伪造。可通过环境变量 INTERREF_SRC 覆盖来源路径。
幂等；--dry-run 不落盘。
"""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, add_dry_run, die  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    args = ap.parse_args()

    src = os.environ.get("INTERREF_SRC", os.path.join(ROOT, "..", "interref", "interref.json"))
    dst = path("data", "interref.json")

    if os.path.exists(src):
        if args.dry_run:
            print(f"[interref] dry-run: {src} -> {dst}")
        else:
            shutil.copyfile(src, dst)
        data = json.load(open(src, encoding="utf-8"))
        print(f"[interref] pairs={len(data.get('pairs', []))} "
              f"tensions={len(data.get('tensions', []))} <- {src}")
    else:
        if not os.path.exists(dst):
            die(f"互引来源缺失：{src}，且仓库内无已提交快照 {dst}")
        data = json.load(open(dst, encoding="utf-8"))
        print(f"[interref] 外部来源不存在，沿用仓库快照 {dst} "
              f"pairs={len(data.get('pairs', []))} tensions={len(data.get('tensions', []))}")


if __name__ == "__main__":
    main()
