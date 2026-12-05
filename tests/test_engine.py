from __future__ import annotations

from premortem.engine import Options, judge, plan_mitigations, run_probe, survival
from premortem.models import CRITICAL, HIGH, KILL, LOW, MEDIUM, MITIGATE, PROCEED, level_for
from premortem.parse import parse_text

from helpers import example, panel, probe, probe_ids


def _obj(persona: str, sev: int, lik: int, probe_id: str = "p", line: int = 1):
    from premortem.models import Objection

    return Objection(id="", probe=probe_id, persona=persona, title="t", line=line, quote="",
                     severity=sev, likelihood=lik, objection="o", mitigation="m",
                     kind="absent")


def test_survival_takes_half_the_risk_off_what_is_left():
    assert survival([]) == 100.0
    assert survival([25]) == 87.5
    assert survival([20, 20]) == 81.0


def test_risk_levels():
    assert [level_for(r) for r in (25, 20, 16, 15, 12, 8, 6, 1)] == [
        CRITICAL, CRITICAL, HIGH, HIGH, MEDIUM, MEDIUM, LOW, LOW]


def test_present_probe_quotes_the_line_it_targets():
    doc = parse_text("# Bet\n\nIt is shiny.\nAlso plain.\n")
    [o] = run_probe(probe(), doc)
    assert o.line == 3 and o.quote == "It is shiny."
    assert o.objection == "“It is shiny.” is shiny."


def test_unless_suppresses_a_sentence_and_max_hits_caps():
    doc = parse_text("Shiny one. Shiny two. Shiny three but tested.\n")
    hits = run_probe(probe(unless=[r"tested"], max_hits=1), doc)
    assert len(hits) == 1
    assert run_probe(probe(unless=[r"shiny"]), doc) == []


def test_absent_probe_targets_its_anchor_heading():
    doc = parse_text("# Bet\n\n## Rollout\n\nWe launch Monday.\n")
    p = probe(kind="absent", patterns=[r"rollback"], anchor=[r"rollout"])
    [o] = run_probe(p, doc)
    assert o.line == 3 and o.kind == "absent"
    assert run_probe(probe(kind="absent", patterns=[r"monday"]), doc) == []


def test_in_section_limits_where_absent_probes_look():
    doc = parse_text("# Bet\n\nWe have 3 teams.\n\n## Metrics\n\nMore usage.\n")
    p = probe(kind="absent", patterns=[r"\d"], in_section="metric")
    assert len(run_probe(p, doc)) == 1


def test_when_doc_unless_doc_and_boost():
    doc = parse_text("We send emails to all users. It is shiny.\n")
    assert run_probe(probe(when_doc=[r"pricing"]), doc) == []
    assert run_probe(probe(unless_doc=[r"emails"]), doc) == []
    [o] = run_probe(probe(boost=[{"pattern": "all users", "likelihood": 5}]), doc)
    assert o.likelihood == 5  # clamped to the 1-5 scale


def test_seat_votes():
    seats, _ = judge([_obj("cfo", 5, 4), _obj("support-lead", 4, 4), _obj("customer", 2, 2)],
                     Options())
    votes = {s.persona: s.vote for s in seats}
    assert votes["cfo"] == KILL  # critical objection
    assert votes["support-lead"] == MITIGATE  # high objection
    assert votes["customer"] == PROCEED  # one low objection, odds 98%
    assert votes["staff-engineer"] == PROCEED  # no objections


def test_verdict_kill_on_majority_even_with_decent_odds():
    objs = [_obj(p, 5, 4) for p in ("cfo", "staff-engineer", "customer")]
    _, verdict = judge(objs, Options())
    assert verdict.survival > 35 and verdict.code == KILL


def test_verdict_thresholds_are_configurable():
    objs = [_obj("cfo", 3, 3, f"p{i}") for i in range(6)]
    _, v = judge(objs, Options())
    assert v.code == PROCEED and v.survival >= 70
    _, v = judge(objs, Options(proceed_at=80))
    assert v.code == MITIGATE
    _, v = judge(objs, Options(kill_under=90))
    assert v.code == KILL


def test_mitigations_merge_by_probe_and_climb_to_100():
    objs = [_obj("cfo", 4, 4, "a", 3), _obj("cfo", 4, 4, "a", 9), _obj("customer", 2, 2, "b")]
    for i, o in enumerate(objs):
        o.id = f"O{i}"
    plan = plan_mitigations(objs)
    assert [m.probe for m in plan] == ["a", "b"]
    assert plan[0].lines == [3, 9] and plan[0].objections == ["O0", "O1"]
    assert plan[0].survival_after < plan[1].survival_after == 100.0


def test_customer_claims_need_evidence():
    weak = panel("# Bet\n\nCustomers want a dark mode.\n")
    strong = panel("# Bet\n\nIn 9 of 12 interviews, customers want a dark mode.\n")
    assert "cust/unvalidated-claim" in probe_ids(weak)
    assert "cust/unvalidated-claim" not in probe_ids(strong)
    assert weak.unsupported and not strong.unsupported


def test_rollback_plan_suppresses_the_engineer():
    without = panel("# Bet\n\nWe launch to all users on Monday.\n")
    with_flag = panel("# Bet\n\nWe ship behind a feature flag with a kill switch.\n")
    rollback = [o for o in without.objections if o.probe == "eng/no-rollback"]
    assert rollback and rollback[0].risk == 25  # boosted by "all users"
    assert "eng/no-rollback" not in probe_ids(with_flag)


def test_examples_cover_all_three_verdicts():
    assert example("ai-standup-digest").verdict.code == KILL
    assert example("offline-mode").verdict.code == MITIGATE
    assert example("bulk-edit").verdict.code == PROCEED


def test_same_input_same_verdict():
    a, b = example("offline-mode"), example("offline-mode")
    assert [(o.probe, o.line, o.risk) for o in a.objections] == \
        [(o.probe, o.line, o.risk) for o in b.objections]
    assert a.settings["file_number"] == b.settings["file_number"]
    assert a.verdict.survival == b.verdict.survival


def test_objection_ids_follow_seat_order():
    r = example("ai-standup-digest")
    assert [o.id for o in r.objections] == [f"O{i}" for i in range(1, len(r.objections) + 1)]
    order = ["cfo", "staff-engineer", "support-lead", "competitor-pm", "customer"]
    assert [o.persona for o in r.objections] == sorted(
        (o.persona for o in r.objections), key=order.index)
