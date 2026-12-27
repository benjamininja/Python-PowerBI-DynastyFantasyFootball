# nflverse supplies only snaps and injuries; Fantrax supplies points and games played

- Status: accepted. Designed through HITL grilling on 2026-09-27 ([#85](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/85)); built 2026-10-12 in [#86](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/86) (`notebooks/02g_nflverse_inseason.py`).
- Date: 2026-09-27
- Scope:
  - the deferred "In-Season Tables" spec (`fact_nfl_player_stats`, `fact_nfl_season_injuries`)
  - the nflverse map (#71) and Period Scoring (#81)
  - `notebooks/05a` career games played

## Context

- The deferred spec planned a weekly `fact_nfl_player_stats`. `load_player_stats` returns one wide frame of about 150 columns (#84).
- The league scores raw fantasy points, and Fantrax is the scoring authority. Nothing reads per-stat columns.
- The owner wants, per player: games played, points per Scoring Period, year-to-date points, snaps by Unit, and points by Unit.
- Fantrax already covers the points side. Checked live on 2026-09-27:
  - `getLiveScoringStats {period, playerViewType:'2'}` returns Starters and Bench.
  - Each player has one `{scipId, sv, av, fpts}` per stat, and `fpts` is already weighted by position.
  - `scipId` is `<group>#<categoryId>#<pos>`, with `1010` = offense and `1020` = defense. Category names come from the public `getLeagueInfo` → `scoringCategorySettings`.
- Games played and year-to-date points come from `getPlayerStats` (04a).
- Snap counts per Unit exist only in nflverse.
- GLOSSARY.md keys every in-season fact by (season, Scoring Period). NFL weeks and Scoring Periods don't map one-to-one.

## Decision

1. **No nflverse stats table.** `fact_nfl_player_stats` is dropped. Points, points by Unit and games played come from Fantrax, so the numbers always match what the league scored.
2. **Unit tagging.** Special Teams = Return Yards (`3218`) and Blocked Kicks (`256g`). Every other stat takes its Fantrax group. Period Scoring by Unit is modelled in #81. *Modelled in [ADR-0016's 2026-10-03 amendment](0016-roster-state-from-snapshot-ledger-is-provenance.md#amendment-2026-10-03-in-season-fact-model-81) (decision 1): `fpts_offense`, `fpts_defense` and `fpts_special_teams` columns on `fact_period_scoring`; per-stat values are not kept.*
3. **Two nflverse facts, current season only:**
   - `fact_nfl_snap_counts`, keyed `(gsis_id, game_id)`: NFL `season`, `week`, `team`, and offense/defense/special-teams snaps and pct. `pfr_player_id` maps to gsis through `load_rosters_weekly.pfr_id`. Unmapped rows (almost all OL/LS, who can't be rostered) are dropped, and the count is printed.
   - `fact_nfl_injuries`, keyed `(gsis_id, season, week)`: `game_type`, `team`, `report_status`, `report_primary_injury`, `practice_status`.
4. **Grain.** Both facts keep their native NFL grain and carry a stamped `period`. It comes from the game date, or for injuries the week's game date, checked against `getLeagueInfo.scoringPeriods`. Joins to Period Scoring use `(season, period, player)`.
5. **Lifecycle.** Each run replaces the current season. These facts are **not** Update-Sets: they have no freeze and no Drift, and nflverse corrections simply land. Fantrax Period Scoring keeps the Update-Set lifecycle (ADR-0015).
6. `05a` counts career games played as snaps > 0 from its own pull. The fact is not backfilled with earlier seasons.

## Consequences

- #86 builds the two facts and needs a `scoringPeriods` date lookup. It no longer builds a stats table.
- Points by Unit for free agents are not covered, because live scoring holds only rostered players. #79 confirms whether IR and Minors appear under BENCH.
- `mouserat_trade-bud`'s `injury_tolerance` gets a data source.
- Per-stat NFL detail (targets, yards, tackles outside league scoring) isn't stored. It can be re-pulled whenever a need appears.

## Alternatives considered

- **Keep the wide nflverse stats table.** Rejected: no consumer, and it duplicates Fantrax.
- **Score nflverse or Fantrax stat counts with our own copy of the rules.** Rejected: it re-implements position-weighted scoring that Fantrax already applies per stat. *Amended 2026-11-08: allowed for the baseline only, with the rules read from Fantrax; see [the amendment below](#amendment-2026-11-08-the-baseline-scores-nflverse-counts-with-fantraxs-rules-432-473).*
- **Roll snaps up to the Scoring Period.** Rejected: it loses per-game detail, and playoff periods don't map one-to-one.
- **Treat these facts as Update-Sets.** Rejected: nflverse is external and can always be re-pulled. Freezing it only adds Drift noise.
- **Backfill career snaps.** Deferred by the owner: current season only.

## Amendment 2026-11-08: the baseline scores nflverse counts with Fantrax's rules (#432, #473)

- Decided in the owner grill #432 (rounds 1 and 5; design record issuecomment-6724713427). Recorded in [ADR-0023](0023-mouserat-baseline-own-source.md).

1. **Scoring nflverse counts is allowed for the baseline only,** with the rules read from Fantrax's `getLeagueInfo.scoringSystem` by 04p and never copied by hand. The rejection of our own copy of the rules (Alternatives considered, bullet 2) stands for everything else.
2. **League points stay Fantrax's.** Period Scoring, Team Scores and every cap or matchup figure keep Fantrax as their source (decision 1 unchanged). The baseline's scored points are a model input, checked against Fantrax by a drift check that fails its step.
3. **The league's scored categories' counts are stored,** one row per player, season and category, for the 15 most recent full seasons plus the current one, with a second table of one row per player and season for games, position and the rules season. This narrows the Consequences line on per-stat detail: stats outside league scoring are still not stored and are still re-pulled whenever a need appears.
4. Decisions 2 to 6 are unchanged: no wide stats table, and the snap and injury facts keep their grain and lifecycle.
