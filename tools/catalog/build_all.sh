#!/usr/bin/env bash
# 一键构建（39 册）：生成骨架 -> 注入页码 -> 并入概念/路线/分类 -> 两遍 xelatex -> 核对 -> 报告
set -e
cd "$(dirname "$0")"
ROOT="$(cd ../.. && pwd)"

echo "[1/6] 构建 39 册目录骨架..."
python3 build_catalog40.py

echo "[2/6] 注入页码（前史物理页校正，正编沿用已核对口径）..."
python3 inject_pages.py

echo "[3/6] 并入概念、重排路线与分类表..."
python3 build_concepts.py
python3 build_routes_cats.py

echo "[4/6] 生成 main.tex 并两遍 xelatex..."
python3 build_tex.py
cp main.tex build/main.tex
cd build
xelatex -interaction=nonstopmode main.tex > p1.log 2>&1
xelatex -interaction=nonstopmode main.tex > p2.log 2>&1
cd ..

echo "[5/6] 全量核对 + 25 条抽样..."
python3 verify_pages.py
python3 sample_audit.py

echo "[6/6] 复制成品并生成报告..."
cp build/main.pdf "$ROOT/主题手册系列-总编-目录版.pdf"
python3 make_report.py "$ROOT/主题手册系列-总编-目录版.pdf" build/p2.log

echo "done -> $ROOT/主题手册系列-总编-目录版.pdf"
