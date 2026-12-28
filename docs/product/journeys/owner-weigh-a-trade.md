# Journey: an owner weighs a trade in the trade tool

Part of the journeys of [README.md](../README.md), written by
[#1053](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1053).
Read from the pages' code and tests on `main` at `6992551`, 2026-12-28. The
tests are read, not run. Nothing was seen live.

A test named here runs on made-up data and a fake backend, in a browser
(`_browser` files) or on the page's source text (`static`). The names are in
`tests/`. Short forms used below:

- `AB` is [`test_app_page_browser.py`](../../../tests/test_app_page_browser.py);
- `AS` is [`test_app_page.py`](../../../tests/test_app_page.py);
- `TB` is [`test_trade_page_browser.py`](../../../tests/test_trade_page_browser.py);
- `CC` is [`test_cap_consumers.py`](../../../tests/test_cap_consumers.py), class
  `TestWhatIfText`, which reads the page's source text and does not run it.

## 1. Who and when

The [owner](../personas.md#owner), or anyone who opens the page: the trade tool
needs no sign-in. The owner comes when a trade is on the table and wants "each
team's surplus and need, and what a trade does to both caps"
([personas.md](../personas.md), Owner, "What they need", "Information for a trade,
and no verdict";
[ADR-0012](../../adr/0012-static-export-for-trade-bud.md)). The choice stays the
owner's.

## 2. Before the first step

- Nothing. The page asks no sign-in and reads the published files that the site
  holds. The words in step 1 stand on `app.html` signed out and signed in.
- A trade is within one conference. The two team pickers follow that rule (step 8).

## 3. Steps

1. **Open `app.html`, or the site's address.** The banner shows the tab "Trade-Bud"
   with the line "What a trade changes". Signed out and signed in alike: the tab is
   open to everyone, and it is drawn before the session is read.
   Test: `AB`
   `test_the_trade_tools_entry_shows_signed_out_and_opens_the_trade_page_and_the_link_goes_back`,
   `test_the_trade_tools_entry_shows_signed_in_too_and_opens_the_trade_page_with_no_sign_in`;
   the tab, static: `test_desk_banner.py`
   `test_the_one_list_of_tabs_names_and_lines_and_who_sees_each`.
2. **Click the tab "Trade-Bud".** The page [`trade.html`](../../../mouserat_trade-bud/frontend/trade.html)
   opens with the title and heading "GM Desk: Trade-Bud", the line "Dynasty trade
   diagnostic." and the link "Back to GM Desk". The page asks the backend for
   nothing.
   Test: the same two `AB` tests; the link back, static: `AS`
   `test_the_trade_page_links_to_gm_desk_and_app_html_is_named_gm_desk`.
3. **Read the status line under the heading.** "● Data as of <time>."
   Test: no test.
4. **The tab "Positional Overview" is open.** It shows a table with the columns
   "Team", "Cap $ Remaining" and one per position, chips "All Teams" and one per
   division, "Players counted" with "Contract players only" and "All players" and a
   note, and "Valuing on" with "Contending", "Balanced" and "Future-Focused".
   Test: `TB`
   `test_the_overview_shows_every_name_as_written`,
   `test_the_page_opens_on_contract_players_only_between_the_division_and_the_stance_chips`.
5. **Click a division chip or a column heading.** The rows filter or sort, and an
   arrow shows the sort.
   Test: `TB` `test_the_overview_filters_by_division_and_sorts_by_each_column`.
6. **Click "All players" or "Contract players only", or a stance chip.** The ranks
   change. The division, the sort and the other setting stay.
   Test: `TB`
   `test_a_click_on_all_players_shows_the_other_files_ranks_and_a_click_back_the_first`,
   `test_the_stance_the_division_and_the_sort_stay_when_the_set_changes_and_the_set_stays_when_the_stance_changes`.
7. **Read "Dead Money as of <day>" under the table.** Where the day is missing or
   not a real day it reads "Dead Money as of unknown". A position with no player
   values shows "-" and the line "No player values for <positions>: no rank is shown
   there."; with none at any position: "The player values could not be read, so no
   rank is shown."
   Test: `TB`
   `test_the_day_of_the_dead_money_shows_beside_every_cap_room`,
   `test_a_blank_or_unreadable_day_shows_as_unknown_never_a_guess`,
   `test_a_position_with_no_player_values_shows_dashes_and_a_line_names_it`,
   `test_player_values_missing_at_every_position_say_so_and_show_no_rank`.
8. **Choose a team in "My Team".** The other picker, "El Otro Equipo (The Other
   Team)", lists the teams of the same conference only. The overview narrows to the
   division.
   Test: `TB` `test_the_two_drop_downs_follow_the_conference_and_show_names_as_written`.
9. **Choose a team in "El Otro Equipo (The Other Team)".** The labels name both
   teams: "<team> gives", "<team> receives (from <team>)" and "<team> trades away:".
   Test: the same test as step 8.
10. **Click the tab "Trade Analysis".** It shows "My Profile" and "El Otro Perfil",
    each with the stance chips and the lines "Avg age on contract", "Risk
    threshold", "Trade activity", "Waiver activity" and "Free-agency activity", and
    a cap card per team: "Cap Room", "Cap Room After Trade", "Next Season Cap
    Room", "Next Season Cap Room After Trade", "Assumes received players go on the
    active roster." and "Dead Money as of <day>".
    Test: the cards: `TB`
    `test_the_profile_cards_show_their_values_as_written_and_the_stance_chips_work`;
    the two next-season lines and the assumption, static only: `CC`
    `test_the_card_has_the_two_next_season_lines`,
    `test_the_card_states_its_assumption_on_both_teams`. No browser test reads the
    values of the next-season lines.
11. **Read the two small tables.** Each has "Pos", "Rank", "Count" and "Signal", and a
    line "Ranks count <set>. Change it on Positional Overview." A dash sorts as the
    worst value. With no "My Team" chosen the tables are empty.
    Test: `TB`
    `test_the_two_small_tables_follow_the_set_and_a_line_under_them_names_it`,
    `test_a_dash_sorts_as_the_worst_value_in_the_two_small_tables`,
    `test_two_dashes_in_a_small_table_keep_the_order_of_the_positions`,
    `test_the_two_small_tables_empty_with_no_my_team_and_follow_the_set_when_one_is_chosen_again`.
12. **Click a stance chip.** On "My Profile" every value reprices and the overview
    follows. A chip on "El Otro Perfil" moves no number. The set of players counted
    stays.
    Test: `TB`
    `test_the_profile_cards_show_their_values_as_written_and_the_stance_chips_work`;
    the set stays:
    `test_the_two_small_tables_follow_the_set_and_a_line_under_them_names_it`.
13. **Click a row of "<team> gives" or "<team> receives (from <team>)".** The row is
    picked. The basket lists "<name> (age <n>) — <salary> (<value>)" or
    "<year> R<round>" for a pick. "Give: <n>" and "Receive: <n>" move. The page
    shows one line, "This trade favors my team by <n>%." or "This trade favors El
    Otro Equipo by <n>%." The cap cards move by the swap.
    Test: `TB`
    `test_both_baskets_and_the_trade_result_work_with_special_characters_in_a_player_name`,
    `test_players_with_no_id_can_be_added_to_a_trade_and_removed`.
14. **Click a column heading of the two asset tables.** The table sorts.
    Test: `TB`
    `test_both_baskets_and_the_trade_result_work_with_special_characters_in_a_player_name`.
    That test clicks the "Name" heading only.
15. **Click a picked row or the "✕".** The asset leaves the basket. With both
    baskets empty the page says "Add assets to both sides to see the trade
    diagnostic."
    Test: the same two tests as step 13.
16. **The two sides total the same.** The page says "This trade is even."
    Test: no test.
17. **A pick whose year has no price of its own.** The page says "No price for
    <year> picks yet. They are priced like <year> picks."
    Test: `TB`
    `test_a_line_names_a_pick_year_with_no_price_of_its_own_and_is_not_there_without_one`.
18. **Change a team with a basket full.** Both baskets and the four labels reset.
    The old team's rows go at once, and a late answer for the old team does not come
    back.
    Test: `TB`
    `test_a_dropped_other_team_takes_its_player_out_of_the_receive_basket`,
    `test_a_team_set_back_to_the_empty_choice_resets_the_four_labels`,
    `test_the_old_teams_rows_go_at_once_and_a_late_list_does_not_come_back`.
19. **Click "Back to GM Desk".** `app.html` opens, signed out.
    Test: `AB`
    `test_the_trade_tools_entry_shows_signed_out_and_opens_the_trade_page_and_the_link_goes_back`.

Count: 19 steps, 17 with a test, 2 with no test (steps 3 and 16). In step 10 the
next-season lines have static tests only.

## 4. When it goes another way

- **A failed load.** The status line reads "● could not load data files".
  Test: `TB` `test_a_failed_load_says_so_in_text`; with one of the two files missing
  the page says the load failed and shows no rank:
  `test_one_of_the_two_files_missing_says_the_load_failed_and_shows_no_rank`.
- **A team of another conference.** The pickers do not offer one. The page's code
  holds the line "Trades are only allowed within a conference." for a pair that
  would cross, and the pickers do not reach it.
  Test: no test.
- **No sign-in and no role.** None is asked for. The page is the same for everyone.

## 5. Done

The owner has read what a trade does to both teams: the ranks by position, the cap
room now and after the trade, next season's cap room after the trade, and the one
line that totals the two sides. The result is on the page only. The page saves no
trade and sends none; the choice stays the owner's.

## 6. Open questions

1. **A verdict on the page.** The line "This trade favors <side> by <n>%." names a
   side. [personas.md](../personas.md), Owner, "What they need" says "Information
   for a trade, and no verdict", and
   [PRINCIPLES.md](../../PRINCIPLES.md) principle 2 says the tools "never decide for
   you". Whether that line is a verdict is the owner's or the planner's to rule. This
   page quotes the line and does not choose.
2. **Cap room in two places.** The trade cards and the Contracts page both show cap
   room and a Dead Money day
   ([owner-cap-and-dead-money.md](owner-cap-and-dead-money.md), "Open questions", 1).
   Whether an owner reads the two against each other is not in the record.
3. **Gaps with no test.** The status line "Data as of" (step 3) and "This trade is
   even." (step 16) have no test, and the next-season lines of the cap card have
   static tests only (step 10). Whether to add tests is for the planner to ask, one
   ticket for each.
