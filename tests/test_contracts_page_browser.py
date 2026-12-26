"""The browser run of GM Desk's Contracts page, contracts.html (#868, PR 1b-1; ADR-0025 decision 9).

The page is served from the frontend folder over http and run in Chromium with the real,
pinned supabase-js build from its CDN. Every request to the one backend goes to the fake of
app_page_contracts, and the contracts file is answered with made-up rows. A made-up session is
put in the tab's sessionStorage, as test_team_page_browser does. This page reads only, so every
test holds that the fake saw no write. Marked `browser`: it skips where Chromium is not
installed; CI runs it in the app-browser job, where REQUIRE_BROWSER=1 makes that skip a failure.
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

from app_page_contracts import CONTRACTS, DEAD_MONEY_LINE, UIDS, FakeBackend, choice_row, session, windows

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
                  file=None):
        backend = FakeBackend(person, windows() if window_rows is None else window_rows, choices, sharing, fail)
        context.route(f"{BACKEND}/**", backend.handle)
        body = CONTRACTS if file is None else file
        context.route("**/data/contracts.json", lambda route: route.fulfill(status=file_status, json=body))
        page = context.new_page()
        if get_session:
            page.add_init_script(script=_BREAK_GET_SESSION.replace("MODE", get_session))
        stored = json.dumps(json.dumps(session(person)))
        page.add_init_script(script=(
            "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
            " sessionStorage.setItem('seeded', '1');"
            f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
        page.goto(site + "contracts.html")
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
    return cards(page, team).locator(f'li.card[data-scorer="{scorer_id}"]')


def order(page, team):
    return [li.get_attribute("data-scorer") for li in cards(page, team).locator("li.card").all()]


def figure(page, team, key):
    return page.locator(f'.block[data-team="{team}"] [data-figure="{key}"] dd').text_content()


def cell(page, team, row, season):
    return page.locator(f'.team-overview[data-team="{team}"] tr[data-row="{row}"] td[data-season="{season}"]').text_content()


def window_text(page):
    return page.locator("#window-line .window-main").text_content().replace("\u202f", " ")


def pick(page, team):
    page.select_option("#picker", team)
    page.locator(f'.team-overview[data-team="{team}"]').wait_for()


def test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_due_cards(tab, site):
    context, open_page, requested = tab
    page, backend = open_page("owner")
    assert page.locator("h1").text_content() == "GM Desk"
    assert page.locator("#menu a").all_text_contents() == ["Contracts", "Trade-Bud"]
    assert page.locator("#menu a").first.get_attribute("aria-current") == "page"
    assert page.locator("#who").text_content() == "Signed in" and page.locator("#who").is_visible()
    assert page.locator("#sign-out").get_attribute("href") == "app.html"
    assert UIDS["owner"] not in page.locator("body").inner_text()
    assert page.input_value("#picker") == "mine"
    assert page.locator("#picker option").all_text_contents() == [
        "My teams", "Test Team One", "Test Team Three", "Test Team Two", "Test Team Four"]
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
        "choice_windows", "contract_choices", "my_teams", "team_choice_sharing"]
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
    title, shown = fa.locator(".choice-title").bounding_box(), fa.locator(".choice-shown").bounding_box()
    assert shown["x"] >= title["x"] + title["width"] + 2 or shown["y"] >= title["y"] + title["height"]
    assert fa.locator("button:not(.help)").count() == 0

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
    day = page.locator(".team-overview .day").text_content()
    assert "Salaries from the roster read on Nov 22, 2026" in day and "ET" in day
    assert page.locator(".team-overview .next-season").text_content() == (
        "Next season counts the contracts already set for it. A free agent counts there only once kept.")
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
    assert first.locator(".when-dropped").text_content() == "Dropped 2026-10-05. Contract 1st, salary $10,000,000."
    assert first.locator("li.charge").all_text_contents() == [
        f"{THIS}: 50% of salary, $5,000,000", f"{NEXT}: 40% of salary, $4,000,000"]
    assert details.locator('li.drop[data-scorer="s-102"] .assumed').text_content() == (
        "Contract assumed: it was not read from a roster.")
    assert details.locator('li.drop[data-scorer="s-102"] .who').text_content() == "Unnamed player"
    assert backend.writes == []


def test_a_team_with_no_drop_a_team_with_nothing_due_and_a_team_with_no_cap_each_say_so(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    pick(page, "T2")
    assert cell(page, "T2", "cap_room", THIS) == "-$5,000,000"
    assert cell(page, "T2", "reinvestment_cap", THIS) == "$2,500,000"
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
    assert page.locator("button").count() == 0 and page.locator("input").count() == 0
    assert page.locator("#picker").is_hidden() and page.locator("#picker option").count() == 0
    assert page.locator("li.card").count() == 0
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
    assert page.locator("li.card").count() == 0 and page.locator("button").count() == 0
    assert "$" not in page.locator("body").inner_text() and "Nothing is due" not in page.locator("body").inner_text()
    assert backend.writes == []


@pytest.mark.parametrize("broken", [{"season_id": None}, {"teams": "none"}, {"teams": [{"team_key": "T9", "team_name": "Other"}]}],
                         ids=["no-season", "teams-not-a-list", "none-of-mine"])
def test_a_file_the_page_cannot_use_shows_as_failed(tab, broken):
    _, open_page, _ = tab
    page, _ = open_page("owner", file={**CONTRACTS, **broken})
    assert page.locator("#read-error").is_visible() and page.locator("#content").is_hidden()
    assert page.locator("li.card").count() == 0


@pytest.mark.parametrize("get_session", [RETURNS_AN_ERROR, REJECTS], ids=["returns-an-error", "rejects"])
def test_a_getsession_that_fails_shows_the_error_and_neither_loading_nor_sign_in(tab, site, get_session):
    _, open_page, requested = tab
    page, backend = open_page("owner", get_session=get_session)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#loading").is_hidden() and page.locator("#content").is_hidden()
    assert page.url == site + "contracts.html"
    assert page.locator("li.card").count() == 0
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
    assert page.locator('li.card[data-scorer="s-102"]').first.bounding_box()["width"] <= 390


def test_nothing_the_page_does_writes_to_the_backend(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    for button in page.locator("button.help").all():
        button.click()
    for button in page.locator("button.show-rest").all():
        button.click()
    assert page.get_by_role("button", name=re.compile(r"^(Keep|Let go)$")).count() == 0
    page.locator('.block[data-team="T1"] button[data-see]').click()
    page.locator('.team-overview[data-team="T1"]').wait_for()
    for button in page.locator("button.help").all():
        button.click()
    page.locator("#dead-money summary").click()
    assert backend.writes == [] and {m for m, _ in backend.calls} == {"GET"}
    assert page.get_by_role("button", name=re.compile(r"^(Keep|Let go)$")).count() == 0
