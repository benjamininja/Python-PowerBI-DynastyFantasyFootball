"""Static checks of the shared banner of GM Desk's signed-in pages, desk.js and desk.css (#1065).

desk.js alone holds the backend address, the publishable key, the storage key and the page address, makes
the one client, holds sign-in and sign-out, reads my_teams and my_roles once per page and holds the one rule
of who may use the review queue. The three page scripts hold none of these. The checks that the page tests
held for each page's own script (the session rules, the sign-in, the ids, the logging, the markup and the
network layer) now run on desk.js too, and the page's script is checked to hold none of what moved.
"""
import re
from pathlib import Path

import pytest

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
DESK = (FRONTEND / "desk.js").read_text(encoding="utf-8")
CSS = (FRONTEND / "desk.css").read_text(encoding="utf-8")
PAGES = {"app": "app.html", "contracts": "contracts.html", "review": "review.html"}
HTML = {name: (FRONTEND / page).read_text(encoding="utf-8") for name, page in PAGES.items()}
JS = {name: (FRONTEND / f"{name}.js").read_text(encoding="utf-8") for name in PAGES}
TRADE = (FRONTEND / "trade.html").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
PAGE_URL = "https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html"
MOVED = ("BACKEND_URL", "PUBLISHABLE_KEY", "STORAGE_KEY", "PAGE_URL")
NAMES = {
    "--bg": "#160c11", "--banner": "#0d0508", "--panel": "#21131a", "--border": "#47303b", "--line": "#33212a",
    "--control": "#6b4a59", "--text": "#f4e9ee", "--text2": "#d9c6cf", "--muted": "#b89eaa", "--main": "#ff4fa3",
    "--on-main": "#1a0510", "--link": "#ff9fcb", "--link-hover": "#ffd0e5", "--good": "#6cc3a0",
    "--error": "#ff8a70", "--offense": "#e3b341", "--defense": "#7ea4ff",
}


def _csp(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _const(name, js=DESK):
    (value,) = re.findall(rf'^\s*const {name} = "([^"]*)";$', js, flags=re.M)
    return value


def test_desk_js_alone_holds_the_four_constants_and_no_page_script_holds_one():
    assert _const("BACKEND_URL") == BACKEND
    assert _const("PUBLISHABLE_KEY").startswith("sb_publishable_")
    assert _const("PAGE_URL") == PAGE_URL
    assert _const("STORAGE_KEY") == "mouserat-app-auth"
    for name, js in JS.items():
        for constant in MOVED:
            assert constant not in js, (name, constant)
        assert BACKEND not in js and "sb_publishable_" not in js, name


def test_the_fantrax_league_id_stands_once_in_desk_js_equal_to_the_one_of_league_config():
    config = (Path(__file__).resolve().parent.parent / "notebooks" / "etl_helpers.py").read_text(encoding="utf-8")
    (league_id,) = re.findall(r'^\s*fantrax_league_id: str = "([^"]+)"', config, flags=re.M)
    assert _const("FANTRAX_LEAGUE_ID") == league_id
    assert re.search(r"window\.Desk = \{[^}]*\bFANTRAX_LEAGUE_ID\b[^}]*\};", DESK)
    for name, js in JS.items():
        assert league_id not in js, name
    assert "Desk.FANTRAX_LEAGUE_ID" in JS["app"] and "Desk.FANTRAX_LEAGUE_ID" in JS["contracts"]


def test_desk_js_makes_the_one_client_and_no_page_script_makes_one():
    assert len(re.findall(r"\bcreateClient\(", DESK)) == 1
    assert sum(len(re.findall(r"\bcreateClient\(", js)) for js in JS.values()) == 0
    assert "detectSessionInUrl: withCallback" in DESK
    assert 'head.dataset.callback === "yes"' in DESK
    assert 'data-callback="yes"' in HTML["app"]
    for name in ("contracts", "review"):
        assert 'data-callback="no"' in HTML[name], name
        assert "detectSessionInUrl" not in JS[name]
    for js in JS.values():
        assert "const client = Desk.client;" in js or "Desk.client" in js


def test_the_session_is_kept_for_the_tab_only_and_the_key_is_the_publishable_one():
    assert "storage: window.sessionStorage" in DESK
    assert "persistSession: true" in DESK and 'flowType: "pkce"' in DESK
    assert "localStorage" not in DESK and "document.cookie" not in DESK
    assert "sb_secret_" not in DESK and "service_role" not in DESK
    assert 'db: { schema: "app" }' in DESK
    assert ".rpc(" not in DESK and ".schema(" not in DESK
    for name, js in JS.items():
        for needle in ("storage:", "persistSession", "flowType", "sessionStorage", "localStorage", "document.cookie"):
            assert needle not in js, (name, needle)


def test_sign_in_is_discord_only_and_comes_back_to_the_one_ruled_address_and_only_desk_js_has_it():
    assert re.findall(r'provider: "([a-z]+)"', DESK) == ["discord"]
    assert "redirectTo: PAGE_URL" in DESK
    assert DESK.count("signInWithOAuth") == 1
    for name, js in JS.items():
        for needle in ("signInWithOAuth", "redirectTo", "provider:", "signOut", "getSession"):
            assert needle not in js, (name, needle)


def test_sign_out_is_a_local_sign_out_removes_the_stored_session_on_an_error_and_ends_on_app_html():
    out = DESK[DESK.index("async function signOut("):]
    out = out[:out.index("\n  }\n")]
    assert 'client.auth.signOut({ scope: "local" })' in out
    assert out.index("signOut(") < out.index("window.sessionStorage.removeItem(STORAGE_KEY)") < out.index("window.location.replace(SHELL_URL)")
    assert "if (failed)" in out and "catch (failure)" in out
    assert _const("SHELL_URL") == "app.html"
    assert DESK.count("client.auth.signOut(") == 1


def test_the_two_reads_are_made_once_by_desk_js_after_the_session_and_no_page_reads_them_again():
    read = DESK[DESK.index("async function read()"):]
    read = read[:read.index("\n  }\n")]
    assert read.index("client.auth.getSession()") < read.index('client.from("my_teams").select("team_key")')
    assert 'client.from("my_roles").select("role,league_key")' in read
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', DESK))) == ["my_roles", "my_teams"]
    assert DESK.count('.from("') == 2
    for name, js in JS.items():
        assert not re.search(r'from\("(my_teams|my_roles)"\)', js), name
        assert js.count("Desk.read()") == 1, name


def test_one_rule_says_who_may_use_the_review_queue_and_review_js_uses_it():
    assert _const("FOOTBALL") == "football"
    assert 'r.role === "app_admin" || (r.role === "commissioner" && String(r.league_key) === FOOTBALL)' in DESK
    assert DESK.count("function mayReview(") == 1
    assert "Desk.mayReview(" in JS["review"]
    for name, js in JS.items():
        assert "function mayReview" not in js and "function isResolver" not in js and 'FOOTBALL' not in js, name
        assert '"football"' not in js, name


def test_one_function_orders_the_teams_and_the_pages_that_list_teams_use_it_and_keep_no_order_of_their_own():
    assert DESK.count("function byLeagueOrder(") == 1
    assert re.search(r"window\.Desk = \{[^}]*\bbyLeagueOrder\b[^}]*\};", DESK)
    for name in ("app", "contracts"):
        assert "Desk.byLeagueOrder" in JS[name], name
        assert "byName" not in JS[name] and "function byLeagueOrder" not in JS[name], name
    assert "localeCompare" not in JS["contracts"], "the picker and the lists of Contracts take the order from desk.js"
    order = DESK[DESK.index("function byLeagueOrder("):]
    order = order[:order.index("\n  }\n")]
    assert order.index(".conference") < order.index("nameOf(a)") < order.index("String(a.team_key)")
    assert "Desk.byLeagueOrder" not in JS["review"] and "byLeagueOrder" not in TRADE, "Trade-Bud follows in #1108"


def test_the_ids_the_logging_and_the_markup_rules_run_on_desk_js():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in DESK, needle
    for needle in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert needle not in DESK, needle
    assert "textContent" in DESK
    assert "session.user" not in DESK
    for needle in ("XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource", "import("):
        assert needle not in DESK, needle
    assert "fetch(" not in DESK, "desk.js reads through the one client only"
    assert "http://" not in DESK


def test_the_three_pages_have_the_same_policy_the_scripts_in_order_and_one_empty_header():
    policies = {name: _csp(html) for name, html in HTML.items()}
    assert policies["contracts"] == policies["review"]
    assert {k: v for k, v in policies["app"].items() if k != "connect-src"} == {
        k: v for k, v in policies["contracts"].items() if k != "connect-src"}
    assert policies["app"] == policies["contracts"] and policies["contracts"]["connect-src"] == ["'self'", BACKEND]
    for csp in policies.values():
        assert csp["default-src"] == ["'none'"]
        assert csp["script-src"] == ["'self'", CDN_BUILD]
        assert csp["style-src"] == ["'self'", "'unsafe-inline'"]
        assert csp["img-src"] == ["'self'"]
        assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
        assert set(csp) == {"default-src", "script-src", "connect-src", "img-src", "style-src", "base-uri", "form-action"}
    for name, html in HTML.items():
        scripts = re.findall(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S)
        assert all(body.strip() == "" for _, body in scripts), "no inline script"
        assert [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts] == [CDN_BUILD, "desk.js", f"{name}.js"]
        assert 'crossorigin="anonymous"' in scripts[0][0] and re.search(r'integrity="sha256-[A-Za-z0-9+/]+={0,2}"', scripts[0][0])
        assert all(" defer" in attrs for attrs, _ in scripts)
        assert re.findall(r'<link rel="stylesheet" href="([^"]+)">', html) == ["desk.css"]
        assert not re.search(r"\son[a-z]+=", html), "no inline handler"
        assert len(re.findall(r"<header\b", html)) == 1
        assert f'<header id="desk-head" data-page="{PAGES[name]}" data-callback=' in html
        assert re.search(r'<header id="desk-head"[^>]*></header>', html), "the header is empty: desk.js draws it"
        assert ":root" not in html, "the colors come from desk.css"
    assert re.findall(r'<script\b[^>]*src="([^"]+)"', HTML["app"])[0] == CDN_BUILD


def test_the_one_list_of_tabs_names_and_lines_and_who_sees_each():
    block = DESK[DESK.index("const TABS = ["):DESK.index("];", DESK.index("const TABS = [")) + 2]
    rows = re.findall(r'page: "([a-z]+\.html)", name: "([^"]+)", line: "([^"]+)"', block)
    assert rows == [
        ("app.html", "Overview", "The league at a glance"),
        ("contracts.html", "Teams", "Rosters and contracts"),
        ("trade.html", "Trade-Bud", "What a trade changes"),
        ("review.html", "Review queue", "Player matches to settle"),
    ]
    assert "open: () => true" in block.splitlines()[1] and "open: () => true" in block.splitlines()[3]
    assert "isMember(read)" in block.splitlines()[2] and "mayReview(read.roles)" in block.splitlines()[4]
    assert "read.teams.length > 0" not in block, "a league member is one function, Desk.isMember (#1107)"
    assert 'tabs.setAttribute("aria-label", "Pages")' in DESK
    assert 'link.setAttribute("aria-current", "page")' in DESK and "tab.page === currentPage" in DESK


def test_the_logo_the_title_and_the_two_states_of_the_right_hand_side_are_the_briefs_words():
    assert _const("LOGO_URL") == "logo.webp"
    assert _const("LOGO_ALT") == "Mr. PigSkin's DEAD MONEY"
    assert 'node("span", "GM Desk", "desk-title")' in DESK
    assert 'node("button", "Sign in with Discord", "primary")' in DESK
    assert 'node("button", "Sign out")' in DESK
    assert '"Signed in as a guest"' in DESK and 'return "Signed in";' in DESK
    assert 'held[0] === "commissioner" ? "a" : "an"' in DESK
    assert 'held.push("owner")' in DESK and 'held.push("commissioner")' in DESK and 'held.push("app admin")' in DESK
    assert DESK.index('held.push("owner")') < DESK.index('held.push("commissioner")') < DESK.index('held.push("app admin")')


def test_the_logo_and_the_tabs_are_drawn_before_the_session_is_read_and_the_right_side_waits_for_it():
    assert DESK.index("head.replaceChildren(inner);") < DESK.index("drawTabs({ teams: [], roles: [] });")
    read = DESK[DESK.index("async function read()"):]
    assert read.index("drawSide(null);") < read.index("client.auth.getSession()") < read.index("drawSide(made);")
    assert "if (!client || read === null) {\n      return;\n    }" in DESK


def test_the_names_and_values_of_the_style_sheet_are_the_briefs():
    root = re.search(r":root \{(.*?)\n\}", CSS, flags=re.S).group(1)
    found = dict(re.findall(r"(--[a-z0-9-]+): (#[0-9a-f]{6});", root))
    assert found == NAMES


def test_the_logo_frame_the_widths_and_the_height_of_each_control_are_the_briefs():
    assert re.search(r"\.desk-logo \{[^}]*width: 240px; height: 104px;[^}]*border-radius: 12px; overflow: hidden;", CSS)
    assert re.search(r"\.desk-logo img \{[^}]*width: 328px; height: 179px;[^}]*margin: -24px 0 0 -80px;", CSS)
    assert re.search(r"\.desk-title \{[^}]*font-size: 22px; font-weight: 700;", CSS)
    assert re.search(r"\.desk-inner \{ max-width: 1120px;", CSS) and re.search(r"main \{ max-width: 1120px;", CSS)
    assert re.search(r"\.desk-tab \{[^}]*min-height: 60px;", CSS)
    assert re.search(r"\.desk-tab\[aria-current=\"page\"\] \{ background: var\(--panel\); border-bottom-color: var\(--main\); \}", CSS)
    assert "border-bottom: 3px solid transparent" in CSS
    assert re.search(r"button \{[^}]*min-height: 44px;", CSS) and re.search(r"select, input[^{]*\{[^}]*min-height: 44px;", CSS)
    assert re.search(r"button\.primary \{ background: var\(--main\); color: var\(--on-main\);", CSS)


def test_the_pages_take_their_colors_from_the_names_and_hold_no_root_block_of_their_own():
    for name, html in HTML.items():
        assert ":root" not in html, name
        style = re.search(r"<style>(.*?)</style>", html, flags=re.S).group(1)
        assert not re.search(r"#[0-9a-fA-F]{3,8}\b", style), (name, "a color value outside desk.css")
        for var in set(re.findall(r"var\((--[a-z0-9-]+)\)", style)):
            assert var in NAMES, (name, var)
    for name, js in JS.items():
        assert not re.search(r"#[0-9a-fA-F]{6}\b", js), name


def test_the_trade_page_writes_the_values_into_its_own_block_and_loads_no_file():
    (root,) = re.findall(r":root \{(.*?)\n  \}", TRADE, flags=re.S)
    found = dict(re.findall(r"(--[a-z0-9-]+): (#[0-9a-f]{6});", root))
    for name, value in (("--bg", "#160c11"), ("--panel", "#21131a"), ("--border", "#47303b"), ("--line", "#33212a"),
                        ("--control", "#6b4a59"), ("--text", "#f4e9ee"), ("--muted", "#b89eaa"),
                        ("--on-main", "#1a0510"), ("--link", "#ff9fcb"), ("--good", "#6cc3a0")):
        assert found[name] == value, name
    assert found["--accent"] == NAMES["--main"] and found["--bad"] == NAMES["--error"] and found["--neutral"] == NAMES["--offense"]
    assert "desk.css" not in TRADE and "desk.js" not in TRADE and "<link" not in TRADE


def test_the_exporter_copies_the_three_new_files_and_says_so():
    export = (FRONTEND.parent / "export_static.py").read_text(encoding="utf-8")
    assert (
        '("index.html", "trade.html", "app.html", "app.js", "desk.js", "desk.css", "logo.webp",\n'
        '                 "choices.html", "contracts.html", "contracts.js", "review.html", "review.js", "team.html")'
    ) in export
    assert "app.js, desk.js, desk.css, logo.webp, choices.html" in export
    assert (FRONTEND / "logo.webp").is_file()


def test_the_preview_swaps_the_two_addresses_in_desk_js_and_serves_webp():
    preview = (FRONTEND.parent / "preview.py").read_text(encoding="utf-8")
    assert 'SWAPPED = ("app.html", "contracts.html", "review.html", "desk.js")' in preview
    assert '".webp": "image/webp"' in preview
    assert 'source = self.page_source("desk.js")' in preview


@pytest.mark.parametrize("name", list(PAGES))
def test_the_page_scripts_find_the_banner_through_the_one_object(name):
    assert "Desk.read()" in JS[name]
    assert not re.search(r"\bclient\s*=\s*window", JS[name])


def test_a_session_that_could_not_be_checked_is_told_with_sign_out_and_no_sign_in():
    assert "Your sign-in could not be checked. Reload the page." in DESK
    assert "Boolean(error) && window.sessionStorage.getItem(STORAGE_KEY) !== null" in DESK
    draw = DESK[DESK.index("function drawSide("):]
    draw = draw[:draw.index("\n  }\n")]
    unchecked = draw[:draw.index("Sign in with Discord")]
    assert "read.sessionFailed" in unchecked and 'leave.id = "sign-out"' in unchecked
    assert "signOut(leave)" in unchecked


PORTAL = "https://dynastydickz.pages.dev/"


def test_the_portal_link_is_the_first_thing_in_the_banner_and_is_drawn_before_the_session_is_read():
    assert _const("PORTAL_URL") == PORTAL
    assert DESK.count(PORTAL) == 1
    for name, js in JS.items():
        assert "spunkyllama" not in js.lower() and "hod-decision-engine" not in js, name
        assert "dynastydickz" not in js, name
    for name, html in HTML.items():
        assert "spunkyllama" not in html.lower() and "hod-decision-engine" not in html, name
        assert "dynastydickz" not in html, name
    assert 'const portal = node("a", null, "desk-portal");' in DESK
    assert "portal.href = PORTAL_URL;" in DESK
    assert "target" not in DESK
    assert 'arrow.setAttribute("aria-hidden", "true")' in DESK
    assert 'node("span", "\\u2190", "desk-portal-arrow")' in DESK
    assert 'node("span", "All leagues")' in DESK
    assert DESK.index("inner.appendChild(portal);") < DESK.index("inner.appendChild(bar);")
    assert DESK.index("inner.appendChild(portal);") < DESK.index("head.replaceChildren(inner);")
    assert DESK.index("head.replaceChildren(inner);") < DESK.index("drawTabs({ teams: [], roles: [] });")
    assert "portal" not in DESK[DESK.index("async function read()"):]


def test_the_portal_link_is_at_least_44_pixels_high_with_14_pixel_text_and_takes_the_link_color():
    (rule,) = re.findall(r"\.desk-portal \{([^}]*)\}", CSS)
    assert "min-height: 44px;" in rule and "font-size: 14px;" in rule
    assert "align-items: center;" in rule
    assert "color:" not in rule and not re.search(r"#[0-9a-fA-F]{3,8}\b", rule)
    assert "a { color: var(--link); }" in CSS


def test_the_four_other_pages_do_not_change_for_the_portal_link():
    for page in ("trade.html", "choices.html", "team.html", "index.html"):
        text = (FRONTEND / page).read_text(encoding="utf-8")
        assert "hod-decision-engine" not in text and "dynastydickz" not in text and "desk-portal" not in text, page
