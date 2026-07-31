import tempfile
import unittest
from pathlib import Path
from _support import paths_for, write_json
from vi_pipeline.inventory import audit_repository
from vi_pipeline.progress import update_progress


class ProgressTests(unittest.TestCase):
    def test_no_completed_without_qa_and_source_change_invalidates(self):
        with tempfile.TemporaryDirectory() as td:
            paths = paths_for(Path(td)); scene = paths.novels_root / "sample"
            write_json(scene/"ja.json", {"甲":"甲"}); write_json(scene/"vi.json", {"甲":"Một"})
            first = audit_repository(paths, update_progress_file=False)
            self.assertEqual(0, first["counts"]["COMPLETED"])
            write_json(scene/"ja.json", {"甲":"甲", "乙":"乙"})
            second = audit_repository(paths, update_progress_file=False)
            self.assertEqual(1, second["counts"]["NEEDS_FIX"])

    def test_managed_update_preserves_manual_notes(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"progress.md"
            path.write_text("---\nlast_updated: old\n---\nmanual before\n<!-- VI_PIPELINE_MANAGED_START -->\nold\n<!-- VI_PIPELINE_MANAGED_END -->\nmanual after\n",encoding="utf-8")
            update_progress(path,{"counts":{},"total":0,"with_en":0,"with_vi":0,"generated_at":"2026-01-01T00:00:00+00:00"})
            text=path.read_text(encoding="utf-8")
            self.assertIn("manual before",text); self.assertIn("manual after",text)

if __name__ == "__main__": unittest.main()
