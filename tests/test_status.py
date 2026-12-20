"""Tests of the status line of a work (quarto/_status.scss, tokens status-*)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCSS = (ROOT / "quarto/_status.scss").read_text()
TOKENS = (ROOT / "tokens.toml").read_text()


class TestStatus(unittest.TestCase):
    def test_the_component_is_imported(self):
        self.assertIn('@import "status";', (ROOT / "quarto/ocots.scss").read_text())

    def test_colours_are_tokens(self):
        for name in ("text", "bg", "border"):
            self.assertIn(f"status-{name} =", TOKENS)
            self.assertIn(f"var(--ocots-status-{name})", SCSS)
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,6}\b", SCSS))

    def test_the_home_status_with_a_version_pill_is_left_alone(self):
        # the status of the home page of a course (.ocots-version) has its own style
        self.assertIn(":not(:has(.ocots-version))", SCSS)

    def test_the_colours_reach_latex(self):
        from ocots_style.tokens import load, tex
        text = tex(load())
        for name in ("text", "bg", "border"):
            self.assertIn(f"\\colorlet{{ocots-status-{name}}}", text)

    def test_the_style_guide_shows_it(self):
        from ocots_style import styleguide
        self.assertIn('class="ocots-status"', styleguide.SAMPLE)


if __name__ == "__main__":
    unittest.main()
