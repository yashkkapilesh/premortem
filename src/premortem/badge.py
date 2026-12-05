"""shields.io static badge for the top of a proposal."""

from __future__ import annotations

from urllib.parse import quote

from .models import KILL, MITIGATE, PROCEED

COLORS = {KILL: "red", MITIGATE: "orange", PROCEED: "brightgreen"}
WORDS = {KILL: "kill", MITIGATE: "proceed with mitigations", PROCEED: "proceed"}


def _esc(part: str) -> str:
    return quote(part.replace("-", "--").replace("_", "__"), safe="")


def badge_text(code: str, survival: float) -> str:
    return f"{WORDS[code]}, {round(survival)}% survival"


def badge_url(code: str, survival: float) -> str:
    return (f"https://img.shields.io/badge/{_esc('premortem')}-"
            f"{_esc(badge_text(code, survival))}-{COLORS[code]}")


def badge_markdown(code: str, survival: float, link: str = "") -> str:
    img = f"![premortem: {badge_text(code, survival)}]({badge_url(code, survival)})"
    return f"[{img}]({link})" if link else img
