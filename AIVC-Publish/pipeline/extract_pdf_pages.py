#!/usr/bin/env python3
"""Render selected PDF pages to PNG for source verification.

Usage:
    python pipeline/extract_pdf_pages.py <pdf> <outdir> <page1> [page2 ...]
Page numbers are 1-based.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pypdfium2 as pdfium


def main() -> None:
    pdf_path = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    pages = [int(value) for value in sys.argv[3:]]
    out_dir.mkdir(parents=True, exist_ok=True)

    document = pdfium.PdfDocument(str(pdf_path))
    for page_number in pages:
        page = document[page_number - 1]
        bitmap = page.render(scale=2.0).to_pil()
        target = out_dir / f"paper-page-{page_number:02d}.png"
        bitmap.save(target)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        print(f"saved {target}")
        print(f"sha256 {digest}")


if __name__ == "__main__":
    main()
