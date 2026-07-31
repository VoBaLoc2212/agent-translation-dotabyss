import tempfile
import unittest
from pathlib import Path
from _support import paths_for, write_json
from vi_pipeline.inventory import audit_repository


class InventoryTests(unittest.TestCase):
    def test_inventory_uses_pending_qa_fix_not_completed(self):
        with tempfile.TemporaryDirectory() as td:
            paths = paths_for(Path(td)); paths.novels_root.mkdir(parents=True)
            write_json(paths.novels_root / "pending" / "ja.json", {"甲": "甲"})
            write_json(paths.novels_root / "qa" / "ja.json", {"甲": "甲"})
            write_json(paths.novels_root / "qa" / "vi.json", {"甲": "Một"})
            write_json(paths.novels_root / "fix" / "ja.json", {"甲": "甲", "乙": "乙"})
            write_json(paths.novels_root / "fix" / "vi.json", {"甲": "Một"})
            report = audit_repository(paths, update_progress_file=False)
            self.assertEqual(1, report["counts"]["PENDING"])
            self.assertEqual(1, report["counts"]["NEEDS_QA"])
            self.assertEqual(1, report["counts"]["NEEDS_FIX"])
            self.assertEqual(0, report["counts"]["COMPLETED"])

if __name__ == "__main__": unittest.main()
