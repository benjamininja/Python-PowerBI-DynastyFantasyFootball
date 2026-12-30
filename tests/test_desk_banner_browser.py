"""The browser run of GM Desk's one banner, on the three signed-in pages (#1065).

desk.js draws the banner into each page's empty header. These cases run it on
app.html, contracts.html and review.html in Chromium with the real, pinned
supabase-js build, against one small fake of the one backend. The made-up people
are those of app_page_personas plus the ones the banner needs: a visitor, a guest,
an owner and commissioner, a commissioner with no team and a commissioner of
another league. All ids and teams are made up. Marked `browser`: it skips where
Chromium is not installed; CI runs it in the app-browser job, where
REQUIRE_BROWSER=1 makes that skip a failure.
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
from urllib.parse import urlparse

import pytest

from app_page_personas import READS

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
STORAGE_KEY = "mouserat-app-auth"
PAGES = ("app.html", "contracts.html", "review.html")
OPEN = ["Overview", "Trade-Bud"]
CONTRACTS = "Contracts"
REVIEW = "Review queue"
ORDER = ["Overview", "Contracts", "Trade-Bud", "Review queue"]
NAMES = {"app.html": "Overview", "contracts.html": "Contracts", "trade.html": "Trade-Bud", "review.html": "Review queue"}

PEOPLE = {
    "visitor": {"session": False, "teams": [], "roles": [], "who": None},
    "guest": {"session": True, "teams": [], "roles": [], "who": "Signed in as a guest"},
    "owner": {"session": True, "teams": [{"team_key": "T"}], "roles": [], "who": "Signed in as an owner"},
    "owner_and_commissioner": {
        "session": True, "teams": [{"team_key": "T"}],
        "roles": [{"role": "commissioner", "league_key": "football"}],
        "who": "Signed in as an owner and commissioner"},
    "owner_commissioner_and_admin": {
        "session": True, "teams": [{"team_key": "T"}],
        "roles": [{"role": "commissioner", "league_key": "football"}, {"role": "app_admin", "league_key": "*"}],
        "who": "Signed in as an owner, commissioner and app admin"},
    "commissioner_no_team": {
        "session": True, "teams": [], "roles": [{"role": "commissioner", "league_key": "football"}],
        "who": "Signed in as a commissioner"},
    "app_admin": {
        "session": True, "teams": [], "roles": [{"role": "app_admin", "league_key": "*"}],
        "who": "Signed in as an app admin"},
    "commissioner_of_another_league": {
        "session": True, "teams": [], "roles": [{"role": "commissioner", "league_key": "other"}],
        "who": "Signed in as a commissioner"},
}


def _tabs(person):
    spec = PEOPLE[person]
    shown = {"Overview", "Trade-Bud"}
    if spec["teams"]:
        shown.add(CONTRACTS)
    if any(r["role"] == "app_admin" or (r["role"] == "commissioner" and r["league_key"] == "football")
           for r in spec["roles"]):
        shown.add(REVIEW)
    return [name for name in ORDER if name in shown]


def _openable(person):
    if not PEOPLE[person]["session"]:
        return ["app.html"]
    shown = _tabs(person)
    return [page for page in PAGES if NAMES[page] in shown]


class _Quiet(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".html": "text/html"}

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Quiet, directory=str(FRONTEND)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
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
    uid = "00000000-0000-0000-0000-0000000009" + f"{abs(hash(person)) % 100:02d}"
    exp = int(time.time()) + 3600
    claims = {"sub": uid, "role": "authenticated", "aud": "authenticated", "exp": exp}
    token = f"{_b64({'alg': 'HS256', 'typ': 'JWT'})}.{_b64(claims)}.fake-{person}"
    user = {"id": uid, "aud": "authenticated", "role": "authenticated",
            "app_metadata": {"provider": "discord", "providers": ["discord"]}, "user_metadata": {},
            "created_at": "2026-11-29T00:00:00Z"}
    return {"access_token": token, "token_type": "bearer", "expires_in": 3600, "expires_at": exp,
            "refresh_token": f"refresh-{person}", "user": user}


class Backend:
    """The fake of the one backend: my_teams and my_roles from PEOPLE, every other view empty."""

    def __init__(self, person, fail=(), hold=()):
        self.spec = PEOPLE[person]
        self.fail = set(fail)
        self.hold = set(hold)
        self.held = []
        self.calls = []

    def answer(self, route, view):
        cors = {"access-control-allow-origin": "*", "access-control-allow-methods": "GET, POST, OPTIONS",
                "access-control-allow-headers": "*", "access-control-expose-headers": "*"}
        if view in self.fail:
            return route.fulfill(status=500, headers=cors, json={"message": "the read failed"})
        rows = {"my_teams": self.spec["teams"], "my_roles": self.spec["roles"]}.get(view, [])
        return route.fulfill(status=200, headers=cors, json=rows)

    def handle(self, route, request):
        url = urlparse(request.url)
        cors = {"access-control-allow-origin": "*", "access-control-allow-methods": "GET, POST, OPTIONS",
                "access-control-allow-headers": request.headers.get("access-control-request-headers", "*"),
                "access-control-expose-headers": "*"}
        if request.method == "OPTIONS":
            return route.fulfill(status=204, headers=cors)
        self.calls.append(url.path)
        if url.path.startswith("/rest/v1/"):
            view = url.path.rsplit("/", 1)[-1]
            if view in self.hold:
                self.held.append((route, view))
                return None
            return self.answer(route, view)
        if url.path == "/auth/v1/logout":
            return route.fulfill(status=204, headers=cors)
        return route.fulfill(status=404, headers=cors, json={"message": "not in the fake"})

    def release(self):
        for route, view in self.held:
            self.answer(route, view)
        self.held = []


@pytest.fixture()
def tab(browser, request):
    context = browser.new_context()
    trace_dir = os.environ.get("BROWSER_TRACE_DIR")
    if trace_dir:
        context.tracing.start(screenshots=True, snapshots=True)
    yield context
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def _open(context, site, person, page_name, **fake):
    backend = Backend(person, **fake)
    context.route(f"{BACKEND}/**", backend.handle)
    page = context.new_page()
    if PEOPLE[person]["session"]:
        stored = json.dumps(json.dumps(_session(person)))
        page.add_init_script(script=(
            "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
            " sessionStorage.setItem('seeded', '1');"
            f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
    page.goto(f"{site}/{page_name}")
    return page, backend


def _settle(page, person, fail=False):
    if PEOPLE[person]["session"]:
        page.wait_for_selector("#who")
    else:
        page.wait_for_selector("#sign-in")


def _tab_names(page):
    return page.locator(".desk-tab .desk-tab-name").all_text_contents()


def _marked(page):
    return page.locator('.desk-tab[aria-current="page"] .desk-tab-name').all_text_contents()


@pytest.mark.parametrize("person", list(PEOPLE))
def test_each_person_sees_their_tabs_and_their_words_and_the_marked_tab_on_each_page_they_can_open(tab, site, person):
    for page_name in _openable(person):
        page, _ = _open(tab, site, person, page_name)
        _settle(page, person)
        assert page.locator("#desk-head nav").get_attribute("aria-label") == "Pages"
        assert _tab_names(page) == _tabs(person)
        want = [NAMES[page_name]] if NAMES[page_name] in _tabs(person) else []
        assert _marked(page) == want, (person, page_name)
        who = PEOPLE[person]["who"]
        if who is None:
            assert page.locator("#sign-in").text_content() == "Sign in with Discord"
            assert page.locator("#who, #sign-out").count() == 0
        else:
            assert page.locator("#who").text_content() == who
            assert page.locator("#sign-out").text_content() == "Sign out"
            assert page.locator("#sign-in").count() == 0
        assert page.locator("img[alt=\"Mr. PigSkin's DEAD MONEY\"]").count() == 1
        assert page.locator(".desk-title").text_content() == "GM Desk"
        page.close()


def test_the_review_page_is_the_one_a_commissioner_of_another_league_has_no_tab_for(tab, site):
    page, _ = _open(tab, site, "commissioner_of_another_league", "app.html")
    _settle(page, "commissioner_of_another_league")
    assert page.locator('.desk-tab[href="review.html"]').count() == 0
    assert page.locator('.desk-tab[href="contracts.html"]').count() == 0


@pytest.mark.parametrize("page_name", PAGES)
def test_sign_out_ends_the_session_on_each_page_and_going_back_shows_no_signed_in_page(tab, site, page_name):
    person = "owner_commissioner_and_admin"
    page, backend = _open(tab, site, person, "app.html")
    _settle(page, person)
    if page_name != "app.html":
        page.locator(f'.desk-tab[href="{page_name}"]').click()
        page.wait_for_url(f"{site}/{page_name}")
        page.wait_for_selector("#who")
    page.locator("#sign-out").click()
    page.wait_for_url(f"{site}/app.html")
    page.wait_for_selector("#sign-in")
    assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)})") is None
    assert page.locator("#who, #sign-out").count() == 0
    assert "/auth/v1/logout" in backend.calls
    page.go_back()
    page.wait_for_load_state()
    if page.url.startswith(site):
        page.wait_for_selector(".desk-tab")
        assert page.locator("#who, #sign-out").count() == 0
        assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)})") is None
    page.goto(f"{site}/{page_name}")
    page.wait_for_selector("#sign-in")
    assert page.locator("#who, #sign-out").count() == 0
    assert _tab_names(page) == OPEN


@pytest.mark.parametrize("page_name", PAGES)
def test_while_the_session_is_read_no_sign_in_button_shows_and_the_open_tabs_are_already_there(tab, site, page_name):
    person = "owner_and_commissioner"
    page, backend = _open(tab, site, person, page_name, hold=("my_teams",))
    page.wait_for_selector(".desk-tab")
    page.wait_for_selector(".desk-logo img")
    assert _tab_names(page)[:1] == ["Overview"] and "Trade-Bud" in _tab_names(page)
    deadline = time.time() + 3
    while not backend.held and time.time() < deadline:
        page.wait_for_timeout(50)
    assert backend.held
    assert page.locator("#sign-in").count() == 0
    assert page.locator(".desk-side").text_content().strip() == ""
    backend.release()
    page.wait_for_selector("#who")
    assert page.locator("#who").text_content() == PEOPLE[person]["who"]
    assert page.locator("#sign-in").count() == 0


@pytest.mark.parametrize("failing", [("my_roles",), ("my_teams",), ("my_roles", "my_teams")])
@pytest.mark.parametrize("page_name", PAGES)
def test_a_failed_read_shows_only_the_tabs_open_to_everyone_and_the_words_signed_in(tab, site, page_name, failing):
    page, _ = _open(tab, site, "owner_commissioner_and_admin", page_name, fail=failing)
    page.wait_for_selector("#who")
    assert page.locator("#who").text_content() == "Signed in"
    assert _tab_names(page) == OPEN
    assert page.locator("#sign-out").is_visible()


@pytest.mark.parametrize("person, page_name", [("visitor", "app.html")]
                         + [("owner_commissioner_and_admin", page) for page in PAGES])
def test_at_390_pixels_no_page_scrolls_sideways_and_every_tab_and_button_is_44_pixels_high(browser, site, person, page_name):
    context = browser.new_context(viewport={"width": 390, "height": 844})
    try:
        page, _ = _open(context, site, person, page_name)
        _settle(page, person)
        page.wait_for_timeout(300)
        wide = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        assert wide <= 0, wide
        small = page.evaluate(
            "[...document.querySelectorAll('.desk-tab, .desk-portal, button')]"
            ".filter(e => e.getClientRects().length > 0)"
            ".map(e => [e.className || e.id || e.textContent.trim(), e.getBoundingClientRect().height])"
            ".filter(([, h]) => h < 44)")
        assert small == [], small
    finally:
        context.close()


PORTAL = "https://spunkyllama.github.io/hod-decision-engine/"
SIGNED_IN = "owner_commissioner_and_admin"


def _answer_the_portal(context, site):
    """The test answers the portal's address itself, with one small page that links back to app.html."""
    hits = []

    def answer(route, request):
        hits.append(request.url)
        route.fulfill(status=200, content_type="text/html",
                      body=f'<!DOCTYPE html><title>portal</title><a id="back" href="{site}/app.html">GM Desk</a>')

    context.route("https://spunkyllama.github.io/**", answer)
    return hits


@pytest.mark.parametrize("person, page_name", [("visitor", "app.html")]
                         + [(who, page) for who in ("owner_and_commissioner", SIGNED_IN) for page in PAGES])
def test_the_link_back_to_the_three_leagues_shows_first_at_the_left_above_the_logo_for_everyone(tab, site, person, page_name):
    hits = _answer_the_portal(tab, site)
    page, _ = _open(tab, site, person, page_name)
    _settle(page, person)
    link = page.locator(".desk-portal")
    assert link.count() == 1
    assert page.evaluate("document.querySelector('#desk-head .desk-inner').firstElementChild.className") == "desk-portal"
    assert link.get_attribute("href") == PORTAL
    assert link.get_attribute("target") is None
    assert link.text_content() == "\u2190All leagues"
    assert link.locator("span.desk-portal-arrow").get_attribute("aria-hidden") == "true"
    assert link.locator("span:not([aria-hidden])").text_content() == "All leagues"
    assert page.get_by_role("link", name="All leagues", exact=True).count() == 1
    box, logo, inner = link.bounding_box(), page.locator(".desk-logo").bounding_box(), page.locator(".desk-inner").bounding_box()
    assert box["y"] + box["height"] <= logo["y"] + 0.5
    assert abs(box["x"] - inner["x"]) <= 13
    assert hits == []


@pytest.mark.parametrize("page_name", PAGES)
def test_a_click_opens_the_portal_in_the_same_tab_and_the_way_back_keeps_the_sign_in(tab, site, page_name):
    hits = _answer_the_portal(tab, site)
    page, _ = _open(tab, site, SIGNED_IN, page_name)
    _settle(page, SIGNED_IN)
    assert hits == [], "no request goes to the portal before the click"
    page.locator(".desk-portal").click()
    page.wait_for_url(PORTAL)
    assert len(tab.pages) == 1
    assert len(hits) == 1
    page.go_back()
    page.wait_for_url(f"{site}/{page_name}")
    page.wait_for_selector("#who")
    assert page.locator("#who").text_content() == PEOPLE[SIGNED_IN]["who"]
    assert page.locator("#sign-in").count() == 0
    page.locator(".desk-portal").click()
    page.wait_for_url(PORTAL)
    page.locator("#back").click()
    page.wait_for_url(f"{site}/app.html")
    page.wait_for_selector("#who")
    assert page.locator("#who").text_content() == PEOPLE[SIGNED_IN]["who"]
    assert page.locator("#sign-in").count() == 0
    assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)})") is not None
    assert len(tab.pages) == 1


def test_a_visitor_sees_the_link_back_to_the_three_leagues_and_a_click_and_the_way_back_leave_him_signed_out(tab, site):
    hits = _answer_the_portal(tab, site)
    page, _ = _open(tab, site, "visitor", "app.html")
    _settle(page, "visitor")
    assert hits == []
    page.locator(".desk-portal").click()
    page.wait_for_url(PORTAL)
    page.locator("#back").click()
    page.wait_for_url(f"{site}/app.html")
    page.wait_for_selector("#sign-in")
    assert page.locator("#who").count() == 0


UNCHECKED = "Your sign-in could not be checked. Reload the page."


def _open_unchecked(context, site, page_name):
    """A stored session whose token has run out and a refresh call that is aborted: the library cannot
    say whether the session still stands. The clock runs the library's retries of the refresh."""
    backend = Backend("visitor")
    context.route(f"{BACKEND}/**", backend.handle)
    context.route(f"{BACKEND}/auth/v1/token**", lambda route: route.abort("connectionrefused"))
    now = int(time.time())
    expired = _session("owner")
    expired["expires_at"] = now - 3600
    stored = json.dumps(json.dumps(expired))
    page = context.new_page()
    page.add_init_script(script=(
        "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
        " sessionStorage.setItem('seeded', '1');"
        f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
    page.clock.install(time=now * 1000)
    page.goto(f"{site}/{page_name}")
    _run_the_clock_until(page, lambda: page.locator(".desk-side", has_text=UNCHECKED).count() > 0)
    return page, backend


def _run_the_clock_until(page, done):
    for _ in range(40):
        if done():
            return
        page.clock.run_for(5_000)
        page.wait_for_timeout(100)
    assert done()


@pytest.mark.parametrize("page_name", PAGES)
def test_a_session_that_could_not_be_checked_says_so_with_sign_out_and_no_sign_in(tab, site, page_name):
    page, _ = _open_unchecked(tab, site, page_name)
    assert page.locator(".desk-side").text_content().strip() == f"{UNCHECKED}Sign out"
    assert page.locator("#sign-out").text_content() == "Sign out"
    assert page.locator("#sign-in").count() == 0 and page.locator("#who").count() == 0
    assert _tab_names(page) == OPEN
    assert page.url == f"{site}/{page_name}"
    if page_name == "app.html":
        page.locator("#signed-out:not([hidden])").wait_for()
        assert page.locator("#signed-in").is_hidden()
        assert page.locator("#signin-error").is_hidden()
    else:
        page.locator("#read-error:not([hidden])").wait_for()
        assert page.locator("#content").count() == 0 or page.locator("#content").is_hidden()


@pytest.mark.parametrize("page_name", PAGES)
def test_sign_out_in_that_state_ends_on_the_front_page_with_nothing_stored(tab, site, page_name):
    page, _ = _open_unchecked(tab, site, page_name)
    assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)})") is not None
    page.locator("#sign-out").click()
    _run_the_clock_until(page, lambda: page.url == f"{site}/app.html" and page.locator("#sign-in").count() == 1)
    assert page.evaluate(f"sessionStorage.getItem({json.dumps(STORAGE_KEY)})") is None
    assert page.locator("#sign-out").count() == 0


@pytest.mark.parametrize("page_name", PAGES)
def test_a_page_with_nothing_stored_behaves_as_for_a_visitor(tab, site, page_name):
    backend = Backend("visitor")
    tab.route(f"{BACKEND}/**", backend.handle)
    page = tab.new_page()
    page.goto(f"{site}/{page_name}")
    page.wait_for_url(f"{site}/app.html")
    page.wait_for_selector("#sign-in")
    assert page.locator(".desk-side").text_content().strip() == "Sign in with Discord"
    assert page.locator("#sign-out").count() == 0 and _tab_names(page) == OPEN


def _team(key, name=None, conference="A"):
    return {"team_key": key, "team_name": name, "conference": conference}


def test_the_league_order_is_the_conference_then_the_name_then_the_key_with_none_last(tab, site):
    page, _ = _open(tab, site, "visitor", "app.html")
    _settle(page, "visitor")
    teams = [_team("T9", "Zulu", "A"), _team("T3", "Alpha", "B"), _team("T1", "Alpha", "B"), _team("T5", "Mike", "A"),
             _team("T7", "Mike", "A"), _team("T2", None, "A"), _team("T4", "Aardvark", None), _team("T8", "Bravo", "B")]
    got = page.evaluate("(teams) => [...teams].sort(Desk.byLeagueOrder).map((t) => t.team_key)", teams)
    assert got == ["T5", "T7", "T2", "T9", "T1", "T3", "T8", "T4"], (
        "A before B before none; inside a conference by name (a missing name stands as its key), then by key")
    assert page.evaluate("(teams) => Desk.byLeagueOrder(teams[0], teams[0])", teams) == 0
    assert page.evaluate("(teams) => Math.sign(Desk.byLeagueOrder(teams[0], teams[1])) + Math.sign(Desk.byLeagueOrder(teams[1], teams[0]))", teams) == 0
    assert page.evaluate("(teams) => Desk.byLeagueOrder(teams[3], teams[4])", teams) < 0, "the same name goes by key"
    assert page.evaluate("(teams) => Desk.byLeagueOrder(teams[6], teams[7])", teams) > 0, "no conference comes after B"
