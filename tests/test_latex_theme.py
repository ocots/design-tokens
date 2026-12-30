"""Tests of the LaTeX theme generated from the tokens.

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import re
import shutil
import subprocess
import tempfile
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


@unittest.skipUnless(shutil.which("pdflatex"), "pdflatex is not installed")
class TestStatementBoxes(unittest.TestCase):
    """The block of the theme that says when a box goes to the next page, on boxes of tcolorbox:
    a box of five lines after a rule that leaves `room` lines on the page."""

    BLOCK = re.search(r"\\newcommand\{\\ocots@tokenwhole\}.*?\\ocots@tokenwhole\{definition\}\n",
                      THEME, re.S).group(0)

    def pages(self, room, lines=5):
        """The pages of the first and of the last line of the box."""
        body = r"\\ ".join(["x"] * (lines - 2))
        text = (r"\documentclass{article}\usepackage[breakable,skins]{tcolorbox}\raggedbottom"
                r"\pagestyle{empty}\makeatletter"
                r"\tcbset{ocots@box@definition/.style={blanker}}" "\n" + self.BLOCK +
                r"\newenvironment{definition}{\begin{tcolorbox}[ocots@box@definition, breakable]}"
                r"{\end{tcolorbox}}\makeatother\begin{document}"
                r"\noindent\rule{1pt}{\dimexpr\textheight-%d\baselineskip\relax}\par" % room +
                r"\begin{definition}\noindent x\label{first}\\ %s\\ x\label{last}\end{definition}"
                r"\end{document}" % body)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "b.tex").write_text(text)
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "b.tex"], cwd=tmp,
                               capture_output=True, text=True, check=False)
            self.assertEqual(r.returncode, 0, r.stdout)
            aux = (Path(tmp) / "b.aux").read_text()
        return tuple(int(re.search(r"\\newlabel\{%s\}\{\{[^}]*\}\{(\d+)\}" % name, aux).group(1))
                     for name in ("first", "last"))

    def test_a_box_that_fits_stays(self):
        self.assertEqual(self.pages(9), (1, 1))

    def test_a_box_that_lacks_a_line_stays(self):
        self.assertEqual(self.pages(5), (1, 1))

    def test_a_box_that_lacks_more_moves_whole(self):
        self.assertEqual(self.pages(2), (2, 2))

    def test_a_box_longer_than_a_page_is_split(self):
        first, last = self.pages(20, lines=60)
        self.assertLess(first, last)


if __name__ == "__main__":
    unittest.main()
