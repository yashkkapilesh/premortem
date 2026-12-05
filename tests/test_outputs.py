from __future__ import annotations

import json
import re

from premortem.badge import badge_url
from premortem.redact import Redactor
from premortem.redact import apply as apply_redaction
from premortem.report import render
from premortem.report.card import short_title
from premortem.report.common import fit_headline, truncate, truncate_words, wrap
from premortem.report.html import CSP
from premortem.report.words import finding, required

from helpers import example, panel

EVIL = ('# Proposal: <script>alert(1)</script> 1 < 2 & "quotes"\n\n'
        'Customers want <img src=x onerror=alert(2)> badly, 3 < 4 > 2.\n'
        'We launch to all users on Monday.\n')


def test_html_is_self_contained_and_escaped():
    out = render(panel(EVIL), "html")
    assert CSP in out
    assert "<script" not in out and "<img" not in out
    assert "1 &lt; 2 &amp; &quot;quotes&quot;" in out and "3 &lt; 4 &gt; 2" in out
    assert "http://" not in out.replace("http://www.w3.org", "")
    assert "font-src data:" in out and "@font-face" in out


def test_html_redacts_unsupported_claims_and_marks_lines():
    r = example("ai-standup-digest")
    out = render(r, "html")
    assert out.count('class="redact"') >= len(r.unsupported)
    assert 'id="L35" class="hit"' in out  # the line the rollback objection targets
    assert "Stamped kill" in out


def test_svg_card_renders_at_full_size_and_escapes():
    out = render(panel(EVIL), "svg")
    assert out.startswith('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" '
                          'viewBox="0 0 1200 630"')
    assert '<rect width="1200" height="630"' in out
    assert "<script" not in out and "1 &lt; 2 &amp; &quot;quotes&quot;" in out
    assert "data:font/woff2;base64," in out
    assert "<image" not in out and "href=" not in out


def test_svg_long_titles_are_truncated():
    md = "# Proposal: " + "A very long bet name that keeps going " * 6 + "\n\nText.\n"
    out = render(panel(md), "svg")
    assert "…" in out


def test_text_fits_80_columns_and_has_no_colour_by_default():
    for name in ("ai-standup-digest", "offline-mode", "bulk-edit"):
        out = render(example(name), "text")
        assert "\033[" not in out
        assert max(len(line) for line in out.splitlines()) <= 80, name


def test_text_colour_when_asked():
    out = render(example("ai-standup-digest"), "text", color=True)
    assert "\033[1m" in out and "\033[0m" in out


def test_markdown_json_sarif_and_badge():
    r = example("offline-mode")
    md = render(r, "md")
    assert md.startswith(f"# {finding(r)}") and "## Kill memo" in md
    data = json.loads(render(r, "json"))
    assert data["verdict"]["code"] == "mitigate"
    assert data["verdict"]["fixes_to_proceed"] == len(required(r))
    assert len(data["objections"]) == len(r.objections)
    sarif = json.loads(render(r, "sarif"))
    assert sarif["version"] == "2.1.0"
    assert len(sarif["runs"][0]["results"]) == len(r.objections)
    assert render(r, "badge").startswith("![premortem: proceed with mitigations, 54% survival]")
    assert badge_url("kill", 11.3).endswith("-red") and "11%25" in badge_url("kill", 11.3)


def test_findings_read_as_sentences():
    assert finding(example("ai-standup-digest")) == "4 of 5 seats would kill this bet"
    assert re.fullmatch(r"Proceed only after \d+ fix(es)?", finding(example("offline-mode")))
    assert finding(example("bulk-edit")) == "All five seats back this bet"


def test_required_fixes_reach_the_proceed_line():
    r = example("offline-mode")
    need = required(r)
    assert need and need[-1].survival_after >= 70
    assert len(need) == 1 or need[-2].survival_after < 70


def test_text_fitting_helpers():
    assert truncate("hello world", 8) == "hello w…"
    assert truncate_words("the quick brown fox jumps", 15) == "the quick…"
    assert wrap("one two three four five six", 9, 2) == ["one two", "three fo…"]
    size, lines = fit_headline("4 of 5 seats would kill this bet", 520, (60, 56, 52, 48), 2)
    assert len(lines) <= 2 and size in (60, 56, 52, 48)
    size, lines = fit_headline("x" * 400, 520, (60, 48), 2)
    assert size == 48 and lines[-1].endswith("…")
    assert short_title("Proposal: Offline mode") == "Offline mode"


def test_redaction_masks_people_and_contacts():
    md = "# Bet\n\nAsk Dana at dana@example.com or +1 415 555 0100. Customers want it.\n"
    r = panel(md)
    apply_redaction(r, Redactor(True, ["Dana"]))
    out = render(r, "html") + render(r, "md") + render(r, "json")
    assert "dana@example.com" not in out and "555 0100" not in out
    assert "Dana" not in out and "[email]" in out
