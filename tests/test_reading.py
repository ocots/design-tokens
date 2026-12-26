"""The window Reading: what the page of a chapter shows (color-scheme.html, chrome.html, _reading.scss)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from ocots_style import chrome

ROOT = Path(__file__).resolve().parents[1]
CHROME = chrome.text()
SCHEME = (ROOT / "assets/color-scheme.html").read_text()
SPY = (ROOT / "assets/toc-spy.html").read_text()
STYLE = (ROOT / "quarto/_reading.scss").read_text()

KINDS = ["text", "examples", "remarks", "figures", "quiz", "activities", "exercises", "lean", "making-of"]
FOCUS = ["activities", "lean", "making-of"]


def node(code):
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def between(source, start, end):
    i = source.index(start)
    return source[i:source.index(end, i)]


PURE = between(CHROME, "function ocotsReadingNote(", "\n(function () {")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestModes(unittest.TestCase):
    """What a stored value hides, before the first paint."""

    def applied(self, stored):
        """The attributes that color-scheme.html puts on <html>, for these keys of localStorage."""
        script = SCHEME[SCHEME.rindex("<script>") + 8:SCHEME.rindex("</script>")]
        return node(f"""var kept = {json.dumps(stored)};
var localStorage = {{ getItem: function (k) {{ return k in kept ? kept[k] : null; }} }};
var document = {{ documentElement: {{ dataset: {{}} }} }};
{script}
console.log(JSON.stringify(document.documentElement.dataset));""")

    def hidden(self, stored):
        return self.applied(stored).get("ocotsHide", "").split()

    def test_nothing_is_hidden_by_default(self):
        self.assertEqual(self.applied({}), {})

    def test_the_focused_mode_hides_what_leaves_the_course(self):
        self.assertEqual(self.hidden({"ocots-reading": "focus"}), FOCUS)

    def test_the_results_hide_every_kind(self):
        self.assertEqual(self.hidden({"ocots-reading": "results"}), KINDS)

    def test_the_custom_mode_hides_its_list_and_only_known_kinds(self):
        got = self.applied({"ocots-reading": "custom", "ocots-reading-hidden": "quiz proofs text"})
        self.assertEqual(got, {"ocotsReading": "custom", "ocotsHide": "text quiz"})

    def test_an_unknown_value_shows_everything(self):
        for value in ("summary", "toString", "__proto__", "[object Object]"):
            self.assertEqual(self.applied({"ocots-reading": value, "ocots-proofs": value}), {}, value)

    def test_the_proofs_are_a_setting_apart(self):
        self.assertEqual(self.applied({"ocots-proofs": "hidden"}), {"ocotsProofs": "hidden"})
        self.assertEqual(self.applied({"ocots-proofs": "open"}), {"ocotsProofs": "open"})

    def test_the_other_settings_are_still_applied(self):
        self.assertEqual(self.applied({"ocots-size": "small"}), {"ocotsSize": "small"})


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestSentences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.strings = node(between(CHROME, "var OCOTS_STRINGS", "\n};") + "\n};" +
                           "console.log(JSON.stringify(OCOTS_STRINGS));")

    def test_each_choice_has_a_name_and_a_sentence_in_both_languages(self):
        for lang, t in self.strings.items():
            self.assertEqual(set(t["kinds"]), set(KINDS), lang)
            for kind, words in t["kinds"].items():
                self.assertEqual(len([w for w in words if w]), 2, (lang, kind))
            for key in ("mode", "modeAll", "modeFocus", "modeResults", "modeCustom",
                        "proofs", "proofsFolded", "proofsOpen", "proofsHidden"):
                self.assertTrue(t[key], (lang, key))
                sentence = t[key + ("Why" if key in ("mode", "proofs") else "Hint")]
                self.assertTrue(sentence.endswith("."), (lang, key))

    def test_the_reminder_says_what_is_hidden(self):
        got = {lang: node(PURE + f"""var T = {json.dumps(t)};
console.log(JSON.stringify([ocotsReadingNote(T, "", [], ""), ocotsReadingNote(T, "", [], "open"),
  ocotsReadingNote(T, "results", ["text"], ""), ocotsReadingNote(T, "results", ["text"], "hidden"),
  ocotsReadingNote(T, "", [], "hidden"), ocotsReadingNote(T, "custom", [], "")]));""")
               for lang, t in self.strings.items()}
        self.assertEqual(got["fr"], ["", "", "Résultats seuls", "Résultats seuls, preuves masquées",
                                     "Preuves masquées", ""])
        self.assertEqual(got["en"], ["", "", "Results only", "Results only, proofs hidden",
                                     "Proofs hidden", ""])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestSections(unittest.TestCase):
    """A section whose blocks are all hidden loses its title."""

    def emptied(self, tree):
        # a tree: ["section", ...] or a leaf, "title", "shown", "hidden", "script"
        return node(PURE + f"""
var make = function (t) {{
  var s = Array.isArray(t);
  return {{ kind: s ? "section" : t, children: s ? t.slice(1).map(make) : [] }}; }};
console.log(JSON.stringify(ocotsEmptied(make({json.dumps(tree)}), function (e) {{
  return {{ section: "holds", title: "neutral", script: "neutral" }}[e.kind] || e.kind; }})));""")

    def test_a_section_with_only_hidden_blocks_is_emptied(self):
        self.assertTrue(self.emptied(["section", "title", "hidden", "script"]))

    def test_one_visible_block_keeps_it(self):
        self.assertFalse(self.emptied(["section", "title", "hidden", "shown"]))
        self.assertFalse(self.emptied(["section", "title", "hidden", ["section", "title", "shown"]]))

    def test_a_section_of_emptied_sections_is_emptied(self):
        self.assertTrue(self.emptied(["section", "title", ["section", "title", "hidden"]]))

    def test_a_section_written_without_content_keeps_its_title(self):
        self.assertFalse(self.emptied(["section", "title"]))


class TestStyle(unittest.TestCase):
    """What is hidden is decided by the style, on the classes that the engine of the courses writes."""

    def test_each_kind_has_a_rule(self):
        self.assertEqual(re.findall(r'@include hide\("([\w-]+)"\)', STYLE), KINDS)

    def test_only_on_a_chapter(self):
        self.assertIn('#quarto-document-content:has(> h1[id^="chap:"])', STYLE)

    def test_an_unknown_block_is_text(self):
        # the text is the rest: a rule by exclusion, not a list of classes
        rule = between(STYLE, '@include hide("text")', "\n}")
        self.assertRegex(rule, r"> \*:not\(")

    def test_a_solution_is_not_a_proof_and_goes_with_its_exercise(self):
        self.assertIn("[data-solution-of]", between(STYLE, '@include hide("exercises")', "\n}"))
        proofs = between(STYLE, '[data-ocots-proofs="hidden"]', "\n}")
        self.assertIn(":not([data-solution-of]", proofs)

    def test_expand_all_does_not_bring_back_a_hidden_proof(self):
        # the proofs are hidden with their frame, whether they are open or not
        self.assertNotIn("[open]", STYLE)
        self.assertIn(".ocots-proof-wrap", between(STYLE, '[data-ocots-proofs="hidden"]', "\n}"))

    def test_the_pill_of_a_hidden_proof_has_its_own_line(self):
        # the pill Explorer is laid over the line of the title of the proof (_window.scss): without
        # the proof, it would cover the text that follows
        proofs = between(STYLE, '[data-ocots-proofs="hidden"]', "\n}")
        self.assertRegex(proofs, r"\.ocots-with-explorer[^{]*\.ocots-window-line \{\s*position: static;")
        # a proof still on the page (asked for by an address, or a solution) keeps the pill beside it
        pill = between(proofs, ".ocots-with-explorer", "{")
        for kept in (".ocots-shown", "[data-solution-of]", "> .ocots-solution"):
            self.assertIn(".ocots-proof-wrap" + (" " if kept[0] == ">" else "") + kept, pill)

    def test_the_block_an_address_asks_for_is_shown(self):
        self.assertIn(".ocots-shown", STYLE)
        self.assertIn('classList.add("ocots-shown")', CHROME)

    def test_the_outline_skips_a_hidden_section(self):
        self.assertIn("getClientRects().length", SPY)


if __name__ == "__main__":
    unittest.main()
