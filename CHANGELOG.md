# Changelog

One section per version, the most recent first. The section "Unreleased" collects the changes of the pull requests; it becomes `## vX.Y.Z — YYYY-MM-DD` in the pull request that releases the version, and merging that pull request tags it. Version policy: [README](README.md#versions).

---

## v0.41.0 — 2027-01-02

### Fixed

- A reference into a PDF (`assets/ref-preview.html`, `quarto/_figures.scss`) has no preview, which said "Introuvable.": the link stays, followed by an arrow. Test: `tests/test_previews.py`.
- **Visible change**: the selector of the programming languages of a practical work (`quarto/_practical.scss`) stays at the top right; a long title wraps beside it instead of pushing it below. On a phone it stays under the title. Test: `tests/test_course_elements.py`.

## v0.40.1 — 2027-01-01

### Changed

- The check of the shared rules in CI runs `ocots/agent-rules/actions/check@v0.11.1`. No change of interface.

---

## v0.40.0 — 2027-01-01

### Changed

- **Visible change**: the default model of a site is `docs` (Barlow, tinted boxes, a rule above the sections) instead of `poly`. A project that wants the look of the PDF keeps it with `[style] model = "poly"` in its tokens. The models themselves do not change, and a reader's choice still wins. Test: `tests/test_models.py`.


---

## v0.39.0 — 2026-12-31

### Fixed

- **Visible change**: the outline "On this page" (`assets/toc-spy.html`, `quarto/ocots-site.scss`). A click on a link lands so that the rule above a section hides under the bar (`scroll-padding-top` is the height of the bar minus 1px; a level 3 or 4 section keeps `.75rem`), and, when the bar hides while the page goes down, the page goes further by the height of the bar. The section lit is the one clicked (the line that lights it follows the height of the bar, not its position), and the lists of the outline open for it, not for the previous one. Tests: `tests/test_assets.py`, `tests/test_anchors.py`.

---

## v0.38.0 — 2026-12-31

### Fixed

- **Visible change**: in the menu of a site, the title of a group that has no page no longer shows a hand under the pointer (Quarto put it on the whole container); the hand stays on the links. A part, which has a page, turns blue under the pointer like a chapter.

---

## v0.37.0 — 2026-12-31

### Changed

- **Visible change**: on a site, the title of a group of the menu that is inside another group (a part of a course, with doc-engine) is bold in the colour of the menu, not in ink. Test: `tests/test_wide_content.py`.


---

## v0.36.0 — 2026-12-31

### Added

- **Visible change** for a project that declares it: other colours of the boxes, that the reader of a site chooses in the window Appearance (tokens `[box-colours.<name>]`, `quarto/_box-colours.scss`, key `ocots-box-colours`). Without the tables, nothing changes. For ocourses/controle-optimal.dev. Test: `tests/test_box_colours.py`.

---

## v0.35.0 — 2026-12-31

### Added

- **Visible change**: on a site, the bibliography and the preview of a citation have a style: the title in bold, the authors and the publication quieter, a rule between the entries, and the entry that a link leads to marked. It styles the classes `ocots-bib-title`, `ocots-bib-authors` and `ocots-bib-details`, that doc-engine writes. Test: `tests/test_bibliography.py`.

---

## v0.34.0 — 2026-12-30

### Added

- **Visible change**: a button of the bar, beside the one that folds the menu, opens the table of contents of the course in a window over the page: the chapter of the page is marked and its sections are unfolded. A site without the page `sommaire.html` (doc-engine) has no button. The page itself has tighter lines. Test: `tests/test_contents.py`.

### Fixed

- **Visible change**: in a PDF, a statement or a definition that lacks at most two lines of room stays on its page, which is that much longer; it went to the next page and left a large blank. The boxes are still never split, except one longer than a page. The slides do not change. For ocourses/controle-optimal.dev. Test: `tests/test_latex_theme.py`.

---

## v0.33.0 — 2026-12-29

### Fixed

- Dark theme: the white under the label of a figure, which hides a line, is exactly the background of the page or of the card; it was a rectangle a little lighter. Two tokens, `figure-page-filter` and `figure-page-blend`; `figure-filter` stays for the lightbox, the activities and the slides. For ocourses/controle-optimal.dev#6. Test: `tests/test_figures.py`.

---

## v0.32.0 — 2026-12-29

### Changed

- **Visible change**: on the page "Activities", three cards on a line instead of two on a laptop, and never more on a large screen; their pictures are smaller. On a phone, still one. For ocourses/controle-optimal.dev#6. Test: `tests/test_activities.py`.

---

## v0.31.0 — 2026-12-29

### Added

- The height of a figure on a web slide: `.ocots-figure-sized` and `--figure-height`, a percentage of the height of the slide, written by doc-engine for `::: {include="fig:..." height="45%"}`. For ocourses/controle-optimal.dev#6. Test: `tests/test_figures.py`.
- An animated picture on a card of the home page: `.ocots-card-animation`, written by doc-engine for `picture = "fig:..."`. The animation takes the place of the still image once it is drawn, and its button works although the whole card is a link. For ocourses/controle-optimal.dev#6. Test: `tests/test_course_pages.py`.

### Fixed

- **Visible change**: on the web slides, the opening of a chapter is in the middle of the slide, whatever its length. It had a fixed margin above, so that a long one went too low. For ocourses/controle-optimal.dev#6. Test: `tests/test_course_elements.py`.

---

## v0.30.0 — 2026-12-28

### Changed

- **Visible change**: a static figure is one and a half times larger on the site and on the web slides, and never wider than the text. The PDF does not change. New token: `figure-zoom`. For ocourses/controle-optimal.dev#5. Test: `tests/test_figures.py`.

### Fixed

- In the dark theme, a figure opened in the lightbox had black axes and texts on a dark background. It now has the same colours as in the page. New token: `figure-bg`. Test: `tests/test_figures.py`.
- On a phone, a numbered formula or a wide table widened the whole page. They now scroll in the column. Test: `tests/test_wide_content.py`, as for the three below.
- The text that follows a table no longer touches it.
- On a wide screen, an inline formula is no longer cut at the end of a line: it goes to the next line whole.
- The tables of the page of notations have the same columns.
- A separator of the menu (`text: "---"`), which stops the links "Next" and "Previous", draws no second rule between two groups.

---

## v0.29.1 — 2026-12-27

### Fixed

- With Quarto 1.11 the titles of the groups of the menu ("Lectures", "Tutorials"…) were hidden: Quarto now writes the title as a button with the class of the chevron, which the style hides. Nothing changes with Quarto 1.6. Test: `tests/test_course_pages.py`.

---

## v0.29.0 — 2026-12-27

For ocourses/demo-course.dev#273. Test: `tests/test_font_setting.py`, `tests/test_accessibility.py`.

### Added

- A setting **Font** in the window Appearance: the font of the model (the default, as before), Computer Modern, Barlow or Atkinson Hyperlegible. Kept by the browser (key `ocots-font`). New font of the tokens: `legible`.

### Changed

- **Visible change**: the text of the light theme is darker (`ink-1`, from `#3c3c43` to `#1b1b1f`), on the site and the slides, on the VitePress sites, and in the PDF for the colours taken from the text (emphasis, proofs). A link now stands out from the text around it (contrast 3.3 instead of 2.1). The dark theme does not change.

---

## v0.28.0 — 2026-12-27

For ocourses/demo-course.dev#187. Test: `tests/test_course_elements.py`.

### Added

- The styles that the demo course kept in its own sheets (`site-elements.scss`, `slides-elements.scss`, `proof-elements.scss`): the wide list of results of the search and its filter, the title of a practical work with the logos of its languages, the tables of the notations, and the recurring elements of the slides. A course that has these sheets removes them from its themes; until then, the rules are only written twice.

### Changed

- **Visible change**, for a project without `proof-elements.scss`: an open proof or solution has no rule on its left, on the site and on the slides. The indentation is enough. The PDF keeps its rule (token `proof-rule`).

---

## v0.27.0 — 2026-12-27

### Added

For ocourses/demo-course.dev#213. Test: `tests/test_discuss.py`.

- **Visible change**: a button "Suggest or report" on every page of a document with a public repository, and in the block "Explorer". Its window prepares an issue on GitHub with the version of the document and links to the statements ticked. It appears only if the engine of the courses writes its data in the page (ocots/doc-engine, `script#ocots-discuss`).

---

## v0.26.2 — 2026-12-26

### Fixed

For ocourses/demo-course.dev#177. Test: `tests/test_assets.py`.

- **Visible change**: in the window Appearance, the line that explains the model Poly (Notes in English) speaks of a printed document. It spoke of lecture notes, even on a site that is not a course.

---

## v0.26.1 — 2026-12-26

### Changed

For ocourses/demo-course.dev#177. Test: `tests/test_chrome.py`.

- The script of the bar is written in ten files, `assets/chrome/*.js`. `ocots-style build` assembles them into `assets/chrome.html`, which is no longer committed. A project loads the same file as before, byte for byte; it must run `build` before rendering, as it already does for the colours.

---

## v0.26.0 — 2026-12-26

### Added

For ocourses/demo-course.dev#200. Tests: `tests/test_accessibility.py`, `tests/test_figures.py`, `tests/test_tokens.py`.

- **Visible change**: a setting « Links » in the window Appearance underlines the links of the text (« Colour » by default). They are also underlined when the system asks for more contrast. The references keep their dotted rule.
- `curves` (`assets/ocots-interactive.js`), and the TikZ styles `ocots series 1` to `4` and `ocots series name`: several curves of a figure have each a colour, a line type and a name at the end, on the site and on paper.

### Changed

- **Visible change**: the four colours of the curves (`series-1` to `series-4`) are further apart, in light and in dark, for a reader who confuses some colours. Orange and blue have a contrast of 3 with a light page: right for a line or a mark, too low for text. The right answer of a quiz takes the new green.

---

## v0.25.1 — 2026-12-26

### Fixed

For ocourses/demo-course.dev#218. Test: `tests/test_reading.py`.

- **Visible change**: when the window Reading hides the proofs, the pill "Explorer" of a statement has a line of its own, under the statement; it covered the first line of the text that follows.

---

## v0.25.0 — 2026-12-26

### Added

For ocourses/demo-course.dev#218. Test: `tests/test_reading.py`.

- **Visible change**: on a chapter, a button of the bar opens the window Reading, which chooses what the page shows: complete, focused, results or custom, and the proofs folded, open or hidden. The numbers do not change. A dot on the button and a reminder at the bottom of the screen say that something is hidden, and « Show all » brings it back. A reference, an address or a search result that leads to a hidden block shows it. Without a choice of the reader, the page is as before.
- The outline and the button that expands or collapses every block ignore what is hidden.

---

## v0.24.0 — 2026-12-25

### Changed

For ocourses/demo-course.dev#217. Test: `tests/test_accessibility.py`.

- **Visible change**: the name of a button of the bar shows in a tooltip in the style of the site, under the mouse and at the keyboard focus, instead of the `title` of the browser.
- **Visible change**: in the window Appearance, a line explains the choice under the mouse or the focus, and the choices of width, bar, menu and boxes have a small drawing. The three sizes of the text have a sentence too. On a low screen the settings scroll, and the line and Reset stay visible.
- **Visible change**: on a phone, the window Appearance is at the bottom of the screen, with larger buttons; the bar stays in place while it is open.
- Closing a window of the bar with Escape or its cross gives the focus back to its button.

---

## v0.23.1 — 2026-12-24

### Fixed

- The window Appearance tells a screen reader the name of each setting and the choice made (`aria-pressed`); only its look said it, except for the models. The three sizes of the text, all written "A", have a name.

---

## v0.23.0 — 2026-12-23

### Fixed

For ocourses/demo-course.dev#164. Test: `tests/test_accessibility.py`.

- **Visible change**: in the dark theme, the muted grey (the outline "On this page", the small lines) is lighter: its contrast goes from 3.2 to at least 4.5 on every background it is used on.
- **Visible change**: in the light theme, the blue of the links is a little darker (`#0872b2`, was `#0a7fc6`; contrast on white 5.2, was 4.3), and so is the muted grey (`#6b6b70`, was `#929295`; 5.3, was 3.1). Both reach 4.5 on the grey of the menu too. The PDF, which takes the colours of the light theme, follows.
- **Visible change**: a link in the text of a page has a rule under the mouse or the keyboard focus. At rest its colour alone tells it from the text, by choice: the dotted rule stays the sign of a reference that opens a preview.
- **Visible change**: on a phone, the table of the page "Formalisation" scrolls instead of widening the page.
- The switch between light and dark tells a screen reader its name and whether it is on, and answers to the space bar.

---

## v0.22.0 — 2026-12-23

### Changed

- **Visible change**: the block "Explorer" of a statement and the making-of of a figure open in a window over the page, from a small pill with the sign of a window. Escape, the cross, a click beside it or Back close it, and the page is where it was left; a badge Lean opens the same window on its entry without moving the page. Beside a proof, the pill is at the end of the line of its title and the proof keeps its whole width (`.ocots-with-explorer`, written by doc-engine). Nothing to change in a project that loads `assets/explorer.html`; one that does not keeps its drawers, as does a reader without JavaScript. For ocourses/demo-course.dev#196. Test: `tests/test_window.py`.
- The block "Explorer" starts with the statement: `data-selected` is no longer read.

### Fixed

- The preview of a reference shows above a window; it would be hidden behind it.

---

## v0.21.0 — 2026-12-23

### Changed

- **Visible change**: on the home page of a course, the cards of the tutorials and practical works have the width of the one of their chapter; they were set in from it. For ocourses/demo-course.dev#165.

### Fixed

- **Visible change**: a link to an anchor (an entry of the index, a reference of the bibliography, a statement, a section) lands just under the bar at the top, pinned or not. The target was hidden under the bar, or above the window. The two shifts of Quarto, which would add to this one, are removed; going back no longer moves the page either. Test: `tests/test_anchors.py`.
- The search showed a line under its field before anything was typed: the borders of an empty list of results.

---

## v0.20.0 — 2026-12-23

### Changed

- **Visible change**: the cards of the home page of a course, as doc-engine writes them for ocourses/demo-course.dev#149: the picture of a chapter, what the page is for, the tutorials and practical works set in under their chapter. The whole card is a link. A site whose engine does not write them yet keeps its grid; only the card as a link is new there.

### Added

- The illustration of a course in the corner of its home page (`.ocots-illustration`), its abstract, and the space before the message to the readers, which touched the cards.
- `animation`, in `assets/ocots-interactive.js`: a figure that starts by itself, loops, and that the reader can pause, with the button, the visibility, the reduced motion and the change of theme handled once for every figure. Its style, and that of a table that fills in under it (`.ocots-animation-table`), in `quarto/_controls.scss`. For ocourses/demo-course.dev#139. Test: `tests/test_animation.py`.
- The questions of a chapter: `quarto/_quiz.scss`, and `assets/quiz.html`, which makes the choices answer; to add to `include-after-body`. Two roles, `right` and `wrong`. For ocourses/demo-course.dev#142. Test: `tests/test_quiz.py`.

---

## v0.19.0 — 2026-12-23

### Added

- The activities of a course: the cards in a chapter and on the page "Activities", the link on a slide (`quarto/_activities.scss`), the window that opens an activity over the page (`assets/activities.html`) and the module of the page of an activity (`assets/ocots-activity.js`: theme of the site, Escape). Contract in `tests/fixtures/activities.html`, the HTML of doc-engine v0.4.0. Nothing changes on a site without activities. For ocourses/demo-course.dev#141. Test: `tests/test_activities.py`.
- The effect `veil` (`--ocots-veil`), laid over the page behind a window.

---

## v0.18.0 — 2026-12-22

### Added

- The block "Explorer" under a statement: its proof, its models and its counter-models, each as a text and in Lean, with a menu and two tabs (`quarto/_explorer.scss`, `assets/explorer.html`, contract in `tests/fixtures/explorer.html`). Nothing changes on a site whose pages have no `details.ocots-explorer`. For ocourses/demo-course.dev#46. Test: `tests/test_explorer.py`.
- A Lean badge may be a link: it is underlined under the pointer.

---

## v0.17.0 — 2026-12-22

### Added

- **Visible change**, only on a site that states a license: a third line in the footer, « Contenu sous licence CC BY 4.0. » or "Content licensed under CC BY 4.0.", with a link to it, when the page has `<link rel="license" href="…" title="CC BY 4.0">` in its head. Without that element, nothing changes. For ocourses/demo-course.dev#106. Test: `TestLicense` (run by node).

---

## v0.16.0 — 2026-12-21

### Changed

- **Visible change**: the bar at the top reads [fold] [search] brand … tools: the search field stays in place whether the brand is in the bar (menu folded, phone) or in the menu. The brand of the bar has the mark of the menu (logo or monogram) before its title; when the title does not fit between the search field and the tools, only the mark is shown, and a site without a mark keeps its title (`ocotsBrandState`, `data-ocots-brand-state` = `full`, `compact`, `text`). The link keeps the title as its name. For ocourses/demo-course.dev#114, closes #47. Tests: `TestBrandInTheBar`, `TestBrandLayout`.
- **Visible change**: on a phone, the opened menu shows the brand at its top (it was hidden there). Test: `TestCoursePages.test_the_brand_leaves_the_bar_only_on_a_wide_screen_with_the_menu`, which asserted the former behaviour.

### Fixed

- **Visible change**: the button that folds the menu shows what a click does, a chevron to the left when the menu is open, to the right when it is folded, and says the state of the menu (`aria-expanded`, `aria-controls`). For ocourses/demo-course.dev#114. Test: `TestFoldButton` (the script in a fake DOM, run by node).
- **Visible change**: the menu on the left goes down to the bottom of the window when the bar at the top hides (Headroom writes `top: 0`; the height computed for a visible bar stopped it 64px short). For ocourses/demo-course.dev#110. Test: `TestFoldedMenu`.
- **Visible change**: the title of a closed proof (or solution) has the indentation of the open one: it no longer moves to the right at the first click. For ocourses/demo-course.dev#112. Test: `TestProofs`.

---

## v0.15.0 — 2026-12-21

### Changed

- **Visible change**: the title slide of the reveal.js slides is centred horizontally and vertically (title, short rule, subtitle and author), instead of aligned on the left and pushed down as a beamer title page. For ocourses/demo-course.dev#69. Test: `TestSlides.test_the_title_slide_is_centred`.

### Added

- Institutional logos on the title slide: a project may write `.ocots-title-logos` with `.ocots-title-logo` images; they form a centred horizontal row and stay on white paper in the dark theme too (new component token `logo-bg`, constant across themes). For ocourses/demo-course.dev#69. Tests: `TestSlides.test_the_title_logos_are_a_centred_row_on_paper`, `TestTokens.test_institution_logos_stay_on_paper_in_both_themes`.

---

## v0.14.0 — 2026-12-21

### Added

- The bar at the top in the window Appearance: « Top bar » (automatic, pinned), kept on the device (`ocots-navbar`, `data-ocots-navbar`), applied before the first paint and forgotten by Reset. The automatic bar hides on the way down as before; the pinned one stays visible, and the menu and the outline stay under it instead of rising while reading. Tests: `TestPinnedNavbar`.

---

## v0.13.0 — 2026-12-21

### Added

- The making-of of a figure: `details.ocots-making-of`, written by the engine of the courses after the caption, is a small pill at the bottom right of the figure, under its caption ("Behind the scenes"), which opens under it a panel on the background of the drawers: the experiment, the data (links, with their number of rows), the code that draws the figure. It is not opened by "Expand all" (not an `ocots-fold`). The HTML is a contract: `tests/fixtures/figure-making-of.html`. Shown in the style guide. For ocourses/demo-course.dev#63. Test: `tests/test_figures.py`.

### Fixed

- **Visible change**: inline code in a paragraph, a list item or a table cell takes the tokens `code-inline-bg` and `code-inline-text`, in the dark theme too: Quarto's `p code:not(.sourceCode)` (and `li`, `td`), more specific than `:not(pre) > code`, kept its light grey there (the names of the files in the making-of of a figure were in a light box). For ocourses/demo-course.dev#63. Test: `tests/test_code.py`.
- **Visible change**: the interactive version of a figure is centred, as the static one: Observable Plot's SVG is a block, which `text-align: center` left on the left; the row of its controls is centred too. For ocourses/demo-course.dev#63. Test: `tests/test_figures.py`.

---

## v0.12.0 — 2026-12-20

### Added

- The footer of a page, as in VitePress: how the site is made, then the copyright (year and author of the page), in French or English, under the text. Added by `chrome.html` unless Quarto's `page-footer` is there.
- `assets/toc-spy.html`: the outline on the right lights the section being read from a line under the bar at the top (Quarto's follow-up lit it late, and nothing at the top). Nothing is lit at the top of the page (as in VitePress), the last section is at the bottom of the page. To include after `chrome.html`.

### Changed

- **Visible change**: the menu is 272px (208px of text between two paddings of 32px, token `sidebar-padding`) instead of 300px; the wide one is 344px (normal + normal - narrow) instead of 380px; the narrow one and the one of a tablet are unchanged.
- **Visible change**: between the menu, the text and the outline there are 64px (tokens `gutter`, 96px from 1600px wide: `gutter-large`, 32px when the text takes the full width: `gutter-full`) instead of 1.5rem at least.
- **Visible change**: the brand at the top of the menu is centred, with 24px above it and 24px between it and the first rule of the menu.
- **Visible change**: the menu and the outline are fixed under the bar, so they stay in place down to the footer (Quarto's sticky ones rose with the content when the footer came); the footer covers the whole width, behind the menu.
- **Visible change**: in the outline, the section being read is in the ink and bold, the others in a muted grey (Quarto's rule made them all the same grey), the rule on the left is a soft grey (it was white in the dark theme) and the section being read has a brand mark on it.

---

## v0.11.0 — 2026-12-20

### Added

- A component for the status line of a work (`div.ocots-status` before the abstract: version, conventions followed): a small pill with a soft background and a divider border, from the tokens `status-text`, `status-bg` and `status-border` (also colours of the LaTeX theme, for the small centred paragraph under `\maketitle`). The status of the home page of a course, with its version pill, keeps its style. Shown in the style guide. For ocots/design-tokens#14. Test: `tests/test_status.py`.

---

## v0.10.0 — 2026-12-20

### Fixed

- On a phone (below 992px) the previous and next cards keep their top padding: Quarto's `#quarto-content > * { padding-top: 0 }` was more specific than the rule of `nav.page-navigation`. For ocourses/demo-course.dev#62. Test: `tests/test_page_navigation.py`.

### Changed

- **Visible change**: in the LaTeX theme `tokens`, the title page of the slides (`titlebox-back`, `titlebox-frame`) is in the accent colour (`ocots-slide-title`, indigo) instead of the ink, as in the `ocots` theme; the titles of the slides stay in the ink of the headings. For ocourses/demo-course.dev#78. Test: `tests/test_latex_theme.py`.

---

## v0.9.0 — 2026-12-20

### Added

- A reference that opens a preview (`a.ocots-ref`) is underlined by a discreet dotted line in the colour of the link (token `ref-underline`, `brand` by default), so that the reader knows a preview exists. The other links stay without an underline, and `.ocots-ref-omitted` (a statement absent from the version) keeps its grey dotted line. Tests: `tests/test_refs.py`.
- The width of the menu on the left in the window Appearance: « Width of the menu » (narrow, normal, wide), kept on the device (`ocots-menu`, `data-ocots-menu`), applied before the first paint, forgotten by Reset; the text in the middle adjusts. Shown only on a page with a menu. Sizes `sidebar-width-narrow` (200px) and `sidebar-width-wide` (380px). Tests: `TestMenuWidth`.

### Changed

- **Visible change**: on a tablet (992 to 1199 px) the menu is narrower by default, `sidebar-width-tablet` (220px) instead of `sidebar-width` (300px). For ocourses/demo-course.dev#58.

---

## v0.8.1 — 2026-12-20

### Changed

- **README**: it describes the bar as it is since v0.5.0 (the search after the title, the menus of the versions and the languages, the button that expands or collapses, the palette, GitHub last), the brand at the top of the menu and its monogram, the window Appearance and the keys it keeps, previous and next with the contract `script#ocots-page-titles`, the pages of a course and the switch 16:9 / 4:3 of the slides. It described the bar of v0.4.

---

## v0.8.0 — 2026-12-20

### Added

- The models of the site (`[models]`, `[style] model`): `poly` (the default: the serif text of the PDF, ruled boxes, no rule above the sections), `docs` (Barlow and a rule above the sections, as up to v0.7.0, with tinted boxes) and `sobre` (Barlow, no boxes, a wider line height). A model chooses the font, the form of the boxes, the rule above the sections and the line height of the text; the reader's choice of model is written on `<html data-ocots-model>`, a form of the boxes chosen by the reader still wins. `[fonts] serif` and `serif-url` (Computer Modern Serif, pinned). Tests: `tests/test_models.py`.

- The model in the window Appearance: one preview per model of the project (a sample of its font, a box of its form), in French or in English; choosing the author's model stores nothing, so that the reader follows the author. Kept on the device (`ocots-model`) and applied before the first paint (`color-scheme.html`); Reset forgets it. The default of « Boxes » is now the form of the model. Tests: `TestModelSetting`.

### Changed

- The site no longer takes `[style] box-form`: its boxes take the form of its model (by default `poly`, `bracket`: unchanged). The slides and the PDF keep `[style] box-form`. **Visible change**: with the default model, the text of the site is in a serif font and the sections have no rule above them. The site as it was: the model `docs` with `[models.docs] box-form = "bracket"`.

---

## v0.7.0 — 2026-12-19

### Added

- **Previous and next, with the full title of the page** (`assets/chrome.html`): when a page holds the full titles of the pages of its site (a JSON object, page → title, in `script#ocots-page-titles`, written by the engine of the courses), the cards at the bottom of the page show them (« TP 1 · Suites réelles en Julia ») instead of the text of the menu (« TP 1 »). Without it, nothing changes. The format is an example in `tests/fixtures/page-titles.html`, checked by `tests/test_page_navigation.py`.
- **The brand at the top of the menu** (`assets/chrome.html`, `ocots-site.scss`): the title of the site, with its logo (Quarto's `navbar: logo`), goes to the top of the menu on the left, as on control-toolbox.org, and leads home; a site without a logo gets a monogram, the initials of its title (`ocotsMonogram`: « Suites réelles » gives « SR »), in the colour of the links. On a wide screen the bar no longer shows the title, unless the menu is folded; on a phone the bar keeps it.
- **The version of a course in a pill** (`ocots-site.scss`): on the home page, `.ocots-status` (the line under the title, in grey) and `.ocots-version` (the version, bordered, in a pill).
- **Previous and next, with the full title of the page** (`assets/chrome.html`): when a page holds the full titles of the pages of its site (a JSON object, page → title, in `script#ocots-page-titles`, written by the engine of the courses), the cards at the bottom of the page show them (« TP 1 · Suites réelles en Julia ») instead of the text of the menu (« TP 1 »); they are put once the page is read, and a link is compared to the pages as an address resolved from the page (Quarto makes the links absolute). Without the titles, nothing changes. The format is an example in `tests/fixtures/page-titles.html`, checked by `tests/test_page_navigation.py`.

---

## v0.6.0 — 2026-12-19

### Added

- **The pages of a course** (`ocots-site.scss`), for the classes written by the engine of the courses (ocourses):
  - the menu in groups: the title of a group in ink and bold, always open (no chevron, the title does not fold it; the title of a part keeps its link), a thin rule between groups;
  - the trail above the title (Quarto's breadcrumbs) hidden on a wide screen, where the menu says it;
  - the title of a page in two steps: `.ocots-kicker` (« Chapitre 1 » in small, muted) above `h1.ocots-page-title`;
  - the home page: `.ocots-actions` and `.ocots-button` (pill buttons, the filled one in the colour of the links), `.ocots-also`, `.ocots-cards` and `.ocots-card` (bordered, the border in the colour of the links on hover), `.ocots-card-title`, `.ocots-card-links`;
  - the buttons of a practical work, `.ocots-tp-links`.
- **Tests** (`tests/test_course_pages.py`): every class of the engine has a rule; a group of the menu stays open; the trail is hidden over Bootstrap's `d-lg-block`; the buttons take the colours of the tokens.

---

## v0.5.0 — 2026-12-19

### Changed

- **Headings**: the number of a heading has the ink of its title (`heading-number` is `text-1`, it was `brand`), as in the PDF; on the site and the slides. A section heading has one rule, above it (Quarto added one below).
- **Links**: no underline on hover, only the colour changes; the focus ring shows from the keyboard only (`:focus-visible`), in the colour of the links.
- **Proofs and drawers**: one marker, a small chevron after the title, for the proofs, the solutions and the code drawers (it was the browser's triangle). A closed proof is its title in italics, without a rule; an open proof or solution has the thin rule of the template (1px, it was 2px), and a proof ends with ∎.
- **Displayed formulas**: a formula wider than the column scrolls horizontally instead of being cut (on a phone).
- **The bar at the top** (`assets/chrome.html`): its texts follow the language of the page, French or English (they were in English only). The button that folds the menu has the icon of a panel. The search field (Quarto's `textbox` search) is a soft field after the title, with a placeholder; the formulas of the results are typeset, and the hovered result is tinted instead of filled. On the right: the languages of the page in a menu (the paragraph `p.ocots-lang` written by the filter moves there), one button that expands or collapses every foldable block and says which it will do (the toolbar written in the page is no longer shown), the palette, then the light/dark switch and GitHub last, with thin separators.
- **The window Appearance**, behind the palette, replaces the panel of settings: the size of the text (new, key `ocots-size`), the width of the text and the form of the boxes, with a note "Kept on this device" and a Reset button. The choice "Menu on the left" leaves it: the button of the bar does it.
- **Previous and next**: two cards at the bottom of the page, labelled in the language of the page.
- **Slides, the number**: a ring whose arc is the progress, with the number inside, as in the beamer template (it was a ring around "9 / 18", which overflowed). New tokens `slide-number-track` and `slide-controls`.
- **Slides, the title page**: as the title page of the beamer template, on the left, with a short rule in the accent colour; the author and the date in grey.
- **Slides, the controls**: the arrows and the menu button in grey.
- **The link to the slide**, on the site: a small screen in grey on the right of the title of a brick or of a figure, shown when the pointer is over it (always on a touch screen, and from the keyboard), instead of the word "transparent" on every brick. Its text stays for screen readers.
- **The preview of a cross-reference**: no badge nor link to the slide; a figure shows its static image only; never taller than 60% of the screen, and placed again once its content is loaded (the preview of a figure went off the top of the screen). "Not found" in the language of the page.

- **Release workflow**: it calls the shared action `ocots/agent-rules/actions/release@v0.2.0` instead of its own copy of the mechanism. The procedure does not change.

- **Comment**: the course sites kit is now `ocourses/site-kit` (it was `ocourses/ocots-site`).

- **Release workflow**: merging the pull request that turns "Unreleased" into `## vX.Y.Z — date` tags the version and creates its release; no tag pushed by hand.

- **Name**: the repository is now `ocots/design-tokens` (it was `ocots/ocots-style`; the old URL redirects). The README uses the new URL and the folder `design-tokens/` in its examples. The command `ocots-style`, the package `ocots_style` and the names `--ocots-*` and `ocots-*` stay (ocots/agent-rules#2).
- **Folder name**: the default `--assets` of `styleguide` and the paths in the messages of `lint` follow the name of this repository's folder in the project instead of assuming `ocots-style/`: a project may rename its submodule folder without passing new options.

### Added

- **Figures in the lightbox**: a SVG opened in Quarto's lightbox (class `lightbox`) takes the room of the screen instead of its compiled size.
- **Tests of the preview** (`tests/test_previews.py`).

- **Slides, 16:9 or 4:3**: a button at the bottom left (and the key R) switches the format; same slides, same height, so the same size of text. The project's format by default; the reader's choice is kept on the device (key `ocots-slides-ratio`).
- **Tests of the script of the slides** (`tests/test_slides_assets.py`): the ring reads the progress the script sets, the button is styled, both formats keep the height.

- **Tests of the scripts** (`tests/test_assets.py`): the texts of the bar exist in both languages, and the settings of the window are applied before the first paint.

- **Tests of the command line** (`tests/test_cli.py`): `build`, `lint` and `styleguide` through `main()` and the launcher, and the writing of the outputs (only what changed). `build` writes to a temporary directory in the tests.

---

## v0.4.2 — 2026-12-16

### Fixed

- **Hero**: the block is back to the page width (container 1152px, as the feature cards below; 1400px made it wider than the rest). Split text/image is 80/20 with a portrait and 100/0 without.

---

## v0.4.1 — 2026-12-16

### Changed

- **Hero**: the text (name, tagline) fills the 80% column instead of being capped at 576px; the container goes to 1400px (it was 1152px) and the title is 48px so the subtitle stays on one line.

---

## v0.4.0 — 2026-12-16

### Added

- **`--ocots-hero-image-size`**: size of the hero portrait (192px; the VitePress default, 320px, was too large) and the hero text takes 80% of the width (`!important`, the theme styles are scoped), with `object-fit: cover` so non-square portraits keep their proportions (it was about half with an image, two-thirds without).

### Changed

- **VitePress theme**: links between the personal sites open in the same tab, and same-site absolute links use the router (the three sites behave as one).
- **VitePress theme**: no external-link icon in the navigation bar and the feature cards; the icons remain in the page bodies.

---

## v0.3.0 — 2026-12-16

### Added

- **VitePress theme and navigation bar** (`vitepress/theme/`, `vitepress/nav.ts`), shared by the personal sites instead of being copied in each.

---

## v0.2.0 — 2026-12-16

### Added

- **License**: MIT ([`LICENSE`](LICENSE)).
- **Families of boxes** with the key colours of the `ocots` theme of the LaTeX template (indigo, terra, pine, plum, teal, ochre; roles `definition`, `theorem`, `proposition`, `conjecture`, `exercise`, `solution`, `remark`, and their tints), and **three forms** (`[style] box-form`: `bracket`, the default, `shaded`, `plain`), followed by the site, the slides and the PDF.
- **The bar at the top** (`assets/chrome.html`), as on control-toolbox.org: fold the menu on the left, settings of the page (width of the text, form of the boxes, menu folded), versions read from `versions.js` (as Documenter). Page on three columns, menu 300px wide (`sidebar-width`, `toc-width`, `content-width-wide`, `navbar-height`).
- **Slides at the size of beamer**: 24px for 1280×720, the context above the title (`.ocots-slide-crumb`), the title on a rule in the accent colour (`slide-title`…), the number in a ring.
- **VitePress output**: `vitepress/ocots-tokens.css`, the variables of VitePress and every token, light and dark.

### Changed

- The boxes are drawn as the `ocots` theme (form `bracket`) instead of soft tinted blocks; the LaTeX theme `tokens` follows the form of the tokens.

### Removed

- Roles `statement`, `statement-soft` and components `box-statement-*`, `box-definition-bg`, `box-definition-title`, `box-remark-bg`, `box-remark-title` (replaced by `box-<family>` and `box-<family>-soft`); palette entries `green-1`, `green-soft`.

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
