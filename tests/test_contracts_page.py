"""Static checks of GM Desk's Contracts page, contracts.html and contracts.js (#868, PRs 1b-1,
1b-2, 1c and 2; ADR-0025 decision 9, ADR-0026 decision 8). The page's security rules are those
of the shell, app.html and app.js, with its own origin for the static file and no sign-in
callback: no rule is loosened. The page writes, in two functions only. It is the one page of
GM Desk that holds the choices, the share switch, the cap and the dead money, since choices.html
and team.html only send the visitor on (test_app_page.py). The filters, the search and the whole
league add no request, no sort and no markup: every value is still written as text, and a figure
that is missing never reads as zero."""
import re
from pathlib import Path

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
SHELL_HTML = (FRONTEND / "app.html").read_text(encoding="utf-8")
DESK = (FRONTEND / "desk.js").read_text(encoding="utf-8")
HTML = (FRONTEND / "contracts.html").read_text(encoding="utf-8")
JS = (FRONTEND / "contracts.js").read_text(encoding="utf-8")

BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
TABLES = ["choice_windows", "contract_choices", "team_choice_sharing"]


def _csp(html):
    (content,) = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    return {d.split()[0]: d.split()[1:] for d in (p.strip() for p in content.split(";")) if d}


def _scripts(html):
    return re.findall(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S)


def _const(name, js=JS):
    (value,) = re.findall(rf'^const {name} = "([^"]*)";$', js, flags=re.M)
    return value


def _function(name, js):
    start = re.search(rf"^(async )?function {name}\(", js, flags=re.M)
    assert start, f"{name} is not in the file"
    return js[start.start(): js.index("\n}\n", start.start()) + 3]


def _block(name, js):
    start = re.search(rf"^const {name} = ", js, flags=re.M)
    assert start, f"{name} is not in the file"
    return js[start.start(): js.index("\n", js.index(";\n", start.start()))]


def test_the_policy_is_the_shells_but_for_its_own_origin_for_the_static_file():
    csp, shell = _csp(HTML), _csp(SHELL_HTML)
    assert {k: v for k, v in csp.items() if k != "connect-src"} == {k: v for k, v in shell.items() if k != "connect-src"}
    assert shell["connect-src"] == csp["connect-src"] == ["'self'", BACKEND]
    assert csp["default-src"] == ["'none'"]
    assert csp["connect-src"] == ["'self'", BACKEND]
    assert csp["script-src"] == ["'self'", CDN_BUILD]
    assert csp["style-src"] == ["'self'", "'unsafe-inline'"] and csp["img-src"] == ["'self'"]
    assert csp["base-uri"] == ["'none'"] and csp["form-action"] == ["'none'"]
    assert BACKEND not in JS and BACKEND in DESK


def test_the_page_loads_desk_js_its_own_file_and_the_same_pinned_build_with_the_same_hash_and_no_inline_script():
    scripts = _scripts(HTML)
    assert all(body.strip() == "" for _, body in scripts), "no inline script"
    assert [re.search(r'src="([^"]+)"', attrs).group(1) for attrs, _ in scripts] == [CDN_BUILD, "desk.js", "contracts.js"]
    shell_cdn = _scripts(SHELL_HTML)[0][0]
    cdn = scripts[0][0]
    assert re.search(r'integrity="([^"]+)"', cdn).group(1) == re.search(r'integrity="([^"]+)"', shell_cdn).group(1)
    assert 'crossorigin="anonymous"' in cdn
    assert not re.search(r"\son[a-z]+=", HTML), "no inline handler"


def test_the_page_holds_no_constant_and_no_session_rule_of_the_shared_script_and_uses_its_client():
    for name in ("BACKEND_URL", "PUBLISHABLE_KEY", "STORAGE_KEY", "PAGE_URL", "SHELL_URL"):
        assert f"const {name}" not in JS, name
    assert "const client = Desk.client;" in JS
    for needle in ("storage:", "persistSession", "flowType", "detectSessionInUrl", "sessionStorage", "localStorage", "document.cookie"):
        assert needle not in JS, needle
    assert "sb_secret_" not in JS and "service_role" not in JS
    assert 'data-callback="no"' in HTML


def test_sign_in_and_sign_out_are_the_shared_scripts_and_the_page_holds_the_head_of_no_other_page():
    assert "window.location.replace(Desk.SHELL_URL)" in JS
    for needle in ("signInWithOAuth", "signOut", "redirectTo", "provider:"):
        assert needle not in JS, needle
    assert '<header id="desk-head" data-page="contracts.html" data-callback="no"></header>' in HTML
    assert '<h1 id="team-name" tabindex="-1">Teams</h1>' in HTML
    for gone in ('class="head"', 'id="menu"', 'id="who"', 'id="sign-out"', "Back to GM Desk", "<nav"):
        assert gone not in HTML, gone


def _without_writes(js):
    for name in ("writeChoice", "writeShared"):
        js = js.replace(_function(name, js), "")
    return js


def test_the_page_uses_only_its_three_app_tables_and_writes_in_the_two_moved_functions_only():
    assert 'db: { schema: "app" }' in DESK and 'db: { schema' not in JS
    assert sorted(set(re.findall(r'client\.from\("([a-z_]+)"\)', JS))) == TABLES
    for needle in (".upsert(", ").delete(", ".rpc(", ".schema(", "locked_value", "changed_at", "action_id"):
        assert needle not in JS, needle
    assert not re.search(r'from\("[a-z_]+"\)\s*\.delete\(', JS) and "table.delete(" not in JS
    rest = _without_writes(JS)
    for needle in (".insert(", ".update(", "changed_by", "origin:"):
        assert needle in JS and needle not in rest, needle
    assert JS.count(".insert(") == 2 and JS.count(".update(") == 2
    assert 'const body = { choice, origin: "app", changed_by: state.userId };' in _function("writeChoice", JS)
    assert "const body = { shared, changed_by: state.userId };" in _function("writeShared", JS)


def test_no_discord_id_or_profile_is_read_and_nothing_is_logged():
    for needle in ("user_metadata", "identities", "provider_id", "getUser", "console."):
        assert needle not in JS, needle
    assert JS.count("session.user") == 1 and "state.userId = desk.session.user.id;" in _function("load", JS)
    assert "@" not in re.search(r"<header\b.*?</header>", HTML, flags=re.S).group(0)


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
    assert _const("CONTRACTS_URL") == "data/contracts.json"
    # The one http:// is the radar's svg namespace, a name and no address (#1107); nothing is requested with it.
    assert 'const SVG_NS = "http://www.w3.org/2000/svg";' in JS
    assert "http://" not in JS.replace('"http://www.w3.org/2000/svg"', "") and "http://" not in HTML
    assert _const("OVERVIEW_URL") == "data/overview.json"


def test_the_read_order_is_the_desk_read_the_windows_the_file_the_choices_and_the_sharing():
    load = _function("load", JS)
    read = [m for m in re.findall(r'Desk\.read\(\)|from\("([a-z_]+)"\)|api\(([A-Z_]+)\)', load)]
    assert [a or b or "Desk.read" for a, b in read] == [
        "Desk.read", "choice_windows", "CONTRACTS_URL", "contract_choices", "team_choice_sharing"]
    assert 'filter((w) => w.season_id === state.seasonId)' in load
    assert load.count('.eq("season_id", state.seasonId)') == 2
    assert load.index("window.location.replace(Desk.SHELL_URL)") < load.index('from("choice_windows")')
    assert "state.mine = new Set(desk.teams.map((t) => t.team_key));" in load


def test_the_writes_and_the_share_switch_keep_their_order_of_insert_then_update_and_their_words():
    assert _const("DUPLICATE_KEY") == "23505"
    write = _function("writeChoice", JS)
    assert write.index("table.insert(") < write.index("made.error.code !== DUPLICATE_KEY") < write.index("table.update(")
    assert write.count("data.length === 1") == 2
    shared = _function("writeShared", JS)
    assert shared.index("table.insert(") < shared.index("made.error.code !== DUPLICATE_KEY") < shared.index("table.update(")
    assert shared.count("data.length === 1") == 2
    toggle = _function("shareToggle", JS)
    for words in ("Share this team's choices with the league", '"Shared." : "Not shared."',
                  "Not saved. The window may be closed or the save was refused."):
        assert words in toggle, words
    assert "box.disabled = !anyOpen();" in toggle


def test_the_page_sorts_the_players_in_one_function_and_reads_only_the_range_of_the_rows_own_position():
    assert JS.count(".sort(") == 2, "the picker's league order, and sortRows"
    assert ".sort(" in _function("sortRows", JS) and ".sort(" in _function("fillPicker", JS)
    for name in ("rosterRow", "rosterTable", "leagueTable", "cardsSection", "renderCards", "allRows"):
        assert ".sort(" not in _function(name, JS), name
    assert not re.search(r"Object\.(keys|values|entries)\([^)]*salary_range", JS)
    assert not re.search(r"for \(const \w+ in ", JS)
    assert "ranges[player.position]" in JS


def test_the_four_window_lines_and_the_card_words_are_the_briefs():
    for text in ("Open until ${at}.", "A choice saves when you click it. It stays private until the deadline, unless you show it to the league.",
                 "Locked since ${at}.", "Commissioners can still correct a mistake until ${last}.",
                 "Final since ${at}.", "No deadline set yet.",
                 "Moves to 1st: the commissioners do it.", "Moves back to Minor: the commissioners do it.",
                 "Private until the deadline", "Choices are being published",
                 "No players on this roster.", "left to make.", "Dead Money by drop (${drops.length})"):
        assert text in JS, text
    assert 'kept: "Kept"' in JS and 'let_go: "Let go"' in JS
    assert "The contracts could not be read." in HTML
    assert ("You have no team here. This page is for league members: the owners and everyone with a role in this league. "
            "Do you own a team? Ask a commissioner to link this Discord account to it.") in HTML


def test_the_only_controls_are_the_buttons_the_search_and_the_one_share_checkbox_of_the_moved_function():
    assert "<input" not in HTML and "<form" not in HTML
    assert 'type = "search"' in JS and JS.count('node("input")') == 1, "the one node-made control is the search"
    assert JS.count('document.createElement("input")') == 1 and 'box.type = "checkbox";' in _function("shareToggle", JS)
    assert JS.count('type = "checkbox"') == 1


def test_keep_and_let_go_stand_only_on_the_readers_own_free_agent_copies_while_the_window_is_open():
    actions = _function("choiceActions", JS)
    assert "state.mine.has(team.team_key)" in actions and "isFreeAgent(player)" in actions
    assert 'windowState() !== "open"' in actions
    assert actions.index("return null") < actions.index('node("button"')
    assert "due" not in actions and "isClosedForGood" not in actions
    assert '["keep", "Keep"], ["let_go", "Let go"]' in actions
    assert "choiceActions(team, player)" in _function("choicePart", JS)
    assert "choicePart(team, player, wrap)" in _function("decisionCell", JS)
    assert JS.count("choiceActions(") == 2


def test_a_choice_is_saved_at_the_click_and_the_stored_choice_changes_only_after_a_confirmed_write():
    save = _function("saveChoice", JS)
    assert save.index("await writeChoice(team.team_key, player, value)") < save.index("if (ok) {")
    assert save.count("state.choices.set(") == 1 and save.index("state.choices.set(") > save.index("if (ok) {")
    assert "state.pinned.add(" in save and 'text: "Saved."' in save
    assert "NOT_SAVED" in save and "const NOT_SAVED = " in JS and "was not saved" in JS
    assert "catch (failure)" in save


def test_a_saved_row_stays_in_its_filter_until_the_list_is_changed():
    assert "to_decide: (team, player) => undecided(team, player)" in _block("DECISION_TESTS", JS)
    passes = _function("passes", JS)
    assert 'f.decision !== "all" && f.decision === f.pinnedUnder && f.pinsOn && state.pinned.has(faKey(team, player))' in passes
    undecided = _function("undecided", JS)
    assert "isFreeAgent(player)" in undecided and "state.mine.has(team.team_key)" in undecided
    assert "!state.choices.has(" in undecided
    assert "undecided(team, player)" in _function("choicesLeft", JS)
    for place in (_function("setView", JS), _function("ensureSearch", JS), _function("filtersChanged", JS)):
        assert "state.pinned.clear();" in place
    assert "state.pinned.clear()" not in _function("repaintChoices", JS)
    search = _function("ensureSearch", JS)
    assert search.index("state.pinned.clear();") < search.index("renderFilterButtons();") < search.index("repaintCards();")


def test_the_planners_words_for_a_refused_save_and_for_the_next_season_sentence_are_in_the_page():
    assert _const("NOT_SAVED") == ("The choice was not saved. The window may be closed or the save was refused. "
                                   "Reload to see what is saved.")
    assert _const("NEXT_SEASON_OWN") == ("Next season counts the contracts already set for it. "
                                         "The key figure for next season's cap room takes off the free agents you keep.")
    assert _const("NEXT_SEASON_OTHER") == "Next season counts the contracts already set for it, and no free agents yet."
    assert _const("NEXT_SEASON_PUBLISHED") == ("Next season counts the contracts already set for it. "
                                               "The key figure for next season's cap room takes off the free agents kept.")
    section = _function("drawCapSection", JS)
    assert 'published ? NEXT_SEASON_PUBLISHED : own ? NEXT_SEASON_OWN : NEXT_SEASON_OTHER, "muted next-season"' in section
    assert "publishedRoom(team) !== null" in section, "after the decisions every team's section has the sentence"


def test_next_seasons_cap_room_is_the_one_subtraction_of_the_kept_prices_from_the_published_figure():
    room = _function("nextRoom", JS)
    assert "cap_room" in room and "- player.price" in room
    assert room.count(" - ") == 1 and "reduce(" in room
    assert "nextSeason(team)" in room and "is_current_season" in _function("nextSeason", JS)
    assert 'savedChoice(team, player) === "keep"' in _function("keptCopies", JS)
    assert "state.mine.has(team.team_key)" in _function("keptCopies", JS)
    # The key figure is nextRoom's value, written by mil(); a kept player with no price reads Not known, and the line names him.
    figure = _function("nextRoomFigure", JS)
    assert "nextRoom(team)" in figure and "NOT_KNOWN" in figure and "No price yet for ${" in figure and "mil(room.value)" in figure
    assert figure.index("NOT_KNOWN") < figure.index("mil(room.value)")
    assert _const("NOT_KNOWN") == "Not known"
    assert _const("WITH_KEPT") == "with the kept players" and _const("NO_FREE_AGENTS_YET") == "no free agents yet"
    assert 'figureRow("cap_room_next", "Cap room next season", next.value, next.note)' in _function("drawFigures", JS)
    assert "+ player.price" not in JS and "+= player.price" not in JS


def test_the_page_adds_up_no_figure_it_prints_in_the_cap_table_or_the_dead_money_charges():
    for name in ("money", "rate", "capTable", "dropRow", "dropList"):
        text = _function(name, JS)
        for needle in ("reduce(", "+=", "-=", "*=", "/=", ".sum", "Math.max", "Math.min", "Math.abs",
                       "Math.floor", "Math.ceil", "Math.trunc", "parseFloat(", "Number("):
            assert needle not in text, (name, needle)
        assert set(re.findall(r"Math\.\w+", text)) <= {"Math.round"}, name
        assert not re.search(r"[\w)\]] [-*/%] [\w(]", text), f"{name}: no arithmetic between two values"
        assert not re.search(r"[\w)\]] \+ [\w(\d]", text), f"{name}: no addition of two values"
        assert re.findall(r"\+\+|--", text) == [], name


def test_the_share_switch_stands_in_the_roster_panel_of_an_own_team_and_nowhere_else():
    head = _function("drawRosterHead", JS)
    assert "shareSwitch(team)" in head and "state.mine.has(team.team_key)" in head
    assert head.index("const own = Boolean(team) && state.mine.has(team.team_key);") < head.index("shareSwitch(team)")
    assert "if (own) {" in head and JS.count("shareSwitch(") == 2, "its definition and the one place in the roster panel"
    assert JS.count("shareToggle(") == 2 and "shareToggle(team)" in _function("shareSwitch", JS)
    assert "state.windows.values()" in _block("anyOpen", JS) and 'state === "open"' in _block("anyOpen", JS)


def test_a_share_write_ends_on_the_switch_that_is_on_the_page_around_the_moved_text():
    switch = _function("shareSwitch", JS)
    assert "shareToggle(team)" in switch and "label.dataset.team = team.team_key;" in switch
    assert "new MutationObserver(" in switch and "paintShares(team.team_key)" in switch
    assert switch.index("paintShare(label)") < switch.index("new MutationObserver(")
    paint = _function("paintShare", JS)
    assert paint.index("note.saving") < paint.index("state.sharing.get(teamKey) === true")
    assert "box.disabled = true;" in paint and "say(status, SAVING);" in paint and "say(status, note.text, note.kind);" in paint
    assert "state.sharing.set(" not in JS.replace(_function("shareToggle", JS), "")
    assert "state.shareNotes = new Map();" in _function("load", JS)


def test_a_save_pins_its_row_only_under_a_decision_filter_and_only_while_the_list_is_unchanged():
    save = _function("saveChoice", JS)
    assert "const pinning = activeDecision() !== DECISION_FILTERS.all.key;" in save
    assert "const epoch = state.listEpoch;" in save
    assert save.index("const pinning") < save.index("await writeChoice(") < save.index("pinning && epoch === state.listEpoch")
    assert save.count("state.pinned.add(") == 1 and save.index("pinning && epoch === state.listEpoch") < save.index("state.pinned.add(")
    for place in (_function("setView", JS), _function("ensureSearch", JS), _function("filtersChanged", JS)):
        assert place.index("state.pinned.clear();") < place.index("state.listEpoch += 1;"), place[:40]
    assert JS.count("state.listEpoch += 1;") == 3 and "state.listEpoch" not in _function("repaintChoices", JS)
    # A pinned row counts only under the Decision button it was saved under (F1 of the review of PR #1184).
    counted = _function("passes", JS)
    assert counted.count("state.pinned.has(") == 1 and "f.decision === f.pinnedUnder" in counted
    assert counted.index("f.decision === f.pinnedUnder") < counted.index("state.pinned.has(")
    assert "pinnedUnder: decision" in _function("currentFilters", JS) and "pinsOn: true" in _function("currentFilters", JS)
    # F8: a Contract or Position button counts a pinned row only while it is pressed.
    count = _function("countOf", JS)
    assert "f.pinsOn = spec.key === f.contract;" in count
    assert "f.pinsOn = spec.key === \"all\" ? state.selected.size === 0 : state.selected.has(spec.key);" in count
    assert count.index("f.pinsOn = spec.key === f.contract;") < count.index("f.contract = spec.key;")


def test_after_a_save_the_focus_moves_only_when_the_redraw_lost_it_and_the_status_is_set_after_it_is_in_the_page():
    save = _function("saveChoice", JS)
    assert save.index("repaintChoices();") < save.index("document.activeElement") < save.index(".focus()")
    assert "active === document.body" in save and "!active" in save
    assert save.count(".focus()") == 1
    assert save.index('state.notes.set(key, { text: "", kind: "" });') < save.index("repaintChoices();")
    assert save.index("repaintChoices();") < save.index("state.notes.set(key, note);") < save.rindex("say(status, note.text, note.kind);")
    assert 'setAttribute("role", "status")' in _function("choiceActions", JS)


def test_the_readme_says_the_contracts_page_writes_the_choices_and_the_share_switch_in_an_open_window():
    readme = (FRONTEND.parent / "README.md").read_text(encoding="utf-8")
    (lines,) = re.findall(r"^frontend/contracts\.html(.*?)^frontend/review\.html", readme, flags=re.S | re.M)
    text = " ".join(lines.split())
    assert "read only for now" not in text and "it writes nothing" not in text
    assert "choices and the share switch" in text and "Data API" in text and "while a window is open" in text


def test_the_search_field_is_made_by_the_script_once_so_no_failed_or_teamless_page_has_one():
    assert 'node("input")' in _function("ensureSearch", JS)
    load = _function("load", JS)
    assert (load.index("ensureSearch()") > load.index('show("no-member")') and load.index("ensureSearch()") > load.index('show("read-error")')
            and load.index("ensureSearch()") < load.index("render();"))
    assert 'addEventListener("input"' in JS and "onsubmit" not in JS


def test_the_filter_rows_are_the_briefs_in_their_order_and_kept_and_let_go_replace_to_decide_after_the_deadline():
    decisions = re.findall(r'^  [a-z_0-9]+: \{ key: "([a-z_0-9]+)", name: "([^"]+)"', _block("DECISION_FILTERS", JS), flags=re.M)
    assert decisions == [("all", "All"), ("to_decide", "To decide"), ("kept", "Kept"), ("let_go", "Let go")]
    contracts = re.findall(r'\{ key: "([a-z_0-9]+)", name: "([^"]+)" \}', _block("CONTRACT_FILTERS", JS))
    assert contracts == [("all", "All"), ("free_agents", "Free agents"), ("contracts", "Contracts"), ("minors", "Minors")]
    available = _function("availableDecisions", JS)
    assert available.index('windowState() !== "open"') < available.index("DECISION_FILTERS.kept") < available.index("DECISION_FILTERS.to_decide")
    assert "state.mine.has(team.team_key)" in available
    assert "hasExpiringRow()" in _function("availableContracts", JS), "Contracts is drawn only with a row on the Expiring list"
    assert 'player.contract_id === MINOR_CONTRACT' in JS and 'const MINOR_CONTRACT = "Minor";' in JS
    assert "hasMove(player, MINOR_LIST)" in JS and "hasMove(player, EXPIRING_LIST)" in JS
    assert 'const MINOR_LIST = "minor-to-1st";' in JS and 'const EXPIRING_LIST = "expiring";' in JS


def test_to_decide_counts_only_the_readers_own_teams():
    undecided = _function("undecided", JS)
    assert "state.mine.has(team.team_key)" in undecided and "isFreeAgent(player)" in undecided
    assert "state.choices.has(" in undecided
    assert "undecided(team, player)" in _block("DECISION_TESTS", JS)


def test_the_whole_league_is_the_last_picker_entry_and_the_rows_follow_the_league_order():
    assert 'const LEAGUE = "league";' in JS
    picker = _function("fillPicker", JS)
    assert "state.league = [...teams].sort(Desk.byLeagueOrder)" in picker, "the one order: the list, and the first own team to land on"
    assert "const teams = state.league;" in _function("viewTeams", JS)
    assert "localeCompare" not in JS, "no order of the page's own"
    assert picker.index("group.appendChild(option)") < picker.index('"Whole league"'), "Whole league is the last entry"
    assert "${nameOf(team)} (yours)" in picker and "My teams" not in JS and "MINE" not in JS
    columns = _function("columnsFor", JS)
    assert re.findall(r'sorted\("([a-z]+)"', columns) == ["team", "player", "position", "age", "lineup", "contract",
                                                          "seasons", "salary"]
    for name in ("rosterRow", "leagueTable"):
        assert ".sort(" not in _function(name, JS), name
    assert "for (const team of viewTeams())" in _function("allRows", JS)
    assert "decisionCell(team, player)" in _function("rosterRow", JS)
    assert "Desk.byLeagueOrder(a.team, b.team)" in _function("compareRows", JS) + JS.split("const fileOrder")[1][:120]
    assert JS.count(".sort(") == 2


def test_the_words_of_the_empty_states_and_the_new_rows_are_the_briefs():
    for text in ("The Contracts button appears once a player is on the Expiring list. The list opens on ${",
                 "Moves back to Minor", 'const PRICE_ABOVE = "Above the highest salary now";',
                 'const PRICE_BELOW = "Below the lowest salary now";',
                 'const NO_MATCH = "No player matches";', 'const NO_PLAYERS = "No players on this roster.";',
                 "Whole league"):
        assert text in JS, text
    assert 'move.move_to === MINOR_CONTRACT' in _function("minorMoveText", JS)
    assert "Choose now" not in JS and "See" not in re.findall(r'node\("button", "([^"]+)"', JS)
    assert 'windowState() === "open" && choicesLeft(other) > 0' in _function("otherTeamsLine", JS)


def test_a_filter_and_the_search_read_the_whole_roster_and_each_count_is_what_its_button_would_show():
    rows = _function("allRows", JS)
    assert "listOf(team.players)" in rows and "player.due" not in rows
    count = _function("countOf", JS)
    assert "passes(team, player, f, false)" in count, "a count holds the other two rows, never the search"
    assert "f.decision = spec.key" in count and "f.contract = spec.key" in count and "f.covered =" in count
    assert "state.expanded" not in JS and "show-rest" not in JS


def test_the_opening_day_is_read_from_date_parts_and_not_from_a_locale_text():
    day = _function("beforeExpiring", JS)
    assert "formatToParts" in day and "toLocaleDateString" not in day
    assert 'timeZone: "America/New_York"' in day


def test_the_price_line_compares_the_price_with_the_range_and_not_the_place_of_the_mark():
    bar = _function("salaryBar", JS)
    assert "marker > high" in bar and "marker < low" in bar
    assert "place(marker)" not in bar.split("const bar = ")[0]
    assert bar.index("marker > high") < bar.index('"aria-label"') < bar.index("bar-scale") < bar.index('"muted range-note"')


def test_the_two_question_mark_buttons_are_gone_and_their_texts_are_the_first_two_of_what_the_columns_mean():
    assert "function help(" not in JS and 'node("button", "?"' not in JS and "HELP" not in JS
    assert "mouseover" not in JS and "mouseenter" not in JS and ".title =" not in JS
    terms = re.findall(r'^  \["([^"]+)", "([^"]+)"\],$', _block("TERMS", JS), flags=re.M)
    assert [name for name, _ in terms][:2] == ["Cap room", "Dead Money"]


def test_the_cap_room_text_names_the_reinvestment_as_the_ledger_adds_it():
    (text,) = re.findall(r'\["Cap room", "([^"]+)"\]', JS)
    assert "after the salaries counted and the dead money, with any reinvestment the team bought added" in text
    assert "charge" not in text


def test_the_reinvestment_row_is_named_for_what_it_gives_not_as_a_charge():
    assert '{ key: "reinvestment_cap", label: "Reinvestment", hideWhenZero: true }' in JS
    assert "Reinvestment charge" not in JS


def test_the_decision_cell_holds_the_choice_buttons_or_its_words_and_the_card_title_is_gone():
    assert "Keep or let go:" not in JS and "choice-title" not in JS
    cell = _function("decisionCell", JS)
    # The first that fits: a choice, then a minor-to-1st row, then an Expiring row, then any other Minor.
    assert (cell.index("choicePart(team, player, wrap)") < cell.index("MINOR_LIST") < cell.index("EXPIRING_LIST")
            < cell.index("player.contract_id === MINOR_CONTRACT"))
    assert 'node("span", text, shown)' in _function("choicePart", JS)


def test_the_page_is_named_gm_desk_and_credits_its_sources():
    assert re.search(r"<title>GM Desk\b", HTML)
    assert re.search(r"<title>GM Desk: Teams</title>", HTML)
    assert "<h1>" not in HTML and HTML.count("<h1 ") == 1, "the one h1 is the team's name"
    (footer,) = re.findall(r'<footer class="source-credit">(.*?)</footer>', HTML, flags=re.S)
    assert '<a href="https://nflverse.com" rel="noopener noreferrer">nflverse</a> (CC BY 4.0)' in footer
    assert "Fantrax" in footer and "https://fantrax" not in footer.lower()
    assert "/docs/DATA-USE.md" in footer


def test_a_figure_that_is_missing_reads_as_missing_never_as_zero():
    assert re.search(r'const NOT_AVAILABLE = "Not available";', JS)
    assert "|| 0" not in JS and "?? 0" not in JS


def test_an_amount_is_printed_by_the_currency_format_so_a_negative_reads_minus_dollar():
    assert 'new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 })' in JS
    assert "DOLLARS.format(value)" in JS
    assert JS.count("$${") == 1 and "$${" in _function("mil", JS), \
        "no hand-built dollar string but the one-decimal millions of mil(), which writes a negative with its minus sign"
    assert '${value < 0 ? "-" : ""}$${(Math.abs(value) / MILLION).toFixed(1)}M' in _function("mil", JS)


def test_the_session_is_read_inside_the_try_and_a_returned_error_shows_the_error_text():
    load = _function("load", JS)
    assert load.index("try {") < load.index("Desk.read()") < load.index("} catch")
    assert "const desk = await Desk.read();" in load
    assert re.search(r'if \(desk\.sessionFailed\) \{\s*show\("read-error"\);\s*return;\s*\}', load)
    assert re.search(r'if \(desk\.failed\) \{\s*show\("read-error"\);\s*return;\s*\}', load)
    assert load.index("if (desk.sessionFailed)") < load.index("window.location.replace(Desk.SHELL_URL)")
    assert 'client.auth.getSession' in DESK and 'getSession' not in JS
    assert 'catch (failure) {\n    show("read-error");' in load


def test_the_dead_money_line_is_the_trade_pages_words_written_as_text_never_through_a_date():
    trade = (FRONTEND / "trade.html").read_text(encoding="utf-8")
    assert "'Dead Money as of '" in trade
    assert "`Dead Money as of ${text}`" in JS and '"unknown"' in JS and "'unknown'" in trade
    months = re.findall(r"'(\w{3})'", re.search(r"const MONTHS = \[(.*?)\];", trade, flags=re.S).group(1))
    assert re.findall(r'"\d\d": "(\w{3})"', JS) == months and len(months) == 12
    line = _function("deadMoneyLine", JS)
    assert "Date" not in line and "timeZone" not in line
    assert re.search(r"typeof day === \"string\" \? DAY_PATTERN\.exec\(day\) : null", line)
    assert 'node("p", `Dead Money as of ${text}`' in line


def test_the_line_stands_under_the_cap_table_of_the_one_team_view_and_under_the_charges_heading():
    one = _function("drawCapSection", JS)
    assert 'wrap.appendChild(deadMoneyLine(state.file.dead_money_as_of, "cap"));' in one
    assert one.index("capTable(team)") < one.index("dayNote(team)") < one.index('deadMoneyLine(state.file.dead_money_as_of, "cap")')
    drops = _function("dropList", JS)
    assert drops.index('node("h3", "Dead money charges")') < drops.index('deadMoneyLine(day, "charges")') < drops.index("team.drops.length === 0")
    assert "dropList({ ...team, drops }, state.file.dead_money_as_of)" in _function("drawDropsSection", JS)


def test_the_roster_read_sentences_speak_of_salaries():
    assert "`Salaries from the roster read on ${at}. They cover both seasons.`" in JS
    assert '"The day of the roster read is not recorded for these salaries."' in JS


def test_the_export_publishes_the_page_and_its_script():
    export = (FRONTEND.parent / "export_static.py").read_text(encoding="utf-8")
    assert '"contracts.html", "contracts.js"' in export
    assert 'contracts_router.contracts()' in export and '"contracts.json"' in export


def test_the_four_decisions_are_said_in_the_briefs_words_and_their_second_lines_are_in_the_terms():
    block = _block("DECISION_WORDS", JS)
    for words in ('kept: "Kept"', 'let_go: "Let go"', 'no_choice: "No choice made"',
                  'not_applicable: "N/A: claimed after the deadline"'):
        assert words in block, words
    terms = _block("TERMS", JS)
    assert "on an X contract next season" in terms and "returns to the free agent pool after this season" in terms
    assert _const("NOT_ON_ROSTER") == "Not on the roster" and _const("CHECK_BY_HAND") == "Check by hand"
    assert _const("NO_PRICE") == "No price yet"
    assert _const("FOLLOWS_TODAY") == "Follows today's contract. It can change when the commissioners make the move."
    assert _const("PROVISIONAL") == "It is provisional until the commissioners set the contracts."


def test_a_published_row_shows_only_once_the_window_has_passed_and_only_the_live_view_says_so():
    published = _function("publishedRow", JS)
    assert "isClosedForGood()" in published and "player.rollover" in published
    assert re.search(r"return isClosedForGood\(\) &&[^;]*\? row : null;", published), "the gate comes first in the one return"
    assert 'windows.get(FA_KIND)' in JS or "state.windows.get(FA_KIND)" in JS
    for table in ("dim_choice_window", "fact_rollover_label"):
        assert table not in JS, f"the page reads {table} from nowhere: the live view and the static file only"
    assert 'from("choice_windows")' in JS
    assert "provisionalNote" in _function("cardsSection", JS) and "provisionalNote" in _function("leagueTable", JS)
    assert 'windowState() === "passed" && hasPublished(teams)' in _function("provisionalNote", JS), "never on the final day"


def test_the_page_works_out_no_label_and_no_salary_from_the_published_row():
    for name in ("publishedRow", "knownDecision", "decisionGroup", "choicePart", "nextSeasonValue",
                 "moveChangesLabel", "nextSeasonBlock", "publishedRoom"):
        text = _function(name, JS)
        for needle in ("reduce(", "+=", "-=", "*=", "/=", ".sum", "Math.", "parseFloat(", "Number("):
            assert needle not in text, (name, needle)
        assert not re.search(r"[\w)\]] [-*/%] [\w(]", text), f"{name}: no arithmetic between two values"
        assert not re.search(r"[\w)\]] \+ [\w(\d]", text), f"{name}: no addition of two values"
    assert "next_cap_room_after_kept" in _function("publishedRoom", JS)
    assert "publishedRoom(team)" in _function("nextRoom", JS)


def test_a_filter_and_a_team_line_count_the_published_decision_and_the_live_one_only_for_a_copy_with_no_row():
    group = _function("decisionGroup", JS)
    assert group.index("publishedRow(player)") < group.index('saved === "keep"')
    assert '|| "check"' in group and '"waiting"' in group
    tests = _block("DECISION_TESTS", JS)
    assert 'decisionOf(team, player) === "kept"' in tests and 'decisionOf(team, player) === "let_go"' in tests
    assert "decisionGroup(team, player)" in _function("decisionOf", JS)
    groups = re.findall(r'\["([a-z_]+)", "([^"]+)"\],?\n', _block("DECISION_GROUPS", JS) + "\n")
    assert [text for _, text in groups] == ["kept", "let go", "with no choice made", "claimed after the deadline",
                                            "to check by hand", "being published"]
    left = _function("choicesLeftText", JS)
    assert "hasPublished([team])" in left, "a team with no published row keeps today's line"
    assert left.index("hasPublished([team])") < left.index("left to make."), "the old words stay for the other case"


def test_the_note_on_a_move_stands_on_the_two_cases_of_the_brief_and_no_other():
    move = _function("moveChangesLabel", JS)
    assert "move.list_name === MINOR_LIST" in move
    assert "move.move_to === FIRST_CONTRACT && row.contract_next === MINOR_CONTRACT" in move
    assert "move.move_to === MINOR_CONTRACT && row.contract_next !== MINOR_CONTRACT" in move
    assert _const("FIRST_CONTRACT") == "1st"
    assert "FOLLOWS_TODAY" in _function("nextSeasonBlock", JS)


def test_the_day_of_the_rows_is_said_beside_the_window_after_the_deadline_from_date_parts():
    line = _function("windowLine", JS)
    assert "rolloverDay()" in line and "isClosedForGood()" in line and "rollover-day" in line
    day = _function("rolloverDay", JS)
    assert "DAY_PATTERN.exec(day)" in day and "toLocale" not in day and "new Date(" not in day


# ---- Where the team stands (#1107, PR 1 of 3) ----
APP = (FRONTEND / "app.js").read_text(encoding="utf-8")


def _set_notes(js):
    return dict(re.findall(r'^  (contract|all): "([^"]+)",$', _block("SET_NOTES", js), flags=re.M))


def test_the_notes_under_the_switch_are_the_front_pages_two_sentences_and_one_more():
    assert _set_notes(JS) == _set_notes(APP) != {}
    assert _const("BALANCED_NOTE") == "The values are those of Trade-Bud's balanced setting."
    assert "`${SET_NOTES[standing.set]} ${BALANCED_NOTE}`" in _function("paintStanding", JS)


def test_the_radar_is_made_by_createelementns_never_from_markup_and_the_file_is_read_by_the_one_api():
    assert JS.count("document.createElementNS(SVG_NS, tag)") == 1
    assert 'const SVG_NS = "http://www.w3.org/2000/svg";' in JS
    assert JS.count("OVERVIEW_URL") == 2, "its constant and the one read"
    assert "api(OVERVIEW_URL)" in _function("loadStanding", JS)
    assert len(re.findall(r"\bfetch\(", JS)) == 1
    assert 'id="standing"' in HTML and "<svg" not in HTML and "<svg" not in JS


def test_the_radars_numbers_are_the_drawings():
    assert re.search(r"const RADAR = \{ width: 400, height: 350, cx: 200, cy: 180, radius: 125, labelAt: 1\.13, floor: 0\.06 \};", JS)
    rank = _function("rankFraction", JS)
    assert "RADAR.floor + (1 - RADAR.floor) * (teams - rank) / (teams - 1)" in rank
    assert "teamsInStanding()" in _function("paintStanding", JS)
    assert "Outer edge: 1st of ${teams}. Dashed ring: the middle of the league." in JS
    assert "fill-opacity" not in JS, "the opacity and the two colors are the stylesheet's"
    css = (FRONTEND / "desk.css").read_text(encoding="utf-8")
    assert "fill-opacity: 0.38" in css and "fill: var(--offense)" in css and "fill: var(--defense)" in css
    assert "stroke: var(--offense)" in css and "stroke: var(--defense)" in css


def test_the_panel_has_no_word_of_need_surplus_or_what_to_do():
    panel = "\n".join(_function(name, JS) for name in (
        "standingLines", "paintStanding", "standingControls", "renderStanding", "inWords", "standingTable"))
    panel += "\n".join(re.findall(r'^const (?:STANDING_FAILED|VALUES_UNREADABLE|BALANCED_NOTE|SET_NOTES|SET_BUTTONS)\b.*$', JS, flags=re.M))
    assert re.search(r"\b(need|needs|surplus|should|must|target|avoid|weak|weakness|buy|sell|upgrade)\b", panel, flags=re.I) is None


def test_the_panels_controls_are_drawn_once_and_a_click_repaints_only_the_body():
    paint = _function("paintStanding", JS)
    assert "standingControls()" not in paint and "renderStanding()" not in paint
    controls = _function("standingControls", JS)
    assert controls.count("paintStanding()") == 2 and "renderStanding()" not in controls
    assert "node(\"input\")" not in controls
    assert "standing.compare = null;" in _function("drawStanding", JS)
    assert "drawStanding();" in _function("renderStanding", JS), "a failed drawing says the panel's own line (F2)"
    assert ".sort(" not in "".join(_function(n, JS) for n in ("syncCompare", "renderStanding", "paintStanding")), "Compare with reads the league order"
    assert "for (const team of state.league)" in _function("syncCompare", JS)


# ---- The Teams page (#1107, PR 3 of 3) ----
def _function_in_iife(name, js):
    start = re.search(rf"^  function {name}\(", js, flags=re.M)
    assert start, f"{name} is not in the file"
    return js[start.start(): js.index("\n  }\n", start.start()) + 5]


def test_a_league_member_is_one_function_of_desk_js_beside_may_review_and_no_page_keeps_its_own_list_of_roles():
    assert DESK.count("function isMember(") == 1 and DESK.count("function mayReview(") == 1
    member = _function_in_iife("isMember", DESK)
    assert "read.teams.length > 0" in member and "FOOTBALL" in member and "ALL_LEAGUES" in member
    assert 'const FOOTBALL = "football";' in DESK and 'const ALL_LEAGUES = "*";' in DESK
    assert "mayReview, isMember," in DESK, "exported beside mayReview"
    assert "open: (read) => isMember(read)" in DESK and 'name: "Teams", line: "Rosters and contracts"' in DESK
    assert "Desk.isMember(desk)" in _function("load", JS) and "Desk.isMember(state.read)" in APP
    for text in (JS, HTML):
        assert '"football"' not in text and "league_key" not in text, "the page asks Desk.isMember, never the roles"
    assert "r.role" not in APP.split("Desk.isMember(state.read)")[1][:300], "the front page's links ask Desk.isMember too"


def test_the_page_tells_a_person_who_is_no_member_and_keeps_the_failed_sign_in_apart_from_him():
    load = _function("load", JS)
    assert re.search(r'if \(!Desk\.isMember\(desk\)\) \{\s*show\("no-member"\);\s*return;\s*\}', load)
    # A sign-in that could not be checked, or a failed read, is never shown the text of a person who is no member.
    assert load.index("if (desk.sessionFailed)") < load.index("window.location.replace(Desk.SHELL_URL)") < load.index("if (desk.failed)")
    assert load.index("if (desk.failed)") < load.index("Desk.isMember(desk)") < load.index('from("choice_windows")')
    assert load.index("Desk.isMember(desk)") < load.index("api(CONTRACTS_URL)") < load.index('from("contract_choices")')


def test_the_sec_12_link_is_the_front_pages_address():
    (file,) = re.findall(r'const BYLAWS_FILE = "([^"]+)";', APP)
    assert _const("BYLAWS_SEC_12") == f"{file}#sec-12--player-contracts--re-signs"
    assert re.search(r'12: \{ label: "Sec\. 12", anchor: "sec-12--player-contracts--re-signs" \}', APP)
    drawn = _function("drawRosterHead", JS)
    assert 'node("a", "Bylaws Sec. 12", "bylaws")' in drawn and "link.href = BYLAWS_SEC_12;" in drawn
    assert 'link.rel = "noopener noreferrer"' in drawn


def test_the_head_holds_the_team_the_conference_the_fantrax_link_and_the_list_in_the_leagues_order():
    drawn = _function("drawHead", JS)
    assert 'el("team-name").textContent = team ? nameOf(team) : "Whole league";' in drawn
    assert "conferenceText(team)" in drawn and "fantraxTeamLink(team)" in drawn and "otherTeamsLine(team)" in drawn
    link = _function("fantraxTeamLink", JS)
    assert '"Open this team in Fantrax"' in link and "Desk.FANTRAX_LEAGUE_ID" in link and "roster;teamId=" in link
    assert 'link.target = "_blank"' in link and 'link.rel = "noopener noreferrer"' in link
    assert _const("FANTRAX_TEAM") == "https://www.fantrax.com/fantasy/league"
    assert '<label for="picker">Team</label>' in HTML
    conference = _function("conferenceText", JS)
    assert conference.index("conference_name") < conference.index("Conference ${team.conference}")


def test_the_address_follows_the_list_by_replace_state_and_a_hash_change_opens_the_team_it_names():
    follow = _function("followAddress", JS)
    assert 'window.history.replaceState(null, "", hash)' in follow and "pushState" not in JS
    assert "encodeURIComponent(view)" in follow
    landing = _function("landingKey", JS)
    assert landing.index("named === LEAGUE") < landing.index("state.league.some(") < landing.index("state.mine.has(team.team_key)")
    assert "return own ? own.team_key : LEAGUE;" in landing
    assert 'window.addEventListener("hashchange"' in JS
    assert "const key = landingKey(window.location.hash);" in JS
    assert "followAddress(view);" in _function("setView", JS)
    load = _function("load", JS)
    assert "state.view = landingKey(window.location.hash);" in load and "followAddress(state.view);" in load


def test_a_member_with_no_team_has_no_keep_no_share_switch_and_no_to_decide_for_he_owns_none():
    load = _function("load", JS)
    assert "state.mine = new Set(desk.teams.map((t) => t.team_key));" in load
    assert "state.mine.size > 0 && !file.teams.some(" in load, "only an owner can meet the read error of a team missing from the file"
    assert "state.mine.has(team.team_key)" in _function("availableDecisions", JS)
    assert "state.mine.has(team.team_key)" in _function("choiceActions", JS)
    assert _function("drawRosterHead", JS).count("shareSwitch(team)") == 1


def test_the_key_figures_are_the_five_of_the_brief_in_their_order_and_the_players_figure_names_the_pickups():
    figures = _function("drawFigures", JS)
    labels = re.findall(r'figureRow\("([a-z_]+)", "([^"]+)"', figures)
    assert labels == [("cap_room", "Cap room this season"), ("cap_room_next", "Cap room next season"), ("dead_money", "Dead Money"),
                      ("players", "Players"), ("activity", "Activity")]
    assert "mil(current.cap_room)" in figures and "mil(current.dead_money)" in figures
    players = _function("playersFigure", JS)
    assert 'of them ${pickups === 1 ? "a pickup" : "pickups"}' in players
    assert "NOT_AVAILABLE" in _function("activityFigure", JS) and "LOADING" in _function("activityFigure", JS)


def test_the_page_runs_in_the_brief_order_head_figures_closed_sections_roster_where_the_team_stands():
    ids = re.findall(r'id="(team-name|key-figures|cap-line|drops-line|roster-head|filters|cards|standing|columns)"', HTML)
    assert ids == ["team-name", "key-figures", "cap-line", "drops-line", "roster-head", "filters", "cards", "standing", "columns"]
    assert re.search(r'<details id="cap-line"[^>]*>\s*<summary>Cap, line by line</summary>', HTML)
    assert re.search(r'<details id="drops-line"[^>]*>\s*<summary id="drops-summary">Dead Money by drop</summary>', HTML)
    assert 'id="cap-line" class="panel" open' not in HTML and 'id="drops-line" class="panel" open' not in HTML


def test_the_minors_order_is_shown_by_the_seasons_head_and_said_in_words_and_leaving_minors_puts_the_old_order_back():
    assert _const("DUE") == "due"
    assert _const("DUE_WORDS") == "Due now on top, then due within 7 days, then the most games."
    head = _function("headCell", JS)
    assert "state.sort.key === DUE" in head and "aria-sort" in head
    count = _function("paintCount", JS)
    assert "state.sort.key === DUE" in count and "DUE_WORDS" in count
    assert "state.sortBefore" in JS and "state.sort = state.sortBefore;" in JS
    assert 'state.sort = { key: DUE, dir: "desc" };' in JS
