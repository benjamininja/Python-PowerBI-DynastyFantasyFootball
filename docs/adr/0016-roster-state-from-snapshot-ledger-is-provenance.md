# Roster State is read from the snapshot; the ledger is provenance; cap math is computed once

- Status: accepted. Designed through HITL grilling on 2026-09-27 ([#82](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/82)); not yet built. **Amended 2026-10-03 ([#81](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/81))**: the in-season fact model, see [the amendment](#amendment-2026-10-03-in-season-fact-model-81). **Amended 2026-10-14 ([#97](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/97))**: the cap module, the current roster and the cap table, see [the amendment](#amendment-2026-10-14-the-cap-module-the-current-roster-and-the-cap-table-97). *The roster's season stays the anchor of every cap figure across the 2027 season rollover (#206 part 1, decision 4 of the #97 amendment below); see [ADR-0024](0024-season-rollover-2027.md) (#558).* **Amended 2026-12-26 ([#551](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/551))**: Roster Moves come from the daily roster, in shadow first, and the Change Poll is dropped, see [the amendment](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551); on 2026-12-27 its decision 6 was made exact, see [how a download settles an inferred move](#how-a-download-settles-an-inferred-move-2026-12-27).
- Date: 2026-09-27
- Amends:
  - [ADR-0003](0003-event-sourced-roster-transactions.md): the ledger stops being the source of *current rosters*. It stays the source of acquisition history. This ADR also closes ADR-0003's open "`dead_money` schedule by contract year".
  - [ADR-0006](0006-draft-pick-ownership-and-trades.md): Fantrax Roster Moves take a natural key instead of the surrogate monotonic `transaction_id`.
- Scope:
  - `notebooks/02d`, `02e`, `04t`, `04v`
  - `discord_bot/capmath.py` and `mouserat_trade-bud/backend/data_access.py`
  - the Change Poll (ADR-0015)
  - a new `fact_dead_money` and a per-team cap table

## Context

- Today `02e` builds current rosters by **replaying** the ledger: the last event per (team, asset) wins, and drops/trade-aways are removed. One missed or commissioner-reversed event silently corrupts a roster. The roster snapshot (`fact_roster_placement`, from `04v`) is used only to stamp a status, and mismatches are printed and ignored.
- Dead money never works. `02d` emits `drop` events but hardcodes `dead_money = 0`. `capmath.py` prices only `status == "Cut"` rows, and nothing ever sets "Cut".
- `event_seq` is renumbered on every full rebuild, so nothing can reference a move stably.
- trade-bud gets parity with the bot by putting `discord_bot/` on `sys.path` and monkeypatching `capmath.fetch_parquet`.
- Owner direction: **Power BI visuals are deprioritized** (the modeling concepts stay). **trade-bud and the Discord bot must agree** on cap math.

## Decision

1. **Three streams, each with its own source of truth.**
   - **Roster State** (players, Roster Slot, salary, contract) comes from the roster snapshot.
   - **Roster Moves** (claims, drops, trade legs with dates) come from the `04t` log. They feed provenance and Dead Money. *Amended 2026-12-26 ([below](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551)): `04t` is gone; moves come from a download by hand and, once switched, from the daily roster.*
   - **Period Scoring** comes from the per-period roster plus live scoring (`04s`). Team attribution comes from the period roster, not the ledger. The grain is decided in #81. *Decided in the [2026-10-03 amendment](#amendment-2026-10-03-in-season-fact-model-81): `fact_period_scoring`, keyed `(season_id, period, team_key, scorer_id)`, with points by Unit.*
   - Replaying the ledger becomes a **reconciliation check**. Differences from the snapshot go to a `review_*` queue.
2. **Roster Slot** is Starter / Bench / IR / Minors, mapped from Fantrax `statusId` (Active → Starter, Reserve → Bench). The NFL injury designation is a separate player attribute.
3. **Snapshot source.** When the Change Poll detects a change, it persists the public `getTeamRosters` it just hashed. That needs no login. This holds **only if #79 confirms** the public payload carries all four slots plus salary and contract. Otherwise the source is the authed `getTeamRosterInfo`. *Amended 2026-12-26 ([below](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551)): there is no Change Poll. The daily run reads the public roster and keeps each day's.*
4. **History.** One current Roster State, overwritten on each change, plus one snapshot per Scoring Period that follows the Update-Set lifecycle (ADR-0015). A closed snapshot is frozen, and later differences raise Drift. *Amended 2026-10-03 (decisions 3–4 [below](#amendment-2026-10-03-in-season-fact-model-81)): the current Roster State is `fact_fantasy_teams`, kept all year; the per-period snapshots are `fact_roster_state`, regular-season periods only.*
5. **Dead Money is its own fact** (`fact_dead_money`), derived from drops. It has one row per guaranteed-contract drop × charged contract year, charged to the dropping team, with the drop date.
   - **Schedule: the rest of the contract, by year.** Each remaining guaranteed contract year charges its own `cap_hit_pct × contract_value` in its own season. A 1st-year drop costs .50 now and .40 next season. A 2nd-year drop costs .40. A 3rd-year drop costs 0.
   - The contract at the time of the drop is taken from the last Roster State before it.
   - If the same team re-claims the player, the Dead Money stands and the claim starts fresh terms. A commissioner-reversed drop disappears from the log, so it never produces Dead Money.
   - *Built 2026-10-11 (#96). `02f` writes `fact_dead_money`, grain `(transaction_id, scorer_id, team_key, season_id)`, from the ledger's drops; the schedule is read from `dim_contract`. The contract at the drop is the ledger row's (`02d` reads it off Roster State, the preseason capture or the default). Only a drop that ends a stint is charged: a drop with no draft pick, claim or trade into that team before it (`contract_source = no_stint`) writes no row and is listed by a Review check (#96 decision 2). Preseason drops are charged, as Fantrax does. Measured on the ledger to 2026-10-01: 12 charged drops, 24 rows, 22,819,500 this season and 18,255,600 next; `300,000,000 − non-Minors salary − Dead Money` equals Fantrax's Salary Remaining of 2026-10-04 on 28 of 28 teams.*
6. **Move identity** is the natural key `(txSetId, scorer_id, team_key, event_type)`. `event_seq` is a sort order only. Startup-draft rows keep their ADR-0004 key.
   - *Amended 2026-12-26 ([below](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551)): a move worked out from the daily roster has no `txSetId`; its id starts with `diff:`.*
   - *Built 2026-10-04 (#96). `txSetId` is stored as `transaction_id`, and `fact_roster_transactions` has one grain for every row: `(transaction_id, scorer_id, team_key, event_type)`.*
   - *A startup-draft row does not keep its ADR-0004 key (owner's decision, 2026-10-04): that key ends in `event_seq`. Its `transaction_id` is the slot's `pick_ref` from `fact_draft_pick`, which a rebuild does not change either.*
   - *Each row also carries `period`, the Scoring Period Fantrax stamps the move with (1 on a draft pick, null on a move of another season).*
   - *Measured on the ledger to 2026-10-01: the key is unique on all 1,267 rows. Only one `04t` capture exists, so `txSetId` staying the same from one capture to the next is not yet tested.*
7. **Cadence.** Each run pulls the whole season from `04t` (the volume is small, and a full pull catches reversals), then runs `02d` and then Dead Money. This happens on **every debounced Change Poll trigger**, after the snapshot is saved, and again on the daily run. If spike #92 shows that frequent logins get challenged, fall back to the daily run only. *Amended 2026-12-26 ([below](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551)): `04t` and the poll are gone. The daily run compares two days' rosters, in shadow first, and a download by hand replaces what it covers.*
8. **Cap math is computed once, in the ETL.** The cap functions move out of `discord_bot/` into a shared module that the ETL calls. The ETL publishes:
   - `fact_fantasy_teams`: the snapshot rows plus `acquired_method` and date from the latest Roster Move into that team. *Per the [2026-10-03 amendment](#amendment-2026-10-03-in-season-fact-model-81), it is the current Roster State all year, and `roster_status` becomes `roster_slot`.*
   - a per-team × season cap table: current and next-year salary, Dead Money, and cap room.

   The bot and trade-bud read those numbers. trade-bud's what-if trades only add and subtract cap hits on the client. A rostered player with no matching move gets `acquired_method = 'unknown'` and a `review_*` row, never a guessed contract. DAX parity is not required.

## Alternatives considered

- **Keep ledger replay as the source of rosters.** Rejected: it is fragile to missed and reversed events, and the snapshot already exists. ADR-0003 rejected sourcing rosters from the roster page because no roster existed during the startup draft. That reason no longer applies in season.
- **Snapshot only, no ledger.** Rejected: it loses how and when players were acquired, and Dead Money.
- **Incremental (since-date) `04t` pull.** Rejected: it needs watermark state, and it cannot see a reversed transaction vanish.
- **Synthetic "Cut" rows in `fact_fantasy_teams`.** Rejected: it mixes rows derived from the ledger into a snapshot-truth table, and a dropped player can be on another roster within minutes.
- **Dead Money in the current season only**, or **the whole remainder charged at once.** Rejected in favour of the per-year schedule, which matches the league's current-year and next-year design.
- **A surrogate `transaction_id`** (ADR-0006). Rejected for Fantrax moves: it needs a persisted lookup and a rule for moves that vanish. `txSetId` is already stable.
- **A shared module computed live in each app.** Rejected: the math would still run in two places at runtime.

## Consequences

- `02e` becomes "snapshot + provenance + reconciliation", no longer a replay projection.
- `capmath.py`'s `remaining_cap_next_yr` must include next-season Dead Money. The trade-bud monkeypatch goes away.
  - *Built 2026-10-11 (#96): `capmath.teams_with_cap` reads `fact_dead_money` (this season's rows off current cap room, next season's off next-year room) and its `"Cut"` branch is gone. The monkeypatch and the move of the sum into the shared cap module stay with #97.*
  - *Built 2026-10-31 (#97 Brief 3): the monkeypatch is gone. trade-bud's `data_access.py` no longer puts `discord_bot/` on `sys.path` or imports `capmath` or `github_fetch`; it reads `dim_fantasy_teams`, `fact_team_cap` and `fact_fantasy_teams` itself, with the same merges and column names as the bot.*
- `04t` joins `run_pipeline.py` (build #93). The Change Poll now writes Roster State as well as triggering. *(2026-12-26: neither stands, see [the amendment](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551).)*
- #79 must confirm the public roster fields, including Roster Slot. #81 attributes Period Scoring from the period roster.
- **Build acceptance:**
  - Replay and snapshot differ by 0 rows on a quiet day.
  - A test 1st-year guaranteed drop yields two Dead Money rows (.50 and .40).
  - The bot and trade-bud show identical cap room from the published cap table.

## Amendment 2026-10-03: in-season fact model (#81)

- Amends decisions 1 (the Period Scoring grain), 4 (where current and per-period Roster State live) and 8 (`fact_fantasy_teams`).
- Designed through HITL grilling on 2026-10-03 ([#81](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/81)). Being built in stages: decisions 2, 12 and 14 are built (#117's first PR); decision 3 is built and `fact_roster_placement` is retired (#117's last PR); decisions 1, 5, 9, 10 and 15 are built and periods close (#118); decision 11 was not built (its note says why); decision 16 is built (#110).
- Scope:
  - new tables `dim_scoring_period`, `fact_roster_state`, `fact_period_scoring`, `fact_matchup`, `fact_standings` *(the last was not built: decision 11)*
  - `dim_division` (its source moves to Fantrax) and `fact_fantasy_teams.roster_status`
  - retires `fact_roster_placement`; touches `02d`, `02e`, `04s`, `04v`
  - `docs/data_model.yml` (entries land with the builds, because the registry check needs each table's parquet)

### Context

- #81 asked for the grain and naming of a matchup/score fact, a standings snapshot per period and a minimal player-week snapshot.
  - The owner's 2026-09-26 direction: raw points; few player contributions (Roster Slot, contract, week and year-to-date points, age); no per-stat breakdown.
  - [ADR-0017](0017-nflverse-scope-snaps-injuries-fantrax-scores.md) (2026-09-27) then asked for points by Unit.
- Verified from the payloads ([#79 findings](../research/inseason-schema-extraction.md), plus checks on 2026-10-03):
  - Public `getTeamRosters?period=N` carries slot, salary and contract on every row and returns real past periods. It has no age and no eligibility.
  - `getLiveScoringStats {period, playerViewType:'2'}` gives every rostered player's points under `ACTIVE` and `BENCH`, with per-stat `fpts`.
  - `allEventsFinished` was true for final periods 1 and 2, and false for period 3 in progress.
  - Skipping the `_1010`/`_1020` group-total keys, the Starters' points sum to `totalFpts` to 0.01 for all 28 teams in period 1.
  - The schedule has 12 regular-season weeks of 14 matchups. Every team plays once a week, never across Conferences. There is no matchup id and no playoff week.
  - Standings as of a period carry a league-wide rank plus W, L, T, Win%, Div, GB, Salary Remaining, FPtsF, FPtsA, Streak and % Playoffs.
  - `dim_nfl_players.birth_date` covers every rostered player with a `gsis_id`.

### Decision

1. **Points by Unit, not per stat.**
   - `fact_period_scoring` stores `fpts` (Fantrax's player total) and `fpts_offense`, `fpts_defense` and `fpts_special_teams`, summed from the per-stat `fpts` by Unit (ADR-0017 decision 2).
   - Per-stat values are not kept.
   - A Gate check requires the three Units to sum to `fpts`, to 0.01.
   - *Built in #118 (`04s`). A stat id is `<group>#<category>#<pos>`: group `1010` is Offense and `1020` Defense, and categories `3218` (return yards) and `256g` (blocked kicks) are Special Teams in either group. An id with another group fails the load. `fpts` is stored as served; a Unit's sum is rounded to the cent, which changes no served value (Fantrax serves points to the cent) and only drops float-addition noise.*
2. **`dim_scoring_period`**, keyed `(season_id, period)`, from public `getLeagueInfo.scoringPeriods`.
   - Columns: `start_date`, `end_date`, `is_playoff`, plus the Update-Set state (decision 14).
   - It lists all 17 periods. `is_playoff` marks every period after the last scheduled week.
   - Every in-season fact keys on `season_id` + `period`. #86 stamps nflverse rows from this dim.
   - *Built in #117 (`04p_fantrax_league_info.py`), with two more columns: `start_at` and `end_at`, the exact bounds Fantrax serves, stored in UTC. Periods turn over on a Thursday at 20:15 Eastern, so a period's `end_date` equals the next period's `start_date`; the dates are days on the Eastern clock and cannot place an instant in a period alone. `is_playoff` is true from `playoffs.firstPlayoffPeriod` on.*
3. **`fact_roster_state`**, keyed `(season_id, period, team_key, scorer_id)`, from public `getTeamRosters?period=N`.
   - Columns: `roster_slot` (Starter / Bench / IR / Minors), `salary`, `contract_id`.
   - One Roster State per regular-season Scoring Period (1–12).
   - It **retires `fact_roster_placement`**. `02d` reads it for asset minting and for the contract at the time of a move ([ADR-0019](0019-minor-is-a-pre-1st-contract-stage.md) decision 6). `04v` keeps only `fact_minor_eligibility`.
   - *Table built in #117 (`04r_fantrax_roster_state.py`), with one more column: `capture_date`, the day on the league's Eastern clock the period was last read. (Two 2026-10-03 statements are replaced by the 2026-10-04 notes below: that a period that has ended shows its final roster, and that a reader takes a period's day as the earlier of its `end_date` and its `capture_date`.) Each run re-reads every period that has started and is not `closed`, and replaces it whole. Fantrax answers a request for a future period with the current roster under the future number, so a period is read only when the calendar and Fantrax both say it has started.*
   - *The preseason salaries are kept (owner's decision, 2026-10-03): `fact_preseason_salary`, keyed `(season_id, team_key, scorer_id)`, holds `salary` and `capture_date` from the one preseason capture, copied once from `fact_roster_placement`. Without it a draft pick or a claim that left its team before period 1 would lose its observed salary. It is frozen, has no writer, and is never read for a contract.*
   - *Retired 2026-10-04 (#117's last PR). `02d`, `02e` and `04e` read `fact_roster_state`; `04v` writes `fact_minor_eligibility` only; the parquet, its registry entry and its coverage Gate are gone.*
   - *A period's roster is the roster at that period's lineup lock (measured 2026-10-04 on the first in-season transaction history). A past period does not show its final roster: of 54 in-season claims, the 49 made from Tuesday on are missing from the roster of the period they were made in, and 21 of 23 dropped copies still show on it. Fantrax stamps every Roster Move with the Scoring Period it takes effect in (the `week` cell of the transaction history). Replaying the draft and every move by that stamp reproduces periods 1–4 of `fact_roster_state` row for row.*
   - *So a move reads Roster State by the period it takes effect in, not by day (owner's decision, 2026-10-04, replacing the `end_date` rule):*
     - *A draft pick (period 1) and a claim start a stint and read the first Roster State inside it: move period ≤ p < the period the copy next leaves that team in.*
     - *A trade and a drop read the latest Roster State inside the stint, before the move takes effect: stint-start period ≤ p < move period.*
     - *A stint-starting move reads a Roster State only when it was captured after the move day. The period in play keeps changing until its lock, and a capture dated the move day may predate the move.*
     - *A move of another season reads none and takes its default, and a departure of another season does not bound a stint by its period number.*
     - *A move of the rosters' season with no readable period fails the step, and the Chain holds (owner's decision, 2026-10-04). It cannot be placed in a stint, and its neighbours would read another stint's row.*
     - *A trade or a drop of a copy the ledger never saw join the team has no terms to inherit. It takes its salary, as well as its contract, off the Roster State row it reads (owner's decision, 2026-10-04).*
     - *`fact_preseason_salary` belongs to no period and stays day-based: move day < capture day < the day the copy next left the team.*
   - *`02e` stamped `roster_status` from the newest period, mapped back to the values the column had always carried (Starter → `Active`, Bench → `Reserve`, IR → `Inj Res`, Minors → `Minors`) until #110 renamed it (owner's decision, 2026-10-03). `04r` reads regular-season periods only, so the stamp stops moving after the last one.*
   - *`salary` is rounded to the cent: the public API serves some whole-dollar salaries a float hair off.*
4. **The current Roster State is `fact_fantasy_teams`, all year** (decision 8).
   - The Change Poll and the daily run refresh it through the playoffs and the off-season. *(2026-12-26: the daily run alone, see [the amendment](#amendment-2026-12-26-roster-moves-from-the-daily-roster-551).)*
   - While a regular-season period is open, its `fact_roster_state` rows mirror the current state. They freeze with the Update-Set.
5. **`fact_period_scoring`**, with the same key as `fact_roster_state`.
   - One row per rostered player with a live-scoring entry, Starters and non-starters alike.
   - A team's score is the sum of its Starter rows.
   - A player with no entry gets no row, not a zero.
   - *Built in #118 (`04s`), with two more columns: `is_starter` (owner's decision, 2026-10-04), true when Fantrax lists the player under `ACTIVE`, and `capture_date`, the Eastern day the raw capture was written. A Gate requires every row to be on that period's `fact_roster_state`, with `is_starter` true exactly when its Roster Slot is Starter. The load fails unless every team's Starter rows sum to the `totalFpts` Fantrax serves. Measured on periods 1–3 (2026-10-04): 9 to 15 rostered players a period have no entry, never a Starter; no entry is off the roster.*
6. **Players are identified by `scorer_id` only**, plus `team_key`. `gsis_id` and `player_key` come through `dim_fantrax_crosswalk`, and the #88 dirty-edge check covers orphans.
7. **Age is derived** from `dim_nfl_players.birth_date`, at whatever date a consumer needs. No age column.
8. **No year-to-date columns.**
   - A player's season points and games played come from 04a's YTD row in `fact_fantrax_adp`, which is unchanged.
   - A team's points to date are a sum of `fact_period_scoring`.
9. **`fact_matchup`**, keyed `(season_id, period, team_key)`, from Fantrax's schedule.
   - Columns: `opponent_team_key`, `is_home`, `fpts_for`, `fpts_against`. Each matchup is two mirrored rows.
   - Win, loss and tie are derived from the scores, not stored.
   - A Gate check requires every pair to mirror.
   - *Built in #118 (`04s`), with one more column, `capture_date`. It holds loaded periods only: a period arrives with its Period Scoring, and the future schedule is not stored. The load fails unless the week's matchups hold every team once.*
10. **The matchup Close check** (deferred by [ADR-0008's amendment](0008-regression-testing-standard.md#amendment-2026-10-03-publish-gate-post-run-checks-ci-88), decision 7) passes only if:
    - all 14 matchups are present;
    - each pair mirrors;
    - per team, schedule FPts = live-scoring `totalFpts` = the Starter sum in `fact_period_scoring`, to 0.01.
    - *Built in #118 (`etl_checks.close_errors`), together with the Roster State check of ADR-0008's decision 7. `04p` runs it on the stored tables for each period the calendar lets close: the period's `fact_roster_state` covers 28 teams; its `fact_matchup` rows hold every team once and each pair mirrors; each team's `fpts_for` equals its Starter sum in `fact_period_scoring`. The `totalFpts` leg is enforced earlier, when `04s` loads the period, so a period that fails it never reaches the tables.*
11. **`fact_standings`**, keyed `(season_id, period, team_key)`, holds only what can't be derived.
    - Columns: `rank` (Fantrax's order and tiebreaks), `playoff_odds`, `salary_remaining`.
    - Records, points, games back and streak are derived from `fact_matchup`.
    - A Review check compares `salary_remaining` with cap room in the cap table (#97).
    - *Not built (owner's decision, 2026-10-04, #118). Measured on that day's capture, each of the three columns turned out to be derivable or current-only:*
      - *`rank`: Fantrax's rank as of a period equals win percentage descending, then points for descending, worked out from `fact_matchup`, for 28 of 28 teams in periods 1, 2 and 3. Record, points for and points against match too. The rank runs across both Conferences, 1 to 28. No two teams have yet tied on record and points (the closest gap inside a record group was 0.07), so a tiebreak past points for is unobserved, and Fantrax serves no tiebreak setting. The by-period standings view serves any past period on demand, so Fantrax's own rank can be asked for again.*
      - *`playoff_odds`: dropped. It is not parsed, not stored and has no ticket. Fantrax serves it for the current standings only, with no history, and it was filled for the 14 teams of one Conference and blank for the other in all five captures.*
      - *`salary_remaining`: Fantrax serves the current value in every reply, never a past period's. It goes to #97: `04s` still saves the plain standings reply in each period's raw file, and #97 parses it there for the Review check above. Measured: Salary Remaining plus non-Minors salary is the 300,000,000 cap for 20 of 28 teams; the other 8 show 1.0M to 7.45M less room, most likely Fantrax's dead-money charge.*
      - ***Standings** is a derived term ([GLOSSARY.md](../../GLOSSARY.md)): the teams ordered as of a Scoring Period by win percentage, then points for, from Matchups. Nothing is stored, and #118 adds no helper or measure for it.*
      - *`04s` asks for the plain `COMBINED` standings only. The two by-period probes it sent on 2026-10-04 are gone.*
12. **Division by join.**
    - Facts carry `team_key`. Conference comes from `dim_fantasy_teams`, and the Division name from `dim_division (season_id, conference)`.
    - `dim_division` is loaded from public `getLeagueInfo.teamInfo[].division` instead of the Sheet.
    - A Gate check requires each Fantrax division to map to exactly one Conference.
    - *Built in #117. The check runs in `04p`'s parser, before anything is written: a division in two Conferences, or two divisions in one, fails the step, which holds the Chain. `dim_fantasy_teams.division` is still read from the Sheet by `01c`.*
13. **Playoffs are out of scope.** Periods 13–17 get no Update-Set; no `fact_roster_state`, scoring, matchup or standings rows; and no follow-up ticket. *(2026-10-04: no standings rows are stored for any period; decision 11.)*
14. **The Update-Set state lives on `dim_scoring_period`.**
    - Columns: `update_set_state` (open | closing | closed; null for future and playoff periods) and `closed_at`.
    - It is published with the snapshot, so consumers can tell final numbers from provisional ones.
    - *Built in #117 (owner's decision, 2026-10-03): the build writes `open` and `closing` only. The transition to `closed` is coded and tested, but it needs the scoring Close checks, which arrive with #118 and #116; until then no period closes and `closed_at` is null. A period already `closed` stays closed.*
    - *Closing built in #118 (2026-10-04). `04p` closes a period once the following period has ended and its Close checks (decision 10) pass, and stamps `closed_at` with the instant of that run. `04p` runs before `04r` and `04s`, so a period closes on the rows the previous run wrote, and `04r` and `04s` then skip it. A period that fails stays `closing` and the run log names the reasons; the alert is #116. Closing is one-way until #93's `--reclose`. Periods 1 and 2 of 2026 closed with this build.*
15. **Scoring loads once final.**
    - A period's scoring, matchup and standings rows first load when `allEventsFinished` is true, as its Update-Set enters closing. *(2026-10-04: there are no standings rows; decision 11. The rule covers Period Scoring and Matchups.)*
    - *Amended 2026-10-04 (owner's decision, #118): a period loads as soon as `allEventsFinished` is true, even while its Update-Set is still open. Games end Monday night and the Update-Set turns closing on Thursday, so waiting would hold final scores back for three days. The last bullet below still holds until the games are final.*
    - *Fantrax answers for a period that has not started with 28 teams and no entries, not an error (measured 2026-10-04). `04s` never loads a period that has not started, is closed, or is a playoff period, whatever was captured.*
    - They refresh through closing, so corrections land, and freeze at closed.
    - An open period has only `fact_roster_state` rows.
16. **`fact_fantasy_teams.roster_status` becomes `roster_slot`**, with Starter / Bench / IR / Minors, the same vocabulary as `fact_roster_state`.
    - It lands in [ADR-0018](0018-supabase-schema-and-rls.md)'s cutover pass (#110), with the capmath, `02e`, PBI `sourceColumn` and DAX cascade.
    - `Minors` is unchanged, so the cap exemption still holds.
    - *Built in #110: `02e` writes the slot as `fact_roster_state` holds it, with no mapping. `etl_cap` exempts `IR` and `Minors`; Power BI reads `Fact_FantasyTeams[RosterSlot]` and the two measures compare it with `"Minors"` and `"IR"`.*
17. **Built in two issues under #70.**
    - [#117](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/117) Roster State: decisions 2–4, 12, 14 and the `fact_roster_placement` retirement, with a `cap-ledger-auditor` review.
    - [#118](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/118) Scoring: decisions 1, 5, 9–11, 15, and `04s` sending `playerViewType:'2'`.
    - Wiring: #118 ← #117; #117 ← #113; #93 ← #117; #116 ← #118.

### Alternatives considered

- **Total points only,** or **every stat's `fpts` in a long table.** Rejected: the first drops ADR-0017's Unit split, and the second reverses the no-per-stat direction.
- **Period keys without a dim**, or reusing `season` + capture `week`. Rejected: #86 would need its own period lookup, and capture weeks are not Scoring Periods.
- **Rekeying `fact_roster_placement` in place,** or keeping it beside the new table. Rejected: the name doesn't match Roster State, and two slot sources would need reconciling.
- **Scoring as columns on `fact_roster_state`.** Rejected: two write paths (the poll and authed scoring) would share each row.
- **Starter rows only.** Rejected: non-starter points come free in the same call.
- **Copying `gsis_id` and `player_key` onto each row.** Rejected: closed periods would freeze stale ids.
- **Storing age**, either at period end or as Fantrax's integer. Rejected: a second copy of the dim, or an authed call per period.
- **A running `fpts_ytd`.** Rejected: it is ambiguous between player and team, and a correction would rewrite every later row.
- **One row per matchup (away/home).** Rejected: every per-team question would need an unpivot.
- **A matchup score derived from Starters,** or **a stored result**. Rejected: the first never records Fantrax's official score, and the second is derivable.
- **The full standings row with a reconcile check,** or **no standings table.** Rejected: the first keeps two truths for records, and the second loses Fantrax's order, its playoff odds and the cap cross-check. *(2026-10-04: no standings table is what was built after all. Decision 11's note has the measurements that changed the answer.)*
- **Division from the Sheet,** or **stamped on each fact row.** Rejected: a manual mirror can lag, and stamping leaves mixed labels after a rename.
- **Deferring the playoff bracket to a capture ticket,** or **modelling playoffs on a guessed shape.** Not chosen: the owner leaves playoffs out entirely.
- **`fact_roster_state` continuing past period 12 as the current state.** Rejected: it would partly reverse leaving playoffs out, and ADR-0016 already gives `fact_fantasy_teams` that role.
- **A regular-season-only period dim.** Rejected: nflverse games in December would have no period.
- **Provisional rows for the open period.** Rejected: live scoring mid-period is badly incomplete, and the coverage Gate would need exceptions.
- **An `ops.update_set` table.** Rejected: consumers couldn't see whether a period is final.
- **Keeping `roster_status`.** Rejected: two vocabularies for one concept.
- **Zero-filling players with no entry.** Rejected: a bye week and a real 0 would look the same.
- **A new ADR.** Rejected by the owner, in favour of this amendment. **One build issue,** or **folding the work into #93/#116.** Rejected: it mixes cap-path changes with new scoring tables.

### Consequences

- `fact_roster_placement` stops being load-bearing: `02e` stamps slots from the current public roster, and `04v` no longer writes slots.
- `04s` must send `playerViewType:'2'` (the [#79 drift table](../research/inseason-schema-extraction.md#drift-against-existing-parsers)).
- The coverage Gate for Period Scoring ([ADR-0008's amendment](0008-regression-testing-standard.md#amendment-2026-10-03-publish-gate-post-run-checks-ci-88), decision 4) runs from period 1 to the last closed period, at most period 12. *Built in #118: it also requires 28 teams in every period the table holds.*
- Playoff points are kept only by Fantrax, and in 04a's year-to-date totals.
- Registry entries and DDL arrive with builds #117 and #118.
- **Still open, harmless under decision 5:**
  - which instant the public per-period snapshot represents;
  - why 15 non-starters had no scoring entry in final period 1.

## Amendment 2026-10-14: the cap module, the current roster and the cap table (#97)

- Amends decision 8 (where cap math lives and what `fact_fantasy_teams` is), the 2026-10-03 amendment's decision 16 (only the grain moves here; the `roster_slot` rename stays with #110) and [ADR-0011](0011-minors-is-placement-not-contract.md)'s IR rule.
- Designed through HITL grilling on 2026-10-11 ([#97](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/97)); the IR and season rulings are the owner's of 2026-10-12. Built in three PRs: the module and the roster (this text lands with the first), `fact_team_cap`, and the consumers.

### Context

- Cap math lived in `discord_bot/capmath.py`; trade-bud reached it through `sys.path` and a monkeypatch; `02e` built the roster by replaying the ledger.
- The replay goes stale between transaction captures (`04t` is not a pipeline step until #93), and a past period's public roster is the roster at its lineup lock (the 2026-10-04 notes above). Whether the **current** public roster (`getTeamRosters` with no period) is live or lock-frozen was measured before building:
  - *Measured 2026-10-14 (counts and ids only).* The waiver run of Wednesday 08:00 executed 4 claims with a bid and 1 conditional drop, each stamped Scoring Period 6, the period in play. The no-period reply read that afternoon has all 4 claimed copies on their claiming teams and the dropped copy off its team, which period 5's reply still showed. The current roster is live; the design stands.

### Decision

1. **One cap module, in `notebooks/`** (`etl_cap.py`), imported by the ETL only. The bot and trade-bud import no cap math; they read published tables.
2. **`fact_fantasy_teams` is built from the current public roster**, the newest `getTeamRosters` reply `04r` saved (it reads the no-period roster on every run, all year, and stamps each saved reply with `captured_at` and `season_id`). Slot, salary and contract are Fantrax's. The ledger adds provenance: `acquired_method` and `acquired_date` from the move that opened the copy's open stint, else `unknown`. New columns `scorer_id` (the grain is `(team_key, scorer_id)`), `acquired_date`, `cap_hit`, `cap_exempt`. `02e` makes no network call.
   - *Built (#97 PR 1) with two more columns, `roster_captured_at` (the reply's read instant) and `ledger_captured_at` (the newest transaction capture's), which the replay check below compares. The table is written through the storage seam.*
   - *Added at build (#97 PR 1), not part of the 2026-10-11 design:* with no saved reply, `02e` fails in the regular season and the playoffs. Out of season it builds from the ledger replay with slots blank (every salary charged), and the replay check files one finding.
3. **Exemption (owner's ruling).** Salary in the **Minors slot and the IR slot** is not counted against the cap, whatever the contract. Dropping an IR player still creates Dead Money by the contract's percentage. This reverses ADR-0011's "IR charges full salary". Fantrax's own total charges IR and is treated as wrong on this point.
4. **Cap table.** `fact_team_cap`, grain `(season_id, team_key)`, this season and next. The next-season row counts every contract with a following year (`contract_year < total_years`), plus `Minor`, at the same salary, with no slot exempt.
   - **This season is the roster table's `season`** in every cap figure; nothing takes it from the calendar (owner's ruling 2026-10-12, #206 part 1).
   - Dead Money is charged one season at a time: a season's row carries only that season's rows of `fact_dead_money`.
   - *Built (#97 PR 2): `02h_fact_team_cap.py`, because the letter `02g` was taken (#86). `reinvestment_cap` comes off the current-season row only and is 0 on the next-season row, as `capmath` and the Power BI measure do. A Gate requires each figure to equal a recompute from the published tables, so a roster or Dead Money rebuilt without `02h` does not publish.*
   - *Changed 2026-12-28 (#980): `reinvestment_cap` is **added** to this season's `cap_room`, not taken off. Bylaws 11.2 says a team that buys a Reinvestment Tier gets cap for the season, and the build above took it off, which would have shown such a team short by twice its tier. The next-season row stays at 0. No published figure moved: the column is 0 for all 28 teams.*
5. **Fantrax's Salary Remaining** sits on the current-season row. A Review check compares it on Fantrax's basis (IR salary added back): `original_cap − charged salary − IR salary − Dead Money`, to $1, only when both sides are from the same league day.
   - *Built (#97 PR 2): Review check `salary_remaining`, from the newest standings reply `04s` saved for the roster's season. The two sides are the roster read and Fantrax's capture; the ledger's capture is not a third, so a Dead Money charge newer than the ledger can file a finding until `04t` runs, and the finding states the ledger's day. A run that cannot compare files nothing and clears nothing. A standings reply `02h` cannot read leaves the number null with a warning and does not hold the Chain.*
6. **Replay check** (`roster_membership`, Review, membership only, zero grace per [ADR-0008](0008-regression-testing-standard.md) decision 9): one finding per roster copy with no open stint on the ledger and per open stint with no roster row. While the transaction capture is older than the roster read, one "ledger is stale" finding files and the per-row findings are held back.
7. **Consumers.** The bot shows the league's cap room plus a line with the team's IR-exempt salary. trade-bud's what-if sheds the giver's charge today and charges the receiver the full salary.
   - *Built 2026-10-30 (#97 Brief 2, the bot): `/cap` and `/roster` read `fact_team_cap` and the stored `cap_hit` through `capmath.py`, which holds no arithmetic. The IR-exempt salary (`ir_salary`) is a column on `/cap` and a line in `/roster`'s footer, not a second line per team: 14 teams with two lines each pass Discord's 1024-character field limit and the block would be cut, while a column stays near 860 characters. The figure and the rule are the decision's. `/cap` Rem(nxt) moves by design, because it now counts only contracts with a following year (decision 4), not the whole roster. trade-bud's what-if is #97's next PR.*
   - *Built 2026-10-31 (#97 Brief 3, trade-bud): the cap cards in `index.html` (`renderCapCards`) shed the giver's `cap_hit` and charge the receiver's `contract_value`; a pick has neither and counts 0. The two lines read Cap Room and Cap Room After Trade (they were mislabelled Team Salary). The what-if is JavaScript with no test runner here: a text guard in `tests/test_cap_consumers.py` checks that `renderCapCards` reads both fields, and its behaviour was not run in a browser.*
   - *Changed 2026-11-04 (#279, #329): the arithmetic is now the pure function `whatIfCapRooms` in `index.html`, and `tests/test_trade_bud_whatif.py` executes it under `node` (CI fails if node is missing). The text guards in `tests/test_cap_consumers.py` now check that `whatIfCapRooms` reads both fields and that `renderCapCards` calls it in order.*
   - *Changed 2026-12-23 (#279 part 2): the trade card adds two lines per team, next season's cap room and that room after the trade. The assets payload carries `next_season_salary` per player (his `contract_value` when the contract has a following year, else 0.0; a pick 0.0), by the rule of `etl_cap.carries_next_season` that `data_access.carries_next_season` repeats because the backend may not import it. A test holds the two equal on every published `dim_contract` row, and holds each team's sum of `next_season_salary` equal to `charged_salary` on its next-season `fact_team_cap` row. The page only sums, in the pure function `whatIfNextSeasonRooms`; `whatIfCapRooms` is unchanged. A team with no next-season figure shows no such lines.*
8. **Not here:** the Power BI changes (#140), the Minor contract rules (#130), the `roster_slot` rename (#110).

### Alternatives considered

- **Keep the replay as the roster** and check the snapshot against it. Rejected: the snapshot is what Fantrax enforces; the ledger can only vouch for membership.
- **Read the latest per-period Roster State** instead of the no-period reply. Rejected: it stops at period 12 and does not exist off-season.
- **Cap math in a module the bot imports.** Rejected by decision 8 itself: the math would run in two places at runtime.
- **Charge IR, as Fantrax does.** Rejected by the owner: IR is cap relief in this league.
- **A grace period on the replay check.** Not now: `etl_checks` has no grace mechanism yet (#116); the stale-ledger guard covers the common case.

### Consequences

- `02e` no longer writes outside the storage seam; its entry leaves the static guard's exceptions.
- Until the consumer PR, the bot and trade-bud still compute with the old rule (IR charged) from the same table.
  - *Built 2026-10-30 (#97 Brief 2): the bot no longer computes; it reads the new rule from the published tables. trade-bud still reaches `capmath` through its monkeypatch, so its numbers follow the table too; its what-if change (decision 7) is #97's next PR.*
- Until that PR the bot disagrees with itself: its player card (`discord_bot/player.py`, `_league_lines`) prints the stored `cap_hit`, new rule, IR 0, while `/roster` and `/cap` use the old rule. PR 3 fixes both.
  - *Built 2026-10-30 (#97 Brief 2): `/roster` and `/cap` read the stored `cap_hit` and `fact_team_cap`, so the player card and both commands agree.*
  - *Built 2026-10-31 (#97 Brief 3): trade-bud no longer reaches `capmath`; it reads the same tables itself, and its what-if follows decision 7. The bot and trade-bud now show the cap room in the published table, and a test compares the two readers and the table for all 28 teams.*
- Power BI already exempts the `IR` slot in its measures; modelling `fact_team_cap` there is #140.

*2026-11-05: the week key and `snapshot_date` anchor of the weekly-history tables, and the overwrite-in-place rule, are in [ADR-0020](0020-daily-runs-weekly-finals.md).*

## Amendment 2026-12-26: Roster Moves from the daily roster (#551)

- Amends decision 1 (where Roster Moves come from), decision 3 (the snapshot's source), decision 6 (the key of a move) and decision 7 (the cadence), and decision 4 of the 2026-10-03 amendment (what refreshes the current roster). It also ends the Change Poll of [ADR-0014](0014-supabase-system-of-record-static-serving.md) decision 4 and [ADR-0015](0015-etl-on-github-actions-owner-pii-confined.md) decisions 1 and 5, and makes one exception to [ADR-0020](0020-daily-runs-weekly-finals.md) (decision 2 below).
- Decided by the owner on 2026-12-26 ([#551](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/551), and [#93](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/93) for the poll), on the design of 2026-11-14 ([#526](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/526)). Built so far: decision 1 ([#1101](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/pull/1101), 2026-12-28), the private table of decision 2, `ops.fact_roster_capture` ([#1177](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/pull/1177), 2026-12-30), and the comparison rules of decision 3, which no step runs yet ([#1070](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/pull/1070), 2026-12-27). Decisions 2 to 7 are built in shadow first; the published ledger changes only on the owner's later word.

### Context

- `04t` signed in to Fantrax. The sign-ins ended on 2026-11-28 (#760), so the ledger gets its moves only from a transaction file that the owner downloads by hand (#761). Its last move is of 2026-11-22, and the Dead Money that owners see is of that day.
- The Change Poll was never built. Its purpose was to start `04t`, which is gone.
- The daily run reads the current roster of all 28 teams from the public API with no sign-in, and `getLeagueInfo`, which it also reads, marks every player of a pool as taken or free agent. The second is from the project's API notes; #551's capture step checks it against a live reply first.
- Measured on the published ledger, 2026-06-11 to 2026-11-22, cut into days at five different hours: a player on one team one day and on another of his Conference the next was traded in 59 cases of 59. The quickest claim of a player that another team had dropped took 35.6 hours.
  - *Note 2026-12-27: with the transaction file of 2026-12-26 it is 75 of 76. One, in December, was a drop and another team's claim 4.7 hours later, on a guaranteed contract. Decision 4 covers that case: the move is unsettled and charges nothing until the file comes.*

### Decision

1. **The Change Poll is dropped.** The current roster refreshes with the daily run. `ops.change_poll_state`, which nothing reads or writes, is removed by a migration that stops if the table holds a row.
2. **Each day's roster is kept for good** in a private table, one row per player and Conference at each read: his team, or no team, with Roster Slot, salary, contract and Fantrax's own status (taken or free agent). Free agency of a Conference is a place like a team. This is an exception to [ADR-0020](0020-daily-runs-weekly-finals.md), which keeps no dailies: a move is worked out from two days, and a later score needs both of them. ADR-0020's reason does not apply, since the table is private and has no published copy to disagree with.
3. **The daily run compares two reads and writes the moves between them** (Inferred Moves in [GLOSSARY.md](../../GLOSSARY.md); the mark `inferred` stands only on a trade).
   - From a team to free agency is a drop. From free agency to a team is a claim.
   - From one team to another of the same Conference is a **trade, marked `inferred`**, whether players went both ways or one.
   - A player on no roster whom Fantrax still calls taken is **held**: the two replies disagree, so no move is written, and he is compared with his last settled place at the next read.
   - A claim is paired with a drop only when that team has exactly one of each between the two reads.
4. **An inferred trade on a guaranteed contract is unsettled.** It charges no Dead Money until a transaction file or a commissioner settles it. *Added 2026-12-27: so is a drop or a trade whose two reads lie in two seasons, because its day is only known to lie between them.*
5. **Key and provenance.** A move worked out this way gets an id that starts with `diff:`, made from the read's instant, the team, the player and the direction, so a repeat run gives the same id. Its claim type is not known and its bid is empty. The ledger names the source of each move: startup, download or diff.
6. **Order of sources.** Startup, then a download, then the daily comparison. A download's rows replace the `diff:` rows of the days it covers (*made exact 2026-12-27, [below](#how-a-download-settles-an-inferred-move-2026-12-27)*). Loaded history is never rewritten; the comparison builds only forward.
7. **Shadow first.** The moves go to a private table and are scored against a download that covers at least three weeks of saved days. The switch of the published ledger is the owner's decision on those counts, and it needs a first download that reaches the first saved day.
8. **Picks.** The daily run reads the current owner of each future pick from the public API, as [ADR-0006](0006-draft-pick-ownership-and-trades.md) says. Whether a pick trade also becomes a ledger entry from the daily read is decided after the first score.

### What a daily read cannot see

- A player whom one team adds and drops between two reads.
- A player dropped and claimed by another team between two reads: he reads as an inferred trade.
- A player dropped and re-claimed by the same team between two reads: nothing shows, though his Dead Money would stand (decision 5 of the first record).
- Two trades of one player between two reads: he reads as one trade, from the first team to the last.
- That a commissioner reversed a drop. If the reversal comes after the next read, it reads as a drop and then a claim, so once switched it would charge Dead Money until a download replaces both. The switch question names this case.
- The hour of a move. It matters only at a lineup lock, where the move could fall in either Scoring Period.
- *Added 2026-12-27:* that a move is made but not in effect yet. A trade stamped for the next week reaches the roster at a later read than its time in the file.

### How a download settles an inferred move (2026-12-27)

Decision 6 did not say what happens to an inferred move that the file does not hold. The owner approved this rule on 2026-12-27; the evidence is on [#551](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/551#issuecomment-8124156137), counts only.

1. **Coverage decides, never age.** A move is covered when its later read was made before the older of the two downloaded files. A player named in a row that the loader left out is not covered. A move that is not covered is **pending** and stays as it is.
2. **Matching goes by order, not by interval.** Per player and Conference, the file's moves are walked in time order. A file move that no roster has shown yet stays open and may explain a later change, and it explains one change only. So a late move is neither missed nor written twice, which would charge Dead Money twice.
3. **A covered move that the file explains** leaves the ledger, and the file's rows take its place. It is **confirmed** when the file holds the same move, and **corrected** when other moves of the file explain the roster change.
4. **A covered move that the file does not explain is unconfirmed,** and the roster decides:
   - the player is back on the place held before the move (a reversed drop, a bad read): the move leaves the ledger, charges nothing, and stays in the private record with that reason;
   - the player is still on the place the daily read gave: the move stays in the ledger, marked, charges no Dead Money until the owner or a commissioner settles it, and goes on the owner's review list. **This is a working rule.** The shadow score counts these cases apart, and the owner confirms or changes the rule together with the switch (decision 7).
5. **The private record keeps every inferred move for good,** also after the switch.

**Measured, read-only:** 288 roster changes between the period rosters 2 to 12, and 216 between 21 saved reads of the current roster from 2026-10-14 to 2026-12-26. Matched by order, the file explains every one: 286 and 208 confirmed, 2 and 8 corrected, none unconfirmed. When 84 file rows were left out for three team names that were not resolved yet, 14 of the 288 looked unconfirmed, and all 14 were false. That is the reason for the second sentence of point 1.

**Not built.** Today's loader refuses a load that would meet inferred moves. What it needs is [#1072](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/1072), held until the owner has the score.

**Rejected:** removing an inferred move after a number of days. A monthly file leaves moves pending for up to 31 days, and an old move is as likely to be right as a new one.

### Alternatives considered

- **Keep the 10-minute poll.** Rejected: it was the trigger of a sign-in that no longer exists, and one look a day was right in every case measured.
- **Always a drop and a claim** when a player changes teams. Rejected: it would have been wrong 59 times of 59, and it charges Dead Money for a trade.
- **A trade only when players go both ways.** Rejected: 9 or 10 of the 59, by the hour of the cut, went one way, for picks.
- **The monthly download alone.** Rejected as the only source: Dead Money and the acquisition history would lag up to a month. It stays the exact source that settles the rest.
- **Keep only the days on which a roster changed.** Rejected: a day without a change is also a fact, and the time between two reads bounds each move.

### Consequences

- Freshness is the daily run's. A move made after the run shows the next day.
- The private roster table grows by about 1,130 rows a day.
- ADR-0003's rule stands: the ledger is the acquisition history. What changes is who writes its newest days.
