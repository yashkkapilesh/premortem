"""The dossier's drawn parts, shared by the HTML report and the SVG card: the rubber stamp
(with an ink texture seeded from the file number, so the same proposal always prints the
same stamp) and the vote marks for the five seats.
"""

from __future__ import annotations

import hashlib

from ..models import KILL, MITIGATE
from .common import SANS, e


def _speckles(seed: str, w: float, h: float, n: int = 90) -> str:
    """Deterministic white specks and scratches for the stamp's ink mask."""
    digest = b""
    i = 0
    while len(digest) < n * 4:
        digest += hashlib.sha256(f"{seed}:{i}".encode()).digest()
        i += 1
    out = []
    for k in range(n):
        a, b, c, d = digest[4 * k: 4 * k + 4]
        x = a / 255 * w
        y = b / 255 * h
        if d % 7 == 0:  # a short scratch
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{6 + c % 18}" height="1.6" '
                       f'transform="rotate({(c % 40) - 20} {x:.1f} {y:.1f})" fill="#000"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.6 + (c % 10) / 7:.2f}" '
                       'fill="#000"/>')
    return "".join(out)


def stamp_group(main: str, sub: str, seed: str, color: str = "currentColor",
                uid: str = "s") -> tuple[str, float, float]:
    """An SVG ``<g>`` for the stamp at the origin, plus its width and height.

    The caller positions and rotates it. ``main`` is set in 900 caps, ``sub`` in 800.
    """
    size = 96 if not sub else 80
    em = 0.66  # caps at weight 900 run wide
    tw = len(main) * size * em
    sw = len(sub) * 22 * 0.62 if sub else 0
    w = max(tw, sw) + 64
    h = size + 52 + (34 if sub else 0)
    base = 26 + size * 0.86
    mask = f"stamp-ink-{uid}"
    sub_svg = (f'<text x="{w / 2:.1f}" y="{base + 40:.1f}" text-anchor="middle" '
               f'font-size="22" font-weight="800" letter-spacing="2.5">{e(sub)}</text>'
               if sub else "")
    g = (f'<defs><mask id="{mask}" maskUnits="userSpaceOnUse" x="-4" y="-4" '
         f'width="{w + 8:.1f}" height="{h + 8:.1f}"><rect x="-4" y="-4" width="{w + 8:.1f}" '
         f'height="{h + 8:.1f}" fill="#fff"/>{_speckles(seed, w, h)}</mask></defs>'
         f'<g mask="url(#{mask})" fill="{color}" stroke="none" font-family=\'{SANS}\'>'
         f'<rect x="3" y="3" width="{w - 6:.1f}" height="{h - 6:.1f}" rx="10" fill="none" '
         f'stroke="{color}" stroke-width="6"/>'
         f'<rect x="13" y="13" width="{w - 26:.1f}" height="{h - 26:.1f}" rx="5" fill="none" '
         f'stroke="{color}" stroke-width="2"/>'
         f'<text x="{w / 2:.1f}" y="{base:.1f}" text-anchor="middle" font-size="{size}" '
         f'font-weight="900" letter-spacing="{size * 0.04:.1f}">{e(main)}</text>{sub_svg}</g>')
    return g, w, h


def stamp_svg(main: str, sub: str, seed: str, label: str, angle: float = -7.0) -> str:
    """A standalone inline SVG of the stamp (for the HTML report)."""
    g, w, h = stamp_group(main, sub, seed, uid="html")
    pad = 24
    vw, vh = w + 2 * pad, h + 2 * pad
    return (f'<svg class="stamp" viewBox="0 0 {vw:.0f} {vh:.0f}" role="img" '
            f'aria-label="{e(label)}" focusable="false">'
            f'<g transform="translate({pad} {pad}) rotate({angle} {w / 2:.1f} {h / 2:.1f})">'
            f'{g}</g></svg>')


def vote_mark(vote: str, cx: float, cy: float, r: float, ink: str = "currentColor",
              paper: str = "#fff") -> str:
    """The seat's vote as a mark: kill = filled disc with a cross, fix first = half-filled
    disc, back it = ring with a tick. Always paired with a word, never colour alone."""
    sw = max(2.0, r * 0.14)
    ring = (f'<circle cx="{cx}" cy="{cy}" r="{r - sw / 2:.2f}" fill="none" stroke="{ink}" '
            f'stroke-width="{sw:.2f}"/>')
    if vote == KILL:
        d = r * 0.38
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ink}"/>'
                f'<path d="M{cx - d:.2f} {cy - d:.2f}L{cx + d:.2f} {cy + d:.2f}M{cx + d:.2f} '
                f'{cy - d:.2f}L{cx - d:.2f} {cy + d:.2f}" stroke="{paper}" '
                f'stroke-width="{sw * 1.3:.2f}" stroke-linecap="round"/>')
    if vote == MITIGATE:
        return (ring + f'<path d="M{cx} {cy - r:.2f}A{r} {r} 0 0 0 {cx} {cy + r:.2f}Z" '
                f'fill="{ink}"/>')
    return (ring + f'<path d="M{cx - r * 0.42:.2f} {cy + r * 0.02:.2f}L{cx - r * 0.1:.2f} '
            f'{cy + r * 0.34:.2f}L{cx + r * 0.46:.2f} {cy - r * 0.32:.2f}" fill="none" '
            f'stroke="{ink}" stroke-width="{sw * 1.2:.2f}" stroke-linecap="round" '
            'stroke-linejoin="round"/>')
