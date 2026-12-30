"""The browser run of the local preview, mouserat_trade-bud/preview.py (#1059).

The preview runs on a free port with the checkout's real pages and a made-up data folder (the
contracts and review files of the other browser tests' fixtures), and Chromium runs the real,
pinned supabase-js build from its CDN against it: the page's own sign-in button leads to the
preview's page of links, a link leads back signed in, the Contracts page shows that team, a
keep choice is saved and is still there after a reload, and the review page shows its rows to a
commissioner. Every request is recorded and none may go to the real backend. Marked `browser`: it
skips where Chromium is not installed; CI runs it in the app-browser job, where REQUIRE_BROWSER=1
makes that skip a failure.
"""
import json
import os
import re
import sys
import threading
from pathlib import Path
from urllib.parse import urlparse

import pytest

import app_page_contracts as contracts
import app_page_review as review

APP = Path(__file__).resolve().parent.parent / "mouserat_trade-bud"
sys.path.insert(0, str(APP))
import preview  # noqa: E402

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")
expect = sync_api.expect

BACKEND = re.search(r'const BACKEND_URL = "([^"]+)"', (APP / "frontend" / "desk.js").read_text(encoding="utf-8")).group(1)
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
CONTRACTS_SETTLED = "#content:not([hidden]), #no-team:not([hidden]), #read-error:not([hidden])"
REVIEW_SETTLED = "#content:not([hidden]), #not-yours:not([hidden]), #read-error:not([hidden])"
SIGNED_OUT = "#signed-out:not([hidden])"
SIGNED_IN = "#signed-in:not([hidden])"
CHOICES = ["Owner of Test Team One", "Owner of Test Team Two", "Owner of Test Team Three", "Owner of Test Team Four",
           "Commissioner of football", "App admin", "Signed in, no team and no role"]


@pytest.fixture()
def site(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "contracts.json").write_text(json.dumps(contracts.CONTRACTS), encoding="utf-8")
    (data / "review.json").write_text(json.dumps(review.LOOKUP), encoding="utf-8")
    server = preview.make_server(0, preview.FRONTEND, data)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()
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


@pytest.fixture()
def tab(browser, site, request):
    """A fresh browser context, its page, and every request it makes."""
    context = browser.new_context()
    trace_dir = os.environ.get("BROWSER_TRACE_DIR")
    if trace_dir:
        context.tracing.start(screenshots=True, snapshots=True)
    requested = []
    context.on("request", lambda r: requested.append(r.url))
    context.route(f"{BACKEND}/**", lambda route: route.abort())
    page = context.new_page()
    yield page, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def sign_in_as(page, site, choice):
    page.goto(site + "/app.html")
    page.locator(SIGNED_OUT).wait_for()
    page.click("#sign-in")
    page.wait_for_url(re.compile(r"/auth/v1/authorize"))
    page.get_by_role("link", name=choice, exact=True).click()
    page.locator(SIGNED_IN).wait_for()


def only_the_page_the_build_and_the_preview(requested, site):
    for url in requested:
        assert url == CDN_BUILD or url.startswith(site + "/"), url
        assert not url.startswith(BACKEND), url


def test_the_real_sign_in_button_leads_to_the_page_of_links(tab, site):
    page, requested = tab
    page.goto(site + "/app.html")
    page.locator(SIGNED_OUT).wait_for()
    page.click("#sign-in")
    page.wait_for_url(re.compile(r"/auth/v1/authorize"))
    assert page.locator("h1").text_content() == "Local preview"
    assert page.locator("a").all_text_contents() == CHOICES
    only_the_page_the_build_and_the_preview(requested, site)


def test_a_team_s_link_leads_back_signed_in_and_the_contracts_page_shows_that_team(tab, site):
    page, requested = tab
    sign_in_as(page, site, "Owner of Test Team One")
    page.locator("#teams-list li").wait_for()
    assert page.locator("#reader-body h2").all_text_contents() == ["Your teams", "What you can do"]
    assert urlparse(page.url).path == "/app.html" and "code=" not in page.url
    page.goto(site + "/contracts.html")
    page.locator(CONTRACTS_SETTLED).first.wait_for()
    page.locator('section.team-cards[data-team="T1"]').wait_for()
    assert page.locator('tr.player-row[data-scorer="s-102"]').count() == 1
    assert page.locator('section.team-cards[data-team="T2"]').count() == 0
    only_the_page_the_build_and_the_preview(requested, site)


def test_a_keep_choice_is_saved_and_still_there_after_a_reload(tab, site):
    page, requested = tab
    sign_in_as(page, site, "Owner of Test Team One")
    page.goto(site + "/contracts.html")
    page.locator(CONTRACTS_SETTLED).first.wait_for()
    card = page.locator('section.team-cards[data-team="T1"] tr.player-row[data-scorer="s-102"]')
    card.locator('button[data-choice="keep"]').click()
    expect(card.locator(".choice-status")).to_have_text("Saved.")
    assert card.locator('button[data-choice="keep"]').get_attribute("aria-pressed") == "true"
    page.reload()
    page.locator(CONTRACTS_SETTLED).first.wait_for()
    card = page.locator('section.team-cards[data-team="T1"] tr.player-row[data-scorer="s-102"]')
    expect(card.locator('button[data-choice="keep"]')).to_have_attribute("aria-pressed", "true")
    expect(card.locator(".choice-status")).to_have_text("Saved.")
    only_the_page_the_build_and_the_preview(requested, site)


def test_as_commissioner_the_review_page_shows_its_rows(tab, site):
    page, requested = tab
    sign_in_as(page, site, "Commissioner of football")
    page.goto(site + "/review.html")
    page.locator(REVIEW_SETTLED).first.wait_for()
    assert page.locator("#content").is_visible()
    counts = page.locator("#counts").text_content()
    assert "New rookie names: 2 open, 0 decided" in counts
    assert "Fantrax players: 3 open, 0 decided" in counts
    row = page.locator('li.item[data-queue="review_fuzzy_matches"][data-key="Alex Newname|TestSrc"]')
    assert row.locator(".new").text_content() == "Alex Newname · WR · Test State"
    only_the_page_the_build_and_the_preview(requested, site)


@pytest.mark.parametrize("choice, pages, who, tabs", [
    ("Owner of Test Team One", ["app.html", "contracts.html"], "Signed in as an owner",
     ["Overview", "Contracts", "Trade-Bud"]),
    ("Commissioner of football", ["app.html", "review.html"], "Signed in as a commissioner",
     ["Overview", "Trade-Bud", "Review queue"]),
    ("App admin", ["app.html", "review.html"], "Signed in as an app admin",
     ["Overview", "Trade-Bud", "Review queue"]),
])
def test_after_a_pretend_sign_in_the_pages_show_the_banner_with_the_logo(tab, site, choice, pages, who, tabs):
    page, requested = tab
    sign_in_as(page, site, choice)
    for name in pages:
        page.goto(site + "/" + name)
        page.locator("#who").wait_for()
        assert page.locator("#who").text_content() == who
        assert page.locator(".desk-tab .desk-tab-name").all_text_contents() == tabs
        assert page.locator('.desk-tab[aria-current="page"]').get_attribute("href") == name
        logo = page.locator(".desk-logo img")
        expect(logo).to_have_attribute("alt", "Mr. PigSkin's DEAD MONEY")
        assert page.evaluate("(() => { const i = document.querySelector('.desk-logo img'); return i.complete && i.naturalWidth > 0; })()")
    only_the_page_the_build_and_the_preview(requested, site)


def test_a_person_with_no_role_is_told_so_on_the_review_page(tab, site):
    page, requested = tab
    sign_in_as(page, site, "Signed in, no team and no role")
    page.goto(site + "/review.html")
    page.locator(REVIEW_SETTLED).first.wait_for()
    assert page.locator("#not-yours").is_visible() and page.locator("li.item").count() == 0
    only_the_page_the_build_and_the_preview(requested, site)
