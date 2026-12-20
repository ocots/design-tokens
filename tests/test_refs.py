"""Tests of the style of cross-references (quarto/_figures.scss): a reference with a preview
is underlined by a discreet dotted line in the colour of the link, and a reference to a
statement absent from the version keeps its own grey dotted line.

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import re
import sys
import unittest
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME))
from ocots_style import tokens  # noqa: E402
from ocots_style.tokens import load  # noqa: E402


def rule(css: str, selector: str) -> str:
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", css)
    return m.group(1) if m else ""


class TestRefUnderline(unittest.TestCase):
    css = (HOME / "quarto/_figures.scss").read_text()

    def test_a_reference_has_a_dotted_underline_in_the_colour_of_the_link(self):
        body = rule(self.css, "a.ocots-ref")
        self.assertIn("1px dotted var(--ocots-ref-underline)", body)

    def test_the_omitted_reference_stays_distinct(self):
        body = rule(self.css, ".ocots-ref-omitted")
        self.assertIn("var(--ocots-ref-omitted)", body)
        self.assertNotIn("ref-underline", body)
        tok = load()
        self.assertNotEqual(tok.components["ref-underline"], tok.components["ref-omitted"])

    def test_the_token_is_generated_in_each_format(self):
        tok = load()
        self.assertIn("--ocots-ref-underline:", tokens.scss(tok))
        self.assertIn("ocots-ref-underline", tokens.tex(tok))


if __name__ == "__main__":
    unittest.main()
