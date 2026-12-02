#!/usr/bin/env python
"""Allocate a new K-/P- ID and scaffold its note in AIVC-Notes.

Usage:
    python new_block.py K BIO "cell state"
    python new_block.py P L1 "datlinger real data"

The script scans AIVC-Notes/content for existing IDs and picks the next
sequence. It writes a file from the skill assets and updates index.md.
"""

from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path

NOTES_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = NOTES_ROOT / "templates"
CONTENT = NOTES_ROOT / "content"
DOMAIN_DIRS = {"BIO": "bio", "MOD": "model", "ALG": "algo"}


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "untitled"


def next_id(prefix: str, group: str) -> str:
    if prefix == "K":
        pattern = re.compile(rf"K-{group}-(\d{{3}})")
        directory = CONTENT / "knowledge" / DOMAIN_DIRS[group]
    else:
        pattern = re.compile(rf"P-{group}-(\d{{3}})")
        directory = CONTENT / "practice" / group
    used = [
        int(match.group(1))
        for path in directory.glob("*.md")
        if (match := pattern.match(path.name))
    ]
    n = max(used, default=0) + 1
    return f"{prefix}-{group}-{n:03d}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", choices=["K", "P"])
    parser.add_argument("group", help="BIO/MOD/ALG for K; L0-L4 for P")
    parser.add_argument("title")
    args = parser.parse_args()

    prefix = args.prefix.upper()
    group = args.group.upper()
    if prefix == "K" and group not in DOMAIN_DIRS:
        parser.error(f"K domain must be one of {sorted(DOMAIN_DIRS)}")
    if prefix == "P" and group not in {"L0", "L1", "L2", "L3", "L4"}:
        parser.error("P stage must be L0-L4")

    new_id = next_id(prefix, group)
    slug = slugify(args.title)
    if prefix == "K":
        target = CONTENT / "knowledge" / DOMAIN_DIRS[group] / f"{new_id}-{slug}.md"
        template = (TEMPLATES / "knowledge.md").read_text(encoding="utf-8")
        template = (
            template.replace("K-DOM-000", new_id)
            .replace("domain: BIO", f"domain: {group}")
            .replace("概念标题", args.title)
            .replace("YYYY-MM-DD", date.today().isoformat())
        )
    else:
        target = CONTENT / "practice" / group / f"{new_id}-{slug}.md"
        template = (TEMPLATES / "practice.md").read_text(encoding="utf-8")
        template = (
            template.replace("P-L?-000", new_id)
            .replace("stage: L?", f"stage: {group}")
            .replace("实践标题", args.title)
            .replace("YYYY-MM-DD", date.today().isoformat())
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(template, encoding="utf-8")
    print(f"[ok] created {target}")
    print(f"[next] register {new_id} in {CONTENT / 'index.md'} and timeline.md")


if __name__ == "__main__":
    main()
