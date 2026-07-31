import tempfile
import unittest
from pathlib import Path
from _support import FIXTURES
from vi_pipeline.json_io import PipelineError, atomic_write_json, read_ordered_object


class JsonIOTests(unittest.TestCase):
    def test_duplicate_key_is_blocker(self):
        with self.assertRaises(PipelineError):
            read_ordered_object(FIXTURES / "duplicate_key" / "ja.json")

    def test_malformed_json_is_blocker(self):
        with self.assertRaises(PipelineError):
            read_ordered_object(FIXTURES / "malformed_json" / "vi.json")

    def test_atomic_write_leaves_no_temp(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "out.json"
            atomic_write_json(path, {"甲": "Một"})
            self.assertEqual({"甲": "Một"}, read_ordered_object(path))
            self.assertFalse(list(path.parent.glob(".*.tmp")))

if __name__ == "__main__": unittest.main()
