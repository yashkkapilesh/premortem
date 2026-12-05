"""SARIF 2.1.0: one result per objection, so proposals in a repo get code-scanning alerts."""

from __future__ import annotations

import json

from .. import __version__
from ..models import CRITICAL, HIGH, Report
from ..personas import BY_ID
from ..probes import builtin_probes

_LEVEL = {CRITICAL: "error", HIGH: "warning"}


def render_sarif(reports: list[Report]) -> str:
    probes = {p.id: p for p in builtin_probes()}
    used: dict[str, dict] = {}
    results = []
    for r in reports:
        for o in r.objections:
            if o.probe not in used:
                p = probes.get(o.probe)
                used[o.probe] = {
                    "id": o.probe, "name": o.probe.replace("/", "-"),
                    "shortDescription": {"text": o.title},
                    "fullDescription": {"text": f"{BY_ID[o.persona].name}: {o.title}"},
                    "help": {"text": p.mitigation if p else o.mitigation},
                    "properties": {"persona": o.persona, "tags": o.tags},
                }
            results.append({
                "ruleId": o.probe,
                "level": _LEVEL.get(o.level, "note"),
                "message": {"text": f"{BY_ID[o.persona].name} ({o.level}, risk {o.risk}): "
                                    f"{o.objection} Fix: {o.mitigation}"},
                "locations": [{"physicalLocation": {
                    "artifactLocation": {"uri": r.document.path},
                    "region": {"startLine": max(1, o.line)}}}],
                "properties": {"severity": o.severity, "likelihood": o.likelihood,
                               "risk": o.risk},
            })
    doc = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{"tool": {"driver": {"name": "premortem", "version": __version__,
                                      "informationUri": "https://github.com/yashkkapilesh/premortem",
                                      "rules": list(used.values())}},
                  "results": results}],
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
