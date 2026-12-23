"""Tests of what opens in a window over the page (assets/explorer.html, quarto/_window.scss): the
block "Explorer" of a statement and the making-of of a figure. The two
decisions of the script run in node; what needs a browser is checked by hand (the pull request)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "assets/explorer.html").read_text()
PREVIEW = (ROOT / "assets/ref-preview.html").read_text()
STYLE = (ROOT / "quarto/_window.scss").read_text()
EXPLORER = (ROOT / "tests/fixtures/explorer.html").read_text()
FIGURE = (ROOT / "tests/fixtures/figure-making-of.html").read_text()


class TestStyle(unittest.TestCase):
    def test_every_class_of_the_script_has_a_style(self):
        classes = set(re.findall(r"ocots-window[\w-]*", SCRIPT))
        self.assertIn("ocots-window-pill", classes)
        for c in classes:
            self.assertRegex(STYLE, rf"\.{c}\b(?!-)", c)

    def test_it_is_loaded(self):
        self.assertIn('@import "window";', (ROOT / "quarto/ocots.scss").read_text())

    def test_the_pill_is_beside_the_title_of_the_proof_which_keeps_its_width(self):
        self.assertIn('<div class="ocots-with-explorer">', EXPLORER)
        beside = STYLE[STYLE.index(".ocots-with-explorer {"):STYLE.index("dialog.ocots-window {")]
        self.assertIn("position: relative", beside)
        self.assertIn("position: absolute; top: 0; right: 0", beside)
        self.assertNotRegex(beside, r"flex|grid|float|width")

    def test_nothing_of_the_text_depends_on_the_script(self):
        # both blocks are details of the page; the script takes them, the style hides none
        self.assertIn('<details class="ocots-fold ocots-explorer"', EXPLORER)
        self.assertIn('<details class="ocots-making-of">', FIGURE)
        hidden = re.findall(r"([^{};]+)\{[^{}]*display: none", STYLE)
        self.assertEqual([h.strip() for h in hidden], [".ocots-window-line"])  # in print


class TestContract(unittest.TestCase):
    def test_the_proof_comes_before_the_block(self):
        place = EXPLORER[EXPLORER.index('<div class="ocots-with-explorer">'):]
        self.assertLess(place.index("ocots-proof-wrap"), place.index('"ocots-fold ocots-explorer"'))

    def test_the_first_entry_names_the_statement_which_gives_the_title(self):
        first = re.search(r'class="ocots-explorer-item" data-item="([^"]+)"', EXPLORER)[1]
        self.assertIn(f'<div id="{first}" class="ocots-box', EXPLORER)

    def test_the_preview_of_a_reference_is_shown_above_the_window(self):
        # a window opened by showModal covers whatever is appended to the body
        self.assertIn('link.closest("dialog") || document.body', PREVIEW)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestScript(unittest.TestCase):
    def run_js(self, expression):
        code = re.sub(r"</?script[^>]*>", "", SCRIPT) + f"\nconsole.log(JSON.stringify({expression}));"
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def test_a_badge_is_understood_in_a_file_and_on_a_site(self):
        for address in ("", "http://localhost:8733/chap.html", "https://x.invalid/en/chap.html?a=1"):
            self.assertEqual(self.run_js(f'ocotsExplorerBlock("{address}#explorer-thm-monotone")'),
                             "explorer-thm-monotone")
        self.assertEqual(self.run_js('ocotsExplorerBlock("chap.html")'), "")

    def test_the_title_of_a_making_of(self):
        self.assertEqual(self.run_js('ocotsMakingOfTitle("Coulisses", "Figure 1.1.", true)'),
                         "Coulisses\u00a0: figure 1.1")
        self.assertEqual(self.run_js('ocotsMakingOfTitle("Behind the scenes", " Figure 1.1. ", false)'),
                         "Behind the scenes: figure 1.1")
        self.assertEqual(self.run_js('ocotsMakingOfTitle("Coulisses", null, true)'), "Coulisses")


if __name__ == "__main__":
    unittest.main()
