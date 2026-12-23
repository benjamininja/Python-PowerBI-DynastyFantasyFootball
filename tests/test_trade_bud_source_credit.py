"""The trade-bud page credits each source it shows, as docs/DATA-USE.md section 5 promises (#853)."""
import re
from pathlib import Path

INDEX = (
    Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend" / "index.html"
).read_text(encoding="utf-8")

DATA_USE = "https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/blob/main/docs/DATA-USE.md"


def _footer():
    (body,) = re.findall(r"<footer\b[^>]*>(.*?)</footer>", INDEX, flags=re.S)
    return body


def _links(html):
    return re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, flags=re.S)


def test_the_footer_names_each_source_the_page_shows():
    text = re.sub(r"<[^>]+>", "", _footer())
    for name in ("nflverse", "CC BY 4.0", "DraftSharks", "DynastySharks", "Fantrax"):
        assert name in text, name


def test_the_footer_links_nflverse_and_the_data_use_page():
    links = dict((href, label.strip()) for href, label in _links(_footer()))
    assert links.get("https://nflverse.com") == "nflverse"
    assert DATA_USE in links


def test_the_footer_never_links_fantrax():
    footer = _footer()
    assert "fantrax.com" not in footer.lower()
    assert not any("fantrax" in (href + label).lower() for href, label in _links(footer))


def test_the_footer_adds_no_script_and_no_network_call():
    assert "<script" not in _footer().lower()
    assert len(re.findall(r"\bfetch\(", INDEX)) == 1
