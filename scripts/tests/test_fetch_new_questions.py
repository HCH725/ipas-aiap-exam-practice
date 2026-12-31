"""Regression tests for scripts/fetch_new_questions.py matching logic.

Run from repo root:  python3 -m unittest discover -s scripts/tests
"""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "fetch_new_questions.py"
spec = importlib.util.spec_from_file_location("fetch_new_questions", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

BASE = "114年第四梯次初級AI應用規劃師第一科人工智慧基礎概論"
NAME_114 = f"{BASE}(當次試題公告114.11.20).pdf"
URL_114 = (
    "https://www.ipas.org.tw/api/proxy/uploads/certification_resource/"
    f"bf93f438f7be48d295c1b40a34d79f3d/{BASE}(當次試題公告114_20251226000442.pdf"
)


class NormalizeNameTest(unittest.TestCase):
    def test_114_display_name_matches_timestamped_url(self):
        self.assertEqual(mod.normalize_name(NAME_114), mod.normalize_name(URL_114))

    def test_timestamp_suffix_removed_for_115_style_names(self):
        with_ts = "115年第一次初級AI應用規劃師_第一科_人工智慧基礎概論_公告試題_20260410164304.pdf"
        without_ts = "115年第一次初級AI應用規劃師_第一科_人工智慧基礎概論_公告試題.pdf"
        self.assertEqual(mod.normalize_name(with_ts), mod.normalize_name(without_ts))


class CollectApiEntriesTest(unittest.TestCase):
    def test_file_object_name_is_not_treated_as_url(self):
        payload = {"pasts": [{"year": 114, "files": [{"name": NAME_114, "url": URL_114}]}]}
        entries = mod.collect_api_entries(payload)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["url"], URL_114)
        self.assertEqual(entries[0]["category"], "pasts")

    def test_plain_url_strings_still_collected(self):
        entries = mod.collect_api_entries({"guides": ["https://example.com/a.pdf"]})
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["category"], "guides")

    def test_bare_filename_string_is_not_turned_into_url(self):
        self.assertEqual(mod.collect_api_entries({"pasts": ["foo.pdf"]}), [])


if __name__ == "__main__":
    unittest.main()
