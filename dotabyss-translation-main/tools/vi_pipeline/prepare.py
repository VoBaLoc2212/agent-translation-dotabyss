"""Create a complete per-scene V2 workspace without touching translations."""
from __future__ import annotations
from datetime import datetime, timezone
import re
from pathlib import Path
from .chunking import chunk_ranges, context_entries
from .config import Paths
from .hashing import file_sha256
from .json_io import PipelineError, atomic_write_json, read_ordered_object

_TOKEN_RE = re.compile(r"<[^<>]+>|</>|\{\{[^{}]+\}\}|\{[^{}]+\}|%(?:\d+\$)?[a-zA-Z]|%[^%\s]+%|\\[nrt]")
_TAG_RE = re.compile(r"<[^<>]+>|</>")


def prepare_scene(paths: Paths, scene_id: str, *, chunk_size: int = 30, context: int = 5, force: bool = False) -> dict:
    scene = paths.novels_root / scene_id
    source_path = scene / "ja.json"
    if not source_path.is_file():
        raise PipelineError(f"scene {scene_id}: ja.json is missing")
    source = read_ordered_object(source_path)
    english = read_ordered_object(scene / "en.json") if (scene / "en.json").is_file() else {}
    previous = read_ordered_object(scene / "vi.json") if (scene / "vi.json").is_file() else {}
    work = paths.work_root / scene_id
    if work.exists() and any(work.iterdir()) and not force:
        raise PipelineError(f"workspace already exists: {work}; use --force")
    for name in ("context", "chunks", "translated", "patches", "reports"):
        (work / name).mkdir(parents=True, exist_ok=True)
    source_hash = file_sha256(source_path)
    entries = []
    anomalies = []
    for index, (key, value) in enumerate(source.items()):
        if key != value:
            anomalies.append({"index": index, "key": key, "source": value, "code": "KEY_VALUE_ANOMALY"})
        entries.append({
            "index": index,
            "key": key,
            "source": value,
            "english_reference": english.get(key),
            "previous_vi": previous.get(key),
            "legacy_reference": None,
            "context_before": [],
            "context_after": [],
            "placeholders": [t for t in _TOKEN_RE.findall(value) if not t.startswith("<")],
            "tags": _TAG_RE.findall(value),
            "speaker": None,
            "status": "PENDING",
        })
    chunks = []
    for number, (start, end) in enumerate(chunk_ranges(len(entries), chunk_size), 1):
        before, after = context_entries(entries, start, end, context)
        chunk_id = f"chunk_{number:03d}"
        payload = {
            "scene_id": scene_id,
            "chunk_id": chunk_id,
            "source_hash": source_hash,
            "range": [start, end],
            "context_before": before,
            "entries": entries[start:end],
            "context_after": after,
            "context_entries_read_only": True,
        }
        filename = f"{chunk_id}.source.json"
        atomic_write_json(work / "chunks" / filename, payload)
        chunks.append({"chunk_id": chunk_id, "file": filename, "start": start, "end": end})
    manifest = {
        "scene_id": scene_id,
        "source_path": source_path.relative_to(paths.repo_root).as_posix(),
        "source_hash": source_hash,
        "entry_count": len(entries),
        "entries": entries,
        "chunks": chunks,
        "anomalies": anomalies,
    }
    atomic_write_json(work / "scene-manifest.json", manifest)
    atomic_write_json(work / "source-snapshot.json", source)
    atomic_write_json(work / "state.json", {
        "scene_id": scene_id,
        "source_hash": source_hash,
        "status": "IN_PROGRESS",
        "prepared_at": datetime.now(timezone.utc).isoformat(),
        "merge_applied": False,
    })
    return {"scene_id": scene_id, "workspace": str(work), "source_hash": source_hash, "entry_count": len(entries), "chunk_count": len(chunks), "anomaly_count": len(anomalies)}
