"""Tests of the table of contents of the course (assets/chrome/25-contents.js, quarto/_window.scss),
on the HTML that the engine writes (tests/fixtures/contents.html, the contract). What needs a
browser is checked by hand (the pull request)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "assets/chrome/25-contents.js").read_text()
FUNCTIONS = (ROOT / "assets/chrome/10-functions.js").read_text()
STRINGS = (ROOT / "assets/chrome/00-strings.js").read_text()
STYLES = "".join((ROOT / "quarto" / f).read_text() for f in ("_window.scss", "ocots-site.scss"))
EXAMPLE = (ROOT / "tests/fixtures/contents.html").read_text()


class TestContract(unittest.TestCase):
    def test_the_script_finds_the_sections_and_the_chapters(self):
        self.assertIn('querySelectorAll("main > section")', SCRIPT)
        self.assertRegex(EXAMPLE, r"<main[^>]*>\s*<header.*</header>\s*<section")
        self.assertIn('closest("h2, h3")', SCRIPT)
        self.assertRegex(EXAMPLE, r'<h2[^>]*><a href="')

    def test_the_classes_have_a_style(self):
        for c in {*re.findall(r"ocots-window[\w-]*", SCRIPT), "ocots-contents-button", "ocots-contents"}:
            self.assertRegex(STYLES, rf"\.{c}(?![\w-])", c)

    def test_its_name_in_both_languages(self):
        self.assertEqual(len(re.findall(r'\bcontents: "Tabl', STRINGS)), 2)

    def test_the_button_is_a_link_that_the_keys_open_in_a_tab(self):
        self.assertIn('contentsButton = document.createElement("a")', SCRIPT)
        self.assertRegex(SCRIPT, r"e\.metaKey \|\| e\.ctrlKey")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestPages(unittest.TestCase):
    def run_js(self, expression):
        code = FUNCTIONS + f"\nconsole.log(JSON.stringify({expression}));"
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def test_the_file_of_a_page(self):
        self.assertEqual(self.run_js('ocotsPageName("https://a.org/c/sommaire.html?x=1#y")'),
                         "sommaire.html")

    def test_the_same_page(self):
        base = "https://a.org/c/chap-un.html"
        for other, same in ((base + "#sec:a", True), (base + "?activite=x", True),
                            ("https://a.org/c/chap-deux.html", False),
                            ("https://a.org/en/chap-un.html", False),
                            ("https://b.org/c/chap-un.html", False)):
            self.assertEqual(self.run_js(f'ocotsSamePage("{base}", "{other}")'), same, other)


if __name__ == "__main__":
    unittest.main()
