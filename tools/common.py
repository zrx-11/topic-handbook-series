#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""系列工程公共工具：路径、JSON 读写、--dry-run、问题定位。

所有 tools/<阶段>/ 脚本共用本模块；不引入第三方依赖，标准库即可运行。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def root() -> str:
    """仓库根目录绝对路径。"""
    return ROOT


def path(*parts: str) -> str:
    return os.path.join(ROOT, *parts)


def load_json(rel: str):
    with open(path(rel), encoding="utf-8") as f:
        return json.load(f)


def dump_json(obj, rel: str, dry_run: bool = False) -> str:
    """写 JSON；dry-run 时不落盘，仅返回将要写入的路径。"""
    target = path(rel)
    if dry_run:
        return target
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return target


def add_dry_run(ap):
    ap.add_argument("--dry-run", action="store_true",
                    help="只打印将要执行的动作，不写任何文件")


def issue(metric: str, rel_file: str, line: int, message: str) -> dict:
    """统一问题条目：定位到 册/文件/行。"""
    return {"metric": metric, "file": rel_file, "line": line, "message": message}


def die(msg: str, code: int = 2):
    print(f"[FATAL] {msg}", file=sys.stderr)
    sys.exit(code)
