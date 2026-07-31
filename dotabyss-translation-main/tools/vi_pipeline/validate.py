"""Structural validation for ordered flat novel JSON."""
from __future__ import annotations
from collections import Counter
import json
import re
from pathlib import Path
from .hashing import file_sha256
from .json_io import PipelineError, atomic_write_json, read_ordered_object
from .models import QAIssue, QAReport

_TOKEN_RE = re.compile(r"<[^<>]+>|</>|\{\{[^{}]+\}\}|\{[^{}]+\}|%(?:\d+\$)?[-+#0 ]*\d*(?:\.\d+)?[a-zA-Z]|%[^%\s]+%|\\[nrt]")
_KANA_RE = re.compile(r"[\u3040-\u30ff\u31f0-\u31ff]")
_HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
_CJK_PUNCT_RE = re.compile(r"[，。！？]")
_ROMAJI_RE = re.compile(r"\b(?:yoshi|iya|etto)\b", re.I)
_PUNCT_ONLY_RE = re.compile(r"^[\s\W_]+$", re.UNICODE)


def _tokens(text: str) -> Counter[str]:
    result = Counter(_TOKEN_RE.findall(text))
    result["__NEWLINE__"] = text.count("\n")
    result["__TAB__"] = text.count("\t")
    return result


def validate_objects(scene_id: str, source: dict, target: dict, source_hash: str | None = None, target_hash: str | None = None) -> QAReport:
    issues: list[QAIssue] = []
    sk, tk = list(source), list(target)
    missing = [key for key in sk if key not in target]
    extra = [key for key in tk if key not in source]
    for key in missing:
        issues.append(QAIssue("MISSING_KEY", "BLOCKER", "Thiếu key nguồn trong output", key))
    for key in extra:
        issues.append(QAIssue("EXTRA_KEY", "BLOCKER", "Output có key ngoài nguồn", key))
    if not missing and not extra and sk != tk:
        issues.append(QAIssue("KEY_ORDER_MISMATCH", "BLOCKER", "Thứ tự key khác ja.json"))
    for key in sk:
        if key not in target:
            continue
        src, dst = source[key], target[key]
        if not isinstance(dst, str):
            issues.append(QAIssue("VALUE_NOT_STRING", "BLOCKER", "Value phải là string", key))
            continue
        if _tokens(src) != _tokens(dst):
            issues.append(QAIssue("TOKEN_MISMATCH", "BLOCKER", "Placeholder/tag/escape không khớp chính xác", key, {"source": dict(_tokens(src)), "target": dict(_tokens(dst))}))
        if not dst.strip():
            issues.append(QAIssue("EMPTY_VALUE", "BLOCKER", "Bản dịch trống", key))
        elif _PUNCT_ONLY_RE.fullmatch(dst):
            issues.append(QAIssue("PUNCTUATION_ONLY", "BLOCKER", "Bản dịch chỉ có dấu câu", key))
        if dst == key or dst == src:
            issues.append(QAIssue("UNTRANSLATED_VALUE", "BLOCKER", "Value giống nguyên văn Nhật", key))
        elif _KANA_RE.search(dst):
            issues.append(QAIssue("KANA_RESIDUE", "BLOCKER", "Value còn Hiragana/Katakana", key))
        if _HAN_RE.search(dst):
            issues.append(QAIssue("CJK_RESIDUE", "WARNING", "Value còn ký tự CJK; tên riêng/allowlist cần QA", key))
        if _ROMAJI_RE.search(dst):
            issues.append(QAIssue("ROMAJI_RESIDUE", "MAJOR", "Có romanization Nhật đáng ngờ", key))
        if _CJK_PUNCT_RE.search(dst):
            issues.append(QAIssue("CJK_PUNCTUATION", "MAJOR", "Có dấu câu CJK trong value", key))
    return QAReport(scene_id, source_hash, target_hash, issues)


def validate_paths(scene_id: str, source_path: Path, target_path: Path) -> QAReport:
    source = read_ordered_object(source_path)
    target = read_ordered_object(target_path, string_values=False)
    return validate_objects(scene_id, source, target, file_sha256(source_path), file_sha256(target_path))


def write_structural_reports(report: QAReport, reports_dir: Path) -> None:
    reports_dir.mkdir(parents=True, exist_ok=True)
    atomic_write_json(reports_dir / "structural-qa.json", report.to_dict())
    lines = [f"# Structural QA — {report.scene_id}", "", f"- PASS: **{report.ok}**", f"- Blocker: **{report.blocker_count}**", "", "## Issues", ""]
    for issue in report.issues:
        lines.append(f"- `{issue.severity}` `{issue.code}`{f' — `{issue.key}`' if issue.key else ''}: {issue.message}")
    if not report.issues:
        lines.append("- Không có issue.")
    (reports_dir / "structural-qa.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
