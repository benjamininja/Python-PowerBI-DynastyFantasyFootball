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

from app_page_personas import READS, SHOWN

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
SETTLED = "#roles:not([hidden]), #no-role:not([hidden]), #read-error:not([hidden])"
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
    exp = int(time.time()) + 3600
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
    """A fresh browser context with the fake backend, and every request it makes."""
    context = browser.new_context()
    trace_dir = os.environ.get("BROWSER_TRACE_DIR")
    if trace_dir:
        context.tracing.start(screenshots=True, snapshots=True)
    backend = Backend()
    requested = []
    context.route(f"{BACKEND}/**", backend.handle)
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
    assert page.locator("#read-error").is_hidden()
    assert page.locator("#role-list li").all_text_contents() == SHOWN[person]
    assert page.locator("#no-role").is_visible() is (SHOWN[person] == [])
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
    assert page.locator("#role-list li").all_text_contents() != []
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
    assert page.locator("h1").text_content() == "GM Desk"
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
    assert first.locator("#role-list li").all_text_contents() == SHOWN["owner"]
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
    assert "did not finish" in page.locator("#signin-error").text_content()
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
    assert "verification email" in page.locator("#signin-error").text_content()
    assert urlparse(page.url).query == ""


def test_a_lost_session_with_no_sign_in_in_progress_shows_the_plain_sign_in(tab, site):
    context, _, _ = tab
    context.route(f"{BACKEND}/auth/v1/token**", lambda route: route.abort("connectionrefused"))
    expired = _session("owner")
    expired["expires_at"] = int(time.time()) - 3600
    stored = json.dumps(json.dumps(expired))
    page = context.new_page()
    page.add_init_script(script=(
        "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
        " sessionStorage.setItem('seeded', '1');"
        f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
    page.clock.install()
    page.goto(site)
    for _ in range(12):
        if page.locator(SIGNED_OUT).is_visible():
            break
        page.clock.run_for(10_000)
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signin-error").is_hidden()
    assert page.locator("#signed-in").is_hidden()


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
    assert page.locator("#roles").is_hidden() and page.locator("#no-role").is_hidden()
    assert page.locator("#who").text_content() == "Signed in"
    assert page.locator(".desk-tab-name").all_text_contents() == ["Overview", "Trade-Bud"]
    assert page.locator("#sign-out").is_visible()
