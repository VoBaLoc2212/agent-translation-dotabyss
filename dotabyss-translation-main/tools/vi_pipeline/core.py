"""Safe, standard-library pipeline for Japanese-to-Vietnamese scene JSON."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from typing import Any, Iterable, Mapping, Sequence


class PipelineError(ValueError):
    """A user-correctable pipeline or data error."""


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    key: str | None = None
    severity: str = "error"

    def to_dict(self) -> dict[str, str]:
        result = {"severity": self.severity, "code": self.code, "message": self.message}
        if self.key is not None:
            result["key"] = self.key
        return result


@dataclass(frozen=True)
class ValidationReport:
    issues: tuple[Issue, ...]

    @property
    def ok(self) -> bool:
        return not any(issue.severity == "error" for issue in self.issues)

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "issue_count": len(self.issues),
                "issues": [issue.to_dict() for issue in self.issues]}


class _DuplicateKey(PipelineError):
    pass


def _pairs_to_dict(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateKey(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_json_object(path: str | os.PathLike[str], *, string_values: bool = True) -> dict[str, Any]:
    """Load a UTF-8 JSON object while rejecting duplicate keys."""
    file_path = Path(path)
    try:
        raw = file_path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise PipelineError(f"cannot read {file_path}: {exc}") from exc
    try:
        data = json.loads(raw, object_pairs_hook=_pairs_to_dict)
    except _DuplicateKey:
        raise
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise PipelineError(f"invalid JSON in {file_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise PipelineError(f"top level of {file_path} must be a JSON object")
    if not all(isinstance(key, str) for key in data):
        raise PipelineError(f"all keys in {file_path} must be strings")
    if string_values and not all(isinstance(value, str) for value in data.values()):
        raise PipelineError(f"all values in {file_path} must be strings")
    return data


def file_sha256(path: str | os.PathLike[str]) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def value_sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


# Runtime substitutions found in Dot Abyss plus common .NET/printf variables.
_PLACEHOLDER_RE = re.compile(
    r"\{(?:[^{}]|\{[^{}]*\})+\}|%\[[^\]]+\]|%(?:\d+\$)?[-+#0 ]*\d*(?:\.\d+)?[a-zA-Z]|"
    r"\$\{[^}]+\}|\\[nrt]|\[(?:[A-Z][A-Z0-9_.]*)(?:[:=][^\]]*)?\]"
)
_TAG_RE = re.compile(r"</?[A-Za-z][^<>]*?>")
_JAPANESE_RE = re.compile(r"[\u3040-\u30ff\u31f0-\u31ff]")
_CJK_PUNCT_RE = re.compile(r"[。、！？「」『』【】〔〕（）［］｛｝〈〉《》・〜～] ".rstrip())
_CONTEXT_MARKER = "[[CẦN NGỮ CẢNH]]"


def _tokens(pattern: re.Pattern[str], text: str) -> Counter[str]:
    return Counter(pattern.findall(text))


def validate_pair(source: Mapping[str, Any], target: Mapping[str, Any]) -> ValidationReport:
    """Validate exact shape and blocker-level translation invariants."""
    issues: list[Issue] = []
    source_keys, target_keys = list(source), list(target)
    for key in source_keys:
        if key not in target:
            issues.append(Issue("missing_key", "target is missing source key", key))
    for key in target_keys:
        if key not in source:
            issues.append(Issue("extra_key", "target contains unknown key", key))
    if set(source_keys) == set(target_keys) and source_keys != target_keys:
        issues.append(Issue("key_order", "target key order differs from source"))

    for key in source_keys:
        if key not in target:
            continue
        src, dst = source[key], target[key]
        if not isinstance(src, str) or not isinstance(dst, str):
            issues.append(Issue("value_type", "source and target values must both be strings", key))
            continue
        if _tokens(_PLACEHOLDER_RE, src) != _tokens(_PLACEHOLDER_RE, dst):
            issues.append(Issue("placeholder_mismatch", "placeholder/escape sequence multiset differs", key))
        if _TAG_RE.findall(src) != _TAG_RE.findall(dst):
            issues.append(Issue("tag_mismatch", "markup tag sequence differs", key))
        if src.strip() and src == dst:
            issues.append(Issue("untranslated", "target is identical to source", key))
        elif _JAPANESE_RE.search(dst):
            issues.append(Issue("residual_japanese", "target contains Japanese kana", key))
        if _CONTEXT_MARKER in dst:
            issues.append(Issue("context_marker", "unresolved context marker remains", key))
        if _CJK_PUNCT_RE.search(dst):
            issues.append(Issue("cjk_punctuation", "target contains CJK punctuation", key))
    return ValidationReport(tuple(issues))


def validate_files(source: str | os.PathLike[str], target: str | os.PathLike[str]) -> ValidationReport:
    return validate_pair(load_json_object(source), load_json_object(target))


def _json_bytes(data: Any) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temp_path = Path(temporary)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp_path, mode)
        os.replace(temp_path, path)
        try:
            dir_fd = os.open(path.parent, os.O_DIRECTORY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except (AttributeError, OSError):
            pass
    except BaseException:
        temp_path.unlink(missing_ok=True)
        raise


def _backup(path: Path) -> Path | None:
    if not path.exists():
        return None
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = path.with_name(f"{path.name}.bak.{stamp}")
    shutil.copy2(path, backup)
    return backup


def prepare_chunks(source_path: str | os.PathLike[str], output_dir: str | os.PathLike[str],
                   *, chunk_size: int = 20, context: int = 5, force: bool = False) -> dict[str, Any]:
    """Create ordered translation chunks with read-only surrounding context."""
    if chunk_size < 1 or context < 0:
        raise PipelineError("chunk_size must be positive and context must be non-negative")
    source_file, out = Path(source_path), Path(output_dir)
    source = load_json_object(source_file)
    if out.exists() and any(out.iterdir()) and not force:
        raise PipelineError(f"output directory is not empty: {out}; use force to replace generated files")
    out.mkdir(parents=True, exist_ok=True)
    if force:
        for old in out.glob("chunk_*.json"):
            old.unlink()
        (out / "manifest.json").unlink(missing_ok=True)

    pairs = list(source.items())
    chunks: list[dict[str, Any]] = []
    for index, start in enumerate(range(0, len(pairs), chunk_size), 1):
        end = min(start + chunk_size, len(pairs))
        filename = f"chunk_{index:03d}.json"
        payload = {
            "schema_version": 2,
            "source_sha256": file_sha256(source_file),
            "range": [start, end],
            "context_before": dict(pairs[max(0, start - context):start]),
            "entries": dict(pairs[start:end]),
            "context_after": dict(pairs[end:min(len(pairs), end + context)]),
        }
        _atomic_write(out / filename, _json_bytes(payload))
        chunks.append({"file": filename, "start": start, "end": end,
                       "keys": [key for key, _ in pairs[start:end]]})
    manifest = {"schema_version": 2, "source": str(source_file),
                "source_sha256": file_sha256(source_file), "entry_count": len(source),
                "chunk_size": chunk_size, "context": context, "chunks": chunks}
    _atomic_write(out / "manifest.json", _json_bytes(manifest))
    return manifest


def _load_partial(path: Path, source_hash: str) -> dict[str, str]:
    data = load_json_object(path, string_values=False)
    if "entries" in data:
        if data.get("schema_version") != 2:
            raise PipelineError(f"unsupported chunk schema in {path}")
        if data.get("source_sha256") != source_hash:
            raise PipelineError(f"stale chunk source hash in {path}")
        entries = data["entries"]
        if not isinstance(entries, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                                    for k, v in entries.items()):
            raise PipelineError(f"entries in {path} must be a string-to-string object")
        return entries
    if not all(isinstance(value, str) for value in data.values()):
        raise PipelineError(f"partial {path} must contain string values")
    return data  # type: ignore[return-value]


def merge_partials(source_path: str | os.PathLike[str], partial_paths: Sequence[str | os.PathLike[str]],
                   output_path: str | os.PathLike[str], *, apply: bool = False,
                   base_path: str | os.PathLike[str] | None = None,
                   require_complete: bool = True) -> dict[str, Any]:
    """Merge partial maps; by default only perform a validated dry run."""
    source_file, output = Path(source_path), Path(output_path)
    source = load_json_object(source_file)
    source_hash = file_sha256(source_file)
    merged: dict[str, str] = {}
    if base_path is not None:
        merged.update(load_json_object(base_path))
    elif output.exists():
        merged.update(load_json_object(output))

    origins: dict[str, Path] = {}
    for raw_path in partial_paths:
        path = Path(raw_path)
        for key, value in _load_partial(path, source_hash).items():
            if key not in source:
                raise PipelineError(f"unknown key {key!r} in {path}")
            if key in origins and merged[key] != value:
                raise PipelineError(f"conflict for key {key!r} between {origins[key]} and {path}")
            merged[key] = value
            origins[key] = path

    ordered = {key: merged[key] for key in source if key in merged}
    if require_complete and len(ordered) != len(source):
        missing = [key for key in source if key not in ordered]
        raise PipelineError(f"incomplete merge; missing {len(missing)} key(s): {missing[:5]}")
    report = validate_pair(source, ordered)
    if not report.ok:
        codes = ", ".join(sorted({issue.code for issue in report.issues}))
        raise PipelineError(f"merged output failed validation: {codes}")
    backup = None
    if apply:
        backup_path = _backup(output)
        backup = str(backup_path) if backup_path else None
        _atomic_write(output, _json_bytes(ordered))
    return {"valid": True, "applied": apply, "output": str(output), "backup": backup,
            "entry_count": len(ordered), "source_sha256": source_hash,
            "output_sha256": hashlib.sha256(_json_bytes(ordered)).hexdigest()}


def apply_guarded_patch(source_path: str | os.PathLike[str], target_path: str | os.PathLike[str],
                        patch_path: str | os.PathLike[str], *, apply: bool = False) -> dict[str, Any]:
    """Apply value-only changes guarded by source hash and old value/hash assertions."""
    source_file, target_file = Path(source_path), Path(target_path)
    source, target = load_json_object(source_file), load_json_object(target_file)
    patch = load_json_object(patch_path, string_values=False)
    expected_source = patch.get("source_sha256")
    if not isinstance(expected_source, str) or expected_source != file_sha256(source_file):
        raise PipelineError("source hash mismatch; patch is stale")
    changes = patch.get("changes")
    if not isinstance(changes, dict) or not changes:
        raise PipelineError("patch changes must be a non-empty object")
    updated = dict(target)
    for key, change in changes.items():
        if key not in source or key not in target:
            raise PipelineError(f"patch key {key!r} is not present in source and target")
        if not isinstance(change, dict) or not isinstance(change.get("new"), str):
            raise PipelineError(f"patch change for {key!r} requires string new value")
        old = target[key]
        if "old" in change and change["old"] != old:
            raise PipelineError(f"old value mismatch for key {key!r}")
        if "old_sha256" in change and change["old_sha256"] != value_sha256(old):
            raise PipelineError(f"old value hash mismatch for key {key!r}")
        if "old" not in change and "old_sha256" not in change:
            raise PipelineError(f"patch change for {key!r} needs old or old_sha256 guard")
        updated[key] = change["new"]
    report = validate_pair(source, updated)
    if not report.ok:
        codes = ", ".join(sorted({issue.code for issue in report.issues}))
        raise PipelineError(f"patched output failed validation: {codes}")
    backup = None
    if apply:
        backup_path = _backup(target_file)
        backup = str(backup_path) if backup_path else None
        _atomic_write(target_file, _json_bytes(updated))
    return {"valid": True, "applied": apply, "changed": len(changes),
            "target": str(target_file), "backup": backup}


def audit_scene(scene_dir: str | os.PathLike[str]) -> dict[str, Any]:
    scene = Path(scene_dir)
    source, target = scene / "ja.json", scene / "vi.json"
    result: dict[str, Any] = {"scene_id": scene.name, "scene": str(scene)}
    if not source.is_file():
        return {**result, "status": "BLOCKED", "error": "ja.json is missing"}
    try:
        source_data = load_json_object(source)
    except PipelineError as exc:
        return {**result, "status": "BLOCKED", "error": str(exc)}
    result.update({"source_entries": len(source_data), "source_sha256": file_sha256(source)})
    if not target.is_file():
        return {**result, "status": "PENDING"}
    try:
        target_data = load_json_object(target)
        report = validate_pair(source_data, target_data)
    except PipelineError as exc:
        return {**result, "status": "NEEDS_FIX", "error": str(exc)}
    result.update({"target_entries": len(target_data), "target_sha256": file_sha256(target),
                   "validation": report.to_dict()})
    result["status"] = "NEEDS_QA" if report.ok else "NEEDS_FIX"
    return result


def _progress_state(progress_path: Path | None) -> dict[str, Any]:
    if progress_path is None:
        return {}
    try:
        text = progress_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PipelineError(f"cannot read progress file {progress_path}: {exc}") from exc
    active = re.search(r"(?ms)^active_workflow:\s*.*?^\s+status:\s*([^\s#]+)", text)
    batch_match = re.search(r"(?ms)^current_batch:\s*(.*?)(?=^[A-Za-z_][\w-]*:|^---\s*$)", text)
    batch = re.findall(r"^\s*-\s*([^\s#]+)", batch_match.group(1), re.M) if batch_match else []
    return {"active_workflow_status": active.group(1) if active else None, "current_batch": batch}


def inventory(novels_root: str | os.PathLike[str], *, progress_path: str | os.PathLike[str] | None = None) -> dict[str, Any]:
    root = Path(novels_root)
    if not root.is_dir():
        raise PipelineError(f"novels root is not a directory: {root}")
    progress = _progress_state(Path(progress_path) if progress_path else None)
    in_progress = set(progress.get("current_batch", []))
    scenes = [audit_scene(path.parent) for path in sorted(root.glob("*/ja.json"))]
    for scene in scenes:
        if scene["scene_id"] in in_progress and scene["status"] != "NEEDS_FIX":
            scene["status"] = "IN_PROGRESS"
    counts = Counter(scene["status"] for scene in scenes)
    order = ("NEEDS_FIX", "NEEDS_QA", "PENDING", "IN_PROGRESS", "BLOCKED")
    counts_dict = {status: counts[status] for status in order if counts[status]}
    return {"root": str(root), "total": len(scenes), "counts": counts_dict,
            "progress": progress, "scenes": scenes}
