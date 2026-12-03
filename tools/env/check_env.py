#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环境检查：setup 阶段做宽松报告，check-env 阶段严格判定。

分组：
  core    仓库自带数据/校验（make check）必需：仅 Python 3 标准库；
  pdf     编译分册 PDF 必需：xelatex + CJK 字体 + pymupdf；
  html    重建阅读器/HTML 语料必需：pandoc。

缺什么都明确打印缺失项与安装命令，不静默跳过。
用法：
  python3 tools/env/check_env.py            # 宽松：缺可选项仅告警，退出码 0
  python3 tools/env/check_env.py --strict   # 严格：缺必需项退出码 1
"""
import argparse
import importlib.util
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT  # noqa: E402

# (分组, 名称, 类型: command/python/font, 检测名, 必需?, 安装命令)
CHECK = [
    ("core", "python3", "command", "python3", True,
     "系统自带 Python 3.10+；如缺失请用系统包管理器安装 python3。"),
    ("pdf", "xelatex", "command", "xelatex", True,
     "sudo apt-get install texlive-xetex texlive-lang-chinese texlive-fonts-recommended"),
    ("pdf", "Noto Serif CJK SC", "font", "Noto Serif CJK SC", True,
     "sudo apt-get install fonts-noto-cjk"),
    ("pdf", "Noto Sans CJK SC", "font", "Noto Sans CJK SC", True,
     "sudo apt-get install fonts-noto-cjk"),
    ("pdf", "pymupdf", "python", "fitz", True,
     "pip install -r requirements.txt  （pymupdf）"),
    ("html", "pandoc", "command", "pandoc", False,
     "sudo apt-get install pandoc"),
    ("html", "ebooklib", "python", "ebooklib", False,
     "pip install -r requirements.txt  （ebooklib；当前合集 EPUB 已下线，仅保留兼容）"),
]


def have_command(name: str) -> bool:
    return shutil.which(name) is not None


def have_python(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None


def have_font(name: str) -> bool:
    try:
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True,
                              text=True, timeout=15)
        return name in out.stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="缺必需项即非 0 退出")
    args = ap.parse_args()

    missing_required, missing_optional = [], []
    print(f"[env] 仓库根：{ROOT}")
    print(f"[env] Python：{sys.version.split()[0]}")
    for group, label, kind, probe, required, install in CHECK:
        if kind == "command":
            ok = have_command(probe)
        elif kind == "python":
            ok = have_python(probe)
        else:
            ok = have_font(probe)
        tag = "OK  " if ok else "MISS"
        print(f"[{tag}] ({group:4}) {label}")
        if not ok:
            entry = (group, label, install)
            (missing_required if required else missing_optional).append(entry)

    for group, label, install in missing_optional:
        print(f"[WARN] 可选项缺失：{label} —— {install}")
    for group, label, install in missing_required:
        print(f"[ERROR] 必需项缺失：{label} —— 安装命令：{install}")

    if missing_required:
        print(f"[env] 缺少 {len(missing_required)} 个必需项，无法进行 PDF 构建。")
        return 1 if args.strict else 0
    if missing_optional:
        print(f"[env] 必需项齐备；{len(missing_optional)} 个可选项缺失（对应阶段不可用，其余不受影响）。")
    else:
        print("[env] 全部检查项齐备。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
