# Fantasy Football Data Model

> Moved here from `.claude/memory/` on 2026-12-26 (#633). Parts of this note are
> history and were not checked again in the move. Where it and the code disagree,
> the code is right: correct the note in the PR that changes the code.

## Storage Standard

Supabase Postgres is the system of record for every dim/fact table, read and
written by name through the `etl_helpers` storage seam (`read_table` /
`write_table`); `data/{table}.parquet` is the published snapshot, exported after a
good run (ADR-0014). The tables, their columns, keys and grain are in
[`docs/data_model.yml`](../data_model.yml) — that file is the home; this note keeps
the why. The review queues are tables in the `ops` schema, decided on the review
page; no CSV carries a decision.

## Player Registry Architecture — Critical Design Decisions

Two-table player system bridged by `pfr_id`:

### dim_nfl_players (central registry)
- **Key**: `gsis_id` (NFL-assigned, post-signing)
- **Role**: THE authoritative player registry for the fantasy league. Every rostered player must have a row here.
- **Source**: `nfl.load_players()` via nflreadpy
- **Rookies**: NOT present until they sign rookie contracts (~4–8 weeks post-draft, May–June)
- **Notebook**: `01e_dim_nfl_players_seed.ipynb`
- **Column mapping (critical)**: nflverse names ≠ canonical schema. 01e maps `desired → source` (NOT a name-only select, which silently nulls every column). Key: `team_abbr ← latest_team`, `entry_year ← rookie_season`, `draft_club ← draft_team`, `draft_number ← draft_pick`. Cross-ref IDs in this build: `pfr_id/pff_id/espn_id/esb_id/nfl_id/otc_id/smart_id` (no yahoo/sleeper/rotowire). Bug fixed 2026-05-29 — these were 100% null prior.

### dim_rookie_prospect (pre-draft staging)
- **Key**: `player_key` (MD5 hash of name+pos+school — interim, pre-gsis_id)
- **Role**: Current draft class only. Prospects graduate to `dim_nfl_players` post-signing.
- **Source**: nflverse combine (319 base) + expert ranking sources (expanded to 367+ by 2026-05-13)
- **`gsis_id`**: nullable at seed time; ETL populates via `pfr_id` join post-signing
- **Notebook**: `01a_dim_rookie_prospect.ipynb`
- **NOTE**: Was named `dim_player` — renamed to avoid ambiguity with `dim_nfl_players`

### Player FK Strategy in Fact Tables
- **Long-term FK**: `gsis_id` → `dim_nfl_players` (primary)
- **Interim FK**: `player_key` → `dim_rookie_prospect` (null once player signs)
- Both columns present in all fact tables during the pre-signing window

## Star Schema Tables

### Dimensions

| Table | Key | Source | Notes |
|---|---|---|---|
| `dim_nfl_players` | `gsis_id` | nflreadpy `load_players()` | Central player registry |
| `dim_rookie_prospect` | `player_key` | nflreadpy `load_combine()` + expert sources | Pre-draft staging |
| `dim_position` | `position_raw` | Hardcoded seed | Transformer: raw → canonical. Covers all FantasyPros + WalterFootball codes |
| `dim_school` | `school_raw` | Hardcoded seed | Transformer: raw → canonical + conference |
| `dim_contract` | `contract_id` | Hardcoded seed (01b) | 11 rows; Minor/1st/2nd/.../FA/Pick. `Minor` = the stage before `1st` (ADR-0019): no term (`contract_year`/`total_years` null, nullable `Int64`), `cap_hit_pct` 0, not guaranteed. `cap_exempt` is descriptive only, read by nothing; the cap exemptions are by Roster Slot, Minors and IR (`fact_fantasy_teams.cap_exempt`, #97) |
| `dim_fantasy_teams` | `team_key` | Google Sheet | 28 teams; A01-A14 Riddell, B01-B14 Wilson. + `fantrax_team_id` (01c maps Sheet col `Fantrax-TeamId` → resolves teamId→team_key for the ledger, ADR-0004/0005). Sheet is Fantrax-synced mirror (ADR-0005) |
| `dim_nfl_teams` | `team_abbr` | nflreadpy `load_teams()` | NFL team metadata |
| `dim_fantrax_crosswalk` | `scorer_id` | notebook 04z | Bridge: Fantrax scorer_id → gsis_id + player_key |
| `dim_dynasty_crosswalk` | `source + source_player_id` | notebooks 04h, 04x | Unified bridge: any dynasty source's id → gsis_id + player_key |
| `dim_dynasty_metric` | `metric_key` | notebook 04c | Index for fact_dynasty_ranking_metrics.metric_key: label/group/order/direction (matrix column axis) |
| `dim_player_alias` | `name_clean + position_raw` | notebook 03y | Persistent fuzzy-review decisions → player_key; stops repeat questions |
| `dim_roster_asset` | `asset_id` | notebook 02d (**BUILT 2026-06-14**) | **ADR-0004.** Polymorphic bridge: `asset_type` (player/prospect/pick) + nullable resolvers `gsis_id?`/`player_key?`/`pick_ref?` + **`scorer_id`** (the stable Fantrax natural key `asset_id` is minted on). `asset_id` = monotonic int, assigned at first sight, persisted, never re-derived; stable across Sign; Exercise mints a NEW asset + lineage. v1: 137, all `player`. **Pick assets since #109 (2026-10-12, ADR-0006 d2):** one `pick` row per row of `fact_draft_pick` and `fact_draft_pick_future` (`mint_pick_assets`), `pick_ref` set, `scorer_id` null, so `scorer_id` is unique among non-pick rows only. 639 player + 1,260 pick (ids 640–1899) |
| `fact_draft_pick` (was `dim_draft_pick`) | `pick_ref` (`(draft_season, division_id, overall_slot)` slot key) | notebook 02d ← `getDraftResults` (**BUILT 2026-06-14**) | **ADR-0004.** Pick grid (490 slots/division, made or not). `overall_slot = (round-1)*N + pick_in_round` (snake). Carries `current_owner`, `round`, `pick_in_round`, `is_made`. getDraftResults' `teamId` is the *current* owner and **startup picks were traded**, so `original_owner` is **inferred** by `02d` from round 1's slot order and the snake rule, not sourced from Fantrax (`docs/data_model.yml`) |
| `dim_season` | `season_id` (`"2026-2027"`) | notebook 01f (**BUILT 2026-06-14**) | **ADR-0004.** Calendar spine, self-extending anchor+2 horizon (**changed 2026-07-11**: floats off today's date via `_anchor_start_year`, not pinned to `CFG.draft_year` — re-running after crossing into a new fantasy season, Mar 1, auto-adds the next future row; history is never dropped, each run unions with existing `season_start_year`s). `season_start/end_year`, `season_fantasy_start_date` (Mar 1 start yr) / `_end_date` (last Feb day end yr), `season_nfl_start/end_date` (public sched, nullable), `theme`, **`relative_nfl_season_number`** (0 = anchor season containing today via the fantasy window, negative=past/positive=future, recomputed every run — feeds the dead-money design, see project-fantasy-football.md). Fantasy yr = Mar 1 → before Mar 1 |
| `dim_division` | `(season_id, conference)` | `04p` ← public `getLeagueInfo.teamInfo` (was notebook 01g, built 2026-06-14) | **ADR-0005 (read-side).** Transformer (dim_position pattern): `conference` stable `A`/`B` → `division_name` (seasonal label, `Riddell`/`Wilson` for 2026-2027). Season-scoped division naming; `dim_fantasy_teams.conference` resolves label by join (no downstream IF). **Source changed 2026-10-03 (#117, ADR-0016 amendment d12):** loaded by `04p_fantrax_league_info.py` from public `getLeagueInfo.teamInfo[].division` on every pipeline run (`fantrax_core` Chain), names stripped (Fantrax pads `"Riddell "`); each team's Conference comes from `dim_fantasy_teams` by `fantrax_team_id`. The Gate is in the parser: a division in two Conferences, or two divisions in one, fails the step and holds the Chain. Replace-by-`season_id`. `01g` (Sheet-derived) is in `archive/`; the first Fantrax load was byte-identical. `dim_fantasy_teams.division` is still Sheet-sourced (01c). Sheet **write**-sync still gated |
| `dim_scoring_period` | `(season_id, period)` | `04p` ← public `getLeagueInfo.scoringPeriods` (**BUILT 2026-10-03**, #117) | **ADR-0016 amendment d2/d14.** All 17 periods. `start_at`/`end_at` = Fantrax's exact bounds, tz-aware UTC (`datetime64[us, UTC]`); `start_date`/`end_date` = the same instants as days on the Eastern clock. Periods turn over Thursdays 20:15 ET, so a period's `end_date` == the next one's `start_date`: place an instant with the timestamps, never the dates. `is_playoff` = `period >= playoffs.firstPlayoffPeriod` (13–17). `update_set_state`: `open` (in play) / `closing` (ended) / `closed` (the next period has ended **and** Close checks pass); null for playoff and not-yet-started periods. **Closing built 2026-10-04 (#118 PR 3):** `04p` asks the state machine which periods are due (`periods_due`), runs `etl_checks.close_errors(season_id, period, load)` on the stored tables for each (Roster State covers 28 teams; Matchups hold every team once and mirror; each Matchup score = the team's Starter sum in `fact_period_scoring`), and passes the ones that pass to `parse_scoring_periods(..., checks_passed=...)`, which stamps `closed_at`. A failing period stays `closing` and is logged (the alert is #116). One-way until #93's `--reclose`. `04p` runs before `04r` and `04s`, so a period closes on the previous run's rows and both then skip it. Periods 1 and 2 of 2026 are closed. A closed period is carried forward from the published table. Replace-by-`season_id` |

### Facts

| Table | Key | Notes |
|---|---|---|
| `fact_nfl_combine_pro_day_metrics` | `pfr_id + season` | All seasons; `is_current_season` flag; both FKs present (notebook 02a) |
| `fact_nfl_snap_counts` | `gsis_id + game_id` | Current season only, replaced each run (02g, nflverse, ADR-0017); snaps and pct by Unit; `period` stamped from the game date against `dim_scoring_period`; rows with no pfr→gsis mapping dropped (OL/LS) |
| `fact_nfl_injuries` | `gsis_id + season + week` | Current season only, replaced each run (02g, nflverse, ADR-0017); `report_status`, `report_primary_injury`, `practice_status`; `period` from the team's game that week. Not Update-Sets: no freeze, no Drift |
| `fact_fantasy_teams` | `team_key + scorer_id` | Current-roster state; the columns are in `docs/data_model.yml`; `status` (always `active`) was dropped 2026-10-12 (#140) and `02e` no longer writes it. **Today the table holds `cap_hit` and `cap_exempt` (#97) and `roster_slot` (Starter/Bench/IR/Minors, #110), and no `roster_status`; the rest of this row is history.** Trimmed twice before that: 2026-07-11 dropped `conference`/`cap_hit` (derivable via relationships); 2026-07-13 dropped stored `dead_money` (same reason — computed by consumers as `contract_value × cap_hit_pct` for Cut+Guaranteed rows only, mirrors DAX `'Dead Money - Active - Current Year'`) and added **`roster_status`** (Active/Reserve/Inj Res/Minors — the observed Roster Slot, stamped since #117 from the newest Scoring Period in `fact_roster_state` on `(team_key, scorer_id)`; null = not on that roster, charged normally; `Minors` = cap-exempt in capmath + the `'Active Roster Salary'`/`'Remaining Salary Cap'` DAX measures). Note `roster_status` is a stamped **observed** attribute, not a derived rollup — consistent with the no-frozen-rollups rule, which targets cached math specifically. **DERIVED** by `02e` (replay `fact_roster_transactions` → latest active contract per (team_key, asset_id), ADR-0003). **ADR-0016 amendment (2026-10-03, #81):** this is the current Roster State, kept all year, and `roster_status` becomes `roster_slot` (Starter/Bench/IR/Minors) in the #110 cutover pass. |
| `fact_roster_transactions` | `transaction_id + scorer_id + team_key + event_type` | Event-sourced acquisition ledger = SSOT (ADR-0003). **Re-keyed 2026-10-04 (#96 PR 1, ADR-0016 d6):** `transaction_id` = Fantrax's `txSetId` on a trade/claim/drop, the slot's `pick_ref` on a `startup_draft` row, so a rebuild never changes a key; `event_seq` is sort order only (it renumbers when a capture adds or removes a move; `02e` sorts by it). Also new: `period` (Int64; the Scoring Period the move takes effect in, 1 on a pick, null on a move of a season that holds no Roster State or preseason rows yet; the startup season always counts as held) and `contract_source` (`roster_state` / `preseason` / `default`; a `Minor` set by eligibility is `default` even when the preseason capture shows the stint; a trade or drop with no row of its own carries its stint's source; `no_stint` = a drop by a team the ledger never saw the copy join, which makes no Dead Money). The always-0 `dead_money` column is gone. **Added 2026-10-11 (#68 PR 1):** `claim_method` (str) and `claim_bid` (float64), the last two columns. The method is inferred from the row's `bid` cell, since Fantrax's `claimType` reads the same on every claim: a bid, 0.00 included → `waiver`; an empty cell → `free_agent`; no bid cell in the capture → null. A drop takes the method of the claim with its `transaction_id` and `team_key`, and no bid; a lone drop and every other event type are null on both. Neither column changes a contract or a salary (waiver-claim pricing is #130's). **BUILT 2026-06-14** by `02d` (live-loop), 137 `startup_draft` rows (Riddell), grown to 935 (both divisions) by 2026-07-11. `event_type` enum = **startup_draft** (snake draft — corrected from the ADRs' misnamed `startup_auction`; real auctions = FA/re-sign next offseason) / rookie_draft / fa_auction / fa_pickup / resign(+drop) / pick_allocation / trade — dormant v1 / **minor_assignment** / **minor_graduation** (added 2026-07-12, derived from observed per-copy contract transitions across `fact_roster_placement` snapshot history; `event_seq = 1000 + snapshot ordinal` so they rank after startup-draft slots in last-event-wins replay) / **trade** + **trade_away** (2026-07-19) / **claim** + **drop** (2026-07-25, parsed from 04t's `getTransactionDetailsHistory` capture — `transactionCode` is null on a trade leg, `"CLAIM"`/`"DROP"` on FA churn). **All four txn types share ONE chronological `event_seq` (`TXN_SEQ_BASE = 100_000` + position in the datetime-sorted stream)** — trades and FA churn interleave in real time, so per-type seq bases would let 02e's last-event-wins rank an older claim after a newer trade. `trade_away` and `drop` are TERMINAL in 02e. Contract terms are resolved by walking that stream forward with running per-copy `(team_key, asset_id)` + per-conference `(conference, asset_id)` state seeded from the non-txn ledger: a trade moves the copy's existing contract; a **claim** inherits only a contract held *this season in this conference* (conference scoping matters — duplicate-player league, one copy per conference, so the other side's copy must not donate its contract), else falls back to `dim_contract`'s `FA` row ($2,000,000 league minimum). Each move's `contract_id` is sourced (ADR-0019, #113, #117): the `fact_roster_state` row that covers the move (see the retired `fact_roster_placement` row below for the rule); else, for a pick or a claim, the `fact_preseason_salary` capture when it falls inside the stint the move starts (`Minor` if minors-eligible, else the contract the capture shows; #96 decision 1); else `Minor` if minors-eligible, else inherited / `1st` (draft) / `FA` (claim). **Salary (#125):** a draft pick or a claim takes `contract_value` from `fact_preseason_salary` when that capture falls inside the stint it starts (after the move day, before the copy next left that team), else from the first `fact_roster_state` row inside the stint (#117). With none, a pick takes the draft-season `fact_fantrax_adp` salary (latest capture on or before the pick, else the earliest after it, floored at the league minimum; the minimum itself when the season has no capture) and a claim keeps the inherited salary or the league minimum. Never the latest ADP capture: Fantrax re-prices the pool after the draft but keeps charging the draft-time salary. A trade and a drop carry the copy's salary. 20 cols incl. `event_seq`=overall pick#, `event_date`, `scorer_id`/`gsis_id` audit, `draft_round`/`pick_in_round`/`pick_overall`. Source `getDraftResults`: the saved raw files, which `02d` reads (`04w`'s capture was removed, #857). Idempotent replace-by `(season_id, event_type)` — **except** the four txn types (trade/trade_away/claim/drop), which replace by `event_type` alone since they're rebuilt in full from the 04t capture every run (2026-07-25: needed because `season_id` is now resolved from `dim_season`'s real `season_fantasy_start_date`/`end_date` spans instead of an old `month >= 8` heuristic that mis-filed the June/July 2026 trades under a nonexistent `"2025-2026"` — correcting the season would otherwise strand the old partition as orphan rows). **ETL-only** — not surfaced directly in the PBI model; its value is producing `fact_fantasy_teams` via `02e`'s replay |
| `fact_trade_log` | `transaction_id + asset_id` | **Keyed 2026-10-12 (#109, ADR-0018 d5).** Written whole by `02d` from the 04t capture: one row per asset moved in a trade, `transaction_id` = Fantrax's `txSetId`. Every row has an `asset_id` → `dim_roster_asset`: a player leg its scorer's, a pick leg the asset of the pick it resolves to (`pick_ref`). **Pick legs** (`resolve_pick_legs`): a leg with a pick number is the slot `(draft year, the sender's division, round, pick number)` of `fact_draft_pick`; a leg without one is a future pick, found by replaying ownership in time order from each team's own pick in `fact_draft_pick_future` (the sender must hold exactly one pick of that year and round, or the row's owner hint, a team name, must name one it holds; a hint that names a pick the sender does not hold leaves the leg unresolved). An unresolved leg goes to `data/review/review_trade_log_picks.csv` and is not in the table. `ownership_gaps` warns when the replay's end state is not the `current_owner` 04u reports (04u is a step of the Daily Run, Chain `future_picks` (#394), so it reports Fantrax's owner of today: a pick traded since the ledger's last capture shows as a gap until the ledger holds the trade). Columns: key + `asset_kind`, `team_key_from`, `team_key_to`, `event_date`, `week`, `scorer_id`, `gsis_id`, `pick_ref`, `draft_year`, `draft_round`, `pick_in_round` (the leg as Fantrax shows it, float64), `source`. The parsed `pick_owner_hint` is not written (it is a team name). First keyed build: 133 rows, 27 trades, 95 pick legs (90 slotted, 5 future) all resolved, 0 in review; the replay matched Fantrax's owner on 280 of 280 future picks and the first sender was the inferred Original Owner on all 83 traded slots. Read by trade-bud `profiles.infer_trade_activity` |
| `fact_dead_money` | `transaction_id + scorer_id + team_key + season_id` | **BUILT 2026-10-11 (#96 PR 2), ADR-0016 d5.** `02f` derives it from the ledger's `drop` rows and rewrites it whole. One row per season charged: the guaranteed `dim_contract` rows of the dropped contract's type from its year on, each at `cap_hit_pct × contract_value` (`1st` → .50 this season + .40 next). Columns: key + `drop_date`, `drop_period`, `gsis_id`, `contract_id` (at the drop), `contract_value`, `charge_contract_id`, `cap_hit_pct`, `dead_money`, `contract_source`. `season_id` = the season CHARGED. A `no_stint` drop and a drop with no salary write no row. Gate `schedule` in `etl_checks`. Read by `02h`, which publishes `fact_team_cap`; the bot and trade-bud read that table (#97, 2026-10-31). Power BI loads it as `Fact_DeadMoney` (#140, 2026-10-12): the three `Dead Money - Active` measures sum it at `Dim_Season[relative_nfl_season_number]` 0 / 1 / >= 0. |
| `fact_roster_state` | `season_id + period + team_key + scorer_id` | **BUILT 2026-10-04 (#117 PR 2), ADR-0016 d3 + amendment d3.** The Roster State of each regular-season Scoring Period, from public `getTeamRosters?period=N` (`04r_fantrax_roster_state.py`, no login, pipeline step `04r_roster_state` after `04p`, `fantrax_core`). Columns: `roster_slot` (Starter/Bench/IR/Minors ← Fantrax `ACTIVE`/`RESERVE`/`INJURED_RESERVE`/`MINORS`), `salary` (float, rounded to the cent), `contract_id` (the payload's `contract.name`; must be a `dim_contract` row), `capture_date` (`datetime64[us]`, the Eastern-clock day the period was last read). Players by `scorer_id` only. **A period's roster is the roster at its lineup lock** (measured 2026-10-04): it moves until the lock and is frozen after, so a past period does not show its final roster. A move reads it by the Scoring Period Fantrax stamps on the move, not by day (see the retired `fact_roster_placement` row). **Each run re-reads every period that has started and is not `closed`** and replaces it whole (replace-by-`(season_id, period)`), so `capture_date` moves every run until the period is `closed` (`04p`, since #118 PR 3). **Future-period trap:** Fantrax answers `period=N` for a future N with the *current* roster and echoes N, so the echo can't catch it; `periods_to_pull` reads a period only when the calendar (`start_at <= now`) and Fantrax (`period <= ` the no-period call's echo) both say it has started. The season comes from `getLeagueInfo.seasonYear` (second public call), not config. The parser raises (step fails, Chain held, nothing written) on: an echo ≠ the asked period, a team set ≠ `dim_fantasy_teams`', a team with no rows, a row with no id or salary, an unknown status, a contract not in `dim_contract`. Gates in `etl_checks`: coverage (28 teams, 14 per Conference) on the newest period (`newest_period`), and `contract_errors`. First load: periods 1–4, 4,360 rows (1,069 / 1,092 / 1,099 / 1,100). **Read by** `02d` (each move's contract and salary), `02e` (`roster_status`) and `04e` (who is rostered) since #117 PR 3. **ETL-only** |
| `fact_preseason_salary` | `season_id + team_key + scorer_id` | **BUILT 2026-10-04 (#117 PR 2). Frozen.** `salary` + `contract_id` + `capture_date` of the 992 player copies in the 2026-07-18 preseason capture, copied once from `fact_roster_placement`'s `PRE` snapshot by a one-off script (not kept). Keeps the observed salary of a pick or claim that left its team before period 1 (14 stint-starting rows would lose it). **`contract_id` added 2026-10-04 (#96 PR 1)** from the same capture: the `contract` column of `git show 995f663:data/fact_roster_placement.parquet` (987 `1st`, 5 `FA`). `02d` reads it only for a stint no Roster State row shows, and a minors-eligible player is `Minor` whatever it says, because the capture predates the `Minor` label (#96 decision 1, amending ADR-0019 d6). No writer, no `chain` (manual-only; a later season's rows arrive by PR). `02d` reads it from #117 PR 3 |
| `fact_period_scoring` | `season_id + period + team_key + scorer_id` | **BUILT 2026-10-04 (#118 PR 2), ADR-0016 amendment d1, d5, d15.** Loaded by `04s` from its saved `getLiveScoringStats` files (its sign-in capture was removed, #857; not run since 2026-11-28, #760). One row per rostered player with an entry (no zero-fill): `is_starter` (listed under `ACTIVE`), `fpts` as served, `fpts_offense` / `fpts_defense` / `fpts_special_teams` (stat id = `<group>#<category>#<pos>`; group `1010` Offense, `1020` Defense; categories `3218` and `256g` are Special Teams in either group), `capture_date`. A team's score is the sum of its Starter rows. Loads once `allEventsFinished`; replace-by-`(season_id, period)` until the period is closed. `fantrax_core` Chain; pipeline step `04s_scoring` after `04r_roster_state`, INSEASON only (#118 PR 3). Gates: `unit_sum`, `starter_slot` (against `fact_roster_state`), `coverage` (28 teams in every period held; every period from 1 to the last closed one). First load: periods 1–3, 3,226 rows |
| `fact_matchup` | `season_id + period + team_key` | **BUILT 2026-10-04 (#118 PR 2), ADR-0016 amendment d9.** Loaded by `04s` from its saved `getStandings` schedule file, and written by `04m` from the public `getMatchupScores` (#520, #849): `opponent_team_key`, `is_home`, `fpts_for`, `fpts_against`, `capture_date`. Two mirrored rows per matchup; W/L/T derived. Loaded periods only. `fantrax_core` Chain. Gate: `mirror`. First load: 84 rows. **Standings are derived from this table, not stored** (ADR-0016 amendment d11, owner 2026-10-04): teams ordered as of a period by win %, then points for, across both Conferences. The rule gave Fantrax's own rank for 28 of 28 teams in periods 1–3; no two teams have tied on both, so deeper tiebreaks are unobserved |
| ~~`fact_roster_placement`~~ | — | **Retired 2026-10-04 (#117 PR 3)**; parquet and registry entry removed. Replaced by `fact_roster_state` (Roster Slot, salary and contract per Scoring Period, `04r`) and the frozen `fact_preseason_salary`. `04v` writes `fact_minor_eligibility` only. **How a move reads Roster State** (`02d`, owner's ruling 2026-10-04): by the Scoring Period Fantrax stamps on the move (the `week` cell), not by day. A period's roster is the roster at its lineup lock; replaying the draft and every move by that stamp reproduces periods 1–4 row for row. A pick (period 1) or a claim reads the first row with `move period <= p < the period the copy next leaves`, captured after the move day; a trade or a drop reads the latest row with `stint-start period <= p < move period`, and takes its salary off that row too when the ledger never saw the copy join. An in-season move with no readable period fails the step (`legs_without_period`); a departure of another season does not bound a stint by its period number. The index holds the startup-draft season only (`SEASON_ID`): a later season's moves read no Roster State until the index is keyed by season |
| `fact_minor_eligibility` | `scorer_id + season + week` | Weekly Yo-Yo Rule eligibility snapshot (Fantrax's own minors-eligibility verdict — career+current games, both rostered and FA; its list agrees with the limit of 20, ADR-0019's amendment of 2026-11-14), built by `04v`, which last ran 2026-11-22; since then `02j` counts nflverse games against the limit of 20. Durable week-over-week history of the eligible population (the raw JSON alone can't answer "when did this player cross 20 GP"). **Three separate concepts** (ADR-0019, 2026-10-02; its headline supersedes ADR-0011): (1) **eligibility**: 20 or fewer career+current regular-season games (ADR-0019, amended 2026-11-14), counted from nflverse since Fantrax's last list (#524), league-wide, rostered or FA; (2) **the `Minor` contract**: the pre-`1st` stage held while eligible by a player acquired through a startup, rookie or auction draft (a pure free-agent claim stays `FA`), with 0% dead money and NULL years (off the clock), moving to `1st` the period after GP > 20 with the same salary; (3) **placement**: which squad section a copy occupies, the team's lever and a cap exemption (the Minors and IR slots, #97). ADR-0011's 2026-07-18 data had zero `Minor` contracts; in-season, Fantrax reports `Minor` on about 350 rows, 349 of 351 of them eligible, and only 138 in the Minors slot. Contracts are **observed** from Roster State, never derived. Mismatches between eligibility and contract go to a #88 drift check. `dim_contract` gains the `Minor` row in a build issue. Eligibility permits placement; it doesn't compel it. **ETL-only** — no PBI model value |
| `fact_rookie_rankings` | `player_key + source + phase + draft_year` | Rookie-class expert ranks; pipeline 02c + 03b–03x |
| `fact_fantrax_adp` | `scorer_id + season + week` | Fantrax Players-grid captures (projection and season actuals); notebook 04a, not run since 2026-11-28 (#760): it keeps the parser of the saved files and the rows already published |
| `fact_dynasty_ranking_metrics` | `snapshot_date + source_name + source_player_id + format + metric_key` | **Single dynasty fact** (long/EAV): all source metrics + folded `*_overall/positional_rank` + `composite_adp`; carries `gsis_id`; notebooks 04h/04x/04y. `fact_dynasty_rankings` backbone **retired 2026-06-12**. |
| `fact_contract_choices` | `season_id + team_key + scorer_id + choice_kind` | The owners' re-sign and FA-keep choices, published once their deadline has passed (`02l`, ADR-0025 decision 3, #962). Never carries `changed_by` or the locked price |
| `dim_choice_window` | `season_id + choice_kind` | The deadline and final time of each choice window, copied from `ops.choice_deadline` (`02l`, #962) |
| `fact_rollover_label` | `season_id + team_key + scorer_id` | Each rostered copy's expected 2027-28 label and salary, for GM Desk's checklist (#964) and the check after the rollover (#963) (`02m`, #559, ADR-0024). One row per copy of `fact_fantasy_teams`: `contract_now`, `salary_now`, `decision` (`FA` copies only: `kept`, `let_go`, `no_choice`, `not_applicable`), `contract_next`, `salary_next`, `action`. `1st` becomes `2nd` and `Minor` stays `Minor` while eligible (`2nd` off the list), at the same salary; a kept `FA` copy becomes `X` at its `fact_salary_price_list` price; a `let_go` or missed choice returns to the pool. `no_choice` and `not_applicable` are told apart by `fact_roster_transactions` as it stood at the `fa_keep` deadline (New York clock). `contract_was` and `salary_was` remember the label and salary a copy had before it was relabelled; what is expected of it follows the keep choice, the price list and the eligibility list as they stand. A copy the rule cannot place (no rule, no price, no eligibility list, a ledger short of the deadline, a keep of another team of the Conference) is a row whose `action` says to check by hand. Own `rollover_label` Chain; builds only while the roster holds 2026-2027 and has a read time (a roster with none is only a replay of the ledger: the step writes nothing and succeeds) |
| Other tables | — | The full list, with columns and keys, is `docs/data_model.yml`; a table not in this note is there |
| `fact_nfl_combine_pro_day` | **RETIRED** | Consolidated into `fact_nfl_combine_pro_day_metrics` |

### In-season (designed, not yet built — ADR-0016 amendment 2026-10-03 (#81), ADR-0017)

| Table | Key | Notes |
|---|---|---|
| `dim_scoring_period` | `season_id + period` | **BUILT 2026-10-03 (#117)**: see the Dimensions table. #86 stamps nflverse rows from it |
| `fact_roster_state` | `season_id + period + team_key + scorer_id` | **BUILT 2026-10-04 (#117)**: see the Facts table. Read by `02d`, `02e` and `04e` since #117 PR 3, which retired `fact_roster_placement`. The current Roster State is `fact_fantasy_teams`, all year |
| `fact_period_scoring` | `season_id + period + team_key + scorer_id` | **BUILT 2026-10-04 (#118)**: see the Facts table |
| `fact_matchup` | `season_id + period + team_key` | **BUILT 2026-10-04 (#118)**: see the Facts table |
| ~~`fact_standings`~~ | — | **NOT BUILT (owner, 2026-10-04, #118).** Rank is derived from `fact_matchup` (see its row); `% Playoffs` is dropped; Fantrax's Salary Remaining is #97's to parse from the plain standings reply `04s` saves raw |
| `ops.fact_roster_capture` | `captured_at + conference + scorer_id` | **BUILT (#551 brief 3), private** (schema `ops`, no Chain, never published): each day's roster capture, kept and never overwritten, written by `scripts/roster_shadow.py`. One row per player copy per Conference: every rostered copy, and every copy the capture before it held on a team (or on no team with a status other than `FA`) that is on no roster now (empty `team_key`, the `pool_status` of `getLeagueInfo`). `season_id` is the `dim_season` season of `capture_date`, never a reply's. Read by `etl_roster_diff` (brief 2) for the moves between two captures; `team_key` has a foreign key to `dim_fantasy_teams` |
| `fact_nfl_snap_counts` | `gsis_id + game_id` | nflverse (ADR-0017, #86), stamped `period` |
| `fact_nfl_injuries` | `gsis_id + season + week` | nflverse (ADR-0017, #86), stamped `period` |

- Player ids: `scorer_id` only (gsis via `dim_fantrax_crosswalk`).
- Age is derived from `dim_nfl_players.birth_date`.
- No YTD columns: a player's YTD is 04a's YTD row in `fact_fantrax_adp`.
- `dim_division` is loaded from public `getLeagueInfo`, not the Sheet (built, #117).
- Playoffs (P13–17) are out of scope.
- `fact_nfl_player_stats` was dropped by ADR-0017.

## fact_rookie_rankings Pipeline (notebook 02c)

### Schema
```
player_key      -- interim FK -> dim_rookie_prospect (composite dedup key)
gsis_id         -- FK -> dim_nfl_players (null pre-signing)
source_name     -- expert source name (e.g. "DraftSharks", "RotoBaller")
source_site     -- parent site (e.g. "DraftSharks", "RotoBaller")
phase           -- pre_combine | post_combine | post_draft
draft_year
global_rank     -- null for WalterFootball (no cross-position board)
positional_rank -- rank within position page
grade           -- global_rank for each source; null for WalterFootball
capture_date    -- date ETL ran
rank_date       -- date ranking was published by source
```
Dedup key: `[player_key, source_name, phase, draft_year]` — keep="last" on re-run.

### Phase cascade
```
pre_combine composite  = avg(all expert pre_combine sources)
post_combine composite = avg(experts + pre_combine composite)
post_draft composite   = avg(experts + post_combine composite)
```
Stored with `source="composite"` and appropriate phase.

### Source-specific notes
The sources, their status and terms are in `docs/SOURCES.md`; the steps are in `notebooks/README.md`.

- **WalterFootball** (03b, scraped): `grade = None`, `global_rank = None` — positional rank only. `_POS_NORM = {"3-4DE": "DE", "3-4OLB": "OLB"}`
- **DraftSharks** (03d): scraped
- **RotoBaller, mystery_iono, FantasyCalc** (03x, manual): from `RookieRankings_2026_ManualExtraction.xlsx`
- **Rejected, not read** (ADR-0022): FantasyPros, KeepTradeCut, Dynasty League Football. Their rows are gone from the ingest (`03a`, `03c` no longer exist)

## fact_fantrax_adp (notebook 04a)

Fantrax Players-grid captures, league `v744203wmmvjqzv6`. No capture runs: the sign-in and browser scrape were removed (#857, PR #993) and nothing signs in to Fantrax since 2026-11-28 (#760). `04a_fantrax_weekly_scrape.py` keeps the parser of the saved files (`player_stats_to_frame`, `check_universe`, `load_fact`); the table keeps its published rows. Columns and keys: `docs/data_model.yml`. What follows describes the saved files.

### Schema
```
scorer_id       -- Fantrax-native player id (composite key)
season          -- snapshot_season (e.g. 2026)
week            -- "PRE", zero-padded "01".."18", "YTD" (rolling season actuals), or "DRAFT" (retired truncated board, 2026 only)
capture_date    -- date the scrape ran
player_name, position_raw, nfl_team
is_rookie       -- bool from scorer.rookie
overall_rank    -- Fantrax "Rk": rank by FPts across the whole pool (served scorer.rank; derived on BY_DATE rebuilds, see below)
salary          -- cap salary (statsAll[1])
percent_drafted
fpts            -- total fantasy points (statsAll[2]); PHASE-AWARE (proj preseason / YTD in-season)
fpts_per_game   -- FP/G (statsAll[3]); same phase-aware semantics
games_played    -- GP; NULL on draft-ranks board rows, populated by the getPlayerStats backfill
age             -- integer age; board rows derive from dim_nfl_players.birth_date via gsis_id,
                --   getPlayerStats rows take Fantrax's Age column directly
gsis_id         -- FK -> dim_nfl_players (via crosswalk)
player_key      -- FK -> dim_rookie_prospect (via crosswalk)
```
Three kinds of rows share this table:
- **Weekly snapshot** (getPlayerStats Players grid; the retired getDraftRanks board survives as `week='DRAFT'`): `week`=PRE/01..18, full active-roster universe (~2,270 offseason 90-man, ~1,956 in-season 53-man), GP populated.
- **Season actuals**: **season=2025, week='YTD'** (2,282 rows), persisted 2026-09-27 by offline replay of `data/raw/fantrax_playerstats_2025_YTD.json`; `capture_date`=2026-06-06 (payload date).
- **Rebuilt weeks**: 2026 wk 01–02 were never captured and were rebuilt 2026-09-27 from `SEASON_23l_BY_DATE` windows. FPts/FP-G/GP are true-as-of; **%D/Sal/team are the rebuild-day values** — `capture_date` (later than the week) marks such rows. **`BY_DATE` serves no Rk**, so `overall_rank` on a rebuilt week is derived by `_fpts_rank`: pool-wide rank by the window's FPts, FPts > 0 only, ties in response order, zero-FPts null — a stand-in for Fantrax's Rk. The wk 01–02 ranks were filled 2026-10-03 by offline replay of the saved captures (857 and 1,078 ranked of 1,956). More in [fantrax-players-grid.md](fantrax-players-grid.md).
NOTE: `score` was renamed to `fpts` (2026-06-06); `load_fact` migrates the legacy column on read.
Write semantics: **replace-by-`(season, week)`** — each load carries the whole board, so existing rows for the week are dropped before append (truly idempotent; no orphan rows when board composition shifts). `[scorer_id, season, week]` drop_duplicates is a safety net.

### Parse notes (saved Players-grid files)
- **Phase-aware timeframe** (`resolve_season_or_projection`): preseason files carry `PROJECTION_0_23l_SEASON` (season projection → real FPts/FP-G); in-season files carry `SEASON_23l_YEAR_TO_DATE` (YTD actuals). FPts are 0 in offseason YTD — hence the projection split.
- **age** is derived from `dim_nfl_players.birth_date` via the crosswalk gsis_id — a registry attribute, not a grid field.
- **Games-played + per-stat splits** live only on the Players grid (`getPlayerStats`). The `ALL` position group has only 12 overview cols (NO GP), so a full pull is `FOOTBALL_OFFENSE` (8 pages) + `FOOTBALL_DEFENSE` (10 pages), each 27 cols with GP at index 26, unioned (dual-eligibles deduped, first kept). Columns are parsed by header `shortName`, not by index (splits differ by group). `scorer.rank` is GLOBAL → used directly as `overall_rank` when served (`YEAR_TO_DATE` and projection codes carry it, plus an `Rk` header column at index 0 that shifts every other column right by one); `BY_DATE` carries neither, and `player_stats_to_frame` falls back to `_fpts_rank` for the whole pull (all-or-nothing, so one partition never mixes the two scales). Completed-season codes are in `YTD_SEASON_CODES`. Every load passes the `MIN_ACTIVE_BY_POS` universe gate (`check_universe`) before `load_fact`.
- **IDP position set is derived from `dim_position`** (`side_of_ball == "Defense"`) via `_idp_positions(cfg)`, with a 12-code hardcoded fallback if the dim isn't seeded — so a new defensive code in `dim_position` is auto-picked-up.
- Dual-eligible players (e.g. Travis Hunter `WR,DB`) appear twice with one `scorer_id` → deduped.
- **Identity FKs via `dim_fantrax_crosswalk` (04z)**: `scorer_id` → `gsis_id` (universal, `dim_nfl_players` covers ~100% incl. signed rookies) + `player_key` (rookies only). 04a joins the crosswalk when it parses a saved file (`_load_crosswalk`); unresolved new scorer_ids stay null until 04z re-runs.

## dim_fantrax_crosswalk Pipeline (notebook 04z)

Bridge resolving Fantrax `scorer_id` to the player registries. Built from distinct `scorer_id`s in `fact_fantrax_adp`, then back-fills the fact's FK columns.

### Schema
```
scorer_id      -- PK (Fantrax-native id)
player_name, position_raw, nfl_team, is_rookie  -- carried for review/debug
gsis_id        -- FK -> dim_nfl_players (primary, ~100% coverage)
player_key     -- FK -> dim_rookie_prospect (rookies only)
match_method   -- exact | exact+disambig | fuzzy | manual | review | unmatched
match_score    -- 100 for exact/manual; token_sort_ratio for fuzzy
resolved_date
```

### Matching
1. `clean_player_name` → exact match vs `dim_nfl_players.display_name`.
2. If >1 candidate (16 of 279, e.g. Josh Allen QB vs LB): disambiguate by **position** (`position`/`position_group` vs Fantrax `pos_tokens`) → active status (`ACT`) → team / most recent `entry_year`. Position is the strongest signal.
3. No exact: `fuzz.token_sort_ratio` over all cleaned nfl names — auto ≥90, review 70–89, unmatched <90... <70.
4. `player_key`: exact cleaned-name vs `dim_rookie_prospect`.
5. Review/unmatched → `ops.review_fantrax_crosswalk`, decided on the review page; a decision is stored in `dim_fantrax_crosswalk_override`, which `04z` reads first (#789). Nickname vets (Cameron→Cam Skattebo, Chigoziem→Chig Okonkwo, Christopher→Chris Brooks) needed manual gsis_id. As of 2026-06-06 (post 2025-YTD backfill): 2,288 scorer_ids, ~98% gsis.

## Dynasty Rankings Pipeline (section 04 — single EAV fact)

Whole-roster dynasty value/ranks. Sources have **incompatible metric vocabularies**
(DynastySharks 1/3/5/10-yr proj + 3D-value + analysis-text beside plain ranks), so
everything is stored long/EAV — new sources/metrics add ROWS, never columns. The only
source today is DynastySharks (KTC and FantasyPros are rejected, ADR-0022; their keys
and notebooks are gone); see `docs/SOURCES.md`.

**Refactored 2026-06-12 (via /grill-me): two-layer → single fact.** The old
`fact_dynasty_rankings` backbone is **retired**. `overall_rank`/`positional_rank` are
folded into the EAV as **source-prefixed** metric_keys (`ds_overall_rank`, `dsr_…`;
`etl_helpers.SOURCE_PREFIX`); player name/position/team/age come from `dim_nfl_players`
via a gsis relationship, not duplicated on a fact.

### fact_dynasty_ranking_metrics (the only dynasty fact, long/EAV)
```
snapshot_date  -- real DATE (was ISO text); manual cadence, time series   [key]
source_name    -- "DynastySharks"|"Composite" [key, partition]
source_player_id, format ("SF"|"TEPP")                                    [key]
metric_key     -- ONE source per key (FD: source lives in the dim)        [key]
source_uid     -- f"{source_name}|{source_player_id}" (crosswalk surrogate)
gsis_id        -- NEW: direct FK → dim_nfl_players (the fact's own player path)
metric_num / metric_text  -- numeric / text value
```
Every `metric_key` maps to exactly ONE source, so `dim_dynasty_metric.source_name` is the
sole attribution source-of-truth — the fact's `SourceName` column was **dropped from the
PBI model** (but `source_name` stays in the parquet: the partition load keys on it).
MetricNum/ranks default to **AVERAGE** (a summed rank is meaningless). The old
`MetricIndex` composite key + its hardcoded-date Power Query step are gone. Load =
replace-by-`(snapshot_date, source_name)`.

### composite_adp (notebook 04y — cross-source post-pass)
Per-source ADPs sit on incommensurable scales, so 04y percentile-normalizes within
`(source, format)`, averages, and re-ranks to 1..N = `composite_adp`, plus
`sources_count` confidence. Today it blends `ds_adp` alone (`ADP_KEYS`), so
`sources_count` is 1; add a key to blend a new source. Written as a `source_name="Composite"` partition keyed by **gsis_id**: since
#110 (2026-10-11, ADR-0018 decision 5) `source_player_id` = the `gsis_id` and `source_uid`
= `Composite|<gsis_id>`, so the fact's grain is non-null and unique (0 null, 0 duplicate;
it had 1,812 null-key rows before). No crosswalk row carries that `source_uid`; the rows
relate to players through `gsis_id` only. A metric where `0` means "no value
recorded" is listed in `etl_helpers.ZERO_IS_MISSING` (empty today). Runs AFTER `04h`.

### dim_dynasty_crosswalk
`source_uid` (PK) + `(source, source_player_id)` → gsis_id + player_key + match_method/score.
One table for ALL dynasty sources (vs per-source `dim_fantrax_crosswalk`).

### Power BI relationships (why source_uid exists)
`source_player_id` is **NOT unique** across sources — when a second source (FantasyPros,
since rejected) shared 240 name slugs with DynastySharks, a single-column relationship on it
broke (dup keys on the one-side → blanks/M2M, the "low match rate" symptom). PBI
relationships are single-column, and the grain is composite, so each fact + the
crosswalk carry **`source_uid` = `source_name|source_player_id`** (unique in the
crosswalk, 1381/1381). Model: `fact_*[source_uid] → dim_dynasty_crosswalk[source_uid]`
(many:1), then `dim_dynasty_crosswalk[gsis_id] → dim_nfl_players[gsis_id]`. Metrics
reach a gsis ~99.7% this way. **As of 2026-06-12 the metrics fact also carries `gsis_id`
directly** (its own active relationship to `dim_nfl_players`); the `source_uid`→crosswalk
path remains the ETL identity resolver. Players that don't resolve to a gsis drop out of
the model (the backbone no longer keeps them visible).

### Shared resolver (single source of truth)
**`etl_helpers.resolve_dynasty_crosswalk(identities, data_dir, overrides=None, ...)`**
— ONE matcher used by every section-04 source notebook (no per-notebook copies).
Mirrors 04z: exact clean-name vs `dim_nfl_players.display_name` → disambiguate
position/ACT/recency → fuzzy ≥90 (`review` 70–89, else `unmatched`); `overrides`
{source_player_id→gsis} → method `manual`; if no gsis but a `player_key` matches →
`rookie`. Each notebook builds identities, calls it, upserts its `source` rows.

### DynastySharks (notebooks 04h, 04x)
- `04h` pulls every DraftSharks board on each Close Day (public GET, no login; the README's 04h row has the detail): dynasty SF/TEPP (`ds_` keys), redraft (`dsr_`) and rest-of-season (`dsros_`). `04x` reads the manual workbook `data/raw/DynastyRankings_2026_ManualExtraction.xlsx` (DynastySharks SF/TEPP) and retires with #484. Parse manual sheets via `df.to_dict("records")` (itertuples mangles `1yr. Proj`/`AVG.` headers); the pos token `QB1` is QB + rank 1; `source_player_id` is a name slug.
- **metric_key vocab:** ranks `ds_`/`dsr_`/`dsros_` `overall_rank` and `positional_rank`; DS `ds_adp, proj_1yr/3yr/5yr/10yr, ds_value, analysis(text)`; Composite `composite_adp, sources_count`. The index is `dim_dynasty_metric`; each key is one source.

### dim_dynasty_metric (notebook 04c) — metric_key index
Curated transformer/seed (like dim_position) so PBI can use metrics as a **matrix
column axis**. Cols: `metric_key` (PK), `metric_label`, `metric_group` (Rank/Value/Tier/
Projection/Consensus/Market/Trend/Crowd/Notes — `Rank` added 2026-06-12, order 1–6),
`metric_order` (10s with gaps — controls column flow; set `metric_label` *Sort by column*
= `metric_order`), `value_type` (num/text), `direction` (up/down/neutral → conditional
formatting), and **`source_name`** (added 2026-06-12 — the one source that owns each key;
`Composite` for derived blends). 04c validates the seed covers every fact metric_key.

## Acquisition Ledger — `fact_roster_transactions` + derived `fact_fantasy_teams` (design 2026-06-13)

Event-sourced design (ADR-0003; build deferred to its own stage). The ledger is
SSOT; the roster fact is a projection.

- **`fact_roster_transactions`** (append-only event log): unified fact, one row
  per acquisition event, `event_type` discriminator (startup_auction /
  rookie_draft / fa_auction / fa_pickup / resign — resign = re-sign + franchise
  tag; add `drop` for dead-money realization). New event types add ROWS, not
  tables. `contract_value` ← Fantrax salary; `cap_hit` DERIVED by contract type
  (`dim_contract.cap_hit_pct` × value by `contract_year`, never stored twice);
  `dead_money` = guaranteed residual; Yo-Yo cap-exempt while `ml_games_left > 0`
  (see [startup-draft-board-05a.md](startup-draft-board-05a.md)). gsis via `dim_fantrax_crosswalk`.
- **`fact_fantasy_teams`** was designed as a replay of the ledger → latest
  active contract per rostered player. Since #97 `02e` builds it from the newest
  `getTeamRosters` reply `04r` saved, and the ledger adds `acquired_method` /
  `acquired_date`; out of season it builds from the replay.
- **Source/load**: the saved `getDraftResults` files (the capture, `04w`, was
  removed, #857), parsed by `02d`; full snapshot →
  replace-by-`(season, event_type)`, idempotent. Reuse `etl_helpers`.
- **A stray copy in `data/raw/` stops `02d`:** it reads every file that matches
  `fantrax_txn_history_*.json`, so a backup copy there repeats rows and fails
  the ledger key check. Keep backups in another folder.
- v1 scope = startup auction (35 rounds); schema forward-compatible.

## Unified Asset Identity — `asset_id` / `dim_roster_asset` (design 2026-06-13, ADR-0004)

Resolved via `/grill-with-docs`. Bridges the three identity regimes the league
had grown into (`gsis_id` players · `player_key` prospects · nothing for picks).

- **`dim_roster_asset`** = thin polymorphic bridge: `asset_id` (PK, opaque
  surrogate) → `asset_type` (player/prospect/pick) + nullable `gsis_id?` /
  `player_key?` / `pick_ref?`. Generalizes the crosswalks one level up.
- **Stability:** `asset_id` permanent; resolver migrates underneath. **Sign**
  (prospect→player) = identity continuity (same asset_id, `gsis_id` fills in) —
  kills the dual-FK null-flip. **Exercise** (pick→player) = consumption: pick
  retired, NEW player asset_id minted, `rookie_draft` row links
  `spent_asset_id`(pick) → `asset_id`(player).
- **Ledger key** is now `season_id + event_type + team_key + asset_id +
  event_seq` (was `gsis_id`; ADR-0004 amends ADR-0003). **Superseded
  2026-10-04 (#96, ADR-0016 d6):** `transaction_id + scorer_id + team_key +
  event_type`; `event_seq` is sort order only.
- **Picks event-sourced in the same ledger:** `pick_allocation` seeds initial
  ownership from the Fantrax `draftPicks.go` snapshot; `trade` defined but
  **dormant v1** (fresh startup, snapshot has no trade history). Pick horizon =
  current + ≥1 future `season_id` (current+2 during rookie-draft window = future
  confirm). `fact_fantasy_teams` derives pick inventory by replaying these.
- **`fact_draft_pick`** (renamed from `dim_draft_pick`, Round 4 2026-07-21) =
  team-asset table, same shape as `fact_fantasy_teams` (FKs out, no
  descriptive attributes of its own) — not a slowly-changing dimension.
  `pick_ref = (draft_season, division_id, overall_slot)`; `current_owner` +
  `original_owner` both populated (`original_owner` is **inferred**, not
  Fantrax-sourced — no such field exists in `getDraftResults` — from round
  1's own slot assignment expanded via the snake rule). `draft_type`
  ("Startup"/"Rookie") is explicit in parquet, derived per write-batch from
  the max round count (>5 → Startup). `contract_id="Pick"` FK to
  `dim_contract` (flat, all rows) preps a future union with
  `fact_fantasy_teams` into one players+picks asset table (not built yet).
  `fact_draft_pick_future.parquet` (04u, a step of the Daily Run in the Chain
  `future_picks`) is the sibling table for unslotted future-year picks, same
  `draft_type`/`contract_id` treatment.
- **`dim_season`** = calendar spine, PK `season_id` `"2026-2027"`; fantasy yr
  Mar 1 → before Mar 1; NFL dates from public schedule (nullable). New facts use
  `season_id`; `fact_draft_pick.draft_season` too.
- **Team identity:** resolve Fantrax `teamId → team_key` via a new
  `fantrax_team_id` column on `dim_fantasy_teams` (front-runs the owner-manifest
  task). Fact keys stay in league `team_key` space (A01–A14/B01–B14).
- **Valuation deferred:** a pick's market value is time-varying (≈0 in
  offseason, firms up weekly) → modeled as a snapshot-dated metric on the pick
  *class*, NOT a fixed `fact_draft_pick` attribute. v1 = inventory only.
- **`dim_pick_value_curve`** (notebook `04d`, **BUILT 2026-07-17**) — the
  "later" from the line above, landed for the `mouserat_trade-bud` project.
  Grain `(snapshot_date, source_name, draft_year, round, tier)`; only DraftSharks
  (dynasty TE-premium superflex) prices picks now: 1 flat value/round
  (`tier="All"`, no split, 12-team grid). KTC gave 3 tiers/round in the first
  build and is rejected (ADR-0022).
  Deliberately **not** part of `fact_dynasty_ranking_metrics` — the
  source cannot resolve to a specific `fact_draft_pick` row, so this is its own
  small transformer-style table (like `dim_position`/`dim_school`), not the
  player-identity EAV. Resolving a real pick to a curve value + interpolating
  our 28-pick rounds onto the 12-team grid is `mouserat_trade-bud`'s backend,
  not this table.
- **Migration posture:** new facts only; existing `gsis_id`/`player_key`/
  `draft_year` FKs unchanged until a deliberate migration.

## Owner Manifest — Fantrax → Sheet sync (design 2026-06-13, ADR-0005)

`dim_fantasy_teams`' Google Sheet becomes a **field-scoped synced mirror** of
Fantrax (upstream SSOT for owner/team attributes). Resolved via `/grill-with-docs`.

- **Join on `Fantrax-TeamId`** (managers aren't unique — one email owns multiple
  teams). Inner; update matched rows only; never add/delete rows.
- **Locked (never written):** `Division`, `Team ID` (team_key), `Fantrax-TeamId` —
  owner-only. **Synced from Fantrax:** Team Name, Team Abbreviation, Manager Email,
  Other Manager Email.
- **Diff-only writes** (changed cells only, idempotent, print diff first); write
  range guarded to exclude locked columns. Unmatched either side → soft-fail +
  a row in a review queue (04z pattern). **Planned, not built** (`docs/sources.yml`, `google_sheet_manifest_write`).
- The Sheet is **both read (01c) and written (sync)** — it is the merge point of
  Fantrax-owned + owner-owned columns, not a pure mirror.
- ⚠ **Build-time gate:** external write to shared content → explicit owner
  go-ahead + Sheets-API auth (owner-set-up, no assistant credential entry);
  manager emails are PII → writes scoped to the 4 mutable columns.
- `01c` adds `Fantrax-TeamId → fantrax_team_id` to its `_COL_MAP` (the column
  exists on the Sheet now; the seed's stale printed column list predates it).

## dim_fantasy_teams Cap Columns

**Changed 2026-07-11**: `dim_fantasy_teams` only carries the two cap facts
that are true independent of the roster:

| Column | Formula |
|---|---|
| `original_cap` | `CFG.total_cap` — static |
| `reinvestment_cap` | Cap the team bought for the season through a Reinvestment Tier (bylaws 11.2); added to cap room |

**Current rule (#97, closed 2026-10-31; ADR-0016's amendment):** the ETL
computes every cap figure once, in `notebooks/etl_cap.py`, and publishes it:
`cap_hit` and `cap_exempt` on `fact_fantasy_teams`, and one row per team per
season on `fact_team_cap` (`02h`). The Minors and IR slots are exempt, and any
other slot charges the full `contract_value`. The bot (`capmath.py`) and
trade-bud (`data_access.py`) only read those tables and hold no cap arithmetic.
The text below is the history and is out of date where it differs.

Everything roster-derived (`active_roster_salary`, `cap_hits_current_yr` /
dead money, `remaining_cap_current_yr`, `remaining_cap_next_yr`) used to be
an ETL rollup `02e` wrote back into this table — that was a second,
ETL-frozen implementation of the same math already sitting live on
`fact_fantasy_teams`, and it went stale under any Power BI report filter
(fixed 2026-07-11). It's now computed on read, not cached: DAX measures in
`pbi/mouserat2/.../_Measures.tmdl` (`'Active Roster Salary'`, `'Dead
Money - Active - Current Year'`, `'Remaining Salary Cap'`) for Power BI,
`discord_bot/capmath.py` for the bot. One formula (`original_cap -
(active_roster_salary + dead_money + reinvestment_cap)`), implemented
twice (DAX + pandas), not cached a third time in the parquet. *(Changed
2026-12-28, #980: the formula is now `original_cap + reinvestment_cap -
(active_roster_salary + dead_money)`, in `etl_cap.team_cap`; the DAX measure
still subtracts, until #624.)*

**Changed again 2026-07-13** (same reasoning, one column later): stored
`dead_money` dropped from `fact_fantasy_teams` too. A kept player's cap
charge is the FULL `contract_value` — `dim_contract.cap_hit_pct` is a
DEAD-MONEY-ONLY number (what's owed if you CUT the player), never applied
to a kept player's charge (an earlier bug in both capmath and the 02e
summary multiplied by it, a 2x understatement caught by the
`cap-ledger-auditor` gate). **Dead money changed 2026-10-11 (#96):** it is
its own fact, `fact_dead_money` (02f, from the ledger's drops). `capmath`
and the `02e` summary sum this season's rows per team; nothing sets or reads
`status == "Cut"` in Python any more. The three `"Cut"` DAX measures were
repointed to `Fact_DeadMoney` in #140 (2026-10-12). **Cap exemption is placement-based**
(`fact_fantasy_teams.roster_status == "Minors"`), not contract-type-based —
a Minor-*contract* player kept on the active roster is charged in full;
only the Minors *squad slot* zeroes the charge.

## Transformer Tables

`dim_position` and `dim_school` normalize raw values across heterogeneous sources.
Every ETL notebook that touches position or school data must join these transformers.
Maintenance: add a row when a new raw value appears — never add if/else logic downstream.
All FantasyPros and WalterFootball position codes confirmed covered; no additions needed as of 2026-05-13.

## 02a_fact_nfl_combine_pro_day_metrics Schema (key columns)

```
pfr_id, season              -- composite key
gsis_id                     -- FK -> dim_nfl_players (null pre-signing)
player_key                  -- interim FK -> dim_rookie_prospect (null for historical)
is_current_season           -- bool: season == CFG.draft_year
player_name, pos, school, cfb_id
draft_team, draft_round, draft_ovr
metric_source               -- "combine"
height_inches, weight
forty_yard, ten_split, bench_press, vertical_jump, broad_jump, three_cone, shuttle
hand_size, arm_length, wingspan  -- optional nflverse cols
```

## Shared Module — `notebooks/etl_helpers.py` (single source of truth)

Imported by the notebooks and scripts of `notebooks/README.md` (NOT copied — consolidated 2026-05-30, ~1,500 dup lines removed). Exports `LeagueConfig`, `clean_player_name`, `generate_player_key`, `parse_height_to_inches`, `_make_session`, `_parse_rank_date`, `add_players_from_source`, `ingest_ranking_source`, `append_review`, `resolve_dynasty_crosswalk` (shared dynasty matcher), `stored_manual_overrides`, `write_table(mode="replace_partition")` / `write_dynasty_review` (shared dynasty load and review writes), `DEFAULT_HEADERS`.

- `parse_height_to_inches` — `6'2"`, `6-2`, `602`, numeric, None
- `clean_player_name` — strip periods, normalize NBSP/apostrophes, lowercase. **Keeps apostrophes + suffixes** (feeds the deterministic `generate_player_key` hash → must stay byte-stable).
- `clean_name_for_match` — aggressive normalizer for fuzzy cross-source **matching only**: additionally strips apostrophes + generational suffixes (jr/sr/ii..v). Shared by `resolve_dynasty_crosswalk` (04h/04x) and the Fantrax crosswalk (04z). (2026-06-14: consolidated — was duplicated verbatim in 04z's local def + `resolve_dynasty_crosswalk._clean`.)
- `generate_player_key` — MD5 12-char deterministic hash of name+pos+school
- `add_players_from_source` / `ingest_ranking_source` — canonical alias-aware matcher/ingester (consolidating these fixed the auto-match alias-drop bug that had silently affected the 03 scrapers)

Config consolidation (swept 2026-06-14): 01b/01c/01d/01e/02b/03y/04z all import the shared `CFG` (no local `LeagueConfig` copy) — reference `CFG.initial_contract_years`, `CFG.fa_minimum_salary`, `CFG.team_sheet_csv_url`, `CFG.alias_name`, `CFG.path(CFG.fact_name)`, `CFG.fuzzy_*`, etc. **04a keeps its own `LeagueConfig`**: `run_pipeline.py`, `04s` and `04v` still read its `CFG` and `derive_week_label`, while `04m`, `04p`, `04r` and `04u` take `CFG` from `etl_helpers` (#857). All five `etl_helpers.LeagueConfig` table-name handles are live (`fact_name`/`crosswalk_name`/`nfl_players_name`/`rookie_prospect_name` via 04z+05a, `alias_name` via 03y).

## Fuzzy Match Workflow (notebook 02c)

1. `clean_player_name()` → exact match against `dim_rookie_prospect`
2. `thefuzz.fuzz.token_sort_ratio`:
   - ≥ 90 → auto-link
   - 70–89 → a row in `ops.review_fuzzy_matches` for a human decision
   - < 70 → new prospect, add to `dim_rookie_prospect`
3. **Consult `dim_player_alias` first** (key `(name_clean, position_raw)`): already-decided → skip review entirely. Only genuinely-undecided names reach fuzzy.
4. The owner decides the row on the review page (`app.review_decision`); each daily run applies the live decisions (`03z_apply_fuzzy_review`, `scripts/apply_fuzzy_review.py`) → appends them to `dim_player_alias`
5. Applying stamps the decision; no file is archived (`notebooks/README.md`, "Review queues")
6. `ingest_ranking_source` folds alias into `name_to_key` so matched name-variants attribute their ranking to the resolved `player_key` (else silently dropped)
