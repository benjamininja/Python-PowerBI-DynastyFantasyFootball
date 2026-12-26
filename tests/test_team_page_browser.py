"""The browser run of GM Desk's team page, team.html (#867; ADR-0025 decision 9).

The page is served from the frontend folder over http and run in Chromium with the real,
pinned supabase-js build from its CDN. Every request to the one backend goes to the fake of
app_page_team, and the figures file is answered with made-up rows. A made-up session is put
in the tab's sessionStorage, as test_choices_page_browser does. Marked `browser`: it skips
where Chromium is not installed; CI runs it in the app-browser job, where REQUIRE_BROWSER=1
makes that skip a failure.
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

from app_page_team import DEAD_MONEY_LINE, DEAD_MONEY_UNKNOWN, NEXT, TEAM_CAP, THIS, FakeBackend, session

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
STORAGE_KEY = "mouserat-app-auth"
SETTLED = "#content:not([hidden]), #no-team:not([hidden]), #read-error:not([hidden])"
SIGNED_OUT = "#signed-out:not([hidden])"
FILE = "**/data/team_cap.json"
KEEP = object()
MISSING = object()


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

    def open_page(person, fail_teams=False, file_status=200, fail_session=False, day=KEEP):
        backend = FakeBackend(person, fail_teams)
        context.route(f"{BACKEND}/**", backend.handle)
        body = TEAM_CAP
        if day is MISSING:
            body = {key: value for key, value in TEAM_CAP.items() if key != "dead_money_as_of"}
        elif day is not KEEP:
            body = {**TEAM_CAP, "dead_money_as_of": day}
        context.route(FILE, lambda route: route.fulfill(status=file_status, json=body))
        page = context.new_page()
        stored = json.dumps(json.dumps(session(person)))
        page.add_init_script(script=(
            "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
            " sessionStorage.setItem('seeded', '1');"
            f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
        if fail_session:
            page.add_init_script(script=(
                "const realGetItem = Storage.prototype.getItem;"
                " Storage.prototype.getItem = function (key) {"
                f" if (key === {json.dumps(STORAGE_KEY)}) {{ throw new Error('the tab storage cannot be read'); }}"
                " return realGetItem.call(this, key); };"))
        page.goto(site + "team.html")
        page.locator(SETTLED).first.wait_for()
        return page, backend

    yield context, open_page, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def cell(page, team, row, season):
    return page.locator(f'[data-team="{team}"] tr[data-row="{row}"] td[data-season="{season}"]').text_content()


def drop(page, team, scorer_id):
    return page.locator(f'[data-team="{team}"] li.drop[data-scorer="{scorer_id}"]')


def test_an_owner_sees_his_two_seasons_and_every_charge_with_its_reason(tab, site):
    context, open_page, requested = tab
    page, backend = open_page("owner")
    assert page.locator("h1").text_content() == "GM Desk: your team's cap and dead money"
    assert page.locator("#teams > section").count() == 1
    assert page.locator('[data-team="T1"] h2').text_content() == "Test Team One"
    headers = page.locator('[data-team="T1"] thead th').all_text_contents()
    assert headers == ["", f"This season {THIS}", f"Next season {NEXT}"]
    assert cell(page, "T1", "original_cap", THIS) == "$100,000,000"
    assert cell(page, "T1", "charged_salary", THIS) == "$60,000,000"
    assert cell(page, "T1", "dead_money", THIS) == "$7,500,000"
    assert cell(page, "T1", "dead_money", NEXT) == "$6,000,000"
    assert cell(page, "T1", "cap_room", THIS) == "$32,500,000"
    assert cell(page, "T1", "cap_room", NEXT) == "$34,000,000"
    assert page.locator('[data-team="T1"] tr[data-row="reinvestment_cap"]').count() == 0

    assert cell(page, "T1", "ir_salary", THIS) == "$3,000,000" and cell(page, "T1", "ir_salary", NEXT) == "—"
    assert cell(page, "T1", "minors_salary", THIS) == "$1,250,000" and cell(page, "T1", "minors_salary", NEXT) == "—"
    assert "not counted" in page.locator('[data-team="T1"] tr[data-row="ir_salary"] td').first.text_content()
    assert "not counted" in page.locator('[data-team="T1"] tr[data-row="minors_salary"] td').first.text_content()

    day = page.locator('[data-team="T1"] .day').text_content()
    assert "Salaries from the roster read on Nov 22, 2026" in day and "ET" in day and "both seasons" in day
    assert page.locator('[data-team="T1"] .day').count() == 1

    assert page.locator('[data-team="T1"] li.drop').count() == 3
    first = drop(page, "T1", "s-100")
    assert first.locator(".who").text_content() == "Pat Placeholder WR"
    assert first.locator(".when-dropped").text_content() == "Dropped 2026-10-05. Contract 1st, salary $10,000,000."
    assert first.locator("li.charge").all_text_contents() == [
        f"{THIS}: 50% of salary, $5,000,000", f"{NEXT}: 40% of salary, $4,000,000"]
    assert first.locator(".assumed").count() == 0

    assert page.locator("#teams").text_content().count("Test Team Two") == 0
    assert "Uma Unnamed" not in page.locator("body").inner_text()
    assert page.locator("#no-team").is_hidden() and page.locator("#read-error").is_hidden()
    assert page.evaluate("localStorage.length") == 0 and context.cookies() == []
    page_origin = "{0.scheme}://{0.netloc}".format(urlparse(site))
    for url in requested:
        assert url == CDN_BUILD or url.startswith(page_origin + "/") or url.startswith(BACKEND + "/"), url
    assert [path for method, path in backend.calls if path.startswith("/rest/")] == ["/rest/v1/my_teams"]
    assert backend.writes == []


def test_a_drop_charged_in_one_season_shows_that_season_only_and_an_assumed_contract_says_so(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    one = drop(page, "T1", "s-101")
    assert one.locator("li.charge").all_text_contents() == [f"{THIS}: 50% of salary, $2,500,000"]
    assert one.locator('li.charge[data-season="%s"]' % NEXT).count() == 0
    assert one.locator(".assumed").count() == 0

    assumed = drop(page, "T1", "s-102")
    assert assumed.locator(".who").text_content() == "Unnamed player"
    assert assumed.locator(".assumed").text_content() == "Contract assumed: it was not read from a roster."
    assert assumed.locator("li.charge").all_text_contents() == [f"{NEXT}: 50% of salary, $2,000,000"]


def test_an_owner_with_two_teams_sees_both_and_a_team_with_no_charge_says_so(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    assert [t.get_attribute("data-team") for t in page.locator("#teams > section").all()] == ["T1", "T2"]
    assert "Uma Unnamed" not in page.locator("body").inner_text()
    assert page.locator('[data-team="T2"] li.drop').count() == 0
    assert page.locator('[data-team="T2"] .none').text_content() == "No dead money charges."
    assert page.locator('[data-team="T1"] .none').count() == 0

    assert cell(page, "T2", "reinvestment_cap", THIS) == "$2,500,000"
    assert cell(page, "T2", "reinvestment_cap", NEXT) == "$0"
    assert cell(page, "T2", "cap_room", THIS) == "-$5,000,000"
    assert cell(page, "T2", "cap_room", NEXT) == "-$1,250,000"
    assert "not recorded" in page.locator('[data-team="T2"] .day').text_content()
    assert "Nov 22, 2026" not in page.locator('[data-team="T2"] .day').text_content()
    assert backend.writes == []


def lines(page, team):
    return page.locator(f'[data-team="{team}"] .dead-money-day')


def test_each_owned_team_says_from_which_day_the_dead_money_is_under_its_cap_table_and_its_charges(tab):
    _, open_page, _ = tab
    page, backend = open_page("two")
    for key in ("T1", "T2"):
        assert lines(page, key).all_text_contents() == [DEAD_MONEY_LINE, DEAD_MONEY_LINE]
        assert [line.get_attribute("data-place") for line in lines(page, key).all()] == ["cap", "charges"]
    assert page.locator('[data-team="T1"] table + .day + .dead-money-day').count() == 1
    assert page.locator('[data-team="T1"] h3 + .dead-money-day').text_content() == DEAD_MONEY_LINE
    assert page.locator('[data-team="T2"] h3 + .dead-money-day + .none').text_content() == "No dead money charges."
    assert page.locator('[data-team="T3"]').count() == 0
    assert "Salaries from the roster read on Nov 22, 2026" in page.locator('[data-team="T1"] .day').text_content()
    assert backend.writes == []


def test_an_owner_of_one_team_sees_the_line_for_that_team_only(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner")
    assert page.locator(".dead-money-day").count() == 2
    assert lines(page, "T1").count() == 2 and lines(page, "T2").count() == 0


@pytest.mark.parametrize("day", [MISSING, None, "", "   ", "not a day", "2026-13-01", "2026-00-10", "2026-12-00",
                                 "2026-12-32", "2026-12-3", " 2026-12-03", "2026-12-03T15:30:00+00:00", 20261203, True, {}, []])
def test_a_missing_blank_or_unreadable_day_reads_unknown_never_a_guess(tab, day):
    _, open_page, _ = tab
    page, _ = open_page("two", day=day)
    for key in ("T1", "T2"):
        assert lines(page, key).all_text_contents() == [DEAD_MONEY_UNKNOWN, DEAD_MONEY_UNKNOWN]
    assert "2026" not in "".join(page.locator(".dead-money-day").all_text_contents())
    assert page.locator("#content").is_visible()


@pytest.mark.parametrize("day, text", [("2026-11-22", "Dead Money as of 22 Nov 2026"),
                                       ("2026-12-01", "Dead Money as of 1 Dec 2026"),
                                       ("2027-01-31", "Dead Money as of 31 Jan 2027")])
def test_the_day_is_written_as_the_file_holds_it(tab, day, text):
    _, open_page, _ = tab
    page, _ = open_page("owner", day=day)
    assert lines(page, "T1").all_text_contents() == [text, text]


def test_a_person_with_no_team_sees_no_team_and_no_figure(tab):
    _, open_page, requested = tab
    page, backend = open_page("stranger")
    assert page.locator("#no-team").is_visible()
    assert page.locator("#content").is_hidden()
    assert page.locator("table").count() == 0 and page.locator("li.drop").count() == 0
    assert "$" not in page.locator("body").inner_text()
    assert not any(url.endswith("/data/team_cap.json") for url in requested)
    assert backend.writes == []


def test_a_read_of_the_teams_that_fails_shows_as_failed_never_as_zero(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", fail_teams=True)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#content").is_hidden() and page.locator("#no-team").is_hidden()
    assert page.locator("table").count() == 0
    assert "$" not in page.locator("body").inner_text()
    assert backend.writes == []


def test_a_figures_file_that_fails_shows_as_failed_never_as_zero(tab):
    _, open_page, _ = tab
    page, _ = open_page("owner", file_status=500)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#content").is_hidden() and page.locator("#no-team").is_hidden()
    assert page.locator("table").count() == 0
    assert "$" not in page.locator("body").inner_text()


def test_a_session_that_cannot_be_read_shows_the_error_text_never_loading_or_sign_in(tab, site):
    _, open_page, requested = tab
    page, backend = open_page("owner", fail_session=True)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#loading").is_hidden() and page.locator("#content").is_hidden()
    assert page.locator("#no-team").is_hidden()
    assert page.url == site + "team.html"
    assert page.locator("table").count() == 0
    assert "$" not in page.locator("body").inner_text()
    assert backend.writes == []
    assert not any("/rest/v1/" in url for url in requested)
    assert not any(url.endswith("/data/team_cap.json") for url in requested)


def test_a_person_with_no_session_is_sent_to_sign_in(tab, site):
    context, _, requested = tab
    page = context.new_page()
    page.goto(site + "team.html")
    page.wait_for_url(site + "app.html")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signed-in").is_hidden()
    assert not any("/rest/v1/" in url for url in requested)
    assert not any(url.endswith("/data/team_cap.json") for url in requested)
