# Release Notes 模板（v1.1.0，未发版）

三行导览：

- 想读书 → 在线读：<Pages URL>
- 想下载 → 三个包：分册 PDF / `handbook-md-vault.zip`（或 `handbook-md-only.zip`）/ `handbook-latex-src.zip`
- 想复现 → 看 README「5 分钟跑起来」与 docs/PIPELINE.md

资产清单：

| 资产 | 类型 | 字节 | md5 前 8 位 |
| --- | --- | ---: | --- |
| handbook-pdf-44.zip | 可选·分册 PDF 打包 | | |
| handbook-md-vault.zip | Markdown 星云（含配置） | | |
| handbook-md-only.zip | Markdown 星云（去配置） | | |
| handbook-latex-src.zip | 可复现源码包 | | |

> 发版前由 `make release` 生成 `dist/release-manifest.json` 填入上表；当前不正式发版。
