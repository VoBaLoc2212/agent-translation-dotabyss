"""Managed-region progress updates with source/QA hash awareness."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from .json_io import PipelineError
from .core import _atomic_write

START = "<!-- VI_PIPELINE_MANAGED_START -->"
END = "<!-- VI_PIPELINE_MANAGED_END -->"


def render_managed(inventory: dict) -> str:
    counts = inventory.get("counts", {})
    lines = [START, "| Trạng thái | Số scene |", "|---|---:|"]
    for status in ("PENDING", "IN_PROGRESS", "NEEDS_QA", "NEEDS_FIX", "BLOCKED", "COMPLETED"):
        lines.append(f"| `{status}` | {counts.get(status, 0)} |")
    lines.extend([
        "",
        f"- Tổng scene có `ja.json`: **{inventory.get('total', 0)}**",
        f"- Có `en.json`: **{inventory.get('with_en', 0)}**",
        f"- Có `vi.json`: **{inventory.get('with_vi', 0)}**",
        f"- Audit: `{inventory.get('generated_at')}`",
        END,
    ])
    return "\n".join(lines)


def update_progress(progress_path: Path, inventory: dict) -> None:
    text = progress_path.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise PipelineError("progress managed markers are missing or duplicated")
    before, remainder = text.split(START, 1)
    _, after = remainder.split(END, 1)
    updated = before + render_managed(inventory) + after
    timestamp = inventory.get("generated_at") or datetime.now(timezone.utc).isoformat()
    import re
    updated = re.sub(r"(?m)^last_updated:.*$", f"last_updated: {timestamp}", updated, count=1)
    _atomic_write(progress_path, updated.encode("utf-8"))
