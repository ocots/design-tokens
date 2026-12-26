"""Style linter: the colours live in the tokens, and nowhere else.

Checks the files of this repository (quarto/, assets/, latex/) and those a project names:
  - no literal colour (#rgb, #rrggbb, rgb(), rgba(), hsl()) in the web files (styles,
    scripts, HTML, filters, interactive figures); no xcolor name (red, blue!70!black...) and
    no literal colour in the LaTeX files;
  - every CSS variable --ocots-... and every LaTeX colour ocots-... that is used is a token.
Files generated from the tokens (first line containing MARK) are skipped, and so is
assets/chrome.html: its sources (assets/chrome/) are read instead.
"""

from __future__ import annotations

import re
from pathlib import Path

from .chrome import OUT as CHROME
from .tokens import HOME, MARK, Tokens

# the files of this repository
OWN_WEB = ["quarto/*.scss", "assets/*.html", "assets/*.js", "assets/chrome/*.js"]
OWN_TEX = ["latex/*.sty"]

LITERAL = re.compile(r"(?<![\w&])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b|\b(?:rgba?|hsla?)\(")
CSS_VAR = re.compile(r"--ocots-[a-z0-9-]+")
TEX_COLOUR = re.compile(r"(?<![\w@-])ocots-(?:p-|c-)?[a-z0-9-]+")
XCOLOR = re.compile(r"(?<![\w\\-])(?:red|green|blue|cyan|magenta|yellow|black|white|gray|"
                    r"grey|darkgray|lightgray|brown|lime|olive|orange|pink|purple|teal|"
                    r"violet)(?:![0-9]+(?:![a-z]+)?)?(?=[\s,\]}!])")
TEX_COMMENT = re.compile(r"(?<!\\)%.*$")
# the names of the template's colour keys (\ocotssetcolor{grey}{...}) are not colours
TEX_KEY = re.compile(r"\\ocotssetcolor\{[^}]*\}")
# ocots-... names in LaTeX that are not colours: packages, classes, template variables
NOT_COLOURS = ("ocots-theme", "ocots-paper", "ocots-tokens", "ocots-mode")


def files(root: Path, patterns: list[str]) -> list[Path]:
    found = sorted({p.resolve() for pat in patterns for p in Path(root).glob(pat) if p.is_file()})
    return [p for p in found if p != CHROME and MARK not in p.read_text().split("\n", 1)[0]]


def _name(path: Path, root: Path) -> str:
    for base, prefix in ((Path(root), ""), (HOME, HOME.name + "/")):
        try:
            return prefix + path.relative_to(base.resolve()).as_posix()
        except ValueError:
            pass
    return str(path)


def lint_web(tok: Tokens, paths: list[Path], root: Path) -> list[str]:
    css_names, faults = tok.css_names(), []
    for path in paths:
        rel = _name(path, root)
        for i, line in enumerate(path.read_text().splitlines(), 1):
            if LITERAL.search(line):
                faults.append(f"{rel}:{i}: a literal colour; use a token")
            for name in CSS_VAR.findall(line):
                prefix = name.endswith("-") and any(n.startswith(name) for n in css_names)
                if name not in css_names and not prefix:  # a prefix: a name built in code
                    faults.append(f"{rel}:{i}: {name} is not a token")
    return faults


def lint_tex(tok: Tokens, paths: list[Path], root: Path) -> list[str]:
    tex_names, faults = tok.tex_names(), []
    for path in paths:
        rel = _name(path, root)
        for i, line in enumerate(path.read_text().splitlines(), 1):
            code = TEX_KEY.sub("", TEX_COMMENT.sub("", line))
            if XCOLOR.search(code) or LITERAL.search(code):
                faults.append(f"{rel}:{i}: a colour of its own; use ocots-... (a token)")
            for name in TEX_COLOUR.findall(code):
                if name not in tex_names and not name.startswith(NOT_COLOURS):
                    faults.append(f"{rel}:{i}: {name} is not a colour of the tokens")
    return faults


def lint(tok: Tokens, root: Path = HOME, web=(), tex=()) -> list[str]:
    """The faults of this repository's files and of the project's (globs relative to root)."""
    web_files = list(dict.fromkeys(files(HOME, OWN_WEB) + files(root, list(web))))
    tex_files = list(dict.fromkeys(files(HOME, OWN_TEX) + files(root, list(tex))))
    return lint_web(tok, web_files, root) + lint_tex(tok, tex_files, root)
