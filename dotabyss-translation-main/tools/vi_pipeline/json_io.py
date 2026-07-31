"""Duplicate-safe JSON IO and atomic UTF-8 writes."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from .core import PipelineError, _atomic_write, _backup, _json_bytes, load_json_object


def read_ordered_object(path: Path, *, string_values: bool = True) -> dict[str, Any]:
    return load_json_object(path, string_values=string_values)


def atomic_write_json(path: Path, data: Any, *, backup: bool = False) -> Path | None:
    backup_path = _backup(path) if backup and path.exists() else None
    _atomic_write(path, _json_bytes(data))
    return backup_path

__all__ = ["PipelineError", "read_ordered_object", "atomic_write_json"]
