"""Static checks of GM Desk's review queue page, review.html and review.js (#788), held to the
rules test_app_page.py holds the shell to and test_contracts_page.py holds the Contracts page to."""
import re
from pathlib import Path

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
HTML = (FRONTEND / "review.html").read_text(encoding="utf-8")
JS = (FRONTEND / "review.js").read_text(encoding="utf-8")
SHELL_HTML = (FRONTEND / "app.html").read_text(encoding="utf-8")
SHELL_JS = (FRONTEND / "app.js").read_text(encoding="utf-8")
DESK = (FRONTEND / "desk.js").read_text(encoding="utf-8")
CONTRACTS_HTML = (FRONTEND / "contracts.html").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
TABLES = ["review_decision", "review_open_checks", "review_open_dynasty_crosswalk",
          "review_open_fantrax_crosswalk", "review_open_fuzzy_matches"]
INSERT_COLUMNS = ["review_table", "row_key", "row_created_at", "decision", "chosen_gsis_id", "chosen_player_key"]


def _csp(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _scripts(html):
    return re.findall(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S)


def _const(name, js=JS):
    (value,) = re.findall(rf'^const {name} = "([^"]*)";$', js, flags=re.M)
    return value


def test_the_policy_is_the_contracts_page_policy():
    assert _csp(HTML) == _csp(CONTRACTS_HTML)
    csp = _csp(HTML)
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == ["'self'", BACKEND]
    assert csp["script-src"] == ["'self'", CDN_BUILD]
    assert csp["style-src"] == ["'self'", "'unsafe-inline'"] and csp["img-src"] == ["'self'"]
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
    assert BACKEND not in JS and BACKEND in DESK


def test_it_loads_desk_js_its_own_file_and_the_same_pinned_build_with_the_same_hash():
    scripts = _scripts(HTML)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    assert [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts] == [CDN_BUILD, "desk.js", "review.js"]
    shell_cdn = _scripts(SHELL_HTML)[0][0]
    assert re.search(r'integrity="([^"]+)"', scripts[0][0]).group(1) == re.search(r'integrity="([^"]+)"', shell_cdn).group(1)
    assert 'crossorigin="anonymous"' in scripts[0][0]


def test_it_holds_no_constant_and_no_session_rule_of_the_shared_script_and_uses_its_client():
    for name in ("BACKEND_URL", "PUBLISHABLE_KEY", "STORAGE_KEY", "PAGE_URL", "SHELL_URL", "FOOTBALL"):
        assert f"const {name}" not in JS, name
    assert "const client = Desk.client;" in JS
    for needle in ("storage:", "persistSession", "flowType", "detectSessionInUrl", "sessionStorage", "localStorage", "document.cookie"):
        assert needle not in JS, needle
    assert "sb_secret_" not in JS and "service_role" not in JS
    assert 'data-callback="no"' in HTML


def test_it_leaves_sign_in_and_sign_out_to_the_shared_script_and_has_the_head_of_no_other_page():
    assert "window.location.replace(Desk.SHELL_URL)" in JS
    for needle in ("signInWithOAuth", "signOut", "redirectTo", "provider:"):
        assert needle not in JS, needle
    assert '<header id="desk-head" data-page="review.html" data-callback="no"></header>' in HTML
    assert "<h1>The review queue</h1>" in HTML
    assert "Back to GM Desk" not in HTML and "GM Desk: the review queue</h1>" not in HTML


def test_it_is_a_tab_hidden_until_the_one_rule_says_so_and_asks_the_same_rule_itself():
    assert "review.html" not in SHELL_HTML.replace('data-page="app.html"', "") and "review.html" not in SHELL_JS
    assert DESK.count("review.html") == 1
    assert "mayReview(read.roles)" in DESK and "review.html" in DESK
    assert "if (!Desk.mayReview(mine)) {" in JS and "isResolver" not in JS
    assert 'show("not-yours")' in JS


def test_it_reads_and_writes_only_the_listed_app_tables_and_columns():
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', JS))) == TABLES
    for needle in (".rpc(", ".schema(", ".upsert(", "decided_at:", "withdrawn_by", "withdrawn_at", "decision_id:"):
        assert needle not in JS, needle
    assert not re.search(r"client\.from\([^)]*\)[^;]*\.delete\(", JS), "nothing is deleted: a decision is withdrawn"
    assert len(re.findall(r"\.delete\(", JS)) == 1 and "state.decisions.delete(" in JS, "the one delete is a Map's"
    (body,) = re.findall(r"const body = \{(.*?)\n  \};", JS, flags=re.S)
    assert re.findall(r"^\s+([a-z_]+):", body, flags=re.M) == INSERT_COLUMNS
    assert re.findall(r"\.update\((\{.*?\})\)", JS) == ["{ withdrawn: true }"]
    assert len(re.findall(r"\.insert\(", JS)) == 1 and len(re.findall(r"\.update\(", JS)) == 1


def test_the_created_at_text_goes_to_the_write_unchanged_and_never_through_a_date():
    assert "row_created_at: row.created_at," in JS
    assert len(re.findall(r"new Date\(", JS)) == 1, "only the display helper makes a date"
    (helper,) = re.findall(r"function when\(iso\) \{(.*?)\n\}", JS, flags=re.S)
    assert "new Date(iso)" in helper
    assert "when(row.created_at" not in JS and "Date.parse" not in JS


def test_a_decider_is_compared_with_the_session_user_and_never_shown():
    lines = [line.strip() for line in JS.splitlines() if "decided_by" in line]
    assert lines == [
        'const DECISION_COLUMNS = "decision_id,review_table,row_key,row_created_at,decision,chosen_gsis_id,chosen_player_key,decided_by,decided_at";',
        'const by = decision.decided_by === state.userId ? "by you" : "by another resolver";',
        "if (decision.decided_by === state.userId || state.isAdmin) {",
    ]


def test_it_reads_no_discord_id_or_profile_and_logs_nothing():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in JS, needle


def test_every_value_is_written_as_text_never_as_markup():
    for needle in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert needle not in JS, needle
    assert "textContent" in JS


def test_the_network_layer_is_one_static_function_and_one_client():
    assert len(re.findall(r"\bfunction api\(", JS)) == 1
    assert len(re.findall(r"\bfetch\(", JS)) == 1
    assert len(re.findall(r"\bcreateClient\(", JS)) == 0 and len(re.findall(r"\bcreateClient\(", DESK)) == 1
    for needle in ("XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource", "import("):
        assert needle not in JS, needle
    assert _const("LOOKUP_URL") == "data/review.json"
    assert "http://" not in JS and "http://" not in HTML


def test_the_four_stored_decisions_are_unchanged_and_the_buttons_say_what_ben_picked():
    for word in ("same_player", "another_candidate", "new_player", "not_sure"):
        assert f'"{word}"' in JS or f"{word}:" in JS, word
    assert re.findall(r'^  (same_player|another_candidate|new_player|not_sure): "([^"]+)",$', JS, flags=re.M)[:4] == [
        ("same_player", "Same player"), ("another_candidate", "Different player: pick him"),
        ("new_player", "Different player: he is new"), ("not_sure", "Not sure")]
    decided = re.search(r"const DECIDED_WORDS = \{(.*?)\n\};", JS, flags=re.S).group(1)
    assert re.findall(r'(\w+): "([^"]+)"', decided) == [
        ("same_player", "Same player"), ("another_candidate", "Different player, picked"),
        ("new_player", "Different player, he is new")]
    assert '`Decided: ${DECIDED_WORDS[decision.decision]}`' in JS and '"Marked not sure"' in JS
    for old in ('"Another player"', '"New player"', '"Pick another"'):
        assert old not in JS, old
    assert "Once a row is decided, the same question does not come back." in HTML
    assert HTML.index("Not sure leaves the row open and marks it for the app admin.") < HTML.index("Once a row is decided")


NOTES = {
    "review_fuzzy_matches": "Applies at the next daily run.",
    "review_dynasty_crosswalk": "Applies at the next daily run.",
    "review_fantrax_crosswalk": "Stored at the next daily run. It is used once the Fantrax matching runs again.",
}


def test_the_page_says_per_list_when_a_decision_shows_and_not_one_sentence_for_all_three():
    assert ("A decision is stored at the next daily run. Until then it can be undone, "
            "by the person who made it or an app admin.") in HTML
    assert "applies at the next daily run" not in HTML.lower()
    for table, note in NOTES.items():
        assert re.search(rf'table: "{table}",\n\s+title: "[^"]+",\n\s+note: "{re.escape(note)}",\n', JS), table
    assert JS.count("Applies at the next daily run.") == 2
    assert "weekly update" not in JS
    assert "queue.note" in JS and "APPLY_NOTE" not in JS


def test_it_is_named_gm_desk_and_credits_its_sources():
    assert re.search(r"<title>GM Desk\b", HTML)
    assert re.search(r"<h1>(.*?)</h1>", HTML).group(1) == "The review queue"
    (footer,) = re.findall(r'<footer class="source-credit">(.*?)</footer>', HTML, flags=re.S)
    assert '<a href="https://nflverse.com" rel="noopener noreferrer">nflverse</a> (CC BY 4.0)' in footer
    assert "Fantrax" in footer and "https://fantrax" not in footer.lower()
    assert "/docs/DATA-USE.md" in footer


def test_a_session_that_could_not_be_checked_shows_the_read_error_and_does_not_leave_the_page():
    load = JS[JS.index("async function load()"):]
    load = load[:load.index("\n}\n")]
    assert re.search(r'if \(desk\.sessionFailed\) \{\s*show\("read-error"\);\s*return;\s*\}', load)
    assert load.index("if (desk.sessionFailed)") < load.index("window.location.replace(Desk.SHELL_URL)")
