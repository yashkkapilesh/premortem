"""Colours, fonts and text fitting shared by the HTML report and the SVG card."""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from importlib import resources

# Signature: a manila folder. The memo is typed on off-white paper and stamped in black.
MANILA = "#E9C46A"
MANILA_DEEP = "#D9AE48"  # the folder's back flap and tab, one step darker
MANILA_RULE = "#C9A04A"
PAPER = "#FFFDF7"
INK = "#111111"
INK_2 = "#555555"
FIELD_INK_2 = "#4D3C12"  # secondary text on manila, 7.4:1
RULE = "#E4E4E4"

SANS = ('"Schibsted Grotesk", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, '
        'sans-serif')
MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'

# Average advance widths in em, used to fit text without a layout engine.
SANS_EM = {400: 0.50, 500: 0.52, 600: 0.54, 700: 0.55, 800: 0.56, 900: 0.58}
MONO_EM = 0.6  # JetBrains Mono is exactly 600/1000 per glyph


def e(text: object) -> str:
    """Escape for HTML and SVG text and attributes."""
    return escape(str(text), quote=True)


def truncate(text: str, max_chars: int) -> str:
    """Collapse whitespace and cut to ``max_chars`` with an ellipsis."""
    text = " ".join(str(text).split())
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    if max_chars == 1:
        return "…"
    return text[: max_chars - 1].rstrip(" ,;:.") + "…"


def truncate_words(text: str, max_chars: int) -> str:
    """Like :func:`truncate`, but cuts at a word boundary when one is close enough."""
    text = " ".join(str(text).split())
    if len(text) <= max_chars:
        return text
    cut = text[: max_chars - 1]
    space = cut.rfind(" ")
    if space >= max_chars * 0.6:
        cut = cut[:space]
    return cut.rstrip(" ,;:.") + "\u2026"


def chars_for(width: float, size: float, weight: int = 400, mono: bool = False) -> int:
    em = MONO_EM if mono else SANS_EM.get(weight, 0.55)
    return max(1, int(width // (size * em)))


def text_width(text: str, size: float, weight: int = 400, mono: bool = False) -> float:
    em = MONO_EM if mono else SANS_EM.get(weight, 0.55)
    return len(text) * size * em


def wrap(text: str, max_chars: int, max_lines: int) -> list[str]:
    """Greedy word wrap into at most ``max_lines`` lines; overflow ends in an ellipsis."""
    lines: list[str] = []
    cur = ""
    for word in str(text).split():
        cand = f"{cur} {word}" if cur else word
        if len(cand) <= max_chars:
            cur = cand
            continue
        if cur:
            lines.append(cur)
        cur = word if len(word) <= max_chars else truncate(word, max_chars)
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = [*lines[: max_lines - 1], truncate(" ".join(lines[max_lines - 1:]), max_chars)]
        if not lines[-1].endswith("…"):
            lines[-1] = truncate(lines[-1] + " …", max_chars)
    return lines or [""]


def fit_headline(text: str, width: float, sizes: tuple[int, ...], max_lines: int,
                 weight: int = 800) -> tuple[int, list[str]]:
    """The largest size at which ``text`` fits in ``max_lines`` lines of ``width`` px.

    Falls back to the smallest size with the last line ellipsized.
    """
    for size in sizes:
        lines = wrap(text, chars_for(width, size, weight), max_lines + 1)
        if len(lines) <= max_lines and not lines[-1].endswith("\u2026"):
            return size, lines
    size = sizes[-1]
    return size, wrap(text, chars_for(width, size, weight), max_lines)


@lru_cache(maxsize=4)
def _font_b64(name: str) -> str:
    data = resources.files("premortem").joinpath("assets", "fonts", name).read_bytes()
    return base64.b64encode(data).decode("ascii")


def font_face_css(mono: bool = True) -> str:
    """``@font-face`` rules with the bundled OFL fonts embedded as data URIs."""
    css = ("@font-face{font-family:\"Schibsted Grotesk\";font-style:normal;"
           "font-weight:400 900;font-display:swap;src:url(data:font/woff2;base64,"
           f"{_font_b64('schibsted-grotesk.woff2')}) format(\"woff2\")}}")
    if mono:
        css += ("@font-face{font-family:\"JetBrains Mono\";font-style:normal;"
                "font-weight:400 700;font-display:swap;src:url(data:font/woff2;base64,"
                f"{_font_b64('jetbrains-mono.woff2')}) format(\"woff2\")}}")
    return css
