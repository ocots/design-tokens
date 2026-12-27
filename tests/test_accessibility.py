"""Tests of what a reader with low vision, a keyboard or a screen reader needs from the style: the
contrast of the text, links that answer to the mouse and the keyboard, a switch that says its state."""

import json
import re
import shutil
import subprocess
import tomllib
import unittest
from pathlib import Path

from ocots_style import chrome

ROOT = Path(__file__).resolve().parents[1]
TOKENS = tomllib.loads((ROOT / "tokens.toml").read_text())
SITE = (ROOT / "quarto/ocots-site.scss").read_text()
SWITCH = (ROOT / "assets/color-switch.html").read_text()
CHROME = chrome.text()


def rgb(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def over(tint, background):
    """The colour "#rrggbb/a" drawn on a background."""
    colour, a = tint.split("/")
    return "#" + "".join(f"{round(float(a) * t + (1 - float(a)) * b):02x}"
                         for t, b in zip(rgb(colour), rgb(background), strict=True))


def contrast(one, other):
    """The contrast ratio of WCAG 2."""
    def luminance(colour):
        parts = [c / 255 for c in rgb(colour)]
        parts = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts]
        return sum(k * c for k, c in zip((.2126, .7152, .0722), parts, strict=True))
    a, b = sorted((luminance(one), luminance(other)), reverse=True)
    return (a + .05) / (b + .05)


class TestContrast(unittest.TestCase):
    def test_the_measure(self):
        self.assertAlmostEqual(contrast("#000000", "#ffffff"), 21)
        self.assertLess(contrast("#6a6a71", "#1b1b1f"), 3.3)  # the grey before: refused

    def test_the_text_and_the_links_are_readable(self):
        for theme in ("light", "dark"):
            palette = TOKENS["palette"][theme]
            backgrounds = [palette["canvas"], palette["canvas-alt"], palette["canvas-soft"],
                           over(palette["gray-soft"], palette["canvas"])]
            for ink in ("ink-1", "ink-2", "ink-3", "blue-1"):
                for b in backgrounds:
                    self.assertGreaterEqual(contrast(palette[ink], b), 4.5, f"{theme}: {ink} on {b}")

    def test_a_link_stands_out_from_the_light_text(self):
        # WCAG 1.4.1: a link told by its colour needs 3 with the text around it; in the dark
        # theme this is not reached, and the reader has the setting of the links
        palette = TOKENS["palette"]["light"]
        self.assertGreaterEqual(contrast(palette["blue-1"], palette["ink-1"]), 3)

    def test_the_curves_stand_out_on_the_page(self):
        # 3 is the minimum of WCAG 2 for a drawing; the text beside a curve is in ink
        for theme in ("light", "dark"):
            palette = TOKENS["palette"][theme]
            for k in range(1, 5):
                colour = palette[TOKENS["roles"][f"series-{k}"]]
                self.assertGreaterEqual(contrast(colour, palette["canvas"]), 3, f"{theme}: series-{k}")

    def test_the_colours_of_the_quiz_are_readable_as_text(self):
        for theme in ("light", "dark"):
            palette = TOKENS["palette"][theme]
            for role in ("right", "wrong"):
                self.assertGreaterEqual(contrast(palette[TOKENS["roles"][role]], palette["canvas"]), 4.5,
                                        f"{theme}: {role}")


class TestLinksAndTables(unittest.TestCase):
    def test_the_links_are_underlined_when_the_reader_or_the_system_asks(self):
        rule = SITE[SITE.index("@mixin ocots-underlined-links {"):]
        self.assertIn("text-decoration: underline", rule[:rule.index("\n}\n")])
        self.assertNotIn("ocots-ref", rule[:rule.index("\n}\n")])  # they keep their dotted rule
        for when in ('html[data-ocots-links="underlined"]', "@media (prefers-contrast: more)"):
            self.assertIn(when + " { @include ocots-underlined-links; }", SITE)

    def test_a_link_in_the_text_has_a_rule_only_under_the_mouse_or_the_focus(self):
        # at rest, the dotted rule says that a link opens a preview (a.ocots-ref)
        rules = re.findall(r"^main :is\(p, li[^{]*\{[^}]*\}", SITE, re.MULTILINE)
        self.assertEqual(len(rules), 1)
        self.assertIn(":is(:hover, :focus-visible) {", rules[0])
        self.assertIn("border-bottom: 1px solid", rules[0])

    def test_the_wide_table_scrolls(self):
        self.assertRegex(SITE, r"\.ocots-formalisation \{[^}]*overflow-x: auto")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestSwitch(unittest.TestCase):
    """The script on a fake page: one toggle, the class of the body, Quarto's function."""

    def run_js(self, lang, actions):
        page = """
var dark = false, observers = [], on = {}, a = { attributes: {},
  setAttribute: function (k, v) { this.attributes[k] = v; },
  addEventListener: function (t, f) { on[t] = f; } };
var MutationObserver = function (f) { this.observe = function () { observers.push(f); }; };
var localStorage = { getItem: function () { return null; }, setItem: function () {} };
var document = { documentElement: { lang: LANG },
  body: { classList: { contains: function () { return dark; } } },
  querySelectorAll: function (s) { return s === ".quarto-color-scheme-toggle" ? [a] : []; } };
var window = { addEventListener: function () {},
  matchMedia: function () { return { addEventListener: function () {} }; },
  quartoToggleColorScheme: function () { dark = !dark; observers.forEach(function (f) { f(); }); } };
""".replace("LANG", json.dumps(lang))
        code = page + re.sub(r"</?script[^>]*>", "", SWITCH) + f"""
var seen = [a.attributes["aria-checked"]];
{actions}
console.log(JSON.stringify({{ seen: seen, attributes: a.attributes }}));"""
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def test_it_says_its_name_and_its_state(self):
        look = 'seen.push(a.attributes["aria-checked"]);'
        out = self.run_js("fr", f"a.onclick(); {look} window.quartoToggleColorScheme(); {look}")
        self.assertEqual(out["seen"], ["false", "true", "false"])
        self.assertEqual((out["attributes"]["role"], out["attributes"]["aria-label"]),
                         ("switch", "Mode sombre"))
        self.assertEqual(self.run_js("en", "")["attributes"]["aria-label"], "Dark mode")

    def test_the_space_bar_turns_it(self):
        out = self.run_js("fr", """var stopped = 0;
on.keydown({ key: " ", preventDefault: function () { stopped++; } }); seen.push(a.attributes["aria-checked"], stopped);
on.keydown({ key: "Tab", preventDefault: function () { stopped++; } }); seen.push(a.attributes["aria-checked"], stopped);""")
        self.assertEqual(out["seen"], ["false", "true", 1, "true", 1])


# a fake page: what the functions of chrome.html call
FAKE = """
var el = function (tag) {
  var e = { tag: tag, attributes: {}, children: [], dataset: {}, on: {}, innerHTML: "",
    classList: { toggle: function () {} },
    setAttribute: function (k, v) { this.attributes[k] = v; },
    getAttribute: function (k) { return this.attributes[k] || null; },
    removeAttribute: function (k) { delete this[k]; delete this.attributes[k]; },
    addEventListener: function (t, f) { (this.on[t] = this.on[t] || []).push(f); },
    fire: function (t, event) { (this.on[t] || []).forEach(function (f) { f(event); }); },
    appendChild: function (c) { this.children.push(c); },
    querySelectorAll: function () { return this.children; } };
  return e; };
var document = { createElement: el }, root = el("html"), window = {};
"""


def node(code):
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestSettings(unittest.TestCase):
    """A setting of a window (Appearance, Reading) and the line that explains it (chrome.html), on a fake page."""

    @classmethod
    def setUpClass(cls):
        drawings = CHROME[CHROME.index("  // the drawings: a page of"):CHROME.index("  // --- a window of settings")]
        start = CHROME.index("    var settings = document.createElement")
        cls.code = FAKE + """
var lang = "en", set = function (attr, key, value) { root.dataset[attr] = value; };
""" + drawings + CHROME[start:CHROME.index("    var finish = function (reset)")].replace(
            'line.innerHTML = "<b></b><span></span>";', "line.children = [el('b'), el('span')];") + """
group("Width", "ocotsLayout", "ocots-layout",
      [["", "Normal", "A line."], ["wide", "Wide", "A wider text."]], "The lines.");
var title = settings.children[0].children[0], row = settings.children[0].children[1];
var said = function () { return line.children.map(function (c) { return c.textContent; }); };
var pressed = function () { return row.children.map(function (b) { return b.attributes["aria-pressed"]; }); };
"""

    def run_js(self, code):
        return node(self.code + code)

    def test_a_setting_says_its_name_and_the_choice_made(self):
        got = self.run_js("""var before = pressed(); row.children[1].fire("click");
console.log(JSON.stringify([row.attributes, before, pressed()]));""")
        self.assertEqual(got, [{"role": "group", "aria-label": "Width"},
                               ["true", "false"], ["false", "true"]])

    def test_the_line_follows_the_mouse_and_the_focus_then_returns_to_the_choice(self):
        for enter, leave in (("mouseenter", "mouseleave"), ("focus", "blur")):
            got = self.run_js(f"""row.children[1].fire("{enter}"); var over = said();
row.children[1].fire("{leave}"); console.log(JSON.stringify([over, said()]));""")
            self.assertEqual(got, [["Width: Wide", "A wider text."], ["Width: Normal", "A line."]])

    def test_the_line_follows_a_choice(self):
        got = self.run_js("""row.children[1].fire("click"); row.children[1].fire("mouseleave");
console.log(JSON.stringify(said()));""")
        self.assertEqual(got, ["Width: Wide", "A wider text."])

    def test_the_title_explains_the_setting(self):
        got = self.run_js("""title.fire("mouseenter"); console.log(JSON.stringify(said()));""")
        self.assertEqual(got, ["Width", "The lines."])

    def test_a_screen_reader_gets_the_sentence_and_no_browser_title(self):
        got = self.run_js("""console.log(JSON.stringify(row.children.map(function (b) {
  return [b.attributes["aria-description"], b.title || null]; })));""")
        self.assertEqual(got, [["A line.", None], ["A wider text.", None]])

    def test_the_three_sizes_have_a_name_each(self):
        # their text is the same letter: a screen reader would say "A" three times
        got = self.run_js("""group("Size", "ocotsSize", "ocots-size",
  [["small", "Small", "."], ["", "Normal", "."], ["large", "Large", "."]], ".");
console.log(JSON.stringify(settings.children[1].children[1].children.map(function (b) {
  return b.attributes["aria-label"]; })));""")
        self.assertEqual(got, ["Small", "Normal", "Large"])

    def test_each_choice_has_a_drawing_of_its_own(self):
        choices = {key: re.findall(r'\["(\w*)", T\.', call) for key, call in re.findall(
            r' group\(T\.\w+, "\w+", "([\w-]+)", (.*?)\);\n', CHROME, re.DOTALL)}
        self.assertEqual(set(choices), {"ocots-size", "ocots-layout", "ocots-navbar", "ocots-menu",
                                        "ocots-boxes", "ocots-links", "ocots-font"})
        drawn = self.run_js("console.log(JSON.stringify(DRAWINGS));")
        for key, values in choices.items():
            self.assertEqual(set(drawn[key]), set(values), key)
            self.assertEqual(len(set(drawn[key].values())), len(values), key)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestNames(unittest.TestCase):
    """The name of a button of the bar, in a tooltip (`tip` of chrome.html)."""

    @classmethod
    def setUpClass(cls):
        cls.tip = FAKE + re.search(r"  var tip = function .*?\n  \};\n", CHROME, re.DOTALL)[0]

    def test_without_tippy_the_browser_shows_it(self):
        got = node(self.tip + """var b = el("a"); tip(b, "Search");
console.log(JSON.stringify(b.title));""")
        self.assertEqual(got, "Search")

    def shown(self, panel, state):
        return node(self.tip + f"""
window.tippy = function (e, o) {{ e.options = o; e._tippy = {{ setContent: function (t) {{ o.content = t; }} }}; }};
var b = el("a"); b.title = "Old"; b.matches = function (s) {{ return s === {json.dumps(state)}; }};
b.parentNode = {{ querySelector: function () {{ return {json.dumps(panel)}; }} }};
tip(b, "Expand"); tip(b, "Collapse");
console.log(JSON.stringify([b.title || null, b.options.content, b.options.onShow() !== false]));""")

    def test_it_replaces_the_title_and_follows_the_state(self):
        self.assertEqual(self.shown(None, ":hover"), [None, "Collapse", True])

    def test_the_keyboard_shows_it(self):
        self.assertTrue(self.shown(None, ":focus-visible")[2])

    def test_not_over_an_open_window_nor_after_a_click(self):
        self.assertFalse(self.shown({}, ":hover")[2])
        self.assertFalse(self.shown(None, ":focus")[2])


if __name__ == "__main__":
    unittest.main()
