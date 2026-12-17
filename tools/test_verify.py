"""In-memory checks for the paper index.

Authors
ChatGPT and mrfrost001@protonmail.com
"""

from pathlib import Path
import unittest
from unittest.mock import patch

import verify


class IndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (verify.ROOT / "README.md").read_text(encoding="utf-8")
        cls.files = verify.manifest(verify.ROOT / "SHA256SUMS")
        cls.rows = verify.records("papers.csv")
        cls.second = verify.records("papers.csv", verify.SECOND)
        cls.third = verify.records("papers.csv", verify.THIRD)

    def reject(self, changed):
        self.assertNotEqual(changed, self.text)
        with patch.object(Path, "read_text", return_value=changed):
            with self.assertRaises(ValueError):
                verify.check_index(self.rows, self.files, self.second, self.third)

    def test_published_table(self):
        verify.check_index(self.rows, self.files, self.second, self.third)

    def test_swapped_volume_three_titles(self):
        a, b = [row["title"] for row in self.third]
        self.reject(self.text.replace(a, "SWAP").replace(b, a).replace("SWAP", b))

    def test_missing_volume_three_entry(self):
        line = next(r for r in self.text.splitlines() if r.startswith("| 23 |"))
        self.reject(self.text.replace(line + "\n", ""))

    def test_wrong_volume_three_range(self):
        self.reject(self.text.replace("| 6–11 |", "| 7–11 |"))

    def test_joined_volume_three_rows(self):
        self.reject(self.text.replace("|\n| 24 |", "| | 24 |"))

    def test_wrong_volume_three_credit(self):
        altered = [dict(row) for row in self.third]
        altered[1]["authors"] = ""
        with self.assertRaises(ValueError):
            verify.check_index(self.rows, self.files, self.second, altered)

    def test_swapped_volume_two_titles(self):
        a, b = [row["title"] for row in self.second[:2]]
        self.reject(self.text.replace(a, "SWAP").replace(b, a).replace("SWAP", b))

    def test_missing_volume_two_entry(self):
        line = next(r for r in self.text.splitlines() if r.startswith("| 17 |"))
        self.reject(self.text.replace(line + "\n", ""))

    def test_volume_two_page_gap(self):
        self.reject(self.text.replace("| 2–8 |", "| 3–8 |"))

    def test_swapped_volume_two_sources(self):
        a, b = [row["tex"] for row in self.second[:2]]
        self.reject(self.text.replace(a, "SWAP").replace(b, a).replace("SWAP", b))

    def test_wrong_volume_two_registration(self):
        altered = [dict(row) for row in self.second]
        altered[0]["sha256_tex"] = "0"*64
        with self.assertRaises(ValueError):
            verify.check_index(self.rows, self.files, altered, self.third)

    def test_one_line_table(self):
        self.reject(self.text.replace("|\n| 14 |", "| | 14 |"))

    def test_missing_column(self):
        self.reject(self.text.replace("| :--- | :--- | ---: | :--- |", "| :--- | :--- | ---: |"))

    def test_missing_paper(self):
        line = next(r for r in self.text.splitlines() if r.startswith("| 04 |"))
        self.reject(self.text.replace(line + "\n", ""))

    def test_wrong_range(self):
        self.reject(self.text.replace("8–12 |", "8–13 |"))

    def test_broken_heading(self):
        self.reject(self.text.replace("(#verification)", "(#unknown)"))

    def swap(self, key):
        first, second = [self.rows[i][key] for i in (1, 2)]
        self.reject(self.text.replace(first, "SWAP").replace(second, first).replace("SWAP", second))

    def test_swapped_pdf_files(self):
        self.swap("pdf")

    def test_swapped_tex_files(self):
        self.swap("tex")


if __name__ == "__main__":
    unittest.main()
