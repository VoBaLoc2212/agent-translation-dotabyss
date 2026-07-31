from __future__ import annotations
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / "tools"))
FIXTURES = Path(__file__).parent / "fixtures"

from vi_pipeline.config import Paths


def write_json(path: Path, data) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def paths_for(root: Path) -> Paths:
    project = root / "dotabyss-translation-main"
    return Paths(root, project, project / "translations" / "novels", project / "work" / "vi_pipeline", root / "TRANSLATION_PROGRESS_VI.md")
