"""Repository-wide V2 scene inventory and baseline report generation."""
from __future__ import annotations
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
from .config import Paths
from .hashing import file_sha256
from .json_io import PipelineError, atomic_write_json, read_ordered_object
from .progress import update_progress
from .validate import validate_paths


def _qa_completed(scene_id: str, source_hash: str, target_hash: str, work_root: Path) -> bool:
    reports = work_root / scene_id / "reports"
    try:
        structural = json.loads((reports / "structural-qa.json").read_text(encoding="utf-8"))
        linguistic = json.loads((reports / "linguistic-qa.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(
        structural.get("ok") is True
        and structural.get("source_hash") == source_hash
        and structural.get("target_hash") == target_hash
        and linguistic.get("linguistic_qa") == "PASS"
        and linguistic.get("source_hash") == source_hash
        and linguistic.get("target_hash") == target_hash
    )


def audit_repository(paths: Paths, *, scene_id: str | None = None, update_progress_file: bool = True, json_report: Path | None = None) -> dict:
    scene_dirs = [paths.novels_root / scene_id] if scene_id else sorted(p.parent for p in paths.novels_root.glob("*/ja.json"))
    records = []
    structural_issues = []
    for scene in scene_dirs:
        source, english, target = scene / "ja.json", scene / "en.json", scene / "vi.json"
        record = {"scene_id": scene.name, "ja": source.is_file(), "en": english.is_file(), "vi": target.is_file()}
        if not source.is_file():
            record.update(status="BLOCKED", blocker="ja.json missing")
        elif not target.is_file():
            record.update(status="PENDING", source_hash=file_sha256(source))
        else:
            try:
                report = validate_paths(scene.name, source, target)
                record.update(source_hash=report.source_hash, vi_hash=report.target_hash, validation=report.to_dict())
                if report.blocker_count:
                    record["status"] = "NEEDS_FIX"
                    structural_issues.append(record)
                elif _qa_completed(scene.name, report.source_hash or "", report.target_hash or "", paths.work_root):
                    record["status"] = "COMPLETED"
                else:
                    record["status"] = "NEEDS_QA"
            except (PipelineError, OSError) as exc:
                record.update(status="NEEDS_FIX", blocker=str(exc))
                structural_issues.append(record)
        records.append(record)
    counts = Counter(record["status"] for record in records)
    generated = datetime.now(timezone.utc).isoformat()
    inventory = {
        "schema_version": 2,
        "generated_at": generated,
        "source_root": paths.novels_root.relative_to(paths.repo_root).as_posix(),
        "total": len(records),
        "with_en": sum(r["en"] for r in records),
        "with_vi": sum(r["vi"] for r in records),
        "counts": {status: counts.get(status, 0) for status in ("PENDING", "IN_PROGRESS", "NEEDS_QA", "NEEDS_FIX", "BLOCKED", "COMPLETED")},
        "scenes": records,
    }
    report_root = paths.repo_root / "reports" / "vi"
    report_root.mkdir(parents=True, exist_ok=True)
    destination = json_report or report_root / "inventory.json"
    atomic_write_json(destination, inventory)
    atomic_write_json(report_root / "structural-issues.json", {"generated_at": generated, "count": len(structural_issues), "scenes": structural_issues})
    assets = paths.repo_root / "Translation" / "vi" / "RedirectedResources" / "assets" / "unnamed_assetbundle"
    asset_ids = {p.stem for p in assets.glob("*.txt")} if assets.is_dir() else set()
    atomic_write_json(report_root / "legacy-cross-reference.json", {
        "generated_at": generated,
        "policy": "REFERENCE_ONLY",
        "legacy_asset_count": len(asset_ids),
        "scene_ids_with_legacy_asset": sorted(asset_ids & {r["scene_id"] for r in records}),
    })
    md = ["# Vietnamese Novel Inventory", "", f"Generated: `{generated}`", "", "| Status | Scenes |", "|---|---:|"]
    for status, count in inventory["counts"].items():
        md.append(f"| `{status}` | {count} |")
    md.extend(["", f"- Total: **{len(records)}**", f"- With `vi.json`: **{inventory['with_vi']}**", "- Existing outputs are never automatically `COMPLETED` without matching structural and linguistic QA hashes."])
    (report_root / "inventory.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    if update_progress_file and scene_id is None:
        update_progress(paths.progress_file, inventory)
    return inventory
