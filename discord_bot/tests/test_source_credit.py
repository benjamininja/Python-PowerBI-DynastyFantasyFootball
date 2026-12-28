"""The bot credits nflverse and Fantrax in the embed footers that show their data (#853; docs/DATA-USE.md section 5)."""

from __future__ import annotations

import sys
from pathlib import Path

_BOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_BOT_DIR))

import render  # noqa: E402

CREDITS_BY_FILE = {
    "player.py": ("CREDIT_NFLVERSE",),
    "rankings.py": ("CREDIT_NFLVERSE",),
    "roster.py": ("CREDIT_NFLVERSE_FANTRAX",),
    "cap.py": ("CREDIT_FANTRAX",),
    "contract_cmd.py": ("CREDIT_FANTRAX",),
}


def test_credit_texts_name_the_source_and_fantrax_has_no_link():
    assert "nflverse" in render.CREDIT_NFLVERSE and "CC BY 4.0" in render.CREDIT_NFLVERSE
    assert "nflverse" in render.CREDIT_NFLVERSE_FANTRAX and "Fantrax" in render.CREDIT_NFLVERSE_FANTRAX
    assert "Fantrax" in render.CREDIT_FANTRAX
    for text in (render.CREDIT_FANTRAX, render.CREDIT_NFLVERSE_FANTRAX):
        assert "http" not in text and "fantrax.com" not in text.lower()


def test_with_credit_adds_one_line_to_the_footer():
    out = render.with_credit("Spent $1M", render.CREDIT_FANTRAX)
    assert out == f"Spent $1M\n{render.CREDIT_FANTRAX}"
    assert render.with_credit(None, render.CREDIT_FANTRAX) == render.CREDIT_FANTRAX


def test_a_long_footer_is_trimmed_not_the_credit():
    out = render.with_credit("x" * 5000, render.CREDIT_NFLVERSE)
    assert len(out) <= render.MAX_FOOTER_TEXT
    assert out.endswith(render.CREDIT_NFLVERSE)


def test_credited_footer_keeps_every_embed_inside_the_limits():
    fields = [(f"f{i}", "v" * 1000) for i in range(30)]
    footer = render.with_credit("Source: X · Format: SF", render.CREDIT_NFLVERSE_FANTRAX)
    embeds = render.paginate_fields("T", fields, footer=footer)
    assert len(embeds) > 1
    for e in embeds:
        assert len(e) <= render.EMBED_TOTAL_LIMIT
        assert len(e.fields) <= render.MAX_FIELDS_PER_EMBED
        assert render.CREDIT_NFLVERSE_FANTRAX in e.footer.text


def test_every_command_that_shows_source_data_sets_a_credit_footer():
    for name, credits in CREDITS_BY_FILE.items():
        src = (_BOT_DIR / name).read_text(encoding="utf-8")
        assert "render.with_credit(" in src, name
        for const in credits:
            assert f"render.{const}" in src, f"{name} lacks render.{const}"
