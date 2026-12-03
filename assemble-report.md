# 装配实跑报告（2026-12-03）

对象：`vision-book`（66 计算机视觉）作为「加一册」样例，在 105 册台账上从头跑。
命令：`make assemble SLUG=vision-book NO=66 NAME=计算机视觉`

## 每步退出码

| # | 步骤 | 退出码 | 关键数字 |
|---|---|---|---|
| 1 | register_book | 0 | pages=99 marks=209 ch=31 sec=176 bytes=890789 |
| 2 | sync_pdf_links | 0 | 72 条，修正 2 条（crypto / vision 重编后指纹过期） |
| 3 | make data | 0 | 105 册 book.json + src_hash 更新 |
| 4 | make catalog | 0 | 册 72 / 部 144 / 章 2221 / 节 11596 |
| 5 | catalog PDF | 0 | `catalog/catalog-105.pdf`，108 页 |
| 6 | make reader | 0 | 105 册 → `build/reader/index.html`，27,896,535 字节（全文版） |
| 7 | make vault | 0 | 星云库不存在，沿用已提交索引 2952 条（口径项，见下） |
| 8 | make consistency | 0 | 抽样 6 册页数/书签/字数全一致（75/78/67/70/75/83 页） |
| 9 | make deploy-dry | 0 | PDF 校验 72/72；交付物齐 |
| — | make release --dry-run | 0 | 资产 2 个：`handbook-pdf-105.zip`（73 成员，83,668,730 字节）、`handbook-latex-src-72.zip`（3105 成员）；无合集 PDF |

九步退出码全 0，根目录 `index.html` 与 `catalog/` 未被覆盖（仍为上一版 63 册），
符合「dry-run 全绿后由人确认」的约束。

## 本次修掉的三处断点

1. **台账三处要手补** → `tools/repo/register_book.py`：读 `book.json` + PDF 书签树，一次写 slug-map / catalog_paged / pdf-links，并按 `order` 重排、重算 counts。
2. **PDF 指纹会过期** → `tools/repo/sync_pdf_links.py`：任何一册重编后 md5/bytes/页数按实况重算；本次修正 2 条（crypto、vision），否则 `deploy-dry` 必挂。
3. **目录版文件名写死 44** → `deploy_dry.py`/`check_pages.py` 已按册数取 `catalog-<N>.pdf`；`package.py` 的发布包名与成员也改为动态，旧 `catalog-63.pdf` 不再混进资产。

## 仍需人确认 / 未绿项

- 根目录覆盖：`cp build/reader/index.html index.html` 后提交推送，不在自动链路内。
- `make vault`：仓库外的星云库不存在，孤立节点统计不可用；桥接卡实为 `星云卡/桥接/`（100 张），与提示词中的 `星云库/91-星云` 路径不同。
- `make consistency` 只抽 6 册；全量仍需 `check_quality.py`，其 9+12 分母与 H=21 属口径项。
