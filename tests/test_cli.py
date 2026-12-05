from __future__ import annotations

import json

from premortem.cli import DEMO, main

from helpers import EXAMPLES


def test_demo_runs_without_a_key(capsys):
    assert main(["--demo", "--no-color"]) == 0
    out = capsys.readouterr().out
    assert "4 of 5 seats would kill this bet" in out and "Survival odds" in out


def test_bundled_demo_matches_the_example():
    assert DEMO.read_text(encoding="utf-8") == \
        (EXAMPLES / "ai-standup-digest.md").read_text(encoding="utf-8")


def test_out_dir_writes_every_artifact(tmp_path):
    out = tmp_path / "out"
    assert main([str(EXAMPLES / "offline-mode.md"), "--out-dir", str(out), "-q"]) == 0
    names = sorted(p.name for p in out.iterdir())
    assert names == ["offline-mode.badge.md", "offline-mode.premortem.html",
                     "offline-mode.premortem.json", "offline-mode.premortem.md",
                     "offline-mode.premortem.svg", "premortem.sarif", "summary.json"]
    summary = json.loads((out / "summary.json").read_text())
    assert summary["proposals"][0]["verdict"] == "mitigate"


def test_gates(capsys):
    kill = str(EXAMPLES / "ai-standup-digest.md")
    good = str(EXAMPLES / "bulk-edit.md")
    assert main([kill, "-q", "--fail-on", "kill"]) == 1
    assert main([good, "-q", "--fail-on", "mitigate"]) == 0
    assert main([good, "-q", "--fail-under", "99"]) == 1
    assert "gate failed" in capsys.readouterr().err


def test_input_errors_exit_2(tmp_path, capsys):
    assert main([str(tmp_path / "missing.md")]) == 2
    assert main([]) == 2
    assert main(["--demo", "--seats", "intern"]) == 2
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert main(["--demo", "--probes", str(bad)]) == 2
    assert "error" in capsys.readouterr().err


def test_seats_and_list_probes(capsys):
    assert main(["--demo", "-f", "json", "--seats", "cfo"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert {o["persona"] for o in data["objections"]} == {"cfo"}
    assert main(["--list-probes"]) == 0
    assert "eng/no-rollback" in capsys.readouterr().out


def test_output_file(tmp_path):
    target = tmp_path / "r.html"
    assert main(["--demo", "-f", "html", "-o", str(target)]) == 0
    assert target.read_text(encoding="utf-8").startswith("<!DOCTYPE html>")
