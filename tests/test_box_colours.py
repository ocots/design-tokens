"""Tests of the colours of the boxes that the reader may choose (tokens [box-colours],
quarto/_box-colours.scss, the window Appearance).

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import tempfile
import unittest
from pathlib import Path

from ocots_style import chrome, tokens
from ocots_style.tokens import TokenError, load

HOME = Path(__file__).resolve().parents[1]

CHOICE = """
[box-colours.warm]
label = "Warm"
proposition = "ochre"
"""


class TestBoxColourTokens(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            override = Path(tmp) / "override.toml"
            override.write_text(text)
            return load(override)

    def test_without_the_tables_no_choice(self):
        tok = load()
        self.assertEqual(tok.box_colours, {})
        self.assertIn("$ocots-box-colours: (\n);", tokens.scss(tok))

    def test_a_choice_takes_the_tint_with_the_colour(self):
        tok = self.load(CHOICE)
        self.assertEqual(tok.box_colours["warm"]["roles"],
                         {"proposition": "ochre", "proposition-soft": "ochre-soft"})
        css = tokens.scss(tok)
        self.assertIn('warm: (label: "Warm", hint: "", roles: (proposition: ochre, '
                      "proposition-soft: ochre-soft)),", css)
        self.assertIn("$ocots-box-colours-default: (proposition: pine, "
                      "proposition-soft: pine-soft);", css)

    def test_the_default_may_have_a_name(self):
        self.assertIn('$ocots-box-colours-default-label: "";', tokens.scss(self.load(CHOICE)))
        css = tokens.scss(self.load(CHOICE + '[box-colours.default]\nlabel = "Lagoon"\n'))
        self.assertIn('$ocots-box-colours-default-label: "Lagoon";', css)
        self.assertNotIn("  default: (label", css)          # not a choice of its own

    def test_the_default_colours_and_latex_do_not_change(self):
        self.assertEqual(tokens.tex(self.load(CHOICE)), tokens.tex(load()))

    def test_a_wrong_choice_is_refused(self):
        for wrong, message in (
                (('label = "Warm"\n', ""), "box-colours.warm: label is missing"),
                (('"Warm"', '\'a "b"\''), "holds a quote"),
                (("proposition =", "lemon ="), "'lemon' is not a role"),
                (('"ochre"', '"lemon"'), "'lemon' is not a palette colour"),
                (('"ochre"', '"white"'), "has no tint white-soft"),
                (("[box-colours.warm]", "[box-colours.default]"), "the default colours are those of .roles.")):
            with self.subTest(wrong=wrong[1]):
                with self.assertRaisesRegex(TokenError, message):
                    self.load(CHOICE.replace(*wrong))


class TestBoxColourSetting(unittest.TestCase):
    def test_the_setting_is_in_the_window(self):
        script = chrome.text()
        self.assertIn("group(T.colours", script)
        self.assertEqual(script.count("colours: "), 2)     # French and English

    def test_it_is_forgotten_by_reset_and_applied_before_the_first_paint(self):
        entry = '["ocotsBoxColours", "ocots-box-colours"]'
        self.assertIn(entry, (HOME / "assets/chrome/20-common.js").read_text())
        self.assertIn('["ocots-box-colours", "ocotsBoxColours"]',
                      (HOME / "assets/color-scheme.html").read_text())

    def test_the_site_imports_the_rules(self):
        self.assertIn('@import "box-colours";', (HOME / "quarto/ocots-site.scss").read_text())


if __name__ == "__main__":
    unittest.main()
