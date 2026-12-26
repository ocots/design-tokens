"""Tests of the assembly of the script of the bar (assets/chrome/*.js -> assets/chrome.html)."""

import re
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from ocots_style import chrome, lint, tokens


class Assembly(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.out = self.dir / "chrome.html"
        (self.dir / "20-end.js").write_text("\n  b();\n})();\n")
        (self.dir / "10-start.js").write_text("(function () {\n  a();\n")
        (self.dir / "notes.md").write_text("not a source\n")

    def test_the_sources_end_to_end_in_the_order_of_their_names(self):
        self.assertEqual(chrome.text(self.dir),
                         "<script>\n(function () {\n  a();\n\n  b();\n})();\n</script>\n")

    def test_written_when_it_changes_only(self):
        self.assertEqual(chrome.write(self.dir, self.out), [self.out])
        self.assertEqual(self.out.read_text(), chrome.text(self.dir))
        self.assertEqual(chrome.write(self.dir, self.out), [])
        (self.dir / "20-end.js").write_text("})();\n")
        self.assertEqual(chrome.write(self.dir, self.out), [self.out])
        self.assertEqual(self.out.read_text(), chrome.text(self.dir))


class Sources(unittest.TestCase):
    def test_every_file_has_a_number_of_its_own(self):
        names = [p.name for p in chrome.SOURCES.iterdir() if not p.name.startswith(".")]
        for name in names:
            self.assertRegex(name, r"^\d\d-[a-z]+\.js$")
        self.assertEqual(len({name[:2] for name in names}), len(names))

    def test_every_file_is_in_the_script_once(self):
        script = chrome.text()
        for path in chrome.SOURCES.glob("*.js"):
            self.assertEqual(script.count(path.read_text()), 1, path.name)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_the_assembled_script_is_valid(self):
        source = re.fullmatch(r"<script>\n(.*)</script>\n", chrome.text(), re.S)[1]
        r = subprocess.run(["node", "--check", "-"], input=source, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


class Lint(unittest.TestCase):
    def test_a_colour_is_reported_in_its_source_only(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d).resolve()
            sources, out = home / "assets/chrome", home / "assets/chrome.html"
            sources.mkdir(parents=True)
            (sources / "10-a.js").write_text('var a = "#ff0000";\n')
            chrome.write(sources, out)
            with unittest.mock.patch.object(lint, "HOME", home), \
                    unittest.mock.patch.object(lint, "CHROME", out):
                faults = lint.lint(tokens.load(), home)
        self.assertEqual(faults, ["assets/chrome/10-a.js:1: a literal colour; use a token"])


if __name__ == "__main__":
    unittest.main()
