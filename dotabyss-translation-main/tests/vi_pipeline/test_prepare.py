import json
import tempfile
import unittest
from pathlib import Path
from _support import paths_for, write_json
from vi_pipeline.prepare import prepare_scene


class PrepareTests(unittest.TestCase):
    def test_workspace_contract_and_order(self):
        with tempfile.TemporaryDirectory() as td:
            paths = paths_for(Path(td)); scene = paths.novels_root / "sample"
            write_json(scene / "ja.json", {"甲<user>": "甲<user>", "乙<br>": "乙<br>", "丙": "丙"})
            write_json(scene / "en.json", {"甲<user>": "A", "乙<br>": "B", "丙": "C"})
            result = prepare_scene(paths, "sample", chunk_size=2, context=1)
            work = paths.work_root / "sample"
            for required in ("scene-manifest.json", "source-snapshot.json", "state.json", "context", "chunks", "translated", "patches", "reports"):
                self.assertTrue((work / required).exists())
            chunk = json.loads((work / "chunks/chunk_001.source.json").read_text(encoding="utf-8"))
            self.assertEqual(["甲<user>", "乙<br>"], [e["key"] for e in chunk["entries"]])
            self.assertEqual(2, result["chunk_count"])

if __name__ == "__main__": unittest.main()
