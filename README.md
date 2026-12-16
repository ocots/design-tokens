# ocots-style

The design tokens and the styles shared by the ocots documents: the PDF (with [`ocots-latex-template`](https://github.com/ocots/ocots-latex-template)), the Quarto sites and slides, and their figures, static and interactive. The style follows VitePress, as DocumenterVitepress on [control-toolbox.org](https://control-toolbox.org/OptimalControl.jl/stable/). Every colour, font and size is written once, in [`tokens.toml`](tokens.toml).

Python 3.11 or later, standard library only.

## The tokens

Three layers, each naming an entry of the layer above:

| layer | what it says | example | CSS variable | LaTeX colour |
|---|---|---|---|---|
| palette | the colours, light and dark | `blue-1 = "#0a7fc6"` | `--ocots-p-blue-1` | `ocots-p-blue-1` |
| roles | the ideas: what a colour means | `brand = "blue-1"` | `--ocots-c-brand` | `ocots-c-brand` |
| components | the parts of the pages | `button-bg = "brand"` | `--ocots-button-bg` | `ocots-button-bg` |

The dark theme is only another palette: `[palette.dark]` has the same names. A colour `"#rrggbb/a"` is a tint, drawn over the background. Besides the colours: `[effects.light]` and `[effects.dark]` (non-colour values that depend on the theme), `[fonts]` and `[sizes]`.

- **A shade**: one line of the palette. **The colour of an idea**: one line of `[roles]`. **The colour of one part**: one line of `[components]` (add a role first if no idea fits).
- **A project's own style**: a file of the same form, passed with `--tokens`, whose entries replace those of the same name (several files apply in order). The base tokens must use every colour and role; an override may leave some unused.

## The command

```bash
bin/ocots-style build [--tokens FILE]...
bin/ocots-style lint [--tokens FILE]... [--root DIR] [--web GLOB]... [--tex GLOB]...
bin/ocots-style styleguide OUT [--tokens FILE]... [--assets URL] [--note TEXT]
```

- `build` checks the tokens (every fault at once: a theme missing a name, a role outside the palette, a component naming a colour instead of a role, an unused entry, a malformed colour) and writes, when they change, `quarto/_tokens.scss` (mixins `ocots-palette-light`, `ocots-palette-dark`, `ocots-tokens`; Sass maps `$ocots-light`, `$ocots-dark`) and `latex/ocots-tokens.tex` (`\definecolor` and `\colorlet`, light theme, tints mixed over the background). Both are generated in this repository and ignored by git.
- `lint` checks that no colour is written outside the tokens: no `#hex`, `rgb(` or `hsl(` in the web files, no xcolor name in the LaTeX files, and every `--ocots-*` or `ocots-*` colour used is a token. It always checks this repository's files, and the project's files named by the globs (relative to `--root`).
- `styleguide` writes a Quarto page showing every component in both themes side by side, and every token with its colour in both themes. `--assets` is the URL of `assets/` seen from the page.

## In a Quarto project

As a submodule pinned on a tag, inside the Quarto project so that Quarto serves its assets:

```bash
git submodule add https://github.com/ocots/ocots-style render/ocots-style
git -C render/ocots-style checkout vX.Y.Z
```

The build runs `render/ocots-style/bin/ocots-style build` (and `lint` on the project's files) before rendering. Then, in `_quarto.yml`:

```yaml
project:
  resources: [/ocots-style/assets/*.js]
format:
  html:
    theme:
      light: [cosmo, ocots-style/quarto/ocots-light.scss, ocots-style/quarto/ocots.scss, ocots-style/quarto/ocots-site.scss]
      dark: [cosmo, ocots-style/quarto/ocots-dark.scss, ocots-style/quarto/ocots.scss, ocots-style/quarto/ocots-site.scss]
    include-in-header: ocots-style/assets/color-scheme.html
    include-after-body: [ocots-style/assets/fold.html, ocots-style/assets/color-switch.html, ocots-style/assets/ref-preview.html]
  revealjs:
    theme: [default, ocots-style/quarto/ocots-slides.scss, ocots-style/quarto/ocots.scss]
    include-in-header: ocots-style/assets/slides-scheme.html
```

The styles apply to the HTML of the ocots components, which the project's filters write: boxes `.ocots-box` with a `.ocots-box-title` (`.ocots-box-name`, `.ocots-box-actions`) and a `.ocots-box-body`, a class per kind (`.ocots-theorem`, `.ocots-definition`, `.ocots-remark`…); drawers `details.ocots-fold` (`.ocots-proof`, `.ocots-code`); cross-references `a.ocots-ref`; badges `.ocots-lean-badge`; the review build `.ocots-rv-*`. The style guide shows each of them.

## Interactive figures

`assets/ocots-interactive.js`, an ES module for Observable JS:

```js
import { range, format, colours, scheme } from "./ocots-style/assets/ocots-interactive.js"
viewof u = range([0, 1], { step: 0.05, value: 0, label: tex`u`, play: true })
```

- `range([min, max], {step, value, label, digits, unit, play, interval})`: label, slider, number field with step buttons, unit, play/pause (the value runs back and forth) and reset;
- `format(value, digits)`: `digits` significant digits (3 by default), a true minus sign;
- `colours(...roles)`: the colours of roles, read from the page (`colours("series-1", "series-ink")`);
- `scheme()`: `"light"` or `"dark"`, updated when the reader switches; a cell that reads it redraws.

## In LaTeX

`latex/ocots-theme-tokens.sty` is a theme of `ocots-latex-template`, selected with `\usepackage[theme=tokens]{ocots}`: shaded boxes in the colours of the site, statements and definitions never split across pages, proofs with a thin rule. Put `latex/` on `TEXINPUTS`; figures may `\input{ocots-tokens.tex}` and draw with the roles (`ocots-c-series-1`…).

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

The CI runs them, then `build` and `lint` on this repository.

## Versions

[SemVer](https://semver.org/). The public interface: the names of the tokens (CSS variables and LaTeX colours), the command, the HTML classes the styles apply to, the paths of the files a project includes, and the functions of `ocots-interactive.js`.

| | what raises it |
|---|---|
| **major** | a name, class, path or function removed or renamed |
| **minor** | something added; a change of look on purpose |
| **patch** | a fix that changes no interface |

A project pins a tag. To publish a version: the section "Unreleased" of [`CHANGELOG.md`](CHANGELOG.md) becomes `## vX.Y.Z — date`, then `git tag -a vX.Y.Z` and `git push origin vX.Y.Z`; the CI creates the release with that section as notes.

## License

[MIT](LICENSE).
