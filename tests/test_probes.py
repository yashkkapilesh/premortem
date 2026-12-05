from __future__ import annotations

import json

import pytest

from premortem.personas import PERSONAS
from premortem.probes import builtin_probes, load_probes, probe_from_dict

from helpers import probe


def test_builtin_library_covers_every_seat():
    probes = builtin_probes()
    assert len(probes) >= 40
    for p in PERSONAS:
        assert sum(1 for q in probes if q.persona == p.id) >= 7, p.id
    assert len({p.id for p in probes}) == len(probes)


def test_every_builtin_probe_has_words_and_valid_levels():
    for p in builtin_probes():
        assert p.objection and p.mitigation and p.title
        assert 1 <= p.severity <= 5 and 1 <= p.likelihood <= 5
        assert "—" not in p.objection  # house style: no em-dash asides


@pytest.mark.parametrize("bad, message", [
    ({"persona": "intern"}, "unknown persona"),
    ({"kind": "maybe"}, "kind must be"),
    ({"patterns": ["("]}, "invalid regex"),
    ({"severity": 9}, "1 to 5"),
    ({"patterns": []}, "at least one pattern"),
])
def test_validation_errors(bad, message):
    with pytest.raises(ValueError, match=message):
        probe(**bad)


def test_missing_fields_are_reported():
    with pytest.raises(ValueError, match="missing"):
        probe_from_dict({"id": "x"})


def test_extra_file_adds_and_replaces(tmp_path):
    extra = tmp_path / "team.json"
    extra.write_text(json.dumps({"probes": [
        {"id": "cfo/no-cost-estimate", "persona": "cfo", "title": "Replaced", "kind": "absent",
         "patterns": ["budget"], "severity": 1, "likelihood": 1, "objection": "o",
         "mitigation": "m"},
        {"id": "team/legal", "persona": "customer", "title": "Legal", "kind": "absent",
         "patterns": ["legal review"], "severity": 2, "likelihood": 2, "objection": "o",
         "mitigation": "m"},
    ]}), encoding="utf-8")
    probes = {p.id: p for p in load_probes([str(extra)])}
    assert probes["cfo/no-cost-estimate"].title == "Replaced"
    assert "team/legal" in probes


def test_only_seats_and_disable():
    probes = load_probes(only={"cfo"}, disable={"cfo/vague-metric"})
    assert {p.persona for p in probes} == {"cfo"}
    assert "cfo/vague-metric" not in {p.id for p in probes}
