# Instructions for agents

Language of this repository: English. The class names `activite-*` are French: other repositories write them, renaming one breaks their pages.

The rules common to the author's repositories are in `rules/RULES.md` (submodule agent-rules): read them first.

- **Every colour, font and size is written once, in `tokens.toml`**: nowhere else, not even in a comment that would have to follow it. `bin/ocots-style lint` refuses a colour written elsewhere.
- **The generated files are not committed** (`quarto/_tokens.scss`, `latex/ocots-tokens.tex`, `vitepress/ocots-tokens.css`, `assets/chrome.html`): `bin/ocots-style build` writes them. The script of the bar is edited in `assets/chrome/`.
- **Before every push**: `python3 -m unittest discover -s tests -t .`, then `bin/ocots-style build && bin/ocots-style lint`.
- **A name is a contract**: a token, a class, a script of `assets/` is used by the engine, the courses, the articles and the documentations. Removing or renaming one is a major change, written in the CHANGELOG.
- What changes the look is seen before it is merged: captures, light and dark, in the pull request.
