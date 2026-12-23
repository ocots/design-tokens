"""Tests of what a reader with low vision, a keyboard or a screen reader needs from the style: the
contrast of the text, links that answer to the mouse and the keyboard, a switch that says its state."""

import json
import re
import shutil
import subprocess
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKENS = tomllib.loads((ROOT / "tokens.toml").read_text())
SITE = (ROOT / "quarto/ocots-site.scss").read_text()
SWITCH = (ROOT / "assets/color-switch.html").read_text()
CHROME = (ROOT / "assets/chrome.html").read_text()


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


class TestLinksAndTables(unittest.TestCase):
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


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestSettings(unittest.TestCase):
    """A setting of the window Appearance (the function `group` of chrome.html, on a fake page)."""

    def test_a_setting_says_its_name_and_the_choice_made(self):
        group = re.search(r"  var group = function .*?\n  \};\n", CHROME, re.DOTALL)[0]
        code = """
var el = function (tag) { return { tag: tag, attributes: {}, children: [], dataset: {}, on: {},
  classList: { toggle: function () {} },
  setAttribute: function (k, v) { this.attributes[k] = v; },
  addEventListener: function (t, f) { this.on[t] = f; },
  appendChild: function (c) { this.children.push(c); },
  querySelectorAll: function () { return this.children; } }; };
var document = { createElement: el }, root = el("html"), marks = [], appearance = { panel: el("div") };
var set = function (attr, key, value) { root.dataset[attr] = value; };
""" + group + """
group("Width", "ocotsLayout", "ocots-layout", [["", "Normal"], ["wide", "Wide"]]);
var row = appearance.panel.children[0].children[0];
var pressed = function () { return row.children.map(function (b) { return b.attributes["aria-pressed"]; }); };
var before = pressed(); row.children[1].on.click();
console.log(JSON.stringify([row.attributes, before, pressed()]));"""
        out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), [{"role": "group", "aria-label": "Width"},
                                                  ["true", "false"], ["false", "true"]])

    def test_the_three_sizes_have_a_name_each(self):
        # their text is the same letter: a screen reader would say "A" three times
        self.assertIn('if (c[1] === "A") b.setAttribute("aria-label", b.title);', CHROME)


if __name__ == "__main__":
    unittest.main()
