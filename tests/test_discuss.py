"""Tests of the button "Suggest or report" and of its window (assets/explorer.html,
quarto/_discuss.scss), on what the engine of the courses writes in a page
(tests/fixtures/discuss.html, the contract). The address of the issue is computed in node; what
needs a browser is checked by hand (the pull request)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "assets/explorer.html").read_text()
STYLE = (ROOT / "quarto/_discuss.scss").read_text()
EXAMPLE = (ROOT / "tests/fixtures/discuss.html").read_text()
DATA = json.loads(re.search(r'<script type="application/json" id="ocots-discuss">(.*?)</script>',
                            EXAMPLE, re.DOTALL)[1])


class TestStyle(unittest.TestCase):
    def test_every_class_of_the_script_has_a_style(self):
        classes = set(re.findall(r'"[^"]*?(ocots-discuss-[\w-]+)', SCRIPT))
        classes -= {"ocots-discuss-kind"}  # the name of the field, not a class
        self.assertIn("ocots-discuss-go", classes)
        for c in classes:
            self.assertRegex(STYLE, rf"\.{c}\b(?!-)", c)

    def test_it_is_loaded(self):
        self.assertIn('@import "discuss";', (ROOT / "quarto/ocots.scss").read_text())

    def test_one_button_is_shown_at_every_width(self):
        wide = STYLE[STYLE.index("@media (min-width: 992px)"):STYLE.index(".ocots-discuss-form")]
        self.assertIn(".ocots-discuss-beside { display: block; }", wide)
        self.assertIn(".ocots-discuss-below { display: none; }", wide)
        self.assertIn(".ocots-discuss-beside { display: none; }", STYLE[:STYLE.index("@media")])


class TestContract(unittest.TestCase):
    def test_the_script_reads_the_fields_of_the_example(self):
        self.assertIn('getElementById("ocots-discuss")', SCRIPT)
        for field in DATA:
            self.assertRegex(SCRIPT, rf"\bdata\.{field}\b")
        self.assertEqual(set(DATA["forms"]), {"error", "question"})


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestAddress(unittest.TestCase):
    def run_js(self, expression):
        code = re.sub(r"</?script[^>]*>", "", SCRIPT) + f"\nconsole.log(JSON.stringify({expression}));"
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def line(self, key):
        return self.run_js(f"ocotsDiscussLine({json.dumps(key)}, {json.dumps(DATA['items'][key])}, "
                           f"{json.dumps(DATA['page'])})")

    def address(self, lines, longest="OCOTS_DISCUSS_LONGEST"):
        return self.run_js(f"ocotsDiscussAddress({json.dumps(DATA['forms']['error'])}, "
                           f"{json.dumps(DATA['version'])}, {json.dumps(lines)}, {longest})")

    def test_a_line_names_the_statement_and_links_it(self):
        self.assertEqual(
            self.line("thm:monotone"),
            "- Théorème 1.3.2 (Convergence monotone) · "
            "[page](https://owner.github.io/course/chap.html#thm:monotone) · "
            "[Lean](https://github.com/owner/course/blob/HEAD/lean/Suites/Monotone.lean#L12-L18) · "
            "`thm:monotone`")
        self.assertEqual(self.line("def:bornee"),
                         "- Définition 1.1.1 · [page](https://owner.github.io/course/chap.html#def:bornee)"
                         " · `def:bornee`")

    def test_the_fields_of_the_form_are_filled(self):
        lines = [self.line(key) for key in DATA["items"]]
        a = self.address(lines)
        self.assertEqual(a["left"], 0)
        self.assertEqual(parse_qs(urlsplit(a["href"]).query),
                         {"template": ["1-erreur.yml"], "version": [DATA["version"]],
                          "place": ["\n".join(lines)]})

    def test_a_long_list_is_shortened_and_says_so(self):
        lines = [self.line("thm:monotone")] * 100
        a = self.address(lines)
        self.assertLess(len(a["href"]), 6000)
        self.assertGreater(a["left"], 0)
        place = parse_qs(urlsplit(a["href"]).query)["place"][0].split("\n")
        self.assertEqual(len(place), 100 - a["left"] + 1)
        self.assertEqual(place[-1], f"- … (+ {a['left']})")

    def test_the_name_of_a_page_leaves_the_site_out(self):
        for title, name in [("TD 1. Suites réelles – Cours", "TD 1. Suites réelles"),
                            ("A – B – Course", "A – B"), ("Course", "Course")]:
            self.assertEqual(self.run_js(f"ocotsDiscussPage({json.dumps(title)})"), name)

    def test_the_search_of_a_key(self):
        href = self.run_js(f"ocotsDiscussSearch({json.dumps(DATA['search'])}, 'thm:monotone')")
        self.assertEqual(parse_qs(urlsplit(href).query), {"q": ['is:issue "thm:monotone"']})


if __name__ == "__main__":
    unittest.main()
