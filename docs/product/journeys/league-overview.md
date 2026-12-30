# Journey: a person reads the league at a glance on GM Desk's front page

Part of the journeys of [README.md](../README.md), written for
[#999](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/999).
Read from the page's code and tests on the branch of its pull request, 2026-12-29. The
tests are read, not run. Nothing was seen live: a builder cannot sign in.

A test named here runs on made-up data and a fake backend, in a browser
(`_browser` files) or on the page's source text (`static`). The names are in
`tests/`. Every test of this page is in
[`test_app_page_browser.py`](../../../tests/test_app_page_browser.py) unless the step
says otherwise. Each browser test sets the clock.

## 1. Who and when

Anyone: a visitor with no sign-in, an [owner](../personas.md#owner), a
[commissioner](../personas.md#commissioner) or an [app admin](../personas.md#app-admin).
The page is the front page of GM Desk
([`app.html`](../../../mouserat_trade-bud/frontend/app.html)) and is open to everyone.
A person comes to see what is next in the league (a lineup, the keep choices, the new
season), and how the 28 teams stand: cap room, age, activity and the rank at each
position. The page reads one published file, `data/overview.json`, and works out no
figure ([PRINCIPLES.md](../../PRINCIPLES.md) principles 2 and 4).

## 2. Before the first step

- Nothing. No sign-in is needed to read the dates and the table.
- A signed-in person gets, beside the dates, a panel for what they hold (step 7). The
  roles and teams are the ones the banner's script has read already
  ([`desk.js`](../../../mouserat_trade-bud/frontend/desk.js)).

## 3. Steps

1. **Open the site's address.** `index.html` sends the visitor on to `app.html`. The
   banner stands on top, and its first line, at the left above the logo, is the link
   "← All leagues": it leads, in the same tab, to the page of the three leagues, and
   shows for everyone, the visitor included (#1154). The first tab is "Overview" with
   the line "The league at a glance". Under it, "Loading…" until the file is read.
   Link, static, in [`test_desk_banner.py`](../../../tests/test_desk_banner.py):
   `test_the_portal_link_is_the_first_thing_in_the_banner_and_is_drawn_before_the_session_is_read`;
   in the browser, in [`test_desk_banner_browser.py`](../../../tests/test_desk_banner_browser.py):
   `test_the_link_back_to_the_three_leagues_shows_first_at_the_left_above_the_logo_for_everyone`
   and `test_a_click_opens_the_portal_in_the_same_tab_and_the_way_back_keeps_the_sign_in`;
   for a visitor, who has no sign-in to keep:
   `test_a_visitor_sees_the_link_back_to_the_three_leagues_and_a_click_and_the_way_back_leave_him_signed_out`.
   Test: `test_the_sites_root_lands_on_gm_desk`; `test_loading_shows_until_the_file_is_read`;
   the tab's line, static:
   [`test_desk_banner.py`](../../../tests/test_desk_banner.py)
   `test_the_one_list_of_tabs_names_and_lines_and_who_sees_each`.
2. **Read "Coming up".** The page drops each date that has passed by the reader's own
   clock, puts the nearest first, keeps only the nearest lineup, and shows six lines at
   most. A line has the day in Eastern time (for example "Dec 31") with the distance
   under it ("today", "tomorrow", "in N days" up to 20 days, then "in N weeks"), a
   title, a sentence and links. A plain day (the new season's start) prints as it
   stands, in any time zone.
   Test: `test_a_past_date_is_gone_the_nearest_stands_first_and_one_lineup_shows`;
   `test_a_plain_day_prints_the_same_day_in_every_time_zone`.
3. **Read the words for who you are.** An owner of a team reads "Set your lineup for
   week N" (the last: "Set your last lineup") with the mark "You", and "Keep or let go
   your free agent pickups" with a link to the Contracts page. Everyone else reads
   "Week N starts" and "The keep choices close". Each line links the bylaws section
   that governs it (Sec. 4, 12 or 13).
   Test: `test_a_visitor_and_an_owner_read_different_words_and_links`;
   `test_the_last_lineup_reads_its_own_words_for_an_owner_and_a_visitor`;
   `test_a_lineup_before_the_playoffs_points_at_section_4_and_a_playoff_one_at_section_13`;
   each anchor, static: [`test_app_page.py`](../../../tests/test_app_page.py)
   `test_each_anchor_of_a_bylaws_link_is_the_anchor_of_a_heading_of_the_bylaws`.
4. **A commissioner of football reads the moves due.** One line stands first for each
   list of the contract moves that is due now: "N contracts to move from Minor to 1st"
   or "N contracts to move back to Minor", with the mark "Commissioners" and "The
   commissioners make these moves in Fantrax." A visitor and an owner see none of it.
   Test: `test_a_commissioner_sees_the_two_lines_of_moves_first_and_a_visitor_does_not`.
5. **With no date left,** the panel says "No date is set yet."
   Test: `test_with_no_date_left_the_panel_says_so`.
6. **Read the panel beside it, signed out.** "For league members": "Contracts", "Every
   roster with its contracts, cap room and Dead Money. Owners keep or let go their
   pickups there." and "The sign-in lasts for this tab only. Closing the tab signs you
   out."
   Test: `test_the_visitors_panel_names_contracts_and_the_sign_in_lasts_for_the_tab_only`;
   no request but the session's:
   `test_a_visitor_sees_the_dates_and_the_table_and_the_backend_is_asked_for_nothing`.
7. **Sign in and read the panel for what you hold.** An owner reads "Your teams": each
   team's name as a link to the Contracts page on that team, its cap room and the
   line of its highest and lowest position, in the league order (the conference, then
   the name, then the key: `Desk.byLeagueOrder`, #1107; by team key where the overview
   file could not be read); then "What you can do". A person with a
   role and no team reads "What you can do" alone. A person with neither reads "You
   have no team here" and how to ask a commissioner to link the Discord account.
   Test: `test_each_person_signed_in_sees_their_own_roles_and_nothing_more`;
   `test_a_team_in_the_panel_of_an_owner_links_to_its_contracts_with_its_cap_room_and_its_line`;
   the order:
   `test_your_teams_and_the_table_stand_in_the_league_order_conference_then_name`,
   `test_where_the_overview_could_not_be_read_the_own_teams_stand_by_team_key`;
   a commissioner of another league:
   `test_a_commissioner_of_another_league_does_not_see_the_review_link_and_the_link_names_the_page`.
8. **Read the league, team by team.** One row per team: cap room, age, activity,
   "Pieces out / in", then the rank at the seven positions, 1st to 28th. The page opens
   on all teams and on "Contract players only", in the league order (the conference,
   then the team's name). Under a team's
   name: its highest and lowest position, the first in the file on a tie. Money reads
   in millions with one decimal.
   Test: `test_the_league_table_opens_on_all_teams_contract_players_and_the_team_name`;
   `test_the_line_under_a_name_takes_the_first_position_of_the_file_on_a_tie`;
   `test_money_reads_in_millions_with_one_decimal_and_a_missing_figure_says_so`.
9. **Click a conference button, or "All players".** A conference hides rows, and a
   rank stays the rank in the whole league. "All players" counts the free agent
   pickups in the ranks and the age; "Contract players only" leaves them out. The
   cap room and the pieces do not change.
   Test: `test_the_filter_of_teams_hides_rows_and_a_rank_stays_the_rank_in_the_whole_league`;
   `test_the_filter_of_players_changes_the_ranks_and_the_age_and_not_the_cap_room_or_the_pieces`.
10. **Click a heading.** The table sorts, with an arrow and `aria-sort`. The first
    click sorts cap room, activity and pieces from the highest, every other column
    from the lowest; a second click turns it round. A missing value comes last both
    ways, and ties go by the league order. The Team heading sorts by the league order
    itself, and its second click is the reverse.
    Test: `test_each_heading_sorts_both_ways_with_a_missing_value_last_and_ties_by_name`;
    `test_a_tie_in_any_column_and_a_missing_value_fall_back_to_the_league_order`;
    `test_a_null_age_reads_not_available_and_sorts_last`.
11. **Read the shading.** A rank in the top third is bold and tinted, one tint for the
    offense and one for the defense. A position with no values shows a dash and no
    tint.
    Test: `test_a_rank_in_the_top_third_is_bold_and_tinted_by_its_side_and_by_top_third_alone`;
    `test_a_position_with_no_values_shows_a_dash_and_no_tint`.
12. **Click a team's name (a person who owns a team).** The Contracts page opens on
    that team. A name that the file does not hold opens "My teams". A visitor's names
    are plain text, and an owner's own team has "(yours)" after it.
    Test: `test_a_team_link_opens_the_contracts_page_on_that_team`;
    `test_an_owner_has_a_link_on_every_name_and_yours_on_his_own_and_a_visitor_has_none`;
    the Contracts page's side:
    [`test_contracts_page_browser.py`](../../../tests/test_contracts_page_browser.py)
    `test_the_address_names_the_team_the_page_opens_on_when_the_file_holds_it_and_my_teams_otherwise`.
13. **Open "What the columns mean".** Five texts (Cap room, League rank, Age, Activity,
    Pieces out / in) and the dates of the data: rosters (day and time, Eastern), Dead
    Money, activity and pieces (day), and the player values (the week to a day). A date
    that is null reads "unknown".
    Test: `test_the_closed_line_opens_the_five_texts_and_the_dates`.
14. **Read the footer.** The credit for the player values, in the words of the trade
    tool's footer.
    Test: `test_the_footer_credits_the_player_values`.
15. **Looking around writes nothing.** The page keeps nothing between visits and sends
    nothing to the backend.
    Test: `test_the_page_keeps_nothing_between_visits_and_writes_nothing_to_the_backend`;
    static: `test_the_page_reads_one_static_file_and_no_table_but_the_two_the_banner_reads`
    and `test_the_words_need_and_surplus_are_not_on_the_page_and_nothing_says_what_to_do_with_a_team`.

Count: 15 steps, 15 with a test, 0 with no test.

## 4. When it goes another way

- **The file cannot be read,** or is not the overview: "The overview could not be read.
  Try again later." The league panel stays hidden, and the panel for the reader still
  works.
  Test: `test_a_failed_read_of_the_file_says_so_and_the_panel_of_the_reader_still_works`;
  `test_a_file_that_is_not_the_overview_counts_as_a_failed_read`.
- **The roles cannot be read.** The panel says "Your roles could not be read. Try
  again later." and nothing else; the dates and the table stay.
  Test: `test_roles_that_cannot_be_read_say_so_and_the_banner_says_only_signed_in`.
- **A figure that is null** reads "Not available"; a position with no values shows a
  dash.
  Test: `test_money_reads_in_millions_with_one_decimal_and_a_missing_figure_says_so`;
  `test_a_position_with_no_values_shows_a_dash_and_no_tint`.
- **The sign-in does not finish,** or Discord has not verified the email: the two
  messages stand in the visitor's panel, and the library that does not load shows its
  own line.
  Test: `test_a_callback_whose_code_cannot_be_exchanged_says_the_sign_in_did_not_finish`;
  `test_an_unverified_discord_email_is_told_to_verify_and_the_address_is_cleaned`;
  `test_a_library_that_does_not_load_says_so_and_the_banner_still_shows_the_tabs_open_to_everyone`.
- **A small screen.** At 390 pixels nothing scrolls sideways (the table scrolls inside
  its own frame, with the team's name fixed on the left) and every button is 44 pixels
  high or more.
  Test: `test_at_390_pixels_nothing_scrolls_sideways_and_every_button_is_44_pixels_high`.

## 5. Done

The person has read what is coming up in the league and how the teams stand, with
every figure from the published file and the page's own words for it. The result stays
on the page until the next visit; nothing is saved.

## 6. Open questions

1. **The calendar.** The page lists the league's dates and sets none: a date that a
   person sets is the calendar's own ticket and is not built.
2. **Whether an owner needs the ranks as a verdict.** The page shows ranks and gives no
   verdict or badge ([PRINCIPLES.md](../../PRINCIPLES.md) principle 2). Whether an
   owner reads them as one is not in the record.
3. **A link to Trade-Bud from a team's row.** Not built; the Trade-Bud tab is open to
   everyone until its own ticket.
