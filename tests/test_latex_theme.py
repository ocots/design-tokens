"""Tests of the LaTeX theme generated from the tokens.

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import re
import unittest
from pathlib import Path

THEME = (Path(__file__).resolve().parents[1] / "latex/ocots-theme-tokens.sty").read_text()


def color(key):
    return re.search(r"\\ocotssetcolor\{%s\}\{([^}]+)\}" % re.escape(key), THEME).group(1)


class TestSlidesTitleColours(unittest.TestCase):
    def test_title_page_is_in_the_accent_colour(self):
        self.assertEqual(color("titlebox-back"), "ocots-slide-title")
        self.assertEqual(color("titlebox-frame"), "ocots-slide-title")

    def test_slide_titles_stay_neutral(self):
        self.assertEqual(color("slidetitle"), "ocots-heading")

    def test_title_page_text_stays_on_the_page_background(self):
        self.assertEqual(color("titlebox-text"), "ocots-page-bg")


if __name__ == "__main__":
    unittest.main()
