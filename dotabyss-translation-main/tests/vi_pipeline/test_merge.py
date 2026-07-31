import json
import tempfile
import unittest
from pathlib import Path
from _support import paths_for, write_json
from vi_pipeline.hashing import file_sha256
from vi_pipeline.merge import merge_scene
from vi_pipeline.prepare import prepare_scene


class MergeTests(unittest.TestCase):
    def test_dry_run_staging_and_apply_backup_preserve_source(self):
        with tempfile.TemporaryDirectory() as td:
            paths = paths_for(Path(td)); scene = paths.novels_root / "sample"
            source = write_json(scene / "ja.json", {"甲<br>": "甲<br>", "乙": "乙"})
            original = source.read_bytes(); write_json(scene / "vi.json", {"甲<br>": "Cũ<br>", "乙": "Cũ"})
            prepare_scene(paths, "sample", chunk_size=2)
            partial = {"scene_id":"sample","chunk_id":"chunk_001","source_hash":file_sha256(source),"entries":[
                {"index":0,"key":"甲<br>","translation":"Một<br>","confidence":"high","notes":""},
                {"index":1,"key":"乙","translation":"Hai","confidence":"high","notes":""}]}
            write_json(paths.work_root / "sample/translated/chunk_001.vi.json", partial)
            dry = merge_scene(paths, "sample")
            self.assertTrue(Path(dry["staging"]).exists())
            self.assertEqual("Cũ", json.loads((scene / "vi.json").read_text(encoding="utf-8"))["乙"])
            applied = merge_scene(paths, "sample", apply=True)
            self.assertTrue(Path(applied["backup"]).exists())
            self.assertEqual(original, source.read_bytes())

if __name__ == "__main__": unittest.main()
