"""Static checks of GM Desk's front page, the league overview, app.html and app.js (#786, #999; ADR-0025 decision 9,
ADR-0026 decision 8).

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
    assert csp["connect-src"] == ["'self'", BACKEND]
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


def test_under_the_banner_stand_coming_up_the_reader_panel_the_league_and_the_footer():
    header = HTML.index('<header id="desk-head" data-page="app.html" data-callback="yes"></header>')
    coming = HTML.index('<h1>Coming up</h1>')
    reader = HTML.index('id="reader"')
    league = HTML.index('id="league"')
    footer = HTML.index('<footer class="source-credit">')
    assert header < coming < reader < league < footer
    assert len(re.findall(r"<h1\b", HTML)) == 1
    assert re.findall(r'<section class="panel" id="([a-z-]+)"', HTML) == ["coming-panel", "loading", "signed-out", "signed-in", "league"]
    assert "The sign-in lasts for this tab only. Closing the tab signs you out." in HTML
    assert "For league members" in HTML and "Every roster with its contracts, cap room and Dead Money. Owners keep or let go their pickups there." in HTML
    for gone in ("trade-link", "contracts-link", "review-link", "review-item", "open-pages", "<nav", "choices.html",
                 "team.html", "review.html", "role-list", "no-role", "Your roles:"):
        assert gone not in HTML.replace('data-page="app.html"', ""), gone
    for kept in ('id="signin-error"', 'id="reader-body"', 'id="overview-error"', "No date is set yet.",
                 "The overview could not be read. Try again later.", "What the columns mean", "Contract players only",
                 "All players", "conference-buttons"):
        assert kept in HTML, kept
    assert "Data: <a" in HTML and "DraftSharks and DynastySharks" in HTML


def test_the_words_need_and_surplus_are_not_on_the_page_and_nothing_says_what_to_do_with_a_team():
    for text in (HTML, JS.replace("provider_email_needs_verification", "")):
        assert not re.search(r"need|surplus", text, flags=re.I)


def _github_slug(heading):
    kept = re.sub(r"[^\w\s-]", "", heading.strip().lower())
    return kept.replace(" ", "-")


def test_each_anchor_of_a_bylaws_link_is_the_anchor_of_a_heading_of_the_bylaws():
    bylaws = (FRONTEND.parent.parent / "docs" / "league" / "BYLAWS-2026-27.md").read_text(encoding="utf-8")
    slugs = {_github_slug(m.group(1)) for m in re.finditer(r"^#{1,6} (.+)$", bylaws, flags=re.M)}
    anchors = re.findall(r'anchor: "([^"]+)"', JS)
    assert anchors == ["sec-4--scoring--matchups", "sec-12--player-contracts--re-signs", "sec-13--postseason--lotto"]
    for anchor in anchors:
        assert anchor in slugs, anchor
    assert JS.count("BYLAWS-2026-27.md") == 1
    assert 'blob/main/docs/league/BYLAWS-2026-27.md' in JS


def test_the_page_reads_one_static_file_and_no_table_but_the_two_the_banner_reads():
    assert JS.count("fetch(") == 1 and 'const OVERVIEW_URL = "data/overview.json";' in JS
    assert not re.search(r"\.(insert|update|upsert|delete|rpc)\(", JS + DESK)
    assert "from(" not in JS
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', DESK))) == ["my_roles", "my_teams"]


def test_the_page_asks_the_one_rule_of_the_banner_who_is_a_commissioner_and_holds_no_league_word():
    assert "Desk.mayReview(read.roles.filter((r) => r.role === \"commissioner\"))" in JS
    assert "FOOTBALL" not in JS and '"football"' not in JS


def test_a_team_name_links_to_the_teams_page_for_a_league_member_by_the_one_rule_of_the_banner():
    assert "if (Desk.isMember(state.read)) {" in JS and "state.read.teams.length" not in JS
    assert "`${CONTRACTS_PAGE}#${encodeURIComponent(team.team_key)}`" in JS
    assert '<p><strong>Teams</strong></p>' in HTML and "<strong>Contracts</strong>" not in HTML
    assert 'text: "Open Teams", href: CONTRACTS_PAGE' in JS and "Open Contracts" not in JS


def test_both_sign_in_errors_and_the_library_line_are_the_pages_words():
    assert "Discord has not verified your email. Verify it in Discord's settings, then sign in again." in JS
    assert ("The sign-in did not finish. Try again. If you opened this page inside Discord, open it in your phone's "
            "browser and sign in there. Also check that your Discord account has a verified email.") in JS
    assert "Check that you used the Discord account you gave the commissioner." in JS
    assert "The sign-in library did not load. Reload the page to try again." in JS
    listener = JS[JS.index('document.addEventListener("desk:signin-failed"'):]
    listener = listener[:listener.index("\n});")]
    assert 'state.read.callbackError = "start_failed";' in listener and "paintReader();" in listener
    assert 'new CustomEvent("desk:signin-failed")' in DESK


def test_the_page_decides_nothing_about_the_tabs_and_draws_the_roles_from_the_one_read():
    assert "function mayReview" not in JS and "review-item" not in JS
    render = JS[JS.index("function paintReader("):]
    render = render[:render.index("\n}\n")]
    assert "read.failed" in render and "sentencesFor(read)" in render
    assert 'node("p", "Your roles could not be read. Try again later.", "error")' in render


def test_the_trade_page_is_named_gm_desk_trade_bud_in_its_title_and_heading():
    assert re.search(r"<title>GM Desk: Trade-Bud</title>", TRADE)
    assert re.search(r"<h1>GM Desk: Trade-Bud</h1>", TRADE)
    assert "mouserat presents" not in TRADE


def test_the_trade_page_links_to_gm_desk_and_app_html_is_named_gm_desk():
    assert '<div class="gm-desk"><a href="app.html">Back to GM Desk</a></div>' in TRADE
    assert TRADE.index("Dynasty trade diagnostic.") < TRADE.index('<div class="gm-desk">')
    assert re.search(r"<title>GM Desk</title>", HTML)
    assert re.search(r"<h1>Coming up</h1>", HTML)
    assert "mouserat app" not in HTML
