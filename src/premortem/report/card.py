"""SVG share card (1200x630): the finding on a manila folder, the typed memo with its stamp.

Self-contained: the bundled OFL fonts are embedded as data URIs, there are no external
images, and every string from the proposal is escaped and fitted with an ellipsis.
"""

from __future__ import annotations

import re

from ..models import PROCEED, Report
from ..personas import BY_ID
from .common import (
    FIELD_INK_2,
    INK,
    MANILA,
    MANILA_DEEP,
    MONO,
    PAPER,
    SANS,
    chars_for,
    e,
    fit_headline,
    font_face_css,
    truncate,
    truncate_words,
)
from .dossier import stamp_group, vote_mark
from .words import causes, finding, pct, stamp

W, H, M = 1200, 630, 64
LEFT_W = 520
SHEET_X, SHEET_W, SHEET_Y = 652, 484, 8
SHEET_BOTTOM = 540  # the sheet runs off the top edge and stops above the footer
PAD = 36
SHEET_INK_2 = "#5A5246"
SHEET_RULE = "#CFC6B2"
_PREFIX = re.compile(r"^\s*(proposal|prd|rfc|spec|one[- ]pager|pitch|bet|memo)\s*[:\-–]\s*",
                     re.IGNORECASE)


def short_title(title: str) -> str:
    """'Proposal: AI Standup Digest' -> 'AI Standup Digest'."""
    return _PREFIX.sub("", title).strip() or title


def _mono(x: float, y: float, text: str, size: float, weight: int = 400,
          anchor: str = "start", fill: str = INK) -> str:
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight != 400 else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family=\'{MONO}\' font-size="{size}"{w}{a} '
            f'fill="{fill}">{e(text)}</text>')


def _dash(y: float) -> str:
    return (f'<line x1="{SHEET_X + PAD}" y1="{y}" x2="{SHEET_X + SHEET_W - PAD}" y2="{y}" '
            f'stroke="{SHEET_RULE}" stroke-width="1.5" stroke-dasharray="6 5"/>')


def _sheet(report: Report) -> str:
    lx = SHEET_X + PAD
    rx = SHEET_X + SHEET_W - PAD
    inner = SHEET_W - 2 * PAD
    file_no = str(report.settings.get("file_number", ""))
    out = [
        f'<rect x="{SHEET_X + 8}" y="-10" width="{SHEET_W}" height="{SHEET_BOTTOM + 18}" '
        f'fill="{MANILA_DEEP}"/>',
        f'<rect x="{SHEET_X}" y="-10" width="{SHEET_W}" height="{SHEET_BOTTOM + 10}" '
        f'fill="{PAPER}"/>',
        _mono(lx, SHEET_Y + 54, "MEMO", 26, 700),
        _mono(lx, SHEET_Y + 90, f"File {file_no}", 16, fill=SHEET_INK_2),
        _dash(SHEET_Y + 116),
    ]
    y = SHEET_Y + 150
    top = causes(report, 3 if report.unsupported else 5)
    if top:
        heading = ("Biggest remaining risks" if report.verdict.code == PROCEED else
                   "Most likely reasons it failed")
        out.append(_mono(lx, y, heading, 16, fill=SHEET_INK_2))
        y += 38
        for i, o in enumerate(top, start=1):
            title = truncate(o.title, chars_for(inner - 80, 19, mono=True))
            out.append(_mono(lx, y, f"{i}.", 19, fill=SHEET_INK_2))
            out.append(_mono(lx + 36, y, title, 19, 700))
            out.append(_mono(rx, y, str(o.risk), 19, anchor="end", fill=SHEET_INK_2))
            y += 34
    else:
        out.append(_mono(lx, y, "No probe found a gap.", 19, 700))
        y += 38
    y += 4
    out.append(_dash(y))
    y += 34
    redacted = sorted(report.unsupported, key=lambda o: o.line)[:3]
    if redacted:
        out.append(_mono(lx, y, f"Redacted until sourced: {len(report.unsupported)}", 16,
                         fill=SHEET_INK_2))
        y += 14
        longest = max(len(o.quote) for o in redacted)
        for o in redacted:
            bw = (inner - 56) * (0.45 + 0.55 * len(o.quote) / max(longest, 1))
            out.append(_mono(lx, y + 13, f"L{o.line}", 14, fill=SHEET_INK_2))
            out.append(f'<rect x="{lx + 56}" y="{y + 2}" width="{bw:.1f}" height="13" '
                       f'fill="{INK}"/>')
            y += 24
        y += 10
        out.append(_dash(y))
        y += 22
    # The five seats and their votes, pinned to the foot of the sheet.
    col = inner / 5
    cy = max(y + 30, SHEET_BOTTOM - 92)
    if cy - y > 150:  # room to spare: add the totals a clerk would type
        y += 10 if not redacted else -10
        for key, value in (("Objections raised", str(len(report.objections))),
                           ("Probes checked", str(report.probes_checked))):
            y += 32
            out.append(_mono(lx, y, key, 19, fill=SHEET_INK_2))
            out.append(_mono(rx, y, value, 19, 700, anchor="end"))
    if cy > y + 40:
        out.append(_dash(cy - 46))
    for i, s in enumerate(report.seats):
        cx = lx + col * i + col / 2
        out.append(vote_mark(s.vote, round(cx, 1), round(cy, 1), 21, ink=INK, paper=PAPER))
        label = BY_ID[s.persona].short if s.persona in BY_ID else s.short
        out.append(f'<text x="{cx:.1f}" y="{cy + 50:.1f}" text-anchor="middle" '
                   f'font-family=\'{SANS}\' font-size="16" font-weight="600" fill="{INK}">'
                   f'{e(truncate(label, 9))}</text>')
    # The stamp, across the top right of the memo.
    main, sub = stamp(report)
    g, sw, sh = stamp_group(main, sub, file_no, color=INK, uid="card")
    # Stamped over the empty right half of the header, clear of the typed lines.
    scale = min(min(250 / sw, 104 / sh), 1.0)
    cx = SHEET_X + SHEET_W - PAD - 250 * 0.5 + 10
    cy_st = SHEET_Y + 64
    out.append(f'<g opacity="0.9" transform="translate({cx:.1f} {cy_st:.1f}) rotate(-8) '
               f'scale({scale:.3f}) translate({-sw / 2:.1f} {-sh / 2:.1f})">{g}</g>')
    return "".join(out)


def render_svg(report: Report) -> str:
    v = report.verdict
    big = f"{pct(v.survival)}%"
    size, lines = fit_headline(finding(report), LEFT_W, (60, 56, 52, 48), 2)
    full = f"Pre-mortem: {short_title(report.document.title)}"
    tsize = next((s for s in (26, 24, 22) if len(full) <= chars_for(LEFT_W, s, 700)), 22)
    title = truncate_words(full, chars_for(LEFT_W, tsize, 700))
    head_y = 414 if len(lines) == 2 else 446
    headline = "".join(
        f'<text x="{M}" y="{head_y + i * (size + 2)}" font-size="{size}" font-weight="800" '
        f'fill="{INK}" letter-spacing="-1.2">{e(line)}</text>' for i, line in enumerate(lines))
    label = f"{finding(report)}. Survival odds {big}. {report.document.title}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(label)}">
<title>{e(label)}</title>
<style>{font_face_css(mono=True)}</style>
<rect width="{W}" height="{H}" fill="{MANILA}"/>
<g font-family='{SANS}'>
<text x="{M}" y="104" font-size="{tsize}" font-weight="700" fill="{INK}">{e(title)}</text>
<text x="{M - 6}" y="270" font-size="160" font-weight="900" fill="{INK}" letter-spacing="-6">{e(big)}</text>
<text x="{M}" y="312" font-size="24" fill="{FIELD_INK_2}">survival odds, as the panel reads it</text>
{headline}
<text x="{M}" y="{H - M + 8}" font-size="20" fill="{INK}"><tspan font-weight="700">premortem</tspan><tspan dx="16" fill="{FIELD_INK_2}">Part of the PM tools family</tspan><tspan dx="16" fill="{FIELD_INK_2}">github.com/yashkkapilesh/premortem</tspan></text>
</g>
{_sheet(report)}
</svg>
"""
