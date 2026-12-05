"""Machine-readable JSON (stable keys; used by the Agent Skill and CI)."""

from __future__ import annotations

import json
from typing import Any

from .. import __version__
from ..badge import badge_markdown
from ..models import VOTE_WORDS, Report
from .words import cause, context, finding, required, stamp


def to_dict(report: Report) -> dict[str, Any]:
    v = report.verdict
    top = cause(report)
    return {
        "tool": "premortem",
        "version": __version__,
        "document": {"path": report.document.path, "title": report.document.title,
                     "file_number": report.settings.get("file_number", "")},
        "finding": finding(report),
        "context": context(report),
        "verdict": {"code": v.code, "label": v.label, "stamp": " ".join(stamp(report)).strip(),
                    "survival": v.survival, "reasons": v.reasons,
                    "fixes_to_proceed": len(required(report))},
        "cause_of_failure": top.id if top else None,
        "counts": {"objections": len(report.objections),
                   "critical": report.count("critical"), "high": report.count("high"),
                   "medium": report.count("medium"), "low": report.count("low"),
                   "unsupported_claims": len(report.unsupported),
                   "probes_checked": report.probes_checked},
        "seats": [{"persona": s.persona, "name": s.name, "vote": s.vote,
                   "vote_words": VOTE_WORDS[s.vote], "survival": s.survival,
                   "worst_risk": s.worst, "objections": s.objections, "argument": s.argument,
                   **({"llm_argument": s.llm_argument} if s.llm_argument else {})}
                  for s in report.seats],
        "objections": [{"id": o.id, "persona": o.persona, "probe": o.probe, "title": o.title,
                        "line": o.line, "quote": o.quote, "severity": o.severity,
                        "likelihood": o.likelihood, "risk": o.risk, "level": o.level,
                        "kind": o.kind, "unsupported_claim": o.unsupported,
                        "objection": o.objection, "mitigation": o.mitigation, "tags": o.tags}
                       for o in report.objections],
        "mitigations": [{"rank": i, "probe": m.probe, "persona": m.persona,
                         "objections": m.objections, "lines": m.lines, "title": m.title,
                         "action": m.action, "worst_risk": m.risk,
                         "survival_after": m.survival_after}
                        for i, m in enumerate(report.mitigations, start=1)],
        "settings": {k: v for k, v in report.settings.items() if k != "file_number"},
        "badge": badge_markdown(v.code, v.survival),
        **({"llm_note": report.llm_note} if report.llm_note else {}),
    }


def render_json(report: Report) -> str:
    return json.dumps(to_dict(report), indent=2, ensure_ascii=False) + "\n"
