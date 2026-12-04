# 架构（ARCHITECTURE）

## 1. 目录职责

```
topic-handbook-series/
├── README.md              一页看懂：是什么 / 5 分钟跑起来 / 目录导航
├── Makefile               全部入口目标
├── requirements.txt       Python 依赖固定版本
├── AGENTS.md              AI 接手协议
├── PROGRESS.json          机器可读进度 / 里程碑 / 待办 / 阻塞
├── .gitattributes         tex/json/md 强制 LF；pdf/png/zip 二进制
├── .nojekyll              Pages 关闭 Jekyll
├── index.html             已发布单文件阅读器（线上成品，不被 make 目标覆盖）
├── pdf/                   146 册分册 PDF（已发布成品，路径不可改）
├── catalog/               总编目录版 PDF（已发布成品）
├── data/
│   ├── books.json         书目台账（脚本合成，含 src_hash/cjk_chars/指标）
│   ├── pdf-links.json     册→文件→页数→书签→字节→md5→CDN（实测唯一来源）
│   ├── interref.json      跨册互引（pairs + tensions）
│   └── vault-index.json   星云卡索引（卡名/册/kind/链接目标）
├── src/
│   ├── _template/         新册骨架（去正文）
│   ├── _shared/macros.tex 系列宏单一真源
│   └── <slug>/            146 册 LaTeX 源码 + book.json + cover/
├── tools/
│   ├── common.py          路径/JSON/dry-run/问题定位公共库
│   ├── env/               环境检查
│   ├── data/              台账合成（books/interref/book-meta）
│   ├── check/             五项指标校验 + STATUS 生成
│   ├── build/             单册/全量/一致性/合并/重编号审计
│   ├── reader/            阅读器重建
│   ├── catalog/           目录版数据重建
│   ├── vault/             星云索引扫描
│   ├── deploy/            Pages 部署前检查
│   └── release/          Release 资产打包预演
├── docs/                  规范 / 流水线 / 架构 / 决策 / 交接 / 状态 / 能力边界 / 编辑指南
├── spec/                  旧版 SERIES-SPEC.md（历史参照）
└── .github/workflows/ci.yml
```

## 2. 数据流

```
外部快照（只读）                 仓库内可复跑产物
─────────────────              ──────────────────
R/tools/repo/slug-map.json ─┐
R/tools/catalog/catalog_paged.json ├→ tools/data/build_books.py → data/books.json
R/interref/interref.json ────┼→ tools/data/build_interref.json → data/interref.json
R/obsidian-手册星云/ ─────────┴→ tools/vault/build_vault_index.py → data/vault-index.json

src/<slug>/*.tex ─┐
data/books.json ─┼→ tools/check/check_quality.py → build/report.json → docs/STATUS.md
data/*.json ─────┘

src/<slug> ─→ tools/build/build_book.py → build/<slug>/main.pdf
build/<slug> ─→ tools/build/check_consistency.py → build/consistency.json
多册 src/ ─→ tools/build/merge.py → build/merge/<out>/
```

## 3. 脚本分工原则

1. 每个脚本可单跑、幂等、支持 `--dry-run`；只读脚本不写 `src/` 正文。
2. 产物分级：`build/` 是过程产物（git 忽略）；`pdf/` `catalog/` `index.html` 是已发布成品，构建目标不回写。
3. 校验分层：`make check` 纯源码/数据，干净机器可跑；TeX/pandoc 只出现在 build/reader 阶段。
4. 外部源（星云库、互引目录）不在仓库内时，脚本回退到仓库内已提交快照，不伪造数据。

## 4. 关键不变量

- `data/pdf-links.json` 的 `path`、README 表格、线上 Pages 三处都指 `pdf/<slug>.pdf`，目录名不改（见 DECISIONS ADR-001）。
- `src/<slug>/book.json` 的 `src_hash` 只统计 tex 源码，不含生成的 book.json/cover.json。
- 仓库不出现合并总 PDF、EPUB/Word/Mobi 成品。
