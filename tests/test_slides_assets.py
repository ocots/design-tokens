"""Tests of the script of the slides (assets/slides-scheme.html) against their style
(quarto/ocots-slides.scss): what one sets, the other reads."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestSlides(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = (ROOT / "assets/slides-scheme.html").read_text()
        cls.style = (ROOT / "quarto/ocots-slides.scss").read_text()

    def test_the_ring_reads_the_progress_the_script_sets(self):
        set_ = set(re.findall(r'setProperty\("(--[\w-]+)"', self.script))
        read = set(re.findall(r"var\((--slide-[\w-]+)", self.style))
        self.assertEqual(set_, {"--slide-progress"})
        self.assertEqual(read, set_)

    def test_the_button_of_the_format_is_styled(self):
        cls = re.search(r'b\.className = "([\w-]+)"', self.script).group(1)
        self.assertIn("." + cls, self.style)

    def test_both_formats_keep_the_height(self):
        self.assertIn('"16:9": Math.round(height * 16 / 9)', self.script)
        self.assertIn('"4:3": Math.round(height * 4 / 3)', self.script)


if __name__ == "__main__":
    unittest.main()
