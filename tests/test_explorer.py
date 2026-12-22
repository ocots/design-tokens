"""Tests of the block "Explorer" under a statement (assets/explorer.html, quarto/_explorer.scss),
on the HTML that the engine of the courses writes (tests/fixtures/explorer.html, the contract)."""

import json
import re
import shutil
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "assets/explorer.html").read_text()
STYLE = (ROOT / "quarto/_explorer.scss").read_text()
EXAMPLE = (ROOT / "tests/fixtures/explorer.html").read_text()
VOID = {"br", "img", "hr", "input"}


class Tree(HTMLParser):
    """The elements of a page: (tag, attributes, parent)."""

    def __init__(self, text):
        super().__init__()
        self.elements, self.stack = [], [None]
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs), self.stack[-1]))
        if tag not in VOID:
            self.stack.append(len(self.elements) - 1)

    def handle_endtag(self, tag):
        self.stack.pop()

    def with_class(self, name):
        return [(i, a, p) for i, (_, a, p) in enumerate(self.elements)
                if name in (a.get("class") or "").split()]


class TestContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = Tree(EXAMPLE)

    def test_the_structure_the_script_reads(self):
        (block,) = self.tree.with_class("ocots-explorer")
        (body,) = self.tree.with_class("ocots-explorer-body")
        self.assertEqual(body[2], block[0])
        items = self.tree.with_class("ocots-explorer-item")
        self.assertTrue(all(parent == body[0] for _, _, parent in items))
        where = {i for i, _, _ in items}
        for part in ("name", "text", "lean"):
            found = self.tree.with_class(f"ocots-explorer-{part}")
            self.assertTrue(found and all(parent in where for _, _, parent in found))
        self.assertEqual(sum("data-selected" in a for _, a, _ in items), 1)

    def test_a_badge_names_a_block_and_an_entry(self):
        (badge,) = self.tree.with_class("ocots-lean-badge")
        (block,) = self.tree.with_class("ocots-explorer")
        self.assertEqual(badge[1]["href"], "#" + block[1]["id"])
        items = {a["data-item"] for _, a, _ in self.tree.with_class("ocots-explorer-item")}
        self.assertIn(badge[1]["data-explorer-item"], items)

    def test_no_anchor_twice(self):
        ids = re.findall(r' id="([^"]+)"', EXAMPLE)
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_class_has_a_style(self):
        classes = set(re.findall(r"ocots-explorer[\w-]*", EXAMPLE + SCRIPT))
        # names of elements built by the script, and the ids made from them, are not classes
        for c in classes - {"ocots-explorer-thm-monotone", "ocots-explorer-"}:
            self.assertIn(f".{c}", STYLE, c)


class TestStyle(unittest.TestCase):
    def test_all_is_readable_without_the_script(self):
        # what hides something is under the class that the script adds, or the attribute it sets
        for selector in re.findall(r"([^{};]+)\{[^{}]*display: none", STYLE):
            self.assertRegex(selector, r"\[hidden\]|menu|select")

    def test_the_menu_becomes_a_dropdown_in_a_narrow_block(self):
        self.assertIn("container-type: inline-size", STYLE)
        wide = STYLE[STYLE.index("@container (min-width"):]
        self.assertRegex(wide, r"ocots-explorer-menu \{ display: block")
        self.assertRegex(wide, r"ocots-explorer-select \{ display: none")

    def test_it_is_loaded(self):
        self.assertIn('@import "explorer";', (ROOT / "quarto/ocots.scss").read_text())


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestScript(unittest.TestCase):
    """The two decisions of the script, run by node."""

    def run_js(self, expression):
        code = re.sub(r"</?script[^>]*>", "", SCRIPT) + f"\nconsole.log(JSON.stringify({expression}));"
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def test_the_groups_of_the_menu(self):
        self.assertEqual(self.run_js('ocotsExplorerGroups([undefined, "P", "P", "M", undefined])'),
                         [{"group": "", "items": [0]}, {"group": "P", "items": [1, 2]},
                          {"group": "M", "items": [3]}, {"group": "", "items": [4]}])

    def test_the_tab_chosen_stays_when_the_entry_has_it(self):
        self.assertEqual(self.run_js('ocotsExplorerPane(["text", "lean"], "lean")'), "lean")
        self.assertEqual(self.run_js('ocotsExplorerPane(["text"], "lean")'), "text")
        self.assertEqual(self.run_js('ocotsExplorerPane(["lean"], "text")'), "lean")


if __name__ == "__main__":
    unittest.main()
