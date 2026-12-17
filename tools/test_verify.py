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

    def reject(self, changed):
        self.assertNotEqual(changed, self.text)
        with patch.object(Path, "read_text", return_value=changed):
            with self.assertRaises(ValueError):
                verify.check_index(self.rows, self.files)

    def test_published_table(self):
        verify.check_index(self.rows, self.files)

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
