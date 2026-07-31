"""Guarded value-only patch application."""
from __future__ import annotations
from pathlib import Path
from .config import Paths
from .hashing import file_sha256
from .json_io import PipelineError, atomic_write_json, read_ordered_object
from .validate import validate_objects, write_structural_reports


def apply_scene_patch(paths: Paths, scene_id: str, patch_path: Path) -> dict:
    scene = paths.novels_root / scene_id
    source_path, target_path = scene / "ja.json", scene / "vi.json"
    source = read_ordered_object(source_path)
    target = read_ordered_object(target_path)
    patch = read_ordered_object(patch_path, string_values=False)
    source_hash = file_sha256(source_path)
    if patch.get("scene_id") != scene_id or patch.get("source_hash") != source_hash:
        raise PipelineError("patch scene/source hash mismatch")
    changes = patch.get("changes")
    if not isinstance(changes, list) or not changes:
        raise PipelineError("patch changes must be a non-empty array")
    updated = dict(target); seen = set()
    for change in changes:
        if not isinstance(change, dict):
            raise PipelineError("patch change must be an object")
        key, old, new = change.get("key"), change.get("old_value"), change.get("new_value")
        if not isinstance(key, str) or not isinstance(old, str) or not isinstance(new, str):
            raise PipelineError("patch key/old_value/new_value must be strings")
        if key in seen:
            raise PipelineError(f"duplicate patch key: {key!r}")
        seen.add(key)
        if key not in source or key not in target:
            raise PipelineError(f"patch key does not exist: {key!r}")
        if target[key] != old:
            raise PipelineError(f"old value mismatch for key: {key!r}")
        updated[key] = new
    report = validate_objects(scene_id, source, updated, source_hash, None)
    if report.blocker_count:
        raise PipelineError(f"patched output has {report.blocker_count} blocker(s)")
    backup_path = atomic_write_json(target_path, updated, backup=True)
    write_structural_reports(report, paths.work_root / scene_id / "reports")
    return {"scene_id": scene_id, "changed": len(changes), "backup": str(backup_path) if backup_path else None, "target_hash": file_sha256(target_path)}
