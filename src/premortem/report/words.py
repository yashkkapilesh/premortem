"""The words every surface shares: the finding, its context, the stamp and the memo lines.

Pure functions of the report, so the HTML, the card, the terminal and Markdown always agree.
"""

from __future__ import annotations

from ..models import KILL, MITIGATE, PROCEED, Mitigation, Objection, Report
from ..personas import BY_ID, PERSONAS

_ORDER = {p.id: i for i, p in enumerate(PERSONAS)}
_NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}


def pct(value: float) -> int:
    return round(value)


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def lower_first(text: str) -> str:
    """'No rollback plan' -> 'no rollback plan', but 'AI anyone can rent' stays."""
    if len(text) > 1 and text[0].isupper() and not text[1].isupper():
        return text[0].lower() + text[1:]
    return text


def seat_name(persona: str, lower: bool = False) -> str:
    p = BY_ID.get(persona)
    name = p.name if p else persona
    return name if not lower or name == "CFO" else name[0].lower() + name[1:]


def required(report: Report) -> list[Mitigation]:
    """The fewest top-ranked fixes that lift survival odds to the proceed line."""
    line = float(report.settings.get("proceed_at", 70))
    if report.verdict.survival >= line:
        return []
    for i, m in enumerate(report.mitigations, start=1):
        if m.survival_after >= line:
            return report.mitigations[:i]
    return list(report.mitigations)


def cause(report: Report) -> Objection | None:
    """The single most likely cause of failure: the riskiest objection."""
    if not report.objections:
        return None
    return min(report.objections, key=lambda o: (-o.risk, _ORDER.get(o.persona, 9), o.line))


def finding(report: Report) -> str:
    """The finding, used as the title of every surface."""
    v = report.verdict.code
    seats = len(report.seats)
    if v == KILL:
        kills = report.votes(KILL)
        if kills:
            return f"{kills} of {seats} seats would kill this bet"
        return "Too many small risks: kill this bet"
    if v == MITIGATE:
        n = len(required(report)) or len(report.mitigations)
        return f"Proceed only after {plural(n, 'fix', 'fixes')}"
    backs = report.votes(PROCEED)
    if backs == seats:
        return f"All {_NUMBERS.get(seats, seats)} seats back this bet"
    return f"{backs} of {seats} seats back this bet"


def context(report: Report) -> str:
    """One sentence of context under the finding."""
    odds = pct(report.verdict.survival)
    top = cause(report)
    if top is None:
        return (f"None of the {report.probes_checked} probes found a gap in "
                f"“{report.document.title}”. Survival odds {odds}%.")
    where = f"line {top.line}"
    lead = "The most likely cause of failure" if report.verdict.code != PROCEED else \
        "The biggest remaining risk"
    return (f"Survival odds {odds}%. {lead}: {lower_first(top.title)}, raised by the "
            f"{seat_name(top.persona, lower=True)} ({where}).")


def stamp(report: Report) -> tuple[str, str]:
    """The stamp's main word and its small second line."""
    v = report.verdict.code
    if v == KILL:
        return "KILL", ""
    if v == MITIGATE:
        return "PROCEED", "WITH MITIGATIONS"
    return "PROCEED", ""


def tally(report: Report) -> str:
    """'4 kill, 1 fix first, 0 back it'."""
    return (f"{report.votes(KILL)} kill, {report.votes(MITIGATE)} fix first, "
            f"{report.votes(PROCEED)} back it")


def causes(report: Report, n: int = 3) -> list[Objection]:
    """The top ``n`` objections from different probes, riskiest first."""
    out: list[Objection] = []
    seen: set[str] = set()
    for o in sorted(report.objections,
                    key=lambda o: (-o.risk, _ORDER.get(o.persona, 9), o.line)):
        if o.probe in seen:
            continue
        seen.add(o.probe)
        out.append(o)
        if len(out) == n:
            break
    return out


def premise(report: Report) -> str:
    """The pre-mortem's opening line."""
    if not report.objections:
        return (f"It is six months after launch. If “{report.document.title}” failed, "
                "the panel could not find the reason in the proposal.")
    if report.verdict.code == PROCEED:
        return (f"It is six months after launch. If “{report.document.title}” failed, "
                "the panel's best guesses would be:")
    return (f"It is six months after launch and “{report.document.title}” has failed. "
            "The panel's most likely reasons:")


def upside(report: Report, n: int = 5) -> tuple[int, float, float]:
    """(fixes, survival now, survival after the top ``n`` fixes)."""
    fixes = report.mitigations[:n]
    after = fixes[-1].survival_after if fixes else report.verdict.survival
    return len(fixes), report.verdict.survival, after
