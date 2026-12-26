"""The script of the bar: assets/chrome/*.js -> assets/chrome.html, which the projects load.

The sources are put end to end, in the order of their names (00-strings.js, 10-functions.js...).
From 20-common.js on they are the parts of one function, which share its variables: a part does
not run alone, and the order matters.
"""

from __future__ import annotations

from pathlib import Path

from .tokens import HOME

SOURCES = HOME / "assets/chrome"
OUT = HOME / "assets/chrome.html"


def text(sources: Path = SOURCES) -> str:
    """The assembled file."""
    parts = sorted(Path(sources).glob("*.js"))
    return "<script>\n" + "".join(p.read_text() for p in parts) + "</script>\n"


def write(sources: Path = SOURCES, out: Path = OUT) -> list[Path]:
    """Write the assembled file when it changed; return what was written."""
    out, new = Path(out), text(sources)
    if out.exists() and out.read_text() == new:
        return []
    out.write_text(new)
    return [out]
