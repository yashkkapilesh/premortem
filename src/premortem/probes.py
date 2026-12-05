"""The probe library: plain JSON data, one file per persona, validated on load.

A probe is one question a seat asks of every proposal. Two kinds:

- ``absent``: fires once when none of ``patterns`` appears in the proposal (optionally only
  within sections whose heading matches ``in_section``). It targets the first heading that
  matches ``anchor``, or the title line.
- ``present``: fires for each sentence that matches ``patterns`` and none of ``unless``
  (up to ``max_hits``). It targets that sentence's line.

Both kinds are skipped when ``when_doc`` is given and nothing matches it, or when anything in
``unless_doc`` matches. ``boost`` raises severity or likelihood when a pattern is present.
Patterns are case-insensitive regular expressions. See CONTRIBUTING.md to add one.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

from .personas import BY_ID

KINDS = ("absent", "present")
MAX_PATTERN = 600
MAX_FILE = 512 * 1024
_REQUIRED = ("id", "persona", "title", "kind", "patterns", "severity", "likelihood",
             "objection", "mitigation")


@dataclass
class Boost:
    pattern: re.Pattern[str]
    severity: int = 0
    likelihood: int = 0


@dataclass
class Probe:
    id: str
    persona: str
    title: str
    kind: str
    patterns: list[re.Pattern[str]]
    severity: int
    likelihood: int
    objection: str
    mitigation: str
    unless: list[re.Pattern[str]] = field(default_factory=list)
    unless_doc: list[re.Pattern[str]] = field(default_factory=list)
    when_doc: list[re.Pattern[str]] = field(default_factory=list)
    anchor: list[re.Pattern[str]] = field(default_factory=list)
    in_section: re.Pattern[str] | None = None
    boost: list[Boost] = field(default_factory=list)
    max_hits: int = 3
    unsupported: bool = False
    tags: list[str] = field(default_factory=list)


def _compile(pattern: Any, where: str) -> re.Pattern[str]:
    if not isinstance(pattern, str) or not pattern or len(pattern) > MAX_PATTERN:
        raise ValueError(f"{where}: pattern must be a non-empty string of at most "
                         f"{MAX_PATTERN} characters")
    try:
        return re.compile(pattern, re.IGNORECASE)
    except re.error as exc:
        raise ValueError(f"{where}: invalid regex {pattern!r}: {exc}") from None


def _patterns(data: dict[str, Any], key: str, where: str) -> list[re.Pattern[str]]:
    value = data.get(key, [])
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        raise ValueError(f"{where}: '{key}' must be a list of regex strings")
    return [_compile(v, f"{where}.{key}") for v in value]


def _level(value: Any, where: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 5:
        raise ValueError(f"{where}: must be an integer from 1 to 5")
    return value


def probe_from_dict(data: dict[str, Any], where: str = "probe") -> Probe:
    """Validate one probe dict and compile its patterns. Raises ValueError."""
    if not isinstance(data, dict):
        raise ValueError(f"{where}: must be an object")
    missing = [k for k in _REQUIRED if k not in data]
    if missing:
        raise ValueError(f"{where}: missing {', '.join(missing)}")
    pid = str(data["id"])
    where = f"{where} {pid}"
    if data["persona"] not in BY_ID:
        raise ValueError(f"{where}: unknown persona {data['persona']!r} "
                         f"(use one of {', '.join(BY_ID)})")
    if data["kind"] not in KINDS:
        raise ValueError(f"{where}: kind must be 'absent' or 'present'")
    patterns = _patterns(data, "patterns", where)
    if not patterns:
        raise ValueError(f"{where}: needs at least one pattern")
    boosts = []
    for i, b in enumerate(data.get("boost", [])):
        if not isinstance(b, dict) or "pattern" not in b:
            raise ValueError(f"{where}.boost[{i}]: needs a 'pattern'")
        boosts.append(Boost(_compile(b["pattern"], f"{where}.boost[{i}]"),
                            int(b.get("severity", 0)), int(b.get("likelihood", 0))))
    max_hits = data.get("max_hits", 3)
    if not isinstance(max_hits, int) or not 1 <= max_hits <= 20:
        raise ValueError(f"{where}: max_hits must be an integer from 1 to 20")
    in_section = data.get("in_section")
    return Probe(
        id=pid, persona=data["persona"], title=str(data["title"])[:120], kind=data["kind"],
        patterns=patterns,
        severity=_level(data["severity"], f"{where}.severity"),
        likelihood=_level(data["likelihood"], f"{where}.likelihood"),
        objection=str(data["objection"])[:600], mitigation=str(data["mitigation"])[:600],
        unless=_patterns(data, "unless", where), unless_doc=_patterns(data, "unless_doc", where),
        when_doc=_patterns(data, "when_doc", where), anchor=_patterns(data, "anchor", where),
        in_section=_compile(in_section, f"{where}.in_section") if in_section else None,
        boost=boosts, max_hits=max_hits, unsupported=bool(data.get("unsupported", False)),
        tags=[str(t) for t in data.get("tags", [])][:8],
    )


def _load_json(text: str, where: str) -> list[Probe]:
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise ValueError(f"{where}: not valid JSON: {exc}") from None
    items = data.get("probes") if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError(f"{where}: expected a list of probes or {{\"probes\": [...]}}")
    return [probe_from_dict(item, f"{where}[{i}]") for i, item in enumerate(items)]


def builtin_probes() -> list[Probe]:
    """The bundled library, in persona order."""
    out: list[Probe] = []
    pkg = resources.files("premortem").joinpath("probes")
    for pid in BY_ID:
        out.extend(_load_json(pkg.joinpath(f"{pid}.json").read_text(encoding="utf-8"),
                              f"probes/{pid}.json"))
    return out


def load_probes(extra: list[str] | None = None, only: set[str] | None = None,
                disable: set[str] | None = None) -> list[Probe]:
    """Built-in probes plus any extra JSON files. Extra probes with an existing id replace it."""
    probes = builtin_probes()
    for path in extra or []:
        p = Path(path)
        if p.stat().st_size > MAX_FILE:
            raise ValueError(f"{p}: probe file larger than {MAX_FILE // 1024} KiB")
        for probe in _load_json(p.read_text(encoding="utf-8"), str(p)):
            probes = [q for q in probes if q.id != probe.id] + [probe]
    if only:
        probes = [p for p in probes if p.persona in only]
    if disable:
        probes = [p for p in probes if p.id not in disable]
    ids = [p.id for p in probes]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate probe ids: {', '.join(sorted(dupes))}")
    return probes
