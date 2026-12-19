"""Tests of the scripts of the site (assets/): the texts of the bar in each language, and
the settings of the window Appearance applied before the first paint."""

import re
import unittest
from pathlib import Path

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
        cls.script = (ASSETS / "chrome.html").read_text()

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
        self.assertEqual(keys, {"ocots-size", "ocots-layout", "ocots-boxes"})
        for key in keys:
            self.assertIn(f'"{key}"', early)


if __name__ == "__main__":
    unittest.main()
