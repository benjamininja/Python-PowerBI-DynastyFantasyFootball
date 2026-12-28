"""Static checks of the signed-in shell page, app.html and app.js (#786; ADR-0025 decision 9, ADR-0026 decision 8).

The constants, the one client, the session rules, the sign-in and sign-out and the two reads moved to the shared
banner (#1065): test_desk_banner.py holds them for desk.js and checks that this page's script holds none."""
import re
from pathlib import Path

import pytest

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
HTML = (FRONTEND / "app.html").read_text(encoding="utf-8")
JS = (FRONTEND / "app.js").read_text(encoding="utf-8")
DESK = (FRONTEND / "desk.js").read_text(encoding="utf-8")
TRADE = (FRONTEND / "trade.html").read_text(encoding="utf-8")
INDEX = (FRONTEND / "index.html").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"


def _csp():
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', HTML)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _index_policy(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return content


def test_the_policy_pins_every_network_call_to_the_one_backend():
    csp = _csp()
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == [BACKEND]
    assert csp["img-src"] == ["'self'"] and csp["style-src"] == ["'self'", "'unsafe-inline'"]
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
    assert BACKEND not in JS and BACKEND in DESK


def test_scripts_are_the_one_pinned_build_desk_js_and_the_page_own_file_in_that_order():
    assert _csp()["script-src"] == ["'self'", CDN_BUILD]
    scripts = re.findall(r"<script\b([^>]*)>(.*?)</script>", HTML, flags=re.S)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    sources = [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts]
    assert sources == [CDN_BUILD, "desk.js", "app.js"]
    cdn_attrs = scripts[0][0]
    assert re.search(r'integrity="sha(256|384|512)-[A-Za-z0-9+/]+={0,2}"', cdn_attrs)
    assert 'crossorigin="anonymous"' in cdn_attrs


def test_the_page_script_uses_the_one_client_and_holds_no_key_and_no_table_read():
    assert "Desk.client" in JS and "Desk.read()" in JS
    assert "sb_secret_" not in JS and "service_role" not in JS
    assert "client.from(" not in JS and ".rpc(" not in JS and ".schema(" not in JS


def test_no_discord_id_or_profile_is_read_and_nothing_is_logged():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in JS, needle


def test_every_value_is_written_as_text_never_as_markup():
    for needle in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert needle not in JS, needle
    assert "textContent" in JS


def test_the_trade_bud_page_keeps_no_dependency_and_its_one_api_function():
    assert "<script src=" not in TRADE
    assert "supabase" not in TRADE.lower()
    assert len(re.findall(r"\bfunction api\(", TRADE)) + len(re.findall(r"\bconst api\s*=", TRADE)) == 1


def test_the_export_publishes_the_page_beside_index():
    export = (FRONTEND.parent / "export_static.py").read_text(encoding="utf-8")
    assert (
        '("index.html", "trade.html", "app.html", "app.js", "desk.js", "desk.css", "logo.webp",\n'
        '                 "choices.html", "contracts.html", "contracts.js", "review.html", "review.js", "team.html")'
    ) in export


def test_the_main_address_holds_no_script_and_sends_the_visitor_on_to_gm_desk():
    assert not re.search(r"<(script|style|link|iframe|img|object|embed|form)\b", INDEX)
    assert '<meta http-equiv="refresh" content="0; url=app.html">' in INDEX
    assert '<p><a href="app.html">GM Desk</a></p>' in INDEX
    assert '<meta name="color-scheme" content="dark">' in INDEX
    assert re.search(r"<title>GM Desk</title>", INDEX)
    assert _index_policy(INDEX) == "default-src 'none'; base-uri 'none'; form-action 'none'"


@pytest.mark.parametrize("old_page", ["choices.html", "team.html"])
def test_a_retired_address_holds_no_script_and_sends_the_visitor_on_to_contracts(old_page):
    page = (FRONTEND / old_page).read_text(encoding="utf-8")
    assert not re.search(r"<(script|style|link|iframe|img|object|embed|form)\b", page)
    assert '<meta http-equiv="refresh" content="0; url=contracts.html">' in page
    assert page.count("<a ") == 1 and '<p><a href="contracts.html">Contracts</a></p>' in page
    assert '<meta name="color-scheme" content="dark">' in page
    assert re.search(r"<title>GM Desk</title>", page)
    assert _index_policy(page) == _index_policy(INDEX) == "default-src 'none'; base-uri 'none'; form-action 'none'"


def test_under_the_banner_stand_the_heading_the_sentence_and_the_three_states_and_nothing_the_banner_holds():
    header = HTML.index('<header id="desk-head" data-page="app.html" data-callback="yes"></header>')
    heading = HTML.index("<h1>GM Desk</h1>")
    sentence = HTML.index("The league's front office")
    sections = [m.span() for m in re.finditer(r'<section class="panel" id="[a-z-]+"[^>]*>.*?</section>', HTML, flags=re.S)]
    assert header < heading < sentence < sections[0][0]
    assert len(sections) == 3
    assert re.findall(r'<section class="panel" id="([a-z-]+)"', HTML) == ["loading", "signed-out", "signed-in"]
    assert "Sign in with your Discord account for your contract choices and your team's cap and dead money." in HTML
    assert "The sign-in lasts for this tab only. Closing the tab signs you out." in HTML
    for gone in ("trade-link", "contracts-link", "review-link", "review-item", "open-pages", "Open to everyone, no sign-in.",
                 "<button", "<nav", "<a "):
        assert gone not in HTML, gone
    for kept in ('id="signin-error"', 'id="role-list"', 'id="no-role"', 'id="read-error"', "Your roles:",
                 "You hold no role in the app.", "Your roles could not be read. Try again later."):
        assert kept in HTML, kept
    assert "choices.html" not in HTML and "team.html" not in HTML
    assert 'class="panel"' in HTML and ".panel { max-width: 640px; }" in HTML


def test_both_sign_in_errors_and_the_library_line_are_the_pages_words():
    assert "Discord has not verified your email. Follow the link in the verification email, then sign in again." in JS
    assert "The sign-in did not finish. Try again." in JS
    assert "The sign-in library did not load. Reload the page to try again." in JS
    assert 'document.addEventListener("desk:signin-failed", () => renderSignedOut("start_failed"));' in JS
    assert 'new CustomEvent("desk:signin-failed")' in DESK


def test_the_page_decides_nothing_about_the_tabs_and_draws_the_roles_from_the_one_read():
    assert "mayReview" not in JS and "review-item" not in JS
    render = JS[JS.index("function renderSignedIn("):]
    render = render[:render.index("\n}\n")]
    assert "read.failed" in render and "heldRoles(read.teams, read.roles)" in render
    assert 'el("read-error").hidden = false;' in render


def test_the_trade_page_is_named_gm_desk_trade_bud_in_its_title_and_heading():
    assert re.search(r"<title>GM Desk: Trade-Bud</title>", TRADE)
    assert re.search(r"<h1>GM Desk: Trade-Bud</h1>", TRADE)
    assert "mouserat presents" not in TRADE


def test_the_trade_page_links_to_gm_desk_and_app_html_is_named_gm_desk():
    assert '<div class="gm-desk"><a href="app.html">Back to GM Desk</a></div>' in TRADE
    assert TRADE.index("Dynasty trade diagnostic.") < TRADE.index('<div class="gm-desk">')
    assert re.search(r"<title>GM Desk</title>", HTML)
    assert re.search(r"<h1>GM Desk</h1>", HTML)
    assert "mouserat app" not in HTML
