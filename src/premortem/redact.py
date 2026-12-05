"""Optional redaction of personal data in reports and LLM payloads (``--redact``)."""

from __future__ import annotations

import re

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")


class Redactor:
    def __init__(self, enabled: bool = False, names: list[str] | None = None) -> None:
        self.enabled = enabled
        self.names = [n.strip() for n in (names or []) if n.strip()]
        self._names_re = (
            re.compile(r"\b(?:" + "|".join(re.escape(n) for n in self.names) + r")\b",
                       re.IGNORECASE) if self.names else None
        )

    def __call__(self, text: str) -> str:
        if not self.enabled or not text:
            return text
        text = EMAIL.sub("[email]", text)
        text = PHONE.sub(lambda m: "[phone]" if sum(c.isdigit() for c in m.group(0)) >= 9
                         else m.group(0), text)
        if self._names_re:
            text = self._names_re.sub("[name]", text)
        return text


def apply(report, redactor: Redactor) -> None:  # type: ignore[no-untyped-def]
    """Redact emails, phone numbers and listed names in every rendered string, in place."""
    if not redactor.enabled:
        return
    doc = report.document
    doc.title = redactor(doc.title)
    for ln in doc.lines:
        ln.text = redactor(ln.text)
        ln.raw = redactor(ln.raw)
        ln.section = redactor(ln.section)
    for s in doc.sentences:
        s.text = redactor(s.text)
        s.section = redactor(s.section)
    for o in report.objections:
        o.quote = redactor(o.quote)
        o.objection = redactor(o.objection)
        o.mitigation = redactor(o.mitigation)
    for m in report.mitigations:
        m.action = redactor(m.action)
    for seat in report.seats:
        seat.argument = redactor(seat.argument)
