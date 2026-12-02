#!/usr/bin/env python3
"""Fetch one official source page and list image assets for source verification.

Usage:
    python pipeline/fetch_official_source.py <url> <out.html>
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import requests


def main() -> None:
    url = sys.argv[1]
    out = Path(sys.argv[2])
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(response.content)
    print(f"saved {out}")
    print(f"bytes {len(response.content)}")
    print(f"sha256 {hashlib.sha256(response.content).hexdigest()}")
    images = re.findall(
        r"<img[^>]+(?:src|data-src)=[\"']([^\"']+)",
        response.text,
        flags=re.I,
    )
    print(f"images {len(images)}")
    for image in images[:100]:
        print(image[:300])


if __name__ == "__main__":
    main()
