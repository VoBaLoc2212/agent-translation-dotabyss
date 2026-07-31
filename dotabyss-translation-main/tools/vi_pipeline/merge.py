"""Merge strict translator partials into workspace staging and optionally final vi.json."""
from __future__ import annotations
from datetime import datetime, timezone
import json
from pathlib import Path
from .config import Paths
from .hashing import file_sha256
from .json_io import PipelineError, atomic_write_json, read_ordered_object
from .validate import validate_objects, write_structural_reports


def merge_scene(paths: Paths, scene_id: str, *, apply: bool = False) -> dict:
    scene = paths.novels_root / scene_id
    work = paths.work_root / scene_id
    source_path = scene / "ja.json"
    source = read_ordered_object(source_path)
    source_hash = file_sha256(source_path)
    manifest_path = work / "scene-manifest.json"
    if not manifest_path.is_file():
        raise PipelineError("scene workspace is not prepared")
    manifest = read_ordered_object(manifest_path, string_values=False)
    if manifest.get("scene_id") != scene_id or manifest.get("source_hash") != source_hash:
        raise PipelineError("workspace scene/source hash mismatch")
    chunks = {item["chunk_id"]: item for item in manifest.get("chunks", [])}
    merged: dict[str, str] = {}
    seen_indices: set[int] = set()
    files = sorted((work / "translated").glob("chunk_*.vi.json"))
    if not files:
        raise PipelineError("no translated partial files found")
    for path in files:
        payload = read_ordered_object(path, string_values=False)
        chunk_id = payload.get("chunk_id")
        if payload.get("scene_id") != scene_id or payload.get("source_hash") != source_hash or chunk_id not in chunks:
            raise PipelineError(f"invalid scene/source/chunk metadata in {path.name}")
        entries = payload.get("entries")
        if not isinstance(entries, list):
            raise PipelineError(f"entries must be an array in {path.name}")
        start, end = chunks[chunk_id]["start"], chunks[chunk_id]["end"]
        for item in entries:
            if not isinstance(item, dict) or not isinstance(item.get("index"), int) or not isinstance(item.get("key"), str) or not isinstance(item.get("translation"), str):
                raise PipelineError(f"invalid translated entry in {path.name}")
            index, key, value = item["index"], item["key"], item["translation"]
            if not (start <= index < end):
                raise PipelineError(f"entry index outside chunk range in {path.name}: {index}")
            expected_key = list(source)[index]
            if key != expected_key:
                raise PipelineError(f"entry key/index mismatch in {path.name}: {index}")
            if index in seen_indices or key in merged:
                raise PipelineError(f"duplicate translated entry: {key!r}")
            seen_indices.add(index); merged[key] = value
    missing = [key for key in source if key not in merged]
    if missing:
        raise PipelineError(f"incomplete merge: {len(missing)} missing key(s)")
    ordered = {key: merged[key] for key in source}
    report = validate_objects(scene_id, source, ordered, source_hash, None)
    write_structural_reports(report, work / "reports")
    if report.blocker_count:
        raise PipelineError(f"merge has {report.blocker_count} validation blocker(s)")
    staging = work / "vi.staging.json"
    atomic_write_json(staging, ordered)
    backup = None
    if apply:
        target = scene / "vi.json"
        backup_path = atomic_write_json(target, ordered, backup=True)
        backup = str(backup_path) if backup_path else None
        state = {
            "scene_id": scene_id,
            "source_hash": source_hash,
            "vi_hash": file_sha256(target),
            "status": "NEEDS_QA",
            "merge_applied": True,
            "applied_at": datetime.now(timezone.utc).isoformat(),
        }
        atomic_write_json(work / "state.json", state)
    return {"scene_id": scene_id, "source_hash": source_hash, "entry_count": len(ordered), "staging": str(staging), "applied": apply, "backup": backup, "blocker_count": report.blocker_count}
