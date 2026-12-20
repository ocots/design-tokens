"""Tests of previous and next (assets/chrome.html): the full title of a page, read from the
titles that the engine of the courses writes in the page (tests/fixtures/page-titles.html,
the contract), replaces the text of the menu."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = (HERE.parent / "assets/chrome.html").read_text()
EXAMPLE = (HERE / "fixtures/page-titles.html").read_text()
ELEMENT = re.compile(r'<script type="application/json" id="([\w-]+)">(.*?)</script>', re.S)


def function(name: str) -> str:
    """The source of a top-level function of chrome.html, up to its closing brace."""
    start = SCRIPT.index(f"function {name}(")
    return SCRIPT[start:SCRIPT.index("\n}\n", start) + 2]


class TestContract(unittest.TestCase):
    def test_the_script_reads_the_element_of_the_example(self):
        ident, body = ELEMENT.search(EXAMPLE).groups()
        self.assertIn(f'document.getElementById("{ident}")', SCRIPT)
        titles = json.loads(body)
        self.assertTrue(titles)
        self.assertTrue(all(k.endswith(".html") and isinstance(v, str) for k, v in titles.items()))

    def test_the_titles_are_put_once_the_page_is_read(self):
        # regression: chrome.html comes before Quarto's previous and next in the page; the
        # titles were looked for before they existed, and never put
        self.assertIn('document.addEventListener("DOMContentLoaded", fullTitles)', SCRIPT)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestFullTitle(unittest.TestCase):
    """ocotsFullTitle, run by node on the titles of the example."""

    @classmethod
    def setUpClass(cls):
        cls.titles = ELEMENT.search(EXAMPLE).group(2)

    BASE = "https://example.org/cours/td-1.html"

    def full(self, href, base: str = BASE) -> object:
        code = (function("ocotsFullTitle") + "\nprocess.stdout.write(JSON.stringify("
                f"ocotsFullTitle({json.dumps(href)}, {self.titles}, {json.dumps(base)})));")
        out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
        return json.loads(out.stdout)

    def test_a_page_of_the_course(self):
        self.assertEqual(self.full("./tp-1.html"), "TP 1 · Suites réelles en Julia")
        self.assertEqual(self.full("td-1.html#exo:1"), "TD 1 · Suites réelles")

    def test_a_link_made_absolute_by_quarto(self):
        # regression: Quarto makes the links absolute once the page is read; they were
        # looked up as they are, and no title was found
        self.assertEqual(self.full("https://example.org/cours/tp-1.html"),
                         "TP 1 · Suites réelles en Julia")
        # the site of a translation, in a folder: its pages are beside it
        self.assertEqual(self.full("https://example.org/cours/en/tp-1.html",
                                   "https://example.org/cours/en/td-1.html"),
                         "TP 1 · Suites réelles en Julia")
        self.assertIsNone(self.full("https://example.org/autre/tp-1.html"))

    def test_a_page_without_a_title_keeps_the_text_of_the_menu(self):
        self.assertIsNone(self.full("./journal.html"))
        self.assertIsNone(self.full("./poly.pdf"))
        self.assertIsNone(self.full(None))
        self.assertIsNone(self.full("./constructor"))  # not a property of every object



class TestPhonePadding(unittest.TestCase):
    def test_the_cards_keep_their_top_padding_below_992px(self):
        # regression: Quarto's `#quarto-content > * { padding-top: 0 }` beats the class rule
        css = (HERE.parent / "quarto/ocots-site.scss").read_text()
        self.assertRegex(
            css,
            r"@media \(max-width: 991\.98px\) \{\s*#quarto-content > nav\.page-navigation \{ padding-top: 1\.5rem; \}",
        )


if __name__ == "__main__":
    unittest.main()
