from __future__ import annotations

import pytest

from premortem.parse import MAX_BYTES, parse_text, strip_inline


def test_title_sections_and_line_numbers():
    doc = parse_text("# Proposal: Dark mode\n\n## Why\n\nUsers asked for it.\n", "x.md")
    assert doc.title == "Proposal: Dark mode"
    s = doc.sentences[0]
    assert (s.line, s.section, s.text) == (5, "Why", "Users asked for it.")


def test_wrapped_paragraph_keeps_the_line_each_sentence_starts_on():
    doc = parse_text("One sentence here. Another one\nthat wraps. Third on line two.\n")
    assert [(s.line, s.text) for s in doc.sentences] == [
        (1, "One sentence here."), (1, "Another one that wraps."), (2, "Third on line two.")]


def test_code_blocks_are_skipped():
    doc = parse_text("Intro text.\n\n```\nusers will love this\n```\n")
    assert all("love" not in s.text for s in doc.sentences)
    assert "love" not in doc.body


def test_list_items_tables_and_quotes_are_their_own_sentences():
    md = "- First item\n- Second item\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n> A quote.\n"
    doc = parse_text(md)
    texts = [s.text for s in doc.sentences]
    assert texts[:2] == ["First item", "Second item"]
    assert "a | b" in texts and "1 | 2" in texts and "A quote." in texts


def test_setext_heading_and_title_fallback():
    doc = parse_text("Big idea\n========\n\nText.\n", "my-bet_v2.md")
    assert doc.title == "Big idea"
    assert parse_text("Just text.", "my-bet_v2.md").title == "my bet v2"


def test_strip_inline_markdown():
    assert strip_inline("**Bold** [link](http://x) `code` <b>tag</b>  x") == "Bold link code tag x"


def test_refuses_huge_input():
    with pytest.raises(ValueError):
        parse_text("a" * (MAX_BYTES + 1))
