"""Tests of the style of the bibliography (quarto/_bibliography.scss). The classes are those that
the engine writes; how it looks is checked by hand (the pull request)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE = (ROOT / "quarto/_bibliography.scss").read_text()


class TestBibliography(unittest.TestCase):
    def test_the_site_imports_it(self):
        self.assertIn('@import "bibliography";', (ROOT / "quarto/ocots-site.scss").read_text())

    def test_the_parts_of_an_entry_have_a_style(self):
        for part in ("title", "authors", "details"):
            self.assertRegex(STYLE, rf"\.ocots-bib-{part}(?![\w-])", part)

    def test_its_colours_are_tokens(self):
        for value in re.findall(r"(?:color|background|border-bottom):([^;{}]*)", STYLE):
            if value.strip() != "0":
                self.assertIn("var(--ocots-", value)


if __name__ == "__main__":
    unittest.main()
