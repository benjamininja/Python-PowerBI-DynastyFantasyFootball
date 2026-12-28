# Fantrax: the draft board is dead, the Players grid is the table's shape (2026-07-31)

> Moved here from `.claude/memory/` on 2026-12-26 (#633). Parts of this note are
> history and were not checked again in the move. Where it and the code disagree,
> the code is right: correct the note in the PR that changes the code.

`getDraftRanks` **stopped working the moment the startup draft completed** — it
returns only *"The draft has already been completed, thus you can no longer
access this page"*. The Players grid (`getPlayerStats`) is a different method and
was unaffected. Since 2026-11-28 nothing signs in to Fantrax (#760) and the
sign-in and browser capture were removed (#857, PR #993). What `04a` keeps is the
parser of saved Players-grid files (`player_stats_to_frame`, `check_universe`,
`load_fact`), `CFG` and `derive_week_label`. `fact_fantrax_adp` keeps the rows
captured before then; `docs/sources.yml` (`fantrax_playerstats_grid`) has the
status.

## The asymmetry that made the old board unusable

The old board filtered the two sides of the ball differently:

- offense survived only if `statsAll[4]` (Fantrax **global** ADP) was non-null —
  and that ADP is offense-only redraft demand, ~282 players league-wide;
- IDP survived on `teamShortName != '(N/A)'` — the full active-roster universe.

So the board's 1,656 rows were 1,374 IDP + 282 offense. Measured against the
Players grid, active-roster only: QB 39 -> 118, RB 90 -> 209, WR 116 -> 390,
**TE 38 -> 206 (5.4x)**, IDP unchanged at 1.0x. Any scarcity/replacement math
built on the old board bakes in this artifact.

## No partition holds ADP

The grid serves no ADP column, and the `adp` column left `fact_fantrax_adp`
(#521, `docs/data_model.yml`). The `2026/DRAFT` partition is the old board
relabelled (1,656 rows, computed rank only). Dynasty ADP is `composite_adp` in
`fact_dynasty_ranking_metrics`, the one the bot's `/player` card reads.

## Rk depends on the request timeframe (2026-10-03)

This describes the saved captures. `getPlayerStats` serves Fantrax's Rk in two
places: `statsTable[].scorer.rank` and a first header column (`shortName` `Rk`,
key `rankOv`, index 0). **A `BY_DATE` request gets neither.** The split is by
timeframe, not by preseason vs in-season.

| Raw capture (`data/raw/fantrax_playerstats_*`) | `seasonOrProjection` | Rk | Header cols | `statsTable` rows |
|---|---|---|---|---|
| `2025_YTD` (season actuals) | `SEASON_23j_YEAR_TO_DATE` | yes | 27 (incl. `%D`, `ADP`) | 8,651 |
| `2026_wkPRE` (preseason) | `PROJECTION_0_23l_SEASON` | yes | 26 | 8,633 |
| `2026_01`, `2026_02` (rebuilt weeks) | `SEASON_23l_BY_DATE` | **no** | 25 | 6,213 |

- **What 04a does**: `player_stats_to_frame` keeps `scorer.rank` when any row
  of the pull has one. Otherwise it ranks the whole pool (before the
  active-roster filter) by that pull's FPts via `_fpts_rank`: FPts > 0 only,
  ties in response order, zero-FPts null. The switch is all-or-nothing per
  pull, so one partition never mixes the two scales.
- **The derived rank is a stand-in, not Fantrax's Rk.** Against PRE's served
  rank it is exact for 98.5% of scored players (every miss inside a tied-FPts
  block, max difference 2). Against 2025 YTD it is exact for only 40%: tie
  blocks are larger, and a dual-eligible player has one Fantrax rank but
  different FPts on the offense and defense pages. Fantrax also ranks
  zero-FPts players in an alphabetical tail; the derived rank leaves them
  null.
- **Which partition holds which**: `2025/YTD` and `2026/PRE` = served.
  `2026/01` and `2026/02` = derived (857 and 1,078 of 1,956 rows; filled
  2026-10-03 by offline replay of the raw captures, PR #122). `2026/DRAFT` =
  the retired board's own computed rank (1,250 of 1,656).
- **Fixtures**: `playerstats_page.json` is the `BY_DATE` shape (no rank);
  `playerstats_page_ranked.json` is the 2025 YTD shape (served rank, `Rk` at
  header index 0).
- **Briefing `fantrax-payload-analyst`**: say which request built each file
  (the table above). Without that, its first report on this bug blamed
  "in-season" for what was a `BY_DATE` effect.

Related: [trade-bud-valuation.md](trade-bud-valuation.md), [data-model.md](data-model.md).
