# Journey: an owner reads the contracts of any team or of the league

Part of the journeys of [README.md](../README.md), written by
[#1053](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1053).
Read from the pages' code and tests on `main` at `6992551`, 2026-12-28. The
tests are read, not run. Nothing was seen live: a builder cannot sign in.

A test named here runs on made-up data and a fake backend, in a browser
(`_browser` files) or on the page's source text (`static`). The names are in
`tests/`. Every test of this page is in
[`test_contracts_page_browser.py`](../../../tests/test_contracts_page_browser.py)
unless the step says otherwise.

## 1. Who and when

The [owner](../personas.md#owner). The owner comes to read what is due on a team
other than their own, or on the whole league: the Minor players to move up to the
1st, the contracts that expire, and the free agents that are kept or let go
([personas.md](../personas.md), Owner, "What they need";
[#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868),
Why). The owner may come at any time of the season. A free agent of another team
shows its choice only once that team shares it or the deadline has passed (step 5).

## 2. Before the first step

- The person has signed in with Discord and is linked to at least one team
  (steps 1 to 4 of [owner-contract-choices.md](owner-contract-choices.md), section
  3, take a person this far). A person with no team gets a line and no picker (see 4).
- The page reads the league's published contracts file. Nothing on the page is
  written back by looking around (step 14).

## 3. Steps

1. **Open the tab "Contracts" in the banner of `app.html`.** The page
   [`contracts.html`](../../../mouserat_trade-bud/frontend/contracts.html) opens on
   "My teams", with the banner on top and the heading "Contracts".
   Test: `test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_roster_table`;
   the banner: `test_desk_banner_browser.py`
   `test_each_person_sees_their_tabs_and_their_words_and_the_marked_tab_on_each_page_they_can_open`.
2. **Open the "Show" picker.** It lists "My teams", then the teams grouped by
   conference, then "Whole league" last. The teams stand in the one order of GM Desk
   (`Desk.byLeagueOrder`, #1107): the conference first, then the team's name, then its
   key. The front page and Compare with (step 16) use the same function, and so do the
   blocks of My teams and the rows of Whole league.
   Test: the same test as step 1; the order, on the page's source text:
   `test_the_whole_league_is_the_last_picker_entry_and_the_rows_follow_the_league_order`
   in [`test_contracts_page.py`](../../../tests/test_contracts_page.py); the function
   itself: `test_the_league_order_is_the_conference_then_the_name_then_the_key_with_none_last`
   in `tests/test_desk_banner_browser.py`; Compare with in the page's order:
   `test_compare_with_follows_the_league_order_of_the_pages_list`.
3. **Pick a team.** The page shows the team's heading and cap table, then
   "Players": one table of the whole roster, with the columns Player, Position, Age,
   Lineup, Contract, Seasons, Salary, next season (its season as the head) and Decision.
   Under it: "Seasons counts this one." and the line on a Minor's three seasons.
   Test: `test_one_team_shows_both_seasons_the_read_day_the_next_season_line_and_the_dead_money_by_drop`;
   the table: `test_one_table_holds_the_whole_roster_with_the_nine_columns_in_the_files_order`,
   `test_every_player_of_the_roster_stands_in_the_table_and_a_row_with_nothing_to_decide_has_an_empty_decision`.
4. **Sort the table.** A click on the head of Player, Position, Age, Lineup, Contract,
   Seasons or Salary sorts by it, and a second click turns the order round (aria-sort
   and the arrow say which). Next season and Decision do not sort. A row with no value
   stands last both ways, and the focus stays on the head. In the whole league, Team
   sorts in the league order (step 2).
   Test: `test_the_first_seven_heads_sort_with_aria_sort_and_the_last_two_do_not`,
   `test_each_sortable_head_sorts_both_ways_with_the_empty_cell_last_and_the_focus_on_the_head`,
   `test_position_sorts_in_the_files_order_and_lineup_in_starter_bench_ir_minors_order`,
   `test_the_team_head_of_the_whole_league_sorts_in_the_league_order_both_ways`.
5. **Look at a free agent of another team.** The Decision cell says "Private until
   the deadline" and has no button, and Seasons shows 1. "Keep" or "Let go" shows only
   once that team shares its choices or the deadline has passed.
   Test: `test_another_teams_free_agent_is_private_before_the_deadline_unless_that_team_shares`,
   `test_a_choice_of_another_team_that_is_private_shows_one_season`.
6. **Read a row.** The Player cell holds a button that opens the row, the name as a
   link to the player's profile in Fantrax (opens in a new tab, `noopener noreferrer`)
   and the NFL team. Seasons counts this season: 3 for a 1st, "3*" for a Minor, 1 for a
   free agent that nothing decides, 2 once kept, a dash once let go. A Minor's Decision
   cell says the games and the move ("Moves to 1st: the commissioners do it."); a Tag's
   says "Expiring", where it moves to and its status.
   Test: `test_a_minor_row_says_the_commissioners_make_the_move_and_a_tag_row_shows_its_reason_and_status`,
   `test_seasons_count_this_one_and_a_minor_shows_three_with_the_asterisk`,
   `test_a_pickup_shows_two_once_kept_and_a_dash_once_let_go`,
   `test_the_player_name_links_to_the_full_profile_with_noopener`; a move back to Minor:
   `test_a_move_back_to_minor_reads_back_to_minor_with_no_value_and_keeps_its_reason_status_and_line`.
7. **Open a row.** The button of 44 pixels (aria-expanded, its name holds the player's
   name) opens the row under itself, by a click or by Enter or Space; more than one
   can be open. It shows the salary range at the player's position: "Lowest", "Median"
   and "Highest", each with its salary, and a mark for the price. A price outside the
   range keeps the mark at the end and says "Above the highest salary now" or "Below the
   lowest salary now"; with no range: "No salary range for this position.". A row stays
   open after a save or a sort.
   Test: `test_a_row_opens_and_closes_by_click_and_by_key_and_more_than_one_can_be_open`,
   `test_a_free_agent_row_shows_its_cells_and_its_opened_row_the_price_and_the_bar_with_the_price_marked`,
   `test_a_price_above_below_or_inside_the_range_keeps_the_mark_at_the_end_and_says_which`,
   `test_an_open_row_stays_open_after_a_save_and_a_sort_but_not_after_the_reader_closes_it`.
8. **Click a filter button.** Three rows, all three at once, each button with the
   count it would show with the other two rows as they stand. Decision: "All", "To
   decide" (an open window, a team of the reader's own), and "Kept" and "Let go" (after
   the deadline, or in an open window for a team whose choices the reader may see: his
   own, or one that shares); the row is not drawn with no window. Contract: "All", "Free agents", "Contracts" (drawn only while
   the file holds a row on the Expiring list) and "Minors". Position: "All", "Offense"
   and its positions, "Defense" and its positions; a side releases its positions and a
   position releases its side. "To decide" stands only where the view holds a team of
   the reader's own. Pressing "Minors" sorts by Seasons with the rows due now on top.
   The number shown stands under the filters: "12 of 40 players", or "No player matches".
   Test: `test_the_filters_stand_in_three_rows_each_button_with_its_count_and_all_is_pressed`,
   `test_each_filter_shows_the_rows_its_count_says_and_only_those`,
   `test_the_three_rows_hold_at_once_each_count_is_what_its_button_would_show_and_no_match_is_said`,
   `test_pressing_a_side_then_a_position_of_the_other_side_keeps_both`,
   `test_pressing_a_side_releases_its_positions_and_a_position_releases_its_side`,
   `test_the_last_missing_position_of_a_side_turns_into_the_side_and_both_sides_are_all`,
   `test_all_releases_the_rest_and_a_second_press_releases_a_button_and_none_pressed_is_all`,
   `test_pressing_minors_sorts_by_seasons_with_the_rows_due_now_on_top`,
   `test_after_a_filter_the_pressed_button_has_the_focus_in_each_row`,
   `test_after_the_deadline_kept_and_let_go_take_the_place_of_to_decide`;
   the own-team rule:
   `test_a_view_with_no_team_of_the_readers_does_not_show_to_decide_and_one_with_a_team_does`.
9. **Type in "Search by name".** The rows whose name holds the text show, in any
   case, over the whole roster of the view, and the counts do not change.
   Test: `test_a_search_is_case_insensitive_reads_the_whole_roster_of_the_teams_in_view_and_leaves_the_counts_alone`;
   a filter then All, a search then a clear:
   `test_a_filter_then_all_and_a_search_then_a_clear_bring_the_whole_roster_back`.
10. **A filter or a search with no hit.** The table says "No player matches", and so
    does the count under the filters. A team with no player says "No players on this
    roster."; a league with none says "No players in the league." "Contracts" is not
    drawn before the Expiring list holds a row; the section "What the columns mean"
    says the day it opens.
    Test: `test_a_filter_and_a_search_that_match_nothing_say_no_player_matches_in_the_page_and_in_the_count`,
    `test_a_filter_with_no_hit_says_so_and_so_does_a_search_and_both_together`,
    `test_a_team_and_a_league_with_no_player_at_all_say_so_and_not_that_nothing_matches`,
    `test_contracts_is_drawn_only_while_a_row_is_on_the_expiring_list_and_the_columns_section_says_the_day`.
11. **Pick another view.** The filters go back to "All" and the search empties.
    Test: `test_a_new_view_puts_the_filter_back_on_all_and_empties_the_search`.
12. **Pick "Whole league".** The heading reads "Whole league" and the table has the
    same columns with "Team" in front, one row per player of every team in the league
    order. With no player at all: "No players in the league."
    Test: `test_the_whole_league_is_one_row_per_player_of_every_team_in_the_league_order`;
    the empty case:
    `test_a_team_and_a_league_with_no_player_at_all_say_so_and_not_that_nothing_matches`.
13. **Use the filters and the search on the league's rows.** They work on the rows
    of the whole league. At any width the league stays one table, which scrolls in its
    own frame on a phone with the Player column in view.
    Test: `test_the_filters_and_the_search_work_on_the_rows_of_the_whole_league`;
    `test_the_whole_league_stays_one_table_on_a_phone_that_scrolls_in_its_own_frame`.
    The closed section "What the columns mean" holds the texts of label, price and
    next season, Seasons, what a game is and that amounts are rounded:
    `test_what_the_columns_mean_is_one_closed_section_and_the_question_marks_of_the_cards_are_gone`.
14. **Looking around writes nothing.** Picking a view, a filter, a search or the
    whole league sends no write to the backend.
    Test: `test_looking_around_the_page_writes_nothing_to_the_backend`,
    `test_the_filters_the_search_and_the_whole_league_write_nothing`.

15. **Read "Where the team stands"** (#1107), in the view of one team, under the
    lists and above the dead money. It reads the front page's file, `data/overview.json`,
    and shows, for the team, its league rank at each position as a radar and a table
    (Position, League rank, From middle, Players), the average age, and two buttons
    in the group "Players counted", "Contract players only" (pressed at the start) and
    "All players", with the front page's note line and "The values are those of
    Trade-Bud's balanced setting." The switch changes the age, the radar, its table
    and the team compared, and nothing outside the panel. The radar's label says every
    rank in words. The panel names no need, no surplus and no action; it shows where the
    team stands and the choice is the owner's.
    Test: `test_the_panel_stands_in_the_view_of_one_team_under_the_player_lists_and_nowhere_else`,
    `test_the_switch_the_note_the_age_and_compare_with_open_on_contract_players_and_nobody`,
    `test_the_radar_is_drawn_in_the_svg_namespace_with_the_numbers_of_the_drawing_and_the_two_colors`,
    `test_the_label_of_the_radar_says_every_rank_in_words_and_the_table_matches_it`,
    `test_the_switch_changes_the_age_the_radar_its_table_and_the_team_compared_and_nothing_outside_the_panel`,
    `test_a_click_or_a_choice_in_the_panel_keeps_the_keyboard_focus_where_it_was`;
    on the source text, in `test_contracts_page.py`:
    `test_the_panel_has_no_word_of_need_surplus_or_what_to_do`.
16. **Compare with another team.** The list starts on "Nobody" and holds the other teams
    in the league order. A team chosen is a white line in the radar and its ranks are in
    the label. Another team chosen in the page's list keeps the switch and puts Compare
    with back on "Nobody".
    Test: `test_a_team_compared_is_a_white_line_and_its_ranks_are_in_the_label_and_nobody_takes_it_away`,
    `test_another_team_chosen_in_the_page_keeps_the_switch_and_puts_compare_with_back_on_nobody`.
17. **A position with nothing valued or with no values.** At a position where no player
    of the set is valued, the rank stays the last one and a line says so: "No contract
    player is valued at DL, so the team ranks last there." (with "All players": "No
    player"). Where a position has no values, the table shows a dash, the radar has no
    point for it and a line says "No player values for DL this week."; at every position
    there is no radar and one line: "The player values could not be read, so no rank is
    shown."
    Test: `test_a_position_nobody_on_the_team_is_valued_at_keeps_the_rank_and_gets_a_line_that_names_it`,
    `test_two_such_positions_have_a_line_each_in_the_order_of_the_radar`,
    `test_a_position_with_no_values_has_a_dash_no_point_and_a_line_and_the_rest_of_the_radar_stays`,
    `test_a_half_with_one_point_is_a_dot_with_no_fill_and_never_a_fill_through_the_middle`,
    `test_a_team_with_no_values_at_any_position_has_no_radar_and_one_line`.
18. **A phone.** At 390 pixels the page does not scroll sideways, the roster table
    scrolls in its own frame with the Player column in view, the three filter rows
    stand under 300 pixels (each row one line of buttons that scrolls in its own
    strip), every row can be open and read without scrolling sideways, and each
    control is 44 pixels high.
    Test: `test_at_390_pixels_the_page_does_not_scroll_sideways_the_table_does_and_each_button_is_44_high`,
    `test_at_390_pixels_every_row_can_be_open_and_read_without_scrolling_sideways`,
    `test_at_390_pixels_the_panel_does_not_scroll_the_page_sideways_and_each_control_is_44_pixels_high`.

Count: 18 steps, 18 with a test, 0 with no test.

## 4. When it goes another way

- **No sign-in:** the page sends the person to `app.html` to sign in.
  Test: `test_a_person_with_no_session_is_sent_to_sign_in`.
- **A person with no team:** "You own no team in GM Desk, so there are no contracts
  for you to see." No row, no picker and no control show, so steps 1 to 18 hold
  only for an owner with a team.
  Test: `test_a_person_with_no_team_is_told_so_and_sees_no_card_no_picker_and_no_control`.
- **A failed read:** "The contracts could not be read. Try again later." The page
  never looks empty.
  Test: `test_a_failed_read_says_the_contracts_could_not_be_read_and_never_looks_empty`.
- **A file the page cannot use** shows as a failed read.
  Test: `test_a_file_the_page_cannot_use_shows_as_failed`.
- **The overview file is not read, or holds nothing for the team:** the panel says
  "Where the team stands could not be read. Try again later." and the rest of the page
  works as before. Until the file has come, the panel says "Loading…".
  Test: `test_a_file_that_is_not_read_or_holds_nothing_for_the_team_says_so_and_the_page_works_as_before`,
  `test_until_the_file_has_come_the_panel_says_loading_and_the_rest_of_the_page_is_there`.
- **A failed `getSession`:** the page shows the error and stays: neither "loading"
  nor a move to `app.html`. While the session still stands in the tab, the banner
  says "Your sign-in could not be checked. Reload the page." beside "Sign out", with
  no "Sign in with Discord" button.
  Test: `test_a_getsession_that_fails_shows_the_error_and_neither_loading_nor_sign_in`
  (the page) and, for the banner on each page,
  `test_a_session_that_could_not_be_checked_says_so_with_sign_out_and_no_sign_in`
  in `tests/test_desk_banner_browser.py`.

## 5. Done

The owner has read the contracts of the team or the league they came for: what is
due, the price and the choice of each free agent where it is shown, and each salary
against the range for its position. The result stays on the page until another
view is picked. Nothing is saved, and the same file can be read again on any visit.

## 6. Open questions

1. **A choice of another team before the deadline.** The page shows "Private until
   the deadline" and no more. How an owner learns that a team has shared its choices
   is not in the record.
2. **"Due or decided" on the league table.** The record says what the column holds
   only through the test of the table. Whether an owner reads it as a list to act on
   is not in the record.
3. **Another team's choice after the deadline.** The page shows "Kept", "Let go" or
   "Choices are being published" (step 16 of
   [owner-contract-choices.md](owner-contract-choices.md)). What the owner does with
   it is not in the record.
