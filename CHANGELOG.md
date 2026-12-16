# Changelog

One section per version, the most recent first. The section "Unreleased" collects the changes of the pull requests; it becomes a version when the tag is pushed. Version policy: [README](README.md#versions).

---

## Unreleased

### Added

- **License**: MIT ([`LICENSE`](LICENSE)).

---

## v0.1.0 — 2026-12-16

### Added

- **Design tokens in three layers** (`tokens.toml`): palette (light and dark), roles (the ideas), components (the parts of the pages), plus effects, fonts and sizes. Style of VitePress: Barlow and JuliaMono, soft tinted blocks, one brand colour.
- **`ocots-style build`**: checks the tokens and generates `quarto/_tokens.scss` (CSS variables and Sass maps) and `latex/ocots-tokens.tex` (LaTeX colours). A project may override some tokens (`--tokens`).
- **`ocots-style lint`**: no colour outside the tokens, in this repository and in the files a project names.
- **`ocots-style styleguide`**: a Quarto page showing every component and token in both themes.
- **Quarto theme** (`quarto/`): light and dark site themes, the components (boxes, drawers, tabs, code, badges, figures, controls, tooltips, review build), the pages of the site, the slides (reveal.js).
- **Assets** (`assets/`): light/dark switch and early scheme, folding, previews of cross-references on hover, the scheme of the slides, and `ocots-interactive.js` (controls, display of values, token colours) for the Observable JS figures.
- **LaTeX theme `tokens`** (`latex/ocots-theme-tokens.sty`) for `ocots-latex-template`: the PDF in the colours of the site.

Extracted from `oresearchlab/adjoint-method-unconstrained.dev` (step 6 of its proof of concept).
