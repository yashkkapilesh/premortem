"""Optional bring-your-own-key LLM pass (``--llm``). Never runs by default.

What is sent: the proposal's prose (headings, paragraphs and lists; code blocks dropped;
after ``--redact`` if set; at most 12,000 characters), the fixed persona briefs, and each
seat's deterministic objections. Nothing else.

What comes back: one short argument per seat, written in that seat's voice. It is stored
next to the deterministic argument and labelled as model-written. It never changes an
objection, a risk, a vote, the survival odds or the verdict.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

from .models import Report
from .personas import BY_ID, PERSONAS

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"
TIMEOUT = 60
MAX_PROPOSAL_CHARS = 12_000
MAX_ARGUMENT_CHARS = 900

Transport = Callable[[str, dict[str, str], dict[str, Any]], dict[str, Any]]

SYSTEM = (
    "You run a pre-mortem panel for a product proposal. Five seats each attack the proposal "
    "from their own angle. For each seat you are given its brief and the objections a "
    "deterministic rule engine already raised. Write that seat's argument: 2 to 4 sentences, "
    "first person, in its voice, grounded only in the proposal text and the listed objections. "
    "Do not invent facts, numbers or customers. Do not give a verdict, a score or a vote. "
    "Critique the proposal, never the people who wrote it. Reply with ONLY a JSON object "
    'mapping seat id to argument, e.g. {"cfo": "...", "staff-engineer": "..."}.'
)


class LLMError(RuntimeError):
    pass


def detect_provider(explicit: str | None = None) -> str | None:
    if explicit and explicit != "auto":
        return explicit
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    if os.environ.get("OLLAMA_HOST"):
        return "ollama"
    return None


def proposal_text(report: Report) -> str:
    text = report.document.body
    return text[:MAX_PROPOSAL_CHARS]


def build_prompt(report: Report) -> str:
    seats = []
    for p in PERSONAS:
        mine = [o for o in report.objections if o.persona == p.id]
        seats.append({
            "id": p.id, "seat": p.name, "brief": p.voice,
            "objections": [{"line": o.line, "title": o.title, "objection": o.objection}
                           for o in mine],
        })
    return ("Proposal:\n<<<\n" + proposal_text(report) + "\n>>>\n\nSeats:\n"
            + json.dumps(seats, ensure_ascii=False, indent=1))


def _check_url(url: str) -> None:
    u = urlparse(url)
    local = u.hostname in ("localhost", "127.0.0.1", "::1")
    if u.scheme != "https" and not (u.scheme == "http" and local):
        raise LLMError(f"refusing non-HTTPS endpoint: {url} (http is allowed for localhost only)")


def _http_post(url: str, headers: dict[str, str], body: dict[str, Any]) -> dict[str, Any]:
    _check_url(url)
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST",  # noqa: S310 (scheme checked)
                                 headers={"content-type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:  # noqa: S310
            return json.loads(resp.read(5 * 1024 * 1024).decode("utf-8"))
    except Exception as exc:  # network, HTTP or JSON errors; never echo headers (keys)
        raise LLMError(f"LLM request failed: {type(exc).__name__}: {exc}") from None


def request(provider: str, model: str | None, prompt: str,
            transport: Transport | None = None) -> tuple[str, str]:
    """Send the prompt; return (reply text, model used)."""
    post = transport or _http_post
    if provider == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMError("ANTHROPIC_API_KEY is not set")
        model = model or os.environ.get("PREMORTEM_MODEL") or DEFAULT_ANTHROPIC_MODEL
        resp = post("https://api.anthropic.com/v1/messages",
                    {"x-api-key": key, "anthropic-version": "2023-06-01"},
                    {"model": model, "max_tokens": 1500, "system": SYSTEM,
                     "messages": [{"role": "user", "content": prompt}]})
        text = "".join(b.get("text", "") for b in resp.get("content", []) if isinstance(b, dict))
        return text, model
    if provider == "openai":
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise LLMError("OPENAI_API_KEY is not set")
        model = model or os.environ.get("PREMORTEM_MODEL") or os.environ.get("OPENAI_MODEL")
        if not model:
            raise LLMError("set --model, PREMORTEM_MODEL or OPENAI_MODEL for the openai provider")
        base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        resp = post(f"{base}/chat/completions", {"authorization": f"Bearer {key}"},
                    {"model": model, "temperature": 0,
                     "messages": [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": prompt}]})
        try:
            return resp["choices"][0]["message"]["content"], model
        except (KeyError, IndexError, TypeError):
            raise LLMError("unexpected response from the openai provider") from None
    if provider == "ollama":
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        if "://" not in host:
            host = "http://" + host
        model = model or os.environ.get("PREMORTEM_MODEL") or os.environ.get("OLLAMA_MODEL")
        if not model:
            raise LLMError("set --model, PREMORTEM_MODEL or OLLAMA_MODEL for the ollama provider")
        resp = post(f"{host}/api/chat", {},
                    {"model": model, "stream": False, "options": {"temperature": 0},
                     "messages": [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": prompt}]})
        try:
            return resp["message"]["content"], model
        except (KeyError, TypeError):
            raise LLMError("unexpected response from the ollama provider") from None
    raise LLMError(f"unknown provider: {provider}")


def parse_reply(text: str) -> dict[str, str]:
    """Seat id -> argument, keeping only known seats and plain strings."""
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        return {}
    try:
        data = json.loads(m.group(0))
    except ValueError:
        return {}
    if not isinstance(data, dict):
        return {}
    out = {}
    for key, value in data.items():
        if key in BY_ID and isinstance(value, str) and value.strip():
            out[key] = " ".join(value.split())[:MAX_ARGUMENT_CHARS]
    return out


def apply_llm(report: Report, provider: str | None, model: str | None = None,
              transport: Transport | None = None,
              notify: Callable[[str], None] | None = None) -> None:
    """Ask the model for each seat's argument. Scores, votes and the verdict are untouched."""
    provider = detect_provider(provider)
    if not provider:
        raise LLMError("--llm needs ANTHROPIC_API_KEY, OPENAI_API_KEY or OLLAMA_HOST")
    prompt = build_prompt(report)
    say = notify or (lambda msg: print(msg, file=sys.stderr))
    say(f"premortem: sending the proposal text ({len(proposal_text(report))} characters) and "
        f"{len(report.objections)} deterministic objections to {provider}. The verdict and "
        "scores will not change.")
    text, used = request(provider, model, prompt, transport)
    args = parse_reply(text)
    for seat in report.seats:
        seat.llm_argument = args.get(seat.persona, "")
    report.llm_note = (f"Seat arguments marked as model-written came from {provider} ({used}) "
                       f"for {len(args)} of {len(report.seats)} seats. They are commentary: the "
                       "objections, votes, survival odds and verdict are deterministic.")
