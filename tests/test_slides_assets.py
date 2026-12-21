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

    def test_the_title_slide_is_centred(self):
        title = self.style.split("// the title slide", 1)[1].split(".reveal .ocots-box", 1)[0]
        self.assertIn(".reveal #title-slide { text-align: center;", title)
        self.assertNotRegex(title, r"#title-slide[^{}]*\{[^{}]*text-align: left")
        for selector in (".title", ".subtitle", ".quarto-title-authors"):
            rule = re.search(re.escape(selector) + r"[^{}]*\{[^{}]*text-align: center", title)
            self.assertIsNotNone(rule, selector)
        self.assertRegex(title, r"margin:\s*0 auto 1\.1em")
        title_rule = re.search(r"\.reveal #title-slide \{([^}]*)", title)
        self.assertIsNotNone(title_rule)
        # reveal.js already centres this slide vertically (its class center): no padding here
        self.assertNotIn("padding-top", title_rule.group(1))

    def test_the_title_logos_are_a_centred_row_on_paper(self):
        self.assertIn(".reveal #title-slide .ocots-title-logos", self.style)
        row = re.search(r"\.reveal #title-slide \.ocots-title-logos \{([^}]*)", self.style)
        self.assertIsNotNone(row)
        for declaration in ("display: flex", "justify-content: center", "align-items: center"):
            self.assertIn(declaration, row.group(1))
        logo = re.search(r"\.reveal #title-slide \.ocots-title-logo \{([^}]*)", self.style)
        self.assertIsNotNone(logo)
        for declaration in ("object-fit: contain", "background: var(--ocots-logo-bg)"):
            self.assertIn(declaration, logo.group(1))


if __name__ == "__main__":
    unittest.main()
