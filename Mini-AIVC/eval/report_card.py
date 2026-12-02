"""A tiny report-card writer (JSON + Markdown).

Every stage writes a report card so results are comparable across runs and
easy to paste into a PR / stage report.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _format_value(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def write_report_card(
    out_dir: Path,
    stage: str,
    metrics: dict[str, float],
    config: dict[str, Any],
    runtime_sec: float,
    extra: dict[str, Any] | None = None,
) -> tuple[Path, Path]:
    """Write ``report_card.json`` and ``report.md``. Returns their paths."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "stage": stage,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "runtime_sec": round(float(runtime_sec), 3),
        "metrics": {k: float(v) for k, v in metrics.items()},
        "config": config,
        "extra": extra or {},
    }

    json_path = out_dir / "report_card.json"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"# Mini-AIVC report: {stage}",
        "",
        f"- created_at: `{payload['created_at']}`",
        f"- runtime_sec: `{payload['runtime_sec']}`",
        "",
        "## Metrics",
        "",
        "| metric | value |",
        "|---|---|",
    ]
    for key, value in payload["metrics"].items():
        lines.append(f"| `{key}` | {_format_value(value)} |")

    if payload["extra"]:
        lines.extend(["", "## Run info", "", "| key | value |", "|---|---|"])
        for key, value in payload["extra"].items():
            lines.append(f"| `{key}` | {_format_value(value)} |")

    lines.extend(
        [
            "",
            "## Reproduction",
            "",
            "```bash",
            f"python scripts/run_stage.py --stage {stage}",
            "```",
            "",
            "> This report is generated automatically. Do not edit by hand.",
        ]
    )
    md_path = out_dir / "report.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return json_path, md_path
