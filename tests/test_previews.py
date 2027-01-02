"""Tests of the preview of a cross-reference (assets/ref-preview.html): what it leaves out."""

import re
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[1] / "assets/ref-preview.html").read_text()


def dropped(script: str) -> set[str]:
    return set(re.search(r'var drop = "([^"]+)"', script).group(1).split(", "))


class TestPreview(unittest.TestCase):
    def test_no_action_in_a_preview(self):
        # regression: the link to the slide showed in the preview of a statement
        self.assertTrue({".ocots-slide-link", ".ocots-lean-badge", ".ocots-box-actions",
                         "details"} <= dropped(SCRIPT))

    def test_a_figure_shows_its_static_image(self):
        self.assertIn('tabs.querySelector("img.ocots-figure-img")', SCRIPT)
        self.assertIn("tabs.replaceWith(img)", SCRIPT)

    def test_a_missing_target_in_both_languages(self):
        self.assertIn('"Introuvable."', SCRIPT)
        self.assertIn('"Not found."', SCRIPT)

    def test_a_reference_into_a_pdf_has_no_preview(self):
        # regression: its tooltip said "Introuvable.", the PDF being read as a page
        self.assertLess(SCRIPT.index(r"/\.pdf$/i.test(url)) return;"), SCRIPT.index("window.tippy(link"))


if __name__ == "__main__":
    unittest.main()
