"""Data models shared by V2 commands."""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any

SEVERITIES = ("BLOCKER", "MAJOR", "MINOR", "WARNING", "INFO")
STATUSES = ("PENDING", "IN_PROGRESS", "NEEDS_QA", "NEEDS_FIX", "BLOCKED", "COMPLETED")


@dataclass
class QAIssue:
    code: str
    severity: str
    message: str
    key: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {key: value for key, value in asdict(self).items() if value not in (None, {})}


@dataclass
class QAReport:
    scene_id: str
    source_hash: str | None
    target_hash: str | None
    issues: list[QAIssue]

    @property
    def blocker_count(self) -> int:
        return sum(issue.severity == "BLOCKER" for issue in self.issues)

    @property
    def ok(self) -> bool:
        return self.blocker_count == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "scene_id": self.scene_id,
            "source_hash": self.source_hash,
            "target_hash": self.target_hash,
            "ok": self.ok,
            "blocker_count": self.blocker_count,
            "issue_counts": {severity: sum(i.severity == severity for i in self.issues) for severity in SEVERITIES},
            "issues": [issue.to_dict() for issue in self.issues],
        }
