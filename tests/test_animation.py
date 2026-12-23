"""Tests of the animated figures (animation, assets/ocots-interactive.js), run by node with a fake
page: its elements, its frames, its screen and the setting of the system are given by the test."""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "assets/ocots-interactive.js").read_text()
CONTROLS = (ROOT / "quarto/_controls.scss").read_text()

PAGE = """
class Element {
  constructor() { this.attributes = {}; this.children = []; this.listeners = {}; }
  setAttribute(k, v) { this.attributes[k] = v; }
  append(c) { this.children.push(c); }
  replaceChildren(c) { this.children = [c]; }
  addEventListener(k, f) { this.listeners[k] = f; }
  fire(k, e = {}) { const event = { stopped: false, stopPropagation() { this.stopped = true; }, ...e };
    this.listeners[k](event); return event.stopped; }
}
const classes = { contains: () => dark };
let dark = false, reduced = false, next = null, now = 0, seen = null, mutated = [];
globalThis.document = { createElement: () => new Element(), documentElement: { lang: "fr", classList: classes },
  body: { classList: classes } };
globalThis.matchMedia = () => ({ matches: reduced });
globalThis.requestAnimationFrame = (f) => { next = f; return 1; };
globalThis.cancelAnimationFrame = () => { next = null; };
globalThis.IntersectionObserver = class { constructor(f) { seen = (v) => f([{ isIntersecting: v }]); } observe() {} };
globalThis.MutationObserver = class { constructor(f) { mutated.push(f); } observe() {} disconnect() {} };
// let the page live for some seconds, sixty frames in each
const live = (seconds) => { for (let i = 0; i < Math.round(60 * seconds); i++) {
  now += 1000 / 60; const f = next; if (f) { next = null; f(now); } } };
const drawn = [];
const make = (options = {}) => animation({ duration: 4, draw: (t) => { drawn.push(t); return "picture"; }, ...options });
const parts = (figure) => ({ picture: figure.children[0], button: figure.children[1] });
const near = (a, b) => Math.abs(a - b) < 0.1;
"""


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestAnimation(unittest.TestCase):
    def run_page(self, code: str):
        out = subprocess.run(["node", "--input-type=module", "-e", f"{SCRIPT}\n{PAGE}\n{code}"],
                             capture_output=True, text=True, check=False)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def check(self, code: str, expected):
        self.assertEqual(self.run_page(code), expected)

    def test_it_starts_by_itself_once_on_the_screen(self):
        self.check("""const f = make(); live(1); const hidden = f.time; seen(true); live(1);
                      console.log(JSON.stringify([hidden, near(f.time, 1)]))""", [0, True])

    def test_it_loops(self):
        self.check("""const f = make(); seen(true); live(5);
                      console.log(JSON.stringify([near(f.time, 1), Math.max(...drawn) < 4]))""",
                   [True, True])

    def test_the_button_and_a_click_on_the_figure_pause_it(self):
        self.check("""const f = make(); const { picture, button } = parts(f); seen(true); live(1);
                      const playing = button.attributes["aria-label"];
                      button.fire("click"); live(1); const paused = near(f.time, 1);
                      const said = button.attributes["aria-label"];
                      picture.fire("click"); live(1);
                      console.log(JSON.stringify([playing, paused, said, near(f.time, 2)]))""",
                   ["Mettre en pause", True, "Lancer l’animation", True])

    def test_it_stops_out_of_the_screen_and_goes_on_when_it_comes_back(self):
        self.check("""const f = make(); seen(true); live(1); seen(false); live(1);
                      const out = near(f.time, 1); seen(true); live(1);
                      console.log(JSON.stringify([out, near(f.time, 2)]))""", [True, True])

    def test_a_figure_the_reader_paused_stays_paused_when_it_comes_back(self):
        self.check("""const f = make(); seen(true); live(1); parts(f).button.fire("click");
                      seen(false); seen(true); live(1);
                      console.log(JSON.stringify(near(f.time, 1)))""", True)

    def test_less_motion_shows_the_last_picture_until_the_reader_starts_it(self):
        self.check("""reduced = true; const f = make(); seen(true); live(1); const still = f.time;
                      const calls = drawn.length; parts(f).button.fire("click"); live(1);
                      console.log(JSON.stringify([still, calls, near(f.time, 1)]))""", [4, 1, True])

    def test_the_still_picture_may_be_another_one(self):
        self.check("""reduced = true; console.log(JSON.stringify(make({ still: 3 }).time))""", 3)

    def test_a_late_frame_does_not_make_it_jump(self):
        self.check("""const f = make(); seen(true); live(1); now += 3000; live(0.1);
                      console.log(JSON.stringify(f.time < 1.5))""", True)

    def test_the_keys_of_the_button_do_not_reach_the_slides(self):
        # reveal.js turns the slide on the space bar
        self.check("""const { button } = parts(make());
                      console.log(JSON.stringify([" ", "Enter", "ArrowRight"].map((key) =>
                        button.fire("keydown", { key }))))""", [True, True, False])

    def test_a_change_of_theme_draws_the_same_time_again(self):
        self.check("""const f = make(); seen(true); live(1); parts(f).button.fire("click");
                      await 0; await 0; await 0;
                      const before = drawn.length; dark = true; mutated.forEach((g) => g());
                      for (let i = 0; i < 20; i++) { await 0; live(1 / 60); }
                      console.log(JSON.stringify([drawn.length - before, near(drawn.at(-1), 1)]))""",
                   [1, True])

    def test_a_duration_is_needed(self):
        self.check("""let said = ""; try { animation({ draw: () => null }); } catch (e) { said = e.message; }
                      console.log(JSON.stringify(said.includes("duration")))""", True)


class TestStyle(unittest.TestCase):
    def test_the_classes_have_a_style(self):
        for name in ("ocots-animation", "ocots-animation-picture", "ocots-animation-button"):
            self.assertIn(f'"{name}"', SCRIPT)
            self.assertIn(f".{name} {{", CONTROLS)
        self.assertIn(".ocots-animation-table {", CONTROLS)


if __name__ == "__main__":
    unittest.main()
