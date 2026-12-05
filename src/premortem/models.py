"""Plain data classes shared by the engine and every renderer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

KILL = "kill"
MITIGATE = "mitigate"
PROCEED = "proceed"

VERDICT_LABELS = {
    KILL: "Kill",
    MITIGATE: "Proceed with mitigations",
    PROCEED: "Proceed",
}
VOTE_WORDS = {KILL: "kill", MITIGATE: "fix first", PROCEED: "back it"}

CRITICAL, HIGH, MEDIUM, LOW = "critical", "high", "medium", "low"
LEVELS = (CRITICAL, HIGH, MEDIUM, LOW)


def level_for(risk: int) -> str:
    """Risk band for severity x likelihood (1 to 25)."""
    if risk >= 20:
        return CRITICAL
    if risk >= 15:
        return HIGH
    if risk >= 8:
        return MEDIUM
    return LOW


@dataclass
class Line:
    """One source line of the proposal."""

    no: int
    raw: str
    text: str  # markdown stripped
    kind: str  # heading | text | item | quote | table | code | blank
    section: str = ""
    level: int = 0


@dataclass
class Sentence:
    line: int
    text: str
    section: str = ""


@dataclass
class Document:
    path: str
    title: str
    lines: list[Line] = field(default_factory=list)
    sentences: list[Sentence] = field(default_factory=list)

    @property
    def body(self) -> str:
        """All prose text (headings included, code excluded), one line per source line."""
        return "\n".join(ln.text for ln in self.lines if ln.kind not in ("code", "blank"))

    def line(self, no: int) -> Line | None:
        if 1 <= no <= len(self.lines):
            return self.lines[no - 1]
        return None


@dataclass
class Objection:
    id: str
    probe: str
    persona: str
    title: str
    line: int
    quote: str
    severity: int
    likelihood: int
    objection: str
    mitigation: str
    kind: str  # absent | present
    unsupported: bool = False
    tags: list[str] = field(default_factory=list)

    @property
    def risk(self) -> int:
        return self.severity * self.likelihood

    @property
    def level(self) -> str:
        return level_for(self.risk)


@dataclass
class Seat:
    persona: str
    name: str
    short: str
    stance: str
    vote: str
    objections: list[str] = field(default_factory=list)
    survival: float = 100.0
    worst: int = 0
    argument: str = ""  # deterministic one-paragraph argument
    llm_argument: str = ""  # optional, from --llm; never changes the score


@dataclass
class Mitigation:
    """One fix. Several objections from the same probe share one mitigation."""

    probe: str
    objections: list[str]
    persona: str
    lines: list[int]
    title: str
    action: str
    risk: int  # the worst risk among its objections
    survival_after: float  # cumulative: this fix and every fix ranked above it


@dataclass
class Verdict:
    code: str
    survival: float
    reasons: list[str] = field(default_factory=list)

    @property
    def label(self) -> str:
        return VERDICT_LABELS[self.code]


@dataclass
class Report:
    document: Document
    objections: list[Objection]
    seats: list[Seat]
    verdict: Verdict
    mitigations: list[Mitigation]
    probes_checked: int = 0
    settings: dict[str, Any] = field(default_factory=dict)
    llm_note: str = ""

    def objection(self, oid: str) -> Objection:
        for o in self.objections:
            if o.id == oid:
                return o
        raise KeyError(oid)

    @property
    def unsupported(self) -> list[Objection]:
        """Objections that target an unsupported claim (redacted in the memo)."""
        seen: set[tuple[int, str]] = set()
        out = []
        for o in self.objections:
            if o.unsupported and (o.line, o.quote) not in seen:
                seen.add((o.line, o.quote))
                out.append(o)
        return out

    def count(self, level: str) -> int:
        return sum(1 for o in self.objections if o.level == level)

    def votes(self, code: str) -> int:
        return sum(1 for s in self.seats if s.vote == code)
