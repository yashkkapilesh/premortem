from __future__ import annotations

from pathlib import Path

from premortem.engine import Options, analyze
from premortem.models import Report
from premortem.parse import parse_text
from premortem.probes import Probe, probe_from_dict

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def panel(md: str, probes: list[Probe] | None = None, **opts: float) -> Report:
    return analyze(parse_text(md, "bet.md"), probes, Options(**opts))  # type: ignore[arg-type]


def example(name: str) -> Report:
    path = EXAMPLES / f"{name}.md"
    return analyze(parse_text(path.read_text(encoding="utf-8"), f"examples/{name}.md"))


def probe(**overrides: object) -> Probe:
    data: dict[str, object] = {
        "id": "test/probe", "persona": "cfo", "title": "Test probe", "kind": "present",
        "patterns": [r"\bshiny\b"], "severity": 3, "likelihood": 3,
        "objection": "“{quote}” is shiny.", "mitigation": "Make it dull.",
    }
    data.update(overrides)
    return probe_from_dict(data)


def probe_ids(report: Report) -> set[str]:
    return {o.probe for o in report.objections}
