"""The browser run of the signed-in shell page, app.html (#786; ADR-0026 decisions 7 and 8).

The page is served from this folder over http and run in Chromium with the real,
pinned supabase-js build from its CDN. Every request to the one backend goes to a
fake that answers the Auth and Data API calls the page makes, with the rows the
throwaway database gives each made-up person (app_page_personas, proved by
test_migrations_apply.py). A made-up session is put in the tab's sessionStorage;
no impersonation code is in the page. Marked `browser`: it skips where Chromium is
not installed. CI runs it in the app-browser job (#803), where REQUIRE_BROWSER=1
makes that skip a failure and BROWSER_TRACE_DIR keeps a Playwright trace per case.
"""
import base64
import json
import os
import re
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from app_page_overview import NOW, NOW_EPOCH, OVERVIEW, variant
from app_page_personas import READS

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
PAGE_URL = "https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/app.html"
STORAGE_KEY = "mouserat-app-auth"
UIDS = {person: f"00000000-0000-0000-0000-0000000007{n:02d}" for n, person in enumerate(READS, start=1)}
SIGNED_IN = "#signed-in:not([hidden])"
SIGNED_OUT = "#signed-out:not([hidden])"
SETTLED = "#reader-body h2, #read-error"
FOR_OWNERS = "As an owner: read every team, use Trade-Bud, and keep or let go your own pickups while that window is open."
FOR_COMMISSIONER = "As a commissioner: settle the review queue."
FOR_ADMIN = "As an app admin: settle the review queue."
NO_TEAM_TEXT = ("You are signed in, but your Discord account has no team and no role in this league. You can read "
                "the overview. Do you own a team? Ask a commissioner to link this Discord account to it. "
                "Check that you used the Discord account you gave the commissioner.")
SIGNIN_DID_NOT_FINISH = ("The sign-in did not finish. Try again. If you opened this page inside Discord, open it in "
                         "your phone's browser and sign in there. Also check that your Discord account has a "
                         "verified email.")
SIGNIN_UNVERIFIED = "Discord has not verified your email. Verify it in Discord's settings, then sign in again."
HEADINGS = {
    "commissioner": ["What you can do"], "app_admin": ["What you can do"],
    "owner": ["Your teams", "What you can do"], "no_role": ["You have no team here"],
}
SENTENCES = {
    "commissioner": [FOR_COMMISSIONER], "app_admin": [FOR_ADMIN], "owner": [FOR_OWNERS], "no_role": [],
}
REVIEW_TAB = '.desk-tab[href="review.html"]'
TRADE_TAB = '.desk-tab[href="trade.html"]'


class _Quiet(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".html": "text/html"}

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Quiet, directory=str(FRONTEND)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/app.html"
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


def _b64(data):
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


def _session(person):
    exp = max(int(time.time()), NOW_EPOCH) + 30 * 86400
    claims = {"sub": UIDS[person], "role": "authenticated", "aud": "authenticated", "exp": exp}
    token = f"{_b64({'alg': 'HS256', 'typ': 'JWT'})}.{_b64(claims)}.fake-{person}"
    user = {"id": UIDS[person], "aud": "authenticated", "role": "authenticated",
            "app_metadata": {"provider": "discord", "providers": ["discord"]}, "user_metadata": {},
            "created_at": "2026-11-29T00:00:00Z"}
    return {"access_token": token, "token_type": "bearer", "expires_in": 3600, "expires_at": exp,
            "refresh_token": f"refresh-{person}", "user": user}


class Backend:
    """The fake of the one backend: answers the page's calls and records them."""

    def __init__(self):
        self.calls = []

    def handle(self, route, request):
        url = urlparse(request.url)
        headers = request.headers
        cors = {"access-control-allow-origin": "*", "access-control-allow-methods": "GET, POST, OPTIONS",
                "access-control-allow-headers": headers.get("access-control-request-headers", "*"),
                "access-control-expose-headers": "*"}
        if request.method == "OPTIONS":
            return route.fulfill(status=204, headers=cors)
        self.calls.append((request.method, url.path, headers.get("authorization", ""), headers.get("accept-profile")))
        if url.path.startswith("/rest/v1/"):
            person = headers.get("authorization", "").rsplit(".", 1)[-1].removeprefix("fake-")
            view = url.path.rsplit("/", 1)[-1]
            if headers.get("accept-profile") != "app" or person not in READS or view not in READS[person]:
                return route.fulfill(status=406, headers=cors, json={"message": "not in the fake"})
            return route.fulfill(status=200, headers=cors, json=READS[person][view])
        if url.path == "/auth/v1/logout":
            return route.fulfill(status=204, headers=cors)
        if url.path == "/auth/v1/authorize":
            return route.fulfill(status=200, content_type="text/html", body="<p>the provider's page</p>")
        return route.fulfill(status=404, headers=cors, json={"message": "not in the fake"})


@pytest.fixture()
def tab(browser, request):
    """A fresh browser context with the fake backend, and every request it makes. The overview file
    is the made-up one; a test that changes it routes its own over this one. Every page the context
    opens starts on the fixed clock NOW, so no test depends on the day it runs; a test that needs
    another time sets its own."""
    context = browser.new_context(timezone_id=getattr(request, "param", None))
    open_plain = context.new_page

    def open_on_the_clock():
        page = open_plain()
        page.clock.set_fixed_time(NOW)
        return page

    context.new_page = open_on_the_clock
    trace_dir = os.environ.get("BROWSER_TRACE_DIR")
    if trace_dir:
        context.tracing.start(screenshots=True, snapshots=True)
    backend = Backend()
    requested = []
    context.route(f"{BACKEND}/**", backend.handle)
    context.route("**/data/overview.json", lambda route: route.fulfill(status=200, json=OVERVIEW))
    context.on("request", lambda r: requested.append(r.url))
    yield context, backend, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def _seed(page, person):
    stored = json.dumps(json.dumps(_session(person)))
    page.add_init_script(script=(
        "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
        " sessionStorage.setItem('seeded', '1');"
        f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))


def _hosts_are_the_page_the_build_and_the_backend(requested, site):
    page_origin = "{0.scheme}://{0.netloc}".format(urlparse(site))
    for url in requested:
        assert url == CDN_BUILD or url.startswith(page_origin + "/") or url.startswith(BACKEND + "/"), url


@pytest.mark.parametrize("person", list(READS))
def test_each_person_signed_in_sees_their_own_roles_and_nothing_more(tab, site, person):
    context, backend, requested = tab
    page = context.new_page()
    _seed(page, person)
    page.goto(site)
    page.wait_for_selector(SIGNED_IN)
    page.locator(SETTLED).first.wait_for()
    assert page.locator("#read-error").count() == 0
    assert page.locator("#reader-body h2").all_text_contents() == HEADINGS[person]
    assert page.locator("#can-do li").all_text_contents() == SENTENCES[person]
    assert page.locator("#reader-body p").all_text_contents() == ([NO_TEAM_TEXT] if person == "no_role" else [])
    assert page.locator("#signed-out").is_hidden()
    assert page.locator(REVIEW_TAB).is_visible() is (person in ("commissioner", "app_admin"))
    reads = sorted(path for method, path, _, _ in backend.calls if path.startswith("/rest/v1/"))
    assert reads == ["/rest/v1/my_roles", "/rest/v1/my_teams"]
    assert all(auth.endswith(f".fake-{person}") and profile == "app"
               for _, path, auth, profile in backend.calls if path.startswith("/rest/v1/"))
    _hosts_are_the_page_the_build_and_the_backend(requested, site)


def test_a_commissioner_of_another_league_does_not_see_the_review_link_and_the_link_names_the_page(tab, site, monkeypatch):
    context, backend, _ = tab
    monkeypatch.setitem(READS, "other_commissioner", {"my_teams": [], "my_roles": [{"role": "commissioner", "league_key": "other"}]})
    monkeypatch.setitem(UIDS, "other_commissioner", "00000000-0000-0000-0000-000000000799")
    page = context.new_page()
    _seed(page, "other_commissioner")
    page.goto(site)
    page.wait_for_selector(SIGNED_IN)
    page.locator(SETTLED).first.wait_for()
    assert page.locator("#other-roles li").all_text_contents() == ["Commissioner, other"]
    assert page.locator("#reader-body h2").all_text_contents() == ["You have no team here"]
    assert page.locator("#can-do").count() == 0
    assert page.locator(REVIEW_TAB).count() == 0

    admin = context.new_page()
    _seed(admin, "app_admin")
    admin.goto(site)
    admin.wait_for_selector(SIGNED_IN)
    admin.locator(SETTLED).first.wait_for()
    assert admin.locator(REVIEW_TAB).get_attribute("href") == "review.html"
    assert admin.locator(REVIEW_TAB).locator(".desk-tab-name").text_content() == "Review queue"


def _root(site):
    return site.rsplit("/", 1)[0] + "/"


def test_the_sites_root_lands_on_gm_desk(tab, site):
    context, _, requested = tab
    page = context.new_page()
    page.goto(_root(site))
    page.wait_for_url(site)
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("h1").text_content() == "Coming up"
    assert page.title() == "GM Desk"
    _hosts_are_the_page_the_build_and_the_backend(requested, site)


def test_the_trade_tools_entry_shows_signed_out_and_opens_the_trade_page_and_the_link_goes_back(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.goto(site)
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator(TRADE_TAB).is_visible()
    page.click(TRADE_TAB)
    page.wait_for_url(_root(site) + "trade.html")
    assert page.title() == "GM Desk: Trade-Bud"
    assert page.locator("h1").text_content() == "GM Desk: Trade-Bud"
    assert page.locator(".gm-desk a").text_content() == "Back to GM Desk"
    page.click(".gm-desk a")
    page.wait_for_url(site)
    page.wait_for_selector(SIGNED_OUT)


def test_the_trade_tools_entry_shows_signed_in_too_and_opens_the_trade_page_with_no_sign_in(tab, site):
    context, backend, _ = tab
    page = context.new_page()
    _seed(page, "owner")
    page.goto(site)
    page.wait_for_selector(SIGNED_IN)
    page.locator(SETTLED).first.wait_for()
    assert page.locator(TRADE_TAB).is_visible()
    calls = len(backend.calls)
    page.click(TRADE_TAB)
    page.wait_for_url(_root(site) + "trade.html")
    assert page.locator("h1").text_content() == "GM Desk: Trade-Bud"
    assert len(backend.calls) == calls, "the trade page asks the backend for nothing"


def test_the_session_does_not_outlive_the_tab(tab, site):
    context, _, requested = tab
    first = context.new_page()
    _seed(first, "owner")
    first.goto(site)
    first.locator(SETTLED).first.wait_for()
    assert first.locator("#reader-body h2").all_text_contents() == HEADINGS["owner"]
    assert first.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)}) !== null")
    assert first.evaluate("localStorage.length") == 0
    assert context.cookies() == []
    first.close()

    second = context.new_page()
    second.goto(site)
    second.wait_for_selector(SIGNED_OUT)
    assert second.locator("#signed-in").is_hidden()
    assert second.evaluate("sessionStorage.length") == 0
    assert second.evaluate("localStorage.length") == 0
    _hosts_are_the_page_the_build_and_the_backend(requested, site)


def test_sign_out_ends_the_session_in_the_tab(tab, site):
    context, backend, requested = tab
    page = context.new_page()
    _seed(page, "commissioner")
    page.goto(site)
    page.locator(SETTLED).first.wait_for()
    page.click("#sign-out")
    page.wait_for_selector(SIGNED_OUT)
    assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)})") is None
    assert any(method == "POST" and path == "/auth/v1/logout" for method, path, _, _ in backend.calls)
    assert any("scope=local" in url for url in requested if "/auth/v1/logout" in url)


def test_back_from_the_provider_leaves_sign_in_usable(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.goto(site)
    page.wait_for_selector(SIGNED_OUT)
    with page.expect_request(lambda r: r.url.startswith(f"{BACKEND}/auth/v1/authorize")):
        page.click("#sign-in")
    page.go_back()
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#sign-in").is_enabled()


def test_a_callback_whose_code_cannot_be_exchanged_says_the_sign_in_did_not_finish(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.goto(f"{site}?code=made-up-code")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signin-error").text_content() == SIGNIN_DID_NOT_FINISH
    assert urlparse(page.url).query == ""


def test_sign_in_goes_to_discord_with_pkce_and_comes_back_to_the_ruled_address(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.goto(site)
    page.wait_for_selector(SIGNED_OUT)
    with page.expect_request(lambda r: r.url.startswith(f"{BACKEND}/auth/v1/authorize")) as asked:
        page.click("#sign-in")
    query = parse_qs(urlparse(asked.value.url).query)
    assert query["provider"] == ["discord"]
    assert query["redirect_to"] == [PAGE_URL]
    assert query["code_challenge"][0] and query["code_challenge_method"][0].lower() == "s256"
    page.go_back()
    page.wait_for_selector(SIGNED_OUT)
    assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY + '-code-verifier')}) !== null")
    assert page.evaluate("localStorage.length") == 0


def test_an_unverified_discord_email_is_told_to_verify_and_the_address_is_cleaned(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.goto(f"{site}?error=server_error&error_code=provider_email_needs_verification"
              "&error_description=made-up")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signin-error").text_content() == SIGNIN_UNVERIFIED
    assert urlparse(page.url).query == ""


def test_a_session_that_could_not_be_checked_with_no_sign_in_in_progress_shows_the_visitors_page_and_the_banners_words(tab, site):
    context, _, _ = tab
    context.route(f"{BACKEND}/auth/v1/token**", lambda route: route.abort("connectionrefused"))
    expired = _session("owner")
    expired["expires_at"] = NOW_EPOCH - 3600
    stored = json.dumps(json.dumps(expired))
    page = context.new_page()
    page.add_init_script(script=(
        "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
        " sessionStorage.setItem('seeded', '1');"
        f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
    page.clock.install(time=NOW)
    page.goto(site)
    for _ in range(12):
        if page.locator(SIGNED_OUT).is_visible():
            break
        page.clock.run_for(10_000)
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signin-error").is_hidden()
    assert page.locator("#signed-in").is_hidden()
    side = page.locator(".desk-side")
    side.get_by_text("Your sign-in could not be checked. Reload the page.").wait_for()
    assert page.locator("#sign-out").text_content() == "Sign out"
    assert page.locator("#sign-in").count() == 0


def test_a_library_that_does_not_load_says_so_and_the_banner_still_shows_the_tabs_open_to_everyone(tab, site):
    context, _, _ = tab
    context.route(CDN_BUILD, lambda route: route.abort())
    page = context.new_page()
    page.goto(site)
    page.locator("#loading p", has_text="The sign-in library did not load. Reload the page to try again.").wait_for()
    assert page.locator("#signed-out").is_hidden() and page.locator("#signed-in").is_hidden()
    assert page.locator(".desk-tab-name").all_text_contents() == ["Overview", "Trade-Bud"]
    assert page.locator(".desk-logo img").is_visible()
    assert page.locator("#sign-in").count() == 0 and page.locator("#sign-out").count() == 0


def test_roles_that_cannot_be_read_say_so_and_the_banner_says_only_signed_in(tab, site, monkeypatch):
    context, backend, _ = tab
    monkeypatch.setitem(READS, "unread", {"my_teams": [{"team_key": "T"}]})
    monkeypatch.setitem(UIDS, "unread", "00000000-0000-0000-0000-000000000798")
    page = context.new_page()
    _seed(page, "unread")
    page.goto(site)
    page.wait_for_selector(SIGNED_IN)
    page.locator("#read-error:not([hidden])").wait_for()
    assert page.locator("#read-error").text_content() == "Your roles could not be read. Try again later."
    assert page.locator("#reader-body").inner_text() == "Your roles could not be read. Try again later."
    page.locator("#league-table tbody tr").first.wait_for()
    page.locator("#coming-list li").first.wait_for()
    assert page.locator("#league").is_visible() and page.locator("#coming-list").is_visible()
    assert page.locator("#who").text_content() == "Signed in"
    assert page.locator(".desk-tab-name").all_text_contents() == ["Overview", "Trade-Bud"]
    assert page.locator("#sign-out").is_visible()


# --- the overview (#999, PR 2) ------------------------------------------------------------------------

BYLAWS = "https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/blob/main/docs/league/BYLAWS-2026-27.md"
FANTRAX = "https://www.fantrax.com/fantasy/league/v744203wmmvjqzv6/home"
SEC_4, SEC_12, SEC_13 = (f"{BYLAWS}#sec-4--scoring--matchups", f"{BYLAWS}#sec-12--player-contracts--re-signs",
                         f"{BYLAWS}#sec-13--postseason--lotto")
PEOPLE = {
    "owner_t3": {"my_teams": [{"team_key": "T3"}], "my_roles": []},
    "owner_commissioner": {"my_teams": [{"team_key": "T1"}], "my_roles": [{"role": "commissioner", "league_key": "football"}]},
    "owner_two": {"my_teams": [{"team_key": "T1"}, {"team_key": "T4"}], "my_roles": []},
}
LINES = """() => [...document.querySelectorAll('#coming-list li')].map((li) => ({
  day: li.querySelector('.day').textContent, distance: li.querySelector('.distance').textContent,
  title: li.querySelector('.title').firstChild.textContent,
  mark: (li.querySelector('.title .mark') || {}).textContent || null,
  sentence: (li.querySelector('.sentence') || {}).textContent || null,
  links: [...li.querySelectorAll('.links a')].map((a) => [a.textContent, a.getAttribute('href')]),
}))"""
ROWS = """() => [...document.querySelectorAll('#league-table tbody tr')].map((tr) => ({
  team: tr.dataset.team, name: tr.querySelector('.team-name').textContent,
  link: (tr.querySelector('.team-name a') || {}).href || null,
  extremes: (tr.querySelector('.extremes') || {}).textContent || null,
  cells: [...tr.querySelectorAll('td:not(.team)')].map((td) => td.textContent),
}))"""


@pytest.fixture()
def people(monkeypatch):
    for n, (name, reads) in enumerate(PEOPLE.items(), start=1):
        monkeypatch.setitem(READS, name, reads)
        monkeypatch.setitem(UIDS, name, f"00000000-0000-0000-0000-0000000008{n:02d}")


def open_page(tab, site, person=None, file=OVERVIEW, status=200, now=NOW, size=None):
    context, _, _ = tab
    context.route("**/data/overview.json", lambda route: route.fulfill(status=status, json=file))
    page = context.new_page()
    if size:
        page.set_viewport_size(size)
    page.clock.set_fixed_time(now)
    if person:
        _seed(page, person)
    page.goto(site)
    page.locator("#coming-loading").wait_for(state="hidden")
    page.locator("#loading").wait_for(state="hidden")
    return page


def lines(page):
    return page.evaluate(LINES)


def rows(page):
    return page.evaluate(ROWS)


def order(page):
    return [r["team"] for r in rows(page)]


def sort_by(page, heading):
    page.locator("#league-table th button", has_text=re.compile(f"^{re.escape(heading)}")).click()


def test_a_visitor_sees_the_dates_and_the_table_and_the_backend_is_asked_for_nothing(tab, site):
    _, backend, requested = tab
    page = open_page(tab, site)
    assert page.locator("h1").text_content() == "Coming up"
    assert [l["title"] for l in lines(page)] == [
        "Week 16 starts", "The keep choices close", "Keep choices become final", "The season's last results",
        "The S27 season starts"]
    assert [(l["day"], l["distance"]) for l in lines(page)] == [
        ("Dec 30", "tomorrow"), ("Dec 30", "tomorrow"), ("Jan 2", "in 4 days"), ("Jan 12", "in 14 days"),
        ("Mar 1", "in 9 weeks")]
    assert len(rows(page)) == 6
    assert backend.calls == []
    assert page.locator("#signed-out").is_visible() and page.locator("#signed-in").is_hidden()
    _hosts_are_the_page_the_build_and_the_backend(requested, site)
    assert [u for u in requested if u.endswith("/data/overview.json")] != []


def test_the_visitors_panel_names_contracts_and_the_sign_in_lasts_for_the_tab_only(tab, site):
    page = open_page(tab, site)
    panel = page.locator("#signed-out")
    assert panel.locator("h2").text_content() == "For league members"
    assert panel.locator("strong").text_content() == "Contracts"
    assert "Every roster with its contracts, cap room and Dead Money. Owners keep or let go their pickups there." in panel.inner_text()
    assert "The sign-in lasts for this tab only. Closing the tab signs you out." in panel.inner_text()
    assert panel.locator("a").count() == 0 and page.locator("#signin-error").is_hidden()


def test_a_past_date_is_gone_the_nearest_stands_first_and_one_lineup_shows(tab, site):
    page = open_page(tab, site)
    titles = [l["title"] for l in lines(page)]
    assert not any("week 15" in t.lower() or "week 17" in t.lower() for t in titles)
    assert sum(t.startswith("Week") for t in titles) == 1
    later = open_page(tab, site, now="2026-12-31T02:00:00Z")
    assert [l["title"] for l in lines(later)][:3] == ["The keep choices close", "Keep choices become final", "Week 17 starts"]
    assert [l["day"] for l in lines(later)][:3] == ["Dec 30", "Jan 2", "Jan 6"]


def test_a_visitor_and_an_owner_read_different_words_and_links(tab, site, people):
    visitor = lines(open_page(tab, site))
    owner = lines(open_page(tab, site, person="owner_t3"))
    assert [l["title"] for l in owner][:2] == ["Set your lineup for week 16", "Keep or let go your free agent pickups"]
    assert [l["mark"] for l in owner] == ["You", "You", None, None, None]
    assert [l["mark"] for l in visitor] == [None] * 5
    assert owner[0]["sentence"] == "Week 16 starts Wednesday at 8:15 PM ET." and visitor[0]["sentence"] is None
    assert owner[0]["links"] == [["Open in Fantrax", FANTRAX], ["Bylaws Sec. 13", SEC_13]]
    assert visitor[0]["links"] == [["Bylaws Sec. 13", SEC_13]]
    assert owner[1]["links"] == [["Open Contracts", "contracts.html"], ["Bylaws Sec. 12", SEC_12]]
    assert visitor[1]["links"] == [["Bylaws Sec. 12", SEC_12]]
    assert [l["sentence"] for l in visitor][1:] == [
        "Choices are private until then.", "After that no choice changes.",
        "Champion, runner-up and the lotto balls are known. Every ball is in the draw for the draft order.",
        "Contracts move up a year, and kept pickups go on an X contract."]
    assert [l["title"] for l in owner][2:] == [l["title"] for l in visitor][2:]
    assert visitor[-1]["links"] == [["Bylaws Sec. 12", SEC_12]]
    assert visitor[3]["links"] == [["Bylaws Sec. 13", SEC_13]]


def test_the_last_lineup_reads_its_own_words_for_an_owner_and_a_visitor(tab, site, people):
    now = "2027-01-04T12:00:00Z"
    owner = lines(open_page(tab, site, person="owner_t3", now=now))[0]
    visitor = lines(open_page(tab, site, now=now))[0]
    assert (owner["title"], owner["mark"]) == ("Set your last lineup", "You")
    assert owner["sentence"] == "Week 17 starts Wednesday at 8:15 PM ET."
    assert visitor["title"] == "Week 17 starts"
    assert visitor["sentence"] == "The last lineups of the season: the MEGA Bowl and the Lotto Grand Finale."


def test_a_lineup_before_the_playoffs_points_at_section_4_and_a_playoff_one_at_section_13(tab, site):
    changed = variant(coming_up=[{**f, "playoff": False} if f["kind"] == "lineup" else f for f in OVERVIEW["coming_up"]])
    assert lines(open_page(tab, site, file=changed))[0]["links"] == [["Bylaws Sec. 4", SEC_4]]
    assert lines(open_page(tab, site))[0]["links"] == [["Bylaws Sec. 13", SEC_13]]


def test_a_commissioner_sees_the_two_lines_of_moves_first_and_a_visitor_does_not(tab, site, people):
    commissioner = lines(open_page(tab, site, person="owner_commissioner"))
    assert [l["title"] for l in commissioner][:3] == [
        "3 contracts to move from Minor to 1st", "1 contract to move back to Minor", "Set your lineup for week 16"]
    for line in commissioner[:2]:
        assert (line["day"], line["distance"], line["mark"]) == ("Now", "due", "Commissioners")
        assert line["sentence"] == "The commissioners make these moves in Fantrax."
        assert line["links"] == [["See the players", "contracts.html"], ["Open in Fantrax", FANTRAX]]
    assert len(commissioner) == 6 and commissioner[-1]["title"] == "The season's last results"
    assert not any("move" in l["title"] for l in lines(open_page(tab, site)))
    assert not any("move" in l["title"] for l in lines(open_page(tab, site, person="owner_t3")))
    without_team = lines(open_page(tab, site, person="commissioner"))
    assert without_team[0]["links"] == [["Open in Fantrax", FANTRAX]]
    zero = variant(moves_due=[{**m, "count": 0} for m in OVERVIEW["moves_due"]])
    assert not any("move" in l["title"] for l in lines(open_page(tab, site, person="commissioner", file=zero)))


@pytest.mark.parametrize("tab", ["Pacific/Honolulu", "Pacific/Auckland"], indirect=True)
def test_a_plain_day_prints_the_same_day_in_every_time_zone(tab, site):
    changed = variant(coming_up=[{"kind": "season_start", "at": "2026-12-30", "week": None, "last": None, "playoff": None},
                                 {"kind": "season_start", "at": "2027-03-01", "week": None, "last": None, "playoff": None}])
    page = open_page(tab, site, file=changed)
    assert [(l["day"], l["distance"]) for l in lines(page)] == [("Dec 30", "tomorrow"), ("Mar 1", "in 9 weeks")]
    assert [l["day"] for l in lines(open_page(tab, site))][0] == "Dec 30"


def test_with_no_date_left_the_panel_says_so(tab, site):
    page = open_page(tab, site, file=variant(coming_up=[]))
    assert page.locator("#coming-empty").text_content() == "No date is set yet."
    assert page.locator("#coming-list").is_hidden()


def test_a_team_in_the_panel_of_an_owner_links_to_its_contracts_with_its_cap_room_and_its_line(tab, site, people):
    page = open_page(tab, site, person="owner_two")
    page.locator("#teams-list li").first.wait_for()
    items = page.locator("#teams-list li")
    assert items.count() == 2
    assert items.nth(0).locator("a").get_attribute("href") == "contracts.html#T1"
    assert items.nth(0).locator("a").text_content() == "Alpha"
    assert items.nth(0).locator(".team-room").text_content() == "Cap room $30.0M"
    assert items.nth(0).locator(".team-line").text_content() == "Highest QB (2nd), lowest DL (6th)"
    assert items.nth(1).locator("a").get_attribute("href") == "contracts.html#T4"


def _in_conferences(letters, **changes):
    """The made-up overview with each team's conference letter set as {team: letter}, the rest as it was."""
    return variant(teams=[{**t, "conference": letters.get(t["team_key"], t["conference"]), **changes.get(t["team_key"], {})}
                          for t in OVERVIEW["teams"]])


# A is before B whatever the names are: T4 and T6 are in A, so they come before the four of B.
LEAGUE_ORDER = ["T4", "T6", "T1", "T2", "T3", "T5"]
CONFERENCES = {"T1": "B", "T2": "B", "T3": "B", "T4": "A", "T5": "B", "T6": "A"}


def test_your_teams_and_the_table_stand_in_the_league_order_conference_then_name(tab, site, monkeypatch):
    context, _, _ = tab
    monkeypatch.setitem(READS, "owner_of_three", {"my_teams": [{"team_key": k} for k in ("T3", "T6", "T1")], "my_roles": []})
    monkeypatch.setitem(UIDS, "owner_of_three", "00000000-0000-0000-0000-000000000797")
    context.route("**/data/overview.json", lambda route: route.fulfill(status=200, json=_in_conferences(CONFERENCES)))
    page = context.new_page()
    _seed(page, "owner_of_three")
    page.goto(site)
    page.locator("#teams-list a").first.wait_for()
    assert [li.get_attribute("data-team") for li in page.locator("#teams-list li").all()] == ["T6", "T1", "T3"]
    assert order(page) == LEAGUE_ORDER
    sort_by(page, "Team")
    assert order(page) == LEAGUE_ORDER[::-1], "the second way is the reverse of the one order"


def test_a_tie_in_any_column_and_a_missing_value_fall_back_to_the_league_order(tab, site):
    equal = {"T1": {"cap_room": 10_000_000}, "T4": {"cap_room": 10_000_000}, "T6": {"cap_room": 10_000_000}}
    page = open_page(tab, site, file=_in_conferences(CONFERENCES, **equal))
    sort_by(page, "Cap room")
    assert order(page) == ["T2", "T3", "T4", "T6", "T1", "T5"], "the tie of three goes by the league order, T5 has no figure"
    sort_by(page, "Cap room")
    assert order(page) == ["T4", "T6", "T1", "T3", "T2", "T5"], "a missing value is last both ways, a tie by the one order"


def test_where_the_overview_could_not_be_read_the_own_teams_stand_by_team_key(tab, site, monkeypatch):
    context, _, _ = tab
    monkeypatch.setitem(READS, "owner_of_three", {"my_teams": [{"team_key": k} for k in ("T3", "T6", "T1")], "my_roles": []})
    monkeypatch.setitem(UIDS, "owner_of_three", "00000000-0000-0000-0000-000000000797")
    context.route("**/data/overview.json", lambda route: route.fulfill(status=500, json={}))
    page = context.new_page()
    _seed(page, "owner_of_three")
    page.goto(site)
    page.locator("#teams-list a").first.wait_for()
    assert [li.get_attribute("data-team") for li in page.locator("#teams-list li").all()] == ["T1", "T3", "T6"]
    assert page.locator("#teams-list li").first.locator("a").text_content() == "T1", "no name without the file"


def test_the_league_table_opens_on_all_teams_contract_players_and_the_team_name(tab, site):
    page = open_page(tab, site)
    assert page.locator("#rank-line").text_content() == (
        "League rank at each position, 1st to 6th, by average player value. Shaded: the top third.")
    assert page.locator("#conference-buttons button").all_text_contents() == ["All teams", "North", "South"]
    assert page.locator("#conference-buttons button[aria-pressed=true]").all_text_contents() == ["All teams"]
    assert page.locator("#set-contract").get_attribute("aria-pressed") == "true"
    assert page.locator("#set-note").text_content() == "Free agent pickups are left out of the ranks and the age."
    assert [h.replace("▲", "").replace("▼", "") for h in page.locator("#league-table th").all_text_contents()] == [
        "Team", "Cap room", "Age", "Activity", "Pieces out / in", "QB", "RB", "WR", "TE", "DL", "LB", "DB"]
    assert order(page) == ["T1", "T2", "T3", "T4", "T5", "T6"]
    assert page.locator('th[data-key="team"]').get_attribute("aria-sort") == "ascending"
    assert page.locator('th[data-key="cap"]').get_attribute("aria-sort") == "none"
    first = rows(page)[0]
    assert first["cells"] == ["$30.0M", "24.0", "Active", "4 / 1", "2", "2", "4", "5", "6", "6", "3"]
    assert first["link"] is None and first["name"] == "Alpha"


def test_the_filter_of_players_changes_the_ranks_and_the_age_and_not_the_cap_room_or_the_pieces(tab, site):
    page = open_page(tab, site)
    before = rows(page)[0]["cells"]
    page.click("#set-all")
    after = rows(page)[0]["cells"]
    assert page.locator("#set-all").get_attribute("aria-pressed") == "true"
    assert page.locator("#set-note").text_content() == "Free agent pickups count in the ranks and the age."
    assert (after[0], after[2], after[3]) == (before[0], before[2], before[3])
    assert after[1] == "26.0" and after[4:] == ["5", "5", "3", "2", "1", "1", "4"]
    page.click("#set-contract")
    assert rows(page)[0]["cells"] == before


def test_the_filter_of_teams_hides_rows_and_a_rank_stays_the_rank_in_the_whole_league(tab, site):
    page = open_page(tab, site)
    page.click('#conference-buttons button:has-text("South")')
    assert order(page) == ["T4", "T5", "T6"]
    assert rows(page)[0]["cells"][4] == "4"
    assert page.locator("#conference-buttons button[aria-pressed=true]").all_text_contents() == ["South"]
    page.click('#conference-buttons button:has-text("All teams")')
    assert len(rows(page)) == 6


SORTS = {
    "Cap room": (["T1", "T2", "T3", "T4", "T6", "T5"], ["T6", "T4", "T3", "T2", "T1", "T5"]),
    "Age": (["T1", "T2", "T3", "T4", "T5", "T6"], ["T6", "T5", "T4", "T3", "T2", "T1"]),
    "Activity": (["T1", "T2", "T3", "T6", "T4", "T5"], ["T5", "T4", "T6", "T3", "T2", "T1"]),
    "Pieces out / in": (["T1", "T6", "T2", "T4", "T5", "T3"], ["T3", "T2", "T4", "T5", "T1", "T6"]),
    "QB": (["T2", "T1", "T3", "T4", "T5", "T6"], ["T6", "T5", "T4", "T3", "T1", "T2"]),
    "TE": (["T2", "T3", "T4", "T1", "T5", "T6"], ["T5", "T1", "T4", "T3", "T2", "T6"]),
    "Team": (["T6", "T5", "T4", "T3", "T2", "T1"], ["T1", "T2", "T3", "T4", "T5", "T6"]),
}


@pytest.mark.parametrize("heading", list(SORTS))
def test_each_heading_sorts_both_ways_with_a_missing_value_last_and_ties_by_name(tab, site, heading):
    page = open_page(tab, site)
    first, second = SORTS[heading]
    key = page.locator("#league-table th", has=page.locator("button", has_text=re.compile(f"^{re.escape(heading)}")))
    highest_first = heading in ("Cap room", "Activity", "Pieces out / in", "Team")
    sort_by(page, heading)
    assert order(page) == first
    assert key.get_attribute("aria-sort") == ("descending" if highest_first else "ascending")
    assert key.locator(".arrow").text_content() == ("▼" if highest_first else "▲")
    sort_by(page, heading)
    assert order(page) == second
    assert key.get_attribute("aria-sort") == ("ascending" if highest_first else "descending")


def test_a_rank_in_the_top_third_is_bold_and_tinted_by_its_side_and_by_top_third_alone(tab, site):
    changed = variant(teams=[
        {**t, "sets": {**t["sets"], "contract": {**t["sets"]["contract"], "positions": {
            **t["sets"]["contract"]["positions"],
            "QB": {**t["sets"]["contract"]["positions"]["QB"], "top_third": t["team_key"] == "T6"}}}}}
        if t["team_key"] in ("T1", "T2", "T6") else t for t in OVERVIEW["teams"]])
    page = open_page(tab, site, file=changed)
    paint = "(e) => { const s = getComputedStyle(e); return [s.backgroundColor, s.fontWeight]; }"
    qb = {team: page.locator(f'tr[data-team="{team}"] td[data-position="QB"]') for team in ("T1", "T2", "T3", "T6")}
    assert qb["T6"].evaluate(paint) == ["rgb(74, 60, 26)", "700"]
    assert qb["T1"].evaluate(paint)[0] != "rgb(74, 60, 26)" and qb["T2"].evaluate(paint)[0] != "rgb(74, 60, 26)"
    assert qb["T1"].evaluate(paint)[1] == "400"
    dl = page.locator('tr[data-team="T4"] td[data-position="DL"]')
    assert dl.evaluate(paint) == ["rgb(38, 54, 95)", "700"]
    assert page.locator('tr[data-team="T4"] td[data-position="RB"]').evaluate(paint)[0] != "rgb(38, 54, 95)"


def test_every_shaded_rank_stands_under_its_own_heading_in_a_row_with_several(tab, site):
    page = open_page(tab, site)
    got = page.evaluate("""() => {
      const heads = Object.fromEntries([...document.querySelectorAll('#league-table thead th')]
        .map((th) => [th.dataset.key, th.getBoundingClientRect().left]));
      const out = [];
      for (const tr of document.querySelectorAll('#league-table tbody tr')) {
        const shaded = [...tr.querySelectorAll('td.rank.top')];
        for (const td of shaded) {
          out.push({team: tr.dataset.team, shaded: shaded.length, position: td.dataset.position,
                    display: getComputedStyle(td).display,
                    off: td.getBoundingClientRect().left - heads['pos:' + td.dataset.position]});
        }
      }
      return out;
    }""")
    assert max(g["shaded"] for g in got) >= 3
    assert all(g["display"] == "table-cell" and abs(g["off"]) < 1 for g in got), [g for g in got if abs(g["off"]) >= 1]


def test_a_position_with_no_values_shows_a_dash_and_no_tint(tab, site):
    page = open_page(tab, site)
    cell = page.locator('tr[data-team="T6"] td[data-position="TE"]')
    assert cell.text_content() == "–"
    assert "top" not in cell.get_attribute("class")


def test_the_line_under_a_name_takes_the_first_position_of_the_file_on_a_tie(tab, site):
    got = {r["team"]: r["extremes"] for r in rows(open_page(tab, site))}
    assert got["T1"] == "Highest QB (2nd), lowest DL (6th)"
    assert got["T2"] == "Highest QB (1st), lowest DB (6th)"
    assert got["T6"] == "Highest DL (3rd), lowest QB (6th)"


def test_an_owner_has_a_link_on_every_name_and_yours_on_his_own_and_a_visitor_has_none(tab, site, people):
    page = open_page(tab, site, person="owner_t3")
    got = {r["team"]: r for r in rows(page)}
    assert got["T3"]["name"] == "Charlie (yours)" and got["T1"]["name"] == "Alpha"
    assert got["T1"]["link"].endswith("/contracts.html#T1") and got["T3"]["link"].endswith("/contracts.html#T3")
    assert page.locator("#league-table td.team a").count() == 6
    visitor = open_page(tab, site)
    assert visitor.locator("#league-table td.team a").count() == 0
    assert "(yours)" not in visitor.locator("#league-table tbody").inner_text()


def test_a_team_link_opens_the_contracts_page_on_that_team(tab, site, people):
    page = open_page(tab, site, person="owner_t3")
    page.locator('tr[data-team="T5"] td.team a').click()
    page.wait_for_url(re.compile(r"/contracts\.html#T5$"))


def test_money_reads_in_millions_with_one_decimal_and_a_missing_figure_says_so(tab, site):
    got = {r["team"]: r["cells"][0] for r in rows(open_page(tab, site))}
    assert got == {"T1": "$30.0M", "T2": "$25.5M", "T3": "$20.0M", "T4": "$15.3M", "T5": "Not available", "T6": "-$1.2M"}


def test_a_null_age_reads_not_available_and_sorts_last(tab, site):
    teams = [{**t, "sets": {**t["sets"], "contract": {**t["sets"]["contract"], "age": None}}} if t["team_key"] == "T1" else t
             for t in OVERVIEW["teams"]]
    page = open_page(tab, site, file=variant(teams=teams))
    assert rows(page)[0]["cells"][1] == "Not available"
    sort_by(page, "Age")
    assert order(page)[-1] == "T1"
    sort_by(page, "Age")
    assert order(page)[-1] == "T1"


def test_the_closed_line_opens_the_five_texts_and_the_dates(tab, site):
    page = open_page(tab, site)
    assert page.locator("#columns").get_attribute("open") is None
    assert page.locator("#columns summary").text_content() == "What the columns mean"
    page.click("#columns summary")
    assert page.locator("#terms dt").all_text_contents() == ["Cap room", "League rank", "Age", "Activity", "Pieces out / in"]
    assert page.locator("#terms dd").nth(1).text_content() == (
        "Teams are ranked at each position by the average value of the players counted, on a scale of 0 to 100. "
        "The values are those of Trade-Bud's balanced setting.")
    assert page.locator("#dates-line").text_content() == (
        "Rosters: Dec 20, 2026, 10:00 AM ET. Dead Money, activity and pieces: Nov 22, 2026. "
        "Player values: the week to Dec 31, 2026.")
    unknown = variant(roster_captured_at=None, dead_money_as_of=None, values_week=None)
    assert open_page(tab, site, file=unknown).locator("#dates-line").text_content() == (
        "Rosters: unknown. Dead Money, activity and pieces: unknown. Player values: unknown.")


def test_the_footer_credits_the_player_values(tab, site):
    text = open_page(tab, site).locator("footer.source-credit").inner_text()
    assert "Data: nflverse (CC BY 4.0), DraftSharks and DynastySharks, Fantrax." in text
    assert "How we use these sites' data: data-use page." in text


def test_loading_shows_until_the_file_is_read(tab, site):
    context, _, _ = tab
    held = []
    context.route("**/data/overview.json", lambda route: held.append(route))
    page = context.new_page()
    page.clock.set_fixed_time(NOW)
    page.goto(site)
    page.locator("#coming-loading").wait_for()
    assert page.locator("#coming-loading").text_content() == "Loading…"
    assert page.locator("#league").is_hidden()


def test_an_owners_team_list_says_loading_until_the_file_is_read_and_shows_no_key_and_no_cap_room(tab, site, people):
    context, _, _ = tab
    held = []
    context.route("**/data/overview.json", lambda route: held.append(route))
    page = context.new_page()
    page.clock.set_fixed_time(NOW)
    _seed(page, "owner_t3")
    page.goto(site)
    page.locator("#teams-list").wait_for()
    items = page.locator("#teams-list li")
    assert items.all_text_contents() == ["Loading…"]
    assert page.locator("#teams-list a").count() == 0
    assert "T3" not in page.locator("#reader-body").inner_text() and "Cap room" not in page.locator("#reader-body").inner_text()
    held[0].fulfill(status=200, json=OVERVIEW)
    page.locator("#teams-list .team-room").wait_for()
    assert page.locator("#teams-list li").count() == 1
    assert page.locator("#teams-list a").get_attribute("href") == "contracts.html#T3"
    assert "Loading" not in page.locator("#reader-body").inner_text()


def test_the_message_of_a_sign_in_that_did_not_finish_stays_when_the_file_arrives_after_it(tab, site):
    context, _, _ = tab
    held = []
    context.route("**/data/overview.json", lambda route: held.append(route))
    page = context.new_page()
    page.clock.set_fixed_time(NOW)
    page.goto(site)
    page.wait_for_selector(SIGNED_OUT)
    page.evaluate("document.dispatchEvent(new CustomEvent('desk:signin-failed'))")
    assert page.locator("#signin-error").text_content() == SIGNIN_DID_NOT_FINISH
    held[0].fulfill(status=200, json=OVERVIEW)
    page.locator("#league-table tbody tr").first.wait_for()
    assert page.locator("#signin-error").is_visible()
    assert page.locator("#signin-error").text_content() == SIGNIN_DID_NOT_FINISH


def test_a_failed_read_of_the_file_says_so_and_the_panel_of_the_reader_still_works(tab, site, people):
    page = open_page(tab, site, file={}, status=500)
    assert page.locator("#overview-error").text_content() == "The overview could not be read. Try again later."
    assert page.locator("#league").is_hidden() and page.locator("#coming-list").is_hidden()
    assert page.locator("#signed-out").is_visible()
    owner = open_page(tab, site, person="owner_t3", status=500, file={})
    owner.locator(SETTLED).first.wait_for()
    assert owner.locator("#reader-body h2").all_text_contents() == ["Your teams", "What you can do"]
    assert owner.locator("#teams-list li").text_content().endswith("Cap room Not available")


def test_a_file_that_is_not_the_overview_counts_as_a_failed_read(tab, site):
    page = open_page(tab, site, file={"teams": "no"})
    assert page.locator("#overview-error").is_visible()


@pytest.mark.parametrize("person", [None, "owner_commissioner"])
def test_at_390_pixels_nothing_scrolls_sideways_and_every_button_is_44_pixels_high(tab, site, people, person):
    page = open_page(tab, site, person=person, size={"width": 390, "height": 800})
    page.click("#set-all")
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    heights = page.evaluate("[...document.querySelectorAll('button')].filter((b) => b.offsetParent !== null)"
                            ".map((b) => b.getBoundingClientRect().height)")
    assert len(heights) > 10 and min(heights) >= 44
    frame = page.locator("#table-frame")
    assert frame.evaluate("(e) => e.scrollWidth > e.clientWidth")
    assert page.locator("#league-table td.team").first.evaluate("(e) => getComputedStyle(e).position") == "sticky"
    page.click("#columns summary")
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


def test_at_390_pixels_the_longest_sign_in_message_does_not_scroll_the_page_sideways(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.set_viewport_size({"width": 390, "height": 800})
    page.goto(f"{site}?code=made-up-code")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signin-error").text_content() == SIGNIN_DID_NOT_FINISH
    assert page.locator("#signin-error").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


def test_the_dates_and_the_table_show_while_the_roles_are_still_being_read(tab, site, people):
    context, _, _ = tab
    context.route(f"{BACKEND}/rest/v1/**", lambda route: None)
    page = context.new_page()
    _seed(page, "owner_t3")
    page.goto(site)
    page.locator("#coming-list li").first.wait_for()
    page.locator("#league-table tbody tr").first.wait_for()
    assert page.locator("#loading").is_visible()
    assert page.locator("#signed-out").is_hidden() and page.locator("#signed-in").is_hidden()


def test_a_click_on_the_players_filter_keeps_the_message_of_a_sign_in_that_did_not_finish(tab, site):
    context, _, _ = tab
    page = context.new_page()
    page.goto(f"{site}?code=made-up-code")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signin-error").text_content() == SIGNIN_DID_NOT_FINISH
    page.locator("#league-table tbody tr").first.wait_for()
    page.click("#set-all")
    assert page.locator("#signed-out").is_visible()
    assert page.locator("#signin-error").text_content() == SIGNIN_DID_NOT_FINISH


def test_a_click_on_the_players_filter_keeps_the_line_of_a_library_that_did_not_load(tab, site):
    context, _, _ = tab
    context.route(CDN_BUILD, lambda route: route.abort())
    page = context.new_page()
    page.goto(site)
    line = "The sign-in library did not load. Reload the page to try again."
    page.locator("#loading p", has_text=line).wait_for()
    page.locator("#league-table tbody tr").first.wait_for()
    page.click("#set-all")
    assert page.locator("#loading p").text_content() == line
    assert page.locator("#signed-out").is_hidden() and page.locator("#signed-in").is_hidden()


def test_a_cap_room_that_rounds_to_nothing_reads_with_no_minus_sign(tab, site):
    teams = [{**t, "cap_room": -30_000} if t["team_key"] == "T6" else t for t in OVERVIEW["teams"]]
    got = {r["team"]: r["cells"][0] for r in rows(open_page(tab, site, file=variant(teams=teams)))}
    assert got["T6"] == "$0.0M"


def test_the_page_keeps_nothing_between_visits_and_writes_nothing_to_the_backend(tab, site, people):
    context, backend, _ = tab
    page = open_page(tab, site, person="owner_t3")
    page.click("#set-all")
    sort_by(page, "Age")
    assert page.evaluate("localStorage.length") == 0
    assert all(method in ("GET", "POST") for method, *_ in backend.calls)
    assert all(path.startswith("/rest/v1/my_") or path.startswith("/auth/") for _, path, *_ in backend.calls)
    assert not any(method == "POST" and path.startswith("/rest/v1/") for method, path, *_ in backend.calls)
