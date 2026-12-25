"""Static checks of GM Desk's team page, team.html and team.js (#867; ADR-0025 decision 9,
ADR-0026 decision 8): the rules of test_app_page.py held for the third page, and that the
page adds up no figure (ADR-0016's #97 amendment, decision 1: no cap math outside the ETL)."""
import re
from pathlib import Path

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
SHELL_HTML = (FRONTEND / "app.html").read_text(encoding="utf-8")
SHELL_JS = (FRONTEND / "app.js").read_text(encoding="utf-8")
HTML = (FRONTEND / "team.html").read_text(encoding="utf-8")
JS = (FRONTEND / "team.js").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"


def _csp_of(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _scripts(html):
    return re.findall(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S)


def _const(name, js):
    (value,) = re.findall(rf'^const {name} = "([^"]*)";$', js, flags=re.M)
    return value


def test_the_policy_is_the_shell_policy_with_its_own_origin_for_the_static_file():
    csp, shell = _csp_of(HTML), _csp_of(SHELL_HTML)
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == ["'self'", BACKEND]
    assert csp["script-src"] == ["'self'", CDN_BUILD]
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
    assert {k: v for k, v in csp.items() if k != "connect-src"} == {k: v for k, v in shell.items() if k != "connect-src"}
    assert _const("BACKEND_URL", JS) == BACKEND


def test_the_page_loads_its_own_file_and_the_same_pinned_build_with_the_same_hash():
    scripts = _scripts(HTML)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    assert [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts] == [CDN_BUILD, "team.js"]
    shell_cdn, cdn = _scripts(SHELL_HTML)[0][0], scripts[0][0]
    assert re.search(r'integrity="([^"]+)"', cdn).group(1) == re.search(r'integrity="([^"]+)"', shell_cdn).group(1)
    assert 'crossorigin="anonymous"' in cdn


def test_the_page_holds_the_shells_constants_and_the_tab_only_session():
    for name in ("BACKEND_URL", "PUBLISHABLE_KEY", "STORAGE_KEY"):
        assert _const(name, JS) == _const(name, SHELL_JS), name
    assert _const("PUBLISHABLE_KEY", JS).startswith("sb_publishable_")
    assert "storage: window.sessionStorage" in JS
    assert "persistSession: true" in JS and 'flowType: "pkce"' in JS
    assert "detectSessionInUrl: false" in JS
    assert "localStorage" not in JS and "document.cookie" not in JS
    assert "sb_secret_" not in JS and "service_role" not in JS


def test_the_page_leaves_sign_in_and_sign_out_to_the_shell():
    assert _const("SHELL_URL", JS) == "app.html"
    assert "window.location.replace(SHELL_URL)" in JS
    for needle in ("signInWithOAuth", "signOut", "redirectTo", "provider:"):
        assert needle not in JS, needle
    assert re.search(r'<a href="team\.html"', SHELL_HTML)
    assert re.search(r'<a href="app\.html"', HTML)


def test_the_page_reads_only_my_teams_and_writes_nothing():
    assert 'db: { schema: "app" }' in JS
    assert re.findall(r'client\.from\("([a-z_]+)"\)', JS) == ["my_teams"]
    for needle in (".rpc(", ".schema(", ".insert(", ".update(", ".delete(", ".upsert(", "changed_by"):
        assert needle not in JS, needle


def test_the_page_reads_no_discord_id_or_profile_and_logs_nothing():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in JS, needle


def test_every_value_is_written_as_text_never_as_markup():
    for needle in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert needle not in JS, needle
    assert "textContent" in JS


def test_the_network_layer_is_one_static_function_and_one_client():
    assert len(re.findall(r"\bfunction api\(", JS)) == 1
    assert len(re.findall(r"\bfetch\(", JS)) == 1
    assert len(re.findall(r"\bcreateClient\(", JS)) == 1
    for needle in ("XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource", "import("):
        assert needle not in JS, needle
    assert _const("TEAM_CAP_URL", JS) == "data/team_cap.json"
    assert "http://" not in JS and "http://" not in HTML


def test_the_page_is_named_gm_desk_and_credits_its_sources():
    assert re.search(r"<title>GM Desk\b", HTML)
    assert "GM Desk" in re.search(r"<h1>(.*?)</h1>", HTML).group(1)
    (footer,) = re.findall(r'<footer class="source-credit">(.*?)</footer>', HTML, flags=re.S)
    assert '<a href="https://nflverse.com" rel="noopener noreferrer">nflverse</a> (CC BY 4.0)' in footer
    assert "Fantrax" in footer and "https://fantrax" not in footer.lower()
    assert "/docs/DATA-USE.md" in footer


def test_the_page_adds_up_no_figure():
    for needle in ("reduce(", "+=", "-=", "*=", "/=", ".sum", "Math.max", "Math.min", "Math.abs",
                   "Math.floor", "Math.ceil", "Math.trunc", "parseFloat(", "Number("):
        assert needle not in JS, needle
    assert set(re.findall(r"Math\.\w+", JS)) <= {"Math.round"}
    assert not re.search(r"[\w)\]] [-*/%] [\w(]", JS), "no arithmetic between two values"
    assert not re.search(r"[\w)\]] \+ [\w(\d]", JS), "no addition of two values"
    assert re.findall(r"\+\+|--", JS) == []


def test_a_figure_that_is_missing_reads_as_missing_never_as_zero():
    assert re.search(r'const NOT_AVAILABLE = "Not available";', JS)
    assert "|| 0" not in JS and "?? 0" not in JS


def test_an_amount_is_printed_by_the_currency_format_so_a_negative_reads_minus_dollar():
    assert 'new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 })' in JS
    assert "DOLLARS.format(value)" in JS
    assert "`$${" not in JS, "no hand-built dollar string, which prints a negative as $-5"


def test_the_session_is_read_inside_the_try_and_a_returned_error_shows_the_error_text():
    load = JS[JS.index("async function load()"): JS.index('window.addEventListener("pageshow"')]
    assert load.index("try {") < load.index("client.auth.getSession()") < load.index("} catch")
    assert "const { data, error } = await client.auth.getSession();" in load
    assert re.search(r'if \(error\) \{\s*show\("read-error"\);\s*return;\s*\}', load)
    assert load.index("if (error)") < load.index("window.location.replace(SHELL_URL)")
    assert 'catch (failure) {\n    show("read-error");' in load


def test_the_dead_money_line_is_the_trade_pages_words_written_as_text_never_through_a_date():
    trade = (FRONTEND / "index.html").read_text(encoding="utf-8")
    assert "'Dead Money as of '" in trade
    assert "`Dead Money as of ${text}`" in JS and '"unknown"' in JS and "'unknown'" in trade
    months = re.findall(r"'(\w{3})'", re.search(r"const MONTHS = \[(.*?)\];", trade, flags=re.S).group(1))
    assert re.findall(r'"\d\d": "(\w{3})"', JS) == months and len(months) == 12
    line = JS[JS.index("function deadMoneyLine"): JS.index("function dropRow")]
    assert "Date" not in line and "timeZone" not in line
    assert re.search(r"typeof day === \"string\" \? DAY_PATTERN\.exec\(day\) : null", line)
    assert 'node("p", `Dead Money as of ${text}`' in line


def test_the_line_stands_under_the_cap_table_and_under_the_charges_heading_for_each_team():
    assert 'panel.appendChild(deadMoneyLine(file.dead_money_as_of, "cap"));' in JS
    drops = JS[JS.index("function dropList"): JS.index("function render")]
    assert drops.index('node("h3", "Dead money charges")') < drops.index('deadMoneyLine(day, "charges")') < drops.index("team.drops.length === 0")
    render = JS[JS.index("function render"): JS.index("async function load")]
    assert render.index("capTable(team)") < render.index("dayNote(team)") < render.index('"cap"') < render.index("dropList(team, file.dead_money_as_of)")


def test_the_roster_read_sentences_speak_of_salaries():
    assert "`Salaries from the roster read on ${at}. They cover both seasons.`" in JS
    assert '"The day of the roster read is not recorded for these salaries."' in JS


def test_the_export_writes_the_figures_file_from_the_router():
    export = (FRONTEND.parent / "export_static.py").read_text(encoding="utf-8")
    assert "team_router.cap()" in export and '"team_cap.json"' in export
    assert '"team.html", "team.js")' in export
