# mouserat_trade-bud: what is true today

Checked against the code on 2026-12-24. Where a number lives in code, the code
is the source; this note names the file. Run, layout and deploy steps are in the
[subfolder README](../../mouserat_trade-bud/README.md); the valuation formula and
its constants are in [trade-bud-valuation.md](trade-bud-valuation.md) and
[ADR-0013](../adr/0013-trade-bud-valuation-model.md).

## What it is for

A trade diagnostic for the 28-team, dual-conference IDP dynasty league. An owner
picks a team and a counterparty, reads each side's positional surplus and need,
builds a basket of players and draft picks, and sees one asymmetry number and the
cap effect on both sides. It adapts a baseball keeper-league app, but the signals
are football's: positional strength instead of category gaps, points-based IDP
scoring, draft picks as first-class assets.

It informs and never decides (`docs/PRINCIPLES.md`, principle 2): it issues a
percentage and a side, not a verdict, and blocks no trade the league allows.

## Decisions that still hold

- **Lives in this repo**, as `mouserat_trade-bud/`. The trade page and its backend
  read only the published `data/*.parquet`, never the database
  ([ADR-0014](../adr/0014-supabase-system-of-record-static-serving.md)). The signed-in
  owners' pages in the same folder read and write the `app` schema; see the
  [subfolder README](../../mouserat_trade-bud/README.md).
- The backend imports nothing from `discord_bot/` and computes no cap total: it
  reads `dim_fantasy_teams`, `fact_team_cap`, `fact_fantasy_teams` and, for GM
  Desk's Contracts page, `fact_dead_money`. It does work
  out each player's next-season salary from `dim_contract`, with a copy of the ETL's
  `carries_next_season` rule (`data_access.py`; a test holds the two equal).
- **Production is static JSON, no server, no secret**
  ([ADR-0012](../adr/0012-static-export-for-trade-bud.md)). FastAPI is a local dev
  server and the exporter's source of truth; `export_static.py` calls the router
  functions and reimplements nothing.
- **The trade page is one dependency-free `trade.html`**; its data calls
  all go through `api(path)`, apart from `init()`'s read of `meta.json`. The same-conference rule is checked in the page as well as in
  `POST /trade/evaluate`; on the static site the page check is a convenience,
  not a control.
- **Profiles are computed fresh per request on the dev server.** On the published
  site a profile is as old as the last deploy: `export_static.py` writes them all to
  `data/profiles.json`. Both a "my" and
  a "counterparty" profile infer the same signals; the counterparty's also lists
  `low_confidence_fields`.
- **Stance is one field**: Contending, Balanced or Future-Focused. It is
  inferred, pre-selected and one click to override. Cap tightness is a separate
  signal that feeds the risk threshold and never the stance.
- **Draft picks are tradeable assets** beside players, priced on the same 0-100
  scale so a mixed basket sums.
- **Duplicate-player league.** The same `gsis_id` can sit on one team in each
  conference at once, so ownership is a membership check on
  `(gsis_id, team_key)`, never a single-valued lookup.
- **The cap what-if** sheds each given asset's stored `cap_hit` and charges each
  received asset's full `contract_value`; the card states that assumption. A
  cap-exempt player has `cap_hit` 0, so the salary column shows `contract_value`
  and the cap sums use `cap_hit` (ADR-0016's #97 amendment). The card also shows
  next season's room before and after: each side sheds and takes on the
  `next_season_salary` of its assets, with no exempt slot, and a pick counts 0. It
  prints the day the Dead Money behind the figures is from (`meta.json`).
- **Do not move the exporter's `lru_cache` into `data_access.py`**, and write
  generated JSON with `allow_nan=False` (a bare `NaN` blanks a whole team in a
  browser). Both reasons are in the README.
- **`tests/test_pick_commensuration.py`** holds two invariants in every stance:
  no pick prices above the best player of its anchoring pool, and no player
  prices above its position's ceiling. A third test holds the clamp itself, on
  a made-up curve and pool: the pick maps below the pool's best player, the
  future scalar lifts it above that player, and the price comes out at the
  best player's value.

## How a trade is judged

Every value is stance-scoped (`contending`, `balanced`, `future`) and lies on one
0-100 scale. Code: `mouserat_trade-bud/backend/`.

**Player value** (`data_access.player_values`) is
`position ceiling x within-position percentile`.

- The percentile is taken inside one board and one position group, so a deep
  board does not outweigh a shallow one. Boards are averaged per player.
- The stance picks the board: Contending reads `dsr_overall_rank` (DraftSharks'
  redraft tree); Balanced and Future read `ds_overall_rank` (its dynasty tree).
  Each series is read at its own latest snapshot.
- Future folds a youth tilt into the ranking, before the ceiling:
  `score = percentile x clip(1 + (26 - age) x 0.03, 0.70, 1.20)`, re-ranked within
  board and position. A missing birth date means no tilt. The tilt cannot lift a
  value past its ceiling.
- A player no board covers is ordered by Fantrax fantasy points within the
  position and compressed into the band below the worst ranked player at that
  position. Ranking them on the open scale once put an unranked QB above every
  rated QB; keep the floor.
- The ceiling comes from `dim_position_ceiling` (`notebooks/04e`), the `ALL` row:
  value over replacement per position, where replacement is the best free agent
  in that conference, VOR averaged over the two conferences, then raised to
  `CEILING_EXPONENT` (0.5) and rescaled so the top position is 100. It is a
  multiplier, never the whole value, so no one position can own the board.

**Positional strength** (`positional_strength.py`) ranks every team 1..N at QB,
RB, WR, TE, DL, LB and DB by the mean value of its rostered players there, in
one pass on one scale. A team with no player at a position ranks last. The top
third of ranks is `surplus`, the bottom third `need`, the rest `neutral`. A
dual-eligible player counts toward every position he qualifies for in
`position_count`. The ranks are worked on one of two player sets (PR #1011):
`all` roster copies, or `contract` players only (a copy on an `FA` contract is
left out; one with no label counts). The set is picked once, on
`fact_fantasy_teams`. The exporter writes `positional-league.json` (`all`) and
`positional-league-contract.json`, and the trade page opens on `contract`. A
row's `has_values` is false where no copy at a position has a value; its rank
is then not shown. A filter on Positional Overview switches the set, and the
two small tables of Trade Analysis follow it. They show a dash for Rank and
Signal where a position has no player values, and sort it as the worst value,
as the big table does. Each row also carries `valued_count`: the copies of the set
whose own `position_group` is the position and that have a value of their own (a copy with
none is not counted). The average is taken over every copy of the position, a copy
with no value counting as 0, so `valued_count` is smaller than the divisor wherever a copy has none
(`position_count` still credits a dual-eligible player at every position).

**GM Desk's overview file** (`routers/overview.py`, `data/overview.json`, #999) holds
every number the overview page shows, so the page works out none: per team the cap
room of this season and the next (`fact_team_cap`), the activity level and its
four counts, and, for each set (`contract`, `all`), the age, the copies counted and
per position the rank, the value, its distance from the median of the league
(`from_middle`), `count`, `valued_count`, `top_third` (the rows labelled `surplus`) and
`has_values`. The ranks are those of `league_positional_strength` on the balanced
setting. Where `has_values` is false the rank, value and distance are null.
Each team also carries `conference_name`, the season's name of its conference from
`dim_division` (null where there is none). Two more fields are facts with no sentence,
which the page words: `coming_up`, a list sorted by time that holds past dates too, and
`moves_due`. A `coming_up` entry has `kind`, `at`, `week`, `last` and `playoff`. `at` is a
UTC instant in ISO form, or a plain ISO day where the source holds a day only
(`season_start`); `week`, `last` and `playoff` are null but for `lineup`. The kinds are
`lineup` (one per row of `dim_scoring_period` of the roster's season, at `start_at`, `week`
the period, `last` true on the highest, `playoff` from `is_playoff`), `results` (`end_at`
of the highest period), `choices_due` and `choices_final` (`deadline_at` and `final_at` of
the season's `fa_keep` row of `dim_choice_window`) and `season_start` (the next season's
`season_fantasy_start_date`). A source with no row gives no entry. `moves_due` holds, per
`list_name` and `move_to` of `fact_contract_move`, the `count` of rows whose `status` is
`Due now` (the `expiring` rows too, which the page draws no line for).

**Profile** (`profiles.py`):

- Stance comes from the mean age on contract alone (#999): the average over a
  team's rostered copies that are not on an `FA` contract (`1st`, `Minor` and
  every later label count), the set `contract` of `league_avg_age`. Under 25.0
  Future-Focused, over 27.5 Contending, else Balanced; under 23.0 or over 30.0 is
  high confidence. No standings signal is used. The profile's line reads Avg age
  on contract.
- Risk threshold comes from this season's remaining cap room as a share of the
  original cap: under 0.10 low, over 0.30 high, else medium. A tighter cap lowers the
  threshold.
- Every activity count takes the roster's season only (#999): the newest `season`
  of `fact_fantasy_teams`. The roster ledger is read by `season_id`; `fact_trade_log`
  by `event_date`, from the first to the last day of that season in `dim_season`
  (`season_fantasy_start_date`, `season_fantasy_end_date`), both days whole.
- Trade activity is ranked on the pieces a team gave plus got (`team_key_from` rows
  plus `team_key_to` rows of `fact_trade_log`), so a trade of 12 pieces weighs like
  six of 2. The profile also shows `trade_count`, the distinct trades
  (`transaction_id`), and `trade_pieces_out` and `trade_pieces_in`.
- Waiver and free-agent activity count the team's claim and drop rows on the
  roster ledger by `claim_method`. A drop made with a claim counts with it; a drop
  on its own counts for neither.
- All three signals take one tier rule: none is inactive; a count at or above the
  last team of the top third is active, ties included; the rest occasional.
- The overview page's level (`league_activity`, in `data/overview.json`) ranks each
  team on each of the three counts as a league share (ties share their average
  rank); the score is the mean of the three, so the three weigh the same. No move of
  any kind is inactive; a score at or above that of the last team of the top third
  is active; the rest occasional. The profile keeps its three lines.
- A count of 0 is low confidence: it cannot tell a quiet owner from one with no
  target yet. `risk_tolerance` and `injury_tolerance` have no data source and are
  always low confidence.

**Pick value** (`pick_value.py`) is quantile-mapped, then scaled
([ADR-0013](../adr/0013-trade-bud-valuation-model.md) decision 4):

- `dim_pick_value_curve` (`notebooks/04d`) holds generic `(year, round[, tier])`
  prices on a 12-team grid. The only source resolved today is DraftSharks, one
  flat value per round, with rounds 1 to 5 at most. A round past
  the last covered one takes that round's price. A year with no curve prices at
  50 times the stance scalar.
- A curve value's percentile within the source's own covered player pool maps to
  the same percentile of our-scale player value in that pool.
- The stance scalar then applies (0.85, 1.00, 1.25), and the result is clamped at
  the pool's highest player value.
- A slotted pick uses its slot; an unslotted future pick uses the middle slot of
  its division. Today the curve holds only flat rows, so the slot changes no
  price.
- The inventory is real: `fact_draft_pick` plus `fact_draft_pick_future`, whose
  `current_owner` carries on-platform pick trades. A draft is over for a division
  once its last slot is made, or once period 1 of its season has started; its
  unmade slots are dropped. The future picks of a season a division has already
  drafted are left out as soon as `fact_draft_pick` holds a grid for that season
  and division, an open draft included, so no pick lists twice. Once period 1 of
  a season has started, none of that season's future picks is listed, grid or no
  grid.

**Pareto check** (`pareto.py`) sums the given and received values of the "my"
side. `delta = receive - give`; `asymmetry_pct = |delta| / max(give, receive) x
100`; `favors` is the receiving side, the giving side or even. The page repeats
only that sum, in `evaluateTradeLocal()`, because it takes live input; every
asset's value comes from Python. `POST /trade/evaluate` also refuses an unknown
team, a cross-conference trade, an asset its side does not own and an unknown
stance.

## Fantrax's trade history (saved files)

The history came from the internal `fxpa/req` call `getTransactionDetailsHistory`
(no public REST endpoint exists for it). `04t`, which made the call, signed in, and
nothing signs in to Fantrax since 2026-11-28
([#760](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/760));
its capture was removed (#857) and the file is an exit notice. The saved pages
`data/raw/fantrax_txn_history_{season}.json` (never committed) are still read by `02d`
into `fact_trade_log` and `fact_roster_transactions`. The history stands still, and
so do the waiver and free-agent counts, until Ben loads it by hand with
`scripts/load_fantrax_history.py`. The saved pages hold two result sets, `"TRADE"`
and `"CLAIM_DROP"`, for every division.

- Rows are one per traded asset. `txSetId` groups a trade's legs and is the
  `transaction_id`. A trade leg has a null `transactionCode`; `CLAIM` and `DROP`
  mark free-agency rows. The `from` and `to` cells carry a real Fantrax team id,
  so ownership needs no name parsing. A pick row carries
  `draftPickDisplayParts` as bolded HTML text.
- `02d_fact_roster_transactions.py` parses it into `fact_trade_log` (one row per
  traded asset, players and picks, keyed `(transaction_id, asset_id)`; a pick leg
  that resolves to no pick goes to a review file) and into the roster ledger's
  `trade`, `trade_away`, `claim` and `drop` events. Pick legs stay out of the
  ledger so `02e`'s replay never sees a pick. A trade moves the contract the
  copy already holds. A claim takes its contract from Roster State first, then
  from the preseason capture (read only for a stint no Roster State row shows, and
  never for a minors-eligible player), and only then from the default: the contract
  last held in this conference this season, else the minimum `FA`, for a
  minors-eligible player too. A carried `Minor` stays `Minor` while the player is
  still minors-eligible and becomes `1st` once not.

## Open items

- Stance uses age on contract alone. `fact_matchup` holds the two scores of each
  matchup (`fpts_for`, `fpts_against`); a win is derived from them, so a standings
  signal could be built; nothing reads it.
- The activity counts take the roster's one season. A third season (#560) and the
  value of a trade's pieces (#941) are not read.
- `risk_tolerance` and `injury_tolerance` have no source.
