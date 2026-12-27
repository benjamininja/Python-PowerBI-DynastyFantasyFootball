"""Static checks of the signed-in shell page, app.html and app.js (#786; ADR-0025 decision 9, ADR-0026 decision 8)."""
import re
from pathlib import Path

import pytest

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
HTML = (FRONTEND / "app.html").read_text(encoding="utf-8")
JS = (FRONTEND / "app.js").read_text(encoding="utf-8")
TRADE = (FRONTEND / "trade.html").read_text(encoding="utf-8")
INDEX = (FRONTEND / "index.html").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
PAGE_URL = "https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html"


def _csp():
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', HTML)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _const(name, js=JS):
    (value,) = re.findall(rf'^const {name} = "([^"]*)";$', js, flags=re.M)
    return value


def _index_policy(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return content


def test_the_policy_pins_every_network_call_to_the_one_backend():
    csp = _csp()
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == [BACKEND]
    assert _const("BACKEND_URL") == BACKEND
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]


def test_scripts_are_the_page_own_file_and_the_one_pinned_build_with_its_hash():
    assert _csp()["script-src"] == ["'self'", CDN_BUILD]
    scripts = re.findall(r"<script\b([^>]*)>(.*?)</script>", HTML, flags=re.S)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    sources = [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts]
    assert sources == [CDN_BUILD, "app.js"]
    cdn_attrs = scripts[0][0]
    assert re.search(r'integrity="sha(256|384|512)-[A-Za-z0-9+/]+={0,2}"', cdn_attrs)
    assert 'crossorigin="anonymous"' in cdn_attrs


def test_the_session_is_kept_for_the_tab_only():
    assert "storage: window.sessionStorage" in JS
    assert "persistSession: true" in JS and 'flowType: "pkce"' in JS
    assert "localStorage" not in JS and "document.cookie" not in JS
    assert _const("STORAGE_KEY")


def test_sign_in_is_discord_only_and_comes_back_to_the_one_ruled_address():
    assert _const("PAGE_URL") == PAGE_URL
    assert re.findall(r'provider: "([a-z]+)"', JS) == ["discord"]
    assert "redirectTo: PAGE_URL" in JS


def test_the_page_holds_only_the_publishable_key_and_reads_only_app():
    assert _const("PUBLISHABLE_KEY").startswith("sb_publishable_")
    assert "sb_secret_" not in JS and "service_role" not in JS
    assert 'db: { schema: "app" }' in JS
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', JS))) == ["my_roles", "my_teams"]
    assert ".rpc(" not in JS and ".schema(" not in JS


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
        '("index.html", "trade.html", "app.html", "app.js", "choices.html",\n'
        '                 "contracts.html", "contracts.js", "review.html", "review.js", "team.html")'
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


def test_the_trade_tools_entry_stands_outside_the_three_state_sections():
    (nav,) = re.findall(r'<nav class="panel" id="open-pages">(.*?)</nav>', HTML, flags=re.S)
    assert '<a href="trade.html" id="trade-link">Trade-Bud</a>' in nav
    assert "Open to everyone, no sign-in." in nav
    sections = [m.span() for m in re.finditer(r'<section class="panel" id="[a-z-]+"[^>]*>.*?</section>', HTML, flags=re.S)]
    assert len(sections) == 3
    nav_at = HTML.index('<nav class="panel" id="open-pages">')
    assert all(not start < nav_at < end for start, end in sections)
    assert nav_at < sections[0][0], "above the three state sections"
    assert HTML.index("<h1>GM Desk</h1>") < HTML.index("The league's front office") < nav_at
    assert "hidden" not in HTML[nav_at: HTML.index("</nav>")]
    assert "Sign in with your Discord account for your contract choices and your team's cap and dead money." in HTML


def test_the_trade_page_is_named_gm_desk_trade_bud_in_its_title_and_heading():
    assert re.search(r"<title>GM Desk: Trade-Bud</title>", TRADE)
    assert re.search(r"<h1>GM Desk: Trade-Bud</h1>", TRADE)
    assert "mouserat presents" not in TRADE


def test_the_signed_in_section_links_to_contracts_and_the_hidden_review_link_and_no_other_page():
    (section,) = re.findall(r'<section class="panel" id="signed-in"[^>]*>(.*?)</section>', HTML, flags=re.S)
    links = re.findall(r'<a href="([a-z]+\.html)" id="([a-z-]+)">', section)
    assert links == [("contracts.html", "contracts-link"), ("review.html", "review-link")]
    assert '<p><a href="contracts.html" id="contracts-link">Contracts</a></p>' in section
    review_line = '<p id="review-item" hidden><a href="review.html" id="review-link">Review queue</a></p>'
    assert section.index(review_line) > section.index('id="contracts-link"')
    assert section.index(review_line) < section.index('id="sign-out"')
    assert "choices.html" not in HTML and "team.html" not in HTML
    assert "contracts.html" not in re.search(r'<nav class="panel" id="open-pages">(.*?)</nav>', HTML, flags=re.S).group(1)
    assert "review.html" not in re.search(r'<nav class="panel" id="open-pages">(.*?)</nav>', HTML, flags=re.S).group(1)


def test_the_review_link_is_hidden_at_each_render_and_decided_from_the_roles_already_read():
    render = JS[JS.index("async function renderSignedIn()"):]
    render = render[:render.index("\n}\n")]
    assert render.index('el("review-item").hidden = true;') < render.index('client.from("my_teams")')
    assert render.index('el("review-item").hidden = !mayReview(roles.data || []);') > render.index("if (teams.error || roles.error)")
    assert render.count("client.from(") == 2, "no second read of the roles"
    assert 'r.role === "app_admin" || (r.role === "commissioner" && String(r.league_key) === "football")' in JS


def test_the_trade_page_links_to_gm_desk_and_app_html_is_named_gm_desk():
    assert '<div class="gm-desk"><a href="app.html">Back to GM Desk</a></div>' in TRADE
    assert TRADE.index("Dynasty trade diagnostic.") < TRADE.index('<div class="gm-desk">')
    assert re.search(r"<title>GM Desk</title>", HTML)
    assert re.search(r"<h1>GM Desk</h1>", HTML)
    assert "mouserat app" not in HTML
