#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Release 资产打包预演（不正式发版）。

三类资产（命名 ASCII）：
  1. handbook-pdf-{n}.zip        分册 PDF + 目录版（可选保留项）
  2. handbook-md-vault.zip      星云 Markdown 包（含 .obsidian 最小配置）；
     handbook-md-only.zip       同内容去配置（第二类的两个变体，算一类）
  3. handbook-latex-src-{n}.zip      可复现源码包：src/ tools/ Makefile docs/ data/
                                 requirements.txt README.md AGENTS.md PROGRESS.json

用法：
  python3 tools/release/package.py [--dry-run] [--out dist] [--vault-dir ../obsidian-手册星云]
"""
import argparse
import hashlib
import json
import os
import zipfile
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, add_dry_run  # noqa: E402

SRC_PACKAGE_MEMBERS = ["src", "tools", "docs", "data", "prompts", "Makefile", "requirements.txt",
                       "README.md", "AGENTS.md", "PROGRESS.json", "LICENSE", ".gitattributes",
                       ".gitignore", ".github"]


def md5_file(p: str) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def zip_members(zip_path: str, roots: list, skip_dirs=(".git", "build", "__pycache__")):
    """收集待打包成员：返回 [(arcname, abspath)]。"""
    members = []
    for root in roots:
        if not os.path.exists(root):
            continue
        if os.path.isfile(root):
            members.append((os.path.basename(root), root))
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for fn in files:
                full = os.path.join(dirpath, fn)
                arc = os.path.relpath(full, ROOT)
                members.append((arc, full))
    return sorted(members)


def build_zip(zip_path: str, members: list, dry_run: bool) -> dict:
    size = sum(os.path.getsize(f) for _, f in members)
    digest = hashlib.md5()
    for _, f in members:
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                digest.update(chunk)
    info = {"file": os.path.basename(zip_path), "members": len(members),
            "bytes": size, "md5_8": digest.hexdigest()[:8]}
    if dry_run:
        info["dry_run"] = True
        return info
    os.makedirs(os.path.dirname(zip_path), exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, full in members:
            z.write(full, arc)
    info["bytes"] = os.path.getsize(zip_path)
    info["md5_8"] = md5_file(zip_path)[:8]
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--vault-dir", default=os.environ.get(
        "VAULT_DIR", os.path.join(ROOT, "..", "obsidian-手册星云")))
    add_dry_run(ap)
    args = ap.parse_args()

    out_dir = path(args.out)
    assets = []
    n = len(json.load(open(path("data/books.json"), encoding="utf-8"))["books"])

    # 1. PDF 包（可选）
    pdf_members = zip_members("", [path("pdf")])
    cat_pdf = path("catalog", f"catalog-{n}.pdf")
    if os.path.exists(cat_pdf):
        pdf_members.append((f"catalog/catalog-{n}.pdf", cat_pdf))
    assets.append(build_zip(os.path.join(out_dir, f"handbook-pdf-{n}.zip"), pdf_members, args.dry_run))

    # 2. Markdown 星云包
    if os.path.isdir(args.vault_dir):
        vault_members = []
        for dirpath, dirs, files in os.walk(args.vault_dir):
            dirs[:] = [d for d in dirs if d != ".git"]
            for fn in files:
                full = os.path.join(dirpath, fn)
                arc = os.path.join("handbook-md", os.path.relpath(full, args.vault_dir))
                vault_members.append((arc, full))
        assets.append(build_zip(os.path.join(out_dir, "handbook-md-vault.zip"),
                                 vault_members, args.dry_run))
        only_md = [(a, f) for a, f in vault_members if "/.obsidian/" not in a]
        assets.append(build_zip(os.path.join(out_dir, "handbook-md-only.zip"),
                                only_md, args.dry_run))
    else:
        print(f"[release][WARN] 星云库不存在（{args.vault_dir}），Markdown 包跳过")

    # 3. 可复现源码包
    src_roots = [path(m) for m in SRC_PACKAGE_MEMBERS if os.path.exists(path(m))]
    src_members = zip_members("", src_roots)
    assets.append(build_zip(os.path.join(out_dir, f"handbook-latex-src-{n}.zip"),
                            src_members, args.dry_run))

    manifest = {"dry_run": args.dry_run, "assets": assets}
    if not args.dry_run:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "release-manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
    for a in assets:
        print(f"[release] {a['file']} 成员={a['members']} bytes={a['bytes']} md5={a['md5_8']}")
    print(f"[release] 共 {len(assets)} 个资产（dry-run={args.dry_run}）；未正式发版")
    return 0


if __name__ == "__main__":
    main()
