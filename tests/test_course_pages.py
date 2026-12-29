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
                    "ocots-card-links", "ocots-tp-links", "ocots-status", "ocots-version",
                    "ocots-illustration", "ocots-abstract", "ocots-card-objective",
                    "ocots-card-picture", "ocots-contribute"):
            self.assertRegex(SCSS, r"\." + cls + r"\b[^{]*\{", cls)

    def test_the_whole_card_is_a_link_and_its_other_links_stay_above(self):
        self.assertIn("position: relative", rule(".ocots-card"))
        self.assertIn("inset: 0", rule(".ocots-card-title::after"))
        self.assertIn("z-index: 1", rule(".ocots-card-objective a, .ocots-card-links a"))

    def test_the_cards_have_the_same_width(self):
        # a tutorial was set in from its chapter: two widths in the same column
        # (review of ocourses/demo-course.dev#165)
        self.assertNotRegex(SCSS, r"\.ocots-card-practice[^{]*\{[^}]*margin")

    def test_an_empty_list_of_results_is_not_drawn(self):
        # Quarto opens it as soon as the field is entered: its two borders made a line
        # (no-query is the class Quarto gives it then; "no results" for a word stays shown)
        self.assertIn("visibility: hidden", rule(".aa-Panel:has(.no-query)"))

    def test_the_picture_of_a_card_follows_the_theme(self):
        # it is a figure drawn for paper: as is, it is unreadable on a dark card
        self.assertIn("var(--ocots-figure-page-filter)", rule(".ocots-card-picture"))

    def test_the_illustration_leaves_a_phone_to_the_text(self):
        self.assertIn("display: none",
                      rule("@media (max-width: 767.98px) { .ocots-illustration"))

    def test_a_group_of_the_menu_is_always_open(self):
        group = ".sidebar-navigation .sidebar-item-section > .sidebar-item-container "
        self.assertIn("display: none", rule(
            group + ".sidebar-item-toggle:not(.sidebar-item-text),\n"
            + group + ".sidebar-item-toggle > .bi"))
        self.assertIn("display: block", rule(".sidebar-navigation .sidebar-section.collapse"))
        # its title does not fold it; the title of a part keeps its link (no data-bs-toggle)
        self.assertIn("pointer-events: none", rule(group + "[data-bs-toggle]"))

    def test_the_title_of_a_group_is_not_hidden_with_its_chevron(self):
        # regression: with Quarto 1.11 the title is a button that has the class of the chevron
        self.assertNotRegex(SCSS, r"\.sidebar-item-toggle\s*\{[^}]*display: none")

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



class TestAnimatedCard(unittest.TestCase):
    """The animated picture of a card of the home page, written by the engine of the courses:
    .ocots-card-animation holds the still image, in a paragraph, then the cell."""

    def test_the_animation_takes_the_place_of_the_image(self):
        site = (Path(__file__).resolve().parents[1] / "quarto/ocots-site.scss").read_text()
        self.assertIn("&:has(.ocots-animation) > p { display: none; }", site)
        self.assertEqual(site.count(".ocots-card > .ocots-card-animation {"), 2)  # phone, screen

    def test_its_button_is_above_the_link_of_the_card(self):
        site = (Path(__file__).resolve().parents[1] / "quarto/ocots-site.scss").read_text()
        self.assertIn(".ocots-card .ocots-animation-button { z-index: 2; }", site)


if __name__ == "__main__":
    unittest.main()
