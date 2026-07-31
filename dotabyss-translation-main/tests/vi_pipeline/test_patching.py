import tempfile
import unittest
from pathlib import Path
from _support import paths_for, write_json
from vi_pipeline.core import PipelineError
from vi_pipeline.hashing import file_sha256
from vi_pipeline.patching import apply_scene_patch


class PatchingTests(unittest.TestCase):
    def test_old_value_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            paths = paths_for(Path(td)); scene = paths.novels_root / "sample"
            source = write_json(scene / "ja.json", {"甲": "甲"})
            write_json(scene / "vi.json", {"甲": "Cũ"})
            patch = write_json(Path(td)/"patch.json", {"scene_id":"sample","source_hash":file_sha256(source),"changes":[{"key":"甲","old_value":"Sai","new_value":"Mới","reason":"test"}]})
            with self.assertRaisesRegex(PipelineError, "old value mismatch"):
                apply_scene_patch(paths, "sample", patch)

if __name__ == "__main__": unittest.main()
