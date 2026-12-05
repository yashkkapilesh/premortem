from __future__ import annotations

import pytest

from premortem import llm
from premortem.llm import LLMError, apply_llm, build_prompt, parse_reply
from premortem.redact import Redactor
from premortem.redact import apply as apply_redaction
from premortem.report import render

from helpers import example, panel


def test_parse_reply_keeps_known_seats_only():
    text = 'Sure: {"cfo": "Too expensive.", "intern": "hi", "customer": 3}'
    assert parse_reply(text) == {"cfo": "Too expensive."}
    assert parse_reply("no json here") == {}


def test_llm_arguments_never_change_the_verdict(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    r = example("ai-standup-digest")
    before = (r.verdict.code, r.verdict.survival, [s.vote for s in r.seats],
              [(o.id, o.risk) for o in r.objections])
    calls = []

    def fake(url, headers, body):
        calls.append((url, body))
        return {"content": [{"type": "text",
                             "text": '{"cfo": "Price it first.", "customer": "Ask us."}'}]}

    apply_llm(r, "auto", transport=fake, notify=lambda _m: None)
    after = (r.verdict.code, r.verdict.survival, [s.vote for s in r.seats],
             [(o.id, o.risk) for o in r.objections])
    assert before == after
    assert calls[0][0] == "https://api.anthropic.com/v1/messages"
    assert r.seats[0].llm_argument == "Price it first."
    assert "model-written" in render(r, "html").lower()


def test_prompt_sends_redacted_prose_and_objections_only():
    r = panel("# Bet\n\nEmail dana@example.com. Customers want it.\n\n```\nsecret = 1\n```\n")
    apply_redaction(r, Redactor(True))
    prompt = build_prompt(r)
    assert "dana@example.com" not in prompt and "secret" not in prompt
    assert "Customer claim with no evidence" in prompt


def test_no_provider_and_plain_http_are_refused(monkeypatch):
    for var in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "OLLAMA_HOST"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(LLMError, match="needs"):
        apply_llm(example("bulk-edit"), "auto")
    with pytest.raises(LLMError, match="non-HTTPS"):
        llm._check_url("http://example.com/v1")
    llm._check_url("http://localhost:11434/api/chat")  # local Ollama is fine
