"""Markdown: the kill memo, ready to paste into a doc, an issue or a PR comment."""

from __future__ import annotations

from ..badge import badge_markdown
from ..models import VOTE_WORDS, Report
from .words import causes, context, finding, pct, premise, required, seat_name


def _cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def render_markdown(report: Report) -> str:
    v = report.verdict
    doc = report.document
    out = [f"# {finding(report)}", "",
           badge_markdown(v.code, v.survival), "",
           context(report), "",
           f"**Verdict: {v.label}.** " + " ".join(v.reasons), "",
           "## Kill memo", "",
           f"{premise(report)}", ""]
    for i, o in enumerate(causes(report), start=1):
        out.append(f"{i}. **{o.title}** ({seat_name(o.persona, lower=True)}, line {o.line}, "
                   f"risk {o.risk}). {o.objection}")
    if report.unsupported:
        out += ["", "Unsupported claims (would be redacted from the decision record until "
                    "sourced):", ""]
        out += [f"- Line {o.line}: “{o.quote}”" for o in report.unsupported]
    need = required(report)
    out += ["", "## The panel", "", "| Seat | Vote | Objections | Worst risk |",
            "|---|---|--:|--:|"]
    for s in report.seats:
        out.append(f"| {s.name} | {VOTE_WORDS[s.vote]} | {len(s.objections)} | "
                   f"{s.worst or '-'} |")
    if report.mitigations:
        out += ["", "## Mitigations, biggest gain first", ""]
        if need:
            out.append(f"The first {len(need)} lift survival odds from {pct(v.survival)}% to "
                       f"{pct(need[-1].survival_after)}%, past the proceed line.")
            out.append("")
        out += ["| # | Fix | Seat | Lines | Survival after |", "|--:|---|---|---|--:|"]
        for i, m in enumerate(report.mitigations, start=1):
            lines = ", ".join(str(n) for n in m.lines)
            out.append(f"| {i} | {_cell(m.action)} | {seat_name(m.persona)} | {lines} | "
                       f"{pct(m.survival_after)}% |")
    if report.objections:
        out += ["", "## Objections", ""]
        for s in report.seats:
            mine = [report.objection(oid) for oid in s.objections]
            if not mine:
                continue
            out += [f"### {s.name}: {VOTE_WORDS[s.vote]}", ""]
            for o in mine:
                out.append(f"- **L{o.line} · {o.title}** ({o.level}, severity {o.severity} x "
                           f"likelihood {o.likelihood} = {o.risk}). {o.objection} "
                           f"*Fix:* {o.mitigation}")
            if s.llm_argument:
                out += ["", f"> Model-written argument (not scored): {s.llm_argument}"]
            out.append("")
    out += ["---", "",
            f"Generated locally by [premortem](https://github.com/yashkkapilesh/premortem) from "
            f"`{doc.path}` with {report.probes_checked} deterministic probes. Same input, same "
            "verdict."]
    if report.llm_note:
        out += ["", report.llm_note]
    return "\n".join(out) + "\n"
