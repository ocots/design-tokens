"""Tests of the questions of a chapter (assets/quiz.html, quarto/_quiz.scss), on the HTML that the
engine of the courses writes (tests/fixtures/quiz.html, the contract)."""

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "assets/quiz.html").read_text()
STYLE = (ROOT / "quarto/_quiz.scss").read_text()
EXAMPLE = (ROOT / "tests/fixtures/quiz.html").read_text()


class TestContract(unittest.TestCase):
    def test_the_script_and_the_style_know_every_class_of_the_example(self):
        for name in set(re.findall(r'class="(ocots-quiz[\w-]*)"', EXAMPLE)):
            if name != "ocots-quiz-choices":  # their frame, for the style only
                self.assertIn(f".{name}", SCRIPT, name)
            if name != "ocots-quiz-why":  # a plain text
                self.assertIn(f".{name}", STYLE, name)

    def test_what_the_script_reads_is_in_the_example(self):
        for name in re.findall(r"dataset\.(\w+)", SCRIPT):
            if name == "state":  # set by the script
                continue
            attribute = "data-" + re.sub(r"[A-Z]", lambda m: "-" + m[0].lower(), name)
            self.assertIn(attribute + "=", EXAMPLE)

    def test_without_the_script_no_choice_pretends_to_answer(self):
        self.assertEqual(EXAMPLE.count("<button"), EXAMPLE.count('<button type="button" disabled>'))
        self.assertNotIn("display: none", STYLE)


class TestStyle(unittest.TestCase):
    def test_a_state_is_a_sign_not_only_a_colour(self):
        for state, sign in (("right", "✓"), ("wrong", "✗")):
            rule = STYLE.split(f'&[data-state="{state}"] button')[1][:120]
            self.assertIn(f'content: "{sign}"', rule)

    def test_it_is_loaded(self):
        self.assertIn('@import "quiz";', (ROOT / "quarto/ocots.scss").read_text())


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestScript(unittest.TestCase):
    def right(self, right, picked):
        code = (re.sub(r"</?script[^>]*>", "", SCRIPT) + "\nconsole.log(JSON.stringify("
                f"ocotsQuizIsRight({json.dumps(right)}, {json.dumps(picked)})));")
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True,
                                         check=True).stdout)

    def test_every_right_choice_and_no_other(self):
        self.assertTrue(self.right([True, False, True], [True, False, True]))
        self.assertFalse(self.right([True, False, True], [True, False, False]))
        self.assertFalse(self.right([True, False, True], [True, True, True]))


if __name__ == "__main__":
    unittest.main()
