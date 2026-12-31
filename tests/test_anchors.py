"""Tests of where a link to an anchor lands (quarto/ocots-site.scss, assets/chrome.html): just under
the bar at the top, whatever the target, and once only (Quarto shifts the page in two other ways)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from ocots_style import chrome

ROOT = Path(__file__).resolve().parents[1]
SCSS = (ROOT / "quarto/ocots-site.scss").read_text()
CHROME = chrome.text()

# a page: its events in the order of a browser, the scroll of a link, and Quarto's own shift
PAGE = """
var listeners = {}, y = 0;
var on = function (t, f) { (listeners[t] = listeners[t] || []).push(f); };
var fire = function (t) { (listeners[t] || []).slice().forEach(function (f) { f({}); }); };
var window = { addEventListener: on, get pageYOffset() { return y; },
  scrollTo: function (o, top) { y = typeof o === "object" ? o.top : top; } };
var document = { readyState: "loading", addEventListener: on };
// Quarto, in the head: at each change of anchor, 64px up
on("DOMContentLoaded", function () {
  on("hashchange", function () { window.scrollTo(0, y - 64); });
});
"""


class TestAnchors(unittest.TestCase):
    def test_a_target_lands_under_the_bar(self):
        self.assertRegex(SCSS, r"html \{ scroll-padding-top: calc\(var\(--ocots-navbar-height\) - 1px\); \}")
        self.assertRegex(SCSS, r"main section\.level3, main section\.level4 \{ scroll-margin-top: [\d.]+rem; \}")

    def test_the_space_quarto_adds_before_a_section_is_removed(self):
        # its rule, section:target::before, is written later in the page: ours must be stronger
        self.assertRegex(SCSS, r"html section:target::before \{ content: none; \}")

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_the_shift_of_quarto_is_undone(self):
        function = re.search(r"^function ocotsKeepAnchor\(.*?^\}", CHROME, re.S | re.M)
        self.assertIsNotNone(function, "chrome.html has no ocotsKeepAnchor")
        code = PAGE + function[0] + """
ocotsKeepAnchor(window, document);
document.readyState = "interactive"; fire("readystatechange"); fire("DOMContentLoaded");
y = 500; fire("hashchange");  // the browser has scrolled to the target
var first = y; y = 1200; fire("hashchange");
console.log(JSON.stringify([first, y]));"""
        out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), [500, 1200])

    def test_it_is_called(self):
        self.assertIn("ocotsKeepAnchor(window, document);", CHROME)


if __name__ == "__main__":
    unittest.main()
