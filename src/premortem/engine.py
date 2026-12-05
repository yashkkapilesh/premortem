"""The panel: run every probe, collect objections, let each seat vote, then judge.

Scoring is plain arithmetic so anyone can check it by hand:

- risk of an objection = severity x likelihood (1 to 25)
- survival odds = 100 x product of (1 - risk / 200) over all objections, so every
  objection takes half its risk, in percent, off what is left (a critical 25 takes 12.5%)
- a seat votes *kill* if it raised a critical objection (risk 20+) or its own survival odds
  fall below 70%, *fix first* if it raised a high objection (15+) or its odds fall below
  90%, otherwise *back it*
- verdict: *kill* if survival < ``kill_under`` (35) or 3+ seats vote kill; *proceed* if no
  seat votes kill and survival >= ``proceed_at`` (70); otherwise *proceed with mitigations*
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .models import (
    KILL,
    MITIGATE,
    PROCEED,
    Document,
    Mitigation,
    Objection,
    Report,
    Seat,
    Verdict,
    level_for,
)
from .personas import PERSONAS
from .probes import Probe, load_probes

SEAT_KILL_RISK, SEAT_FIX_RISK = 20, 15
SEAT_KILL_ODDS, SEAT_FIX_ODDS = 70.0, 90.0
DIVISOR = 200
QUOTE_CHARS = 160


@dataclass
class Options:
    kill_under: float = 35.0
    proceed_at: float = 70.0
    kill_votes: int = 3


def survival(risks: list[int]) -> float:
    """Survival odds in percent: each objection takes risk / 2 percent off what is left."""
    odds = 1.0
    for r in risks:
        odds *= 1 - max(0, min(25, r)) / DIVISOR
    return round(odds * 100, 1)


def clip(text: str, n: int = QUOTE_CHARS) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1].rstrip(" ,;:") + "…"


def _any(patterns: list[re.Pattern[str]], text: str) -> bool:
    return any(p.search(text) for p in patterns)


def _anchor_line(doc: Document, probe: Probe) -> tuple[int, str]:
    headings = [ln for ln in doc.lines if ln.kind == "heading"]
    for pat in probe.anchor:
        for ln in headings:
            if pat.search(ln.text):
                return ln.no, ln.text
    if headings:
        return headings[0].no, headings[0].text
    for ln in doc.lines:
        if ln.text:
            return ln.no, ln.text
    return 1, doc.title


def _applies(probe: Probe, body: str) -> bool:
    if probe.when_doc and not _any(probe.when_doc, body):
        return False
    return not (probe.unless_doc and _any(probe.unless_doc, body))


def _levels(probe: Probe, body: str) -> tuple[int, int]:
    sev, lik = probe.severity, probe.likelihood
    for b in probe.boost:
        if b.pattern.search(body):
            sev += b.severity
            lik += b.likelihood
    return max(1, min(5, sev)), max(1, min(5, lik))


def _say(template: str, quote: str, doc: Document) -> str:
    return template.replace("{quote}", clip(quote)).replace("{title}", doc.title)


def run_probe(probe: Probe, doc: Document, body: str | None = None) -> list[Objection]:
    """Objections (without ids) that one probe raises against a document."""
    body = doc.body if body is None else body
    if not _applies(probe, body):
        return []
    sev, lik = _levels(probe, body)

    def make(line: int, quote: str) -> Objection:
        return Objection(id="", probe=probe.id, persona=probe.persona, title=probe.title,
                         line=line, quote=clip(quote), severity=sev, likelihood=lik,
                         objection=_say(probe.objection, quote, doc),
                         mitigation=_say(probe.mitigation, quote, doc), kind=probe.kind,
                         unsupported=probe.unsupported, tags=list(probe.tags))

    if probe.kind == "absent":
        lines = [ln for ln in doc.lines if ln.text]
        if probe.in_section is not None:
            lines = [ln for ln in lines if probe.in_section.search(ln.section)]
        if any(_any(probe.patterns, ln.text) for ln in lines):
            return []
        line, quote = _anchor_line(doc, probe)
        return [make(line, quote)]

    out: list[Objection] = []
    for s in doc.sentences:
        if not _any(probe.patterns, s.text):
            continue
        if probe.unless and _any(probe.unless, s.text):
            continue
        out.append(make(s.line, s.text))
        if len(out) >= probe.max_hits:
            break
    return out


def _vote(risks: list[int]) -> tuple[str, float, int]:
    odds = survival(risks)
    worst = max(risks, default=0)
    if worst >= SEAT_KILL_RISK or odds < SEAT_KILL_ODDS:
        return KILL, odds, worst
    if worst >= SEAT_FIX_RISK or odds < SEAT_FIX_ODDS:
        return MITIGATE, odds, worst
    return PROCEED, odds, worst


_VOTE_LINE = {
    KILL: "I would kill this as written.",
    MITIGATE: "I would back it once my objections are answered.",
    PROCEED: "I can back this.",
}


def _argument(vote: str, mine: list[Objection]) -> str:
    if not mine:
        return "None of my probes fired. I can back this as written."
    top = max(mine, key=lambda o: (o.risk, -o.line))
    more = len(mine) - 1
    tail = f" Plus {more} more objection{'s' if more != 1 else ''}." if more else ""
    return f"{_VOTE_LINE[vote]} My main worry: {top.objection}{tail}"


def judge(objections: list[Objection], opts: Options) -> tuple[list[Seat], Verdict]:
    seats = []
    for p in PERSONAS:
        mine = [o for o in objections if o.persona == p.id]
        vote, odds, worst = _vote([o.risk for o in mine])
        seats.append(Seat(persona=p.id, name=p.name, short=p.short, stance=p.stance, vote=vote,
                          objections=[o.id for o in mine], survival=odds, worst=worst,
                          argument=_argument(vote, mine)))
    odds = survival([o.risk for o in objections])
    kills = sum(1 for s in seats if s.vote == KILL)
    reasons = []
    if odds < opts.kill_under:
        reasons.append(f"Survival odds {odds:g}% are below the kill line of {opts.kill_under:g}%.")
    if kills >= opts.kill_votes:
        reasons.append(f"{kills} of {len(seats)} seats vote to kill (a majority).")
    if reasons:
        code = KILL
    elif kills == 0 and odds >= opts.proceed_at:
        code = PROCEED
        reasons.append(f"No seat votes to kill and survival odds are {odds:g}%, at or above "
                       f"{opts.proceed_at:g}%.")
    else:
        code = MITIGATE
        if kills:
            reasons.append(f"{kills} seat{'s' if kills != 1 else ''} would kill it, short of a "
                           "majority.")
        if odds < opts.proceed_at:
            reasons.append(f"Survival odds {odds:g}% are below {opts.proceed_at:g}%.")
    return seats, Verdict(code=code, survival=odds, reasons=reasons)


def plan_mitigations(objections: list[Objection]) -> list[Mitigation]:
    """One fix per probe, biggest gain first, with cumulative survival odds after each fix."""
    groups: dict[str, list[Objection]] = {}
    for o in objections:
        groups.setdefault(o.probe, []).append(o)

    def gain(items: list[Objection]) -> float:
        g = 1.0
        for o in items:
            g *= 1 - o.risk / DIVISOR
        return g

    order = sorted(groups.values(), key=lambda items: (gain(items), items[0].line,
                                                       items[0].probe))
    remaining = {o.id: o.risk for o in objections}
    out = []
    for items in order:
        for o in items:
            remaining.pop(o.id, None)
        first = items[0]
        out.append(Mitigation(probe=first.probe, objections=[o.id for o in items],
                              persona=first.persona, lines=sorted({o.line for o in items}),
                              title=first.title, action=first.mitigation,
                              risk=max(o.risk for o in items),
                              survival_after=survival(list(remaining.values()))))
    return out


def file_number(doc: Document) -> str:
    """'7F3A 21C0': 8 hex digits of a hash of the proposal's text (not its path)."""
    h = hashlib.sha256("\n".join(ln.raw for ln in doc.lines).encode("utf-8", "replace"))
    hx = h.hexdigest()[:8].upper()
    return f"{hx[:4]} {hx[4:]}"


def analyze(doc: Document, probes: list[Probe] | None = None,
            opts: Options | None = None) -> Report:
    """Run the full panel on a parsed document."""
    opts = opts or Options()
    probes = load_probes() if probes is None else probes
    body = doc.body
    order = {p.id: i for i, p in enumerate(PERSONAS)}
    raised: list[Objection] = []
    for probe in probes:
        raised.extend(run_probe(probe, doc, body))
    raised.sort(key=lambda o: (order.get(o.persona, 99), -o.risk, o.line, o.probe))
    for i, o in enumerate(raised, start=1):
        o.id = f"O{i}"
    seats, verdict = judge(raised, opts)
    return Report(document=doc, objections=raised, seats=seats, verdict=verdict,
                  mitigations=plan_mitigations(raised), probes_checked=len(probes),
                  settings={"kill_under": opts.kill_under, "proceed_at": opts.proceed_at,
                            "kill_votes": opts.kill_votes,
                            "file_number": file_number(doc)})


__all__ = ["Options", "analyze", "file_number", "judge", "level_for", "plan_mitigations",
           "run_probe", "survival"]
