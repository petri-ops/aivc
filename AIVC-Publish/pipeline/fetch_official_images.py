#!/usr/bin/env python3
"""Download selected images from a saved official HTML snapshot.

Usage:
    python pipeline/fetch_official_images.py <html> <outdir> <name1> [name2 ...]
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests


def main() -> None:
    html_path = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    names = sys.argv[3:]
    base = "https://arcinstitute.org/news/virtual-cell-challenge-2026-wrap-up/"
    html = html_path.read_text(encoding="utf-8", errors="replace")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        match = re.search(
            rf"<img[^>]+(?:src|data-src)=[\"'][^\"']*{re.escape(name)}[\"'][^>]*>",
            html,
            flags=re.I,
        )
        if not match:
            print(f"missing img tag for {name}")
            continue
        src = re.search(r"(?:src|data-src)=[\"']([^\"']+)", match.group(0), flags=re.I)
        if not src:
            print(f"missing src for {name}")
            continue
        url = urljoin(base, src.group(1))
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        target = out_dir / name
        target.write_bytes(response.content)
        print(f"saved {target} <- {url}")
        print(f"bytes {len(response.content)}")
        print(f"sha256 {hashlib.sha256(response.content).hexdigest()}")


if __name__ == "__main__":
    main()
