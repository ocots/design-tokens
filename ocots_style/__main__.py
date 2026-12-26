"""Command line: ocots-style build | lint | styleguide (see the README).

    ocots-style build [--tokens FILE]...
        check the tokens, then write quarto/_tokens.scss, latex/ocots-tokens.tex and
        vitepress/ocots-tokens.css, and assemble assets/chrome.html from assets/chrome/*.js, in
        this repository (all ignored by git), when they change
    ocots-style lint [--tokens FILE]... [--root DIR] [--web GLOB]... [--tex GLOB]...
        check that no colour is written outside the tokens, in this repository and in the
        project's files (globs relative to --root, default the current directory)
    ocots-style styleguide OUT [--tokens FILE]... [--assets URL] [--note TEXT]
        write the style guide page (Quarto) to OUT; --assets is the URL of assets/ seen
        from the page

--tokens names a project file overriding some tokens; several are applied in order.
Exit status 1 on any fault, with every fault reported.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import chrome, lint, styleguide, tokens


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ocots-style")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "lint", "styleguide"):
        p = sub.add_parser(name)
        p.add_argument("--tokens", action="append", default=[], type=Path,
                       help="a file of tokens overriding the base ones (repeatable)")
        if name == "lint":
            p.add_argument("--root", type=Path, default=Path.cwd())
            p.add_argument("--web", action="append", default=[])
            p.add_argument("--tex", action="append", default=[])
        if name == "styleguide":
            p.add_argument("out", type=Path)
            p.add_argument("--assets", default=styleguide.ASSETS)
            p.add_argument("--note", default="")
    args = parser.parse_args(argv)

    try:
        tok = tokens.load(*args.tokens)
    except tokens.TokenError as e:
        for line in str(e).splitlines():
            print(f"error: tokens: {line}", file=sys.stderr)
        return 1
    if args.command == "build":
        for path in tokens.write(tok):
            print(f"tokens: {path.relative_to(tokens.HOME)}")
        for path in chrome.write():
            print(f"script: {path.relative_to(tokens.HOME)}")
    elif args.command == "lint":
        faults = lint.lint(tok, args.root, args.web, args.tex)
        for f in faults:
            print(f"error: style: {f}", file=sys.stderr)
        return 1 if faults else 0
    elif args.command == "styleguide":
        if styleguide.write(tok, args.out, args.assets, args.note):
            print(f"style guide: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
