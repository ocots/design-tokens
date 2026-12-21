"""Tests of the figures of a course (quarto/_figures.scss, quarto/_drawers.scss): the
interactive version centred, and the making-of of a figure, read from the HTML that the engine
of the courses writes (tests/fixtures/figure-making-of.html, the contract)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = (ROOT / "quarto/_figures.scss").read_text()
DRAWERS = (ROOT / "quarto/_drawers.scss").read_text()
EXAMPLE = (ROOT / "tests/fixtures/figure-making-of.html").read_text()


class TestInteractive(unittest.TestCase):
    def test_the_plot_is_centred(self):
        # regression (ocourses/demo-course.dev#63): Observable Plot's SVG is a block, which
        # text-align: center left on the left
        self.assertRegex(FIGURES, r"\.ocots-interactive \{\s*\.observablehq > svg, "
                                  r"\.observablehq > figure \{ margin-inline: auto; \}")

    def test_the_controls_are_centred(self):
        self.assertIn(".ocots-control { justify-content: center; }", FIGURES)


class TestMakingOf(unittest.TestCase):
    def test_the_classes_of_the_example_have_a_style(self):
        classes = set(re.findall(r'class="(ocots-making-of[\w-]*)"', EXAMPLE))
        self.assertEqual(classes, {"ocots-making-of", "ocots-making-of-body",
                                   "ocots-making-of-part", "ocots-making-of-title",
                                   "ocots-making-of-data", "ocots-making-of-rows"})
        for c in classes | {"ocots-making-of-none"}:
            self.assertIn(f".{c}", DRAWERS)

    def test_the_example_puts_it_after_the_caption_closed(self):
        self.assertRegex(EXAMPLE, r'^<div id="fig:\w+" class="ocots-figure">')
        self.assertLess(EXAMPLE.index('class="ocots-caption"'),
                        EXAMPLE.index('<details class="ocots-making-of"><summary>'))

    def test_a_pill_at_the_bottom_right_of_the_figure(self):
        # under the caption, on the right (the author's choice, ocourses/demo-course.dev#63):
        # nothing over the figure, no room kept above it
        rule = DRAWERS[DRAWERS.index(".ocots-making-of {"):]
        self.assertRegex(rule, r"^\.ocots-making-of \{[^{]*text-align: right;")
        self.assertRegex(rule, r"> summary \{[^}]*display: inline-block;")
        self.assertIn("border-radius: var(--ocots-radius-pill)", rule)
        self.assertNotIn("position: absolute", rule[:rule.index(".ocots-making-of-body")])
        self.assertNotIn(":has(> .ocots-making-of)", DRAWERS)

    def test_not_opened_by_expand_all(self):
        # fold.html opens every details.ocots-fold: the making-of is not one
        self.assertNotIn("ocots-fold", EXAMPLE)
        fold = (ROOT / "assets/fold.html").read_text()
        self.assertIn('details.ocots-fold', fold)
        self.assertNotIn("ocots-making-of", fold)


if __name__ == "__main__":
    unittest.main()
