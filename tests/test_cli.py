"""Tests of the command line (ocots-style build | lint | styleguide) and of the writing
of the outputs.

Run from the repository: python3 -m unittest discover -s tests -t .

`build` writes into this repository by default; here its outputs go to a temporary
directory, so that a test writes nothing outside it.
"""

import contextlib
import functools
import io
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ocots_style import chrome, tokens  # noqa: E402
from ocots_style.__main__ import main  # noqa: E402

LAUNCHER = Path(__file__).resolve().parents[1] / "bin" / "ocots-style"


class Temporary(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def bad_override(self):
        """A project file that names a palette colour in a component: refused."""
        tok = tokens.load()
        component, colour = next(iter(tok.components)), next(iter(tok.palette["light"]))
        path = self.dir / "project.toml"
        path.write_text(f'[components]\n{component} = "{colour}"\n')
        return path


class Write(Temporary):
    def outputs(self):
        return {"scss_path": self.dir / "q/_tokens.scss", "tex_path": self.dir / "l/t.tex",
                "vitepress_path": self.dir / "v/t.css"}

    def test_writes_what_changed_only(self):
        tok, paths = tokens.load(), self.outputs()
        self.assertEqual(tokens.write(tok, **paths), list(paths.values()))
        self.assertTrue(all(p.read_text().strip() for p in paths.values()))
        self.assertEqual(tokens.write(tok, **paths), [])
        paths["tex_path"].write_text("stale\n")
        self.assertEqual(tokens.write(tok, **paths), [paths["tex_path"]])


class Build(Write):
    def build(self, *argv):
        redirected = functools.partial(tokens.write, **self.outputs())
        assembled = functools.partial(chrome.write, out=self.dir / "chrome.html")
        with unittest.mock.patch.object(tokens, "write", redirected), \
                unittest.mock.patch.object(chrome, "write", assembled), \
                unittest.mock.patch.object(tokens, "HOME", self.dir):
            return self.run_main("build", *argv)

    def test_build_reports_the_files_written(self):
        code, out, _ = self.build()
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(),
                         ["tokens: q/_tokens.scss", "tokens: l/t.tex", "tokens: v/t.css",
                          "script: chrome.html"])
        self.assertEqual(self.build(), (0, "", ""))

    def test_bad_tokens_stop_before_writing(self):
        code, out, err = self.build("--tokens", str(self.bad_override()))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("error: tokens: ", err)
        self.assertIn("never a palette colour", err)
        self.assertFalse(any(p.exists() for p in self.outputs().values()))
        self.assertFalse((self.dir / "chrome.html").exists())


class Lint(Temporary):
    def test_clean_project(self):
        (self.dir / "a.scss").write_text(".x { color: var(--ocots-page-text); }\n")
        code, _, err = self.run_main("lint", "--root", str(self.dir), "--web", "*.scss")
        self.assertEqual((code, err), (0, ""))

    def test_every_fault_reported(self):
        (self.dir / "a.scss").write_text(".x { color: #ff0000; }\n.y { color: #00ff00; }\n")
        (self.dir / "f.tex").write_text("\\addplot[red] {x};\n")
        code, _, err = self.run_main("lint", "--root", str(self.dir), "--web", "*.scss",
                                     "--tex", "*.tex")
        self.assertEqual(code, 1)
        self.assertEqual(err.splitlines(), [
            "error: style: a.scss:1: a literal colour; use a token",
            "error: style: a.scss:2: a literal colour; use a token",
            "error: style: f.tex:1: a colour of its own; use ocots-... (a token)"])


class Styleguide(Temporary):
    def test_writes_the_page_once(self):
        out = self.dir / "style.qmd"
        code, printed, _ = self.run_main("styleguide", str(out), "--assets", "./a",
                                         "--note", "Note du cours.")
        self.assertEqual((code, printed), (0, f"style guide: {out}\n"))
        self.assertIn("Note du cours.", out.read_text())
        self.assertIn("./a", out.read_text())
        self.assertEqual(self.run_main("styleguide", str(out), "--assets", "./a",
                                       "--note", "Note du cours.")[1], "")

    def test_bad_tokens(self):
        code, _, err = self.run_main("styleguide", str(self.dir / "s.qmd"),
                                     "--tokens", str(self.bad_override()))
        self.assertEqual(code, 1)
        self.assertFalse((self.dir / "s.qmd").exists())


class Launcher(Temporary):
    def test_runs_without_installing(self):
        r = subprocess.run([sys.executable, str(LAUNCHER), "lint", "--root", str(self.dir)],
                           capture_output=True, text=True, cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_unknown_command(self):
        r = subprocess.run([sys.executable, str(LAUNCHER), "publish"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("invalid choice", r.stderr)


if __name__ == "__main__":
    unittest.main()
