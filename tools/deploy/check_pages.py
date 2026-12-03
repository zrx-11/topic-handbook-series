#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pages 线上链接校验：逐册 HEAD/GET，统计状态码、Content-Type、字节一致性。

- 基线：data/pdf-links.json（本地字节 / md5）；
- 校验：线上 `/pdf/<slug>.pdf` 状态码、Content-Type、Content-Length 与本地一致；
- 不下载全量正文比对 md5（省流量）；字节数不一致列出告警。
用法：python3 tools/deploy/check_pages.py [--base URL] [--report build/pages-check.json]
"""
import argparse
import json
import os
import sys
import urllib.request
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import ROOT, path, load_json, dump_json  # noqa: E402


def head(url: str, timeout: int = 20):
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", ""), r.headers.get("Content-Length")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "") if e.headers else "", None
    except Exception as e:
        return None, f"ERR:{type(e).__name__}", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://zrx-11.github.io/topic-handbook-series")
    ap.add_argument("--report", default="build/pages-check.json")
    args = ap.parse_args()

    links = load_json("data/pdf-links.json")
    results = []
    n200 = non200 = 0
    ctype = {}
    for b in links:
        url = f"{args.base}/{b['path'].lstrip('./')}"
        status, ctype_h, length = head(url)
        local_bytes = os.path.getsize(path("pdf", b["file"])) if os.path.exists(path("pdf", b["file"])) else None
        size_ok = (length is None) or (local_bytes is None) or (int(length) == local_bytes)
        if status == 200:
            n200 += 1
        else:
            non200 += 1
        ctype[ctype_h] = ctype.get(ctype_h, 0) + 1
        results.append({"slug": b["slug"], "name": b["name"], "url": url,
                        "status": status, "content_type": ctype_h,
                        "remote_bytes": int(length) if length and length.isdigit() else None,
                        "local_bytes": local_bytes, "size_ok": size_ok})

    # 首页与目录版
    extra = []
    n_books = len(load_json("data/books.json")["books"])
    for rel in ("", "index.html", f"catalog/catalog-{n_books}.pdf", "data/pdf-links.json"):
        status, c, length = head(f"{args.base}/{rel}")
        extra.append({"path": rel or "/", "status": status, "content_type": c})

    report = {"base": args.base, "pdf": {"total": len(links), "ok_200": n200, "non_200": non200,
                                         "content_type_distribution": ctype},
              "extra": extra, "results": results}
    dump_json(report, args.report)
    print(f"[pages] PDF 200={n200} 非200={non200} Content-Type={ctype}")
    for e in extra:
        print(f"[pages] {e['path']} -> {e['status']} {e['content_type']}")
    bad = [r for r in results if not r["size_ok"]]
    if bad:
        print(f"[pages][WARN] 字节不一致 {len(bad)} 条")
    return 0 if non200 == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
