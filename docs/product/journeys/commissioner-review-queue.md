# Journey: a commissioner settles one row on the review queue page

Part of the journeys of [README.md](../README.md), written by
[#1053](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1053).
Read from the pages' code and tests on `main` at `6992551`, 2026-12-28. The
tests are read, not run. Nothing was seen live: a builder cannot sign in.

A test named here runs on made-up data and a fake backend, in a browser
(`_browser` files) or on the page's source text (`static`). The names are in
`tests/`. Short forms used below:

- `AB` is [`test_app_page_browser.py`](../../../tests/test_app_page_browser.py);
- `AS` is [`test_app_page.py`](../../../tests/test_app_page.py);
- `DB` is [`test_desk_banner_browser.py`](../../../tests/test_desk_banner_browser.py);
- `DS` is [`test_desk_banner.py`](../../../tests/test_desk_banner.py), which reads the
  banner's source text and does not run it;
- `RB` is [`test_review_page_browser.py`](../../../tests/test_review_page_browser.py);
- `RS` is [`test_review_page.py`](../../../tests/test_review_page.py), which reads
  the page's source text and does not run it;
- `PB` is [`test_preview_browser.py`](../../../tests/test_preview_browser.py), which
  runs the real pages against a local preview with a stand-in for Discord's own
  page, never against the live site.

## 1. Who and when

The [commissioner](../personas.md#commissioner) of the football league, or an
[app admin](../personas.md#app-admin). The person comes when the pipeline could not
link a name and left a row to settle: "One page of what the pipeline could not link,
and one click to settle each"
([personas.md](../personas.md), Commissioner, "What they need";
[#788](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/788),
Why; [ADR-0025](../../adr/0025-owner-write-path-contract-choices.md) decision 1,
amended 2026-11-29).

## 2. Before the first step

- The person has signed in with Discord and holds the role of a football
  commissioner or of an app admin
  (steps 1 to 3 of [owner-contract-choices.md](owner-contract-choices.md), section 3,
  take a person as far as the panel for the reader).
- A row is open in one of the three queues. With none, the page says so (step 4).
- The decision is stored at the next daily run. Until then it can be undone (step 10).

## 3. Steps

1. **Sign in and read the panel for you on `app.html`.** A football commissioner reads
   "What you can do" with "As a commissioner: settle the review queue.", and the
   banner shows "Signed in as a commissioner" and the tab "Review queue". A
   commissioner of another league sees no tab, and the panel names the league with its
   role and opens nothing of football. An app admin reads "As an app admin: settle the
   review queue." and sees the tab.
   Test: `AB`
   `test_each_person_signed_in_sees_their_own_roles_and_nothing_more` (commissioner
   and app admin),
   `test_a_commissioner_of_another_league_does_not_see_the_review_link_and_the_link_names_the_page`;
   `DB` `test_each_person_sees_their_tabs_and_their_words_and_the_marked_tab_on_each_page_they_can_open`;
   static: `DS`
   `test_one_rule_says_who_may_use_the_review_queue_and_review_js_uses_it`.
2. **Click the tab "Review queue".** The page
   [`review.html`](../../../mouserat_trade-bud/frontend/review.html) opens with the
   banner (the tab is marked as the current page) and the heading "The review
   queue". The old line "Back to GM Desk" is gone: the tab "Overview" ("The league at a glance") leads back.
   Test: the page: `RB`
   `test_a_commissioner_of_football_sees_the_counts_the_rows_and_the_findings`; the
   tab, static: `DS`
   `test_the_one_list_of_tabs_names_and_lines_and_who_sees_each`, `RS`
   `test_it_is_a_tab_hidden_until_the_one_rule_says_so_and_asks_the_same_rule_itself`;
   the marked tab: `DB` (the test of step 1). No test clicks the tab: `PB`
   `test_as_commissioner_the_review_page_shows_its_rows` opens the address.
3. **Read "What waits".** It lists "New rookie names: <n> open, <m> decided",
   "Fantrax players: …", "Dynasty ranking players: …" and "Review findings: <n>
   open", and the paragraph "A decision is stored at the next daily run. Until then it
   can be undone, by the person who made it or an app admin. Not sure leaves the row
   open and marks it for the app admin. Once a row is decided, the same question does
   not come back."
   Test: `RB`
   `test_a_commissioner_of_football_sees_the_counts_the_rows_and_the_findings` (it
   holds the last sentence too).
4. **Read a row.** It shows "New name", "Best candidate" with "Score <n>" or "No
   score", and "No guess" where there is no candidate. Where the row's details were
   not published: "(details not published)". With no row in a queue: "Nothing waits
   here."
   Test: `RB`
   `test_a_commissioner_of_football_sees_the_counts_the_rows_and_the_findings`. The
   sentence "Nothing waits here.": `RB`
   `test_an_empty_queue_and_no_findings_say_so_in_their_own_words`.
5. **Click "Same player".** The row shows "Saving…", then "Decided: Same player, on
   <time> ET, by you." with the note of its own list, and a button "Undo". "Same
   player" cannot be pressed on a row with "No guess".
   Test: `RB` `test_a_decision_is_made_undone_and_made_again`; the notes:
   `test_a_decided_row_says_when_it_shows_in_the_words_of_its_own_list`; the button
   off with no guess:
   `test_a_commissioner_of_football_sees_the_counts_the_rows_and_the_findings`.
6. **Click "Different player: he is new".** The row shows "Decided: Different
   player, he is new, …".
   Test: `RB` `test_a_decision_is_made_undone_and_made_again`,
   `test_a_decided_row_says_the_decision_as_a_fact_in_the_words_of_each_button`.
7. **Click "Different player: pick him".** A search box "Search by name" opens. With
   two or more letters it shows the players found as buttons, and a click on one shows
   "Decided: Different player, picked, …". With more than 20 found: "Showing the
   first 20. Type more of the name to narrow it."
   Test: `RB` `test_pick_another_searches_the_lookup_by_name_and_sends_the_one_chosen_id`,
   `test_a_decided_row_says_the_decision_as_a_fact_in_the_words_of_each_button`; the
   20-hit line: `RB` `test_more_than_twenty_hits_show_the_first_twenty_and_say_to_type_more`.
8. **A name finds nobody.** The page says "No player found by that name. Not sure
   leaves the row for the app admin." and shows a "Not sure" button. The rookie
   queue never offers a veteran.
   Test: `RB`
   `test_a_name_with_no_match_says_so_and_offers_not_sure_and_the_rookie_queue_never_offers_a_veteran`.
9. **Click "Not sure".** The row shows "Marked not sure, on <time> ET, by you. The row
   stays open for the app admin." and the count shows it.
   Test: `RB`
   `test_not_sure_leaves_the_row_in_the_list_marked_for_the_app_admin`.
10. **Click "Undo".** The row is open again and the count goes down. A new decision may
    be made. A commissioner has no "Undo" on another person's decision; an app admin
    has.
    Test: `RB` `test_a_decision_is_made_undone_and_made_again`;
    `test_a_decided_row_says_so_matched_by_the_row_even_when_the_stamp_is_written_differently`,
    `test_an_app_admin_sees_the_same_rows_and_may_undo_anothers_decision`.
11. **Reload the page.** The decision is still there, "by you".
    Test: `RB` `test_a_decision_is_made_undone_and_made_again` (its last lines).
12. **Read "Review findings".** Each finding reads "<check>: <table>. First seen
    <time>, last seen <time>." They are read only. With none: "No findings are open."
    Test: the line: `RB`
    `test_a_commissioner_of_football_sees_the_counts_the_rows_and_the_findings`. The
    sentence "No findings are open.": `RB`
    `test_an_empty_queue_and_no_findings_say_so_in_their_own_words`.
13. **A save is refused.** The row shows "Not saved. The row may have changed or the
    save was refused. Reload to see what is saved." Where someone else decided the
    row meanwhile: "Not saved. The row already has a decision. Reload to see it."
    Test: `RB` `test_a_refused_write_shows_as_refused_and_saves_nothing`;
    `test_a_row_decided_meanwhile_by_someone_else_is_refused_not_overwritten`.

Count: 13 steps, 13 with a test, 0 with no test. Every sentence named in a step has
a test, too.

## 4. When it goes another way

- **A person with no role, an owner, or a commissioner of another league:** "The
  review queue is for a commissioner of the football league or an app admin. It is
  not yours, so nothing is shown."
  Test: `RB` `test_a_person_who_is_no_resolver_is_told_so_and_sees_nothing`; `PB`
  `test_a_person_with_no_role_is_told_so_on_the_review_page`.
- **No session:** the page sends the person to `app.html` to sign in.
  Test: `RB` `test_a_person_with_no_session_is_sent_to_sign_in`.
- **A failed read:** "The review queue could not be read. Try again later."
  Test: `RB` `test_a_failed_read_says_the_queue_could_not_be_read_and_shows_no_row`.
- **A sign-in that could not be checked** (a stored session whose refresh fails): the
  page shows the same read-error section and stays on `review.html`; it does not
  send the person to `app.html`. While the session still stands in the tab, the
  banner says "Your sign-in could not be checked. Reload the page." beside "Sign
  out", with no "Sign in with Discord" button.
  Test: `test_a_session_that_could_not_be_checked_says_so_with_sign_out_and_no_sign_in`
  in `tests/test_desk_banner_browser.py`, for `review.html`.

## 5. Done

The row shows "Decided: <decision>, on <time> ET, by you." or "Marked not sure, …",
and the count of decided rows in "What waits" has gone up by one. The decision is
read again on a reload. It is stored at the next daily run, and until then the person
who made it, or an app admin, may undo it.

## 6. Open questions

1. **What the page shows after the daily run.** Whether and how an applied decision
   shows on the page is not settled by the page or by the tests. The record says "A
   decision is stored at the next daily run"
   ([personas.md](../personas.md), Commissioner, "What they do today").
2. **What an app admin does with a row marked "Not sure".** The page says the row
   "stays open for the app admin". How the admin finds those rows is not in the
   record
   ([personas.md](../personas.md), App admin, "What they do today").
3. **Gaps with no test.** None is known now: "Nothing waits here.", "No findings are
   open.", the 20-hit line and the failed read have a test each since
   [#1065](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1065).
