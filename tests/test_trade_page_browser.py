"""The browser run of the trade page, trade.html (#908).

The page is served from its own folder over http, with a fake `data/` folder of made-up
teams and players whose names hold `<`, `&` and both quotes. Each such value must show
exactly as written, the page's content security policy must be present, and every view
must work: the overview with its filters and sort, both drop-downs, both baskets and the
trade result. Marked `browser`: it skips where Chromium is not installed. CI runs it in
the app-browser job, where REQUIRE_BROWSER=1 makes that skip a failure and
BROWSER_TRACE_DIR keeps a trace per case.
"""
import json
import os
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import pytest

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"

TEAM_ONE = 'Team <i>One</i> & "One" \'a\''
TEAM_TWO = "Plain Two"
TEAM_THREE = "Third"
KEY_ONE = 'A&"<1'
KEY_TWO = "A02"
KEY_THREE = "B01"
DIVISION_ONE = "<i>North</i> & \"q\" 'a'"
DIVISION_TWO = "South"
PLAYER = 'Pat <b>O\'Neil</b> & "Jr" &quot;'
PLAYER_ID = "P\"1'&<"
POSITION = "D<L>&\"'"
RISK = '<b>med</b> & "x"'
LABEL = 'need" data-x="1'

STANCES = {"contending": 50.0, "balanced": 40.0, "future": 30.0}
PICK_STANCES = {"contending": 20.0, "balanced": 25.0, "future": 30.0}


def _team(key, name, conference, division, current, nxt):
    return {"team_key": key, "team_name": name, "conference": conference, "division": division,
            "remaining_cap_current_yr": current, "remaining_cap_next_yr": nxt}


def _row(team_key, group, rank, label, side, order, has_values=None):
    row = {"team_key": team_key, "position_group": group, "rank": rank, "n_teams": 3, "label": label,
           "position_count": 4, "side_of_ball_sort_order": side, "position_sort_order": order}
    if has_values is not None:
        row["has_values"] = has_values
    return row


def _profile(mode):
    return {"team_key": "x", "mode": mode, "stance": "Balanced", "stance_confidence": "high",
            "avg_roster_age": 25.5, "risk_threshold": RISK, "risk_confidence": "low", "cap_room_pct": 0.25,
            "trade_activity": "high", "trade_activity_confidence": "medium", "trade_count": 2,
            "trade_pieces_out": 5, "trade_pieces_in": 4,
            "waiver_activity": "low", "waiver_activity_confidence": "high", "waiver_count": 3,
            "free_agent_activity": "medium", "free_agent_activity_confidence": "low", "free_agent_count": 1}


def _player(asset_id, name):
    return {"asset_type": "player", "asset_id": asset_id, "name": name, "position": "QB",
            "side_of_ball_sort_order": 1, "position_sort_order": 1, "contract_value": 10.0, "cap_hit": 10.0,
            "cap_exempt": False, "next_season_salary": 10.0, "age": 25.0, "values": STANCES}


def _pick(year=2027, priced_year=2027):
    return {"asset_type": "pick", "asset_id": f"{year}-R1-A02", "draft_season": year, "priced_year": priced_year,
            "round": 1, "is_slotted": False, "side_of_ball_sort_order": 9, "position_sort_order": 9, "cap_hit": 0.0,
            "next_season_salary": 0.0, "cap_exempt": True, "values": PICK_STANCES}


LABELS = {1: "surplus", 2: "neutral", 3: "need"}
KEYS = (KEY_ONE, KEY_TWO, KEY_THREE)
NAMES = (TEAM_ONE, TEAM_TWO, TEAM_THREE)

CONTRACT_QB = {"contending": (2, 1, 3), "balanced": (1, 2, 3), "future": (3, 2, 1)}
CONTRACT_POS = (3, 1, 2)
ALL_QB = {"contending": (1, 3, 2), "balanced": (3, 1, 2), "future": (2, 3, 1)}
ALL_POS = (1, 3, 2)


def _league(qb, pos, no_values=(), plain=()):
    """One file: ranks per stance, `qb` by stance and `pos` for all; `no_values` groups say has_values false,
    every other group says true, except those in `plain`, which carry no field at all."""
    def rows(qb_ranks):
        out = []
        for group, ranks, side in (("QB", qb_ranks, 1), (POSITION, pos, 2)):
            flag = None if group in plain else group not in no_values
            for key, rank in zip(KEYS, ranks):
                label = LABEL if group == POSITION and rank == 3 else LABELS[rank]
                out.append(_row(key, group, rank, label, side, 1, flag))
        return out
    return {stance: rows(qb[stance]) for stance in qb}


def _grid(qb, pos):
    return {name: [str(q), str(p)] for name, q, p in zip(NAMES, qb, pos)}


CONTRACT = {s: _grid(CONTRACT_QB[s], CONTRACT_POS) for s in CONTRACT_QB}
ALL = {s: _grid(ALL_QB[s], ALL_POS) for s in ALL_QB}
CONTRACT_LINE = "Players on an FA contract are left out of the ranks."
ALL_LINE = "Every rostered player counts in the ranks, those on an FA contract too."
TWO_CONTRACT = "Ranks count contract players only. Change it on Positional Overview."
TWO_ALL = "Ranks count all rostered players. Change it on Positional Overview."
CONTRACT_FILE = "positional-league-contract.json"
ALL_FILE = "positional-league.json"


DATA = {
    "meta.json": {"generated_at": "2026-12-24T00:00:00+00:00", "dead_money_as_of": "2026-11-22"},
    "teams.json": [
        _team(KEY_ONE, TEAM_ONE, "East", DIVISION_ONE, 100.0, 200.0),
        _team(KEY_TWO, TEAM_TWO, "East", DIVISION_ONE, 90.0, 190.0),
        _team(KEY_THREE, TEAM_THREE, "West", DIVISION_TWO, 80.0, 180.0),
    ],
    ALL_FILE: _league(ALL_QB, ALL_POS, plain=("QB", POSITION)),
    CONTRACT_FILE: _league(CONTRACT_QB, CONTRACT_POS),
    "profiles.json": {k: {"my": _profile("my"), "counterparty": _profile("counterparty")}
                      for k in (KEY_ONE, KEY_TWO, KEY_THREE)},
    f"assets/{KEY_ONE}.json": {"players": [_player(PLAYER_ID, PLAYER)], "picks": []},
    f"assets/{KEY_TWO}.json": {"players": [], "picks": [_pick()]},
    f"assets/{KEY_THREE}.json": {"players": [], "picks": []},
}


class _Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".html": "text/html"}

    def log_message(self, *args):
        pass

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
        elif path.startswith("/data/"):
            payload = DATA.get(path.removeprefix("/data/"))
            if payload is None:
                self.send_error(404)
                return
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()


@pytest.fixture(scope="module")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Handler, directory=str(FRONTEND)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/trade.html"
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        try:
            chromium = p.chromium.launch()
        except sync_api.Error as exc:
            reason = f"Chromium is not installed: {str(exc).splitlines()[0]}"
            if os.environ.get("REQUIRE_BROWSER"):
                pytest.fail(f"REQUIRE_BROWSER is set but {reason}", pytrace=False)
            pytest.skip(reason)
        yield chromium
        chromium.close()


WATCH = """
window.__violations = [];
document.addEventListener('securitypolicyviolation', e => window.__violations.push(e.violatedDirective));
"""


@pytest.fixture()
def tab(browser, site, request):
    """A fresh page on the trade page, with what the browser said and requested."""
    context = browser.new_context()
    trace_dir = os.environ.get("BROWSER_TRACE_DIR")
    if trace_dir:
        context.tracing.start(screenshots=True, snapshots=True)
    page = context.new_page()
    page.add_init_script(script=WATCH)
    said, requested = [], []
    page.on("console", lambda m: said.append((m.type, m.text)))
    page.on("pageerror", lambda e: said.append(("pageerror", str(e))))
    page.on("request", lambda r: requested.append(r.url))
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    yield page, said, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def _texts(page, selector):
    return page.locator(selector).all_text_contents()


def _clean(page, said, requested, site):
    assert page.locator("i, img, [data-x]").count() == 0
    assert page.evaluate("window.__violations") == []
    assert [m for m in said if m[0] in ("error", "pageerror")] == []
    origin = "{0.scheme}://{0.netloc}/".format(urlparse(site))
    assert all(url.startswith(origin) for url in requested), requested


def test_the_page_has_its_content_security_policy_and_it_is_enforced(tab):
    page, _, _ = tab
    assert page.locator('meta[http-equiv="Content-Security-Policy"]').count() == 1
    page.evaluate("""() => {
        const s = document.createElement('script');
        s.textContent = 'window.__ran = 1';
        document.head.append(s);
    }""")
    page.wait_for_function("window.__violations.length > 0")
    assert any(v.startswith("script-src") for v in page.evaluate("window.__violations"))
    assert page.evaluate("window.__ran") is None


def test_the_overview_shows_every_name_as_written(tab, site):
    page, said, requested = tab
    assert _texts(page, "#myTeam option") == ["-- select --", TEAM_ONE, TEAM_TWO, TEAM_THREE]
    assert page.locator("#myTeam option").nth(1).get_attribute("value") == KEY_ONE
    assert _texts(page, "#overviewFilterChips .chip") == ["All Teams", DIVISION_ONE, DIVISION_TWO]
    assert _texts(page, "#overviewStanceChips .chip") == ["Contending", "Balanced", "Future-Focused"]
    assert _texts(page, "#overviewPlayersChips .chip") == ["Contract players only", "All players"]
    heads =_texts(page, "#overviewTable thead th")
    assert heads[:2] == ["Team ▲", "Cap $ Remaining"] and sorted(heads[2:]) == sorted([POSITION, "QB"])
    first_column = _texts(page, "#overviewTable tbody tr td:first-child")
    assert sorted(first_column) == sorted([TEAM_ONE, TEAM_TWO, TEAM_THREE])
    assert "$100" in _texts(page, "#overviewTable tbody tr")[first_column.index(TEAM_ONE)]
    assert sorted(_texts(page, "#overviewTable tbody .tag")) == ["1", "1", "2", "2", "3", "3"]
    assert page.locator('#overviewTable .tag[class="tag need"]').count() == 1
    _clean(page, said, requested, site)


def test_the_overview_filters_by_division_and_sorts_by_each_column(tab, site):
    page, said, requested = tab
    page.locator("#overviewFilterChips .chip", has_text="South").click()
    assert _texts(page, "#overviewTable tbody tr td:first-child") == [TEAM_THREE]
    assert "selected" in page.locator("#overviewFilterChips .chip").nth(2).get_attribute("class")
    page.locator("#overviewFilterChips .chip").nth(1).click()
    assert sorted(_texts(page, "#overviewTable tbody tr td:first-child")) == sorted([TEAM_ONE, TEAM_TWO])
    page.locator("#overviewFilterChips .chip").nth(0).click()
    before = _texts(page, "#overviewTable tbody tr td:first-child")
    assert len(before) == 3
    page.locator("#overviewTable thead th").nth(0).click()
    assert _texts(page, "#overviewTable tbody tr td:first-child") == before[::-1]
    assert _texts(page, "#overviewTable thead th")[0] == "Team ▼"
    page.locator("#overviewTable thead th", has_text="QB").click()
    assert _texts(page, "#overviewTable tbody tr td:first-child") == [TEAM_ONE, TEAM_TWO, TEAM_THREE]
    page.locator("#overviewTable thead th", has_text="QB").click()
    assert _texts(page, "#overviewTable tbody tr td:first-child") == [TEAM_THREE, TEAM_TWO, TEAM_ONE]
    page.locator("#overviewTable thead th", has_text="Cap $ Remaining").click()
    assert _texts(page, "#overviewTable tbody tr td:first-child") == [TEAM_THREE, TEAM_TWO, TEAM_ONE]
    page.locator("#overviewTable thead th").last.click()
    assert _texts(page, "#overviewTable thead th")[-1] == POSITION + " ▲"
    assert _texts(page, "#overviewTable tbody tr td:first-child") == [TEAM_TWO, TEAM_THREE, TEAM_ONE]
    page.locator("#overviewStanceChips .chip", has_text="Contending").click()
    assert "selected" in page.locator("#overviewStanceChips .chip").nth(0).get_attribute("class")
    _clean(page, said, requested, site)


def test_the_two_drop_downs_follow_the_conference_and_show_names_as_written(tab, site):
    page, said, requested = tab
    page.select_option("#myTeam", value=KEY_ONE)
    assert _texts(page, "#cpTeam option") == ["-- select --", TEAM_TWO]
    assert _texts(page, "#overviewFilterChips .chip")[:1] == ["All Teams"]
    assert sorted(_texts(page, "#overviewTable tbody tr td:first-child")) == sorted([TEAM_ONE, TEAM_TWO])
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#giveAssets tr", state="attached")
    assert _texts(page, "#posLabel-my") == [TEAM_ONE]
    assert _texts(page, "#posLabel-cp") == [TEAM_TWO]
    assert _texts(page, "#giveLabel") == [f"{TEAM_ONE} gives"]
    assert _texts(page, "#receiveLabel") == [f"{TEAM_ONE} receives (from {TEAM_TWO})"]
    assert _texts(page, "#giveBasketLabel") == [f"{TEAM_ONE} trades away:"]
    assert _texts(page, "#receiveBasketLabel") == [f"{TEAM_TWO} trades away:"]
    assert _texts(page, "#capCard-my .signal-line") == [TEAM_ONE]
    assert _texts(page, "#capCard-cp .signal-line") == [TEAM_TWO]
    assert page.locator("#posTable-my tbody tr").count() == 2
    assert POSITION in _texts(page, "#posTable-my tbody tr td:first-child")
    assert LABEL in _texts(page, "#posTable-my tbody .tag")
    page.select_option("#myTeam", value=KEY_THREE)
    assert _texts(page, "#cpTeam option") == ["-- select --"]
    _clean(page, said, requested, site)


def test_the_profile_cards_show_their_values_as_written_and_the_stance_chips_work(tab, site):
    page, said, requested = tab
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#giveAssets tr", state="attached")
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    page.locator("#navBtn-analysis").click()
    body = page.locator("#myProfileBody")
    assert RISK in body.text_content()
    assert body.locator("b").count() == 5
    lines = _texts(page, "#myProfileBody .signal-line")
    assert lines[0].startswith("Avg age on contract: 25.5")
    assert "2 trade(s), pieces out 5, in 4 this season" in lines[3]
    assert _texts(page, "#myProfileBody .chip") == ["Contending", "Balanced", "Future-Focused"]
    assert "selected" in body.locator(".chip").nth(1).get_attribute("class")
    body.locator(".chip", has_text="Contending").click()
    assert "selected" in body.locator(".chip").nth(0).get_attribute("class")
    assert _texts(page, "#giveAssets tr td:last-child") == ["50.0"]
    assert "selected" in page.locator("#overviewStanceChips .chip").nth(0).get_attribute("class")
    page.locator("#cpProfileBody .chip", has_text="Future-Focused").click()
    assert _texts(page, "#giveAssets tr td:last-child") == ["50.0"]
    _clean(page, said, requested, site)


def test_both_baskets_and_the_trade_result_work_with_special_characters_in_a_player_name(tab, site):
    page, said, requested = tab
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#giveAssets tr", state="attached")
    page.wait_for_selector("#receiveAssets tr", state="attached")
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    page.locator("#navBtn-analysis").click()
    assert page.locator("#tab-analysis").is_visible() and page.locator("#tab-overview").is_hidden()
    assert _texts(page, "#giveAssets tr td") == [PLAYER, "QB", "25.0", "$10", "40.0"]
    assert _texts(page, "#receiveAssets tr td") == ["2027 R1 (future)", "Pick", "-", "-", "25.0"]
    assert _texts(page, "#giveAssetsTable thead th") == ["Name", "Pos", "Age", "Salary", "Value ▼"]

    page.locator("#giveAssets tr").first.click()
    assert _texts(page, "#giveBasket .basket-item span:first-child") == [f"{PLAYER} (age 25.0) — $10 (40.0)"]
    assert "picked" in page.locator("#giveAssets tr").first.get_attribute("class")
    assert _texts(page, "#diagnostic") == ["This trade favors El Otro Equipo by 100.0%."]
    page.locator("#receiveAssets tr").first.click()
    assert _texts(page, "#receiveBasket .basket-item span:first-child") == ["2027 R1 — - (25.0)"]
    assert _texts(page, "#giveTotal") == ["40.0"] and _texts(page, "#receiveTotal") == ["25.0"]
    assert _texts(page, "#diagnostic") == ["This trade favors El Otro Equipo by 37.5%."]
    assert page.locator("#diagnostic b").count() == 1
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $110 (+$10)"
    assert _texts(page, "#capCard-cp .cap-line")[1] == "Cap Room After Trade: $80 (-$10)"

    page.locator("#giveAssetsTable thead th", has_text="Name").click()
    assert _texts(page, "#giveAssetsTable thead th")[0] == "Name ▲"
    page.locator("#giveAssets tr").first.click()
    assert _texts(page, "#giveBasket") == ["empty"]
    assert "picked" not in (page.locator("#giveAssets tr").first.get_attribute("class") or "")
    assert _texts(page, "#diagnostic") == ["This trade favors my team by 100.0%."]
    page.locator("#giveAssets tr").first.click()
    page.locator("#giveBasket .x").click()
    assert _texts(page, "#giveBasket") == ["empty"]
    page.locator("#receiveBasket .x").click()
    assert _texts(page, "#receiveBasket") == ["empty"]
    assert _texts(page, "#diagnostic") == ["Add assets to both sides to see the trade diagnostic."]
    _clean(page, said, requested, site)


def _no_id(name, salary, value):
    return {**_player(None, name), "contract_value": salary, "cap_hit": salary, "next_season_salary": salary,
            "values": {"contending": value, "balanced": value, "future": value}}


def test_players_with_no_id_can_be_added_to_a_trade_and_removed(tab, site, monkeypatch):
    page, said, requested = tab
    monkeypatch.setitem(DATA, f"assets/{KEY_ONE}.json", {
        "players": [_no_id("No Id One", 10.0, 40.0), _no_id("No Id Two", 20.0, 30.0)], "picks": []})
    monkeypatch.setitem(DATA, f"assets/{KEY_TWO}.json", {"players": [_no_id("No Id Three", 5.0, 15.0)], "picks": []})
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.locator("#navBtn-analysis").click()
    page.wait_for_selector("#giveAssets tr >> nth=1")
    page.wait_for_selector("#receiveAssets tr")
    give_rows, give_picked = page.locator("#giveAssets tr"), page.locator("#giveAssets tr.picked")
    assert _texts(page, "#giveAssets tr td:first-child") == ["No Id One", "No Id Two"]

    give_rows.nth(0).click()
    assert _texts(page, "#giveBasket .basket-item span:first-child") == ["No Id One (age 25.0) — $10 (40.0)"]
    assert _texts(page, "#giveAssets tr.picked td:first-child") == ["No Id One"]
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $110 (+$10)"

    give_rows.nth(1).click()
    assert _texts(page, "#giveBasket .basket-item span:first-child") == [
        "No Id One (age 25.0) — $10 (40.0)", "No Id Two (age 25.0) — $20 (30.0)"]
    assert give_picked.count() == 2
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $130 (+$30)"

    page.locator("#receiveAssets tr").first.click()
    assert _texts(page, "#receiveBasket .basket-item span:first-child") == ["No Id Three (age 25.0) — $5 (15.0)"]
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $125 (+$25)"
    assert _texts(page, "#capCard-cp .cap-line")[1] == "Cap Room After Trade: $65 (-$25)"

    give_rows.nth(0).click()
    assert _texts(page, "#giveBasket .basket-item span:first-child") == ["No Id Two (age 25.0) — $20 (30.0)"]
    assert _texts(page, "#giveAssets tr.picked td:first-child") == ["No Id Two"]
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $115 (+$15)"

    page.locator("#giveBasket .x").click()
    assert _texts(page, "#giveBasket") == ["empty"]
    assert give_picked.count() == 0
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $95 (-$5)"

    page.locator("#receiveBasket .x").click()
    assert _texts(page, "#receiveBasket") == ["empty"]
    assert page.locator("#receiveAssets tr.picked").count() == 0
    assert _texts(page, "#diagnostic") == ["Add assets to both sides to see the trade diagnostic."]
    _clean(page, said, requested, site)


PICK_YEAR_LINE = "No price for 2029 picks yet. They are priced like 2028 picks."


def test_a_line_names_a_pick_year_with_no_price_of_its_own_and_is_not_there_without_one(tab, site, monkeypatch):
    page, said, requested = tab
    assert _texts(page, "#pickYearNote") == [""]
    monkeypatch.setitem(DATA, f"assets/{KEY_TWO}.json", {"players": [], "picks": [_pick(2027, 2027), _pick(2029, 2028)]})
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.locator("#navBtn-analysis").click()
    page.wait_for_selector("#receiveAssets tr >> nth=1")
    assert sorted(_texts(page, "#receiveAssets tr td:first-child")) == ["2027 R1 (future)", "2029 R1 (future)"]
    assert _texts(page, "#pickYearNote") == [PICK_YEAR_LINE]

    page.select_option("#cpTeam", value="")
    assert page.locator("#receiveAssets tr").count() == 0
    assert _texts(page, "#pickYearNote") == [""]

    monkeypatch.setitem(DATA, f"assets/{KEY_TWO}.json", {"players": [], "picks": [_pick(2027, 2027)]})
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.locator("#navBtn-analysis").click()
    page.wait_for_selector("#receiveAssets tr")
    assert _texts(page, "#receiveAssets tr td:first-child") == ["2027 R1 (future)"]
    assert _texts(page, "#pickYearNote") == [""]
    _clean(page, said, requested, site)


def test_the_old_teams_rows_go_at_once_and_a_late_list_does_not_come_back(tab, site, monkeypatch):
    page, said, requested = tab
    key_four = "A03"
    monkeypatch.setitem(DATA, "teams.json", [*DATA["teams.json"], _team(key_four, "Fourth", "East", DIVISION_TWO, 70.0, 170.0)])
    monkeypatch.setitem(DATA, f"assets/{key_four}.json", {"players": [_player("P4", "Fourth Man")], "picks": []})
    monkeypatch.setitem(DATA, "profiles.json", {**DATA["profiles.json"], key_four: {"my": _profile("my"), "counterparty": _profile("counterparty")}})
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    page.locator("#navBtn-analysis").click()
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#giveAssets tr")
    page.wait_for_selector("#receiveAssets tr")

    held = []
    page.route(f"**/data/assets/{key_four}.json", lambda route: held.append(route))
    page.select_option("#cpTeam", value=key_four)
    assert page.locator("#receiveAssets tr").count() == 0
    assert _texts(page, "#giveAssets tr td:first-child") == [PLAYER]
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#receiveAssets tr")
    assert _texts(page, "#receiveAssets tr td:first-child") == ["2027 R1 (future)"]

    page.select_option("#myTeam", value=key_four)
    assert page.locator("#giveAssets tr").count() == 0
    assert page.locator("#cpTeam").input_value() == KEY_TWO
    page.select_option("#myTeam", value=KEY_ONE)
    page.wait_for_selector("#giveAssets tr")
    assert _texts(page, "#giveAssets tr td:first-child") == [PLAYER]

    for route in held:
        route.continue_()
    page.evaluate(f"fetchJson('assets/{key_four}.json').then(() => new Promise(r => setTimeout(r, 50)))")
    assert _texts(page, "#giveAssets tr td:first-child") == [PLAYER]
    assert _texts(page, "#receiveAssets tr td:first-child") == ["2027 R1 (future)"]
    assert _texts(page, "#giveLabel") == [f"{TEAM_ONE} gives"]
    assert [m for m in said if m[0] in ("error", "pageerror")] == []


@pytest.mark.parametrize("new_my_team, cap_room", [(KEY_THREE, "$80"), (KEY_TWO, "$90")])
def test_a_dropped_other_team_takes_its_player_out_of_the_receive_basket(tab, site, monkeypatch, new_my_team, cap_room):
    page, said, requested = tab
    monkeypatch.setitem(DATA, f"assets/{KEY_TWO}.json", {"players": [_player("P2", "Other Man")], "picks": []})
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    page.locator("#navBtn-analysis").click()
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#receiveAssets tr")
    page.locator("#receiveAssets tr").first.click()
    assert _texts(page, "#receiveBasket .basket-item span:first-child") == ["Other Man (age 25.0) — $10 (40.0)"]
    assert _texts(page, "#capCard-my .cap-line")[1] == "Cap Room After Trade: $90 (-$10)"
    page.wait_for_selector("#giveAssets tr")
    page.locator("#giveAssets tr").first.click()
    assert _texts(page, "#giveBasket .basket-item span:first-child") == [f"{PLAYER} (age 25.0) — $10 (40.0)"]
    assert _texts(page, "#receiveLabel") == [f"{TEAM_ONE} receives (from {TEAM_TWO})"]

    page.select_option("#myTeam", value=new_my_team)
    assert page.locator("#cpTeam").input_value() == ""
    assert _texts(page, "#giveLabel") == ["My team gives"]
    assert _texts(page, "#receiveLabel") == ["My team receives (from counterparty)"]
    assert _texts(page, "#giveBasketLabel") == ["Give basket"]
    assert _texts(page, "#receiveBasketLabel") == ["Receive basket"]
    assert _texts(page, "#giveBasket") == ["empty"]
    assert _texts(page, "#receiveBasket") == ["empty"]
    assert _texts(page, "#giveTotal") == ["0"] and _texts(page, "#receiveTotal") == ["0"]
    assert page.locator("#receiveAssets tr").count() == 0
    assert _texts(page, "#capCard-my .cap-line")[:2] == [f"Cap Room: {cap_room}", f"Cap Room After Trade: {cap_room}"]
    assert [m for m in said if m[0] in ("error", "pageerror")] == []


@pytest.mark.parametrize("emptied", ["cpTeam", "myTeam"])
def test_a_team_set_back_to_the_empty_choice_resets_the_four_labels(tab, site, emptied):
    page, said, requested = tab
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    page.locator("#navBtn-analysis").click()
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#giveAssets tr")
    assert _texts(page, "#giveLabel") == [f"{TEAM_ONE} gives"]
    assert _texts(page, "#receiveLabel") == [f"{TEAM_ONE} receives (from {TEAM_TWO})"]
    assert _texts(page, "#giveBasketLabel") == [f"{TEAM_ONE} trades away:"]
    assert _texts(page, "#receiveBasketLabel") == [f"{TEAM_TWO} trades away:"]

    page.select_option(f"#{emptied}", value="")
    assert _texts(page, "#giveLabel") == ["My team gives"]
    assert _texts(page, "#receiveLabel") == ["My team receives (from counterparty)"]
    assert _texts(page, "#giveBasketLabel") == ["Give basket"]
    assert _texts(page, "#receiveBasketLabel") == ["Receive basket"]
    assert [m for m in said if m[0] in ("error", "pageerror")] == []


DEAD_MONEY_LINE ="Dead Money as of 22 Nov 2026"


def test_the_day_of_the_dead_money_shows_beside_every_cap_room(tab, site):
    page, said, requested = tab
    assert _texts(page, "#deadMoneyAsOf") == [DEAD_MONEY_LINE]
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    page.wait_for_selector("#cpProfileBody .chip", state="attached")
    page.locator("#navBtn-analysis").click()
    for side in ("my", "cp"):
        assert _texts(page, f"#capCard-{side} .cap-line")[-1] == DEAD_MONEY_LINE
        assert _texts(page, f"#{side}ProfileBody .signal-line.muted") == [DEAD_MONEY_LINE]
    _clean(page, said, requested, site)


_MISSING = object()


@pytest.mark.parametrize("value", [None, "", "yesterday", "2026-13-01", "2026-11-00", "2026-11-22T00:00:00", _MISSING])
def test_a_blank_or_unreadable_day_shows_as_unknown_never_a_guess(browser, site, monkeypatch, value):
    meta = {"generated_at": "2026-12-24T00:00:00+00:00"}
    if value is not _MISSING:
        meta["dead_money_as_of"] = value
    monkeypatch.setitem(DATA, "meta.json", meta)
    context = browser.new_context()
    page = context.new_page()
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    page.locator("#navBtn-analysis").click()
    assert _texts(page, "#deadMoneyAsOf") == ["Dead Money as of unknown"]
    assert _texts(page, "#capCard-my .cap-line")[-1] == "Dead Money as of unknown"
    assert _texts(page, "#myProfileBody .signal-line.muted") == ["Dead Money as of unknown"]
    context.close()


def test_a_failed_load_says_so_in_text(browser, site):
    context = browser.new_context()
    page = context.new_page()
    page.route("**/data/meta.json", lambda route: route.fulfill(status=500, body="no"))
    page.goto(site)
    page.wait_for_function("document.getElementById('dataStatus').textContent !== ''")
    assert page.locator("#dataStatus").text_content() == "● could not load data files"
    context.close()


def _grid_of(page):
    rows = (r.locator("td").all_text_contents() for r in page.locator("#overviewTable tbody tr").all())
    return {cells[0]: cells[2:] for cells in rows}


def _small(page, side):
    return [r.locator("td").all_text_contents() for r in page.locator(f"#posTable-{side} tbody tr").all()]


def _set_chip(page, label):
    page.locator("#overviewPlayersChips .chip", has_text=label).click()


def _first_column(page):
    return _texts(page, "#overviewTable tbody tr td:first-child")


def _pick_two_teams(page):
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    page.wait_for_selector("#cpProfileBody .chip", state="attached")
    page.wait_for_selector("#giveAssets tr", state="attached")
    page.wait_for_selector("#receiveAssets tr", state="attached")


def test_the_page_opens_on_contract_players_only_between_the_division_and_the_stance_chips(tab, site):
    page, said, requested = tab
    assert _texts(page, "#tab-overview label") == ["Players counted", "Valuing on"]
    assert _texts(page, "#overviewPlayersChips .chip") == ["Contract players only", "All players"]
    assert _texts(page, "#overviewPlayersChips .chip.selected") == ["Contract players only"]
    assert _texts(page, "#overviewPlayersNote") == [CONTRACT_LINE]
    assert _grid_of(page) == CONTRACT["balanced"]
    def top(selector):
        return page.locator(selector).first.bounding_box()["y"]

    assert top("#overviewFilterChips .chip") < top("#overviewPlayersChips .chip") < top("#overviewStanceChips .chip")
    _clean(page, said, requested, site)


def test_a_click_on_all_players_shows_the_other_files_ranks_and_a_click_back_the_first(tab, site):
    page, said, requested = tab
    _set_chip(page, "All players")
    assert _grid_of(page) == ALL["balanced"]
    assert _texts(page, "#overviewPlayersChips .chip.selected") == ["All players"]
    assert _texts(page, "#overviewPlayersNote") == [ALL_LINE]
    _set_chip(page, "Contract players only")
    assert _grid_of(page) == CONTRACT["balanced"]
    assert _texts(page, "#overviewPlayersChips .chip.selected") == ["Contract players only"]
    assert _texts(page, "#overviewPlayersNote") == [CONTRACT_LINE]
    _clean(page, said, requested, site)


def test_the_stance_the_division_and_the_sort_stay_when_the_set_changes_and_the_set_stays_when_the_stance_changes(tab, site):
    page, said, requested = tab
    page.locator("#overviewStanceChips .chip", has_text="Contending").click()
    page.locator("#overviewFilterChips .chip").nth(1).click()
    qb = page.locator("#overviewTable thead th", has_text="QB")
    qb.click()
    qb.click()
    both = (TEAM_ONE, TEAM_TWO)
    assert _first_column(page) == [TEAM_ONE, TEAM_TWO]
    assert _grid_of(page) == {n: CONTRACT["contending"][n] for n in both}

    _set_chip(page, "All players")
    assert _grid_of(page) == {n: ALL["contending"][n] for n in both}
    assert _first_column(page) == [TEAM_TWO, TEAM_ONE]
    assert _texts(page, "#overviewStanceChips .chip.selected") == ["Contending"]
    assert _texts(page, "#overviewFilterChips .chip.selected") == [DIVISION_ONE]
    assert _texts(page, "#overviewTable thead th")[2] == "QB ▼"

    page.locator("#overviewStanceChips .chip", has_text="Balanced").click()
    assert _texts(page, "#overviewPlayersChips .chip.selected") == ["All players"]
    assert _texts(page, "#overviewFilterChips .chip.selected") == [DIVISION_ONE]
    assert _grid_of(page) == {n: ALL["balanced"][n] for n in both}
    assert _first_column(page) == [TEAM_ONE, TEAM_TWO]
    assert _texts(page, "#overviewTable thead th")[2] == "QB ▼"

    _set_chip(page, "Contract players only")
    assert _grid_of(page) == {n: CONTRACT["balanced"][n] for n in both}
    assert _first_column(page) == [TEAM_TWO, TEAM_ONE]
    assert _texts(page, "#overviewStanceChips .chip.selected") == ["Balanced"]
    _clean(page, said, requested, site)


def test_the_two_small_tables_follow_the_set_and_a_line_under_them_names_it(tab, site):
    page, said, requested = tab
    _pick_two_teams(page)
    page.locator("#navBtn-analysis").click()
    assert _small(page, "my") == [["QB", "1 / 3", "4", "surplus"], [POSITION, "3 / 3", "4", LABEL]]
    assert _small(page, "cp") == [["QB", "2 / 3", "4", "neutral"], [POSITION, "1 / 3", "4", "surplus"]]
    assert _texts(page, "#posSetNote") == [TWO_CONTRACT]

    page.locator("#navBtn-overview").click()
    _set_chip(page, "All players")
    page.locator("#navBtn-analysis").click()
    assert _small(page, "my") == [["QB", "3 / 3", "4", "need"], [POSITION, "1 / 3", "4", "surplus"]]
    assert _small(page, "cp") == [["QB", "1 / 3", "4", "surplus"], [POSITION, "3 / 3", "4", LABEL]]
    assert _texts(page, "#posSetNote") == [TWO_ALL]
    assert _texts(page, "#giveAssets tr td:last-child") == ["40.0"]
    assert _texts(page, "#capCard-my .cap-line")[0] == "Cap Room: $100"

    page.locator("#myProfileBody .chip", has_text="Contending").click()
    assert _small(page, "my") == [["QB", "1 / 3", "4", "surplus"], [POSITION, "1 / 3", "4", "surplus"]]
    assert _small(page, "cp") == [["QB", "3 / 3", "4", "need"], [POSITION, "3 / 3", "4", LABEL]]
    assert _texts(page, "#posSetNote") == [TWO_ALL]
    page.locator("#navBtn-overview").click()
    assert _texts(page, "#overviewPlayersChips .chip.selected") == ["All players"]
    assert _texts(page, "#overviewStanceChips .chip.selected") == ["Contending"]

    page.locator("#navBtn-analysis").click()
    page.locator("#myProfileBody .chip", has_text="Balanced").click()
    page.locator("#navBtn-overview").click()
    _set_chip(page, "Contract players only")
    page.locator("#navBtn-analysis").click()
    assert _small(page, "my") == [["QB", "1 / 3", "4", "surplus"], [POSITION, "3 / 3", "4", LABEL]]
    assert _texts(page, "#posSetNote") == [TWO_CONTRACT]
    assert _texts(page, "#giveAssets tr td:last-child") == ["40.0"]
    assert _texts(page, "#capCard-my .cap-line")[0] == "Cap Room: $100"
    _clean(page, said, requested, site)


def test_the_two_small_tables_empty_with_no_my_team_and_follow_the_set_when_one_is_chosen_again(tab, site):
    page, said, requested = tab
    _pick_two_teams(page)
    page.locator("#navBtn-analysis").click()
    assert _small(page, "my") and _small(page, "cp")

    page.select_option("#myTeam", value="")
    page.locator("#navBtn-overview").click()
    _set_chip(page, "All players")
    page.locator("#navBtn-analysis").click()
    assert _texts(page, "#posLabel-my") == [""] and _texts(page, "#posLabel-cp") == [""]
    assert _small(page, "my") == [] and _small(page, "cp") == []
    assert _texts(page, "#posSetNote") == [""]

    page.select_option("#myTeam", value=KEY_ONE)
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    assert _small(page, "my") == [["QB", "3 / 3", "4", "need"], [POSITION, "1 / 3", "4", "surplus"]]
    assert _texts(page, "#posSetNote") == [TWO_ALL]
    _clean(page, said, requested, site)


def _order(page, side):
    return [cells[0] for cells in _small(page, side)]


def _sort_small(page, side, heading):
    page.locator(f"#posTable-{side} thead th", has_text=heading).click()


def test_a_dash_sorts_as_the_worst_value_in_the_two_small_tables(tab, site, monkeypatch):
    page, said, requested = tab
    monkeypatch.setitem(DATA, CONTRACT_FILE, _league(CONTRACT_QB, CONTRACT_POS, no_values=(POSITION,), plain=("QB",)))
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    _pick_two_teams(page)
    page.locator("#navBtn-analysis").click()
    assert _order(page, "my") == ["QB", POSITION] and _order(page, "cp") == ["QB", POSITION]
    for side in ("my", "cp"):
        for heading in ("Rank", "Signal"):
            _sort_small(page, side, heading)
            assert _order(page, side) == ["QB", POSITION]
            _sort_small(page, side, heading)
            assert _order(page, side) == [POSITION, "QB"]
    _clean(page, said, requested, site)


def test_two_dashes_in_a_small_table_keep_the_order_of_the_positions(tab, site, monkeypatch):
    page, said, requested = tab
    monkeypatch.setitem(DATA, CONTRACT_FILE, _league(CONTRACT_QB, CONTRACT_POS, no_values=("QB", POSITION)))
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    _pick_two_teams(page)
    page.locator("#navBtn-analysis").click()
    for heading in ("Rank", "Signal"):
        _sort_small(page, "my", heading)
        assert _order(page, "my") == ["QB", POSITION]
        _sort_small(page, "my", heading)
        assert _order(page, "my") == ["QB", POSITION]
    _clean(page, said, requested, site)


def test_a_position_with_no_player_values_shows_dashes_and_a_line_names_it(tab, site, monkeypatch):
    page, said, requested = tab
    monkeypatch.setitem(DATA, CONTRACT_FILE, _league(CONTRACT_QB, CONTRACT_POS, no_values=(POSITION,), plain=("QB",)))
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    assert _grid_of(page) == {n: [g[0], "-"] for n, g in CONTRACT["balanced"].items()}
    assert page.locator("#overviewTable tbody td:nth-child(3) .tag").count() == 3
    assert page.locator("#overviewTable tbody td:nth-child(4) .tag").count() == 0
    assert _texts(page, "#overviewValuesNote") == [f"No player values for {POSITION}: no rank is shown there."]
    page.locator("#overviewTable thead th").last.click()
    assert page.locator("#overviewTable tbody tr").count() == 3
    _pick_two_teams(page)
    page.locator("#navBtn-analysis").click()
    assert _small(page, "my") == [["QB", "1 / 3", "4", "surplus"], [POSITION, "-", "4", "-"]]
    assert _small(page, "cp") == [["QB", "2 / 3", "4", "neutral"], [POSITION, "-", "4", "-"]]
    assert page.locator("#posTable-my tbody tr:nth-child(2) .tag").count() == 0

    page.locator("#navBtn-overview").click()
    _set_chip(page, "All players")
    assert _grid_of(page) == {n: ALL["balanced"][n] for n in (TEAM_ONE, TEAM_TWO)}
    assert _texts(page, "#overviewValuesNote") == [""]
    page.locator("#navBtn-analysis").click()
    assert _small(page, "my")[1] == [POSITION, "1 / 3", "4", "surplus"]
    _clean(page, said, requested, site)


def test_player_values_missing_at_every_position_say_so_and_show_no_rank(tab, site, monkeypatch):
    page, said, requested = tab
    monkeypatch.setitem(DATA, CONTRACT_FILE, _league(CONTRACT_QB, CONTRACT_POS, no_values=("QB", POSITION)))
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    assert _grid_of(page) == {n: ["-", "-"] for n in NAMES}
    assert page.locator("#overviewTable .tag").count() == 0
    assert _texts(page, "#overviewValuesNote") == ["The player values could not be read, so no rank is shown."]
    _pick_two_teams(page)
    assert _small(page, "my") == [["QB", "-", "4", "-"], [POSITION, "-", "4", "-"]]
    assert page.locator("#posTable-my .tag, #posTable-cp .tag").count() == 0
    _clean(page, said, requested, site)


@pytest.mark.parametrize("name", [CONTRACT_FILE, ALL_FILE])
def test_one_of_the_two_files_missing_says_the_load_failed_and_shows_no_rank(browser, site, monkeypatch, name):
    monkeypatch.delitem(DATA, name)
    context = browser.new_context()
    page = context.new_page()
    page.goto(site)
    sync_api.expect(page.locator("#dataStatus")).to_have_text("● could not load data files")
    page.select_option("#myTeam", value=KEY_ONE)
    page.select_option("#cpTeam", value=KEY_TWO)
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    page.evaluate("setOverviewPlayers('all')")
    assert page.locator("#overviewTable .tag, #posTable-my .tag, #posTable-cp .tag").count() == 0
    assert page.locator("#posTable-my tbody tr").count() == 0
    assert page.locator("#posTable-cp tbody tr").count() == 0
    assert page.locator("#dataStatus").text_content() == "● could not load data files"
    context.close()


def test_the_page_asks_for_each_of_the_two_files_once(browser, site):
    context = browser.new_context()
    page = context.new_page()
    paths = []
    page.on("request", lambda r: paths.append(urlparse(r.url).path))
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    _set_chip(page, "All players")
    page.locator("#overviewStanceChips .chip", has_text="Future").click()
    _set_chip(page, "Contract players only")
    page.select_option("#myTeam", value=KEY_ONE)
    page.wait_for_selector("#myProfileBody .chip", state="attached")
    _set_chip(page, "All players")
    assert paths.count(f"/data/{CONTRACT_FILE}") == 1
    assert paths.count(f"/data/{ALL_FILE}") == 1
    context.close()


def test_at_390_pixels_the_chips_stay_inside_the_screen(browser, site):
    context = browser.new_context(viewport={"width": 390, "height": 800})
    page = context.new_page()
    page.goto(site)
    page.wait_for_selector("#overviewTable tbody tr")
    for chip in page.locator("#overviewPlayersChips .chip").all():
        box = chip.bounding_box()
        assert box["x"] >= 0 and box["x"] + box["width"] <= 390, box
    assert page.evaluate("(() => { const e = document.getElementById('overviewPlayersChips'); return e.scrollWidth <= e.clientWidth; })()")
    note = page.locator("#overviewPlayersNote").bounding_box()
    assert note["x"] >= 0 and note["x"] + note["width"] <= 390, note
    context.close()


@pytest.mark.parametrize("query", ["?players=nobody", "?players=toString", "?players=", ""])
def test_an_unknown_set_throws_as_an_unknown_path_does(tab, query):
    page, _, _ = tab
    path = f"/positional-strength/league{query}"
    assert page.evaluate("p => api(p).then(() => 'answered', e => e.message)", path) == f"no static payload for {path}"
