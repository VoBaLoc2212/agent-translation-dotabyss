from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from vi_pipeline import (  # noqa: E402
    PipelineError,
    apply_guarded_patch,
    audit_scene,
    file_sha256,
    load_json_object,
    merge_partials,
    prepare_chunks,
    validate_pair,
)
from vi_pipeline.core import inventory  # noqa: E402


class PipelineV2MandatoryCases(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path: Path, data, *, raw=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if raw else json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return path

    def test_01_load_rejects_duplicate_keys(self):
        p = self.write(self.root / "dup.json", '{"a":"x","a":"y"}', raw=True)
        with self.assertRaisesRegex(PipelineError, "duplicate"):
            load_json_object(p)

    def test_02_validate_accepts_exact_valid_pair(self):
        ja = {"挨拶 {0}": "こんにちは {0}<br>"}
        vi = {"挨拶 {0}": "Xin chào {0}<br>"}
        report = validate_pair(ja, vi)
        self.assertTrue(report.ok, report.to_dict())

    def test_03_validate_reports_missing_key(self):
        report = validate_pair({"a": "甲", "b": "乙"}, {"a": "A"})
        self.assertIn("missing_key", [i.code for i in report.issues])

    def test_04_validate_reports_extra_key(self):
        report = validate_pair({"a": "甲"}, {"a": "A", "b": "B"})
        self.assertIn("extra_key", [i.code for i in report.issues])

    def test_05_validate_reports_key_order(self):
        report = validate_pair({"a": "甲", "b": "乙"}, {"b": "B", "a": "A"})
        self.assertIn("key_order", [i.code for i in report.issues])

    def test_06_validate_reports_placeholder_mismatch(self):
        report = validate_pair({"a": "HP {0} %[NAME]"}, {"a": "HP {1}"})
        self.assertIn("placeholder_mismatch", [i.code for i in report.issues])

    def test_07_validate_reports_tag_mismatch(self):
        report = validate_pair({"a": "<b><i>赤</i></b>"}, {"a": "<i><b>Đỏ</b></i>"})
        self.assertIn("tag_mismatch", [i.code for i in report.issues])

    def test_08_validate_reports_untranslated_japanese(self):
        report = validate_pair({"a": "こんにちは"}, {"a": "こんにちは"})
        self.assertIn("untranslated", [i.code for i in report.issues])

    def test_09_validate_reports_residual_japanese(self):
        report = validate_pair({"a": "原文"}, {"a": "Xin chào カナ"})
        self.assertIn("residual_japanese", [i.code for i in report.issues])

    def test_10_validate_reports_cjk_punctuation(self):
        report = validate_pair({"a": "原文"}, {"a": "Xin chào。"})
        self.assertIn("cjk_punctuation", [i.code for i in report.issues])

    def test_11_prepare_chunks_preserves_order_and_context(self):
        source = self.write(self.root / "ja.json", {f"k{i}": f"v{i}" for i in range(5)})
        out = self.root / "chunks"
        manifest = prepare_chunks(source, out, chunk_size=2, context=1)
        self.assertEqual(3, len(manifest["chunks"]))
        chunk = json.loads((out / "chunk_002.json").read_text(encoding="utf-8"))
        self.assertEqual(["k2", "k3"], list(chunk["entries"]))
        self.assertEqual(["k1"], list(chunk["context_before"]))
        self.assertEqual(["k4"], list(chunk["context_after"]))

    def test_12_prepare_refuses_stale_output_without_force(self):
        source = self.write(self.root / "ja.json", {"a": "甲"})
        out = self.root / "chunks"
        prepare_chunks(source, out)
        with self.assertRaisesRegex(PipelineError, "not empty"):
            prepare_chunks(source, out)

    def test_13_merge_dry_run_does_not_write_output(self):
        source = self.write(self.root / "ja.json", {"a": "甲", "b": "乙"})
        partial = self.write(self.root / "p.json", {"a": "A", "b": "B"})
        output = self.root / "vi.json"
        result = merge_partials(source, [partial], output, apply=False)
        self.assertTrue(result["valid"])
        self.assertFalse(output.exists())

    def test_14_merge_apply_creates_backup_and_atomic_output(self):
        source = self.write(self.root / "ja.json", {"a": "甲"})
        partial = self.write(self.root / "p.json", {"a": "Mới"})
        output = self.write(self.root / "vi.json", {"a": "Cũ"})
        result = merge_partials(source, [partial], output, apply=True)
        self.assertEqual({"a": "Mới"}, json.loads(output.read_text(encoding="utf-8")))
        self.assertTrue(Path(result["backup"]).exists())
        self.assertFalse(any(output.parent.glob(".vi.json.*.tmp")))

    def test_15_merge_rejects_conflicting_partials(self):
        source = self.write(self.root / "ja.json", {"a": "甲"})
        p1 = self.write(self.root / "p1.json", {"a": "Một"})
        p2 = self.write(self.root / "p2.json", {"a": "Hai"})
        with self.assertRaisesRegex(PipelineError, "conflict"):
            merge_partials(source, [p1, p2], self.root / "vi.json")

    def test_16_guarded_patch_checks_source_and_old_value_hashes(self):
        source = self.write(self.root / "ja.json", {"a": "甲"})
        target = self.write(self.root / "vi.json", {"a": "Cũ"})
        patch = self.write(self.root / "patch.json", {
            "source_sha256": file_sha256(source),
            "changes": {"a": {"old": "Cũ", "new": "Mới"}},
        })
        apply_guarded_patch(source, target, patch, apply=True)
        self.assertEqual("Mới", json.loads(target.read_text(encoding="utf-8"))["a"])
        with self.assertRaisesRegex(PipelineError, "old value"):
            apply_guarded_patch(source, target, patch, apply=False)

    def test_17_audit_inventory_and_cli_json(self):
        novels = self.root / "novels"
        self.write(novels / "pending" / "ja.json", {"a": "甲"})
        self.write(novels / "qa" / "ja.json", {"a": "甲"})
        self.write(novels / "qa" / "vi.json", {"a": "Một"})
        self.write(novels / "fix" / "ja.json", {"a": "甲"})
        self.write(novels / "fix" / "vi.json", {"bad": "Một"})
        inv = inventory(novels)
        self.assertEqual({"PENDING": 1, "NEEDS_QA": 1, "NEEDS_FIX": 1}, inv["counts"])
        report = audit_scene(novels / "qa")
        self.assertEqual("NEEDS_QA", report["status"])
        proc = subprocess.run(
            [sys.executable, "-m", "vi_pipeline", "inventory", str(novels), "--json"],
            cwd=ROOT / "tools", text=True, capture_output=True, check=False,
        )
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertEqual(3, json.loads(proc.stdout)["total"])


if __name__ == "__main__":
    unittest.main()
