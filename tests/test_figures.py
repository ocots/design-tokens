"""Tests of the figures of a course (quarto/_figures.scss, quarto/_drawers.scss): the
interactive version centred, and the making-of of a figure, read from the HTML that the engine
of the courses writes (tests/fixtures/figure-making-of.html, the contract)."""

import json
import re
import shutil
import subprocess
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = (ROOT / "quarto/_figures.scss").read_text()
DRAWERS = (ROOT / "quarto/_drawers.scss").read_text()
EXAMPLE = (ROOT / "tests/fixtures/figure-making-of.html").read_text()


class TestSizeAndLightbox(unittest.TestCase):
    """For ocourses/controle-optimal.dev#5."""

    def test_a_static_figure_is_larger_than_in_the_pdf(self):
        self.assertIn("img.ocots-figure-img { zoom: var(--ocots-figure-zoom); }", FIGURES)

    def test_a_tall_figure_fits_on_a_slide(self):
        slides = (ROOT / "quarto/ocots-slides.scss").read_text()
        self.assertIn(".reveal .ocots-figure img.ocots-figure-img { max-height: 300px; }", slides)

    def test_the_height_that_a_slide_asks_for(self):
        # the contract with the engine: class="ocots-figure ocots-figure-sized"
        # style="--figure-height: 45"
        slides = (ROOT / "quarto/ocots-slides.scss").read_text()
        common = slides.index(".reveal .ocots-figure img.ocots-figure-img {")
        sized = slides.index(".reveal .ocots-figure-sized img.ocots-figure-img {")
        self.assertLess(common, sized)  # the same weight: the last one wins
        rule = slides[sized:slides.index("}", sized)]
        for declaration in ("zoom: 1", "calc(var(--figure-height) * 7.2px)",
                            "max-height: none", "max-width: 100%", "object-fit: contain"):
            self.assertIn(declaration, rule)

    def test_the_white_of_a_figure_is_the_background_of_the_page(self):
        # regression: in the dark theme, the white under a label made a rectangle lighter than
        # the page. Its filter gives black, that "screen" makes the background, whatever it is
        dark = tomllib.loads((ROOT / "tokens.toml").read_text())["effects"]["dark"]
        self.assertEqual(dark["figure-page-blend"], "screen")
        self.assertIn("invert(1) ", dark["figure-page-filter"])
        site = (ROOT / "quarto/ocots-site.scss").read_text()
        for rule in (FIGURES, site[site.index(".ocots-card-picture { max-width"):]):
            self.assertRegex(rule, r"filter: var\(--ocots-figure-page-filter\);\s*"
                                   r"mix-blend-mode: var\(--ocots-figure-page-blend\)")

    def test_a_slide_does_not_blend_its_figures(self):
        # there, the white would be black: the slide is a layer without a background
        slides = (ROOT / "quarto/ocots-slides.scss").read_text()
        self.assertIn(".reveal .ocots-figure img { filter: var(--ocots-figure-filter); "
                      "mix-blend-mode: normal; }", slides)

    def test_the_lightbox_keeps_the_colours_of_the_page(self):
        # it had the background of the page without the filter: in the dark theme, the black axes
        # and texts of the figure were on a dark background
        site = (ROOT / "quarto/ocots-site.scss").read_text()
        rule = re.search(r'\.gslide-image img\[src\$="\.svg"\] \{[^}]*\}', site).group()
        self.assertIn("background: var(--ocots-figure-bg)", rule)
        self.assertIn("filter: var(--ocots-figure-filter)", rule)


class TestInteractive(unittest.TestCase):
    def test_the_plot_is_centred(self):
        # regression (ocourses/demo-course.dev#63): Observable Plot's SVG is a block, which
        # text-align: center left on the left
        self.assertRegex(FIGURES, r"\.ocots-interactive \{\s*\.observablehq > svg, "
                                  r"\.observablehq > figure \{ margin-inline: auto; \}")

    def test_the_controls_are_centred(self):
        self.assertIn(".ocots-control { justify-content: center; }", FIGURES)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestCurves(unittest.TestCase):
    """The marks of several curves (curves, assets/ocots-interactive.js), with a fake Plot."""

    def curves(self, number, name='"f"'):
        code = (ROOT / "assets/ocots-interactive.js").read_text() + f"""
globalThis.document = {{ documentElement: {{}} }};
const values = {{ "--ocots-series-width": " 2.5" }};
globalThis.getComputedStyle = () => ({{ getPropertyValue: (n) => values[n] ?? " <" + n.slice(8) + ">" }});
const Plot = {{ line: (data, o) => ["line", data, o], text: (data, o) => ["text", data, o] }};
const list = Array.from({{ length: {number} }}, () => ({{ name: {name}, data: [[0, 1], [2, 3]] }}));
let out; try {{ out = curves(Plot, list, {{ x: "n", y: "u" }}); }} catch (e) {{ out = e.message; }}
console.log(JSON.stringify(out));"""
        done = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True,
                              text=True, check=True)
        return json.loads(done.stdout)

    def test_each_curve_has_its_colour_its_line_and_its_name_at_its_end(self):
        marks = self.curves(2)
        self.assertEqual([m[0] for m in marks], ["line", "text", "line", "text"])
        self.assertEqual(marks[2][2], {"x": "n", "y": "u", "stroke": "<c-series-2>", "strokeWidth": 2.5,
                                       "strokeDasharray": "<series-dash-2>"})
        kind, data, options = marks[3]
        self.assertEqual((data, options["text"], options["fill"]), ([[2, 3]], ["f"], "<c-series-ink>"))

    def test_a_curve_without_a_name(self):
        self.assertEqual([m[0] for m in self.curves(1, "null")], ["line"])

    def test_a_fifth_curve_is_refused(self):
        self.assertIn("at most 4", self.curves(5))


class TestMakingOf(unittest.TestCase):
    def test_the_classes_of_the_example_have_a_style(self):
        classes = set(re.findall(r'class="(ocots-making-of[\w-]*)"', EXAMPLE))
        self.assertEqual(classes, {"ocots-making-of", "ocots-making-of-body",
                                   "ocots-making-of-part", "ocots-making-of-title",
                                   "ocots-making-of-data", "ocots-making-of-rows"})
        for c in classes | {"ocots-making-of-none"}:
            self.assertIn(f".{c}", DRAWERS)

    def test_the_example_puts_it_after_the_caption_closed(self):
        self.assertRegex(EXAMPLE, r'^<div id="fig:\w+" class="ocots-figure">')
        self.assertLess(EXAMPLE.index('class="ocots-caption"'),
                        EXAMPLE.index('<details class="ocots-making-of"><summary>'))

    def test_a_pill_at_the_bottom_right_of_the_figure(self):
        # under the caption, on the right (the author's choice, ocourses/demo-course.dev#63):
        # nothing over the figure, no room kept above it
        rule = DRAWERS[DRAWERS.index(".ocots-making-of {"):]
        self.assertRegex(rule, r"^\.ocots-making-of \{[^{]*text-align: right;")
        self.assertRegex(rule, r"> summary \{[^}]*display: inline-block;")
        self.assertIn("border-radius: var(--ocots-radius-pill)", rule)
        self.assertNotIn("position: absolute", rule[:rule.index(".ocots-making-of-body")])
        self.assertNotIn(":has(> .ocots-making-of)", DRAWERS)

    def test_not_opened_by_expand_all(self):
        # fold.html opens every details.ocots-fold: the making-of is not one
        self.assertNotIn("ocots-fold", EXAMPLE)
        fold = (ROOT / "assets/fold.html").read_text()
        self.assertIn('details.ocots-fold', fold)
        self.assertNotIn("ocots-making-of", fold)


if __name__ == "__main__":
    unittest.main()
