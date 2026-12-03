# 需求台账（R1…Rn）

状态口径：**已实现** = 脚本在本仓库实测跑通；**部分** = 骨架/脚本在位，受外部工具或语料限制未全量实测；**未做** = 仅文档承诺。
来源标注任务出处；实测证据见 `docs/HANDOFF.md` 与 `build/report.json`。

| 编号 | 需求 | 来源 | 状态 | 落地位置 / 证据 |
| --- | --- | --- | --- | --- |
| R1 | 只拿仓库链接，照文档可把流程跑一遍并接着做 | 工程化总目标 | 已实现 | README.md、Makefile、`make setup && make check` 干净克隆实测 |
| R2 | 单册重编 `build-book SLUG=`，产物落 `build/<slug>/`，不覆盖 `pdf/` | 硬要求 2 | 已实现 | `tools/build/build_book.py`；matrix-book 实测 70 页/184 书签 |
| R3 | 全量 `build-all`，记录耗时与机器规格 | 硬要求 2 | 部分 | `tools/build/build_all.py` 写 `build/build-all.json`；全量 44 册未在本轮逐册编译（耗时与单册实测见 PIPELINE.md） |
| R4 | 五项质量指标 + 结构校验，输出 `build/report.json`，不合格退出非 0 | 硬要求 3 | 已实现 | `tools/check/check_quality.py`；schema 见 SPEC.md |
| R5 | `make check` 不依赖 TeX/pandoc，从 `src/`+`data/` 算出 | 硬要求 3 / agent-hint | 已实现 | 校验仅用标准库；pymupdf 只在一致性抽检/Release 校验用 |
| R6 | `reader` / `catalog` / `vault` 独立可重建，输入只依赖 `src/`+`data/` | 硬要求 4 | 部分 | reader/catalog 骨架在位并 dry-run 通过；全文 MathML 语料转换需 pandoc，见 PIPELINE.md |
| R7 | 所有脚本支持 `--dry-run`；失败打印 册/章/行 | 硬要求 5 | 已实现 | 各脚本 `--dry-run`；问题条目含 `file/line/message` |
| R8 | 干净克隆 `/tmp` 实测 `setup && check` 通过，日志存档 | 硬要求 6 | 已实现 | 日志：`工程化/干净克隆实测.log`；退出码见报告 |
| R9 | `docs/STATUS.md` 由脚本从 `report.json` 生成，`check` 顺带刷新 | 硬要求 7 | 已实现 | `tools/check/gen_status.py` |
| R10 | `src/` 解包为 44 目录，删除 tar.gz，`git ls-files` 无归档 | 硬要求 8 | 已实现 | 44 个 slug 目录；tar.gz 已删 |
| R11 | `data/` 三台账脚本化合成、可复跑 | 硬要求 9 | 已实现 | `tools/data/build_books.py`、`build_interref.py`、`tools/vault/build_vault_index.py` |
| R12 | AGENTS.md 六项接手协议齐全 | 硬要求 10 | 已实现 | AGENTS.md |
| R13 | Git 逻辑提交、前缀规范、附注 tag、清 token、`.gitignore` 覆盖 | 硬要求 11 | 已实现 | 见 DECISIONS.md 与报告 git 记录 |
| R14 | 现有 Pages 路径不破坏；`deploy-dry` 只做部署前检查 | 硬要求 12 | 已实现 | `tools/deploy/deploy_dry.py`；index.html/pdf/catalog/data 未改路径 |
| R15 | 每册自足：main/preamble/part1/part2/cover/book.json | 追加一.2 | 部分 | book.json、cover/cover.json 已生成；标题页正文仍内联 main.tex（legacy，见 DECISIONS） |
| R16 | `src/_template/` 骨架 + `src/_shared/macros.tex` 宏真源 | 追加一.3 | 已实现 | `src/_template/`、`src/_shared/macros.tex` |
| R17 | UTF-8 / LF / 无 BOM + `.gitattributes` | 追加一.4 | 已实现 | `.gitattributes`；全库 tex 无 BOM/CRLF（已扫） |
| R18 | 6 册重编译比对页数/书签/CJK；`src_hash` 入台账，漂移即非 0 | 追加一.5 | 已实现 | `tools/build/check_consistency.py`；hash 校验在 check 内 |
| R19 | EDITING.md 四节（restyle/renumber/merge/换输出）并实测 | 追加一 | 部分 | 文档在位；merge 矩阵+测度实测结果见 EDITING.md；自动重排章号仍需人工 |
| R20 | CAPABILITY.md 三渠道 + 四条否定；README 两节 | 追加二 | 已实现 | docs/CAPABILITY.md、README.md |
| R21 | `make release` 三类资产打包预演，ASCII 命名，notes 模板 | 追加三 | 已实现 | `tools/release/package.py`；未正式发版 |
| R22 | Pages 全量链接校验（200/非 200/content-type） | 追加四 | 部分 | 本地字节/md5 43/43 通过；线上 200 校验结果见报告（受网络限制部分标注） |
| R23 | latex-src.zip 解包后 `/tmp` 跑 `make check` 退出码 | 追加四 | 已实现 | 证据见报告与过程产物日志 |
