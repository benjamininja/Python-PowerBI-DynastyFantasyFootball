# `data/`

Star-schema tables as **local Parquet**, produced by the notebooks in `../notebooks/`.
Read with `pd.read_parquet`, written with `df.to_parquet(path, index=False)`.
Migration path to Microsoft Fabric: swap to `abfss://` + `spark.read.parquet` — schema is unchanged.

## Dimensions

| File | Key | Produced by | Notes |
|---|---|---|---|
| `dim_nfl_players.parquet` | `gsis_id` | 01e | Full nflverse registry; primary FK for all facts |
| `dim_rookie_prospect.parquet` | `player_key` | 01a, 03x, 03z | Current draft class; pre-signing proxy for `gsis_id` |
| `dim_fantasy_teams.parquet` | `team_key` | 01c | 28 league teams + conference/cap metadata |
| `dim_contract.parquet` | `contract_id` | 01b | Contract types driving cap-hit % and dead money |
| `dim_nfl_teams.parquet` | `team_abbr` | 01d | NFL team metadata |
| `dim_position.parquet` | `position_raw` | 01a | Raw → canonical position transformer (+ `side_of_ball`) |
| `dim_school.parquet` | `school_raw` | 01a | Raw → canonical school + conference transformer |
| `dim_player_alias.parquet` | `name_clean + position_raw` | 03y, 03z | Persistent fuzzy-match decisions (variant name → `player_key`) |
| `dim_fantrax_crosswalk.parquet` | `scorer_id` | 04z | Fantrax `scorer_id` → `gsis_id` + `player_key` |
| `dim_dynasty_crosswalk.parquet` | `source_uid` (= `source\|source_player_id`) | 04x | Unified dynasty-source id → `gsis_id` + `player_key`. `source_uid` is the single-column PBI relationship key (both dynasty facts carry it) |
| `dim_dynasty_metric.parquet` | `metric_key` | 04c | Index for `fact_dynasty_ranking_metrics.metric_key`: label/group/order/direction; matrix column axis (`metric_order` = flow) |
| `dim_season.parquet` | `season_id` | 01f | Calendar spine (ADR-0004): fantasy/NFL start-end dates + `relative_nfl_season_number` (0 = current, recomputed every run — never a frozen snapshot). Anchors phase-aware logic (04a week derivation, `scripts/run_pipeline.py` phase) and the Dead Money "current/next year" measures |
| `dim_division.parquet` | `season_id + conference` | 04p (Fantrax public API) | Season-scoped conference → themed division name (Riddell/Wilson for 2026-2027), from public `getLeagueInfo.teamInfo` (ADR-0016 amendment decision 12). A run replaces its own season's rows |
| `dim_scoring_period.parquet` | `season_id + period` | 04p (Fantrax public API) | Every Scoring Period of the season (17) from public `getLeagueInfo.scoringPeriods`: exact bounds `start_at`/`end_at` (UTC), `start_date`/`end_date` (days on the league's Eastern clock; neighbouring periods share a day), `is_playoff` (13–17), and the Update-Set state `update_set_state` (open / closing / closed; null for playoff and future periods) with `closed_at`. The key every in-season fact carries |
| `dim_fantrax_scoring_rule.parquet` | `season_id + category_id + position` | 04p (Fantrax public API) | The league's scoring rules from public `getLeagueInfo.scoringSystem`: Fantrax points per unit of each scoring category, one row per category and league position (QB, RB, WR, TE, DL, LB, DB). A category's default points fill the positions on the side of the ball of the block that lists it, and 0 means Fantrax does not pay the pair. Rules are Fantrax's, read every run, never typed. A run replaces its own season's rows |
| `dim_scoring_category.parquet` | `category_id` | 01h (seed, hand-run) | Scoring Category transformer: each Fantrax category's Category Group (seven, sorted 1 to 7), Unit, and the nflverse `load_player_stats` columns whose sum is its count (plus-joined; null where the season file is not known to hold it). Code and name are read from `dim_fantrax_scoring_rule`. A new category is one seed row |
| `dim_roster_asset.parquet` | `asset_id` | 02d (replay from 04w) | Polymorphic bridge (ADR-0004): one row per draftable asset — a player (`scorer_id`/`gsis_id`/`player_key`) or a pick (`pick_ref`; every row of `fact_draft_pick` and `fact_draft_pick_future` has one, #109). ETL-only: its value is resolving `asset_id` → identity in the ledger replay, not a model join |

## Facts

| File | Grain / key | Produced by | Notes |
|---|---|---|---|
| `fact_rookie_rankings.parquet` | `player_key + source_name + phase + draft_year` | 02c, 03b, 03d, 03x | Expert rankings, 10 sources, phase cascade |
| `fact_fantrax_adp.parquet` | `scorer_id + season + week` | 04a, 04z | Fantrax projection board + season-actuals backfill (incl. GP) |
| `fact_dynasty_ranking_metrics.parquet` | `snapshot_date + source_name + source_player_id + format + metric_key` | 04x | **The** dynasty fact — long EAV; ranks fold in as source-prefixed metric_keys (the separate `fact_dynasty_rankings` backbone is retired, ADR-0002) |
| `fact_nfl_combine_pro_day_metrics.parquet` | `pfr_id + season` | 02a | Combine/pro-day metrics, all seasons |
| `fact_scored_season_stat.parquet` | `gsis_id + season + category_id` | 02i | Each player's nflverse regular-season count per Scoring Category and what the league's rules pay for it, 2011 to the current season. A row where the count is not 0; a stat that pays 0 keeps its row. A two-sided player is paid on both sides. Every season is scored under today's rules (#473, ADR-0023). No Chain yet. ETL-only: no PBI model value |
| `fact_scored_player_season.parquet` | `gsis_id + season` | 02i | A player's games, league position (`position_source` says Fantrax's or nflverse's) and the `rules_season_id` that scored his season; each row of `fact_scored_season_stat` has one. 2011 to the current season. No Chain yet. ETL-only: no PBI model value |
| `fact_nfl_minor_eligibility.parquet` | `gsis_id + season + week` | 02j | Career regular-season games and the minors-eligible verdict (19 or fewer) of every player in the pool, from nflverse; one capture per Scoring Period. Replaces Fantrax's verdict in `fact_minor_eligibility` once 04v retires. ETL-only: no PBI model value |
| `fact_nfl_snap_counts.parquet` | `gsis_id + game_id` | 02g | Offense / defense / special-teams snaps and share per NFL game, current season (nflverse); `period` = the Scoring Period of the game date |
| `fact_nfl_injuries.parquet` | `gsis_id + season + week` | 02g | Weekly NFL injury report, current season (nflverse): game status, primary injury, practice status; `period` = the Scoring Period of the team's game |
| `fact_roster_transactions.parquet` | `transaction_id + scorer_id + team_key + event_type` | 02d (replay from 04w) | **The** roster ledger (ADR-0003) — event-sourced source of truth (`startup_draft`, `trade`/`trade_away`, `claim`/`drop`; last-event-wins per `(team_key, asset_id)` by `event_seq`). The key is stable across rebuilds (ADR-0016 decision 6): `transaction_id` is Fantrax's `txSetId` on a move and the slot's `pick_ref` on a draft pick; `event_seq` is sort order only. `period` is the Scoring Period the move takes effect in. `contract_source` says where the row's contract was read (`roster_state` / `preseason` / `default`; a `Minor` set by eligibility is `default`), or `no_stint` on a drop by a team the ledger never saw the copy join. `claim_method` says how a claim was made, inferred from the row's `bid` cell because Fantrax's history does not label it: `waiver` when the claim carried a bid (0.00 included), `free_agent` when the cell was empty; `claim_bid` keeps the amount. A drop made with a claim (same `transaction_id` and team) takes that claim's method and no bid; a drop on its own, and every other event type, has neither (#68). `fact_fantasy_teams` is a replay projection, never written independently. ETL-only: not surfaced in the PBI model directly — its value is producing 02e's projection |
| `fact_fantasy_teams.parquet` | `team_key + scorer_id` | 02e (newest saved roster reply; ledger adds provenance) | Current rosters, incl. `roster_slot` (Fantrax's Roster Slot as Starter/Bench/IR/Minors, the same words as `fact_roster_state`; Minors and IR are cap-exempt, ADR-0016's #97 amendment). `cap_hit` and `cap_exempt` are stored, stamped by `etl_cap`; Dead Money is `fact_dead_money` |
| `fact_dead_money.parquet` | `transaction_id + scorer_id + team_key + season_id` | 02f (from the ledger's drops) | Dead Money (ADR-0016 decision 5, #96): one row per season charged for each drop of a guaranteed contract, at that contract year's `cap_hit_pct` of the salary at the drop (`1st`: .50 in the drop's season, .40 in the next; `2nd`, `Tag`: one row; `3rd`, `X`, `FA`, `Minor`: none). `season_id` is the season charged. A drop that ends no stint (`contract_source = no_stint` on the ledger) is not charged. Rewritten whole on every run. Read by `02h`, which sums it per team and season into `fact_team_cap`; the bot and trade-bud read that table; not in Power BI yet (#140) |
| `fact_team_cap.parquet` | `season_id + team_key` | 02h (from `fact_fantasy_teams`, `fact_dead_money`) | The per-team cap table, this season and next (ADR-0016's #97 amendment): `charged_salary`, `ir_salary`, `minors_salary`, `dead_money`, `reinvestment_cap` (this season's row only) and `cap_room`. This season is the `season` on `fact_fantasy_teams`, not the calendar; each season's row carries only that season's Dead Money. Next season counts every contract with a following year, no slot exempt. Rewritten whole; read by the bot and trade-bud |
| `fact_roster_state.parquet` | `season_id + period + team_key + scorer_id` | 04r (Fantrax public API) | The Roster State of each regular-season Scoring Period from public `getTeamRosters?period=N`: `roster_slot` (Starter / Bench / IR / Minors), `salary`, `contract_id`, and `capture_date` (the day, on the league's Eastern clock, the period was last read). Replace-by-(season_id, period); every period that has started and is not closed is re-read each run. A period's roster is the roster at its lineup lock. Read by `02d` (each move's contract and salary), `02e` (`roster_slot`) and `04e` (who is rostered). ETL-only today |
| `fact_period_scoring.parquet` | `season_id + period + team_key + scorer_id` | 04s (Fantrax, logged in; not run since 2026-11-28) | Period Scoring: each rostered player's fantasy points per regular-season Scoring Period, per team. `fpts` as Fantrax serves it, split into `fpts_offense`, `fpts_defense` and `fpts_special_teams`; `is_starter` marks the players who count toward the Team Score. A rostered player with no live-scoring entry has no row. A period loads once its games are final and is replaced whole each run until it is closed. ETL-only today |
| `fact_matchup.parquet` | `season_id + period + team_key` | 04s (Fantrax, logged in; not run since 2026-11-28) | Matchups: one row per team per Scoring Period (two mirrored rows per matchup) with `opponent_team_key`, `is_home`, `fpts_for`, `fpts_against`. Win, loss and tie are derived from the scores. Loaded periods only; the future schedule is not stored. ETL-only today |
| `fact_preseason_salary.parquet` | `season_id + team_key + scorer_id` | one-off copy (#117; `contract_id` added #96) | **Frozen.** The salary and contract of every player copy rostered in the 2026-07-18 preseason capture, copied once from the retired `fact_roster_placement` (`contract_id` is its `contract` column as committed in `995f663`). Keeps the terms of a pick or a claim that left its team before Scoring Period 1. `02d` reads the contract only for a stint no Roster State row shows, and a minors-eligible player is `Minor` whatever it says. No writer, no Chain |
| `fact_minor_eligibility.parquet` | `scorer_id + season + week` | 04v | Weekly Yo-Yo Rule eligibility snapshot (Fantrax's own minors-eligibility verdict, rostered + FA). Durable week-over-week history of the eligible population. ETL-only: no PBI model value |
| `fact_draft_pick.parquet` | `pick_ref` | 02d (replay from 04w) | Completed-draft pick inventory: `current_owner` (post-trade) + `original_owner` (inferred from round 1's own slot assignment, expanded via the snake rule — Fantrax's API carries no pre-trade allocation field), `draft_type` ("Startup"/"Rookie", derived from the batch's max round). Team-asset table, same shape as `fact_fantasy_teams` |
| `fact_draft_pick_future.parquet` | `pick_ref` | 04u (Fantrax public API) | Future (unslotted, pre-draft) pick ownership, incl. already-executed pick-for-pick trades; `is_slotted=False` throughout, `draft_type` always "Rookie" |

## Inputs (manual extractions, in `raw/`)

- `raw/RookieRankings_2026_ManualExtraction.xlsx` — manual rookie-ranking sheets, ingested by `03x` (one sheet per source).
- `raw/DynastyRankings_2026_ManualExtraction.xlsx` — manual dynasty-ranking sheets (DynastySharks SF-PPR/TE-prem), ingested by `04x`.

> Note: `raw/` is gitignored, so these hand-curated inputs are **not tracked in git**.
> Un-ignore them explicitly if you want them in the repo.

## Not in git (see `../.gitignore`)

- `.pw_profile/` — Playwright browser session of the Fantrax scraper, not used since 2026-11-28. **Contains tokens; never commit.**
- `raw/` — verbatim API captures (Fantrax `04a`) + manual extraction xlsx (see Inputs).
- `review/` — fuzzy-match review CSVs (`review_*.csv`) and their `*.applied_YYYYMMDD.csv` archives.
