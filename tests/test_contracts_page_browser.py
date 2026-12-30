"""The browser run of GM Desk's Contracts page, contracts.html (#868, PRs 1b-1, 1b-2 and 1c; ADR-0025 decision 9).

The page is served from the frontend folder over http and run in Chromium with the real,
pinned supabase-js build from its CDN. Every request to the one backend goes to the fake of
app_page_contracts, and the contracts file is answered with made-up rows. A made-up session is
put in the tab's sessionStorage, as test_review_page_browser does. Reading, filtering and
looking write nothing, so those tests hold that the fake saw no write; the tests of 1c click Keep,
Let go and the share switch, and read what the fake was sent. Marked `browser`: it skips where
Chromium is not installed; CI runs it in the app-browser job, where REQUIRE_BROWSER=1 makes that
skip a failure.
"""
import json
import os
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import pytest

from app_page_contracts import (BACK_TO_MINOR, CONTRACTS, DEAD_MONEY_LINE, DEAD_MONEY_UNKNOWN, MINOR_TO_FIRST, UIDS,
                                FakeBackend, choice_row, player, published, session, windows, with_players,
                                with_rollover)
from app_page_overview import OVERVIEW, variant

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")
expect = sync_api.expect

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
STORAGE_KEY = "mouserat-app-auth"
SETTLED = "#content:not([hidden]), #no-team:not([hidden]), #read-error:not([hidden])"
SIGNED_OUT = "#signed-out:not([hidden])"
THIS, NEXT = "2026-2027", "2027-2028"
MISSING = object()

_BREAK_GET_SESSION = """
(() => {
  let real;
  Object.defineProperty(window, "supabase", {
    configurable: true,
    get() { return real; },
    set(lib) {
      real = { ...lib, createClient: (...args) => {
        const made = lib.createClient(...args);
        made.auth.getSession = MODE;
        return made;
      } };
    },
  });
})();
"""
RETURNS_AN_ERROR = "async () => ({ data: { session: null }, error: { message: 'made-up failure' } })"
REJECTS = "async () => { throw new Error('made-up failure'); }"


class _Quiet(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".html": "text/html"}

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Quiet, directory=str(FRONTEND)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"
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


@pytest.fixture()
def tab(browser, site, request):
    """A fresh browser context, a way to open the page as a person, and every request made."""
    context = browser.new_context()
    trace_dir = os.environ.get("BROWSER_TRACE_DIR")
    if trace_dir:
        context.tracing.start(screenshots=True, snapshots=True)
    requested = []
    context.on("request", lambda r: requested.append(r.url))

    def open_page(person, window_rows=None, choices=(), sharing=(), fail=(), file_status=200, get_session=None,
                  file=None, refuse=False, unseen=(), refuse_tables=(), hold=(), unseen_sharing=(), fragment="",
                  overview=None, overview_status=200, hold_overview=None):
        backend = FakeBackend(person, windows() if window_rows is None else window_rows, choices, sharing, fail,
                              refuse, unseen, refuse_tables, hold, unseen_sharing)
        context.route(f"{BACKEND}/**", backend.handle)
        body = CONTRACTS if file is None else file
        context.route("**/data/contracts.json", lambda route: route.fulfill(status=file_status, json=body))
        overview_body = OVERVIEW if overview is None else overview

        def answer_overview(route):
            if hold_overview is not None:
                hold_overview.append(route)
            else:
                route.fulfill(status=overview_status, json=overview_body)

        context.route("**/data/overview.json", answer_overview)
        page = context.new_page()
        if get_session:
            page.add_init_script(script=_BREAK_GET_SESSION.replace("MODE", get_session))
        stored = json.dumps(json.dumps(session(person)))
        page.add_init_script(script=(
            "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
            " sessionStorage.setItem('seeded', '1');"
            f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
        page.goto(site + "contracts.html" + fragment)
        page.locator(SETTLED).first.wait_for()
        return page, backend

    yield context, open_page, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def cards(page, team):
    return page.locator(f'section.team-cards[data-team="{team}"]')


def card(page, scorer_id, team="T1"):
    return cards(page, team).locator(f'tr.player-row[data-scorer="{scorer_id}"]')


def order(page, team):
    return [tr.get_attribute("data-scorer") for tr in cards(page, team).locator("tr.player-row").all()]


def figure(page, team, key):
    return page.locator(f'.block[data-team="{team}"] [data-figure="{key}"] dd').text_content()


def cell(page, team, row, season):
    return page.locator(f'.team-overview[data-team="{team}"] tr[data-row="{row}"] td[data-season="{season}"]').text_content()


def filters(page):
    return [b.text_content() for b in page.locator("#filter-buttons button").all()]


def counts(page):
    return {b.get_attribute("data-filter"): int(b.locator(".count").text_content())
            for b in page.locator("#filter-buttons button").all()}


def apply_filter(page, key):
    page.locator(f'#filter-buttons button[data-filter="{key}"]').click()
    assert page.locator(f'#filter-buttons button[data-filter="{key}"]').get_attribute("aria-pressed") == "true"


def pick_league(page):
    page.select_option("#picker", "league")
    page.locator('#overview h2[data-view="league"]').wait_for()


def league(page):
    return [(tr.get_attribute("data-team"), tr.get_attribute("data-scorer"))
            for tr in page.locator("section.league-wrap tr.player-row").all()]


def league_cell(page, scorer_id, name):
    return page.locator(f'section.league-wrap tr.player-row[data-scorer="{scorer_id}"] td[data-cell="{name}"]').text_content()


def search(page, text):
    page.fill("#search", text)


def window_text(page):
    return page.locator("#window-line .window-main").text_content().replace("\u202f", " ")


def pick(page, team):
    page.select_option("#picker", team)
    page.locator(f'.team-overview[data-team="{team}"]').wait_for()


def test_the_address_names_the_team_the_page_opens_on_when_the_file_holds_it_and_my_teams_otherwise(tab, site):
    _, open_page, _ = tab
    page, _ = open_page("owner", fragment="#T3")
    assert page.input_value("#picker") == "T3"
    pick_ready = page.locator('.team-overview[data-team="T3"]')
    pick_ready.wait_for()
    assert page.locator("#overview .block").count() == 0
    unknown, _ = open_page("owner", fragment="#NOT-A-TEAM")
    assert unknown.input_value("#picker") == "mine"
    assert unknown.locator("#overview .block").count() >= 1
    broken, _ = open_page("owner", fragment="#%E0%A4%A")
    assert broken.input_value("#picker") == "mine"
    plain, _ = open_page("owner")
    assert plain.input_value("#picker") == "mine"


def test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_due_cards(tab, site):
    context, open_page, requested = tab
    page, backend = open_page("owner")
    assert page.locator("h1").text_content() == "Contracts"
    assert page.locator(".desk-tab-name").all_text_contents() == ["Overview", "Contracts", "Trade-Bud"]
    assert page.locator('.desk-tab[aria-current="page"] .desk-tab-name').all_text_contents() == ["Contracts"]
    assert page.locator("#who").text_content() == "Signed in as an owner" and page.locator("#who").is_visible()
    assert page.locator("#sign-out").text_content() == "Sign out"
    assert UIDS["owner"] not in page.locator("body").inner_text()
    assert page.input_value("#picker") == "mine"
    assert page.locator("#picker option").all_text_contents() == [
        "My teams", "Test Team One", "Test Team Three", "Test Team Two", "Test Team Four", "Whole league"]
    assert page.locator("#picker option").last.get_attribute("value") == "league"
    assert page.locator("#picker optgroup").evaluate_all("els => els.map(e => e.label)") == ["Alpha", "Beta", "Other"]

    assert window_text(page).startswith("Open until Feb 20, 2027") and window_text(page).endswith(" ET.")
    assert page.locator("#window-line .window-note").text_content() == (
        "A choice saves when you click it. It stays private until the deadline, unless you show it to the league.")

    assert page.locator("#overview .block").count() == 1
    assert page.locator('#overview .block h3').text_content() == "Test Team One"
    assert figure(page, "T1", "cap_room") == "$32,500,000"
    assert figure(page, "T1", "charged_salary") == "$60,000,000"
    assert figure(page, "T1", "dead_money") == "$7,500,000"
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "2 of 2 choices left to make."
    assert page.locator('.block[data-team="T1"] button[data-see]').count() == 1

    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]
    assert cards(page, "T1").locator("ul.cards").get_attribute("data-list") == "due"
    assert page.locator("section.team-cards").count() == 1
    assert cards(page, "T1").locator("button.show-rest").text_content() == "Show the rest of the roster (3)"
    assert page.locator("#dead-money details").count() == 0
    assert "Test Team Two" not in page.locator("#cards").inner_text()
    assert page.evaluate("localStorage.length") == 0 and context.cookies() == []
    page_origin = "{0.scheme}://{0.netloc}".format(urlparse(site))
    for url in requested:
        assert url == CDN_BUILD or url.startswith(page_origin + "/") or url.startswith(BACKEND + "/"), url
    assert sorted({path.rsplit("/", 1)[-1] for _, path in backend.calls if path.startswith("/rest/")}) == [
        "choice_windows", "contract_choices", "my_roles", "my_teams", "team_choice_sharing"]
    assert sorted(path.rsplit("/", 1)[-1] for _, path in backend.calls if path.endswith(("/my_teams", "/my_roles"))) == [
        "my_roles", "my_teams"], "each of the two is read once"
    assert backend.writes == [] and {m for m, _ in backend.calls} == {"GET"}


def test_a_free_agent_card_shows_its_parts_the_price_and_the_bar_with_the_price_marked(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    fa = card(page, "s-102")
    assert fa.locator(".name").text_content() == "Robin Example"
    assert fa.locator(".pos").text_content() == "QB" and fa.locator(".nfl").text_content() == "AAA"
    assert fa.locator(".age").text_content() == "Age 27" and fa.locator(".label").text_content() == "FA"
    assert fa.locator(".salary").text_content() == "Salary now: $900,000"
    assert fa.locator(".price-text").text_content() == "2027-28 price if kept: $1,500,000"
    assert fa.locator(".scale-low").text_content() == "Lowest $500,000"
    assert fa.locator(".scale-median").text_content() == "Median $2,000,000"
    assert fa.locator(".scale-high").text_content() == "Highest $8,000,000"
    assert fa.locator(".bar .mark").get_attribute("data-pct") == "13.3"
    assert fa.locator(".bar").get_attribute("aria-label") == "Lowest $500,000, median $2,000,000, highest $8,000,000"
    assert fa.locator(".choice-title").text_content() == "Keep or let go:"
    assert fa.locator(".choice-shown").text_content() == "No choice saved yet"
    assert fa.locator(".choice").text_content() == "Keep or let go: No choice saved yet"
    assert fa.locator(".choice").inner_text() == "Keep or let go: No choice saved yet"
    assert fa.locator(".choice-title").evaluate("e => getComputedStyle(e).marginRight") == "6px"
    assert fa.locator("button:not(.help)").all_text_contents() == ["Keep", "Let go"]

    no_price = card(page, "s-101")
    assert no_price.locator(".price-text").text_content() == "2027-28 price if kept: No price yet"
    assert no_price.locator(".bar .mark").count() == 0 and no_price.locator(".bar .tick").count() == 1
    assert no_price.locator(".scale-low").text_content() == "Lowest $750,000"
    assert backend.writes == []


def test_a_minor_card_says_the_commissioners_make_the_move_and_a_tag_card_shows_its_reason_and_status(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    minor = card(page, "s-103")
    assert minor.locator(".label").text_content() == "Minor"
    assert minor.locator(".price-text").count() == 0
    assert minor.locator(".salary").text_content() == "Salary now: $500,000"
    assert minor.locator(".bar .mark").get_attribute("data-pct") == "0.0"
    move = minor.locator('li.move[data-list="minor-to-1st"]')
    assert move.locator(".list-name").text_content() == "Minor to 1st:"
    assert move.locator(".move-to").text_content() == "1st"
    assert move.locator(".reason").text_content() == "Past 20 games"
    assert move.locator(".move-status").text_content() == "Due now"
    assert move.locator(".commissioners").text_content() == "The commissioners make this move. The owner has nothing to do."

    tag = card(page, "s-104")
    move = tag.locator('li.move[data-list="expiring"]')
    assert move.locator(".list-name").text_content() == "Expiring:"
    assert move.locator(".move-to").text_content() == "Expire"
    assert move.locator(".reason").text_content() == "Final year on a Tag: expires at season's end"
    assert move.locator(".move-status").text_content() == "Due within 7 days"
    assert move.locator(".commissioners").count() == 0
    assert tag.locator(".bar .mark").get_attribute("data-pct") == "46.7"
    assert tag.locator(".choice").count() == 0


def test_the_rest_of_the_roster_is_one_list_in_the_files_order_and_a_second_click_goes_back(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    button = cards(page, "T1").locator("button.show-rest")
    assert button.get_attribute("aria-expanded") == "false"
    button.click()
    assert order(page, "T1") == ["s-102", "s-103", "s-100", "s-104", "s-101", "s-105", "s-106"]
    assert cards(page, "T1").locator("ul.cards").count() == 1
    assert cards(page, "T1").locator("ul.cards").get_attribute("data-list") == "roster"
    button = cards(page, "T1").locator("button.show-rest")
    assert button.text_content() == "Show only what is due" and button.get_attribute("aria-expanded") == "true"
    assert page.evaluate("document.activeElement.className") == "show-rest"

    rest = card(page, "s-100")
    assert rest.locator(".nothing").text_content() == "Nothing is due."
    assert rest.locator(".bar .mark").get_attribute("data-pct") == "63.3"
    assert rest.locator(".choice").count() == 0
    no_age = card(page, "s-105")
    assert no_age.locator(".age").count() == 0 and no_age.locator(".nfl").count() == 0
    assert no_age.locator(".label").text_content() == "2nd"
    unplaced = card(page, "s-106")
    assert unplaced.locator(".pos").count() == 0
    assert unplaced.locator(".no-range").text_content() == "No salary range for this position."
    assert unplaced.locator(".bar").count() == 0

    button.click()
    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]
    assert backend.writes == []


@pytest.mark.parametrize("topic, where", [("cap_room", ".block"), ("dead_money", ".block"),
                                          ("label", "li.card"), ("price", "li.card"), ("bar", "li.card")])
def test_a_question_mark_opens_on_a_click_and_closes_on_a_second(tab, topic, where):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    button = page.locator(f'{where} button.help[data-help="{topic}"]').first
    assert button.get_attribute("aria-expanded") == "false"
    text = page.locator("#" + button.get_attribute("aria-controls"))
    assert text.is_hidden()
    button.click()
    assert button.get_attribute("aria-expanded") == "true"
    assert text.is_visible() and len(text.text_content()) > 20
    button.click()
    assert button.get_attribute("aria-expanded") == "false" and text.is_hidden()
    assert backend.writes == []


def test_the_question_marks_stand_at_the_cap_table_rows_of_a_team_view(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick(page, "T1")
    for row, topic in (("cap_room", "cap_room"), ("dead_money", "dead_money")):
        button = page.locator(f'.team-overview tr[data-row="{row}"] button.help[data-help="{topic}"]')
        assert button.count() == 1
        button.click()
        assert button.get_attribute("aria-expanded") == "true"


def test_one_team_shows_both_seasons_the_read_day_the_next_season_line_and_the_dead_money_by_drop(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    page.locator('.block[data-team="T1"] button[data-see]').click()
    assert page.input_value("#picker") == "T1"
    assert page.locator('.team-overview[data-team="T1"] h2').text_content() == "Test Team One"
    headers = page.locator('.team-overview thead th').all_text_contents()
    assert headers == ["", f"This season {THIS}", f"Next season {NEXT}"]
    assert cell(page, "T1", "original_cap", THIS) == "$100,000,000"
    assert cell(page, "T1", "charged_salary", THIS) == "$60,000,000"
    assert cell(page, "T1", "dead_money", THIS) == "$7,500,000" and cell(page, "T1", "dead_money", NEXT) == "$6,000,000"
    assert cell(page, "T1", "cap_room", THIS) == "$32,500,000" and cell(page, "T1", "cap_room", NEXT) == "$34,000,000"
    assert page.locator('.team-overview[data-team="T1"] tr[data-row="reinvestment_cap"]').count() == 0
    assert cell(page, "T1", "ir_salary", THIS) == "$3,000,000" and cell(page, "T1", "ir_salary", NEXT) == "—"
    assert cell(page, "T1", "minors_salary", THIS) == "$1,250,000" and cell(page, "T1", "minors_salary", NEXT) == "—"
    for row in ("ir_salary", "minors_salary"):
        label = page.locator(f'.team-overview[data-team="T1"] tr[data-row="{row}"] td').first.text_content()
        assert "not counted" in label
    day = page.locator(".team-overview .day").text_content()
    assert "Salaries from the roster read on Nov 22, 2026" in day and "ET" in day
    assert page.locator(".team-overview .next-season").text_content() == (
        "Next season counts the contracts already set for it. The line below takes off the free agents you keep.")
    assert page.locator(".team-overview .dead-money-day").text_content() == DEAD_MONEY_LINE
    assert page.locator("#overview .block").count() == 0
    assert page.locator("section.team-cards h2").text_content() == "Players"
    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]

    details = page.locator('#dead-money details[data-team="T1"]')
    assert details.get_attribute("open") is None
    assert details.locator("summary").text_content() == "Dead money by drop (3)"
    assert details.locator("li.drop").first.is_hidden()
    details.locator("summary").click()
    assert details.locator("li.drop").first.is_visible()
    assert details.locator(".dead-money-day").text_content() == DEAD_MONEY_LINE
    first = details.locator('li.drop[data-scorer="s-100"]')
    assert first.locator(".who").text_content() == "Pat Placeholder WR"
    assert first.locator(".when-dropped").text_content() == "Dropped 2026-10-05. Contract 1st, salary $10,000,000."
    assert first.locator("li.charge").all_text_contents() == [
        f"{THIS}: 50% of salary, $5,000,000", f"{NEXT}: 40% of salary, $4,000,000"]
    one_season = details.locator('li.drop[data-scorer="s-101"]')
    assert one_season.locator("li.charge").all_text_contents() == [f"{THIS}: 50% of salary, $2,500,000"]
    assert one_season.locator(f'li.charge[data-season="{NEXT}"]').count() == 0
    assert one_season.locator(".assumed").count() == 0
    assert details.locator('li.drop[data-scorer="s-102"] .assumed').text_content() == (
        "Contract assumed: it was not read from a roster.")
    assert details.locator('li.drop[data-scorer="s-102"] .who').text_content() == "Unnamed player"
    assert backend.writes == []


TOO_SMALL = (
    "[...document.querySelectorAll('button, summary, .desk-tab')]"
    ".filter(e => e.getClientRects().length > 0)"
    ".map(e => [e.className || e.id || e.textContent.trim().slice(0, 30), Math.round(e.getBoundingClientRect().height)])"
    ".filter(([, h]) => h < 44)")
SIDEWAYS = "document.documentElement.scrollWidth - document.documentElement.clientWidth"


def test_at_390_pixels_the_real_content_does_not_scroll_sideways_and_each_button_is_44_pixels_high(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.locator('.block[data-team="T1"] button[data-see]').count() == 1
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []
    page.locator('.block[data-team="T1"] button[data-see]').click()
    page.locator('#dead-money details[data-team="T1"] summary').click()
    page.locator("#dead-money li.drop").first.wait_for()
    assert page.locator("button.help").count() > 0 and page.locator("button[data-choice]").count() > 0
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []
    pick_league(page)
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []


def test_the_closed_dead_money_section_still_shows_the_browsers_triangle_and_is_44_pixels_high(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    page.locator('.block[data-team="T1"] button[data-see]').click()
    summary = page.locator('#dead-money details[data-team="T1"] summary')
    summary.wait_for()
    assert page.locator('#dead-money details[data-team="T1"]').get_attribute("open") is None
    shown = summary.evaluate(
        "e => { const s = getComputedStyle(e); return [s.display, s.listStyleType, e.getBoundingClientRect().height]; }")
    assert shown[0] == "list-item" and shown[1] not in ("none", ""), shown
    assert shown[2] >= 44, shown


def file_with_day(day):
    if day is MISSING:
        return {key: value for key, value in CONTRACTS.items() if key != "dead_money_as_of"}
    return {**CONTRACTS, "dead_money_as_of": day}


def dead_money_lines(page):
    return page.locator(".dead-money-day")


@pytest.mark.parametrize("day", [MISSING, None, "", "   ", "not a day", "2026-13-01", "2026-00-10", "2026-12-00",
                                 "2026-12-32", "2026-12-3", " 2026-12-03", "2026-12-03T15:30:00+00:00", 20261203, True, {}, []])
def test_a_missing_blank_or_unreadable_day_reads_unknown_never_a_guess(tab, day):
    _, open_page, _ = tab
    page, _ = open_page("two", file=file_with_day(day))
    for key in ("T1", "T2"):
        pick(page, key)
        assert dead_money_lines(page).all_text_contents() == [DEAD_MONEY_UNKNOWN, DEAD_MONEY_UNKNOWN]
        assert "2026" not in "".join(dead_money_lines(page).all_text_contents())
    assert page.locator("#content").is_visible()


@pytest.mark.parametrize("day, text", [("2026-11-22", "Dead Money as of 22 Nov 2026"),
                                       ("2026-12-01", "Dead Money as of 1 Dec 2026"),
                                       ("2027-01-31", "Dead Money as of 31 Jan 2027")])
def test_the_day_is_written_as_the_file_holds_it(tab, day, text):
    _, open_page, _ = tab
    page, _ = open_page("owner", file=file_with_day(day))
    pick(page, "T1")
    assert dead_money_lines(page).all_text_contents() == [text, text]


def test_a_team_with_no_drop_a_team_with_nothing_due_and_a_team_with_no_cap_each_say_so(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick(page, "T2")
    assert cell(page, "T2", "cap_room", THIS) == "-$5,000,000"
    assert cell(page, "T2", "reinvestment_cap", THIS) == "$2,500,000"
    assert cell(page, "T2", "reinvestment_cap", NEXT) == "$0"
    assert cell(page, "T2", "cap_room", NEXT) == "-$1,250,000"
    assert "not recorded" in page.locator(".team-overview .day").text_content()
    assert page.locator("#dead-money summary").text_content() == "Dead money by drop (0)"
    page.locator("#dead-money summary").click()
    assert page.locator("#dead-money .none").text_content() == "No dead money charges."

    pick(page, "T3")
    assert cards(page, "T3").locator(".none-due").text_content() == "Nothing is due for this team."
    assert cards(page, "T3").locator("li.card").count() == 0
    assert cards(page, "T3").locator("button.show-rest").text_content() == "Show the rest of the roster (1)"
    cards(page, "T3").locator("button.show-rest").click()
    assert order(page, "T3") == ["s-300"]
    assert cards(page, "T3").locator(".none-due").count() == 1

    pick(page, "T4")
    assert page.locator(".team-overview .no-cap").text_content() == "The cap figures are not available for this team."
    assert page.locator(".none-due").text_content() == "Nothing is due for this team."
    assert page.locator("button.show-rest").count() == 0
    assert page.locator("#picker").input_value() == "T4"
    page.select_option("#picker", "mine")
    page.locator("#overview .block").wait_for()
    assert page.locator("#dead-money details").count() == 0


def test_another_teams_free_agent_is_private_before_the_deadline_unless_that_team_shares(tab):
    _, open_page, _ = tab
    rows = [choice_row("T2", "s-201", "keep"), choice_row("T1", "s-102", "let_go")]
    page, backend = open_page("owner", choices=rows)
    assert page.locator("#picker").input_value() == "mine"
    pick(page, "T2")
    other = card(page, "s-201", "T2")
    assert other.locator(".choice-shown").text_content() == "Private until the deadline"
    assert other.locator(".choice").text_content() == "Keep or let go: Private until the deadline"
    assert "Keep" not in other.inner_text().replace("Keep or let go", "")
    assert other.locator("button:not(.help)").count() == 0
    assert backend.writes == []

    shared, _ = open_page("owner", choices=rows, sharing=[("T2", True)])
    pick(shared, "T2")
    assert card(shared, "s-201", "T2").locator(".choice-shown").text_content() == "Keep"
    own = open_page("owner", choices=rows)[0]
    assert card(own, "s-102").locator(".choice-shown").text_content() == "Your choice: Let go"
    assert own.locator('.block[data-team="T1"] .choices-left').text_content() == "1 of 2 choices left to make."


@pytest.mark.parametrize("state, main, note", [
    ("open", "Open until Feb 20, 2027, 11:59 PM ET.",
     "A choice saves when you click it. It stays private until the deadline, unless you show it to the league."),
    ("passed", "Locked since Feb 20, 2027.", "Commissioners can still correct a mistake until Feb 28, 2027."),
    ("final", "Final since Feb 28, 2027.", None),
    ("none", "No deadline set yet.", None)])
def test_the_window_line_is_one_of_four_and_comes_from_the_window_row(tab, state, main, note):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows(state))
    assert window_text(page) == main
    assert page.locator("#window-line").get_attribute("data-state") == state
    notes = page.locator("#window-line .window-note")
    assert (notes.text_content() if note else None) == note and notes.count() == (1 if note else 0)
    assert backend.writes == []


def test_after_the_deadline_a_card_shows_kept_let_go_or_that_the_choices_are_being_published(tab):
    _, open_page, _ = tab
    rows = [choice_row("T1", "s-102", "keep"), choice_row("T2", "s-201", "let_go")]
    page, backend = open_page("owner", windows("passed"), choices=rows)
    assert card(page, "s-102").locator(".choice-shown").text_content() == "Kept"
    assert card(page, "s-101").locator(".choice-shown").text_content() == "Choices are being published"
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "1 of 2 choices saved."
    pick(page, "T2")
    assert card(page, "s-201", "T2").locator(".choice-shown").text_content() == "Let go"

    final, _ = open_page("owner", windows("final"), choices=rows)
    assert card(final, "s-102").locator(".choice-shown").text_content() == "Kept"
    pick(final, "T2")
    assert card(final, "s-201", "T2").locator(".choice-shown").text_content() == "Let go"
    assert backend.writes == []


def test_with_no_window_row_the_overview_says_what_is_saved_not_what_is_left(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", windows("none"), choices=[choice_row("T1", "s-101", "keep")])
    assert window_text(page) == "No deadline set yet."
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "1 of 2 choices saved."
    assert card(page, "s-101").locator(".choice-shown").text_content() == "Your choice: Keep"


def test_an_owner_of_two_teams_sees_a_block_and_a_card_list_for_each_in_the_files_order(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    assert [b.get_attribute("data-team") for b in page.locator("#overview .block").all()] == ["T1", "T2"]
    assert [s.get_attribute("data-team") for s in page.locator("section.team-cards").all()] == ["T1", "T2"]
    assert order(page, "T2") == ["s-201"]
    assert page.locator('.block[data-team="T2"] .choices-left').text_content() == "1 of 1 choice left to make."
    assert figure(page, "T2", "cap_room") == "-$5,000,000"
    assert figure(page, "T2", "dead_money") == "$0"
    assert "Test Team Three" not in page.locator("#cards").inner_text()
    page.locator('.block[data-team="T2"] button[data-see]').click()
    assert page.input_value("#picker") == "T2"
    assert page.locator(".team-overview h2").text_content() == "Test Team Two"
    assert backend.writes == []


def test_a_person_with_no_team_is_told_so_and_sees_no_card_no_picker_and_no_control(tab):
    _, open_page, requested = tab
    page, backend = open_page("stranger", choices=[choice_row("T1", "s-102", "keep")], sharing=[("T1", True)])
    assert page.locator("#no-team").is_visible()
    assert "You own no team in GM Desk" in page.locator("#no-team").text_content()
    assert page.locator("#content").is_hidden()
    assert page.locator("main button").count() == 0 and page.locator("main input").count() == 0
    assert page.locator("#picker").is_hidden() and page.locator("#picker option").count() == 0
    assert page.locator("tr.player-row").count() == 0
    assert "Robin Example" not in page.locator("body").inner_text()
    assert backend.writes == []
    assert not any(path.endswith("/contract_choices") for _, path in backend.calls)


@pytest.mark.parametrize("fail, file_status", [(("my_teams",), 200), (("choice_windows",), 200),
                                               (("contract_choices",), 200), (("team_choice_sharing",), 200),
                                               ((), 500)])
def test_a_failed_read_says_the_contracts_could_not_be_read_and_never_looks_empty(tab, fail, file_status):
    _, open_page, _ = tab
    page, backend = open_page("owner", fail=fail, file_status=file_status)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#read-error").text_content().strip() == "The contracts could not be read. Try again later."
    assert page.locator("#content").is_hidden() and page.locator("#no-team").is_hidden() and page.locator("#loading").is_hidden()
    assert page.locator("tr.player-row").count() == 0 and page.locator("main button").count() == 0
    assert "$" not in page.locator("body").inner_text() and "Nothing is due" not in page.locator("body").inner_text()
    assert backend.writes == []


@pytest.mark.parametrize("broken", [{"season_id": None}, {"teams": "none"}, {"teams": [{"team_key": "T9", "team_name": "Other"}]}],
                         ids=["no-season", "teams-not-a-list", "none-of-mine"])
def test_a_file_the_page_cannot_use_shows_as_failed(tab, broken):
    _, open_page, _ = tab
    page, _ = open_page("owner", file={**CONTRACTS, **broken})
    assert page.locator("#read-error").is_visible() and page.locator("#content").is_hidden()
    assert page.locator("tr.player-row").count() == 0


@pytest.mark.parametrize("get_session", [RETURNS_AN_ERROR, REJECTS], ids=["returns-an-error", "rejects"])
def test_a_getsession_that_fails_shows_the_error_and_neither_loading_nor_sign_in(tab, site, get_session):
    _, open_page, requested = tab
    page, backend = open_page("owner", get_session=get_session)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#loading").is_hidden() and page.locator("#content").is_hidden()
    assert page.url == site + "contracts.html"
    assert page.locator("tr.player-row").count() == 0
    assert backend.calls == [] and backend.writes == []
    assert not any(url.endswith("app.html") for url in requested)
    assert not any(url.endswith("/data/contracts.json") for url in requested)


def test_a_person_with_no_session_is_sent_to_sign_in(tab, site):
    context, _, requested = tab
    page = context.new_page()
    page.goto(site + "contracts.html")
    page.wait_for_url(site + "app.html")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signed-in").is_hidden()
    assert not any("/rest/v1/" in url for url in requested)


def test_on_a_phone_nothing_runs_past_the_edge_and_the_question_marks_still_open(tab):
    _, open_page, _ = tab
    page, _ = open_page("two")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    cards(page, "T1").locator("button.show-rest").click()
    page.locator('li.card[data-scorer="s-102"] button.help').first.click()
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    pick(page, "T1")
    page.locator("#dead-money summary").click()
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    assert page.locator('tr.player-row[data-scorer="s-102"]').first.bounding_box()["width"] <= 390


def test_looking_around_the_page_writes_nothing_to_the_backend(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    for button in page.locator("button.help").all():
        button.click()
    for button in page.locator("button.show-rest").all():
        button.click()
    page.locator('.block[data-team="T1"] button[data-see]').click()
    page.locator('.team-overview[data-team="T1"]').wait_for()
    for button in page.locator("button.help").all():
        button.click()
    page.locator("#dead-money summary").click()
    assert backend.writes == [] and {m for m, _ in backend.calls} == {"GET"}


MY_TEAMS_FILTERS = [
    ("all", ["s-102", "s-103", "s-104", "s-101"]),
    ("to_decide", ["s-102", "s-101"]),
    ("minor_to_1st", ["s-103"]),
    ("free_agents", ["s-102", "s-101"]),
    ("all_minor", ["s-103"]),
    ("expiring", ["s-104"]),
]


def test_the_filters_stand_in_the_briefs_order_each_with_its_count_and_all_is_pressed(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    assert filters(page) == ["All 4", "To decide 2", "Minor to 1st 1", "Free agents 2", "All Minor 1", "Expiring 1"]
    assert page.locator('#filter-buttons button[data-filter="all"]').get_attribute("aria-pressed") == "true"
    assert page.locator('#filter-buttons button[aria-pressed="true"]').count() == 1
    assert page.locator("#search").get_attribute("type") == "search"
    assert page.locator('label[for="search"]').text_content() == "Search by name"
    assert backend.writes == []


@pytest.mark.parametrize("key, expected", MY_TEAMS_FILTERS, ids=[key for key, _ in MY_TEAMS_FILTERS])
def test_each_filter_shows_the_cards_its_count_says_and_only_those(tab, key, expected):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    count = counts(page)[key]
    apply_filter(page, key)
    assert order(page, "T1") == expected
    assert count == len(expected) == page.locator("li.card").count()
    assert page.locator('#filter-buttons button[aria-pressed="true"]').count() == 1
    assert counts(page)[key] == count
    assert page.locator(".no-hit").count() == 0
    assert backend.writes == []


NOT_DUE_MINOR = player("s-108", "Nan Notdue", "WR", "QQQ", 21, "Minor", 500000.0)


def test_a_filter_and_a_search_each_find_a_player_who_is_not_due_while_the_rest_of_the_roster_is_closed(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", file=with_players({"T1": [NOT_DUE_MINOR]}))
    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]
    assert counts(page) == {"all": 4, "to_decide": 2, "minor_to_1st": 1, "free_agents": 2, "all_minor": 2, "expiring": 1}
    apply_filter(page, "all_minor")
    assert sorted(order(page, "T1")) == ["s-103", "s-108"]
    assert card(page, "s-108").get_attribute("class") == "card not-due"
    assert cards(page, "T1").locator("button.show-rest").count() == 0
    apply_filter(page, "all")
    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]

    search(page, "nan notdue")
    assert order(page, "T1") == ["s-108"]
    assert counts(page)["all"] == 4 and counts(page)["all_minor"] == 2
    assert page.locator(".no-hit").count() == 0
    assert backend.writes == []


def test_a_filter_that_is_on_and_then_all_gives_the_show_the_rest_button_back_as_it_was(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", file=with_players({"T1": [NOT_DUE_MINOR]}))
    button = cards(page, "T1").locator("button.show-rest")
    assert button.text_content() == "Show the rest of the roster (4)"
    apply_filter(page, "free_agents")
    assert button.count() == 0
    apply_filter(page, "all")
    assert button.text_content() == "Show the rest of the roster (4)"
    assert button.get_attribute("aria-expanded") == "false"
    button.click()
    assert cards(page, "T1").locator("li.card").count() == 8
    apply_filter(page, "expiring")
    assert order(page, "T1") == ["s-104"] and button.count() == 0
    apply_filter(page, "all")
    assert button.text_content() == "Show only what is due" and button.get_attribute("aria-expanded") == "true"
    assert cards(page, "T1").locator("li.card").count() == 8


def test_the_search_typed_under_all_hides_the_show_the_rest_button_and_clearing_it_brings_it_back(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", file=with_players({"T1": [NOT_DUE_MINOR]}))
    button = cards(page, "T1").locator("button.show-rest")
    assert button.count() == 1
    search(page, "robin")
    assert button.count() == 0 and order(page, "T1") == ["s-102"]
    search(page, "")
    assert button.text_content() == "Show the rest of the roster (4)"
    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]
    search(page, "   ")
    assert button.count() == 1


def test_to_decide_counts_only_free_agents_with_no_saved_choice_and_a_saved_choice_leaves_it(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", choices=[choice_row("T1", "s-102", "keep")])
    assert counts(page)["to_decide"] == 1
    apply_filter(page, "to_decide")
    assert order(page, "T1") == ["s-101"]
    assert counts(page)["free_agents"] == 2


def test_a_private_choice_of_another_team_is_in_no_to_decide_count_and_its_row_says_private(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", choices=[choice_row("T2", "s-201", "keep")])
    pick_league(page)
    assert counts(page)["to_decide"] == 2 and counts(page)["free_agents"] == 3
    assert "Private until the deadline" in league_cell(page, "s-201", "due")
    apply_filter(page, "to_decide")
    assert league(page) == [("T1", "s-102"), ("T1", "s-101")]
    apply_filter(page, "free_agents")
    assert ("T2", "s-201") in league(page)
    assert "Private until the deadline" in league_cell(page, "s-201", "due")
    assert backend.writes == []

    pick(page, "T2")
    assert "To decide" not in " ".join(filters(page)) and "to_decide" not in counts(page)
    assert counts(page) == {"all": 1, "minor_to_1st": 0, "free_agents": 1, "all_minor": 0, "expiring": 0}

    control, _ = open_page("two")
    assert counts(control)["to_decide"] == 3
    pick_league(control)
    assert counts(control)["to_decide"] == 3


def test_a_view_with_no_team_of_the_readers_does_not_show_to_decide_and_one_with_a_team_does(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick(page, "T3")
    assert "to_decide" not in counts(page)
    pick(page, "T1")
    assert "to_decide" in counts(page)
    pick_league(page)
    assert "to_decide" in counts(page)


@pytest.mark.parametrize("state", ["passed", "final"])
def test_after_the_deadline_kept_and_let_go_take_the_place_of_to_decide(tab, state):
    _, open_page, _ = tab
    rows = [choice_row("T1", "s-102", "keep"), choice_row("T2", "s-201", "let_go")]
    page, backend = open_page("owner", windows(state), choices=rows)
    assert filters(page) == ["All 4", "Kept 1", "Let go 0", "Minor to 1st 1", "Free agents 2", "All Minor 1", "Expiring 1"]
    apply_filter(page, "kept")
    assert order(page, "T1") == ["s-102"]
    pick_league(page)
    assert counts(page)["kept"] == 1 and counts(page)["let_go"] == 1
    apply_filter(page, "let_go")
    assert league(page) == [("T2", "s-201")]
    assert "Let go" in league_cell(page, "s-201", "due")
    apply_filter(page, "free_agents")
    assert "Choices are being published" in league_cell(page, "s-101", "due")
    assert backend.writes == []


def test_with_no_deadline_set_the_filters_still_offer_to_decide(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", windows("none"))
    assert filters(page)[:2] == ["All 4", "To decide 2"]


def test_a_filter_with_no_hit_says_so_and_so_does_a_search_and_both_together(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", choices=[choice_row("T1", "s-102", "keep"), choice_row("T1", "s-101", "let_go")])
    assert counts(page)["to_decide"] == 0
    apply_filter(page, "to_decide")
    assert page.locator("tr.player-row").count() == 0
    assert cards(page, "T1").locator(".no-hit").text_content() == "No player matches the filter To decide."
    assert cards(page, "T1").locator(".none-due").count() == 0
    apply_filter(page, "all")
    assert page.locator(".no-hit").count() == 0
    search(page, "zzz")
    assert cards(page, "T1").locator(".no-hit").text_content() == 'No player matches the search "zzz".'
    apply_filter(page, "free_agents")
    assert cards(page, "T1").locator(".no-hit").text_content() == (
        'No player matches the filter Free agents and the search "zzz".')
    search(page, "")
    assert page.locator(".no-hit").count() == 0 and order(page, "T1") == ["s-102", "s-101"]
    assert backend.writes == []


def test_a_search_is_case_insensitive_reads_the_whole_roster_of_the_teams_in_view_and_leaves_the_counts_alone(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    search(page, "rObIn")
    assert order(page, "T1") == ["s-102"]
    assert counts(page)["all"] == 4
    search(page, "pat placeholder")
    assert order(page, "T1") == ["s-100"]
    assert counts(page)["all"] == 4
    assert "Test Team Two" not in page.locator("#cards").inner_text()
    search(page, "  ")
    assert page.locator("li.card").count() == 4
    search(page, "r")
    assert page.input_value("#search") == "r"
    apply_filter(page, "expiring")
    assert page.input_value("#search") == "r"
    assert order(page, "T1") == ["s-104"]


def test_a_new_view_puts_the_filter_back_on_all_and_empties_the_search(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    apply_filter(page, "free_agents")
    search(page, "rob")
    pick(page, "T1")
    assert page.input_value("#search") == ""
    assert page.locator('#filter-buttons button[aria-pressed="true"]').get_attribute("data-filter") == "all"
    assert order(page, "T1") == ["s-102", "s-103", "s-104", "s-101"]


@pytest.mark.parametrize("opens_on, expected", [
    ("2999-01-01", "The Expiring list opens on Jan 1, 2999."),
    ("2000-01-01", "Nothing is due on the Expiring list."),
    (None, "Nothing is due on the Expiring list.")], ids=["not-yet", "already-open", "no-day"])
def test_expiring_with_no_row_says_the_day_it_opens_before_it_does_and_that_nothing_is_due_after(tab, opens_on, expected):
    _, open_page, _ = tab
    page, _ = open_page("owner", file={**CONTRACTS, "expiring_opens_on": opens_on})
    pick(page, "T3")
    assert counts(page)["expiring"] == 0
    apply_filter(page, "expiring")
    assert cards(page, "T3").locator(".no-hit").text_content() == expected


def test_before_the_expiring_list_opens_the_filter_says_the_day_with_a_search_too(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", file={**CONTRACTS, "expiring_opens_on": "2999-01-01"})
    pick(page, "T3")
    apply_filter(page, "expiring")
    search(page, "uma")
    assert cards(page, "T3").locator(".no-hit").text_content() == "The Expiring list opens on Jan 1, 2999."


def test_a_list_of_moves_with_no_row_says_nothing_is_due_and_a_search_or_another_filter_says_no_player_matches(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", file={**CONTRACTS, "expiring_opens_on": "2000-01-01"})
    pick(page, "T3")
    apply_filter(page, "minor_to_1st")
    assert cards(page, "T3").locator(".no-hit").text_content() == "Nothing is due on the Minor to 1st list."
    search(page, "uma")
    assert cards(page, "T3").locator(".no-hit").text_content() == (
        'No player matches the filter Minor to 1st and the search "uma".')
    search(page, "")
    apply_filter(page, "all_minor")
    assert cards(page, "T3").locator(".no-hit").text_content() == "No player matches the filter All Minor."
    apply_filter(page, "free_agents")
    assert cards(page, "T3").locator(".no-hit").text_content() == "No player matches the filter Free agents."
    apply_filter(page, "expiring")
    search(page, "uma")
    assert cards(page, "T3").locator(".no-hit").text_content() == 'No player matches the filter Expiring and the search "uma".'
    pick_league(page)
    apply_filter(page, "all")
    search(page, "")
    assert page.locator("tr.league-row").count() == 10


def test_a_list_with_no_row_says_nothing_is_due_in_the_league_too(tab):
    _, open_page, _ = tab
    empty = {**CONTRACTS, "teams": [dict(t, players=[]) for t in CONTRACTS["teams"]]}
    page, _ = open_page("owner", file=empty)
    assert cards(page, "T1").locator(".none-due").text_content() == "Nothing is due for this team."
    assert counts(page)["all"] == 0
    pick_league(page)
    assert page.locator("#cards .none-due").text_content() == "Nothing is due in the league."
    assert page.locator("tr.league-row").count() == 0


def test_choose_now_opens_that_teams_view_on_to_decide_only_while_the_window_is_open_and_a_choice_is_left(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    assert page.locator("button[data-choose]").count() == 2
    button = page.locator('.block[data-team="T2"] button[data-choose]')
    assert button.text_content() == "Choose now"
    button.click()
    assert page.input_value("#picker") == "T2"
    assert page.locator('#filter-buttons button[aria-pressed="true"]').get_attribute("data-filter") == "to_decide"
    assert order(page, "T2") == ["s-201"]
    assert page.locator('.team-overview[data-team="T2"]').count() == 1
    assert backend.writes == []

    saved, _ = open_page("two", choices=[choice_row("T2", "s-201", "keep")])
    assert [b.get_attribute("data-choose") for b in saved.locator("button[data-choose]").all()] == ["T1"]
    for state in ("passed", "final", "none"):
        closed, _ = open_page("two", windows(state))
        assert closed.locator("button[data-choose]").count() == 0, state
        assert closed.locator("button[data-see]").count() == 2


def test_the_whole_league_is_one_row_per_player_of_every_team_in_the_league_order(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    pick_league(page)
    assert page.locator("#overview h2").text_content() == "Whole league"
    assert page.locator("section.team-cards").count() == 0 and page.locator("tr.player-row").count() == 0
    # The league order is the conference, then the name: the fixture's names put Three before Two.
    assert league(page) == (
        [("T1", s) for s in ["s-102", "s-103", "s-100", "s-104", "s-101", "s-105", "s-106"]]
        + [("T3", "s-300"), ("T2", "s-201"), ("T2", "s-200")])
    assert len(set(league(page))) == page.locator("tr.league-row").count() == 10
    assert page.locator("#dead-money details").count() == 0
    assert page.locator("table.league thead th").all_text_contents() == [
        "Team", "Player", "Position", "Salary now", "2027-28 price", "Due or decided"]
    assert [league_cell(page, "s-102", n) for n in ("team", "player", "position", "salary", "price")] == [
        "Test Team One", "Robin Example", "QB", "$900,000", "$1,500,000"]
    assert league_cell(page, "s-102", "due").startswith("Keep or let go: No choice saved yet")
    assert league_cell(page, "s-101", "price") == "No price yet"
    assert league_cell(page, "s-100", "price") == "—" and league_cell(page, "s-100", "due").startswith("Nothing is due.")
    assert league_cell(page, "s-106", "position") == "—"
    assert league_cell(page, "s-104", "due").startswith("Expiring:")
    assert "Private until the deadline" in league_cell(page, "s-201", "due")
    assert counts(page) == {"all": 10, "to_decide": 2, "minor_to_1st": 1, "free_agents": 3, "all_minor": 1, "expiring": 1}
    assert page.locator("button[data-choose]").count() == 0 and page.locator("button.show-rest").count() == 0
    assert backend.writes == []


def test_the_filters_and_the_search_work_on_the_rows_of_the_whole_league(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick_league(page)
    for key, expected in [("free_agents", [("T1", "s-102"), ("T1", "s-101"), ("T2", "s-201")]),
                          ("all_minor", [("T1", "s-103")]), ("minor_to_1st", [("T1", "s-103")]),
                          ("expiring", [("T1", "s-104")])]:
        apply_filter(page, key)
        assert league(page) == expected
        assert counts(page)[key] == len(expected)
    apply_filter(page, "all")
    search(page, "PAT")
    assert league(page) == [("T1", "s-100"), ("T1", "s-106")]
    search(page, "nobody")
    assert page.locator("#cards .no-hit").text_content() == 'No player matches the search "nobody".'
    assert page.locator("tr.league-row").count() == 0


def test_the_whole_league_stacks_its_rows_on_a_phone_and_stays_a_table_on_a_wide_screen(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    pick_league(page)
    wide = "tr.league-row td"
    assert page.locator(wide).first.evaluate("e => getComputedStyle(e).display") == "table-cell"
    assert page.locator("table.league thead").evaluate("e => getComputedStyle(e).display") != "none"
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.locator("table.league thead").evaluate("e => getComputedStyle(e).display") == "none"
    assert page.locator(wide).first.evaluate("e => getComputedStyle(e).display") == "block"
    assert page.locator("tr.league-row").first.evaluate("e => getComputedStyle(e).display") == "block"
    assert "Salary now" in page.locator('tr.league-row[data-scorer="s-102"] td[data-cell="salary"]').evaluate(
        "e => getComputedStyle(e, '::before').content")
    assert league_cell(page, "s-102", "salary") == "$900,000"
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    apply_filter(page, "free_agents")
    assert page.locator("tr.league-row").count() == 3
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    assert backend.writes == []


def test_a_move_back_to_minor_reads_back_to_minor_with_no_value_and_keeps_its_reason_status_and_line(tab):
    _, open_page, _ = tab
    extra = player("s-107", "Mo Moved", "WR", "JJJ", 24, "1st", 3000000.0, moves=[BACK_TO_MINOR])
    page, backend = open_page("owner", file=with_players({"T1": [extra]}))
    assert counts(page)["minor_to_1st"] == 2
    back = card(page, "s-107").locator('li.move[data-list="minor-to-1st"]')
    assert back.locator(".list-name").text_content() == "Back to Minor"
    assert back.locator(".move-to").count() == 0
    assert back.locator(".reason").text_content() == "Under 20 games"
    assert back.locator(".move-status").text_content() == "Due now"
    assert back.locator(".commissioners").text_content() == "The commissioners make this move. The owner has nothing to do."
    forward = card(page, "s-103").locator('li.move[data-list="minor-to-1st"]')
    assert forward.locator(".list-name").text_content() == "Minor to 1st:"
    assert forward.locator(".move-to").text_content() == "1st"
    apply_filter(page, "minor_to_1st")
    assert sorted(order(page, "T1")) == ["s-103", "s-107"]

    pick_league(page)
    inside = page.locator('tr.league-row[data-scorer="s-107"] li.move')
    assert inside.locator(".list-name").text_content() == "Back to Minor" and inside.locator(".move-to").count() == 0
    assert inside.locator(".commissioners").count() == 1
    assert page.locator('tr.league-row[data-scorer="s-103"] li.move .move-to').text_content() == "1st"
    assert backend.writes == []


def test_a_price_above_below_or_inside_the_range_keeps_the_mark_at_the_end_and_says_which(tab):
    _, open_page, _ = tab
    extra = [player("s-110", "Ann Above", "QB", "KKK", 25, "FA", 1000000.0, price=9000000.0),
             player("s-111", "Ben Below", "RB", "LLL", 25, "FA", 1000000.0, price=100000.0),
             player("s-112", "Cy Equal", "DL", "MMM", 25, "FA", 1000000.0, price=900000.0),
             player("s-113", "Di Inside", "WR", "NNN", 25, "FA", 1000000.0, price=1000000.0),
             player("s-114", "Ed Exact", "DL", "OOO", 25, "FA", 1000000.0, price=750000.0),
             player("s-115", "Flo Floor", "DL", "PPP", 25, "FA", 1000000.0, price=600000.0)]
    page, backend = open_page("owner", file=with_players({"T1": extra}))
    plain = "Lowest $500,000, median $2,000,000, highest $8,000,000"

    above = card(page, "s-110")
    assert above.locator(".range-note").text_content() == "Above the highest salary now"
    assert above.locator(".bar .mark").get_attribute("data-pct") == "100.0"
    assert above.locator(".bar").get_attribute("aria-label") == f"{plain}. Above the highest salary now"
    assert above.locator(".bar ~ .range-note, .bar-scale ~ .range-note").count() == 1

    below = card(page, "s-111")
    assert below.locator(".range-note").text_content() == "Below the lowest salary now"
    assert below.locator(".bar .mark").get_attribute("data-pct") == "0.0"
    assert below.locator(".bar").get_attribute("aria-label") == (
        "Lowest $500,000, median $1,000,000, highest $3,000,000. Below the lowest salary now")

    equal_above = card(page, "s-112")
    assert equal_above.locator(".range-note").text_content() == "Above the highest salary now"
    assert equal_above.locator(".bar .mark").get_attribute("data-pct") == "100.0"
    assert equal_above.locator(".bar").get_attribute("aria-label").endswith(". Above the highest salary now")
    equal_below = card(page, "s-115")
    assert equal_below.locator(".range-note").text_content() == "Below the lowest salary now"
    assert equal_below.locator(".bar .mark").get_attribute("data-pct") == "0.0"

    for scorer_id, pct in (("s-113", "6.7"), ("s-114", "50.0"), ("s-102", "13.3")):
        inside = card(page, scorer_id)
        assert inside.locator(".range-note").count() == 0, scorer_id
        assert inside.locator(".bar .mark").get_attribute("data-pct") == pct
        assert "Above" not in inside.locator(".bar").get_attribute("aria-label")
        assert "Below" not in inside.locator(".bar").get_attribute("aria-label")
    assert card(page, "s-102").locator(".bar").get_attribute("aria-label") == plain
    assert backend.writes == []


def test_the_filters_the_search_and_the_whole_league_write_nothing(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    for key in ("to_decide", "minor_to_1st", "free_agents", "all_minor", "expiring", "all"):
        apply_filter(page, key)
    search(page, "a")
    page.locator('.block[data-team="T1"] button[data-choose]').click()
    pick_league(page)
    for key in ("to_decide", "free_agents", "all"):
        apply_filter(page, key)
    search(page, "ro")
    assert backend.writes == [] and {m for m, _ in backend.calls} == {"GET"}


SEASON = THIS
ROOM = "Next season's cap room with the kept players:"
NOT_SAVED = "The choice was not saved. The window may be closed or the save was refused. Reload to see what is saved."


def choice_button(page, scorer_id, value, team="T1"):
    return card(page, scorer_id, team).locator(f'button[data-choice="{value}"]')


def status(page, scorer_id, team="T1"):
    return card(page, scorer_id, team).locator(".choice-status")


def room_of_block(page, team="T1"):
    return page.locator(f'.block[data-team="{team}"] .next-room')


def room_of_card(page, scorer_id, team="T1"):
    return card(page, scorer_id, team).locator(".next-room")


def key_of(scorer_id, team="T1"):
    return {"season_id": SEASON, "team_key": team, "scorer_id": scorer_id, "choice_kind": "fa_keep"}


def decision_buttons(page):
    return sorted({b.get_attribute("data-scorer") for b in page.locator("button[data-choice]").all()})


def test_an_owner_saves_a_choice_changes_it_and_next_seasons_cap_room_moves_by_the_kept_price(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    assert room_of_block(page).text_content() == f"{ROOM} $34,000,000."
    assert room_of_card(page, "s-102").count() == 0
    assert choice_button(page, "s-102", "keep").get_attribute("aria-pressed") == "false"

    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert card(page, "s-102").locator(".choice-shown").text_content() == "Your choice: Keep"
    assert choice_button(page, "s-102", "keep").get_attribute("aria-pressed") == "true"
    assert choice_button(page, "s-102", "let_go").get_attribute("aria-pressed") == "false"
    assert room_of_card(page, "s-102").text_content() == f"{ROOM} $32,500,000."
    assert room_of_block(page).text_content() == f"{ROOM} $32,500,000."
    assert page.evaluate("document.activeElement.dataset.choice") == "keep"
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "1 of 2 choices left to make."
    assert [(m, t, b) for m, t, b, _ in backend.writes] == [("POST", "contract_choices", {
        **key_of("s-102"), "choice": "keep", "origin": "app", "changed_by": UIDS["owner"]})]

    choice_button(page, "s-102", "let_go").click()
    expect(card(page, "s-102").locator(".choice-shown")).to_have_text("Your choice: Let go")
    expect(room_of_card(page, "s-102")).to_have_text(f"{ROOM} $34,000,000.")
    assert room_of_block(page).text_content() == f"{ROOM} $34,000,000."
    assert choice_button(page, "s-102", "let_go").get_attribute("aria-pressed") == "true"
    assert card(page, "s-102").locator(".price-text").text_content() == "2027-28 price if kept: $1,500,000"
    assert backend.writes[1][:3] == ("PATCH", "contract_choices", {
        "choice": "let_go", "origin": "app", "changed_by": UIDS["owner"]})
    assert backend.writes[1][3] == key_of("s-102")

    choice_button(page, "s-102", "keep").click()
    expect(room_of_block(page)).to_have_text(f"{ROOM} $32,500,000.")
    assert [m for m, *_ in backend.writes] == ["POST", "PATCH", "PATCH"]
    assert [r["choice"] for r in backend.choices if r["scorer_id"] == "s-102"] == ["keep"]
    assert page.evaluate("localStorage.length") == 0


def test_the_cap_room_of_a_team_view_moves_by_the_kept_price_too(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    pick(page, "T1")
    assert page.locator(".team-overview .next-room").text_content() == f"{ROOM} $34,000,000."
    assert cell(page, "T1", "cap_room", NEXT) == "$34,000,000"
    choice_button(page, "s-102", "keep").click()
    expect(page.locator(".team-overview .next-room")).to_have_text(f"{ROOM} $32,500,000.")
    assert cell(page, "T1", "cap_room", NEXT) == "$34,000,000"
    assert len(backend.writes) == 1


def test_a_kept_copy_with_no_price_makes_next_seasons_room_not_known_and_names_that_player(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    unknown = f"{ROOM} not known. No price yet for Quinn Sample."
    choice_button(page, "s-101", "keep").click()
    expect(room_of_card(page, "s-101")).to_have_text(unknown)
    assert room_of_block(page).text_content() == unknown
    assert "$" not in room_of_block(page).text_content()

    choice_button(page, "s-102", "keep").click()
    expect(room_of_card(page, "s-102")).to_have_text(unknown)
    assert room_of_block(page).text_content() == unknown
    assert "Robin" not in room_of_block(page).text_content()

    choice_button(page, "s-101", "let_go").click()
    expect(room_of_block(page)).to_have_text(f"{ROOM} $32,500,000.")
    assert card(page, "s-101").locator(".price-text").text_content() == "2027-28 price if kept: No price yet"


def test_a_failed_save_says_the_choice_was_not_saved_and_the_card_goes_back_to_none(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", refuse=True)
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_contain_text(NOT_SAVED)
    assert card(page, "s-102").locator(".choice-shown").text_content() == "No choice saved yet"
    for value in ("keep", "let_go"):
        assert choice_button(page, "s-102", value).get_attribute("aria-pressed") == "false"
        assert choice_button(page, "s-102", value).is_enabled()
    assert room_of_card(page, "s-102").count() == 0
    assert room_of_block(page).text_content() == f"{ROOM} $34,000,000."
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "2 of 2 choices left to make."
    assert counts(page)["to_decide"] == 2
    assert [m for m, *_ in backend.writes] == ["POST"] and backend.choices == []


def test_a_failed_change_goes_back_to_the_stored_choice_and_the_price_stays(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", choices=[choice_row("T1", "s-102", "keep")], refuse=True)
    assert choice_button(page, "s-102", "keep").get_attribute("aria-pressed") == "true"
    choice_button(page, "s-102", "let_go").click()
    expect(status(page, "s-102")).to_contain_text(NOT_SAVED)
    assert card(page, "s-102").locator(".choice-shown").text_content() == "Your choice: Keep"
    assert choice_button(page, "s-102", "keep").get_attribute("aria-pressed") == "true"
    assert choice_button(page, "s-102", "let_go").get_attribute("aria-pressed") == "false"
    assert room_of_card(page, "s-102").text_content() == f"{ROOM} $32,500,000."
    assert card(page, "s-102").locator(".price-text").text_content() == "2027-28 price if kept: $1,500,000"
    assert [m for m, *_ in backend.writes] == ["PATCH"]
    assert [r["choice"] for r in backend.choices] == ["keep"]
    choice_button(page, "s-102", "let_go").click()
    expect(status(page, "s-102")).to_contain_text(NOT_SAVED)
    assert len(backend.writes) == 2


def test_a_save_on_a_choice_another_tab_already_wrote_is_retried_as_an_update(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", unseen=[choice_row("T1", "s-102", "let_go")])
    assert card(page, "s-102").locator(".choice-shown").text_content() == "No choice saved yet"
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert [m for m, *_ in backend.writes] == ["POST", "PATCH"]
    assert backend.writes[1][3] == key_of("s-102")
    assert [r["choice"] for r in backend.choices] == ["keep"]
    assert room_of_block(page).text_content() == f"{ROOM} $32,500,000."


@pytest.mark.parametrize("change", ["filter", "search", "picker"])
def test_a_card_stays_in_to_decide_after_its_click_until_the_list_is_changed(tab, change):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    apply_filter(page, "to_decide")
    assert order(page, "T1") == ["s-102", "s-101"]
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert order(page, "T1") == ["s-102", "s-101"]
    assert counts(page)["to_decide"] == 2
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "1 of 2 choices left to make."
    choice_button(page, "s-102", "let_go").click()
    expect(card(page, "s-102").locator(".choice-shown")).to_have_text("Your choice: Let go")
    assert order(page, "T1") == ["s-102", "s-101"]

    if change == "filter":
        apply_filter(page, "free_agents")
        apply_filter(page, "to_decide")
    elif change == "search":
        search(page, "r")
        search(page, "")
    else:
        pick(page, "T1")
        apply_filter(page, "to_decide")
    assert order(page, "T1") == ["s-101"]
    assert counts(page)["to_decide"] == 1
    assert len(backend.writes) == 2


def test_a_choice_saved_before_the_page_opened_shows_pressed_with_no_status_and_is_not_to_decide(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", choices=[choice_row("T1", "s-102", "keep")])
    assert counts(page)["to_decide"] == 1
    assert choice_button(page, "s-102", "keep").get_attribute("aria-pressed") == "true"
    assert status(page, "s-102").text_content() == ""


def test_keep_and_let_go_stand_only_on_the_readers_own_free_agents_while_the_window_is_open(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    assert decision_buttons(page) == ["s-101", "s-102"]
    cards(page, "T1").locator("button.show-rest").click()
    assert decision_buttons(page) == ["s-101", "s-102"]
    assert card(page, "s-103").locator("button:not(.help)").count() == 0
    pick(page, "T2")
    assert card(page, "s-201", "T2").count() == 1 and page.locator("button[data-choice]").count() == 0
    pick_league(page)
    assert decision_buttons(page) == ["s-101", "s-102"]
    assert page.locator('tr.league-row[data-scorer="s-201"] button[data-choice]').count() == 0
    assert backend.writes == []

    for state in ("passed", "final", "none"):
        closed, closed_backend = open_page("owner", windows(state), choices=[choice_row("T1", "s-102", "keep")])
        assert closed.locator("button[data-choice]").count() == 0, state
        assert closed_backend.writes == []
    only_resign, _ = open_page("owner", windows("passed", resign="open"))
    assert only_resign.locator("button[data-choice]").count() == 0


def test_a_choice_made_in_the_whole_league_saves_and_shows_in_its_row(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    pick_league(page)
    page.locator('tr.league-row[data-scorer="s-102"] button[data-choice="keep"]').click()
    expect(page.locator('tr.league-row[data-scorer="s-102"] .choice-status')).to_have_text("Saved.")
    due = league_cell(page, "s-102", "due")
    assert "Your choice: Keep" in due and f"{ROOM} $32,500,000." in due
    assert counts(page)["to_decide"] == 1
    assert [m for m, *_ in backend.writes] == ["POST"]
    assert backend.writes[0][2]["scorer_id"] == "s-102" and backend.writes[0][2]["team_key"] == "T1"


def test_after_the_deadline_there_is_no_button_but_the_kept_prices_still_come_off_next_seasons_room(tab):
    _, open_page, _ = tab
    rows = [choice_row("T1", "s-102", "keep"), choice_row("T2", "s-201", "keep")]
    page, backend = open_page("two", windows("passed"), choices=rows)
    assert page.locator("button[data-choice]").count() == 0
    assert room_of_block(page, "T1").text_content() == f"{ROOM} $32,500,000."
    assert room_of_block(page, "T2").text_content() == f"{ROOM} -$2,150,000."
    assert room_of_card(page, "s-102").text_content() == f"{ROOM} $32,500,000."
    assert room_of_card(page, "s-101").count() == 0
    assert backend.writes == []


def test_another_teams_kept_player_never_moves_the_readers_cap_room_or_shows_a_line(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", windows("passed"), choices=[choice_row("T2", "s-201", "keep")])
    assert room_of_block(page, "T1").text_content() == f"{ROOM} $34,000,000."
    pick(page, "T2")
    assert page.locator(".next-room").count() == 0
    assert page.locator("label.share").count() == 0


def test_the_share_switch_saves_changes_and_stands_once_per_own_team(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    assert page.locator("label.share").count() == 2
    box = page.locator('.block[data-team="T1"] label.share input')
    assert box.is_enabled() and not box.is_checked()
    assert page.locator('.block[data-team="T1"] label.share').text_content().startswith(
        " Share this team's choices with the league")
    box.click()
    expect(page.locator('.block[data-team="T1"] label.share .status')).to_have_text("Shared.")
    assert box.is_checked() and backend.sharing == {"T1": True}
    assert backend.writes[0][:3] == ("POST", "team_choice_sharing", {
        "season_id": SEASON, "team_key": "T1", "shared": True, "changed_by": UIDS["two"]})
    box.click()
    expect(page.locator('.block[data-team="T1"] label.share .status')).to_have_text("Not shared.")
    assert not box.is_checked() and backend.sharing == {"T1": False}
    assert backend.writes[1][:3] == ("PATCH", "team_choice_sharing", {"shared": False, "changed_by": UIDS["two"]})
    assert backend.writes[1][3] == {"season_id": SEASON, "team_key": "T1"}
    assert not page.locator('.block[data-team="T2"] label.share input').is_checked()

    pick(page, "T1")
    one = page.locator('.team-overview[data-team="T1"] label.share input')
    assert page.locator("label.share").count() == 1 and not one.is_checked()
    one.click()
    expect(page.locator('.team-overview[data-team="T1"] label.share .status')).to_have_text("Shared.")
    assert backend.sharing == {"T1": True} and [m for m, *_ in backend.writes] == ["POST", "PATCH", "PATCH"]
    pick_league(page)
    assert page.locator("label.share").count() == 0


def test_the_share_switch_starts_as_stored_and_is_not_offered_on_another_teams_view(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", sharing=[("T1", True), ("T2", True)])
    assert page.locator('.block[data-team="T1"] label.share input').is_checked()
    pick(page, "T2")
    assert page.locator("label.share").count() == 0
    assert backend.writes == []


def test_a_refused_share_goes_back_and_says_it_was_not_saved(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", refuse=True)
    box = page.locator('.block[data-team="T1"] label.share input')
    box.click()
    expect(page.locator('.block[data-team="T1"] label.share .status')).to_contain_text("Not saved.")
    assert not box.is_checked() and box.is_enabled()
    assert backend.sharing == {} and [m for m, *_ in backend.writes] == ["POST"]


def test_a_share_switch_on_a_row_another_tab_already_wrote_is_retried_as_an_update(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", unseen_sharing=[("T1", False)])
    box = page.locator('.block[data-team="T1"] label.share input')
    assert not box.is_checked()
    box.click()
    expect(page.locator('.block[data-team="T1"] label.share .status')).to_have_text("Shared.")
    assert box.is_checked()
    assert [(m, t) for m, t, _, _ in backend.writes] == [("POST", "team_choice_sharing"), ("PATCH", "team_choice_sharing")]
    assert backend.writes[0][2] == {"season_id": SEASON, "team_key": "T1", "shared": True, "changed_by": UIDS["owner"]}
    assert backend.writes[1][2] == {"shared": True, "changed_by": UIDS["owner"]}
    assert backend.writes[1][3] == {"season_id": SEASON, "team_key": "T1"}
    assert backend.sharing == {"T1": True}


@pytest.mark.parametrize("fa_keep, resign, usable", [
    ("open", None, True), ("passed", "open", True), ("passed", None, False), ("final", None, False), ("none", None, False)])
def test_the_share_switch_is_usable_while_a_window_of_the_season_is_open(tab, fa_keep, resign, usable):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows(fa_keep, resign))
    box = page.locator('.block[data-team="T1"] label.share input')
    assert box.is_enabled() is usable
    if usable:
        box.click()
        expect(page.locator('.block[data-team="T1"] label.share .status')).to_have_text("Shared.")
    else:
        assert backend.writes == []


def test_on_a_phone_the_buttons_the_status_and_the_share_switch_stay_inside_the_screen(tab):
    _, open_page, _ = tab
    page, _ = open_page("two")
    page.set_viewport_size({"width": 390, "height": 844})
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    page.locator('.block[data-team="T1"] label.share input').click()
    expect(page.locator('.block[data-team="T1"] label.share .status')).to_have_text("Shared.")
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    pick_league(page)
    assert page.evaluate("document.documentElement.scrollWidth") <= 390


def share_box(page, team="T1"):
    return page.locator(f'label.share[data-team="{team}"] input')


def share_status(page, team="T1"):
    return page.locator(f'label.share[data-team="{team}"] .status')


def show_mine(page):
    page.select_option("#picker", "mine")
    page.locator('.block[data-team="T1"]').wait_for()


def to_decide_count(page):
    return page.locator('#filter-buttons button[data-filter="to_decide"] .count')


def test_a_keep_under_all_moves_the_to_decide_count_down_by_one(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert counts(page)["to_decide"] == 2
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert counts(page)["to_decide"] == 1
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "1 of 2 choices left to make."
    apply_filter(page, "to_decide")
    assert order(page, "T1") == ["s-101"]
    assert counts(page)["to_decide"] == 1


@pytest.mark.parametrize("change", ["filter", "search", "picker", "league"])
def test_a_save_that_returns_after_the_list_was_changed_pins_nothing(tab, change):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("contract_choices",))
    apply_filter(page, "to_decide")
    choice_button(page, "s-102", "keep").click()
    expect(choice_button(page, "s-102", "keep")).to_be_disabled()
    if change == "filter":
        apply_filter(page, "free_agents")
    elif change == "search":
        search(page, "Rob")
    elif change == "picker":
        pick(page, "T1")
    else:
        pick_league(page)
    backend.release("contract_choices")
    expect(to_decide_count(page)).to_have_text("1")
    assert [m for m, *_ in backend.writes] == ["POST"]
    if change == "search":
        assert cards(page, "T1").locator("tr.player-row").count() == 0
        assert page.locator("section.team-cards .no-hit").count() == 1


def test_a_save_made_under_to_decide_and_answered_before_any_change_still_pins_its_card(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("contract_choices",))
    apply_filter(page, "to_decide")
    choice_button(page, "s-102", "keep").click()
    expect(choice_button(page, "s-102", "keep")).to_be_disabled()
    backend.release("contract_choices")
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert order(page, "T1") == ["s-102", "s-101"]
    assert counts(page)["to_decide"] == 2
    apply_filter(page, "all")
    assert counts(page)["to_decide"] == 1


def test_a_share_write_still_running_when_a_choice_save_returns_ends_on_the_switch_that_is_on_the_page(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("team_choice_sharing",))
    share_box(page).click()
    expect(share_status(page)).to_have_text("Saving…")
    assert share_box(page).is_disabled()

    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    expect(share_status(page)).to_have_text("Saving…")
    assert share_box(page).is_disabled() and share_box(page).is_checked()

    backend.release("team_choice_sharing")
    expect(share_status(page)).to_have_text("Shared.")
    assert share_box(page).is_checked() and share_box(page).is_enabled()
    assert backend.sharing == {"T1": True}

    choice_button(page, "s-102", "let_go").click()
    expect(card(page, "s-102").locator(".choice-shown")).to_have_text("Your choice: Let go")
    assert share_box(page).is_checked() and share_box(page).is_enabled()
    expect(share_status(page)).to_have_text("Shared.")


def test_a_share_write_still_running_when_the_view_changes_ends_on_the_switch_of_the_view_that_is_on_the_page(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("team_choice_sharing",))
    share_box(page).click()
    pick(page, "T1")
    expect(share_status(page)).to_have_text("Saving…")
    assert share_box(page).is_disabled() and share_box(page).is_checked()
    show_mine(page)
    expect(share_status(page)).to_have_text("Saving…")
    assert share_box(page).is_disabled() and share_box(page).is_checked()
    pick(page, "T1")

    backend.release("team_choice_sharing")
    expect(share_status(page)).to_have_text("Shared.")
    assert share_box(page).is_checked() and share_box(page).is_enabled()
    show_mine(page)
    assert share_box(page).is_checked() and share_box(page).is_enabled()
    assert share_status(page).text_content() == "Shared."
    assert backend.sharing == {"T1": True} and [m for m, *_ in backend.writes] == ["POST"]


def test_a_refused_share_shows_its_message_on_the_switch_that_is_on_the_page(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("team_choice_sharing",), refuse_tables=("team_choice_sharing",))
    share_box(page).click()
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    pick(page, "T1")
    expect(share_status(page)).to_have_text("Saving…")

    backend.release("team_choice_sharing")
    expect(share_status(page)).to_contain_text("Not saved.")
    assert not share_box(page).is_checked() and share_box(page).is_enabled()
    assert backend.sharing == {}
    assert [(m, t) for m, t, *_ in backend.writes] == [("POST", "contract_choices"), ("POST", "team_choice_sharing")]


def test_after_a_save_the_focus_stays_in_the_search_box(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("contract_choices",))
    choice_button(page, "s-102", "keep").click()
    search(page, "r")
    assert page.evaluate("document.activeElement.id") == "search"
    backend.release("contract_choices")
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert page.evaluate("document.activeElement.id") == "search"


def test_after_a_save_the_focus_goes_to_the_pressed_button_when_the_redraw_lost_it(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", hold=("contract_choices",))
    choice_button(page, "s-102", "let_go").click()
    page.locator('#filter-buttons button[data-filter="free_agents"]').focus()
    assert page.evaluate("document.activeElement.dataset.filter") == "free_agents"
    backend.release("contract_choices")
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert page.evaluate("document.activeElement.dataset.choice") == "let_go"
    assert page.evaluate("document.activeElement.dataset.scorer") == "s-102"


def test_the_next_season_sentence_points_to_the_line_below_only_on_the_readers_own_team(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick(page, "T2")
    assert page.locator(".team-overview .next-season").text_content() == (
        "Next season counts the contracts already set for it, and no free agents yet.")
    assert page.locator(".team-overview .next-room").count() == 0
    pick(page, "T1")
    assert page.locator(".team-overview .next-season").text_content() == (
        "Next season counts the contracts already set for it. The line below takes off the free agents you keep.")
    assert page.locator(".team-overview .next-room").count() == 1


def test_the_status_of_a_card_is_in_the_page_before_its_text_is_set(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert status(page, "s-102").get_attribute("role") == "status" and status(page, "s-102").text_content() == ""
    page.evaluate("""() => {
      window.__said = [];
      new MutationObserver((records) => {
        for (const record of records) {
          if (record.target.classList && record.target.classList.contains("choice-status")) {
            for (const added of record.addedNodes) { window.__said.push(added.textContent); }
          }
        }
      }).observe(document.body, { childList: true, subtree: true });
    }""")
    choice_button(page, "s-102", "keep").click()
    expect(status(page, "s-102")).to_have_text("Saved.")
    assert "Saved." in page.evaluate("window.__said")


POOL = "Returns to the free agent pool after this season."
FOLLOWS = "Follows today's contract. It can change when the commissioners make the move."
PROVISIONAL = "It is provisional until the commissioners set the contracts."
PUBLISHED_ROOM = "Next season counts the contracts already set for it. The line below takes off the free agents kept."
NEXT_TITLE = "Next season 2027-28: "

EXTRA = {"T1": [
    player("s-110", "Nia Nochoice", "LB", "JJJ", 24, "FA", 600000.0, price=700000.0),
    player("s-111", "Ned Late", "DB", "KKK", 25, "FA", 650000.0, price=650000.0),
    player("s-112", "Cy Check", "DB", "LLL", 26, "FA", 500000.0, price=600000.0),
    player("s-113", "Lee Letgo", "LB", "MMM", 23, "FA", 550000.0, price=800000.0),
    player("s-120", "Mo Back", "WR", "NNN", 21, "1st", 1000000.0, moves=[BACK_TO_MINOR]),
    player("s-121", "Min Stays", "WR", "OOO", 21, "1st", 900000.0, moves=[BACK_TO_MINOR]),
    player("s-122", "Pia Promote", "WR", "PPP", 21, "Minor", 500000.0, moves=[MINOR_TO_FIRST]),
    player("s-130", "Xan Early", "DL", "QQQ", 27, "X", 800000.0),
]}
ROWS = {
    ("T1", "s-102"): published("kept", "X", 1500000.0),
    ("T1", "s-101"): published("kept", "X", None),
    ("T1", "s-110"): published("no_choice", None, None, "Release to the pool before the day"),
    ("T1", "s-111"): published("not_applicable", None, None),
    ("T1", "s-112"): published(None, None, None, "Check by hand: another team of the Conference kept the player"),
    ("T1", "s-113"): published("let_go", None, None),
    ("T1", "s-103"): published(None, "Minor", 500000.0),
    ("T1", "s-104"): published(None, None, None, "Check by hand: no label has a rule"),
    ("T1", "s-100"): published(None, "2nd", 5250000.0),
    ("T1", "s-120"): published(None, "2nd", 1000000.0),
    ("T1", "s-121"): published(None, "Minor", 900000.0),
    ("T1", "s-122"): published(None, "2nd", 500000.0),
    ("T1", "s-130"): published("kept", "X", 800000.0),
    ("T2", "s-200"): published("kept", None, 3000000.0),
    ("T2", "s-201"): published("let_go", None, None),
}
ROOMS = {"T1": {"value": None, "unpriced": ["Quinn Sample"]}, "T2": {"value": -2150000.0, "unpriced": []},
         "T3": {"value": 12000000.0, "unpriced": []}}
PUBLISHED_FILE = with_rollover(ROWS, ROOMS, extra=EXTRA)


def choice_words(page, scorer_id, team="T1"):
    one = card(page, scorer_id, team)
    after = one.locator(".choice-after")
    return one.locator(".choice-shown").text_content(), (after.text_content() if after.count() else None)


def next_line(page, scorer_id, team="T1"):
    return card(page, scorer_id, team).locator(".next-season-line").text_content()


def test_after_the_deadline_each_free_agent_says_the_published_decision_in_its_words(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows("passed"), file=PUBLISHED_FILE)
    assert choice_words(page, "s-102") == ("Kept.", "On an X contract next season.")
    assert choice_words(page, "s-113") == ("Let go.", POOL)
    assert choice_words(page, "s-110") == ("No choice made.", POOL), "the commissioners' action is not shown on a decided row"
    assert choice_words(page, "s-111") == ("N/A: claimed after the deadline.", POOL)
    assert choice_words(page, "s-112") == ("Check by hand: another team of the Conference kept the player", None)
    assert choice_words(page, "s-130") == ("Kept.", "On an X contract next season."), "a kept player the commissioners relabelled early"
    assert card(page, "s-104").locator(".choice").count() == 0, "a row that is not a free agent shows no action"
    assert "Release to the pool" not in page.locator("#cards").text_content()
    assert page.locator("button[data-choice]").count() == 0
    assert backend.writes == []


def test_after_the_deadline_every_card_says_next_season_in_its_label_and_salary(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", windows("passed"), file=PUBLISHED_FILE)
    assert next_line(page, "s-102") == f"{NEXT_TITLE}X, $1,500,000"
    assert next_line(page, "s-101") == f"{NEXT_TITLE}X, No price yet"
    assert next_line(page, "s-113") == f"{NEXT_TITLE}Not on the roster"
    assert next_line(page, "s-110") == f"{NEXT_TITLE}Not on the roster"
    assert next_line(page, "s-111") == f"{NEXT_TITLE}Not on the roster"
    assert next_line(page, "s-112") == f"{NEXT_TITLE}Check by hand"
    assert next_line(page, "s-104") == f"{NEXT_TITLE}Check by hand", "an empty label with no decision"
    assert next_line(page, "s-103") == f"{NEXT_TITLE}Minor, $500,000{FOLLOWS}", "the note stands in the same block"
    assert next_line(page, "s-130") == f"{NEXT_TITLE}X, $800,000"
    pick(page, "T2")
    assert card(page, "s-200", "T2").locator(".next-season-line").text_content() == f"{NEXT_TITLE}Check by hand", (
        "kept with an unexpected label")


def test_the_note_on_a_move_shows_only_where_the_open_move_would_change_the_published_label(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", windows("passed"), file=PUBLISHED_FILE)
    for scorer, noted in (("s-103", True), ("s-120", True), ("s-121", False), ("s-122", False), ("s-102", False)):
        note = card(page, scorer).locator(".follows-today")
        assert note.count() == (1 if noted else 0), scorer
        if noted:
            assert note.text_content() == FOLLOWS
    assert next_line(page, "s-120").startswith(f"{NEXT_TITLE}2nd, $1,000,000"), "the published label, never one worked out"
    assert next_line(page, "s-103").startswith(f"{NEXT_TITLE}Minor, $500,000")


@pytest.mark.parametrize("state, shown", [("open", False), ("passed", True), ("final", True)])
def test_the_published_rows_show_only_once_the_window_is_not_open_whatever_the_table_holds(tab, state, shown):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows(state), file=PUBLISHED_FILE)
    assert (card(page, "s-102").locator(".next-season-line").count() == 1) is shown
    assert (page.locator(".choice-after").count() > 0) is shown
    assert ("No choice made" in page.locator("#cards").text_content()) is shown
    if not shown:
        assert card(page, "s-110").locator(".choice-shown").text_content() == "No choice saved yet"
    assert page.locator(".rollover-day").count() == (1 if shown else 0)
    assert page.locator(".provisional").count() == (1 if state == "passed" else 0), "provisional until the final day"
    if state == "final":
        assert window_text(page) == "Final since Feb 28, 2027."
    if shown:
        assert page.locator(".rollover-day").text_content() == (
            "Decisions and next season's labels are from the read of 27 Dec 2026. "
            "A correction by the commissioners shows after the next daily run.")
    assert backend.writes == []


def test_an_empty_table_leaves_the_page_as_it_was_with_no_line_no_day_and_no_column(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows("passed"))
    assert card(page, "s-102").locator(".choice-shown").text_content() == "Choices are being published"
    for gone in (".next-season-line", ".choice-after", ".rollover-day", ".provisional", ".follows-today"):
        assert page.locator(gone).count() == 0, gone
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "0 of 2 choices saved."
    pick_league(page)
    assert [th.text_content() for th in page.locator("table.league th").all()][-2:] == ["2027-28 price", "Due or decided"]
    assert backend.writes == []


WRITTEN_WHILE_OPEN_FILE = with_rollover(
    {("T1", "s-100"): published(None, "2nd", 5250000.0), ("T1", "s-103"): published(None, "Minor", 500000.0)},
    extra=EXTRA)


def test_a_window_that_passed_over_rows_written_while_it_was_open_keeps_the_live_choices_and_the_cap_room(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows("passed"), choices=[choice_row("T1", "s-101", "keep")],
                              file=WRITTEN_WHILE_OPEN_FILE)
    assert choice_words(page, "s-101") == ("Kept", None), "the live choice, not a decision of the table"
    assert choice_words(page, "s-102") == ("Choices are being published", None)
    assert "Wait" not in page.locator("#cards").text_content()
    assert page.locator(".choice-after").count() == 0
    assert card(page, "s-102").locator(".next-season-line").count() == 0
    assert next_line(page, "s-103") == f"{NEXT_TITLE}Minor, $500,000{FOLLOWS}", "a copy that is not a free agent depends on no decision"
    assert room_of_block(page).text_content() == f"{ROOM} not known. No price yet for Quinn Sample."
    pick(page, "T2")
    assert page.locator(".team-overview .next-room").count() == 0, "another team shows no figure, as #868 built it"
    assert "the free agents kept" not in page.locator(".team-overview .next-season").text_content()
    assert backend.writes == []


def test_a_copy_with_no_row_keeps_its_live_choice_and_shows_no_line_for_next_season(tab):
    _, open_page, _ = tab
    file = with_rollover({("T1", "s-102"): published("kept", "X", 1500000.0)})
    page, _ = open_page("owner", windows("passed"), choices=[choice_row("T1", "s-101", "keep")], file=file)
    assert choice_words(page, "s-102") == ("Kept.", "On an X contract next season.")
    assert choice_words(page, "s-101") == ("Kept", None)
    assert card(page, "s-101").locator(".next-season-line").count() == 0
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == "2 kept."
    other, _ = open_page("owner", windows("passed"), file=file)
    assert choice_words(other, "s-101") == ("Choices are being published", None)
    assert other.locator('.block[data-team="T1"] .choices-left').text_content() == "1 kept, 1 being published."


def test_a_teams_line_names_every_group_that_is_not_zero_and_one_group_alone(tab):
    _, open_page, _ = tab
    page, _ = open_page("two", windows("passed"), file=PUBLISHED_FILE)
    assert page.locator('.block[data-team="T1"] .choices-left').text_content() == (
        "3 kept, 1 let go, 1 with no choice made, 1 claimed after the deadline, 1 to check by hand.")
    assert page.locator('.block[data-team="T2"] .choices-left').text_content() == "1 kept, 1 let go."
    one_group, _ = open_page("owner", windows("final"), file=with_rollover(
        {("T1", "s-102"): published("let_go", None, None), ("T1", "s-101"): published("let_go", None, None)}))
    assert one_group.locator('.block[data-team="T1"] .choices-left').text_content() == "2 let go."


def test_the_filters_kept_and_let_go_count_the_published_decision_even_on_a_relabelled_copy(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows("passed"), file=PUBLISHED_FILE)
    assert counts(page)["kept"] == 3 and counts(page)["let_go"] == 1
    apply_filter(page, "kept")
    assert sorted(order(page, "T1")) == ["s-101", "s-102", "s-130"]
    pick_league(page)
    assert counts(page)["kept"] == 4 and counts(page)["let_go"] == 2
    apply_filter(page, "let_go")
    assert sorted(league(page)) == [("T1", "s-113"), ("T2", "s-201")]
    assert backend.writes == []


def test_next_seasons_cap_room_takes_off_the_kept_players_of_every_team_once_published(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows("passed"), file=PUBLISHED_FILE)
    assert room_of_block(page).text_content() == f"{ROOM} not known. No price yet for Quinn Sample."
    pick(page, "T2")
    assert page.locator(".team-overview .next-season").text_content() == PUBLISHED_ROOM
    assert page.locator(".team-overview .next-room").text_content() == f"{ROOM} -$2,150,000."
    assert page.locator("label.share").count() == 0
    pick(page, "T3")
    assert page.locator(".team-overview .next-room").text_content() == f"{ROOM} $12,000,000."
    assert cell(page, "T3", "cap_room", NEXT) == "$40,000,000", "the cap table is the ledger's, not worked out"
    pick(page, "T4")
    assert page.locator(".team-overview .next-room").count() == 0, "a team with no published row has no figure"
    assert page.locator(".team-overview .next-season").text_content() == (
        "Next season counts the contracts already set for it, and no free agents yet.")
    assert backend.writes == []


def test_while_the_window_is_open_next_seasons_cap_room_stands_as_before_whatever_the_file_holds(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", windows("open"), file=PUBLISHED_FILE)
    assert room_of_block(page).text_content() == f"{ROOM} $34,000,000."
    pick(page, "T2")
    assert page.locator(".team-overview .next-room").count() == 0


def test_an_owner_and_a_commissioner_who_owns_a_team_see_the_same_rows_in_the_whole_league(tab):
    _, open_page, _ = tab
    seen = []
    for person in ("owner", "two"):
        page, _ = open_page(person, windows("passed"), file=PUBLISHED_FILE)
        pick_league(page)
        assert [th.text_content() for th in page.locator("table.league th").all()][-3:] == [
            "2027-28 price", "Next season", "Due or decided"]
        assert page.locator(".league-wrap .provisional").text_content() == PROVISIONAL
        seen.append({(t, s): (league_cell(page, s, "next"), league_cell(page, s, "due")) for t, s in league(page)})
    assert seen[0] == seen[1]
    rows = seen[0]
    assert rows[("T1", "s-102")][0] == "X, $1,500,000"
    assert rows[("T1", "s-110")][0] == "Not on the roster"
    assert rows[("T1", "s-103")][0] == f"Minor, $500,000{FOLLOWS}"
    assert rows[("T1", "s-105")][0] == "—", "a copy with no row has no line"
    assert "Let go." in rows[("T2", "s-201")][1]


def test_on_a_phone_the_decisions_and_next_season_stay_inside_the_screen(tab):
    _, open_page, _ = tab
    page, _ = open_page("two", windows("passed"), file=PUBLISHED_FILE)
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    pick_league(page)
    assert "Next season" in page.locator('tr.league-row[data-scorer="s-102"] td[data-cell="next"]').evaluate(
        "e => getComputedStyle(e, '::before').content")
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    pick(page, "T1")
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    assert card(page, "s-103").locator(".follows-today").is_visible()


# ---- Where the team stands (#1107, PR 1 of 3) ----
# The made-up overview is app_page_overview's: six teams, seven positions, two sets of ranks. T1's ranks in the
# contract set are 2, 2, 4, 5, 6, 6, 3; in the all-players set 7 minus each; its average age 24.0 and 26.0.
POSITIONS = ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]
STANDING_FAILED = "Where the team stands could not be read. Try again later."
UNREADABLE = "The player values could not be read, so no rank is shown."
NOTE_CONTRACT = "Free agent pickups are left out of the ranks and the age. The values are those of Trade-Bud's balanced setting."
NOTE_ALL = "Free agent pickups count in the ranks and the age. The values are those of Trade-Bud's balanced setting."
OFFENSE, DEFENSE = "rgb(227, 179, 65)", "rgb(126, 164, 255)"


def overview_where(team, position, **changes):
    """The made-up overview with one team's cell at one position changed, in both sets."""
    made = variant()
    for t in made["teams"]:
        if t["team_key"] == team:
            for s in t["sets"].values():
                s["positions"][position].update(changes)
    return made


def stand(page, team="T1"):
    """Choose a team in the page's list and wait until its panel has drawn."""
    page.select_option("#picker", team)
    page.locator(f'.team-overview[data-team="{team}"]').wait_for()
    page.locator("#standing-body, #standing .error").first.wait_for()


def panel_text(page):
    return page.locator("#standing").inner_text()


def table_rows(page):
    return [[td.text_content() for td in tr.locator("td").all()] for tr in page.locator("#standing tbody tr").all()]


def lines_under(page):
    return [p.text_content() for p in page.locator("#standing .standing-lines p").all()]


def label_of(page):
    return page.locator("#standing svg.radar").get_attribute("aria-label")


def test_the_panel_stands_in_the_view_of_one_team_under_the_player_lists_and_nowhere_else(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert page.locator("#standing").is_hidden(), "My teams has none"
    pick_league(page)
    assert page.locator("#standing").is_hidden(), "Whole league has none"
    stand(page)
    assert page.locator("#standing").is_visible()
    assert page.locator("#standing h2").text_content() == "Where the team stands"
    assert page.evaluate("[...document.querySelectorAll('#cards, #standing, #dead-money')].map(e => e.id).join(',')") == (
        "cards,standing,dead-money")
    page.select_option("#picker", "mine")
    assert page.locator("#standing").is_hidden()


def test_the_switch_the_note_the_age_and_compare_with_open_on_contract_players_and_nobody(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    group = page.locator('#standing [role="group"]')
    assert group.get_attribute("aria-label") == "Players counted"
    assert group.locator("button").all_text_contents() == ["Contract players only", "All players"]
    assert group.locator("button[aria-pressed=true]").all_text_contents() == ["Contract players only"]
    assert page.locator("#standing-note").text_content() == NOTE_CONTRACT
    assert page.locator("#standing-age").text_content() == "Average age:24.0"
    assert page.locator('label[for="standing-compare"]').text_content() == "Compare with"
    # The league order (conference, then name): Three is in the first conference, Two in the second, Four in none.
    assert page.locator("#standing-compare option").all_text_contents() == [
        "Nobody", "Test Team Three", "Test Team Two", "Test Team Four"]
    assert page.input_value("#standing-compare") == ""
    assert page.locator("#standing svg.radar path.radar-other").count() == 0


def test_the_radar_is_drawn_in_the_svg_namespace_with_the_numbers_of_the_drawing_and_the_two_colors(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    svg = page.locator("#standing svg.radar")
    assert svg.get_attribute("role") == "img" and svg.get_attribute("viewBox") == "0 0 400 350"
    assert page.evaluate("[...document.querySelectorAll('#standing svg.radar, #standing svg.radar *')]"
                         ".every(e => e.namespaceURI === 'http://www.w3.org/2000/svg')")
    assert svg.locator("line.radar-axis").count() == 7 and svg.locator("circle.radar-dot").count() == 7
    assert svg.locator("text").all_text_contents() == ["QB 2", "RB 2", "WR 4", "TE 5", "DL 6", "LB 6", "DB 3"]
    assert svg.locator("circle.radar-edge").get_attribute("r") == "125"
    # 6 teams: the middle of the league is rank 3.5, 0.06 + 0.94 x (6 - 3.5) / 5 = 0.53 of the radius.
    assert float(svg.locator("circle.radar-middle").get_attribute("r")) == pytest.approx(125 * 0.53, abs=0.1)
    assert svg.locator("circle.radar-middle").evaluate("e => getComputedStyle(e).strokeDasharray") != "none"
    # QB is rank 2 of 6: 0.06 + 0.94 x 4 / 5 = 0.812 of the radius, straight up from the center (200, 180).
    qb = svg.locator("circle.radar-dot").first
    assert float(qb.get_attribute("cx")) == pytest.approx(200.0, abs=0.1)
    assert float(qb.get_attribute("cy")) == pytest.approx(180 - 125 * 0.812, abs=0.1)
    fill = svg.locator("path.radar-fill.offense").evaluate("e => [getComputedStyle(e).fill, getComputedStyle(e).fillOpacity]")
    assert fill == [OFFENSE, "0.38"]
    assert svg.locator("path.radar-fill.defense").evaluate("e => getComputedStyle(e).fill") == DEFENSE
    assert svg.locator("path.radar-line.offense").evaluate("e => getComputedStyle(e).stroke") == OFFENSE
    assert svg.locator("path.radar-line.defense").evaluate("e => getComputedStyle(e).stroke") == DEFENSE
    assert page.locator("#standing .standing-grid > div > p.muted").text_content() == (
        "Outer edge: 1st of 6. Dashed ring: the middle of the league.")


def test_the_label_of_the_radar_says_every_rank_in_words_and_the_table_matches_it(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    assert label_of(page) == (
        "League ranks of Test Team One, contract players only. Test Team One: QB 2nd of 6, RB 2nd of 6, WR 4th of 6, "
        "TE 5th of 6, DL 6th of 6, LB 6th of 6, DB 3rd of 6.")
    assert [r[0] for r in table_rows(page)] == POSITIONS
    assert page.locator("#standing thead th").all_text_contents() == ["Position", "League rank", "From middle", "Players"]
    assert table_rows(page)[0] == ["QB", "2", "+1.0", "3"]
    assert [r[1] for r in table_rows(page)] == ["2", "2", "4", "5", "6", "6", "3"]


@pytest.mark.parametrize("value,text", [(1.24, "+1.2"), (0.0, "0.0"), (-0.84, "\u22120.8"), (0.04, "0.0"), (-0.04, "0.0")])
def test_the_distance_from_the_middle_has_a_sign_and_one_decimal(tab, value, text):
    _, open_page, _ = tab
    page, _ = open_page("owner", overview=overview_where("T1", "QB", from_middle=value))
    stand(page)
    assert table_rows(page)[0][2] == text


def test_the_switch_changes_the_age_the_radar_its_table_and_the_team_compared_and_nothing_outside_the_panel(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    page.select_option("#standing-compare", "T2")

    def outside():
        return page.evaluate("['#window-line', '#overview', '#filters', '#cards', '#dead-money']"
                             ".map(s => document.querySelector(s).innerText)")

    before, ranks, label = outside(), [r[1] for r in table_rows(page)], label_of(page)
    page.locator("#standing-all").click()
    assert page.locator('#standing [role="group"] button[aria-pressed=true]').all_text_contents() == ["All players"]
    assert page.locator("#standing-note").text_content() == NOTE_ALL
    assert page.locator("#standing-age").text_content() == "Average age:26.0"
    assert [r[1] for r in table_rows(page)] == ["5", "5", "3", "2", "1", "1", "4"]
    assert "all players" in label_of(page) and label_of(page) != label
    assert "Test Team Two: QB 6th of 6" in label_of(page), "T2 is first in the contract set, last in the other"
    assert page.input_value("#standing-compare") == "T2" and page.locator("#standing path.radar-other").count() == 1
    assert outside() == before
    page.locator("#standing-contract").click()
    assert page.locator("#standing-age").text_content() == "Average age:24.0"
    assert [r[1] for r in table_rows(page)] == ranks


def test_a_team_compared_is_a_white_line_and_its_ranks_are_in_the_label_and_nobody_takes_it_away(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    page.select_option("#standing-compare", "T3")
    other = page.locator("#standing svg path.radar-other")
    assert other.count() == 1
    assert other.evaluate("e => getComputedStyle(e).stroke") == "rgb(244, 233, 238)"
    assert label_of(page).endswith(
        " Test Team Three: QB 3rd of 6, RB 1st of 6, WR 1st of 6, TE 2nd of 6, DL 4th of 6, LB 5th of 6, DB 5th of 6.")
    assert "White line" in page.locator("#standing .standing-grid > div > p.muted").text_content()
    page.select_option("#standing-compare", "")
    assert page.locator("#standing svg path.radar-other").count() == 0
    assert "Test Team Three" not in label_of(page)


def test_another_team_chosen_in_the_page_keeps_the_switch_and_puts_compare_with_back_on_nobody(tab):
    _, open_page, _ = tab
    page, _ = open_page("two")
    stand(page, "T1")
    page.locator("#standing-all").click()
    page.select_option("#standing-compare", "T3")
    stand(page, "T2")
    assert page.locator('#standing [role="group"] button[aria-pressed=true]').all_text_contents() == ["All players"]
    assert page.input_value("#standing-compare") == ""
    assert page.locator("#standing path.radar-other").count() == 0
    listed = page.locator("#standing-compare option").all_text_contents()
    assert "Test Team Two" not in listed and "Test Team One" in listed


def test_a_click_or_a_choice_in_the_panel_keeps_the_keyboard_focus_where_it_was(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    page.locator("#standing-all").focus()
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") == "standing-all"
    assert page.locator("#standing-all").get_attribute("aria-pressed") == "true"
    page.locator("#standing-compare").focus()
    page.keyboard.press("ArrowDown")
    assert page.evaluate("document.activeElement.id") == "standing-compare"
    assert page.input_value("#standing-compare") != ""


def test_a_position_nobody_on_the_team_is_valued_at_keeps_the_rank_and_gets_a_line_that_names_it(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", overview=overview_where("T1", "DL", valued_count=0))
    stand(page)
    assert lines_under(page) == ["No contract player is valued at DL, so the team ranks last there."]
    assert table_rows(page)[4][:2] == ["DL", "6"], "the rank stays as the file gives it"
    assert page.locator("#standing svg circle.radar-dot").count() == 7
    page.locator("#standing-all").click()
    assert lines_under(page) == ["No player is valued at DL, so the team ranks last there."]


def test_two_such_positions_have_a_line_each_in_the_order_of_the_radar(tab):
    _, open_page, _ = tab
    file = overview_where("T1", "DB", valued_count=0)
    for t in file["teams"]:
        if t["team_key"] == "T1":
            for s in t["sets"].values():
                s["positions"]["QB"]["valued_count"] = 0
    page, _ = open_page("owner", overview=file)
    stand(page)
    assert lines_under(page) == ["No contract player is valued at QB, so the team ranks last there.",
                                 "No contract player is valued at DB, so the team ranks last there."]


def test_a_position_with_no_values_has_a_dash_no_point_and_a_line_and_the_rest_of_the_radar_stays(tab):
    _, open_page, _ = tab
    file = overview_where("T1", "TE", has_values=False, rank=None, from_middle=None, value=None)
    page, _ = open_page("owner", overview=file)
    stand(page)
    assert table_rows(page)[3][:3] == ["TE", "–", "–"]
    assert lines_under(page) == ["No player values for TE this week."]
    svg = page.locator("#standing svg.radar")
    assert svg.locator("circle.radar-dot").count() == 6
    assert svg.locator("text").all_text_contents()[3] == "TE –"
    assert "TE no values" in label_of(page)
    assert svg.locator("path.radar-fill.offense").count() == 1 and svg.locator("path.radar-fill.defense").count() == 1
    page.select_option("#standing-compare", "T3")
    assert page.locator("#standing path.radar-other").count() == 1


def test_a_half_with_one_point_is_a_dot_with_no_fill_and_never_a_fill_through_the_middle(tab):
    _, open_page, _ = tab
    file = variant()
    for t in file["teams"]:
        if t["team_key"] == "T1":
            for s in t["sets"].values():
                for p in ("RB", "WR", "TE"):
                    s["positions"][p].update(has_values=False, rank=None, from_middle=None)
    page, _ = open_page("owner", overview=file)
    stand(page)
    svg = page.locator("#standing svg.radar")
    assert svg.locator("path.radar-fill.offense").count() == 0, "one offense point"
    assert svg.locator("path.radar-fill.defense").count() == 1
    assert svg.locator("circle.radar-dot.offense").count() == 1


def test_a_team_with_no_values_at_any_position_has_no_radar_and_one_line(tab):
    _, open_page, _ = tab
    file = variant()
    for t in file["teams"]:
        if t["team_key"] == "T1":
            for s in t["sets"].values():
                for p in s["positions"].values():
                    p.update(has_values=False, rank=None, from_middle=None, value=None)
    page, _ = open_page("owner", overview=file)
    stand(page)
    assert page.locator("#standing svg").count() == 0
    assert lines_under(page) == [UNREADABLE]
    assert [r[1] for r in table_rows(page)] == ["–"] * 7


@pytest.mark.parametrize("status,body", [
    (500, {}), (404, {}), (200, {"teams": "no", "positions": []}),
    (200, {"teams": [], "positions": [{"position": "QB", "side": "offense"}]}),
    (200, {"teams": [{"team_key": "T1"}], "positions": [{"position": "QB", "side": "offense"}]}),
])
def test_a_file_that_is_not_read_or_holds_nothing_for_the_team_says_so_and_the_page_works_as_before(tab, status, body):
    _, open_page, _ = tab
    page, _ = open_page("owner", overview=body, overview_status=status)
    stand(page)
    assert page.locator("#standing p.error").text_content() == STANDING_FAILED
    assert page.locator("#standing h2").text_content() == "Where the team stands"
    assert page.locator("#standing svg, #standing button").count() == 0
    assert page.locator("#content").is_visible() and page.locator("#read-error").is_hidden()
    assert page.locator('.team-overview[data-team="T1"]').is_visible()
    assert page.locator('tr.player-row[data-scorer="s-102"]').count() == 1
    pick_league(page)
    assert page.locator("tr.league-row").count() == 10


def test_until_the_file_has_come_the_panel_says_loading_and_the_rest_of_the_page_is_there(tab):
    _, open_page, _ = tab
    held = []
    page, _ = open_page("owner", hold_overview=held)
    page.select_option("#picker", "T1")
    page.locator('.team-overview[data-team="T1"]').wait_for()
    page.wait_for_timeout(300)
    assert len(held) == 1
    assert page.locator("#standing").inner_text().split("\n")[-1] == "Loading…"
    assert page.locator('tr.player-row[data-scorer="s-102"]').count() == 1
    held[0].fulfill(status=200, json=OVERVIEW)
    page.locator("#standing-body").wait_for()
    assert "Loading" not in panel_text(page)


def test_a_file_that_comes_after_the_person_has_gone_to_whole_league_draws_nothing_there(tab):
    _, open_page, _ = tab
    held = []
    page, _ = open_page("owner", hold_overview=held)
    pick_league(page)
    page.wait_for_timeout(300)
    held[0].fulfill(status=200, json=OVERVIEW)
    page.wait_for_timeout(300)
    assert page.locator("#standing").is_hidden() and page.locator("#standing").inner_text() == ""


def test_the_panel_says_nothing_of_need_surplus_or_what_to_do(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page)
    page.select_option("#standing-compare", "T2")
    words = re.compile(r"\b(need|needs|surplus|should|must|target|avoid|weak|weakness|strength|buy|sell|upgrade)\b", re.I)
    for set_button in ("#standing-all", "#standing-contract"):
        page.locator(set_button).click()
        text = panel_text(page) + " " + (label_of(page) or "")
        assert not words.search(text), words.search(text)


def test_a_view_of_the_panel_writes_nothing_to_the_backend(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    stand(page)
    page.locator("#standing-all").click()
    page.select_option("#standing-compare", "T2")
    assert backend.writes == []


def test_at_390_pixels_the_panel_does_not_scroll_the_page_sideways_and_each_control_is_44_pixels_high(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    page.set_viewport_size({"width": 390, "height": 844})
    stand(page)
    page.select_option("#standing-compare", "T3")
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []
    for control in ("#standing-contract", "#standing-all", "#standing-compare"):
        assert page.locator(control).bounding_box()["height"] >= 44, control
    page.locator("#standing-all").click()
    assert page.evaluate(SIDEWAYS) <= 0
    box = page.locator("#standing svg.radar").bounding_box()
    assert 250 < box["width"] <= 390
    # The label text is 15 units in a view 400 wide: on the screen it is 11 pixels or more.
    assert 15 * box["width"] / 400 >= 11
    assert page.locator("#standing .table-frame").bounding_box()["width"] <= 390


def test_compare_with_follows_the_league_order_of_the_pages_list(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    stand(page, "T2")
    listed = page.locator("#standing-compare option").all_text_contents()[1:]
    in_page = [t for t in page.locator("#picker option").all_text_contents() if t.startswith("Test Team ")]
    assert listed == [t for t in in_page if t != "Test Team Two"]


# ---- The player table (#1107, PR 2): one table per team, sorted and filtered by the reader.

HEADS = ["Player", "Position", "Age", "Lineup", "Contract", "Seasons", "Salary", "2027-28", "Decision"]
FILE_ORDER = ["s-102", "s-103", "s-100", "s-104", "s-101", "s-105", "s-106"]


def table_order(page):
    return order(page, "T1")


def sort_by(page, key):
    page.locator(f'th[data-key="{key}"] button').click()


def row_cell(page, scorer_id, name, team="T1"):
    return card(page, scorer_id, team).locator(f'td[data-cell="{name}"]').text_content().strip()


def press(page, row, key):
    page.locator(f'#filter-buttons [data-row="{row}"] button[data-filter="{key}"]').click()


def pressed(page, row):
    return [b.get_attribute("data-filter") for b in page.locator(f'#filter-buttons [data-row="{row}"] button').all()
            if b.get_attribute("aria-pressed") == "true"]


def test_one_table_holds_the_whole_roster_with_the_nine_columns_in_the_files_order(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    assert page.locator('section.team-cards[data-team="T1"] table.roster').count() == 1
    assert page.locator("button.show-rest, li.card").count() == 0
    heads = [th.text_content().replace("\u25b2", "").replace("\u25bc", "").strip()
             for th in cards(page, "T1").locator("thead th").all()]
    assert heads == HEADS
    assert table_order(page) == FILE_ORDER
    assert backend.writes == []


def test_the_first_seven_heads_sort_with_aria_sort_and_the_last_two_do_not(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    sortable = [th.get_attribute("data-key") for th in cards(page, "T1").locator("thead th").all()
                if th.locator("button").count() == 1]
    assert sortable == ["player", "position", "age", "lineup", "contract", "seasons", "salary"]
    sort_by(page, "age")
    assert page.locator('th[data-key="age"]').get_attribute("aria-sort") == "ascending"
    assert table_order(page) == ["s-103", "s-101", "s-100", "s-102", "s-106", "s-104", "s-105"], "the empty age is last"
    sort_by(page, "age")
    assert page.locator('th[data-key="age"]').get_attribute("aria-sort") == "descending"
    assert table_order(page) == ["s-104", "s-106", "s-102", "s-100", "s-101", "s-103", "s-105"], "and last again"
    assert page.locator('th[data-key="age"] .arrow').text_content() == "\u25bc"
    assert page.evaluate("document.activeElement.parentElement.dataset.key") == "age", "the focus stays on the head"


def test_position_sorts_in_the_files_order_and_lineup_in_starter_bench_ir_minors_order(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    sort_by(page, "position")
    assert table_order(page) == ["s-102", "s-103", "s-100", "s-104", "s-101", "s-105", "s-106"]
    sort_by(page, "lineup")
    assert table_order(page)[:2] == ["s-102", "s-100"], "Starter first"
    assert table_order(page)[2:5] == ["s-101", "s-105", "s-106"], "then Bench in the files order"
    assert table_order(page)[5:] == ["s-104", "s-103"], "IR, then Minors"


def test_seasons_count_this_one_and_a_minor_shows_three_with_the_asterisk(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert row_cell(page, "s-100", "seasons") == "3"
    assert row_cell(page, "s-103", "seasons") == "3*"
    assert row_cell(page, "s-102", "seasons") == "1", "a pickup nothing is decided on counts 1"
    note = cards(page, "T1").locator(".seasons-note").text_content()
    assert "Seasons counts this one." in note and "A Minor's three seasons start when he moves to 1st" in note
    sort_by(page, "seasons")
    assert table_order(page)[0] == "s-103", "the Minors stand beyond 3"
    sort_by(page, "seasons")
    assert table_order(page)[-1] == "s-103"


def test_a_pickup_shows_two_once_kept_and_a_dash_once_let_go(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    card(page, "s-102").locator('button[data-choice="keep"]').click()
    expect(card(page, "s-102").locator("td[data-cell='seasons']")).to_have_text("2")
    card(page, "s-102").locator('button[data-choice="let_go"]').click()
    expect(card(page, "s-102").locator("td[data-cell='seasons']")).to_have_text("\u2013")
    assert row_cell(page, "s-102", "next") == "Not on the roster"


def test_a_choice_of_another_team_that_is_private_shows_one_season(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", choices=[choice_row("T2", "s-201", "keep")])
    pick(page, "T2")
    assert row_cell(page, "s-201", "seasons", "T2") == "1"
    assert "Private until the deadline" in row_cell(page, "s-201", "decision", "T2")


def test_pressing_a_side_then_a_position_of_the_other_side_keeps_both(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert pressed(page, "position") == ["all"]
    press(page, "position", "offense")
    assert pressed(page, "position") == ["offense"]
    press(page, "position", "DL")
    assert sorted(pressed(page, "position")) == ["DL", "offense"], "Offense with DL is allowed"
    press(page, "position", "defense")
    assert pressed(page, "position") == ["all"], "pressing Defense releases DL, and both sides are All"


def test_pressing_a_side_releases_its_positions_and_a_position_releases_its_side(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    press(page, "position", "WR")
    press(page, "position", "QB")
    assert sorted(pressed(page, "position")) == ["QB", "WR"]
    press(page, "position", "offense")
    assert pressed(page, "position") == ["offense"], "the side releases its positions"
    press(page, "position", "WR")
    assert pressed(page, "position") == ["WR"], "the position releases its side"


def test_the_last_missing_position_of_a_side_turns_into_the_side_and_both_sides_are_all(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    for position in ("QB", "RB", "WR"):
        press(page, "position", position)
    assert sorted(pressed(page, "position")) == ["QB", "RB", "WR"]
    press(page, "position", "TE")
    assert pressed(page, "position") == ["offense"]
    press(page, "position", "defense")
    assert pressed(page, "position") == ["all"], "both sides together are All"


def test_all_releases_the_rest_and_a_second_press_releases_a_button_and_none_pressed_is_all(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    press(page, "position", "WR")
    press(page, "position", "DL")
    press(page, "position", "all")
    assert pressed(page, "position") == ["all"]
    press(page, "position", "WR")
    press(page, "position", "WR")
    assert pressed(page, "position") == ["all"]


def test_the_three_rows_hold_at_once_each_count_is_what_its_button_would_show_and_no_match_is_said(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert page.locator("#shown-count").text_content() == "7 of 7 players"
    press(page, "position", "WR")
    assert page.locator("#shown-count").text_content() == "2 of 7 players"
    press(page, "contract", "free_agents")
    assert page.locator("#shown-count").text_content() == "No player matches"
    count_qb = page.locator('#filter-buttons [data-row="position"] button[data-filter="QB"] .count').text_content()
    assert count_qb == "1", "a QB who is a free agent: the other two rows as they stand"
    press(page, "position", "WR")
    press(page, "contract", "all")
    assert page.locator("#shown-count").text_content() == "7 of 7 players"


def test_pressing_minors_sorts_by_seasons_with_the_rows_due_now_on_top(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick_league(page)
    press(page, "contract", "minors")
    assert league(page)[0] == ("T1", "s-103"), "due now on top"


def test_a_row_opens_and_closes_by_click_and_by_key_and_more_than_one_can_be_open(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    opener = card(page, "s-102").locator("button.open-row")
    assert opener.get_attribute("aria-expanded") == "false"
    assert "Robin Example" in opener.get_attribute("aria-label")
    assert opener.bounding_box()["height"] >= 44 and opener.bounding_box()["width"] >= 44
    opener.click()
    assert opener.get_attribute("aria-expanded") == "true"
    assert "Salary range at this position" in page.locator("tr.player-detail:not([hidden])").first.text_content()
    other = card(page, "s-103").locator("button.open-row")
    other.focus()
    page.keyboard.press("Enter")
    assert other.get_attribute("aria-expanded") == "true"
    assert page.locator("tr.player-detail:not([hidden])").count() == 2
    page.keyboard.press("Space")
    assert other.get_attribute("aria-expanded") == "false"
    opener.click()
    assert opener.get_attribute("aria-expanded") == "false"


def test_the_player_name_links_to_the_full_profile_with_noopener(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    link = card(page, "s-100").locator("a.name")
    assert link.get_attribute("href") == "https://www.fantrax.com/player/s-100/v744203wmmvjqzv6/pat-placeholder/fxt1"
    assert link.get_attribute("rel") == "noopener noreferrer"


def test_what_the_columns_mean_is_one_closed_section_and_the_question_marks_of_the_cards_are_gone(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert page.locator("details#columns").get_attribute("open") is None
    assert page.locator('button.help[data-help="label"], button.help[data-help="price"], button.help[data-help="bar"]').count() == 0
    page.locator("details#columns summary").click()
    assert "A regular-season game with a snap" in page.locator("#terms").text_content()


def test_at_390_pixels_the_page_does_not_scroll_sideways_the_table_does_and_each_button_is_44_high(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    page.set_viewport_size({"width": 390, "height": 844})
    card(page, "s-102").locator("button.open-row").click()
    assert page.evaluate(SIDEWAYS) <= 0
    frame = cards(page, "T1").locator(".table-frame")
    assert frame.evaluate("f => f.scrollWidth > f.clientWidth")
    assert page.locator("#filter-buttons").bounding_box()["height"] < 300, "three rows are not a third of the screen"
    assert page.evaluate(TOO_SMALL) == []
    name = card(page, "s-100").locator("td.player").bounding_box()
    frame.evaluate("f => { f.scrollLeft = 400; }")
    assert card(page, "s-100").locator("td.player").bounding_box()["x"] <= name["x"] + 1, "the name stays in view"
    assert page.locator("tr.player-detail:not([hidden]) .detail-body").bounding_box()["width"] <= 390
