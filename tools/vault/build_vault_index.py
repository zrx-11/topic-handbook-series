#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描星云库 frontmatter，生成 data/vault-index.json（只读，不改正文）。

输入：星云库目录（环境变量 VAULT_DIR，默认 ../obsidian-手册星云）。
输出：data/vault-index.json，每条：
  name 卡名（frontmatter.title，缺省取文件名）/ book 所属册 / chapter 章节号 /
  kind 卡片类型 / target 链接目标（文件相对路径 + related 内链）/ file 源文件相对路径。

干净克隆中若星云库目录不存在，保留仓库内已提交的索引快照，不伪造。
幂等；--dry-run 不落盘。
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, dump_json, add_dry_run  # noqa: E402

WIKI = re.compile(r"\[\[([^\]]+)\]\]")


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    fm = {}
    cur_key = None
    for line in text[3:end].splitlines():
        if not line.strip():
            continue
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if m:
            cur_key, val = m.group(1), m.group(2).strip()
            if val == "":
                fm[cur_key] = []
            else:
                fm[cur_key] = strip_quotes(val)
        elif line.strip().startswith("-") and cur_key:
            if isinstance(fm[cur_key], str):
                fm[cur_key] = [fm[cur_key]]
            fm[cur_key].append(strip_quotes(line.strip()[1:].strip()))
    return fm


def strip_quotes(s: str) -> str:
    s = s.strip()
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1]
        return [strip_quotes(x) for x in re.split(r",\s*", inner) if x.strip()]
    if len(s) >= 2 and s[0] in "\"'" and s[-1] == s[0]:
        return s[1:-1]
    return s


def _flat(x):
    if isinstance(x, list):
        for i in x:
            yield from _flat(i)
    elif x:
        yield str(x)


def wikilinks(val):
    if val is None:
        return []
    if isinstance(val, str):
        return WIKI.findall(val)
    return [m for item in _flat(val) for m in WIKI.findall(item)]


def main():
    ap = argparse.ArgumentParser()
    add_dry_run(ap)
    ap.add_argument("--vault-dir", default=os.environ.get(
        "VAULT_DIR", os.path.join(ROOT, "..", "obsidian-手册星云")))
    args = ap.parse_args()

    vault = os.path.abspath(args.vault_dir)
    dst = path("data", "vault-index.json")

    if not os.path.isdir(vault):
        if os.path.exists(dst):
            old = json.load(open(dst, encoding="utf-8"))
            print(f"[vault] 星云库不存在（{vault}），沿用已提交索引 {len(old.get('cards', []))} 条")
            return
        print(f"[vault][WARN] 星云库不存在且无快照：{vault}")
        sys.exit(1)

    cards = []
    for dirpath, _, files in os.walk(vault):
        for fn in sorted(f for f in files if f.endswith(".md")):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, vault)
            text = open(full, encoding="utf-8", errors="ignore").read()
            fm = parse_frontmatter(text)
            if not fm:
                continue
            related = fm.get("related", [])
            cards.append({
                "name": fm.get("title", os.path.splitext(fn)[0]),
                "basename": os.path.splitext(fn)[0],
                "book": fm.get("book", ""),
                "chapter": fm.get("chapter", ""),
                "kind": fm.get("kind", ""),
                "target": wikilinks(related),
                "file": rel,
            })

    cards.sort(key=lambda c: (str(c["book"]), str(c["chapter"]), c["name"]))
    result = {"source": os.path.relpath(vault, ROOT), "count": len(cards), "cards": cards}
    target = dump_json(result, "data/vault-index.json", dry_run=args.dry_run)
    print(f"[vault] {len(cards)} 张卡 -> {target}")


if __name__ == "__main__":
    main()
