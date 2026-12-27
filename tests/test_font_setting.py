"""Tests of the font of the text chosen by the reader in the window Appearance: the one of the
model (nothing stored), Computer Modern, Barlow or Atkinson Hyperlegible.

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from ocots_style import chrome, tokens

HOME = Path(__file__).resolve().parents[1]
FONTS = ("serif", "base", "legible")


class TestFontSetting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = chrome.text()
        cls.early = (HOME / "assets/color-scheme.html").read_text()

    def test_the_setting_is_in_the_window(self):
        self.assertIn('group(T.font, "ocotsFont", "ocots-font"', self.script)
        for value in ("",) + FONTS:
            self.assertRegex(self.script, rf'\["{value}", T\.font\w+, T\.font\w+Hint\]')

    def test_it_is_forgotten_by_reset_and_applied_before_the_first_paint(self):
        self.assertIn('["ocotsFont", "ocots-font"]', self.script)
        self.assertIn('["ocots-font", "ocotsFont"]', self.early)

    def test_atkinson_is_a_font_of_the_tokens_with_its_source(self):
        fonts = tokens.load().fonts
        self.assertIn("Atkinson Hyperlegible", fonts["legible"])
        self.assertIn("Atkinson+Hyperlegible", fonts["legible-url"])

    @unittest.skipUnless(shutil.which("sass"), "dart-sass is not installed")
    def test_the_choice_wins_over_the_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "_tokens.scss").write_text(tokens.scss(tokens.load()))
            src = Path(tmp) / "main.scss"
            src.write_text('@import "tokens";\n$ocots-site: true;\n@import "boxes";\n@import "models";\n')
            css = subprocess.run(["sass", "--no-source-map", "-I", tmp, "-I", str(HOME / "quarto"),
                                  str(src)], check=True, capture_output=True, text=True).stdout
        self.assertIn("Atkinson+Hyperlegible", css)  # the font is loaded
        for name in FONTS:
            rule = f"html[data-ocots-font={name}] #quarto-document-content {{\n" \
                   f"  font-family: var(--ocots-font-{name});"
            self.assertIn(rule, css)
            # same specificity as the models: the order decides
            self.assertGreater(css.index(rule), css.rindex("html[data-ocots-model="))


if __name__ == "__main__":
    unittest.main()
