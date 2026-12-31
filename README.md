# design-tokens

The design tokens and the styles shared by the ocots documents: the PDF (with [`latex-template`](https://github.com/ocots/latex-template)), the Quarto sites and slides (articles, courses), the VitePress sites (documentations of code, the home page), and their figures, static and interactive. Two engines, one style: Quarto for what has theorems, references and a PDF from the same source; VitePress for the documentations of Julia code (DocumenterVitepress, as on [control-toolbox.org](https://control-toolbox.org/OptimalControl.jl/stable/)). The pages follow VitePress; the mathematical boxes follow the `ocots` theme of the LaTeX template. Every colour, font and size is written once, in [`tokens.toml`](tokens.toml).

Python 3.11 or later, standard library only.

## The tokens

Three layers, each naming an entry of the layer above:

| layer | what it says | example | CSS variable | LaTeX colour |
|---|---|---|---|---|
| palette | the colours, light and dark | `blue-1 = "#0872b2"` | `--ocots-p-blue-1` | `ocots-p-blue-1` |
| roles | the ideas: what a colour means | `brand = "blue-1"` | `--ocots-c-brand` | `ocots-c-brand` |
| components | the parts of the pages | `button-bg = "brand"` | `--ocots-button-bg` | `ocots-button-bg` |

The dark theme is only another palette: `[palette.dark]` has the same names. A colour `"#rrggbb/a"` is a tint, drawn over the background. Besides the colours: `[effects.light]` and `[effects.dark]` (non-colour values that depend on the theme), `[fonts]`, `[sizes]` and `[style]`, the choices of drawing.

### The boxes

Each family of boxes has the key colour of the `ocots` theme of the LaTeX template: definitions indigo, theorems terra, propositions, corollaries and lemmas pine, conjectures plum, exercises and examples teal, solutions ochre, remarks and assumptions grey (roles `definition`, `theorem`…, and their tint `definition-soft`…). `[style] box-form` chooses how they are drawn, as `boxform=` in the template:

| `box-form` | look |
|---|---|
| `bracket` (default) | a rule on the left and below, no background; remarks, assumptions, lemmas and examples have the left rule only |
| `shaded` | a tint, no rule (the custom blocks of VitePress) |
| `plain` | no rule, no tint, titles in the text colour |

The slides and the PDF (theme `tokens`) follow this choice; the site takes the form of its model.

**The models of the site.** A model is a named set of choices for the text of the pages, in `[models.<name>]`: the font of the text (`font`, a font of `[fonts]`), the form of the boxes (`box-form`), a rule above the sections or none (`heading-rule`), the line height (`line-height`). The bar, the menu, the colours and the code do not change. `[style] model` is the default of the project; the reader may choose another in the settings of the page, and a form of the boxes chosen there wins over the model's.

| model | font | boxes | headings | line height |
|---|---|---|---|---|
| `poly` (default) | `serif`: Latin Modern, else Computer Modern Serif (as the PDF) | `bracket` | no rule | 1.6 |
| `docs` | `base`: Barlow | `shaded` | a rule above the sections | 1.7 |
| `sobre` | `base`: Barlow | `plain` | no rule | 1.8 |

A project overrides one choice of a model with `[models.<name>]` in its file (the other choices are kept), and chooses its model with `[style] model`.

- **A shade**: one line of the palette. **The colour of an idea**: one line of `[roles]`. **The colour of one part**: one line of `[components]` (add a role first if no idea fits).
- **A project's own style**: a file of the same form, passed with `--tokens`, whose entries replace those of the same name (several files apply in order). The base tokens must use every colour and role; an override may leave some unused.

## The command

The repository was named `ocots-style` until v0.4.2; the command, the Python package `ocots_style` and the names `--ocots-*` and `ocots-*` keep the prefix `ocots`, which names the style, not the repository.

```bash
bin/ocots-style build [--tokens FILE]...
bin/ocots-style lint [--tokens FILE]... [--root DIR] [--web GLOB]... [--tex GLOB]...
bin/ocots-style styleguide OUT [--tokens FILE]... [--assets URL] [--note TEXT]
```

- `build` checks the tokens (every fault at once: a theme missing a name, a role outside the palette, a component naming a colour instead of a role, an unused entry, a malformed colour) and writes, when they change, `quarto/_tokens.scss` (mixins `ocots-palette-light`, `ocots-palette-dark`, `ocots-tokens`; Sass maps `$ocots-light`, `$ocots-dark`) and `latex/ocots-tokens.tex` (`\definecolor` and `\colorlet`, light theme, tints mixed over the background; `\ocotstokenboxform`) and `vitepress/ocots-tokens.css` (the variables of VitePress from the roles, and every token as `--ocots-*`, light and dark). It also assembles `assets/chrome.html` from `assets/chrome/*.js`. They are generated in this repository and ignored by git.
- `lint` checks that no colour is written outside the tokens: no `#hex`, `rgb(` or `hsl(` in the web files, no xcolor name in the LaTeX files, and every `--ocots-*` or `ocots-*` colour used is a token. It always checks this repository's files, and the project's files named by the globs (relative to `--root`).
- `styleguide` writes a Quarto page showing every component in both themes side by side, and every token with its colour in both themes. `--assets` is the URL of `assets/` seen from the page; by default `./<folder>/assets`, where `<folder>` is the name of this repository's folder in the project (`design-tokens/`, or `ocots-style/` in a project that has not renamed it).

## In a Quarto project

As a submodule pinned on a tag, inside the Quarto project so that Quarto serves its assets:

```bash
git submodule add https://github.com/ocots/design-tokens render/design-tokens
git -C render/design-tokens checkout vX.Y.Z
```

The build runs `render/design-tokens/bin/ocots-style build` (and `lint` on the project's files) before rendering. Then, in `_quarto.yml`:

```yaml
project:
  resources: [/design-tokens/assets/*.js]
format:
  html:
    theme:
      light: [cosmo, design-tokens/quarto/ocots-light.scss, design-tokens/quarto/ocots.scss, design-tokens/quarto/ocots-site.scss]
      dark: [cosmo, design-tokens/quarto/ocots-dark.scss, design-tokens/quarto/ocots.scss, design-tokens/quarto/ocots-site.scss]
    include-in-header: design-tokens/assets/color-scheme.html
    include-after-body: [design-tokens/assets/fold.html, design-tokens/assets/color-switch.html, design-tokens/assets/ref-preview.html, design-tokens/assets/chrome.html]
  revealjs:
    width: 1280
    height: 720
    theme: [default, design-tokens/quarto/ocots-slides.scss, design-tokens/quarto/ocots.scss]
    include-in-header: design-tokens/assets/slides-scheme.html
```

### The bar and the menu

With a `website.navbar` (`search: true`, a GitHub tool) and a docked sidebar, `assets/chrome.html` arranges the bar as on the documentations of control-toolbox.org. Its texts follow the language of the page (`<html lang>`), French or English. `ocots-style build` assembles this file from `assets/chrome/*.js`, put end to end in the order of their names; from `20-common.js` on, they are the parts of one function: a part does not run alone, and the order matters.

- **On the left**: a button with the icon of a panel, which folds the menu on the left; then, when the menu has the page `sommaire.html` (doc-engine writes it), one that opens the **table of contents** of the course in a window, with the chapter of the page marked and its sections unfolded (Ctrl/Cmd + click opens the page itself); then the search field, a soft field with a placeholder, whose results have their formulas typeset.
- **On the right**, in this order: the versions of the site, when it is published in versions; the languages of the page, in a menu (the paragraph `p.ocots-lang` written by the project's filter moves there); one button that expands or collapses every foldable block and says which it will do; the palette, which opens the window **Appearance**; on a chapter, the open book, which opens the window **Reading**; then the light/dark switch, and GitHub last, with thin separators. The name of a button shows in a tooltip in the style of the previews of references, under the mouse and at the keyboard focus (tippy, which Quarto loads; without it, the `title` of the browser).
- **The brand** (the title of the site, with its logo, Quarto's `navbar: logo`) is at the top of the menu on the left and leads home. A site without a logo gets a monogram, the initials of its title in the colour of the links (« Suites réelles » gives « SR »). On a wide screen the bar shows the title only when the menu is folded; on a phone it keeps it.

**Other colours of the boxes.** A project may offer its readers other colours, in its own tokens. `[roles]` gives the default, of the site and of the PDF; each table `[box-colours.<name>]` is a choice of the window Appearance, with a `label`, an optional `hint` and the roles that take another colour of the palette (the tint `<colour>-soft` follows). The table `[box-colours.default]`, a `label` and an optional `hint` without roles, names the default, else called « Default ». This repository declares none, so that the window has no such setting.

```toml
[box-colours.violet]
label = "Violet"
proposition = "plum"
```

**The window Appearance** holds the settings of the reader: the model (one preview per model of the project, see above), the font of the text (the model's, Computer Modern, Barlow or Atkinson Hyperlegible, which wins over the model's), the size of the text (small, normal, large), its width (normal, wide, full), the bar at the top (automatic or pinned), the width of the menu on the left (narrow, normal, wide), the form of the boxes, their colours when the project offers some (below) and the links of the text (colour, or underlined, as they also are when the system asks for more contrast; the references keep their dotted rule), with a note « Kept on this device » and a Reset button. The choices have a small drawing, and a line at the bottom explains the one under the mouse or the focus, else the last one made; the title of a setting explains the setting. On a phone the window is at the bottom of the screen, so that the text above shows what a choice does. Each setting is kept by the browser (keys `ocots-model`, `ocots-font`, `ocots-size`, `ocots-layout`, `ocots-navbar`, `ocots-menu`, `ocots-boxes`, `ocots-links`, `ocots-box-colours`; the menu folded: `ocots-sidebar`; light or dark: `ocots-color-scheme`), written on `<html>` as `data-ocots-*` and applied before the first paint (`color-scheme.html`). Choosing the author's model stores nothing, so that the reader follows the author. The automatic bar hides on the way down and returns on the way up; the pinned one stays visible, and the menu and the outline stay under it while reading.

**The window Reading** says what the page of a chapter shows (a page whose title is `chap:...`; elsewhere there is no button and nothing is hidden). The mode is complete, focused (without the activities, Lean, Explorer and the making-of), results (only the titles, definitions, statements and proofs) or custom, which starts from the current mode: ticking or clearing the box of a kind of block goes to it. The proofs have a setting of their own: folded (as the page has them), open or hidden; it leaves the solutions of the exercises alone. The numbers do not change; a section left without content loses its title and its entry in the outline. As long as something is hidden, the button has a dot and a reminder at the bottom of the screen says so, with « Show all ». A reference, an address or a search result that leads to a hidden block shows this block, until the page is left or a setting changes. The settings are kept by the browser (keys `ocots-reading`, `ocots-reading-hidden`, `ocots-proofs`) and applied before the first paint, as `data-ocots-reading`, `data-ocots-hide` and `data-ocots-proofs` on `<html>`; an unknown value shows the whole page. The style hides (`quarto/_reading.scss`): each kind is recognised by its class (`ocots-example`, `ocots-remark`, `ocots-figure`, `ocots-quiz`, `activite-bloc`, `ocots-exercise`, `ocots-explorer`, `ocots-making-of`...), and the running text is the rest, so a new class of block has to be added there.

**The page** has three columns: the menu (`sidebar-width`: 208px of text between two `sidebar-padding`; narrower on a tablet: `sidebar-width-tablet`; the reader's choices: `sidebar-width-narrow` and `sidebar-width-wide`) and the outline (`toc-width`) at the edges, the text centred between them, at least `gutter` (`gutter-large`, `gutter-full`) away from each. At the bottom, previous and next are two cards. When the page holds the full titles of the pages of its site, the cards show them (« TP 1 · Suites réelles en Julia ») instead of the text of the menu (« TP 1 »): a JSON object, page → title, in

```html
<script type="application/json" id="ocots-page-titles">{"tp-1.html": "TP 1 · Suites réelles en Julia"}</script>
```

written by the engine of the courses in every page. This is a contract: its format is the example `tests/fixtures/page-titles.html`, checked by `tests/test_page_navigation.py`. Without it, nothing changes.

**The versions**: a site published in folders of gh-pages (`v0.1.0/`, `stable/`, `dev/`), with `versions.js` at the root, as Documenter writes it (`var DOC_VERSIONS = [...]`, newest first); without it (a local build), no menu.

**The pages of a course** (`ocots-site.scss`) have styles for the classes the engine of the courses writes: the menu in groups, always open; the title of a page in two steps (`.ocots-kicker` above `h1.ocots-page-title`); the home page (`.ocots-status`, the version in a pill `.ocots-version`, `.ocots-actions` and `.ocots-button`, `.ocots-cards` and `.ocots-card`); the title of a practical work (`.ocots-title-row`), with the logos of its programming languages on its right (`.ocots-tp-langs`, `a.ocots-proglang`), and its buttons (`.ocots-tp-links`); the filter above the results of the search (`.ocots-search-filter`); the tables of the notations (`.ocots-notations`). An SVG figure opened in Quarto's lightbox (class `lightbox`) takes the room of the screen. The making-of of a figure (`details.ocots-making-of` after its caption: a pill at the bottom right of the figure, under its caption, then a panel with `.ocots-making-of-part`, `.ocots-making-of-title`, `.ocots-making-of-data`) follows the HTML of `tests/fixtures/figure-making-of.html`.

### The slides

The slides take the sizes of the template's beamer slides: 24px for a slide of 1280×720. The project's filter may write the part or section in small above the title of a slide (`<span class="ocots-slide-crumb">` first in the `h2`). On the title slide, the project's title partial may write institutional logos as `<div class="ocots-title-logos"><img class="ocots-title-logo" …></div>`: they form a centred row and stay on white paper in the dark theme too.

The recurring elements of the slides of a course have a style too: the opening of a chapter (`.ocots-opening`), a time to work (`.ocots-invite-prompt`), a quick question (`.ocots-flash`) and its answer (`.ocots-answer`), the idea of a proof (`.ocots-idea`) and the link to the proof (`.ocots-proof-poly`), a special case (`.ocots-special-case`), what is beyond the course (`.ocots-bonus`, in the `h2`), and what the reader should be able to do (`.ocots-skills`).

A button at the bottom left (and the key R) switches between 16:9 and 4:3: the same slides at the same height, so the same size of text. The project's format is the default; the reader's choice is kept on the device (key `ocots-slides-ratio`).

### The components

The styles apply to the HTML of the ocots components, which the project's filters write: boxes `.ocots-box` with a `.ocots-box-title` (`.ocots-box-name`, `.ocots-box-actions`) and a `.ocots-box-body`, a class per kind (`.ocots-theorem`, `.ocots-definition`, `.ocots-remark`…); drawers `details.ocots-fold` (`.ocots-proof`, `.ocots-code`); the block "Explorer" under a statement, `details.ocots-explorer` (next paragraph); the cards of the activities (after it); cross-references `a.ocots-ref`; badges `.ocots-lean-badge`; the status line of a work `.ocots-status` (before the abstract); the review build `.ocots-rv-*`. The style guide shows each of them.

**What goes with the text opens in a window** (`quarto/_window.scss`, `assets/explorer.html`): the block "Explorer" of a statement and the making-of of a figure (`details.ocots-making-of`). The rule for the reader: a chevron unfolds in the page, the sign of a window opens one over it. Escape, the cross, a click beside it and Back close it, and the page is where it was left. Without the script, both stay drawers in the page.

**"Suggest or report"** (`quarto/_discuss.scss`, `assets/explorer.html`) is a button on every page of a document with a public repository, under "On this page", or at the end of the text where that menu is not shown. Its window asks what the reader sends, an error or a question, and about which statements of the page; it then opens a prefilled issue on GitHub, which the reader completes and sends. Each statement has a link to the issues that name it. The block "Explorer" has the same button, with the statement already chosen. The engine of the courses writes what it needs in the page: this is a contract, `tests/fixtures/discuss.html`, checked by `tests/test_discuss.py`. Without it, there is no button.

**The block "Explorer"** (`quarto/_explorer.scss`) gathers under a statement its proof, its models and its counter-models, each as a text and in Lean. The project's filter writes the entries in sequence, with the HTML of `tests/fixtures/explorer.html`, checked by `tests/test_explorer.py`: this is a contract. It comes after the proof, in a `.ocots-with-explorer`: the button is then at the end of the line of the title of the proof, which keeps its width. The script makes of the entries a menu on the left (a dropdown in a narrow window) and two tabs, Text and Lean; the tab chosen stays when the entry changes. Without the script everything is readable in sequence. An entry (`.ocots-explorer-item`) has:

- `data-item`, its name: a badge `<a class="ocots-lean-badge" href="#<id of the block>" data-explorer-item="<name>">` opens the window on that entry, on the tab Lean;
- `data-group` and `data-menu` (optional), its group and its text in the menu, by default its `.ocots-explorer-name`;
- a `.ocots-explorer-text`, a `.ocots-explorer-lean`, or both: with one of them there are no tabs.

The window opens on the first entry, the statement, whose title it takes. A link to an anchor inside it opens it on the entry that holds it. To load the script, add `design-tokens/assets/explorer.html` to `include-after-body`.

**The activities** (`quarto/_activities.scss`, `assets/activities.html`, `assets/ocots-activity.js`) are interactive pages beside the site, which a course presents by cards: `a.activite` in a chapter, `section.activite-carte` on the page "Activities", and a link on a slide (`.ocots-activities`). The engine of the courses writes the HTML, with French class names; the contract is `tests/fixtures/activities.html`, checked by `tests/test_activities.py`.

- `assets/activities.html`, in `include-after-body`, opens an activity **over the page**, in a window that Escape, the cross and the browser's Back close; the address holds it (`?activite=<name>`), so that a link can open it. Ctrl/Cmd + click, a page without the script and a small screen lead to the page itself.
- `assets/ocots-activity.js`, a module for the page of the activity, which also loads `vitepress/ocots-tokens.css`: the page follows the theme chosen on the site, Escape closes the window, and `<html>` has the class `ocots-embedded` in the window (to hide its link back and keep the top right corner free: 7rem).

**The questions of a chapter** (`quarto/_quiz.scss`, `assets/quiz.html`): a question, its choices, and its answer in the same block. The engine of the courses writes the HTML of `tests/fixtures/quiz.html`, checked by `tests/test_quiz.py`: this is a contract. The choices are buttons, off until the script, in `include-after-body`, takes them over: one right choice (`data-several="false"`) answers at the click, several are ticked then checked. After an answer, the block says whether it is right, with a colour, a sign and a sentence that a screen reader reads, then the explanation of the choice (`.ocots-quiz-why`). Nothing is stored nor sent. Without the script, the choices are read and the answer unfolds.

## In a VitePress project

`ocots-style build` writes `vitepress/ocots-tokens.css` (the variables of VitePress from the roles, and every token as `--ocots-*`, light and dark). The theme and the navigation bar of the personal sites are here too: as a submodule pinned on a tag, `ocots-style build` before `vitepress dev` and `build`, then

```ts
// docs/.vitepress/theme/index.ts
export { default } from '../../../design-tokens/vitepress/theme'
```

```ts
// docs/.vitepress/config.mts
import { nav } from '../../design-tokens/vitepress/nav'
// locales: { root: { themeConfig: { nav: nav('en', 'courses') } }, fr: { themeConfig: { nav: nav('fr', 'courses') } } }
```

- `vitepress/theme/` imports the default theme, the generated tokens and `custom.css` (hero, cards, hover), which only use `var(--vp-*)`.
- `vitepress/theme/index.ts` also makes the personal sites behave as one: links to sister sites open in the same tab, and absolute links inside the same site use the router.
- `vitepress/nav.ts`: `nav(lang, self)` with `lang` in `'en' | 'fr'` and `self` in `'home' | 'courses' | 'research'`: the bar of ocots.github.io, ocourses.github.io and oresearchlab.github.io, with absolute links between the sites and relative links inside the current one.

A site that needs more imports the default theme itself and the generated `ocots-tokens.css` after it.

## Interactive figures

`assets/ocots-interactive.js`, an ES module for Observable JS:

```js
import { range, format, colours, scheme } from "./design-tokens/assets/ocots-interactive.js"
viewof u = range([0, 1], { step: 0.05, value: 0, label: tex`u`, play: true })
```

- `range([min, max], {step, value, label, digits, unit, play, interval})`: label, slider, number field with step buttons, unit, play/pause (the value runs back and forth) and reset;
- `format(value, digits)`: `digits` significant digits (3 by default), a true minus sign;
- `colours(...roles)`: the colours of roles, read from the page (`colours("series-1", "series-ink")`);
- `curves(Plot, [{name, data}, ...], {x, y})`: the marks of up to four curves, for `Plot.plot({marks: ...})`. A reader tells them apart without their colours: each has its colour, its line type (solid, long dashes, dots, dash-dot) and its name in ink at its end (leave room with `marginRight`). A reference (a limit, an index) stays a thin line. The colours of the curves are for lines and marks, not for text;
- `scheme()`: `"light"` or `"dark"`, updated when the reader switches; a cell that reads it redraws;
- `animation({duration, draw, still, label, rate})`: a figure that starts by itself and loops, with a pause button in its corner (a click on the figure does the same). `draw(t)` gives the picture at `t` seconds, or null when nothing has changed. It stops out of the screen and on a hidden slide; a reader who asked the system for less motion gets the picture at `still` (the last one by default) and may start it. `label` describes it for a screen reader.

## In LaTeX

`latex/ocots-theme-tokens.sty` is a theme of `latex-template`, selected with `\usepackage[theme=tokens]{ocots}`: the boxes of the site (key colours, form `box-form`), statements and definitions never split across pages (a page may be two lines longer to keep one), proofs with a thin rule. Put `latex/` on `TEXINPUTS`; figures may `\input{ocots-tokens.tex}` and draw with the roles (`ocots-c-series-1`…). Several curves have a style each, the same as on the site, and their names at their ends: `\addplot[ocots series 1] {...} node[ocots series name] {$u_n$};`, then `ocots series 2` to `4` (with `clip=false` or some room on the right of the axis).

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

A project pins a tag. To publish a version: the section "Unreleased" of [`CHANGELOG.md`](CHANGELOG.md) becomes `## vX.Y.Z — date`, in a pull request of its own; merging it tags the version and creates the release with that section as notes (`.github/workflows/release.yml`, which calls the shared action `ocots/agent-rules/actions/release`).

## License

[MIT](LICENSE).
