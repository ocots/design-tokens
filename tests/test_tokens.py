"""Tests of the design tokens, the style linter and the style guide.

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ocots_style import lint, styleguide, tokens  # noqa: E402
from ocots_style.tokens import TokenError, load  # noqa: E402

GOOD = """
[palette.light]
canvas = "#ffffff"
ink = "#111111"
blue = "#0000ff"
blue-soft = "#0000ff/0.5"
[palette.dark]
canvas = "#000000"
ink = "#eeeeee"
blue = "#8888ff"
blue-soft = "#8888ff/0.5"
[effects.light]
shade = "none"
[effects.dark]
shade = "invert(1)"
[fonts]
base = "serif"
[sizes]
radius = "4px"
[roles]
bg = "canvas"
text = "ink"
brand = "blue"
brand-soft = "blue-soft"
[components]
page-bg = "bg"
page-text = "text"
link = "brand"
box-bg = "brand-soft"
"""


class TestTokens(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "tokens.toml"

    def tearDown(self):
        self.tmp.cleanup()

    def load(self, text, *overrides):
        self.path.write_text(text)
        paths = []
        for i, o in enumerate(overrides):
            paths.append(Path(self.tmp.name) / f"override-{i}.toml")
            paths[-1].write_text(o)
        return load(*paths, base=self.path)

    def test_three_layers_in_css_and_latex(self):
        tok = self.load(GOOD)
        css = tokens.scss(tok)
        self.assertIn("--ocots-p-blue: #0000ff;", css)        # palette: values
        self.assertIn("--ocots-c-brand: var(--ocots-p-blue);", css)  # roles: references
        self.assertIn("--ocots-link: var(--ocots-c-brand);", css)  # components: references
        self.assertIn("--ocots-p-blue-soft: rgba(0, 0, 255, 0.5);", css)
        self.assertIn("--ocots-shade: invert(1);", css)
        tex = tokens.tex(tok)
        # a tint is mixed with the background, for paper
        self.assertIn(r"\definecolor{ocots-p-blue-soft}{HTML}{8080FF}", tex)
        self.assertIn(r"\colorlet{ocots-box-bg}{ocots-c-brand-soft}", tex)

    def test_the_form_of_the_boxes(self):
        tok = self.load(GOOD)                      # default: the first allowed value
        self.assertEqual(tok.style["box-form"], "bracket")
        tok = self.load(GOOD, '[style]\nbox-form = "plain"\n')
        self.assertIn("$ocots-box-form: plain;", tokens.scss(tok))
        self.assertIn(r"\def\ocotstokenboxform{plain}", tokens.tex(tok))
        with self.assertRaisesRegex(TokenError, "box-form = 'round' is not one of"):
            self.load(GOOD, '[style]\nbox-form = "round"\n')
        with self.assertRaisesRegex(TokenError, "unknown choice 'boxes'"):
            self.load(GOOD, '[style]\nboxes = "plain"\n')

    def test_vitepress(self):
        css = tokens.vitepress(self.load(GOOD))
        light, dark = css.split(".dark {")
        self.assertIn("--vp-c-brand-1: #0000ff;", light)       # VitePress, from the roles
        self.assertIn("--vp-c-brand-1: #8888ff;", dark)
        self.assertIn("--ocots-link: var(--ocots-c-brand);", light)  # and every token
        self.assertIn("--ocots-p-blue: #8888ff;", dark)
        self.assertIn("--vp-font-family-base: serif;", light)

    def test_the_dark_theme_is_only_another_palette(self):
        tok = self.load(GOOD)
        self.assertEqual(tok.component_colour("page-bg", "dark"), "#000000")
        self.assertEqual(tok.component_colour("page-bg", "light"), "#ffffff")

    def test_a_component_names_a_role_never_a_colour(self):
        with self.assertRaisesRegex(TokenError, "never a palette colour"):
            self.load(GOOD.replace('link = "brand"', 'link = "blue"'))

    def test_a_role_names_a_palette_colour(self):
        with self.assertRaisesRegex(TokenError, "is not a palette colour"):
            self.load(GOOD.replace('brand = "blue"', 'brand = "#0000ff"'))

    def test_both_themes_define_the_same_colours(self):
        with self.assertRaisesRegex(TokenError, "ink is not defined for both themes"):
            self.load(GOOD.replace('ink = "#eeeeee"\n', ""))

    def test_unused_tokens_are_faults(self):
        with self.assertRaisesRegex(TokenError, "palette: red is used by no role"):
            self.load(GOOD.replace('blue = "#0000ff"\n', 'blue = "#0000ff"\nred = "#ff0000"\n')
                      .replace('blue = "#8888ff"\n', 'blue = "#8888ff"\nred = "#ff8888"\n'))

    def test_a_project_overrides_some_entries(self):
        tok = self.load(GOOD, '[palette.light]\nblue = "#123456"\n[roles]\nbrand = "ink"\n')
        self.assertEqual(tok.palette["light"]["blue"], "#123456")
        self.assertEqual(tok.palette["dark"]["blue"], "#8888ff")  # untouched
        self.assertEqual(tok.component_colour("link", "light"), "#111111")

    def test_an_override_is_checked_like_the_rest(self):
        with self.assertRaisesRegex(TokenError, "never a palette colour"):
            self.load(GOOD, '[components]\nlink = "blue"\n')

    def test_the_repository_tokens_are_valid(self):
        load()

    def test_a_section_number_has_the_ink_of_its_title(self):
        # as in the PDF: the number of a heading was blue and its title black
        tok = load()
        for theme in ("light", "dark"):
            self.assertEqual(tok.component_colour("heading-number", theme),
                             tok.component_colour("heading", theme))

    def test_institution_logos_stay_on_paper_in_both_themes(self):
        # the logos are drawn for white paper, in the dark theme too
        tok = load()
        for theme in ("light", "dark"):
            self.assertEqual(tok.component_colour("logo-bg", theme), "#ffffff")


class TestLint(unittest.TestCase):
    def test_the_repository_follows_the_tokens(self):
        self.assertEqual(lint.lint(load()), [])

    def test_a_project_file_is_checked(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.scss").write_text(".x { color: #ff0000; background: var(--ocots-nope); }\n")
            (Path(d) / "f.tex").write_text("\\addplot[blue!70!black] {x};\n")
            faults = lint.lint(load(), d, ["*.scss"], ["*.tex"])
        self.assertEqual(len(faults), 3, faults)
        self.assertTrue(any("a.scss:1: a literal colour" in f for f in faults))
        self.assertTrue(any("--ocots-nope is not a token" in f for f in faults))
        self.assertTrue(any("f.tex:1: a colour of its own" in f for f in faults))

    def test_patterns(self):
        self.assertTrue(lint.LITERAL.search("color: #1d4ed8;"))
        self.assertTrue(lint.LITERAL.search("background: rgba(0, 0, 0, .1)"))
        self.assertFalse(lint.LITERAL.search("\\newcommand{\\x}[1]{#1}"))
        self.assertTrue(lint.XCOLOR.search("\\addplot[red!70!black, thick]"))
        self.assertFalse(lint.XCOLOR.search("\\addplot[ocots-c-series-1, thick]"))


class TestCurves(unittest.TestCase):
    def test_the_line_types_differ(self):
        sizes = load().sizes
        self.assertEqual(len({sizes[f"series-dash-{k}"] for k in range(1, 5)}), 4)

    def test_the_styles_for_tikz(self):
        out = tokens.tex(load())
        for line in ("ocots series 1/.style={ocots-c-series-1, line width=1.25pt, solid, mark=none}",
                     "ocots series 2/.style={ocots-c-series-2, line width=1.25pt, "
                     "dash pattern=on 4.5pt off 2.5pt, mark=none}",
                     "ocots series name/.style={pos=1, anchor=west, text=ocots-c-series-ink}"):
            self.assertIn(line, out)
        # the colours alone may be read by a file without TikZ
        self.assertTrue(out.endswith("\\ifdefined\\tikzset\\ocotsseriesstyles\\fi\n"))


class TestStyleguide(unittest.TestCase):
    def test_every_token_in_both_themes(self):
        tok = load()
        page = styleguide.page(tok, assets="./x/assets")
        for n in tok.components:
            self.assertIn(f"var(--ocots-{n})", page)
        self.assertEqual(page.count("ocots-sample-dark"),
                         1 + len(tok.components) + len(tok.roles) + len(tok.palette["light"]))
        self.assertIn('from "./x/assets/ocots-interactive.js"', page)


if __name__ == "__main__":
    unittest.main()
