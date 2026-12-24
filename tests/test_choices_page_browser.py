"""The browser run of GM Desk's contract choices page, choices.html (#682; ADR-0025 decision 9).

The page is served from the frontend folder over http and run in Chromium with the
real, pinned supabase-js build from its CDN. Every request to the one backend goes
to the fake of app_page_choices, and the candidate file is answered with made-up
rows. A made-up session is put in the tab's sessionStorage, as test_app_page_browser
does. Marked `browser`: it skips where Chromium is not installed; CI runs it in the
app-browser job, where REQUIRE_BROWSER=1 makes that skip a failure.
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

from app_page_choices import (CANDIDATES, KEY, SEASON, UIDS, FakeBackend, choice_row, session, windows)

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")
expect = sync_api.expect

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
STORAGE_KEY = "mouserat-app-auth"
SETTLED = "#content:not([hidden]), #no-team:not([hidden]), #read-error:not([hidden])"
SIGNED_OUT = "#signed-out:not([hidden])"
OWN = '#teams [data-team="T1"]'


# supabase-js hands back an error from getSession only when a refresh of an expired
# session fails in a way worth retrying, and it retries for about half a minute. So a
# test that needs the library's getSession to fail puts its own in place, on the
# client the page makes, before the page's script runs.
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
    context.route("**/data/choices.json", lambda route: route.fulfill(status=200, json=CANDIDATES))

    def open_page(person, window_rows=None, choices=(), sharing=(), refuse=False, get_session=None):
        backend = FakeBackend(person, window_rows or windows(), choices, sharing, refuse)
        context.route(f"{BACKEND}/**", backend.handle)
        page = context.new_page()
        if get_session:
            page.add_init_script(script=_BREAK_GET_SESSION.replace("MODE", get_session))
        stored = json.dumps(json.dumps(session(person)))
        page.add_init_script(script=(
            "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
            " sessionStorage.setItem('seeded', '1');"
            f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
        page.goto(site + "choices.html")
        page.locator(SETTLED).first.wait_for()
        return page, backend

    yield context, open_page, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def row(page, scorer_id, scope=OWN):
    return page.locator(f'{scope} li.candidate[data-scorer="{scorer_id}"]')


def pressed(page, scorer_id):
    return [b.get_attribute("data-choice") for b in row(page, scorer_id).locator('button[aria-pressed="true"]').all()]


def test_an_owner_sees_his_candidates_with_prices_and_saved_choices(tab, site):
    context, open_page, requested = tab
    page, backend = open_page("owner", choices=[choice_row("T1", "s-100", "resign", "resign")])
    assert page.locator("h1").text_content() == "GM Desk: your contract choices"
    assert page.locator("#teams > section").count() == 1
    assert page.locator(f"{OWN} h2").text_content() == "Test Team One"
    assert row(page, "s-100").locator(".who").text_content() == "Pat Placeholder WR"
    assert row(page, "s-100").locator(".price").text_content() == "$5,250,000"
    assert row(page, "s-101").locator(".price").text_content() == "No price yet"
    assert row(page, "s-102").locator(".price").text_content() == "$1,500,000"
    assert pressed(page, "s-100") == ["resign"]
    assert pressed(page, "s-101") == [] and pressed(page, "s-102") == []
    assert "No choice saved yet." in row(page, "s-101").locator(".status").text_content()
    windows_text = page.locator("#window-list").text_content()
    assert "Re-sign window: Open until Feb 20, 2027" in windows_text and "ET." in windows_text
    assert "FA keep window: Open until Feb 20, 2027" in windows_text
    assert row(page, "s-100").locator("button").count() == 2
    assert all(b.is_enabled() for b in page.locator(f"{OWN} button").all())
    assert page.locator("#others-section").is_hidden() and page.locator("#no-team").is_hidden()
    assert page.locator("#teams").text_content().count("Test Team Two") == 0
    assert page.evaluate("localStorage.length") == 0 and context.cookies() == []
    page_origin = "{0.scheme}://{0.netloc}".format(urlparse(site))
    for url in requested:
        assert url == CDN_BUILD or url.startswith(page_origin + "/") or url.startswith(BACKEND + "/"), url
    assert backend.writes == []


def test_he_saves_a_choice_changes_it_and_toggles_sharing(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", choices=[choice_row("T1", "s-100", "resign", "resign")])
    owner = UIDS["owner"]

    row(page, "s-101").locator('button[data-choice="decline"]').click()
    row(page, "s-101").locator(".status.good").wait_for()
    assert pressed(page, "s-101") == ["decline"]
    row(page, "s-101").locator('button[data-choice="resign"]').click()
    expect(row(page, "s-101").locator('button[data-choice="resign"]')).to_have_attribute("aria-pressed", "true")
    row(page, "s-100").locator('button[data-choice="decline"]').click()
    expect(row(page, "s-100").locator('button[data-choice="decline"]')).to_have_attribute("aria-pressed", "true")
    row(page, "s-102").locator('button[data-choice="keep"]').click()
    row(page, "s-102").locator(".status.good").wait_for()

    writes = [(m, t, b) for m, t, b, _ in backend.writes]
    assert writes[0] == ("POST", "contract_choices", {
        "season_id": SEASON, "team_key": "T1", "scorer_id": "s-101", "choice_kind": "resign",
        "choice": "decline", "origin": "app", "changed_by": owner})
    assert writes[1] == ("PATCH", "contract_choices", {"choice": "resign", "origin": "app", "changed_by": owner})
    assert writes[2] == ("PATCH", "contract_choices", {"choice": "decline", "origin": "app", "changed_by": owner})
    assert writes[3][0] == "POST" and writes[3][2]["choice_kind"] == "fa_keep" and writes[3][2]["choice"] == "keep"
    assert backend.writes[1][3] == {"season_id": SEASON, "team_key": "T1", "scorer_id": "s-101", "choice_kind": "resign"}
    assert all(set(b) <= {*KEY, "choice", "origin", "changed_by"} for _, _, b in writes)

    box = page.locator(f"{OWN} .share input")
    assert box.is_checked() is False
    box.check()
    page.locator(f"{OWN} .share .status.good").wait_for()
    box.uncheck()
    expect(page.locator(f"{OWN} .share .status")).to_have_text("Not shared.")
    shares = [(m, t, b) for m, t, b, _ in backend.writes if t == "team_choice_sharing"]
    assert shares == [
        ("POST", "team_choice_sharing", {"season_id": SEASON, "team_key": "T1", "shared": True, "changed_by": owner}),
        ("PATCH", "team_choice_sharing", {"shared": False, "changed_by": owner}),
    ]

    page.reload()
    page.locator(SETTLED).first.wait_for()
    assert pressed(page, "s-100") == ["decline"] and pressed(page, "s-101") == ["resign"]
    assert pressed(page, "s-102") == ["keep"]
    assert page.locator(f"{OWN} .share input").is_checked() is False


def test_a_save_on_a_choice_another_tab_already_wrote_is_retried_as_an_update(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner")
    backend.choices.append(choice_row("T1", "s-101", "resign", "resign"))
    backend.sharing["T1"] = False

    row(page, "s-101").locator('button[data-choice="decline"]').click()
    expect(row(page, "s-101").locator(".status")).to_have_text("Saved.")
    assert pressed(page, "s-101") == ["decline"]
    assert [(m, t) for m, t, _, _ in backend.writes] == [("POST", "contract_choices"), ("PATCH", "contract_choices")]
    assert backend.writes[0][2]["choice"] == "decline" and backend.writes[1][2] == {
        "choice": "decline", "origin": "app", "changed_by": UIDS["owner"]}
    assert backend.writes[1][3] == {"season_id": SEASON, "team_key": "T1", "scorer_id": "s-101", "choice_kind": "resign"}
    assert backend.choices == [{**choice_row("T1", "s-101", "resign", "decline"), "origin": "app", "changed_by": UIDS["owner"]}]

    page.locator(f"{OWN} .share input").check()
    expect(page.locator(f"{OWN} .share .status")).to_have_text("Shared.")
    assert [(m, t) for m, t, _, _ in backend.writes[2:]] == [
        ("POST", "team_choice_sharing"), ("PATCH", "team_choice_sharing")]
    assert backend.writes[3][2] == {"shared": True, "changed_by": UIDS["owner"]}
    assert backend.sharing == {"T1": True}


@pytest.mark.parametrize("get_session", [RETURNS_AN_ERROR, REJECTS], ids=["returns-an-error", "rejects"])
def test_a_getsession_that_fails_shows_the_error_and_neither_loading_nor_sign_in(tab, site, get_session):
    _, open_page, requested = tab
    page, backend = open_page("owner", get_session=get_session)
    assert page.locator("#read-error").is_visible()
    assert page.locator("#loading").is_hidden() and page.locator("#content").is_hidden()
    assert "could not be read" in page.locator("#read-error").text_content()
    assert page.url == site + "choices.html"
    assert page.locator("button").count() == 0 and page.locator("li.candidate").count() == 0
    assert backend.calls == [] and backend.writes == []
    assert not any(url.endswith("app.html") for url in requested)


def test_outside_open_every_control_is_read_only(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", windows("passed", "final"), choices=[choice_row("T1", "s-100", "resign", "resign")])
    assert page.locator(f"{OWN} button").count() == 6
    assert all(b.is_disabled() for b in page.locator(f"{OWN} button").all())
    assert page.locator(f"{OWN} .share input").is_disabled()
    assert pressed(page, "s-100") == ["resign"]
    text = page.locator("#window-list").text_content()
    assert "Closed on Feb 20, 2027" in text and "Final. Choices are read only." in text
    assert backend.writes == []

    page2, backend2 = open_page("owner", windows("open", "none"))
    assert row(page2, "s-100").locator("button").first.is_enabled()
    assert all(b.is_disabled() for b in row(page2, "s-102").locator("button").all())
    assert "No deadline set yet." in page2.locator("#window-list").text_content()
    assert backend2.writes == []


def test_a_refused_write_shows_a_plain_message_and_saves_nothing(tab):
    _, open_page, _ = tab
    page, backend = open_page("owner", choices=[choice_row("T1", "s-100", "resign", "resign")], refuse=True)
    row(page, "s-101").locator('button[data-choice="resign"]').click()
    row(page, "s-101").locator(".status.bad").wait_for()
    assert "Not saved." in row(page, "s-101").locator(".status").text_content()
    assert pressed(page, "s-101") == []
    row(page, "s-100").locator('button[data-choice="decline"]').click()
    row(page, "s-100").locator(".status.bad").wait_for()
    assert pressed(page, "s-100") == ["resign"]
    page.locator(f"{OWN} .share input").check()
    page.locator(f"{OWN} .share .status.bad").wait_for()
    assert page.locator(f"{OWN} .share input").is_checked() is False
    assert [m for m, *_ in backend.writes] == ["POST", "PATCH", "POST"]
    assert backend.choices == [choice_row("T1", "s-100", "resign", "resign")]


def test_shared_choices_and_passed_deadlines_show_other_teams_read_only(tab):
    _, open_page, _ = tab
    others = [choice_row("T2", "s-200", "resign", "decline"), choice_row("T2", "s-201", "fa_keep", "keep"),
              choice_row("T3", "s-300", "resign", "resign")]
    page, _ = open_page("owner", choices=others, sharing=[("T2", True)])
    assert page.locator("#others-section").is_visible()
    assert page.locator("#others > section").count() == 1
    assert page.locator("#others h2").text_content() == "Test Team Two"
    assert row(page, "s-200", "#others").locator(".choice-shown").text_content() == "Decline"
    assert row(page, "s-201", "#others").locator(".choice-shown").text_content() == "Keep"
    assert page.locator("#others button").count() == 0 and page.locator("#others input").count() == 0

    after, _ = open_page("owner", windows("passed", "open"), choices=others)
    assert after.locator("#others > section").count() == 2
    assert row(after, "s-200", "#others").locator(".choice-shown").text_content() == "Decline"
    assert row(after, "s-201", "#others").locator(".choice-shown").text_content() == "Private"
    assert row(after, "s-300", '#others [data-team="T3"]').locator(".choice-shown").text_content() == "Re-sign"
    assert after.locator("#others button").count() == 0


def test_a_person_with_no_team_sees_no_team_and_no_control(tab):
    _, open_page, _ = tab
    page, backend = open_page("stranger", choices=[choice_row("T1", "s-100", "resign", "resign")], sharing=[("T1", True)])
    assert page.locator("#no-team").is_visible()
    assert page.locator("#content").is_hidden()
    assert page.locator("button").count() == 0 and page.locator("input").count() == 0
    assert page.locator("li.candidate").count() == 0
    assert "Pat Placeholder" not in page.locator("body").inner_text()
    assert backend.writes == []
    assert not any(path.endswith("/contract_choices") for _, path in backend.calls)


def test_a_person_with_no_session_is_sent_to_sign_in(tab, site):
    context, _, requested = tab
    page = context.new_page()
    page.goto(site + "choices.html")
    page.wait_for_url(site + "app.html")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signed-in").is_hidden()
    assert not any("/rest/v1/" in url for url in requested)
