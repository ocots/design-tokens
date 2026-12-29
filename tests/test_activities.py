"""Tests of the activities of a course (quarto/_activities.scss, assets/activities.html,
assets/ocots-activity.js), on the HTML that the engine of the courses writes
(tests/fixtures/activities.html, the contract)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE = (ROOT / "quarto/_activities.scss").read_text()
WINDOW = (ROOT / "assets/activities.html").read_text()
PAGE = (ROOT / "assets/ocots-activity.js").read_text()
EXAMPLE = (ROOT / "tests/fixtures/activities.html").read_text()


class TestContract(unittest.TestCase):
    def test_the_classes_of_the_engine_have_a_style(self):
        found = {c for names in re.findall(r'class="([^"]+)"', EXAMPLE) for c in names.split()
                 if re.match(r"activite|ocots-activ|dans-le", c)}
        self.assertGreater(len(found), 8)
        for c in found - {"activite-vignette"}:  # its style is the one of the image of the card
            self.assertRegex(STYLE, rf"\.{c}(?![\w-])", c)

    def test_the_classes_of_the_script_have_a_style(self):
        for c in set(re.findall(r'"(ocots-activity-[\w-]+)"', WINDOW)):
            self.assertRegex(STYLE, rf"\.{c}(?![\w-])", c)

    def test_the_script_finds_the_cards_and_their_titles(self):
        for selector in re.search(r'CARDS = "([^"]+)"', WINDOW)[1].split(", "):
            tag, name = selector.split(".")
            self.assertRegex(EXAMPLE, rf'<{tag} [^>]*class="{name}[ "]|<{tag} class="{name}[ "]')
        self.assertIn('querySelector(".activite-titre")', WINDOW)

    def test_the_page_asks_what_the_window_understands(self):
        asked = re.search(r'postMessage\(\{ (\w+): "(\w+)" \}', PAGE)
        self.assertIn(f'e.data.{asked[1]} === "{asked[2]}"', WINDOW)

    def test_the_page_reads_the_choice_of_the_site(self):
        key = re.search(r'getItem\("([\w-]+)"\)', PAGE)[1]
        self.assertIn(key, (ROOT / "assets/color-scheme.html").read_text())

    def test_three_cards_on_a_line_on_a_laptop(self):
        rem, least = 17, float(re.search(r"minmax\(min\(100%, max\((\d+)rem, "
                                         r"\(100% - 2rem\) / 3 - 1px\)\), 1fr\)", STYLE)[1])

        def columns(width):  # what auto-fill gives, with a gap of 1rem (17px)
            card = min(width, max(least * rem, (width - 2 * rem) / 3 - 1))
            return int((width + rem) // (card + rem))
        # the width of the text: a phone, a tablet, a 13-inch laptop (1280 and 1440), a large screen
        self.assertEqual([columns(w) for w in (328, 500, 625, 760, 1100)], [1, 2, 3, 3, 3])

    def test_it_is_loaded(self):
        self.assertIn('@import "activities";', (ROOT / "quarto/ocots.scss").read_text())


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestScripts(unittest.TestCase):
    def run_js(self, code, expression):
        code += f"\nconsole.log(JSON.stringify({expression}));"
        return json.loads(subprocess.run(["node", "--input-type=module", "-e", code],
                                         capture_output=True, text=True, check=True).stdout)

    def test_the_name_and_the_address(self):
        code = re.sub(r"</?script[^>]*>", "", WINDOW)
        self.assertEqual(self.run_js(code, 'ocotsActivityName("activites/game.html?x=1")'), "game")
        base = "https://site.org/chapter.html?q=a#part"
        opened = "https://site.org/chapter.html?q=a&activite=game#part"
        self.assertEqual(self.run_js(code, f'ocotsActivityAddress("{base}", "game")'), opened)
        self.assertEqual(self.run_js(code, f'ocotsActivityAddress("{opened}", null)'), base)

    def test_the_theme(self):
        cases = '[["dark", false], ["light", true], [null, true], [null, false]]'
        self.assertEqual(self.run_js(PAGE, f"{cases}.map((c) => isDark(...c))"),
                         [True, False, True, False])


if __name__ == "__main__":
    unittest.main()
