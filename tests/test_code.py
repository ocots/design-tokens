"""Tests of the code (quarto/_code.scss): inline code takes the tokens, in both themes."""

import re
import unittest
from pathlib import Path

SCSS = (Path(__file__).resolve().parents[1] / "quarto/_code.scss").read_text()


class TestInlineCode(unittest.TestCase):
    def test_quarto_s_selectors_take_the_tokens(self):
        # regression (ocourses/demo-course.dev#63): Quarto's p code:not(.sourceCode) is more
        # specific than :not(pre) > code; its light grey stayed in the dark theme
        rule = re.search(r"([^{}]*)\{([^}]*--ocots-code-inline-bg[^}]*)\}", SCSS)
        selectors = {line.strip() for part in rule.group(1).split(",")
                     for line in part.strip().splitlines()[-1:]}
        for s in (":not(pre) > code", "p code:not(.sourceCode)", "li code:not(.sourceCode)",
                  "td code:not(.sourceCode)"):
            self.assertIn(s, selectors)
        self.assertIn("background: var(--ocots-code-inline-bg)", rule.group(2))
        self.assertIn("color: var(--ocots-code-inline-text)", rule.group(2))


class TestProofs(unittest.TestCase):
    def test_the_title_does_not_move_when_the_proof_opens(self):
        # regression (ocourses/demo-course.dev#112): the indentation was on [open] only,
        # so "Proof." moved to the right at the first click
        drawers = (Path(__file__).resolve().parents[1] / "quarto/_drawers.scss").read_text()
        block = drawers[drawers.index(".ocots-proof {"):]
        base = block[:block.index("> summary")]
        self.assertIn("padding: .1rem 0 .1rem 1rem", base)
        opened = re.search(r"&\[open\] \{([^>]*)", block).group(1)
        self.assertNotIn("padding", opened)


if __name__ == "__main__":
    unittest.main()
