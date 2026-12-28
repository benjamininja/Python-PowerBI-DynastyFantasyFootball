# Journey: an owner sees cap room and Dead Money, this season and next

Part of the journeys of [README.md](../README.md), written by
[#1053](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1053).
Read from the pages' code and tests on `main` at `6992551`, 2026-12-28. The
tests are read, not run. Nothing was seen live: a builder cannot sign in.

A test named here runs on made-up data and a fake backend, in a browser
(`_browser` files) or on the page's source text (`static`). The names are in
`tests/`.

## 1. Who and when

The [owner](../personas.md#owner). The owner comes to see what room the team has
under the cap, what Dead Money still counts against it, and what each charge
is: "One place for their contracts, cap and dead money, with the record behind
each number"
([personas.md](../personas.md), Owner, "What they need";
[#868](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/868),
Why). The owner comes at any time of the season, and the page works the same in
every state of the window.

## 2. Before the first step

- The person has signed in with Discord and is linked to at least one team
  (steps 1 to 4 of [owner-contract-choices.md](owner-contract-choices.md), section
  3, take a person this far). Without a team the Contracts page shows a line and
  no figure.
- The figures of the cap table and of the drops are the league's published ones.
  The page adds up none of them
  ([`test_contracts_page.py`](../../../tests/test_contracts_page.py)
  `test_the_page_adds_up_no_figure_it_prints_in_the_cap_table_or_the_dead_money_charges`,
  static). The one figure the page works out is the line about next season's cap
  room with the kept players (step 3).

## 3. Steps

1. **Click the tab "Contracts" in the banner of `app.html`.** The page
   [`contracts.html`](../../../mouserat_trade-bud/frontend/contracts.html) opens
   on "My teams", with the banner on top and the tab marked as the current page.
   Test: the tab, static:
   [`test_desk_banner.py`](../../../tests/test_desk_banner.py)
   `test_the_one_list_of_tabs_names_and_lines_and_who_sees_each`; the tab and the
   mark, in a browser:
   [`test_desk_banner_browser.py`](../../../tests/test_desk_banner_browser.py)
   `test_each_person_sees_their_tabs_and_their_words_and_the_marked_tab_on_each_page_they_can_open`;
   the page:
   [`test_contracts_page_browser.py`](../../../tests/test_contracts_page_browser.py)
   `test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_due_cards`.
2. **Read a team's block.** Under the team's name it shows "This season <id>" and
   three figures for that season: "Cap room", "Salaries counted" and "Dead
   money". "Cap room" and "Dead money" each have a "?" button. A click on a "?"
   opens a text; for "Cap room": "The cap left after the salaries counted and the
   dead money, with any reinvestment the team bought added, as the league's ledger
   figures it. This page does not work it out." For "Dead money": "Cap still charged for
   players dropped earlier. Each charge is listed under Dead money by drop on a
   team's own view."
   Test: `test_contracts_page_browser.py`
   `test_an_owner_opens_on_my_teams_with_the_head_the_window_the_overview_and_the_due_cards`;
   the "?": `test_a_question_mark_opens_on_a_click_and_closes_on_a_second`.
3. **Read the line for next season.** The block has "Next season's cap room with
   the kept players: $…." It starts at the published room of next season and
   takes off the price of each free agent the owner has chosen to keep. With a
   kept player that has no price it reads "… not known. No price yet for
   <name>."
   Test: `test_contracts_page_browser.py`
   `test_an_owner_saves_a_choice_changes_it_and_next_seasons_cap_room_moves_by_the_kept_price`;
   the unknown case:
   `test_a_kept_copy_with_no_price_makes_next_seasons_room_not_known_and_names_that_player`;
   after the deadline the kept prices still come off:
   `test_after_the_deadline_there_is_no_button_but_the_kept_prices_still_come_off_next_seasons_room`.
4. **Click "See".** The team's view opens, and the picker shows the team. The
   view has the team's name as a heading and a table. The head row reads "This
   season <id>" and "Next season <id>". The rows read "Cap", "Salaries counted",
   "Dead money" and "Cap room", then "IR salary, not counted" and "Minors
   salary, not counted", which show "—" for next season. A row "Reinvestment"
   shows only when a season's reinvestment is not zero.
   Test: `test_contracts_page_browser.py`
   `test_one_team_shows_both_seasons_the_read_day_the_next_season_line_and_the_dead_money_by_drop`;
   the zero rule and a negative room:
   `test_a_team_with_no_drop_a_team_with_nothing_due_and_a_team_with_no_cap_each_say_so`.
5. **Click the "?" on the "Cap room" or "Dead money" row.** The same help text
   opens beside the row.
   Test: `test_contracts_page_browser.py`
   `test_the_question_marks_stand_at_the_cap_table_rows_of_a_team_view`.
6. **Read the lines under the table.** "Salaries from the roster read on <date
   and time> ET. They cover both seasons.", then "Dead Money as of <day>", then a
   sentence for next season: on the owner's own team "Next season counts the
   contracts already set for it. The line below takes off the free agents you
   keep.", on another team "Next season counts the contracts already set for it,
   and no free agents yet." Where the day of the roster read is not recorded:
   "The day of the roster read is not recorded for these salaries." Where the
   Dead Money day is missing or not a real day: "Dead Money as of unknown".
   Test: `test_contracts_page_browser.py`
   `test_one_team_shows_both_seasons_the_read_day_the_next_season_line_and_the_dead_money_by_drop`;
   the unknown day: `test_a_missing_blank_or_unreadable_day_reads_unknown_never_a_guess`;
   the day as the file holds it: `test_the_day_is_written_as_the_file_holds_it`;
   the roster-read sentence with no day:
   `test_a_team_with_no_drop_a_team_with_nothing_due_and_a_team_with_no_cap_each_say_so`.
7. **Open "Dead money by drop (<n>)".** The list is closed until opened. Each drop
   shows the player's name and position, "Dropped <date>. Contract <id>, salary
   $….", and one line per season: "<season>: <rate> of salary, $…". Where the
   contract was not read from a roster: "Contract assumed: it was not read from a
   roster." A name that is missing reads "Unnamed player". Under the list's
   heading the line "Dead Money as of <day>" shows again.
   Test: `test_contracts_page_browser.py`
   `test_one_team_shows_both_seasons_the_read_day_the_next_season_line_and_the_dead_money_by_drop`.
8. **A team with no drop.** The heading reads "Dead money by drop (0)", and the
   opened list says "No dead money charges."
   Test: `test_contracts_page_browser.py`
   `test_a_team_with_no_drop_a_team_with_nothing_due_and_a_team_with_no_cap_each_say_so`.
9. **A team with no cap figures.** Where the file has none: "The cap figures are
   not available for this team."
   Test: the same test as step 8.
10. **Keep a free agent while the team's view is open.** The line "Next season's
    cap room with the kept players" moves. The cell "Cap room" in the "Next
    season" column of the table does not: it stays the published figure.
    Test: `test_contracts_page_browser.py`
    `test_the_cap_room_of_a_team_view_moves_by_the_kept_price_too`.
11. **Look at another team.** Its view shows the same table and drops. It shows
    no line about kept players and no share switch, and another team's kept
    player never moves this owner's room.
    Test: `test_contracts_page_browser.py`
    `test_another_teams_kept_player_never_moves_the_readers_cap_room_or_shows_a_line`.

## 4. When it goes another way

- **No sign-in, no team, a failed read:** as in
  [owner-contract-choices.md](owner-contract-choices.md), 4. The same tests hold
  them.
- **The window is not open or has no deadline.** The cap and Dead Money parts
  are the same. Only the line "<saved> of <m> choices saved." replaces "<n> of
  <m> choices left to make."
  Test: `test_contracts_page_browser.py`
  `test_with_no_window_row_the_overview_says_what_is_saved_not_what_is_left`.
- **A dead-money figure with no day.** Step 6.
- **A signed-in person with no team** (a commissioner or an app admin who owns
  none, for one) sees the "no team" line and no figure.
  Test: `test_contracts_page_browser.py`
  `test_a_person_with_no_team_is_told_so_and_sees_no_card_no_picker_and_no_control`.

## 5. Done

The owner reads this season's and next season's room, Dead Money and salaries
counted for the team, each with its day, and can open each drop that makes up
the Dead Money, with its date, contract and charge per season. The result can
be read again on the same page for any team the picker lists, and nothing on
it is written back. Looking around writes nothing to the backend
(`test_contracts_page_browser.py`
`test_looking_around_the_page_writes_nothing_to_the_backend`).

## 6. Open questions

1. **A second place shows cap room.** The trade tool's team cards also print
   "Cap Room" and "Next Season Cap Room" with a "Dead Money as of" line
   ([owner-weigh-a-trade.md](owner-weigh-a-trade.md), step 10). Whether an owner
   reads the two against each other is not in the record.
2. **A drop on the owner's own view versus another's.** The help text says "on a
   team's own view"; the list shows on any single team's view
   (`test_contracts_page_browser.py`
   `test_a_team_with_no_drop_a_team_with_nothing_due_and_a_team_with_no_cap_each_say_so`
   opens it on another team). Whether the words mean a view of one team is not
   in the record.
3. **Locked decisions and next season's contracts** are still open work
   ([#964](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/964);
   [personas.md](../personas.md), Owner, "What they do today").
