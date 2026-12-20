"""Tests of the models of the site (tokens [models], quarto/_models.scss): Poly, Docs and
Sobre, the default of the project, the choice of the reader over it, and the slides, which
keep the form of [style].

Run from the repository: python3 -m unittest discover -s tests -t .
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME))
from ocots_style import tokens  # noqa: E402
from ocots_style.tokens import TokenError, load  # noqa: E402
from tests.test_tokens import GOOD  # noqa: E402

MODELS = """
[style]
model = "b"
[models.a]
font = "base"
box-form = "bracket"
heading-rule = "none"
line-height = "1.6"
[models.b]
font = "base"
box-form = "shaded"
heading-rule = "rule"
line-height = "1.7"
"""


class TestModelTokens(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def load(self, text, *overrides):
        base = Path(self.tmp.name) / "tokens.toml"
        base.write_text(text)
        paths = []
        for i, o in enumerate(overrides):
            paths.append(Path(self.tmp.name) / f"override-{i}.toml")
            paths[-1].write_text(o)
        return load(*paths, base=base)

    def test_the_repository_has_poly_docs_and_sobre(self):
        tok = load()
        self.assertEqual(list(tok.models), ["poly", "docs", "sobre"])
        self.assertEqual(tok.style["model"], "poly")          # D6: Poly by default
        self.assertEqual(tok.models["poly"]["font"], "serif")
        self.assertEqual({m["box-form"] for m in tok.models.values()},
                         {"bracket", "shaded", "plain"})

    def test_docs_keeps_the_text_of_the_site(self):
        # Docs keeps the text of v0.7.0 (Barlow, the line height of _site-vars.scss, a rule);
        # its boxes are tinted
        tok = load()
        self.assertEqual(tok.models["docs"]["font"], "base")
        self.assertEqual(tok.models["docs"]["heading-rule"], "rule")
        self.assertIn("$line-height-base: " + tok.models["docs"]["line-height"] + ";",
                      (HOME / "quarto/_site-vars.scss").read_text())

    def test_the_models_in_sass_not_in_latex(self):
        tok = self.load(GOOD + MODELS)
        css = tokens.scss(tok)
        self.assertIn("$ocots-model: b;", css)
        self.assertIn("a: (font: var(--ocots-font-base), box-form: bracket, heading-rule: none, "
                      "line-height: 1.6),", css)
        self.assertNotIn(r"\ocotstokenmodel", tokens.tex(tok))

    def test_without_a_model_the_first_one(self):
        tok = self.load(GOOD + MODELS.replace('model = "b"\n', ""))
        self.assertEqual(tok.style["model"], "a")

    def test_without_models_no_model(self):
        tok = self.load(GOOD)
        self.assertNotIn("model", tok.style)
        self.assertIn("$ocots-models: (\n);", tokens.scss(tok))
        with self.assertRaisesRegex(TokenError, "model = 'poly' is not one of .models. .there is none"):
            self.load(GOOD, '[style]\nmodel = "poly"\n')

    def test_a_project_chooses_its_model(self):
        tok = self.load(GOOD + MODELS, '[style]\nmodel = "a"\n')
        self.assertEqual(tok.style["model"], "a")
        with self.assertRaisesRegex(TokenError, r"model = 'c' is not one of \[models\] \(a, b\)"):
            self.load(GOOD + MODELS, '[style]\nmodel = "c"\n')

    def test_a_project_overrides_one_choice_of_a_model(self):
        tok = self.load(GOOD + MODELS, '[models.a]\nline-height = "1.5"\n')
        self.assertEqual(tok.models["a"]["line-height"], "1.5")
        self.assertEqual(tok.models["a"]["box-form"], "bracket")   # the rest is kept

    def test_the_choices_of_a_model_are_checked(self):
        for wrong, message in (
                (('font = "base"', 'font = "base-url"'), "font = 'base-url' is not a font"),
                (('font = "base"', 'font = "comic"'), "font = 'comic' is not a font"),
                (('box-form = "bracket"', 'box-form = "round"'), "box-form = 'round' is not one of"),
                (('heading-rule = "none"', 'heading-rule = "double"'), "heading-rule = 'double'"),
                (('line-height = "1.6"', 'line-height = "tall"'), "line-height = 'tall' is not a number"),
                (('line-height = "1.6"\n', 'line-height = "1.6"\ncolour = "red"\n'), "unknown choice 'colour'"),
                (('heading-rule = "none"\n', ""), "models.a: heading-rule is missing")):
            with self.subTest(wrong=wrong[1]):
                with self.assertRaisesRegex(TokenError, message):
                    self.load(GOOD + MODELS.replace(*wrong, 1))


class TestModelStyles(unittest.TestCase):
    def test_the_site_takes_the_form_of_its_model(self):
        boxes = (HOME / "quarto/_boxes.scss").read_text()
        self.assertIn("@if not $ocots-site", boxes)       # the form of [style]: slides only
        self.assertIn("$ocots-site: true;", (HOME / "quarto/_site-vars.scss").read_text())
        self.assertIn('@import "models";', (HOME / "quarto/ocots-site.scss").read_text())
        self.assertNotIn("models", (HOME / "quarto/ocots-slides.scss").read_text())

    def test_the_reader_wins_over_the_model(self):
        models = (HOME / "quarto/_models.scss").read_text()
        self.assertIn('html[data-ocots-model="#{$name}"]', models)
        self.assertIn("&:not([data-ocots-boxes])", models)

    @unittest.skipUnless(shutil.which("sass"), "dart-sass is not installed")
    def test_compiled(self):
        with tempfile.TemporaryDirectory() as tmp:
            tok = load()
            (Path(tmp) / "_tokens.scss").write_text(tokens.scss(tok))

            def compile(site):
                src = Path(tmp) / "main.scss"
                src.write_text('@import "tokens";\n' + ("$ocots-site: true;\n" if site else "")
                               + '@import "boxes";\n' + ('@import "models";\n' if site else ""))
                return subprocess.run(["sass", "--no-source-map", "-I", tmp, "-I",
                                       str(HOME / "quarto"), str(src)], check=True,
                                      capture_output=True, text=True).stdout

            site, slides = compile(True), compile(False)
            self.assertIn("html:not([data-ocots-model]) #quarto-document-content", site)
            self.assertIn("html[data-ocots-model=sobre]:not([data-ocots-boxes]) .ocots-box", site)
            self.assertIn("html[data-ocots-model=poly] main h2", site)      # no rule
            self.assertNotIn("html[data-ocots-model=docs] main h2", site)   # its rule kept
            self.assertNotIn("html:not([data-ocots-boxes]) .ocots-box", site)
            self.assertIn("html:not([data-ocots-boxes]) .ocots-box", slides)
            self.assertNotIn("data-ocots-model", slides)


if __name__ == "__main__":
    unittest.main()
