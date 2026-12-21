"""Tests of the style of the pages of a course (quarto/ocots-site.scss): the classes that the
engine of the courses writes have a rule, and the rules that must win over Quarto do."""

import re
import unittest
from pathlib import Path

SCSS = (Path(__file__).resolve().parents[1] / "quarto/ocots-site.scss").read_text()


def rule(selector: str) -> str:
    """The declarations of the first rule whose selector is exactly this one."""
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", SCSS)
    if not m:
        raise AssertionError(f"no rule for {selector}")
    return m.group(1)


class TestCoursePages(unittest.TestCase):
    def test_every_class_of_the_engine_has_a_rule(self):
        for cls in ("ocots-kicker", "ocots-page-title", "ocots-actions", "ocots-button",
                    "ocots-also", "ocots-cards", "ocots-card", "ocots-card-title",
                    "ocots-card-links", "ocots-tp-links", "ocots-status", "ocots-version"):
            self.assertRegex(SCSS, r"\." + cls + r"\b[^{]*\{", cls)

    def test_a_group_of_the_menu_is_always_open(self):
        self.assertIn("display: none", rule(
            ".sidebar-navigation .sidebar-item-section > .sidebar-item-container .sidebar-item-toggle"))
        self.assertIn("display: block", rule(".sidebar-navigation .sidebar-section.collapse"))
        # its title does not fold it; the title of a part keeps its link (no data-bs-toggle)
        self.assertIn("pointer-events: none", rule(
            ".sidebar-navigation .sidebar-item-section > .sidebar-item-container a[data-bs-toggle]"))

    def test_the_trail_is_hidden_over_bootstrap(self):
        # regression: Quarto gives the trail d-lg-block, display: block !important
        self.assertIn("display: none !important", rule("#title-block-header .quarto-page-breadcrumbs"))

    def test_the_buttons_take_the_colours_of_the_tokens(self):
        self.assertIn("var(--ocots-link)", rule(".btn-primary.ocots-button"))
        self.assertIn("var(--ocots-button-border)", rule(".btn-outline-primary.ocots-button"))

    def test_the_brand_leaves_the_bar_only_on_a_wide_screen_with_the_menu(self):
        hide = ('html.ocots-brand-in-menu:not([data-ocots-sidebar="hidden"]) '
                "#quarto-header .navbar-brand-container")
        self.assertIn("display: none", rule(hide))
        wide = SCSS[SCSS.rindex("@media", 0, SCSS.index(hide)):SCSS.index(hide)]
        self.assertIn("min-width: 992px", wide)
        # on a phone the bar keeps the brand, and the menu shows it too when opened
        # (ocourses/demo-course.dev#114: it was hidden there)
        self.assertIn("display: flex",
                      rule("@media (max-width: 991.98px) { #quarto-sidebar > .ocots-brand"))

    def test_the_monogram_takes_the_colours_of_the_tokens(self):
        mono = rule(".ocots-monogram")
        self.assertIn("var(--ocots-link)", mono)
        self.assertIn("var(--ocots-page-bg)", mono)
    def test_the_version_is_a_pill(self):
        pill = rule(".ocots-version")
        self.assertIn("var(--ocots-radius-pill)", pill)
        self.assertIn("var(--ocots-button-border)", pill)


if __name__ == "__main__":
    unittest.main()
