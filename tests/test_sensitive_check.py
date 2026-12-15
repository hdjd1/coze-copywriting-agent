import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.sensitive_check import check, find_hits, load_words  # noqa: E402


class SensitiveCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.words = load_words(ROOT / "data" / "wordlist.example.txt")
        cls.words += ["全网最低价", "禁止词ABC"]

    def test_clean_text_passes(self):
        r = check("这是一只 500ml 的不锈钢保温杯，重量 320g。", self.words)
        self.assertTrue(r["passed"])
        self.assertEqual(r["hit_count"], 0)

    def test_absolute_word_blocked(self):
        r = check("这是全网最低价的一款杯子", self.words)
        self.assertFalse(r["passed"])
        self.assertTrue(any(h["word"] == "全网最低价" for h in r["hits"]))

    def test_multiple_hits_ordered_by_index(self):
        r = check("顶级设计，100% 好物", self.words)
        self.assertEqual([h["word"] for h in r["hits"]], ["顶级", "100%"])
        self.assertLessEqual(r["hits"][0]["index"], r["hits"][1]["index"])

    def test_latin_word_case_insensitive(self):
        hits = find_hits("这条文案包含禁止词abc", self.words)
        self.assertEqual([h["word"] for h in hits], ["禁止词ABC"])

    def test_wordlist_ignores_comments_and_blanks(self):
        self.assertNotIn("# 示例极限词 / 违禁词表（仅用于演示检测逻辑，非完整合规词库）", self.words)
        self.assertTrue(all(w.strip() for w in self.words))

    def test_sample_outputs_pass_their_own_check(self):
        text = (ROOT / "data" / "samples" / "expected_outputs.md").read_text(encoding="utf-8")
        r = check(text, self.words)
        self.assertTrue(r["passed"], r["hits"])


if __name__ == "__main__":
    unittest.main()
