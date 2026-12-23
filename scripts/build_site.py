#!/usr/bin/env python3
"""Copy web/ to an output folder with every script and stylesheet URL stamped by content.

    python scripts/build_site.py --out _site

`styles.css` becomes `styles.css?v=<hash>`, so a browser never runs a new page against
an old script (docs/WEB_CACHE_BUSTING.md). The data files aren't stamped: `web/app.js`
fetches them with `cache: "no-cache"`, which asks the server on every load.
"""
import argparse
import hashlib
import re
import shutil
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"
ASSET = re.compile(r'(<link rel="stylesheet" href="|<script src=")([^"]*)(")')


def stamp(html, root):
    def one(m):
        asset = root / m[2]
        if not asset.is_file():
            raise SystemExit(f"build_site: index.html asks for {m[2]!r}, which is not in {root}")
        return f"{m[1]}{m[2]}?v={hashlib.sha256(asset.read_bytes()).hexdigest()[:10]}{m[3]}"

    html, n = ASSET.subn(one, html)
    tags = len(re.findall(r"<script\b|<link\b", html))
    if not n or n != tags:
        raise SystemExit(f"build_site: stamped {n} of {tags} script and link tags in index.html")
    return html


def build(web, out):
    if out.exists():
        raise SystemExit(f"build_site: {out} already exists; delete it first")
    page = stamp((web / "index.html").read_text(encoding="utf-8"), web)
    shutil.copytree(web, out)
    (out / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    build(WEB, parser.parse_args().out)
