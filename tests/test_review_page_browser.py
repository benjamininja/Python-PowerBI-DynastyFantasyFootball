"""The browser run of GM Desk's review queue page, review.html (#788; ADR-0026 decisions 3 and 10).

The page is served from the frontend folder over http and run in Chromium with the real,
pinned supabase-js build from its CDN. Every request to the one backend goes to the fake of
app_page_review, and the lookup file is answered with made-up rows. A made-up session is put
in the tab's sessionStorage, as test_contracts_page_browser does. Marked `browser`: it skips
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

from app_page_review import (ANOTHER, F1_AT, F2_AT, LOOKUP, UIDS, FakeBackend, decision_row, session)

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")
expect = sync_api.expect

FRONTEND = Path(__file__).resolve().parent.parent / "mouserat_trade-bud" / "frontend"
BACKEND = "https://vulbdywraotfodcmlawy.supabase.co"
CDN_BUILD = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js"
STORAGE_KEY = "mouserat-app-auth"
SETTLED = "#content:not([hidden]), #not-yours:not([hidden]), #read-error:not([hidden])"
SIGNED_OUT = "#signed-out:not([hidden])"
FUZZY, FANTRAX, DYNASTY = "review_fuzzy_matches", "review_fantrax_crosswalk", "review_dynasty_crosswalk"
F1_KEY = {"new_name": "Alex Newname", "source": "TestSrc"}
F2_KEY = {"new_name": "Blake Unknown", "source": "TestSrc"}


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
    context.route("**/data/review.json", lambda route: route.fulfill(status=200, json=LOOKUP))

    def open_page(person, decisions=(), refuse=False, fail=(), empty=False, lookup=None):
        backend = FakeBackend(person, decisions, refuse, fail, empty)
        context.route(f"{BACKEND}/**", backend.handle)
        if lookup is not None:
            context.route("**/data/review.json", lambda route: route.fulfill(status=200, json=lookup))
        page = context.new_page()
        stored = json.dumps(json.dumps(session(person)))
        page.add_init_script(script=(
            "if (location.protocol === 'http:' && !sessionStorage.getItem('seeded')) {"
            " sessionStorage.setItem('seeded', '1');"
            f" sessionStorage.setItem({json.dumps(STORAGE_KEY)}, {stored}); }}"))
        page.goto(site + "review.html")
        page.locator(SETTLED).first.wait_for()
        return page, backend

    yield context, open_page, requested
    if trace_dir:
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        context.tracing.stop(path=Path(trace_dir) / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', request.node.name)}.zip")
    context.close()


def item(page, queue, key):
    return page.locator(f'li.item[data-queue="{queue}"][data-key="{key}"]')


def decided(page, queue, key):
    return item(page, queue, key).get_attribute("data-decided")


def settle(page):
    page.reload()
    page.locator(SETTLED).first.wait_for()


def f1_buttons(page):
    return item(page, FUZZY, "Alex Newname|TestSrc").locator(".actions button").all()


def by_another():
    return [decision_row(FUZZY, F2_KEY, "2026-12-20T15:04:06.12+00:00", "same_player", ANOTHER)]


@pytest.mark.parametrize("person", ["stranger", "owner", "other_commissioner"])
def test_a_person_who_is_no_resolver_is_told_so_and_sees_nothing(tab, person):
    _, open_page, _ = tab
    page, backend = open_page(person)
    assert page.locator("#not-yours").is_visible()
    assert page.locator("#content").is_hidden()
    assert page.locator("main button").count() == 0 and page.locator("main input").count() == 0
    assert page.locator("li.item").count() == 0
    body = page.locator("body").inner_text()
    for name in ("Casey Crosswalk", "Alex Newname", "duplicate_key"):
        assert name not in body
    assert backend.writes == []
    assert [path for _, path in backend.calls if path.endswith("/my_roles")]
    assert not any("review_open" in path or path.endswith("/review_decision") for _, path in backend.calls)


def test_a_commissioner_of_football_sees_the_counts_the_rows_and_the_findings(tab, site):
    context, open_page, requested = tab
    page, backend = open_page("commissioner", by_another())
    assert page.locator("h1").text_content() == "The review queue"
    assert page.locator("#counts-panel").text_content().strip().endswith("Once a row is decided, the same question does not come back.")
    assert [b.text_content() for b in f1_buttons(page)] == [
        "Same player", "Different player: pick him", "Different player: he is new", "Not sure"]
    counts = page.locator("#counts").text_content()
    assert "New rookie names: 2 open, 1 decided" in counts
    assert "Fantrax players: 3 open, 0 decided" in counts
    assert "Dynasty ranking players: 1 open, 0 decided" in counts
    assert "Review findings: 1 open" in counts
    paragraph = page.locator("#counts-panel").text_content()
    assert ("A decision is stored at the next daily run. Until then it can be undone, "
            "by the person who made it or an app admin.") in paragraph
    assert "applies at the next daily run" not in paragraph.lower()

    f1 = item(page, FUZZY, "Alex Newname|TestSrc")
    assert f1.locator(".new").text_content() == "Alex Newname · WR · Test State"
    assert f1.locator(".guess").text_content() == "Alex Newnam · WR · Test State · 2027"
    assert f1.locator(".score").text_content() == "Score 88"
    assert f1.locator(".actions button").count() == 4
    assert [b.get_attribute("data-decision") for b in f1.locator(".actions button").all()] == [
        "same_player", "another_candidate", "new_player", "not_sure"]
    assert all(b.is_enabled() for b in f1.locator(".actions button").all())

    assert item(page, FANTRAX, "sx-1").locator(".score").text_content() == "No score"
    assert item(page, FANTRAX, "sx-2").locator(".score").text_content() == "Score 80"
    prospect = item(page, FANTRAX, "sx-3")
    assert prospect.locator(".guess").text_content() == "Alex Newnam · WR · Test State · 2027"
    assert prospect.locator(".score").text_content() == "No score", "the score is the NFL name match's, not the prospect's"
    assert item(page, FANTRAX, "sx-1").locator(".guess").text_content() == "No guess"
    assert item(page, FANTRAX, "sx-1").locator('button[data-decision="same_player"]').is_disabled()
    assert item(page, FANTRAX, "sx-2").locator(".guess").text_content() == "Drew Guesser · DL · BBB · Sample Tech · 2024"
    assert item(page, FANTRAX, "sx-2").locator(".new").text_content() == "Drew Guess · DL · BBB"
    assert item(page, DYNASTY, "TestSrc|d-1").locator(".guess").text_content() == "g-old (details not published)"
    assert item(page, FUZZY, "Blake Unknown|TestSrc").locator(".guess").text_content() == "Blake Unknowne (details not published)"

    findings = page.locator("#findings").text_content()
    assert "duplicate_key: fact_example." in findings and "First seen" in findings and "last seen" in findings
    assert page.locator("#findings button").count() == 0

    page_text = page.locator("body").inner_text()
    assert ANOTHER not in page_text and UIDS["commissioner"] not in page_text
    assert page.evaluate("localStorage.length") == 0 and context.cookies() == []
    page_origin = "{0.scheme}://{0.netloc}".format(urlparse(site))
    for url in requested:
        assert url == CDN_BUILD or url.startswith(page_origin + "/") or url.startswith(BACKEND + "/"), url
    assert backend.writes == []


def test_a_decided_row_says_so_matched_by_the_row_even_when_the_stamp_is_written_differently(tab):
    _, open_page, _ = tab
    assert F2_AT.endswith(".120000+00:00") and by_another()[0]["row_created_at"].endswith(".12+00:00")
    page, _ = open_page("commissioner", by_another())
    f2 = item(page, FUZZY, "Blake Unknown|TestSrc")
    assert decided(page, FUZZY, "Blake Unknown|TestSrc") == "same_player"
    text = f2.locator(".decided").text_content()
    assert text.startswith("Decided: Same player, on ") and "by another resolver" in text
    assert text.endswith("Applies at the next daily run.")
    assert f2.locator("button").count() == 0, "another's decision is not the commissioner's to undo"
    assert decided(page, FUZZY, "Alex Newname|TestSrc") == ""


def test_an_app_admin_sees_the_same_rows_and_may_undo_anothers_decision(tab):
    _, open_page, _ = tab
    page, backend = open_page("app_admin", by_another())
    f2 = item(page, FUZZY, "Blake Unknown|TestSrc")
    assert f2.locator('button[data-action="undo"]').count() == 1
    f2.locator('button[data-action="undo"]').click()
    expect(f2).to_have_attribute("data-decided", "")
    assert backend.writes == [("PATCH", "review_decision", {"withdrawn": True}, {"decision_id": "d-seed-1"})]
    assert f2.locator(".actions button").count() == 4


def test_a_decision_is_made_undone_and_made_again(tab):
    _, open_page, _ = tab
    page, backend = open_page("commissioner")
    key = "Alex Newname|TestSrc"
    item(page, FUZZY, key).locator('button[data-decision="same_player"]').click()
    expect(item(page, FUZZY, key)).to_have_attribute("data-decided", "same_player")
    text = item(page, FUZZY, key).locator(".decided").text_content()
    assert text.startswith("Decided: Same player, on ") and ", by you." in text and text.endswith("Applies at the next daily run.")
    assert item(page, FUZZY, key).locator(".actions button").count() == 1
    assert "New rookie names: 2 open, 1 decided" in page.locator("#counts").text_content()

    item(page, FUZZY, key).locator('button[data-action="undo"]').click()
    expect(item(page, FUZZY, key)).to_have_attribute("data-decided", "")
    assert "New rookie names: 2 open, 0 decided" in page.locator("#counts").text_content()

    item(page, FUZZY, key).locator('button[data-decision="new_player"]').click()
    expect(item(page, FUZZY, key)).to_have_attribute("data-decided", "new_player")

    assert backend.writes == [
        ("POST", "review_decision", {"review_table": FUZZY, "row_key": F1_KEY, "row_created_at": F1_AT, "decision": "same_player",
                                     "chosen_gsis_id": None, "chosen_player_key": None}, {}),
        ("PATCH", "review_decision", {"withdrawn": True}, {"decision_id": "d-new-1"}),
        ("POST", "review_decision", {"review_table": FUZZY, "row_key": F1_KEY, "row_created_at": F1_AT, "decision": "new_player",
                                     "chosen_gsis_id": None, "chosen_player_key": None}, {}),
    ]
    assert [d["withdrawn"] for d in backend.decisions] == [True, False]

    settle(page)
    assert decided(page, FUZZY, key) == "new_player"
    assert "by you" in item(page, FUZZY, key).locator(".decided").text_content()


def test_a_decided_row_says_when_it_shows_in_the_words_of_its_own_list(tab):
    _, open_page, _ = tab
    page, _ = open_page("commissioner")
    rows = [
        (FUZZY, "Alex Newname|TestSrc", "Applies at the next daily run."),
        (DYNASTY, "TestSrc|d-1", "Applies at the next daily run."),
        (FANTRAX, "sx-1", "Stored at the next daily run. It is used once the Fantrax matching runs again."),
    ]
    for queue, key, _ in rows:
        item(page, queue, key).locator('button[data-decision="new_player"]').click()
        expect(item(page, queue, key)).to_have_attribute("data-decided", "new_player")
    for queue, key, sentence in rows:
        text = item(page, queue, key).locator(".decided").text_content()
        assert text.startswith("Decided: Different player, he is new, on ") and ", by you. " in text
        assert text.endswith(sentence), (queue, text)
    dynasty = item(page, DYNASTY, "TestSrc|d-1").locator(".decided").text_content()
    fantrax = item(page, FANTRAX, "sx-1").locator(".decided").text_content()
    assert "weekly update" not in dynasty and "Applies at the next daily run." not in fantrax


def test_the_stamp_goes_to_the_write_as_the_view_returned_it_microseconds_and_all(tab):
    _, open_page, _ = tab
    page, backend = open_page("commissioner")
    item(page, FANTRAX, "sx-1").locator('button[data-decision="new_player"]').click()
    expect(item(page, FANTRAX, "sx-1")).to_have_attribute("data-decided", "new_player")
    item(page, DYNASTY, "TestSrc|d-1").locator('button[data-decision="new_player"]').click()
    expect(item(page, DYNASTY, "TestSrc|d-1")).to_have_attribute("data-decided", "new_player")
    item(page, FANTRAX, "sx-2").locator('button[data-decision="same_player"]').click()
    expect(item(page, FANTRAX, "sx-2")).to_have_attribute("data-decided", "same_player")
    sent = [(b["review_table"], b["row_key"], b["row_created_at"]) for _, _, b, _ in backend.writes]
    assert sent == [
        (FANTRAX, {"scorer_id": "sx-1"}, "2026-12-20T15:04:07.000001+00:00"),
        (DYNASTY, {"source_uid": "TestSrc|d-1"}, "2026-12-20T15:04:09+00:00"),
        (FANTRAX, {"scorer_id": "sx-2"}, "2026-12-20T15:04:08.5+00:00"),
    ]


def test_pick_another_searches_the_lookup_by_name_and_sends_the_one_chosen_id(tab):
    _, open_page, _ = tab
    page, backend = open_page("commissioner")
    row = item(page, FANTRAX, "sx-1")
    assert row.locator(".search").is_hidden()
    row.locator('button[data-decision="another_candidate"]').click()
    row.locator(".search input").fill("pat")
    pick = row.locator('.search button[data-pick="g-2"]')
    assert pick.text_content() == "Pat Searchable · WR · AAA · Test State · 2023"
    assert row.locator(".search button[data-pick]").count() == 1
    pick.click()
    expect(row).to_have_attribute("data-decided", "another_candidate")
    assert backend.writes[0][2] == {"review_table": FANTRAX, "row_key": {"scorer_id": "sx-1"},
                                    "row_created_at": "2026-12-20T15:04:07.000001+00:00",
                                    "decision": "another_candidate", "chosen_gsis_id": "g-2", "chosen_player_key": None}

    rookie = item(page, FUZZY, "Alex Newname|TestSrc")
    rookie.locator('button[data-decision="another_candidate"]').click()
    rookie.locator(".search input").fill("alex")
    assert rookie.locator(".search button[data-pick]").count() == 2
    rookie.locator(".search input").fill("a.lexa")
    assert rookie.locator(".search button[data-pick]").count() == 1, "punctuation does not hide a name"
    rookie.locator(".search input").fill("alex")
    rookie.locator('.search button[data-pick="k-2"]').click()
    expect(rookie).to_have_attribute("data-decided", "another_candidate")
    assert backend.writes[1][2]["chosen_player_key"] == "k-2" and backend.writes[1][2]["chosen_gsis_id"] is None


TOO_SMALL = (
    "[...document.querySelectorAll('button, .desk-tab')]"
    ".filter(e => e.getClientRects().length > 0)"
    ".map(e => [e.className || e.id || e.textContent.trim().slice(0, 30), Math.round(e.getBoundingClientRect().height)])"
    ".filter(([, h]) => h < 44)")
SIDEWAYS = "document.documentElement.scrollWidth - document.documentElement.clientWidth"


def test_at_390_pixels_the_rows_do_not_scroll_sideways_and_each_button_is_44_pixels_high(tab):
    _, open_page, _ = tab
    page, _ = open_page("commissioner", by_another())
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.locator("li.item").count() > 3 and len(f1_buttons(page)) == 4
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []
    row = item(page, FANTRAX, "sx-1")
    row.locator('button[data-decision="another_candidate"]').click()
    row.locator(".search input").fill("pat")
    assert row.locator(".search button[data-pick]").count() == 1
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []
    row.locator(".search button[data-pick]").click()
    expect(row).to_have_attribute("data-decided", "another_candidate")
    assert page.evaluate(SIDEWAYS) <= 0
    assert page.evaluate(TOO_SMALL) == []


def test_a_name_with_no_match_says_so_and_offers_not_sure_and_the_rookie_queue_never_offers_a_veteran(tab):
    _, open_page, _ = tab
    page, backend = open_page("commissioner")
    rookie = item(page, FUZZY, "Alex Newname|TestSrc")
    rookie.locator('button[data-decision="another_candidate"]').click()
    rookie.locator(".search input").fill("drew")
    assert rookie.locator(".search button[data-pick]").count() == 0, "a rookie name is matched to a prospect, not a veteran"
    assert "No player found" in rookie.locator(".search p").text_content()
    rookie.locator('.search button[data-decision="not_sure"]').click()
    expect(rookie).to_have_attribute("data-decided", "not_sure")
    assert backend.writes[0][2]["decision"] == "not_sure"

    other = item(page, FANTRAX, "sx-2")
    other.locator('button[data-decision="another_candidate"]').click()
    other.locator(".search input").fill("x")
    assert other.locator(".search button[data-pick]").count() == 0
    assert other.locator(".search p").is_hidden()


def test_not_sure_leaves_the_row_in_the_list_marked_for_the_app_admin(tab):
    _, open_page, _ = tab
    page, _ = open_page("commissioner")
    row = item(page, FANTRAX, "sx-2")
    row.locator('.actions button[data-decision="not_sure"]').click()
    expect(row).to_have_attribute("data-decided", "not_sure")
    text = row.locator(".decided").text_content()
    assert text.startswith("Marked not sure, on ") and "The row stays open for the app admin." in text
    assert "Fantrax players: 3 open, 1 decided" in page.locator("#counts").text_content()
    assert row.locator('button[data-action="undo"]').count() == 1


def test_a_refused_write_shows_as_refused_and_saves_nothing(tab):
    _, open_page, _ = tab
    page, backend = open_page("commissioner", refuse=True)
    row = item(page, FUZZY, "Alex Newname|TestSrc")
    row.locator('button[data-decision="same_player"]').click()
    row.locator(".status.bad").wait_for()
    assert row.locator(".status").text_content().startswith("Not saved.")
    assert decided(page, FUZZY, "Alex Newname|TestSrc") == ""
    assert all(b.is_enabled() for b in row.locator(".actions button").all())
    assert "Decided" not in row.text_content()
    assert backend.decisions == []

    page2, backend2 = open_page("commissioner", [decision_row(FUZZY, F1_KEY, F1_AT, "new_player", UIDS["commissioner"])], refuse=True)
    mine = item(page2, FUZZY, "Alex Newname|TestSrc")
    mine.locator('button[data-action="undo"]').click()
    mine.locator(".status.bad").wait_for()
    assert "Not saved." in mine.locator(".status").text_content()
    assert decided(page2, FUZZY, "Alex Newname|TestSrc") == "new_player"
    assert backend2.decisions[0]["withdrawn"] is False


def test_a_row_decided_meanwhile_by_someone_else_is_refused_not_overwritten(tab):
    _, open_page, _ = tab
    page, backend = open_page("commissioner")
    backend.decisions.append(decision_row(FUZZY, F1_KEY, F1_AT, "new_player", ANOTHER))
    row = item(page, FUZZY, "Alex Newname|TestSrc")
    row.locator('button[data-decision="same_player"]').click()
    row.locator(".status.bad").wait_for()
    assert "already has a decision" in row.locator(".status").text_content()
    assert decided(page, FUZZY, "Alex Newname|TestSrc") == ""
    assert [d["decision"] for d in backend.decisions] == ["new_player"]


def test_a_decided_row_says_the_decision_as_a_fact_in_the_words_of_each_button(tab):
    _, open_page, _ = tab
    page, _ = open_page("commissioner")
    row = item(page, FANTRAX, "sx-2")
    row.locator('.actions button[data-decision="same_player"]').click()
    expect(row).to_have_attribute("data-decided", "same_player")
    assert row.locator(".decided").text_content().startswith("Decided: Same player, on ")
    row.locator('button[data-action="undo"]').click()
    expect(row).to_have_attribute("data-decided", "")
    row.locator('.actions button[data-decision="another_candidate"]').click()
    row.locator(".search input").fill("pat")
    row.locator('.search button[data-pick="g-2"]').click()
    expect(row).to_have_attribute("data-decided", "another_candidate")
    assert row.locator(".decided").text_content().startswith("Decided: Different player, picked, on ")


@pytest.mark.parametrize("table", ["review_open_fuzzy_matches", "review_open_fantrax_crosswalk",
                                   "review_open_dynasty_crosswalk", "review_open_checks", "review_decision", "my_roles"])
def test_a_failed_read_says_the_queue_could_not_be_read_and_shows_no_row(tab, table):
    _, open_page, _ = tab
    page, backend = open_page("commissioner", fail=(table,))
    assert page.locator("#read-error").is_visible()
    assert page.locator("#read-error").text_content().strip() == "The review queue could not be read. Try again later."
    assert page.locator("#content").is_hidden() and page.locator("#loading").is_hidden() and page.locator("#not-yours").is_hidden()
    assert page.locator("li.item").count() == 0 and page.locator("main button").count() == 0
    assert backend.writes == []


def test_an_empty_queue_and_no_findings_say_so_in_their_own_words(tab):
    _, open_page, _ = tab
    page, _ = open_page("commissioner", empty=True)
    assert page.locator("#queues p.muted").all_text_contents() == ["Nothing waits here."] * 3
    assert page.locator("#findings").text_content() == "No findings are open."
    counts = page.locator("#counts").text_content()
    assert "New rookie names: 0 open, 0 decided" in counts and "Review findings: 0 open" in counts
    assert page.locator("li.item").count() == 0


def test_more_than_twenty_hits_show_the_first_twenty_and_say_to_type_more(tab):
    _, open_page, _ = tab
    many = {**LOOKUP, "players": [{"gsis_id": f"g-many-{n}", "name": f"Many Hits {n}", "position": "WR", "team": "AAA",
                                   "school": "Test State", "draft_year": 2023} for n in range(25)]}
    page, _ = open_page("commissioner", lookup=many)
    row = item(page, FANTRAX, "sx-1")
    row.locator('button[data-decision="another_candidate"]').click()
    row.locator(".search input").fill("many hits")
    assert row.locator(".search button[data-pick]").count() == 20
    assert row.locator(".search p").is_visible()
    assert row.locator(".search p").text_content() == "Showing the first 20. Type more of the name to narrow it."
    row.locator(".search input").fill("many hits 24")
    assert row.locator(".search button[data-pick]").count() == 1
    assert row.locator(".search p").is_hidden()


def test_a_person_with_no_session_is_sent_to_sign_in(tab, site):
    context, _, requested = tab
    page = context.new_page()
    page.goto(site + "review.html")
    page.wait_for_url(site + "app.html")
    page.wait_for_selector(SIGNED_OUT)
    assert page.locator("#signed-in").is_hidden()
    assert not any("/rest/v1/" in url for url in requested)
