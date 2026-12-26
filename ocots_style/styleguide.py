"""The style guide: a Quarto page generated from the tokens.

Every component of the pages, light and dark side by side, then every token (components,
roles, palette) with its colour in both themes, so that an author can review the whole
style on one page. The samples reproduce the HTML of the ocots components (quarto/); the
interactive control is the real one (assets/ocots-interactive.js).
"""

from __future__ import annotations

import html
from pathlib import Path

from .tokens import HOME, MARK, Tokens


def swatch(var: str) -> str:
    return f'<span class="ocots-swatch" style="background: var({var})"></span>'


def table(title: str, rows: list[tuple[str, str, str]]) -> list[str]:
    """rows: (name, what it refers to, CSS variable)."""
    out = [f"## {title}", "", '<table class="ocots-tokens">',
           "<tr><th>token</th><th>refers to</th><th>light</th><th>dark</th></tr>"]
    for name, ref, var in rows:
        out.append(f"<tr><td><code>{html.escape(name)}</code></td><td><code>{html.escape(ref)}"
                   f"</code></td><td class=\"ocots-sample-light\">{swatch(var)}</td>"
                   f"<td class=\"ocots-sample-dark\">{swatch(var)}</td></tr>")
    out += ["</table>", ""]
    return out


def curves() -> str:
    """The four curves of a figure: colour, line type, and the name at the end of each."""
    out = '<svg viewBox="0 0 330 110" width="330" role="img" aria-label="Four curves">'
    for k in range(1, 5):
        y = 25 * k - 8
        out += (f'<path d="M5 {y + 10}Q140 {y - 25} 270 {y}" fill="none" style="stroke: '
                f'var(--ocots-c-series-{k}); stroke-width: var(--ocots-series-width); '
                f'stroke-dasharray: var(--ocots-series-dash-{k})"/><text x="278" y="{y + 4}" '
                f'font-size="13" font-weight="600" style="fill: var(--ocots-c-series-ink)">'
                f"curve {k}</text>")
    return out + "</svg>"


SAMPLE = """
<div class="ocots-box ocots-theorem"><div class="ocots-box-title"><strong>Theorem 1.4</strong>
<span class="ocots-box-name">A statement</span><span class="ocots-box-actions">
<span class="ocots-lean-badge" title="Formalised in Lean">Lean*</span>
<a class="ocots-slide-link" href="#">slide</a></span></div>
<div class="ocots-box-body"><p>Under the assumption above, for every \\(x\\), the function \\(f\\) is
differentiable, see <a class="ocots-ref" href="#">Definition 1.3</a>.</p></div></div>
<div class="ocots-box ocots-definition"><div class="ocots-box-title"><strong>Definition 1.3</strong>
<span class="ocots-box-name">A definition</span></div>
<div class="ocots-box-body"><p>A <span class="ocots-def">defined term</span> is the
unique solution of an equation.</p></div></div>
<div class="ocots-box ocots-proposition"><div class="ocots-box-title"><strong>Proposition 1.5</strong>
</div><div class="ocots-box-body"><p>A proposition (and a corollary) in pine.</p></div></div>
<div class="ocots-box ocots-lemma"><div class="ocots-box-title"><strong>Lemma 1.6</strong></div>
<div class="ocots-box-body"><p>A lemma: a rule on the left only.</p></div></div>
<div class="ocots-box ocots-example"><div class="ocots-box-title"><strong>Example 1.2</strong></div>
<div class="ocots-box-body"><p>An example, ruled as well, in teal.</p></div></div>
<div class="ocots-box ocots-remark"><div class="ocots-box-title"><strong>Remark 1.1</strong>
<span class="ocots-box-name">A remark</span></div><div class="ocots-box-body"><p>A remark, in
the neutral colour; <a class="ocots-ref" href="#">Lemma 1.6</a> has a preview, <span class="ocots-ref-omitted">Remark 1.2</span> is omitted in this view.</p>
</div></div>
<div class="ocots-proof-wrap"><details class="ocots-fold ocots-proof" open><summary>Proof</summary>
<div class="panel-tabset"><ul class="nav nav-tabs"><li class="nav-item"><a class="nav-link active"
href="#">Short</a></li><li class="nav-item"><a class="nav-link" href="#">Complete</a></li></ul>
<div class="tab-content"><p>By the chain rule, and <code>inline code</code>.</p></div></div>
</details></div>
<details class="ocots-fold ocots-code" open><summary>Code</summary>
<p class="ocots-code-data">Data: <code>data/sample.csv</code></p>
<div class="sourceCode"><pre class="sourceCode"><code>theorem sample (x : ℝ) : x + 0 = x := by
  simp</code></pre></div></details>
<details class="ocots-fold ocots-explorer" id="explorer-sample" open><summary>Explore</summary>
<div class="ocots-explorer-body">
<div class="ocots-explorer-item" data-item="sample"><p class="ocots-explorer-name">Statement</p>
<div class="ocots-explorer-text"><p>A statement, as a text.</p></div>
<div class="ocots-explorer-lean"><pre><code>theorem sample (x : ℝ) : x + 0 = x</code></pre></div></div>
<div class="ocots-explorer-item" data-item="model" data-group="Models" data-menu="A model">
<p class="ocots-explorer-name">Model: A model</p>
<div class="ocots-explorer-text"><p>A model, without Lean.</p></div></div></div></details>
<div class="ocots-quiz"><p><strong>Question.</strong> What the reader is asked.</p>
<div class="ocots-quiz-choices"><div class="ocots-quiz-choice"><p><button type="button">A choice</button></p></div>
<div class="ocots-quiz-choice" data-state="wrong"><p><button type="button">A wrong one</button></p></div>
<div class="ocots-quiz-choice" data-state="right"><p><button type="button">The right one</button></p></div></div>
<div class="ocots-quiz-verdict" data-state="right"><p>That is right.</p></div>
<details class="ocots-quiz-answer"><summary>Show the answer</summary><p>Why.</p></details></div>
<div class="activite-bloc" id="activite-sample"><p>The sentence of the course that leads to an activity.</p>
<a class="activite dans-le-cours" href="#"><img alt="" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 160 100'%3E%3Cpath d='M20 85h125M20 85V15M25 25c20 70 60 40 115 42' fill='none' stroke='currentColor' stroke-width='2'/%3E%3C/svg%3E"><span
class="activite-corps"><span class="activite-type"><b>Manipulate</b> · 5 min</span><span
class="activite-titre">An activity</span><span class="activite-resume">What it makes you do, in one sentence.</span></span></a></div>
<div class="ocots-lean-note"><p>How the formal statement differs: a lean-note.</p></div>
<div class="ocots-status"><p><strong>Working version 0.1.0</strong> · follows the conventions v0.1.0</p></div>
<div class="ocots-control-host"></div>
<div class="ocots-toolbar"><button type="button">Expand all</button>
<button type="button">Collapse all</button></div>
<div class="ocots-figure"><p>CURVES</p>
<div class="ocots-caption"><strong>Figure 1.</strong> A caption, and <a href="#">a link</a>.</div>
<details class="ocots-making-of" open><summary>Behind the scenes</summary>
<div class="ocots-making-of-body"><div class="ocots-making-of-part">
<p class="ocots-making-of-title">Experiment</p><p><code>code/experiments/sample.jl</code></p></div>
<div class="ocots-making-of-part"><p class="ocots-making-of-title">Data</p>
<ul class="ocots-making-of-data"><li><a href="#">sample.csv</a>
<span class="ocots-making-of-rows">120 rows</span></li></ul></div></div></details></div>
<div class="ocots-rv-bar"><code>thm:sample</code> · Theorem 1.4 · <span class="ocots-rv-view">article</span>
full · <span class="ocots-rv-view">site</span> full</div>
<div class="ocots-rv-page"><p><strong>Draft:</strong> not in the public edition.</p></div>
""".replace("CURVES", curves())

SCRIPT = """
<script type="module">
import { range } from "ASSETS/ocots-interactive.js";
document.querySelectorAll(".ocots-control-host").forEach((host) =>
  host.append(range([0, 1], { step: 0.05, value: 0.25, label: "control u", play: true })));
</script>
"""


# the assets seen from a page at the root of the project, which holds this repository as a
# folder of its own name (design-tokens/, or ocots-style/ before the rename)
ASSETS = f"./{HOME.name}/assets"


def page(tok: Tokens, assets: str = ASSETS, note: str = "") -> str:
    """The page; assets is the URL of this repository's assets/ seen from the page."""
    out = ["---", 'title: "Style"', "---", "", f"<!-- {MARK}: do not edit. -->", "",
           "The design tokens (design-tokens) and the components of the pages, in the light and "
           "the dark theme, the boxes in the form "
           + (f"`{tok.models[tok.style['model']]['box-form']}` of the model "
              f"`{tok.style['model']}` of the project. " if tok.models
              else f"`{tok.style['box-form']}` of the project. ")
           + 
           "Changing a colour is one line of the tokens." + (" " + note if note else ""),
           ""]
    out += ["## Components", "",
            '<div class="ocots-samples"><div class="ocots-sample ocots-sample-light">'
            + SAMPLE + '</div><div class="ocots-sample ocots-sample-dark">' + SAMPLE
            + "</div></div>", ""]
    out += table("Components: the parts of the pages",
                 [(n, r, f"--ocots-{n}") for n, r in tok.components.items()])
    out += table("Roles: the ideas", [(n, p, f"--ocots-c-{n}") for n, p in tok.roles.items()])
    light, dark = tok.palette["light"], tok.palette["dark"]
    out += table("Palette: the colours",
                 [(n, f"{light[n]} · {dark[n]}", f"--ocots-p-{n}") for n in light])
    out += ["## Fonts and sizes", ""]
    out += [f"- `{n}`: `{v}`" for n, v in [*tok.fonts.items(), *tok.sizes.items()]]
    out += ["", SCRIPT.replace("ASSETS", assets.rstrip("/"))]
    return "\n".join(out) + "\n"


def write(tok: Tokens, path: Path, assets: str = ASSETS, note: str = "") -> bool:
    """Write the page if it changed; True when written."""
    text, path = page(tok, assets, note), Path(path)
    if path.exists() and path.read_text() == text:
        return False
    path.write_text(text)
    return True
