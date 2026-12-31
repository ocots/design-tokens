"""Tests of the scripts of the site (assets/): the texts of the bar in each language, and
the settings of the window Appearance applied before the first paint."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from ocots_style import chrome

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def strings(script: str) -> dict[str, set[str]]:
    """The keys of each language of OCOTS_STRINGS, read from the script."""
    block = script[script.index("var OCOTS_STRINGS"):script.index("};\n") + 2]
    langs = {}
    for m in re.finditer(r"\n  (\w\w): \{(.*?)\n  \}", block, re.S):
        langs[m.group(1)] = set(re.findall(r"(\w+):", m.group(2)))
    return langs


def used(script: str) -> set[str]:
    return set(re.findall(r"\bT\.(\w+)", script))


def settings(script: str) -> set[str]:
    """The storage keys of the window Appearance (KEYS of chrome.html)."""
    block = script[script.index("var KEYS"):script.index("];", script.index("var KEYS"))]
    return set(re.findall(r'"(ocots-[\w-]+)"', block))


class TestChrome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = chrome.text()

    def test_french_and_english(self):
        langs = strings(self.script)
        self.assertEqual(set(langs), {"fr", "en"})
        self.assertEqual(langs["fr"], langs["en"])

    def test_every_text_used_is_written(self):
        missing = used(self.script) - strings(self.script)["en"]
        self.assertEqual(missing, set())

    def test_a_missing_text_is_found(self):
        broken = self.script.replace('expand: "Tout déplier", ', "")
        langs = strings(broken)
        self.assertNotEqual(langs["fr"], langs["en"])
        self.assertIn("expand", used(broken) - langs["fr"])

    def test_the_settings_are_applied_before_the_first_paint(self):
        early = (ASSETS / "color-scheme.html").read_text()
        keys = settings(self.script)
        self.assertEqual(keys, {"ocots-model", "ocots-size", "ocots-layout", "ocots-navbar",
                                "ocots-menu", "ocots-boxes", "ocots-links", "ocots-font",
                                "ocots-box-colours"})
        for key in keys:
            self.assertIn(f'"{key}"', early)


class TestMenuWidth(unittest.TestCase):
    """The width of the menu on the left, in the window Appearance (chrome.html)."""

    @classmethod
    def setUpClass(cls):
        cls.script = chrome.text()
        cls.early = (ASSETS / "color-scheme.html").read_text()
        cls.site = (ASSETS.parent / "quarto/ocots-site.scss").read_text()

    def test_the_setting_is_in_the_window(self):
        self.assertIn('group(T.menu, "ocotsMenu", "ocots-menu"', self.script)

    def test_reset_forgets_it(self):
        self.assertIn('["ocotsMenu", "ocots-menu"]', self.script)

    def test_it_is_applied_before_the_first_paint(self):
        self.assertIn('["ocots-menu", "ocotsMenu"]', self.early)

    def test_every_choice_has_a_width_in_the_style(self):
        for choice in ("narrow", "wide"):
            self.assertIn(f'html[data-ocots-menu="{choice}"] {{ --layout-left: '
                          f"var(--ocots-sidebar-width-{choice}); }}", self.site)

    def test_the_folded_menu_wins(self):
        self.assertGreater(self.site.index('html[data-ocots-sidebar="hidden"] { --layout-left'),
                           self.site.index('html[data-ocots-menu="wide"]'))

    def test_the_menu_is_narrower_on_a_tablet(self):
        self.assertRegex(self.site, r"max-width: 1199\.98px\) \{ :root \{ --layout-left: "
                                    r"var\(--ocots-sidebar-width-tablet\)")

    def test_the_widths_are_tokens(self):
        tokens = (ASSETS.parent / "tokens.toml").read_text()
        for name in ("tablet", "narrow", "wide"):
            self.assertIn(f"sidebar-width-{name} = ", tokens)


class TestPinnedNavbar(unittest.TestCase):
    """The bar at the top in the window Appearance (chrome.html): automatic or pinned."""

    @classmethod
    def setUpClass(cls):
        cls.script = chrome.text()
        cls.early = (ASSETS / "color-scheme.html").read_text()
        cls.site = (ASSETS.parent / "quarto/ocots-site.scss").read_text()

    def test_the_setting_is_in_the_window(self):
        self.assertIn('group(T.navbar, "ocotsNavbar", "ocots-navbar"', self.script)
        self.assertIn('["", T.navbarAuto, T.navbarAutoHint]', self.script)
        self.assertIn('["pinned", T.navbarPinned, T.navbarPinnedHint]', self.script)

    def test_reset_forgets_it(self):
        self.assertIn('["ocotsNavbar", "ocots-navbar"]', self.script)

    def test_it_is_applied_before_the_first_paint(self):
        self.assertIn('["ocots-navbar", "ocotsNavbar"]', self.early)

    def test_the_pinned_bar_does_not_slide_away(self):
        self.assertIn('html[data-ocots-navbar="pinned"] #quarto-header.headroom--unpinned '
                      '{ transform: translateY(0%); }', self.site)

    def test_the_menu_and_the_outline_do_not_rise(self):
        selector = ('html[data-ocots-navbar="pinned"] body.docked #quarto-sidebar,\n'
                    '  html[data-ocots-navbar="pinned"] body.docked #quarto-margin-sidebar')
        self.assertIn(selector, self.site)
        self.assertIn('top: var(--ocots-navbar-height) !important;', self.site)
        self.assertIn('max-height: calc(100vh - var(--ocots-navbar-height)) !important;', self.site)


class TestModelSetting(unittest.TestCase):
    """The model in the window Appearance (chrome.html), from the style (_models.scss)."""

    @classmethod
    def setUpClass(cls):
        cls.script = chrome.text()
        cls.models = (ASSETS.parent / "quarto/_models.scss").read_text()

    def test_the_models_are_read_from_the_style(self):
        for var in ("--model-names", "--model-author"):
            self.assertIn(f'getPropertyValue("{var}")', self.script)
            self.assertIn(f"{var}: ", self.models)

    def test_the_list_of_sass_is_split(self):
        # regression: map-keys writes "poly, docs, sobre", with commas
        self.assertIn("models.split(/[\\s,]+/)", self.script)

    def test_choosing_the_authors_model_stores_nothing(self):
        # so that the reader follows the author when the author changes the default
        self.assertIn('set("ocotsModel", "ocots-model", name === authors ? null : name)', self.script)

    def test_the_explanations_hold_for_any_document(self):
        hints = re.findall(r'model\w+Hint: "([^"]*)"', self.script)
        self.assertEqual(len(hints), 6)  # three models, two languages
        for hint in hints:
            self.assertNotRegex(hint.lower(), r"polycopié|cours|lecture notes|course")

    def test_every_model_of_the_repository_has_a_name(self):
        names = re.search(r"var NAMES = \{(.*?)\};", self.script, re.S).group(1)
        for model in ("poly", "docs", "sobre"):
            self.assertIn(f"{model}: [T.model{model.capitalize()}, T.model{model.capitalize()}Hint]",
                          names)


def function(script: str, name: str) -> str:
    """The source of a top-level function of a script, up to its closing brace."""
    start = script.index(f"function {name}(")
    return script[start:script.index("\n}\n", start) + 2]


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestMonogram(unittest.TestCase):
    """The monogram of a site without a logo (ocotsMonogram, chrome.html), run by node."""

    @classmethod
    def setUpClass(cls):
        cls.source = function(chrome.text(), "ocotsMonogram")

    def monogram(self, title: str) -> str:
        code = self.source + f"\nprocess.stdout.write(ocotsMonogram({json.dumps(title)}));"
        return subprocess.run(["node", "-e", code], capture_output=True, text=True,
                              check=True).stdout

    def test_the_initials_of_the_first_two_long_words(self):
        self.assertEqual(self.monogram("Suites réelles"), "SR")
        self.assertEqual(self.monogram("Real sequences"), "RS")
        self.assertEqual(self.monogram("Calcul différentiel et intégral"), "CD")
        self.assertEqual(self.monogram("Les équations de la chaleur"), "ÉC")

    def test_short_words_when_there_is_no_long_one(self):
        self.assertEqual(self.monogram("Les EDO"), "LE")
        self.assertEqual(self.monogram("Algèbre"), "A")

    def test_no_title_no_monogram(self):
        self.assertEqual(self.monogram(""), "")
        self.assertEqual(self.monogram(" · 2 "), "")


class TestLayoutAndOutline(unittest.TestCase):
    """The widths of the page (tokens, ocots-site.scss), the footer and the outline."""

    @classmethod
    def setUpClass(cls):
        cls.site = (ASSETS.parent / "quarto/ocots-site.scss").read_text()
        cls.tokens = (ASSETS.parent / "tokens.toml").read_text()
        cls.chrome = chrome.text()
        cls.spy = (ASSETS / "toc-spy.html").read_text()

    def size(self, name: str) -> int:
        return int(re.search(rf'^{name} = "(\d+)px"', self.tokens, re.M).group(1))

    def test_the_menu_is_208px_between_two_paddings(self):
        self.assertEqual(self.size("sidebar-width"), 208 + 2 * self.size("sidebar-padding"))

    def test_the_wide_menu_is_normal_plus_normal_minus_narrow(self):
        self.assertEqual(self.size("sidebar-width-wide"),
                         2 * self.size("sidebar-width") - self.size("sidebar-width-narrow"))

    def test_the_gutters_follow_the_width_of_the_text(self):
        self.assertEqual((self.size("gutter"), self.size("gutter-large"), self.size("gutter-full")),
                         (64, 96, 32))
        self.assertIn('html[data-ocots-layout="full"] { --layout-gutter: var(--ocots-gutter-full); }', self.site)
        self.assertEqual(self.site.count("minmax(var(--layout-gutter), 1fr)"), 2)

    def test_the_brand_is_centred_in_the_menu(self):
        self.assertRegex(self.site, r"\.ocots-brand \{[^}]*justify-content: center")

    def test_the_footer_is_added_once_in_each_language(self):
        self.assertIn('document.querySelector("footer.footer")', self.chrome)
        self.assertIn("madeWith", strings(self.chrome)["fr"])
        self.assertIn(".ocots-footer", self.site)

    def test_the_outline_lights_nothing_at_the_top_and_the_last_section_at_the_bottom(self):
        self.assertIn("var index = -1;", self.spy)
        self.assertIn("index = last;", self.spy)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_the_outline_follows_the_scroll(self):
        check = Path(__file__).with_name("toc_spy_check.js")
        out = subprocess.run(["node", str(check), str(ASSETS / "toc-spy.html")],
                             capture_output=True, text=True, check=True).stdout
        got = json.loads(out)
        self.assertEqual(got["top"], [False, False, False])
        self.assertEqual(got["mid"], [False, True, False])
        self.assertEqual(got["bottom"], [False, False, True])
        self.assertEqual(got["fits"], [False, False, False])

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_the_outline_opens_the_list_of_the_section_lit(self):
        check = Path(__file__).with_name("toc_spy_check.js")
        got = json.loads(subprocess.run(["node", str(check), str(ASSETS / "toc-spy.html")],
                                        capture_output=True, text=True, check=True).stdout)
        self.assertEqual(got["open"]["top"], [False, False])
        self.assertEqual(got["open"]["mid"], [True, False])

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_a_click_lands_under_the_bar_plus_its_height_going_down_when_it_hides(self):
        check = Path(__file__).with_name("toc_spy_check.js")
        got = json.loads(subprocess.run(["node", str(check), str(ASSETS / "toc-spy.html")],
                                        capture_output=True, text=True, check=True).stdout)
        self.assertEqual(got["down"], 900 - 63 + 64)
        self.assertEqual(got["downPinned"], 900 - 63)
        self.assertEqual(got["up"], 900 - 63)
        self.assertEqual(got["highest"], 400 - 63)
        self.assertEqual(got["nearTop"], 400 - 63 + 64)
        self.assertEqual(got["bottomEnd"], 2000 - 700)

    def test_the_section_read_is_in_the_ink_the_others_in_grey(self):
        self.assertRegex(self.site, r"doc-toc\"\] > ul a\.active \{ color: var\(--ocots-page-text\)")
        self.assertRegex(self.site, r"doc-toc\"\] > ul a \{ color: var\(--ocots-text-muted\);\s+border-left: 1px solid var\(--ocots-c-divider\)")


class TestFoldedMenu(unittest.TestCase):
    """The menu on the left reaches the bottom of the window, the bar shown or hidden."""

    @classmethod
    def setUpClass(cls):
        cls.site = (ASSETS.parent / "quarto/ocots-site.scss").read_text()

    def test_the_menu_follows_its_top_down_to_the_bottom(self):
        # regression (ocourses/demo-course.dev#110): Headroom writes top: 0 when the bar
        # hides; a height computed for a visible bar stopped the menu 64px above the bottom
        rule = re.search(r"html body\.docked #quarto-sidebar \{([^}]*)\}", self.site).group(1)
        self.assertIn("bottom: 0", rule)
        self.assertNotIn("height: calc", rule)


def fold_button(hidden: bool) -> dict:
    """The fold button of chrome.html in a fake DOM, before and after a click (node)."""
    harness = r"""
var made = [], observers = [];
function el(tag) {
  var e = { tagName: tag.toUpperCase(), attrs: {}, children: [], dataset: {}, listeners: {},
    classList: { add: function () {} },
    setAttribute: function (k, v) { this.attrs[k] = String(v); },
    getAttribute: function (k) { return this.attrs[k] || null; },
    addEventListener: function (k, f) { this.listeners[k] = f; },
    appendChild: function (c) { this.children.push(c); },
    insertBefore: function (c) { this.children.unshift(c); },
    querySelector: function () { return null; }, querySelectorAll: function () { return []; },
    closest: function () { return { removeAttribute: function () {} }; } };
  made.push(e); return e;
}
var root = el("html"); root.lang = "en"; if (HIDDEN) root.dataset.ocotsSidebar = "hidden";
var container = el("div"), sidebar = el("nav");
var document = { documentElement: root, addEventListener: function () {},
  createElement: el,
  querySelector: function (s) { return s === "#quarto-header .navbar-container" ? container : null; },
  querySelectorAll: function () { return []; },
  getElementById: function (id) { return id === "quarto-sidebar" ? sidebar : null; } };
var localStorage = { setItem: function () {}, removeItem: function () {} };
var window = { addEventListener: function () {}, location: { pathname: "/" } };
function MutationObserver(f) { this.f = f; }
MutationObserver.prototype.observe = function () { observers.push(this.f); };
try { eval(SCRIPT); } catch (e) {}
var b = made.filter(function (e) { return /ocots-sidebar-button/.test(e.className || ""); })[0];
var snap = function () { return { html: b.innerHTML, expanded: b.attrs["aria-expanded"],
  controls: b.attrs["aria-controls"] }; };
var before = snap();
b.listeners.click();
observers.forEach(function (f) { f(); });
process.stdout.write(JSON.stringify({ before: before, after: snap() }));
"""
    script = chrome.text()
    script = script[script.index("<script>") + 8:script.rindex("</script>")]
    code = (f"var SCRIPT = {json.dumps(script)}, HIDDEN = {json.dumps(hidden)};\n" + harness)
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


LEFT, RIGHT = "M16 9l-3 3 3 3", "M13 9l3 3-3 3"


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestFoldButton(unittest.TestCase):
    """The fold button shows what a click does, and says the state of the menu (#47)."""

    def test_an_open_menu_shows_a_chevron_to_the_left(self):
        got = fold_button(hidden=False)
        self.assertIn(LEFT, got["before"]["html"])
        self.assertNotIn(RIGHT, got["before"]["html"])
        self.assertEqual(got["before"]["expanded"], "true")
        self.assertEqual(got["before"]["controls"], "quarto-sidebar")

    def test_a_click_turns_it(self):
        got = fold_button(hidden=False)
        self.assertIn(RIGHT, got["after"]["html"])
        self.assertEqual(got["after"]["expanded"], "false")

    def test_a_folded_menu_shows_a_chevron_to_the_right(self):
        got = fold_button(hidden=True)
        self.assertIn(RIGHT, got["before"]["html"])
        self.assertEqual(got["before"]["expanded"], "false")
        self.assertIn(LEFT, got["after"]["html"])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestLicense(unittest.TestCase):
    """The license of the content in the footer (ocotsLicense, chrome.html), run by node with
    the few methods of the DOM it calls."""

    DOM = """
    var document = { createElement: function (tag) {
      return { tag: tag, children: [], append: function () {
        this.children.push.apply(this.children, arguments); } }; } };
    var link = function (attributes) {
      return attributes && { getAttribute: function (k) { return attributes[k] || null; } }; };
    """

    def license(self, attributes, label="Contenu sous licence"):
        source = function(chrome.text(), "ocotsLicense")
        code = (self.DOM + source + "\nprocess.stdout.write(JSON.stringify(ocotsLicense(link("
                + json.dumps(attributes) + "), " + json.dumps(label) + ")));")
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def test_the_name_links_to_the_license(self):
        got = self.license({"title": "CC BY 4.0", "href": "https://example.org/by"})
        before, a, after = got["children"]
        self.assertEqual((before, a["textContent"], after),
                         ("Contenu sous licence ", "CC BY 4.0", "."))
        self.assertEqual((a["tag"], a["href"], a["rel"]), ("a", "https://example.org/by", "license"))

    def test_a_page_without_a_license_has_no_line(self):
        self.assertIsNone(self.license(None))
        self.assertIsNone(self.license({"href": "https://example.org/by"}))

    def test_the_words_exist_in_each_language(self):
        script = chrome.text()
        for language in ("fr", "en"):
            self.assertIn("licensed", strings(script)[language])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestBrandInTheBar(unittest.TestCase):
    """The brand of the bar takes the form that fits (ocotsBrandState, chrome.html) (#47)."""

    @classmethod
    def setUpClass(cls):
        cls.source = function(chrome.text(), "ocotsBrandState")

    def state(self, *args) -> str:
        code = (self.source + "\nprocess.stdout.write(ocotsBrandState("
                + ", ".join(json.dumps(a) for a in args) + "));")
        return subprocess.run(["node", "-e", code], capture_output=True, text=True,
                              check=True).stdout

    def test_the_mark_and_the_title_when_they_fit(self):
        self.assertEqual(self.state(150, 80, 300, True), "full")

    def test_the_mark_alone_when_the_title_does_not_fit(self):
        self.assertEqual(self.state(250, 80, 300, True), "compact")
        self.assertEqual(self.state(250, 320, 300, True), "compact")

    def test_the_title_alone_without_a_mark(self):
        self.assertEqual(self.state(250, 80, 300, False), "text")


class TestBrandLayout(unittest.TestCase):
    """The search stays on the left; the brand follows it; the phone menu shows the brand."""

    @classmethod
    def setUpClass(cls):
        cls.site = (ASSETS.parent / "quarto/ocots-site.scss").read_text()

    def test_the_search_before_the_brand(self):
        search = re.search(r"#quarto-header #quarto-search \{ order: (\d)", self.site)
        brand = re.search(r"#quarto-header \.navbar-brand-container \{ order: (\d)", self.site)
        self.assertLess(int(search.group(1)), int(brand.group(1)))

    def test_the_compact_and_text_forms(self):
        self.assertIn('[data-ocots-brand-state="compact"] .navbar-title', self.site)
        self.assertIn('[data-ocots-brand-state="text"] .ocots-monogram', self.site)

    def test_the_brand_at_the_top_of_the_phone_menu(self):
        phone = re.search(r"@media \(max-width: 991\.98px\) \{ (\.ocots-brand|#quarto-sidebar > "
                          r"\.ocots-brand) \{ display: (\w+)", self.site)
        self.assertEqual(phone.group(2), "flex")


if __name__ == "__main__":
    unittest.main()
