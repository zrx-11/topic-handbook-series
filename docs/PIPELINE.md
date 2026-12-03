# 构建流水线（PIPELINE）

每步给：输入 / 输出 / 命令 / 依赖工具。阶段目录对应 `tools/<阶段>/`。

## 0. 环境

| 项 | 要求 | 检查命令 |
| --- | --- | --- |
| Python | 3.10+（本机 3.12.11） | `python3 --version` |
| pymupdf | 1.28.2（一致性抽检 / PDF 校验） | `make setup` |
| ebooklib | 0.20（可选，EPUB 兼容） | `make setup` |
| XeLaTeX | TeX Live 2022+，xelatex 在 PATH | `make check-env` |
| pandoc | 3.x（仅 HTML 语料 MathML 转换用） | `make check-env` |
| 字体 | Noto Serif/Sans CJK SC、TeX Gyre Termes/Heros | `make check-env` |

```bash
make setup        # pip 装 requirements.txt + 宽松检查
make check-env    # 严格检查，缺必需项退出非 0
```

## 1. 数据台账合成（`tools/data/`、`tools/vault/`）

| 步 | 输入 | 输出 | 命令 |
| --- | --- | --- | --- |
| 1.1 互引 | `../interref/interref.json`（外部快照，缺省用仓库内 `data/interref.json`） | `data/interref.json` | `make vault` 前由 `tools/data/build_interref.py` |
| 1.2 书目台账 | `tools/repo/slug-map.json` + `tools/catalog/catalog_paged.json` + `data/pdf-links.json` + `data/interref.json` | `data/books.json` | `python3 tools/data/build_books.py` |
| 1.3 星云索引 | `../obsidian-手册星云/` frontmatter（只读） | `data/vault-index.json` | `make vault` |
| 1.4 单册元数据 | `data/books.json` + `src/<slug>/` + `pdf/<slug>.pdf` | `src/<slug>/book.json`、`cover/cover.json`、回写 `src_hash/cjk_chars` | `python3 tools/data/build_book_meta.py` |

一键：`make data`。

## 2. 质量校验（`tools/check/`，不依赖 TeX/pandoc）

| 步 | 输入 | 输出 | 命令 |
| --- | --- | --- | --- |
| 2.1 五项指标 + 结构校验 | `src/` + `data/*.json` | `build/report.json` | `make check` |
| 2.2 状态台账 | `build/report.json` | `docs/STATUS.md` | 同上，`gen_status.py` 顺带刷新 |

## 3. PDF 构建（`tools/build/`，需 XeLaTeX + 字体）

| 步 | 输入 | 输出 | 命令 |
| --- | --- | --- | --- |
| 3.1 单册 | `src/<slug>/` | `build/<slug>/main.pdf`（不写 `pdf/`） | `make build-book SLUG=matrix-book` |
| 3.2 全量 | 全部 `src/` | `build/<slug>/` + `build/build-all.json`（耗时/规格） | `make build-all` |
| 3.3 一致性抽检 | 重编译 PDF vs `data/books.json` 基线 | `build/consistency.json` | `make consistency` |
| 3.4 合并工程 | 多册 `src/` | `build/merge/<out>/` 可编译工程（不产入库 PDF） | `make merge BOOKS=a,b,c OUT=merged` |

### 实测耗时与机器规格

- 机器：AMD EPYC 9Y24，2 vCPU，3.9 GiB 内存；Debian，TeX Live 2022/dev，pandoc 3.1.8，Python 3.12.11。
- 单册两遍 xelatex 实测：matrix-book 43.7 s（70 页 / 184 书签）。
- 全量 43 册：本轮未逐册编译；按单册约 44 s 线性外推约 31 min（未实测，标记为估算）。
- 合并 matrix-book + measure-book：两遍编译后 140 页 / 366 书签。

## 4. 阅读器 / 目录 / 星云（`tools/reader/`、`tools/catalog/`、`tools/vault/`）

| 步 | 输入 | 输出 | 命令 |
| --- | --- | --- | --- |
| 4.1 阅读器 | `src/` + `data/` | `build/reader/index.html` | `make reader` |
| 4.2 目录版数据 | `data/` + catalog 快照 | `build/catalog/catalog.json` | `make catalog`（加 `--with-pdf` 才编译 PDF） |
| 4.3 星云索引 | 星云库 frontmatter | `data/vault-index.json` | `make vault` |

> 复杂公式 MathML 内嵌由 pandoc 转换阶段负责；当前 reader 脚本出纯文本兜底版，已发布线上 `index.html` 不在此目标覆盖范围内。

## 5. 部署前检查与打包（`tools/deploy/`、`tools/release/`）

| 步 | 输入 | 输出 | 命令 |
| --- | --- | --- | --- |
| 5.1 Pages 预检查 | `index.html`、`pdf/`、`catalog/`、`data/pdf-links.json` | 终端报告（不推送） | `make deploy-dry` |
| 5.2 Release 打包预演 | `src/ tools/ docs/ data/ pdf/ 星云库` | `dist/*.zip` 清单（dry-run 不落盘） | `make release` |

## 6. CI（`.github/workflows/ci.yml`）

push 触发：`check-env` → manifest 校验 → HTML 构建（reader/catalog 数据）→ 星云断链检查；**不跑 TeX 全量编译**。
