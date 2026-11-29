import unittest
from pathlib import Path

import coder

HERE = Path(__file__).parent


class TestCoder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = coder.load_codebook(HERE / "codebook.json")
        cls.rows = {r["id"]: r for r in coder.code_file(HERE / "sample_articles.csv", cls.book)}

    def test_geography(self):
        self.assertEqual(self.rows["1"]["geography"], "Ontario")
        self.assertEqual(self.rows["2"]["geography"], "Atlantic Canada")
        self.assertEqual(self.rows["3"]["geography"], "Western Canada")
        self.assertEqual(self.rows["4"]["geography"], "Canada (national)")
        self.assertEqual(self.rows["5"]["geography"], "Unclear")

    def test_ownership(self):
        self.assertEqual(self.rows["1"]["ownership"], "Public broadcaster")
        self.assertEqual(self.rows["2"]["ownership"], "Independent")
        self.assertEqual(self.rows["5"]["ownership"], "Unknown")

    def test_government(self):
        self.assertEqual(self.rows["1"]["government_involvement"], "Central")
        self.assertEqual(self.rows["3"]["government_involvement"], "None")
        self.assertEqual(self.rows["4"]["government_involvement"], "Central")

    def test_whole_word_match(self):
        # "billion" should not count as "bill"
        self.assertEqual(coder.count_hits("a billion dollars", ["bill"]), 0)


if __name__ == "__main__":
    unittest.main()
