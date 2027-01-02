"""Tests of the elements of a course whose style came from the course itself
(ocourses/demo-course.dev#187): the results of the search, the title of a practical work, the
recurring elements of the slides, and an open proof."""

import re
import unittest
from pathlib import Path

QUARTO = Path(__file__).resolve().parents[1] / "quarto"


def read(name: str) -> str:
    """A sheet without its comments."""
    return re.sub(r"//.*", "", (QUARTO / name).read_text())


def rule(css: str, selector: str) -> str:
    """The declarations of the first rule whose selector is exactly this one."""
    m = re.search(r"(?:^|[{}])\s*" + re.escape(selector) + r"\s*\{([^{}]*)\}", css)
    if not m:
        raise AssertionError(f"no rule for {selector}")
    return m.group(1)


class TestSite(unittest.TestCase):
    def test_the_sheet_of_the_site_loads_them_last(self):
        # they must win over the rules of the same weight above them
        site = read("ocots-site.scss").strip()
        self.assertTrue(site.endswith('@import "search";\n@import "practical";'), site[-80:])

    def test_the_page_is_dimmed_without_catching_the_click_that_closes_the_search(self):
        veil = rule(read("_search.scss"), "body:has(#quarto-search-results .aa-Panel)::before")
        self.assertIn("pointer-events: none", veil)
        self.assertIn("backdrop-filter: brightness", veil)
        self.assertIn("background: transparent", veil)

    def test_the_filter_of_the_search_can_be_hidden(self):
        # its display: flex wins over the attribute hidden of the browser
        self.assertIn("display: none", rule(read("_search.scss"), ".ocots-search-filter[hidden]"))

    def test_only_a_page_that_writes_its_own_title_hides_the_one_of_quarto(self):
        css = read("_practical.scss")
        self.assertIn("display: none", rule(css, "#title-block-header:not(.default) h1.title"))
        self.assertEqual(css.count("h1.title "), 1)

    def test_the_language_of_the_page_is_in_colour_and_the_others_in_grey(self):
        css = read("_practical.scss")
        logo = "img.ocots-proglang-logo"
        self.assertIn("grayscale(1)", rule(css, f".ocots-tp-langs a.ocots-proglang {logo}"))
        self.assertIn("filter: none", rule(css, f".ocots-tp-langs a.ocots-proglang-current {logo}"))

    def test_the_selector_keeps_its_place_beside_a_long_title(self):
        css = read("_practical.scss")
        row = rule(css, ".ocots-title-row")
        self.assertNotIn("flex-wrap", row)
        self.assertIn("align-items: flex-start", row)
        self.assertIn("flex: none", rule(css, ".ocots-tp-langs"))

    def test_the_tables_of_the_notations_have_the_same_columns(self):
        self.assertIn("width", rule(read("ocots-site.scss"), ".ocots-notations td:first-child"))


class TestSlides(unittest.TestCase):
    def test_every_recurring_element_has_a_rule_over_those_of_reveal(self):
        css = read("ocots-slides.scss")
        for cls in ("ocots-opening", "ocots-invite-prompt", "ocots-flash", "ocots-answer",
                    "ocots-idea", "ocots-proof-poly", "ocots-special-case", "ocots-bonus",
                    "ocots-skills"):
            self.assertRegex(css, r"\.reveal (?:h2 )?\." + cls + r"\b[^{}]*\{", cls)


    def test_an_opening_is_in_the_middle_whatever_its_length(self):
        # it had a fixed margin above: a long one went down to the foot of the slide
        opening = rule(read("ocots-slides.scss"), ".reveal .ocots-opening")
        self.assertIn("justify-content: center", opening)
        self.assertIn("min-height: 680px", opening)
        self.assertNotIn("margin-top", opening)


class TestProof(unittest.TestCase):
    def test_an_open_proof_has_no_rule_on_its_left(self):
        css = read("_drawers.scss")
        proof = css[css.index(".ocots-proof {"):css.index("details.ocots-fold")]
        self.assertIn("&[open]", proof)
        self.assertNotIn("border-left", proof)


if __name__ == "__main__":
    unittest.main()
