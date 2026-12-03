# 主题手册系列 · 可复现工程
# 用法见 README.md；目标清单见 docs/PIPELINE.md。
PY ?= python3
SLUG ?= matrix-book
BOOKS ?= all
OUT ?= merged
DRY ?=
TITLE ?=
SUB ?=
CATEGORY ?=
BOOKOUT ?=
comma := ,

.PHONY: help setup check-env data check build-book build-all consistency \
        reader catalog vault merge restyle renumber deploy-dry release clean \
        newbook newbook-check

help:
	@echo "目标："
	@echo "  setup        装 Python 依赖并宽松检查系统工具"
	@echo "  check-env    严格环境检查（缺必需项即非 0）"
	@echo "  data         由源码快照重建 data/ 台账（books/interref/vault/book-meta）"
	@echo "  check        五项指标 + 结构校验 -> build/report.json，刷新 docs/STATUS.md"
	@echo "  newbook      由骨架起一册新书：make newbook SLUG=<slug> TITLE=<册名> SUB=<副题> CATEGORY=<六类> [BOOKOUT=<dir>] [DRY=--dry-run]"
	@echo "  newbook-check 单册生成层验收：make newbook-check SLUG=<slug> [BOOKOUT=<dir>]（五项口径复用 make check）"
	@echo "  build-book   单册重编到 build/<SLUG>/（不覆盖 pdf/）"
	@echo "  build-all    全量编译，记录耗时与机器规格"
	@echo "  consistency  抽 6 册重编译，比对页数/书签/CJK"
	@echo "  reader       从 src/+data/ 重建单文件阅读器到 build/reader/"
	@echo "  catalog      重建目录版数据 build/catalog/（--with-pdf 才出 PDF）"
	@echo "  vault        扫描星云库 frontmatter 重建 data/vault-index.json"
	@echo "  merge        合并多册为可编译工程：make merge BOOKS=a,b,c OUT=merged"
	@echo "  restyle      全局改版式后重编受影响分册：make restyle BOOKS=all"
	@echo "  renumber     单册结构改动后的五处同步审计：make renumber SLUG=<slug>"
	@echo "  deploy-dry   Pages 部署前检查（不推送）"
	@echo "  release      三类 Release 资产打包预演（--dry-run）"
	@echo "  clean        清理 build/ 过程产物"

setup:
	$(PY) -m pip install -r requirements.txt
	$(PY) tools/env/check_env.py

check-env:
	$(PY) tools/env/check_env.py --strict

data:
	$(PY) tools/data/build_interref.py $(DRY)
	$(PY) tools/data/build_books.py $(DRY)
	$(PY) tools/vault/build_vault_index.py $(DRY)
	$(PY) tools/data/build_book_meta.py $(DRY)

check:
	$(PY) tools/check/check_quality.py
	$(PY) tools/check/gen_status.py

build-book:
	$(PY) tools/build/build_book.py $(SLUG) $(DRY)

newbook:
	$(PY) tools/newbook/newbook.py --slug $(SLUG) --title "$(TITLE)" --sub "$(SUB)" --category "$(CATEGORY)" $(if $(BOOKOUT),--out $(BOOKOUT),) $(DRY)

newbook-check:
	$(PY) tools/newbook/newbook_check.py $(if $(BOOKOUT),$(BOOKOUT),src/$(SLUG)) --slug $(SLUG)

build-all:
	$(PY) tools/build/build_all.py $(DRY)

consistency:
	$(PY) tools/build/check_consistency.py

reader:
	$(PY) tools/reader/build_reader.py $(DRY)

catalog:
	$(PY) tools/catalog/build_catalog.py $(DRY)

vault:
	$(PY) tools/vault/build_vault_index.py $(DRY)

merge:
	$(PY) tools/build/merge.py --books $(BOOKS) --out $(OUT) $(DRY)

restyle:
	@if [ "$(BOOKS)" = "all" ]; then \
	  $(PY) tools/build/build_all.py $(DRY); \
	else \
	  for b in $(subst $(comma), ,$(BOOKS)); do $(PY) tools/build/build_book.py $$b $(DRY); done; \
	fi

renumber:
	$(PY) tools/build/renumber.py $(SLUG)

deploy-dry:
	$(PY) tools/deploy/deploy_dry.py

release:
	$(PY) tools/release/package.py --dry-run

release-actual:
	$(PY) tools/release/package.py

# ---- 审计与图谱：只依赖 Python3 标准库，干净 clone 可复算 ----
site-check:
	$(PY) tools/site/check_site.py

audit:
	$(PY) tools/audit/run_all.py

graph:
	$(PY) tools/graph/build_graph.py

# ---- 一册到底：从 src 到可发布的全部产物（不覆盖根目录，靠 deploy-dry 把关）----
sync-links:
	$(PY) tools/repo/sync_pdf_links.py

assemble:
	@test -n "$(SLUG)" || (echo "用法：make assemble SLUG=<slug> [NO=xx NAME=中文名]"; exit 2)
	$(PY) tools/repo/register_book.py --slug $(SLUG) --no $(or $(NO),0) --name $(or $(NAME),$(SLUG))
	$(PY) tools/repo/sync_pdf_links.py
	$(MAKE) data
	$(MAKE) catalog
	$(PY) tools/catalog/build_catalog_pdf.py
	$(MAKE) reader
	$(MAKE) site-check
	$(MAKE) vault
	$(MAKE) consistency
	$(MAKE) deploy-dry
	$(MAKE) release

clean:
	rm -rf build/ tex2html-out/
