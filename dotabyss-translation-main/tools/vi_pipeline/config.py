"""Shared configuration and repository path discovery."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Paths:
    repo_root: Path
    project_root: Path
    novels_root: Path
    work_root: Path
    progress_file: Path


def find_repo_root(start: Path | None = None) -> Path:
    current = (start or Path(__file__)).resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    raise RuntimeError("cannot locate Git repository root")


def project_paths(repo_root: Path | None = None) -> Paths:
    root = (repo_root or find_repo_root()).resolve()
    project = root / "dotabyss-translation-main"
    return Paths(
        repo_root=root,
        project_root=project,
        novels_root=project / "translations" / "novels",
        work_root=project / "work" / "vi_pipeline",
        progress_file=root / "TRANSLATION_PROGRESS_VI.md",
    )
