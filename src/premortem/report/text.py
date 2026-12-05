"""Terminal output: the finding in bold, the verdict block, the panel, fixes and objections.

Fits 80 columns, aligns every column, and uses colour only when asked (``color=True``):
the survival number in the signature manila, red for kill and critical, yellow for high.
"""

from __future__ import annotations

import textwrap

from ..models import CRITICAL, HIGH, KILL, LEVELS, MITIGATE, VOTE_WORDS, Report
from ..personas import BY_ID
from .words import context, finding, pct, seat_name

WIDTH = 80
_MANILA = "38;5;179"
_RED = "31"
_YELLOW = "33"
_IND = 18  # objection text starts here: "  L123  critical  "


def _wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(" ".join(text.split()), width, break_long_words=True,
                         break_on_hyphens=False) or [""]


def render_text(report: Report, color: bool = False, max_fixes: int = 5) -> str:
    def sgr(code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if color else text

    v = report.verdict
    odds = f"{pct(v.survival)}%"
    file_no = f"File {report.settings.get('file_number', '')}"
    head = f"premortem  {report.document.path}"
    gap = WIDTH - len(head) - len(file_no)
    lines = [head + (" " * gap + file_no if gap >= 2 else ""), "", sgr("1", finding(report))]
    ctx = context(report)
    wrapped = _wrap(ctx, WIDTH)
    if color and wrapped[0].startswith(f"Survival odds {odds}"):
        wrapped[0] = wrapped[0].replace(odds, sgr("1;" + _MANILA, odds), 1)
    lines.extend(wrapped)
    lines.append("")

    verdict_code = {KILL: _RED, MITIGATE: _YELLOW}.get(v.code, "32")
    counts = ", ".join(f"{report.count(lv)} {lv}" for lv in LEVELS if report.count(lv))
    rows = [
        ("Verdict", sgr("1;" + verdict_code, v.label.upper()), ""),
        ("Survival odds", odds, ""),
        ("Objections", str(len(report.objections)), counts),
        ("Unsupported claims", str(len(report.unsupported)), "redacted in the memo"
         if report.unsupported else ""),
        ("Probes checked", str(report.probes_checked), ""),
    ]
    for label, value, note in rows:
        pad = 6 - len(value) if "\033" not in value else 0
        lines.append(f"  {label:<20}{' ' * max(pad, 0)}{value}   {note}".rstrip())

    lines.extend(["", f"  {'Seat':<20}{'Vote':<12}{'Objections':>10}{'Worst risk':>12}"])
    for s in report.seats:
        word = VOTE_WORDS[s.vote]
        vote = sgr({KILL: _RED, MITIGATE: _YELLOW}.get(s.vote, "32"), f"{word:<12}")
        lines.append(f"  {s.name:<20}{vote}{len(s.objections):>10}{s.worst or '-':>12}")

    fixes = report.mitigations[:max_fixes]
    if fixes:
        lines.extend(["", f"  {'Fix first':<40}{'Seat':<10}{'Lines':<10}{'Survival odds':>16}"])
        prev = v.survival
        for i, m in enumerate(fixes, start=1):
            change = f"{pct(prev)}% -> {pct(m.survival_after)}%"
            title = m.title if len(m.title) <= 35 else m.title[:34] + "\u2026"
            refs = ",".join(str(n) for n in m.lines)
            refs = refs if len(refs) <= 9 else refs[:8] + "\u2026"
            short = BY_ID[m.persona].short if m.persona in BY_ID else m.persona
            lines.append(f"  {i:>2}  {title:<36}{short:<10}{refs:<10}{change:>16}")
            prev = m.survival_after
        more = len(report.mitigations) - len(fixes)
        if more > 0:
            last = report.mitigations[-1].survival_after
            lines.append(f"      {more} more fixes below. With all {len(report.mitigations)}, "
                         f"survival odds reach {pct(last)}%.")

    if report.objections:
        lines.extend(["", sgr("1", "Objections, seat by seat")])
    text_w = WIDTH - _IND
    for s in report.seats:
        mine = [report.objection(oid) for oid in s.objections]
        if not mine:
            continue
        lines.extend(["", f"{s.name} votes {VOTE_WORDS[s.vote]}"])
        for o in mine:
            lvl = f"{o.level:<8}"
            if color and o.level in (CRITICAL, HIGH):
                lvl = sgr(_RED if o.level == CRITICAL else _YELLOW, lvl)
            lines.append(f"  {'L' + str(o.line):<6}{lvl}  {o.title} (risk {o.risk})")
            for w in _wrap(o.objection, text_w):
                lines.append(" " * _IND + w)
            fix = _wrap(o.mitigation, text_w - 5)
            lines.append(" " * _IND + "fix  " + fix[0])
            lines.extend(" " * (_IND + 5) + rest for rest in fix[1:])
    for s in report.seats:
        if s.llm_argument:
            lines.extend(["", f"{seat_name(s.persona)} (model-written argument, not scored)"])
            lines.extend("  " + w for w in _wrap(s.llm_argument, WIDTH - 2))
    if report.llm_note:
        lines.append("")
        lines.extend(_wrap(report.llm_note, WIDTH))
    return "\n".join(lines) + "\n"
