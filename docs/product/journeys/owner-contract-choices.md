# Journey: an owner keeps or lets go each free-agent pickup

Part of the journeys of [README.md](../README.md), written by
[#1053](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1053).
Read from the pages' code and tests on `main` at `6992551`, 2026-12-28. The
tests are read, not run. Nothing was seen live: a builder cannot sign in, and
no window is open to try it
([#1030](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1030)).

A test named here runs on made-up data and a fake backend, in a browser
(`_browser` files) or on the page's source text (`static`). The names are in
`tests/`. `test_preview_browser.py` runs the real pages against a local preview
with a stand-in for Discord's own page, never against the live site.

## 1. Who and when

The [owner](../personas.md#owner): a person the owner crosswalk links to a team.
The owner comes when a window for free-agent pickups is open, before its
deadline. Each pickup is kept or let go, and the owner may show the team's
choices to the league or keep them private
([ADR-0025](../../adr/0025-owner-write-path-contract-choices.md) decision 3;
[personas.md](../personas.md), Owner, "What they need").

## 2. Before the first step

- The person has signed in with Discord and is linked to at least one team.
  Without a team the Contracts page shows a line and no control (see 4).
- A window of the free-agent kind is open. In any other state the page shows
  the choices and no button (see 4). The window line is the only place on the
  page that says which state it is in.
- Not on the page: the year-2 re-sign choice. It is not built (see 6).

## 3. Steps

Each step: what the person does, what the page then shows, the test.

1. **Open the site's address.** The address `index.html` sends the visitor on to
   [`app.html`](../../../mouserat_trade-bud/frontend/app.html). Signed out, the
   page shows the banner (the logo, "GM Desk", the button "Sign in with Discord"
   and the tabs "Overview" and "Trade-Bud"), "Coming up" with the league's dates, and
   beside it the panel "For league members": "Contracts", "Every roster with its
   contracts, cap room and Dead Money. Owners keep or let go their pickups there."
   and the line "The sign-in lasts for this tab only. Closing the tab signs you
   out." Under them stands the league, team by team
   ([league-overview.md](league-overview.md)).
   Test: [`test_app_page_browser.py`](../../../tests/test_app_page_browser.py)
   `test_the_sites_root_lands_on_gm_desk`; the panel:
   `test_the_visitors_panel_names_contracts_and_the_sign_in_lasts_for_the_tab_only`;
   the banner:
   [`test_desk_banner_browser.py`](../../../tests/test_desk_banner_browser.py)
   `test_each_person_sees_their_tabs_and_their_words_and_the_marked_tab_on_each_page_they_can_open`
   (the visitor); the structure:
   [`test_app_page.py`](../../../tests/test_app_page.py)
   `test_under_the_banner_stand_coming_up_the_reader_panel_the_league_and_the_footer`
   (static).
2. **Click "Sign in with Discord".** The browser goes to the backend's sign-in
   address for Discord, with a PKCE challenge, and is to come back to `app.html`.
   Test: `test_app_page_browser.py`
   `test_sign_in_goes_to_discord_with_pkce_and_comes_back_to_the_ruled_address`;
   leaving and coming back with the button usable:
   `test_back_from_the_provider_leaves_sign_in_usable`. Discord's own page and
   the approval there: `no test`.
3. **Come back from Discord.** The panel beside "Coming up" reads "Your teams": each
   team's name as a link to its contracts, its cap room and its highest and lowest
   position; then "What you can do" with "As an owner: read every team, use
   Trade-Bud, and keep or let go your own pickups while that window is open." The
   banner says "Signed in as an owner" (an owner who is
   also a commissioner or an app admin has the words joined) and shows the tab
   "Contracts".
   Test: `test_app_page_browser.py`
   `test_each_person_signed_in_sees_their_own_roles_and_nothing_more` (the owner
   case); the banner: `test_desk_banner_browser.py`
   `test_each_person_sees_their_tabs_and_their_words_and_the_marked_tab_on_each_page_they_can_open`;
   the tab, static: [`test_desk_banner.py`](../../../tests/test_desk_banner.py)
   `test_the_one_list_of_tabs_names_and_lines_and_who_sees_each`; the return from
   the stand-in sign-in:
   [`test_preview_browser.py`](../../../tests/test_preview_browser.py)
   `test_a_team_s_link_leads_back_signed_in_and_the_contracts_page_shows_that_team`.
4. **Click the tab "Contracts".** The page
   [`contracts.html`](../../../mouserat_trade-bud/frontend/contracts.html) opens,
   shows "Loading…", and then its content (step 5). The old addresses
   `choices.html` and `team.html` only send the visitor on to it.
   Test: the tab, static, in step 3's test; no test clicks it. The old
   addresses: `test_app_page.py`
   `test_a_retired_address_holds_no_script_and_sends_the_visitor_on_to_contracts`.
5. **Read the head of the page.** The banner stands on top, with the tab
   "Contracts" marked as the current page, "Signed in as an owner" and the
   button "Sign out". Under it the heading "Contracts". The page opens on "My
   teams"; a picker labelled "Show" is set to "My teams"; one block shows for each
   team the person owns. The old line "Back to GM Desk" is gone.
   Test: [`test_contracts_page_browser.py`](../../../tests/test_contracts_page_browser.py)
   `test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_roster_table`;
   the banner and the marked tab: `test_desk_banner_browser.py` (the test of step 3).
6. **Read the window line.** While a window is open: "Open until <date and time>
   ET." and "A choice saves when you click it. It stays private until the
   deadline, unless you show it to the league." The other three states are in 4.
   Test: `test_contracts_page_browser.py`
   `test_the_window_line_is_one_of_four_and_comes_from_the_window_row`.
7. **Read what is left, and go to it.** A team's block says "<n> of <m> choices
   left to make." Where the window is open and a choice is left, the block has a
   button "Choose now". Clicking it opens that team's view on the filter "To
   decide". The button "See" opens the team's view as it stands.
   Test: `test_contracts_page_browser.py`
   `test_choose_now_opens_that_teams_view_on_to_decide_only_while_the_window_is_open_and_a_choice_is_left`;
   the line: `test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_roster_table`.
8. **Read a free agent's row.** The table shows the player's name, position, NFL team,
   age, lineup, the contract "FA", Seasons (1), "Salary" and, under the head of next
   season, "X, $… if kept" (or "No price yet"). The Decision cell holds the status "To
   decide" and the buttons "Keep" and "Let go". The button of the row opens it: the
   bar under "Salary range at this position" with "Lowest", "Median" and "Highest", and
   "<season> price if kept: $…". The texts of label, price and next season are in the
   closed section "What the columns mean".
   Test: `test_contracts_page_browser.py`
   `test_a_free_agent_row_shows_its_cells_and_its_opened_row_the_price_and_the_bar_with_the_price_marked`;
   the texts:
   `test_what_the_columns_mean_is_one_closed_section_and_the_question_marks_of_the_cards_are_gone`.
9. **Click "Keep" or "Let go".** The status reads "Saving…" (`no test` of that
   word), then "Saved." That button is pressed, Seasons reads 2 (a dash after "Let
   go"), the cell of next season reads "X, $…" (or "Not on the roster"), and the line
   "Next season's cap room with the kept players: $…" shows in the team's block,
   lower by the kept price. The count of choices left goes down by one. The row does
   not move and an opened row stays open.
   Test: `test_contracts_page_browser.py`
   `test_an_owner_saves_a_choice_changes_it_and_next_seasons_cap_room_moves_by_the_kept_price`,
   `test_a_pickup_shows_two_once_kept_and_a_dash_once_let_go`,
   `test_an_open_row_stays_open_after_a_save_and_a_sort_but_not_after_the_reader_closes_it`.
10. **Change the choice.** Click the other button. The status, the pressed button,
    Seasons and the cap-room line move back. If another tab already wrote the row, the
    save is retried as an update.
    Test: the same test as step 9; the other tab:
    `test_a_save_on_a_choice_another_tab_already_wrote_is_retried_as_an_update`.
11. **Keep a player with no price.** The line reads "Next season's cap room with
    the kept players: not known. No price yet for <name>." No figure shows.
    Test: `test_contracts_page_browser.py`
    `test_a_kept_copy_with_no_price_makes_next_seasons_room_not_known_and_names_that_player`.
12. **A save is refused.** The status reads "The choice was not saved. The window
    may be closed or the save was refused. Reload to see what is saved." The row
    goes back to what was stored, and the cap-room line and the count do not move.
    Test: `test_contracts_page_browser.py`
    `test_a_failed_save_says_the_choice_was_not_saved_and_the_card_goes_back_to_none`
    and `test_a_failed_change_goes_back_to_the_stored_choice_and_the_price_stays`.
13. **Reload the page.** The choice is still there with its button pressed, and
    the status "Saved.".
    Test: `test_preview_browser.py`
    `test_a_keep_choice_is_saved_and_still_there_after_a_reload`;
    `test_contracts_page_browser.py`
    `test_a_choice_saved_before_the_page_opened_shows_pressed_with_the_status_saved_and_is_not_to_decide`.
14. **Show the team's choices to the league, or not.** Each own team's block has
    a switch, "Share this team's choices with the league", and so does the team's
    view. A click shows "Saving…" (`no test` of that word), then "Shared." or
    "Not shared." The switch is usable while at least one window of the season is
    open.
    Test: `test_contracts_page_browser.py`
    `test_the_share_switch_saves_changes_and_stands_once_per_own_team`; its stored
    state at load: `test_the_share_switch_starts_as_stored_and_is_not_offered_on_another_teams_view`;
    when it is usable: `test_the_share_switch_is_usable_while_a_window_of_the_season_is_open`.
15. **A share is refused.** The status reads "Not saved. The window may be closed
    or the save was refused." and the switch goes back.
    Test: `test_contracts_page_browser.py`
    `test_a_refused_share_goes_back_and_says_it_was_not_saved`.
16. **Come back after the deadline.** The window line reads "Locked since <day>."
    (and "Commissioners can still correct a mistake until <day>." where a final
    day is set). No "Keep" or "Let go" button shows. The Decision cell of each free
    agent reads "Kept", "Let go", "No choice made", "N/A: claimed after the deadline" or
    "Choices are being published". After the deadline the filters "Kept" and "Let go"
    stand and "To decide" does not (in an open window "Kept" and "Let go" stand beside
    "To decide" for the reader's own team and for a team that shares).
    Test: `test_contracts_page_browser.py`
    `test_after_the_deadline_each_free_agent_says_the_published_decision_in_its_words`,
    `test_after_the_deadline_a_card_shows_kept_let_go_or_that_the_choices_are_being_published`
    and `test_keep_and_let_go_stand_only_on_the_readers_own_free_agents_while_the_window_is_open`.
17. **Sign out.** The button "Sign out" in the banner, on any of the three pages,
    ends the session in the tab and opens `app.html`, signed out. Going back shows
    no signed-in page.
    Test: `test_app_page_browser.py` `test_sign_out_ends_the_session_in_the_tab`;
    on each page: `test_desk_banner_browser.py`
    `test_sign_out_ends_the_session_on_each_page_and_going_back_shows_no_signed_in_page`.

## 4. When it goes another way

All of these are what the page does today.

- **No sign-in.** `contracts.html` sends the visitor to `app.html` and reads
  nothing from the backend.
  Test: `test_contracts_page_browser.py` `test_a_person_with_no_session_is_sent_to_sign_in`.
- **Signed in with no team.** The page shows "You own no team in GM Desk, so
  there are no contracts for you to see." No picker, card or button shows.
  Test: `test_contracts_page_browser.py`
  `test_a_person_with_no_team_is_told_so_and_sees_no_card_no_picker_and_no_control`.
- **No team and no role.** `app.html` reads "You have no team here": "You are signed
  in, but your Discord account has no team and no role in this league. You can read
  the overview. Do you own a team? Ask a commissioner to link this Discord account
  to it. Check that you used the Discord account you gave the commissioner." The dates and the table stay.
  (`test_app_page_browser.py` `test_each_person_signed_in_sees_their_own_roles_and_nothing_more`,
  the person with no role).
- **The roles cannot be read.** The panel says "Your roles could not be read.
  Try again later." and nothing else; the dates and the table stay. The banner says
  only "Signed in" and shows the tabs open to
  everyone. Test: `test_app_page_browser.py`
  `test_roles_that_cannot_be_read_say_so_and_the_banner_says_only_signed_in`.
- **The window is not open.** The window line reads "Locked since <day>.",
  "Final since <day>." or "No deadline set yet." There is no button, and the
  switch is off unless another window of the season is open.
  Test: `test_the_window_line_is_one_of_four_and_comes_from_the_window_row`;
  `test_the_share_switch_is_usable_while_a_window_of_the_season_is_open`.
- **A save or a share is refused.** Steps 12 and 15.
- **A read fails, or the contracts file cannot be used.** The page shows "The
  contracts could not be read. Try again later." and never an empty list.
  Test: `test_contracts_page_browser.py`
  `test_a_failed_read_says_the_contracts_could_not_be_read_and_never_looks_empty`,
  `test_a_file_the_page_cannot_use_shows_as_failed` and
  `test_a_getsession_that_fails_shows_the_error_and_neither_loading_nor_sign_in`.
- **The sign-in does not finish.** "The sign-in did not finish. Try again. If you opened
  this page inside Discord, open it in your phone's browser and sign in there. Also
  check that your Discord account has a verified email." after
  a callback that cannot be exchanged, or "Discord has not verified your email.
  Verify it in Discord's settings, then sign in again." The address is
  cleaned in both.
  Test: `test_app_page_browser.py`
  `test_a_callback_whose_code_cannot_be_exchanged_says_the_sign_in_did_not_finish`
  and `test_an_unverified_discord_email_is_told_to_verify_and_the_address_is_cleaned`.
  A stored session that cannot be checked (its token has run out and the refresh
  call fails) shows the visitor's page, and the banner says "Your sign-in could
  not be checked. Reload the page." beside Sign out, with no Sign in button:
  `test_a_session_that_could_not_be_checked_with_no_sign_in_in_progress_shows_the_visitors_page_and_the_banners_words`.
- **The sign-in library does not load.** "The sign-in library did not load.
  Reload the page to try again." Test: `test_app_page_browser.py`
  `test_a_library_that_does_not_load_says_so_and_the_banner_still_shows_the_tabs_open_to_everyone`.

## 5. Done

The owner knows it worked when the pressed button of the row is "Keep" or "Let
go" with "Saved." beside it, the count in the team's block has gone
down, and the choice is still there after a reload (step 13). The result can
be read again on the same row, in the team's view under the filter "Kept" or
"Let go" (in an open window for the reader's own team, and after the deadline for
every team), and by the league once the team shares or the deadline passes. The page writes the choice only into the app's own
schema ([ADR-0025](../../adr/0025-owner-write-path-contract-choices.md)
decision 1); it writes nothing to Fantrax.

## 6. Open questions

1. **The year-2 re-sign choice is not on the page.** Its rule waits for
   [#560](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/560)
   ([personas.md](../personas.md), Owner, "Open questions" 1).
2. **How an owner learns that a window is open.** The page has the window line
   and no notice. The record shows none sent
   ([personas.md](../personas.md), Owner, "Open questions" 2).
3. **The "Sign out" link in the head of the Contracts page.** Settled by
   [#1065](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1065):
   the banner's button "Sign out" ends the session on every page (step 17).
4. **The first live walk of this journey** is
   [#1030](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1030)'s.
   Until it is done, no step here has been seen on the live page.
