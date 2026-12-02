#!/usr/bin/env python3
"""Check that publishing content stays internally consistent.

The script treats the workspace as one system. It verifies that each article
has a paired deep note and XHS draft, that both carry the article-card fields,
that reader-facing text no longer contains verification/self-proof material,
and that every article number is present in the topic backlog.

Usage:
    python pipeline/check_sync.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "content" / "笔记"
BACKLOG = ROOT / "content" / "选题清单.md"

DEEP_RE = re.compile(r"^(\d{3})-AIVC真实试用-.+\.md$")
BODY_RE = re.compile(r"^(\d{3})-AIVC小红书-.+-正文\.md$")

DEEP_FIELDS = ("title", "status", "role", "theme", "purpose", "practice", "source")
BODY_FIELDS = ("标题建议", "主题", "目的", "实践", "来源")

FORBIDDEN = re.compile(
    r"数据核对路径与出图命令"
    r"|出图命令与自检"
    r"|make_figs\.py"
    r"|check_figs\.py"
    r"|TOTAL FAILS"
    r"|papers/originals"
    r"|SHA256"
    r"|repro_transcript"
    r"|相关记录："
    r"|未覆盖（诚实标注）"
    r"|口径："
    r"|证据链"
    r"|\| 证据 \|"
    r"|^evidence:"
    r"|^证据:"
)

GENERIC_HEADINGS = re.compile(
    r"^##\s+\d+\s+(关键属性|成分拆解|关键观察|实践要点|严格复现|证据链与图表说明)\s*$"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> int:
    errors: list[str] = []

    deep: dict[str, Path] = {}
    body: dict[str, Path] = {}
    for path in sorted(NOTES.rglob("*.md")):
        if path.name.startswith("_TEMPLATE"):
            continue
        match = DEEP_RE.match(path.name)
        if match:
            deep[match.group(1)] = path
            continue
        match = BODY_RE.match(path.name)
        if match:
            body[match.group(1)] = path

    if set(deep) != set(body):
        only_deep = sorted(set(deep) - set(body))
        only_body = sorted(set(body) - set(deep))
        if only_deep:
            errors.append(f"missing XHS body for: {', '.join(only_deep)}")
        if only_body:
            errors.append(f"missing deep note for: {', '.join(only_body)}")

    backlog = read(BACKLOG) if BACKLOG.exists() else ""

    for number in sorted(set(deep) | set(body)):
        if number not in backlog:
            errors.append(f"{number}: missing from {BACKLOG.name}")

        if number in deep:
            text = read(deep[number])
            for field in DEEP_FIELDS:
                if not re.search(rf"^{field}:\s*\S", text, flags=re.M):
                    errors.append(f"{number}: deep note missing field `{field}`")
            for line_no, line in enumerate(text.splitlines(), 1):
                if FORBIDDEN.search(line):
                    errors.append(f"{number}: deep note L{line_no} contains self-proof/path text")
                if GENERIC_HEADINGS.match(line):
                    errors.append(f"{number}: deep note L{line_no} uses a generic heading")

        if number in body:
            text = read(body[number])
            for field in BODY_FIELDS:
                if not re.search(rf"^{field}:\s*\S", text, flags=re.M):
                    errors.append(f"{number}: XHS body missing field `{field}`")
            for line_no, line in enumerate(text.splitlines(), 1):
                if FORBIDDEN.search(line):
                    errors.append(f"{number}: XHS body L{line_no} contains self-proof/path text")

    if errors:
        print("SYNC CHECK: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"SYNC CHECK: OK ({len(deep)} article pairs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
