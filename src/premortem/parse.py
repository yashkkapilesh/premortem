"""Parse a Markdown or plain-text proposal into line-numbered lines and sentences.

The parser is deliberately small: headings set the current section, fenced code is skipped,
list items and quotes are their own paragraphs, and wrapped paragraph lines are joined before
sentences are split, so every sentence keeps the line it starts on.
"""

from __future__ import annotations

import re
from pathlib import Path

from .models import Document, Line, Sentence

MAX_BYTES = 1024 * 1024  # 1 MiB: proposals are short; anything bigger is refused
EXTS = {".md", ".markdown", ".txt", ".text", ""}

_HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_SETEXT = re.compile(r"^\s{0,3}(=+|-+)\s*$")
_FENCE = re.compile(r"^\s{0,3}(```|~~~)")
_ITEM = re.compile(r"^\s*(?:[-*+]|\d{1,3}[.)])\s+(?:\[[ xX]\]\s+)?")
_QUOTE = re.compile(r"^\s*>\s?")
_TABLE = re.compile(r"^\s*\|.*\|\s*$")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
_RULE = re.compile(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$")
_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_EMPH = re.compile(r"(\*\*|__|\*|_|~~)(?=\S)(.+?)(?<=\S)\1")
_CODE = re.compile(r"`([^`]*)`")
_SPLIT = re.compile(r"(?<=[.!?])[\"”')\]]?\s+(?=[\"“(\[]?[A-Z0-9])")


def strip_inline(text: str) -> str:
    """Remove inline Markdown (links, emphasis, code ticks, HTML tags) and squash spaces."""
    text = _LINK.sub(r"\1", text)
    text = _CODE.sub(r"\1", text)
    for _ in range(2):
        text = _EMPH.sub(r"\2", text)
    text = re.sub(r"</?[A-Za-z][^<>]{0,200}>", "", text)
    return " ".join(text.split())


def _sentences(parts: list[tuple[int, str]], section: str) -> list[Sentence]:
    """Join (line, text) parts of one paragraph and split it into sentences."""
    joined = ""
    starts: list[tuple[int, int]] = []  # (offset, line)
    for no, text in parts:
        if joined:
            joined += " "
        starts.append((len(joined), no))
        joined += text
    out = []
    pos = 0
    for piece in _SPLIT.split(joined):
        idx = joined.find(piece, pos)
        pos = idx + len(piece)
        line = starts[0][1]
        for off, no in starts:
            if off <= idx:
                line = no
        piece = piece.strip()
        if len(piece) >= 3:
            out.append(Sentence(line=line, text=piece, section=section))
    return out


def parse_text(text: str, path: str = "proposal.md") -> Document:
    """Parse proposal text. Raises ValueError if it is too large."""
    if len(text.encode("utf-8", "replace")) > MAX_BYTES:
        raise ValueError(f"{path}: larger than {MAX_BYTES // 1024} KiB, refusing to parse")
    text = text.replace("\r\n", "\n").replace("\r", "\n").lstrip("﻿")
    raw_lines = text.split("\n")
    lines: list[Line] = []
    sentences: list[Sentence] = []
    section = ""
    title = ""
    in_code = False
    para: list[tuple[int, str]] = []

    def flush() -> None:
        if para:
            sentences.extend(_sentences(para, section))
            para.clear()

    for i, raw in enumerate(raw_lines, start=1):
        if _FENCE.match(raw):
            flush()
            in_code = not in_code
            lines.append(Line(i, raw, "", "code", section))
            continue
        if in_code:
            lines.append(Line(i, raw, "", "code", section))
            continue
        if not raw.strip():
            flush()
            lines.append(Line(i, raw, "", "blank", section))
            continue
        h = _HEADING.match(raw)
        nxt = raw_lines[i] if i < len(raw_lines) else ""
        if not h and _SETEXT.match(nxt) and not _ITEM.match(raw) and not _TABLE.match(raw) \
                and para == []:
            level = 1 if nxt.strip().startswith("=") else 2
            h_text, h_level = raw.strip(), level
        elif h:
            h_text, h_level = h.group(2), len(h.group(1))
        else:
            h_text, h_level = "", 0
        if h_text:
            flush()
            clean = strip_inline(h_text)
            section = clean
            if not title and (h_level == 1 or not any(ln.kind == "heading" for ln in lines)):
                title = clean
            lines.append(Line(i, raw, clean, "heading", section, h_level))
            continue
        if _SETEXT.match(raw) and lines and lines[-1].kind == "heading":
            lines.append(Line(i, raw, "", "blank", section))
            continue
        if _RULE.match(raw):
            flush()
            lines.append(Line(i, raw, "", "blank", section))
            continue
        if _TABLE.match(raw):
            flush()
            if _TABLE_SEP.match(raw):
                lines.append(Line(i, raw, "", "blank", section))
                continue
            cells = [strip_inline(c) for c in raw.strip().strip("|").split("|")]
            clean = " | ".join(c for c in cells if c)
            lines.append(Line(i, raw, clean, "table", section))
            sentences.append(Sentence(i, clean, section))
            continue
        if _ITEM.match(raw):
            flush()
            clean = strip_inline(_ITEM.sub("", raw, count=1))
            lines.append(Line(i, raw, clean, "item", section))
            para.append((i, clean))
            continue
        if _QUOTE.match(raw):
            clean = strip_inline(_QUOTE.sub("", raw, count=1))
            if para and lines and lines[-1].kind != "quote":
                flush()
            lines.append(Line(i, raw, clean, "quote", section))
            para.append((i, clean))
            continue
        clean = strip_inline(raw)
        if para and lines and lines[-1].kind == "item" and not raw.startswith((" ", "\t")):
            flush()
        lines.append(Line(i, raw, clean, "text", section))
        para.append((i, clean))
    flush()
    if not title:
        title = Path(path).stem.replace("-", " ").replace("_", " ").strip() or "Untitled proposal"
    return Document(path=path, title=title, lines=lines, sentences=sentences)


def parse_file(path: str | Path) -> Document:
    p = Path(path)
    if p.suffix.lower() not in EXTS:
        raise ValueError(f"{p}: unsupported file type (use .md or .txt)")
    if not p.is_file():
        raise ValueError(f"{p}: no such file")
    if p.stat().st_size > MAX_BYTES:
        raise ValueError(f"{p}: larger than {MAX_BYTES // 1024} KiB, refusing to parse")
    return parse_text(p.read_text(encoding="utf-8", errors="replace"), str(p))
