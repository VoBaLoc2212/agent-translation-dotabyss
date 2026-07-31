import unittest
from _support import FIXTURES
from vi_pipeline.validate import validate_objects
from vi_pipeline.json_io import read_ordered_object


class ValidateTests(unittest.TestCase):
    def codes(self, fixture):
        root = FIXTURES / fixture
        report = validate_objects(fixture, read_ordered_object(root/'ja.json'), read_ordered_object(root/'vi.json'))
        return {issue.code for issue in report.issues}

    def test_missing_and_extra_keys_block(self):
        self.assertIn("MISSING_KEY", self.codes("missing_key"))
        self.assertIn("EXTRA_KEY", self.codes("extra_key"))

    def test_user_and_br_changes_block(self):
        self.assertIn("TOKEN_MISMATCH", self.codes("placeholder_changed"))

    def test_untranslated_and_cjk_punctuation_detected(self):
        self.assertIn("UNTRANSLATED_VALUE", self.codes("untranslated_value"))
        self.assertIn("CJK_PUNCTUATION", self.codes("cjk_punctuation"))

if __name__ == "__main__": unittest.main()
