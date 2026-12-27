"""Static checks of the signed-in shell page, app.html and app.js (#786; ADR-0025 decision 9, ADR-0026 decision 8)."""
import re
from pathlib import Path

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
        '("index.html", "trade.html", "app.html", "app.js", "choices.html", "choices.js",\n'
        '                 "contracts.html", "contracts.js", "review.html", "review.js", "team.html", "team.js")'
    ) in export


def test_the_main_address_holds_no_script_and_sends_the_visitor_on_to_gm_desk():
    assert not re.search(r"<(script|style|link|iframe|img|object|embed|form)\b", INDEX)
    assert '<meta http-equiv="refresh" content="0; url=app.html">' in INDEX
    assert '<p><a href="app.html">GM Desk</a></p>' in INDEX
    assert '<meta name="color-scheme" content="dark">' in INDEX
    assert re.search(r"<title>GM Desk</title>", INDEX)
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', INDEX)
    assert content == "default-src 'none'; base-uri 'none'; form-action 'none'"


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


CH_HTML = (FRONTEND / "choices.html").read_text(encoding="utf-8")
CH_JS = (FRONTEND / "choices.js").read_text(encoding="utf-8")
CH_TABLES = ["choice_windows", "contract_choices", "my_teams", "team_choice_sharing"]


def _csp_of(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _scripts(html):
    return re.findall(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S)


def test_the_signed_in_section_links_to_contracts_beside_the_two_old_pages():
    (section,) = re.findall(r'<section class="panel" id="signed-in"[^>]*>(.*?)</section>', HTML, flags=re.S)
    links = re.findall(r'<a href="([a-z]+\.html)" id="([a-z-]+)">', section)
    assert links == [("contracts.html", "contracts-link"), ("choices.html", "choices-link"), ("team.html", "team-link"),
                     ("review.html", "review-link")]
    assert '<p><a href="contracts.html" id="contracts-link">Contracts</a></p>' in section
    team_line = '<p><a href="team.html" id="team-link">Your team\'s cap and dead money</a></p>'
    review_line = '<p id="review-item" hidden><a href="review.html" id="review-link">Review queue</a></p>'
    assert section.index(review_line) > section.index(team_line)
    assert section.index(review_line) < section.index('id="sign-out"')
    assert "contracts.html" not in re.search(r'<nav class="panel" id="open-pages">(.*?)</nav>', HTML, flags=re.S).group(1)
    assert "review.html" not in re.search(r'<nav class="panel" id="open-pages">(.*?)</nav>', HTML, flags=re.S).group(1)


def test_the_review_link_is_hidden_at_each_render_and_decided_from_the_roles_already_read():
    render = JS[JS.index("async function renderSignedIn()"):]
    render = render[:render.index("\n}\n")]
    assert render.index('el("review-item").hidden = true;') < render.index('client.from("my_teams")')
    assert render.index('el("review-item").hidden = !mayReview(roles.data || []);') > render.index("if (teams.error || roles.error)")
    assert render.count("client.from(") == 2, "no second read of the roles"
    assert 'r.role === "app_admin" || (r.role === "commissioner" && String(r.league_key) === "football")' in JS


def test_the_choices_page_policy_is_the_shell_policy_with_its_own_origin_for_the_static_file():
    csp, shell = _csp_of(CH_HTML), _csp()
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == ["'self'", BACKEND]
    assert csp["script-src"] == ["'self'", CDN_BUILD]
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
    assert {k: v for k, v in csp.items() if k != "connect-src"} == {k: v for k, v in shell.items() if k != "connect-src"}
    assert _const("BACKEND_URL", CH_JS) == BACKEND


def test_the_choices_page_loads_its_own_file_and_the_same_pinned_build_with_the_same_hash():
    scripts = _scripts(CH_HTML)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    assert [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts] == [CDN_BUILD, "choices.js"]
    shell_cdn = _scripts(HTML)[0][0]
    cdn = scripts[0][0]
    assert re.search(r'integrity="([^"]+)"', cdn).group(1) == re.search(r'integrity="([^"]+)"', shell_cdn).group(1)
    assert 'crossorigin="anonymous"' in cdn


def test_the_choices_page_holds_the_shells_constants_and_the_tab_only_session():
    for name in ("BACKEND_URL", "PUBLISHABLE_KEY", "STORAGE_KEY"):
        assert _const(name, CH_JS) == _const(name), name
    assert _const("PUBLISHABLE_KEY", CH_JS).startswith("sb_publishable_")
    assert "storage: window.sessionStorage" in CH_JS
    assert "persistSession: true" in CH_JS and 'flowType: "pkce"' in CH_JS
    assert "detectSessionInUrl: false" in CH_JS
    assert "localStorage" not in CH_JS and "document.cookie" not in CH_JS
    assert "sb_secret_" not in CH_JS and "service_role" not in CH_JS


def test_the_choices_page_leaves_sign_in_and_sign_out_to_the_shell():
    assert _const("SHELL_URL", CH_JS) == "app.html"
    assert "window.location.replace(SHELL_URL)" in CH_JS
    for needle in ("signInWithOAuth", "signOut", "redirectTo", "provider:"):
        assert needle not in CH_JS, needle
    assert re.search(r'<a href="choices\.html"', HTML)
    assert re.search(r'<a href="app\.html"', CH_HTML)


def test_the_choices_page_reads_and_writes_only_the_listed_app_tables_and_columns():
    assert 'db: { schema: "app" }' in CH_JS
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', CH_JS))) == CH_TABLES
    for needle in (".rpc(", ".schema(", ".delete(", ".upsert(", "locked_value", "changed_at", "action_id"):
        assert needle not in CH_JS, needle
    assert 'const body = { choice, origin: "app", changed_by: state.userId };' in CH_JS
    assert 'const body = { shared, changed_by: state.userId };' in CH_JS


def test_the_choices_page_reads_no_discord_id_or_profile_and_logs_nothing():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in CH_JS, needle


def test_every_value_the_choices_page_shows_is_written_as_text_never_as_markup():
    for needle in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert needle not in CH_JS, needle
    assert "textContent" in CH_JS


def test_the_choices_page_network_layer_is_one_static_function_and_one_client():
    assert len(re.findall(r"\bfunction api\(", CH_JS)) == 1
    assert len(re.findall(r"\bfetch\(", CH_JS)) == 1
    assert len(re.findall(r"\bcreateClient\(", CH_JS)) == 1
    for needle in ("XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource", "import("):
        assert needle not in CH_JS, needle
    assert _const("CANDIDATES_URL", CH_JS) == "data/choices.json"
    assert "http://" not in CH_JS and "http://" not in CH_HTML


def test_the_choices_page_is_named_gm_desk_and_credits_its_sources():
    assert re.search(r"<title>GM Desk\b", CH_HTML)
    assert "GM Desk" in re.search(r"<h1>(.*?)</h1>", CH_HTML).group(1)
    (footer,) = re.findall(r'<footer class="source-credit">(.*?)</footer>', CH_HTML, flags=re.S)
    assert '<a href="https://nflverse.com" rel="noopener noreferrer">nflverse</a> (CC BY 4.0)' in footer
    assert "Fantrax" in footer and "https://fantrax" not in footer.lower()
    assert "/docs/DATA-USE.md" in footer


def test_the_trade_page_links_to_gm_desk_and_app_html_is_named_gm_desk():
    assert '<div class="gm-desk"><a href="app.html">Back to GM Desk</a></div>' in TRADE
    assert TRADE.index("Dynasty trade diagnostic.") < TRADE.index('<div class="gm-desk">')
    assert re.search(r"<title>GM Desk</title>", HTML)
    assert re.search(r"<h1>GM Desk</h1>", HTML)
    assert "mouserat app" not in HTML


def test_the_export_writes_the_candidate_file_from_the_router():
    export = (FRONTEND.parent / "export_static.py").read_text(encoding="utf-8")
    assert 'choices_router.candidates()' in export and '"choices.json"' in export
