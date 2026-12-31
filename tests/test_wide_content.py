"""Tests of what is wider than the text (quarto/ocots-site.scss): numbered formulas, tables, and
the inline formulas at the end of a line. For ocourses/controle-optimal.dev#5."""

import unittest
from pathlib import Path

SITE = (Path(__file__).resolve().parents[1] / "quarto/ocots-site.scss").read_text()


class TestWideContent(unittest.TestCase):
    def test_a_numbered_formula_scrolls_in_the_column(self):
        # MathJax writes a min-width in the style of a numbered formula: it won over the max-width,
        # and the whole page was 806px wide on a phone of 390px
        rule = SITE[SITE.index('mjx-container[display="true"] {'):]
        self.assertIn("min-width: 0 !important", rule[:rule.index("}")])

    def test_a_table_scrolls_in_the_column_on_a_small_screen(self):
        self.assertRegex(SITE, r"@media \(max-width: 1199\.98px\) \{\s*"
                               r"main table\.table \{ display: block; overflow-x: auto; \}")

    def test_the_text_does_not_touch_the_table_above_it(self):
        self.assertIn("main table.table { margin-bottom: 1.5rem; }", SITE)

    def test_an_inline_formula_is_not_cut_on_a_wide_screen(self):
        # MathJax 4 cuts it before a sign, even inside a parenthesis
        self.assertRegex(SITE, r"@media \(min-width: 1400px\) \{\s*"
                               r'mjx-container:not\(\[display="true"\]\) mjx-break \{ white-space: nowrap')

    def test_the_tables_of_notations_have_the_same_columns(self):
        # Pandoc gives widths to the columns of a table with long lines only
        self.assertIn(".ocots-notations col { width: auto !important; }", SITE)
        self.assertIn(".ocots-notations table.table { display: table; }", SITE)

    def test_a_separator_of_the_menu_is_not_drawn(self):
        # the groups have their own rule; the separator only stops "Next" and "Previous"
        self.assertIn(".sidebar-navigation li:has(> hr.sidebar-divider) { display: none; }", SITE)

    def test_a_group_inside_a_group_is_not_in_ink(self):
        # a part of the course, inside the group of the course (doc-engine)
        self.assertIn(".sidebar-navigation .sidebar-section .sidebar-item-section > "
                      ".sidebar-item-container .sidebar-link:not(.active) {\n"
                      "  color: var(--ocots-sidebar-text); font-weight: 700; }", SITE)


if __name__ == "__main__":
    unittest.main()
