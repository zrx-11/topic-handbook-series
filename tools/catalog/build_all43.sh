#!/usr/bin/env bash
# 一键构建（43 册）：骨架 -> 注入页码 -> 并入概念/路线/分类 -> 两遍 xelatex -> 核对 -> 抽样 -> 报告
set -e
cd "$(dirname "$0")"
ROOT="$(cd ../.. && pwd)"

echo "[1/7] 构建 43 册目录骨架..."
python3 build_catalog43.py

echo "[2/7] 注入页码（原 39 册沿用已核对口径；新四册按物理标题页校正）..."
python3 inject_pages43.py

echo "[3/7] 并入概念、重排路线与分类表..."
python3 build_concepts43.py
python3 build_routes_cats43.py

echo "[4/7] 生成 main.tex 并两遍 xelatex..."
python3 build_tex43.py
cp main.tex build/main.tex
cd build
xelatex -interaction=nonstopmode main.tex > p1.log 2>&1
xelatex -interaction=nonstopmode main.tex > p2.log 2>&1
cd ..

echo "[5/7] 全量核对 + 25 条抽样..."
python3 verify_pages43.py
python3 sample_audit43.py

echo "[6/7] 复制成品..."
cp build/main.pdf "$ROOT/主题手册系列-总编-目录版.pdf"

echo "[7/7] 生成报告..."
python3 make_report43.py "$ROOT/主题手册系列-总编-目录版.pdf" build/p2.log

echo "done -> $ROOT/主题手册系列-总编-目录版.pdf"
