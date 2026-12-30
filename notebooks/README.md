# `notebooks/`

ETL notebooks that build the Parquet tables in `../data/`. Numbered in run order.

## Numbering convention

`NN<letter>_name` — the **group prefix** is the project pattern; the **letter** is
order within the group (`x`/`y`/`z` reserved for late-stage / apply / resolver steps):

| Prefix | Domain |
|---|---|
| **01** | Core **dimension** tables (registries, transformers, seeds) |
| **02** | Core **fact** tables (combine metrics, schema seeds) |
| **03** | **Rookie-ranking** tables & processes (draft-class expert ranks → `fact_rookie_rankings`) |
| **04** | **Dynasty-ranking** tables & processes (whole-roster value/ranks → `fact_dynasty_ranking_metrics`, plus Fantrax) |

> **Run convention:** execute every notebook with **CWD = repository root** (not `notebooks/`),
> so relative paths like `data/...` resolve. The shared module is imported via a small
> bootstrap that adds `notebooks/` to `sys.path` regardless of CWD.

## Environment setup

`requirements.txt` at the repo root is the loose list people edit and the
source of truth for the `.venv` dependency list. `requirements.lock` is
generated from it (exact versions of every package, for Windows and Linux) and
is what CI installs. Install the same versions CI runs with:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.lock
```

Refresh the locks after a change to any loose list (needs `uv`; run from the
repo root, then commit the three `.lock` files; never edit one by hand):

```powershell
uv pip compile requirements.txt --universal --python-version 3.15 -o requirements.lock; uv pip compile discord_bot/requirements.txt --universal --python-version 3.15 -o discord_bot/requirements.lock; uv pip compile mouserat_trade-bud/backend/requirements.txt docs/site/requirements.txt --universal --python-version 3.15 -o docs/site/requirements.lock
```

The command keeps the pins already in a lock while they still fit the loose
list. To move versions, add `--upgrade` (every package) or
`--upgrade-package <name>` (one package) to the `uv pip compile` call.
`tests/test_lock_fit.py` fails when a lock no longer fits its loose list.

The last file locks the trade-bud backend and the docs site together because
`pages.yml` and `docs-build.yml` install both into one environment.

Includes `nbformat`/`nbclient`/`nbconvert`, needed only for headless notebook
execution (`python -m nbconvert --to notebook --execute --inplace ...` — CI,
Claude Code, scheduled jobs), not for interactive VS Code editing. If a
notebook run fails on `ModuleNotFoundError`, add the package here rather than
`pip install`-ing it ad hoc — this file is what keeps re-runs reproducible.

`--inplace` also rewrites the notebook's metadata (run timestamps, cell ids).
To run one without changing its file, leave `--inplace` out and pass
`--output-dir <a folder outside the repo>` and `--output <name>`.

## Running the `.py` scripts

Launch the `.py` scripts (`02d`, `02e`, `04p`, …) through the repo-root
launcher so they always use the project venv:

```powershell
.\run.ps1 notebooks\02h_fact_team_cap.py        # extra args pass through
```

A notebook runs the same way (`.\run.ps1 notebooks\01c_dim_fantasy_teams_seed.ipynb`
executes it in place through nbconvert).

If Windows answers "running scripts is disabled on this system", allow local
scripts once, for your own user only (#976):

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

A hand run writes only `data/*.parquet` unless it is told to use the store
(ADR-0014). `-Store`, written before the script, loads `ETL_STORAGE` and
`SUPABASE_DB_URL` from the environment or `.env` into that one run's process,
prints neither, and leaves the shell's environment alone:

```powershell
.\run.ps1 -Store notebooks\01c_dim_fantasy_teams_seed.ipynb
```

It stops when `.env` does not name the store. Never add `-Store` to
`scripts\load_contract_choices.py`: it reads the published snapshot only and stops
under the store (ADR-0025 decision 7). Nothing in `etl_helpers` reads `.env`, so
pytest never picks the store up from it.

`run.ps1` pins `.venv\Scripts\python.exe`. Don't use VS Code's "Run Python File"
or a bare `python x.py` — those pick the *selected* interpreter (usually anaconda
base), which lacks `playwright` and ships a broken `pyarrow`
(`Repetition level histogram size mismatch`). The repo has two venv folders
(`venv\` and `.venv\`); the launcher pins the correct one.

## Shared module

- **`etl_helpers.py`** — single source of truth for `LeagueConfig`, `clean_player_name`,
  `generate_player_key`, `parse_height_to_inches`, `_make_session`, `_parse_rank_date`,
  `add_players_from_source`, `ingest_ranking_source`, `append_review`. The notebooks import
  from it rather than carrying copies.
- **`etl_checks.py`** — the publish-gate check suite (ADR-0008 amendment, #115).
  It runs Table Gates (grain, required keys, schema, shrink) with parameters from
  `docs/data_model.yml`, plus domain checks (coverage), and files Review findings
  to `data/review/review_check.csv`. `scripts/run_pipeline.py` runs it after each
  Chain; `--check-only` runs it alone.

## Notebooks

| # | Notebook | Output |
|---|---|---|
| 01a | `01a_dim_rookie_prospect.ipynb` | `dim_position`, `dim_school`, `dim_rookie_prospect` |
| 01b | `01b_dim_contract_seed.ipynb` | `dim_contract` |
| 01c | `01c_dim_fantasy_teams_seed.ipynb` | `dim_fantasy_teams` (from Google Sheet, read as a service account). Step `01c_dim_fantasy_teams` of the scheduled run, in its own `team_manifest` Chain: an unset or unreadable `GOOGLE_SHEETS_KEY_FILE` fails the step with one line and holds only this table. The step runs out of `data/outputs/`, so the tracked notebook stays output-free (#614) |
| 01d | `01d_dim_nfl_teams_seed.ipynb` | `dim_nfl_teams` |
| 01e | `01e_dim_nfl_players_seed.ipynb` | `dim_nfl_players` (maps nflverse names → canonical schema) |
| 01f | `01f_dim_season_seed.ipynb` | `dim_season` (calendar spine, current+2; ADR-0004) |
| 01h | `01h_dim_scoring_category.ipynb` | `dim_scoring_category`: each Fantrax Scoring Category's Category Group, Unit and nflverse column map (#473, ADR-0023). Code and name are read from the stored `dim_fantrax_scoring_rule`; fails by name on a rules category with no seed row. Tackles - Solo counts `def_tackles_solo` and `def_tackles_with_assist` together: Fantrax pays a tackle with an assist as a solo tackle (#1056). Runs every day in the scheduled run (Chain `baseline`, after `04p`; #1125), so a changed line of the map reaches the database with the next run; no network |
| 02a | `02a_fact_nfl_combine_pro_day_metrics.ipynb` | `fact_nfl_combine_pro_day_metrics` |
| 02c | `02c_fact_rookie_rankings_seed.ipynb` | `fact_rookie_rankings` (schema seed) |
| 02d | `02d_fact_roster_transactions.py` | `fact_roster_transactions` ledger + `dim_roster_asset` + `fact_draft_pick` (replay from 04w JSON), plus the trade / claim / drop legs and `fact_trade_log` from 04t's capture (keyed `(transaction_id, asset_id)`: a pick leg is resolved to its pick, every pick has a `dim_roster_asset` row, and a leg that resolves to no pick goes to `data/review/review_trade_log_picks.csv`). Each move's contract is read off `fact_roster_state` by the Scoring Period Fantrax says the move takes effect in (the `week` cell): a draft pick and a claim read the first Roster State inside the stint they start, a trade and a drop the latest one before they take effect; a pick or a claim that no Roster State shows takes the preseason capture's contract when the capture falls inside its stint and the player is not minors-eligible; else it is defaulted (`Minor` if minors-eligible; ADR-0019). `contract_source` records which, and marks a drop that ends no stint (`no_stint`). Ledger rows are keyed `(transaction_id, scorer_id, team_key, event_type)` — Fantrax's `txSetId`, or the slot's `pick_ref` on a draft pick — and `event_seq` is sort order only (ADR-0016 decision 6). A pick's or a claim's salary is read off the preseason capture (`fact_preseason_salary`) or that first Roster State, else the draft-season ADP salary floored at the league minimum (pick) or the inherited salary / league minimum (claim). A claim's `bid` cell sets `claim_method` (`waiver` with a bid, `free_agent` without) and `claim_bid`; a drop made with a claim takes its method (#68) |
| 02f | `02f_fact_dead_money.py` | `fact_dead_money`: Dead Money from the ledger's drops, one row per season charged (ADR-0016 decision 5, #96). The schedule is read from `dim_contract` (the guaranteed rows of the dropped contract's type from its year on) and the seasons from `dim_season`. A drop that ends no stint (`contract_source = no_stint`) and a drop with no salary are skipped. Rewrites the whole table; no network |
| 02g | `02g_nflverse_inseason.py` | `fact_nfl_snap_counts`, `fact_nfl_injuries`: snaps by Unit per game and the weekly injury report, current season, from nflverse (ADR-0017, #86). Each row carries the Scoring Period of its game date, read off `dim_scoring_period`. Snap rows with no `gsis_id` (offensive linemen, long snappers) are dropped and counted. Each run replaces the season; no login. In the scheduled run it is the `injury` group, in-season only |
| 02i | `02i_nflverse_scored_history.py` | `fact_scored_player_season`, `fact_scored_season_stat`: the scored history of the MouseRatPresents Baseline (#473 brief 4, ADR-0023). nflverse regular-season counts, 2011 to the current season, scored with the newest `dim_fantrax_scoring_rule` through `dim_scoring_category`'s map; games and the league position per player-season. A player listed at more than one position is paid, per category, by the first listed position that pays it, so a WR,DB is paid on both sides as Fantrax does; his position in the player table stays the first listed one. A counted stat that pays 0 keeps its row, with 0 points; a category with no nflverse column (blocked kicks) scores 0 and its cost is printed. Every season is scored under today's rules. A drift check against the closed periods of `fact_period_scoring` fails the step before any write: a player passes within 0.5 points plus 2 percent, and fewer than 95 percent passing, or a position's summed points off by more than 1 percent, fails (the owner's bar, 2026-12-28). It gates only the season whose rules are the newest in `dim_fantrax_scoring_rule`; an older season is printed, and a run that gates nothing says the drift was not checked. Printed only, never a gate: the 2025 totals against `fact_fantrax_adp`; our points from period 1 to the last period held against the `fact_fantrax_adp` row of that week. Fantrax pays a tackle with an assist as a solo tackle, so `01h` maps Tackles - Solo to `def_tackles_solo+def_tackles_with_assist` (#1056); Each run scores the whole window (the 15 most recent full seasons plus the current one, about 17 seconds) and writes a table whole only when it differs from the stored one, the stat table first: a changed rule, map line or category, a player Fantrax lists at another position, a correction by nflverse and a season that left the window all come through by themselves, and a second run writes nothing. A season nflverse returns no rows for fails the step by name; only the newest may be missing, and only while none of it is stored. No login. In the scheduled run's step table, Chain `baseline` with `01h` (#1125): the two tables are published with no rows until the first Daily Run after that merge fills them |
| 02j | `02j_nflverse_minor_eligibility.py` | `fact_nfl_minor_eligibility`, grain `(gsis_id, season, week)`: every player in the pool with his career regular-season games and whether he is minors-eligible (20 or fewer; ADR-0019 decision 1 as amended 2026-11-14, #524, #544). A game is a regular-season game with a snap from 2012 on (`load_snap_counts`), a regular-season stats row before it; playoffs never count. One capture per Scoring Period (`week`), replaced by each run. After Fantrax's newest eligibility capture (`04v`, last 2026-11-22) it is the verdict: `etl_minor_eligibility` merges the two (Fantrax's lists stand for the days they cover; a player nflverse cannot place keeps Fantrax's last verdict), and `02d`'s Minor default, the contract lists and the `minor_contract` check all read that one result (owner's answer on #524, 2026-11-29; ADR-0019). The `minor_drift` Review check still compares the two on Fantrax's newest day, and reads "not compared" once no nflverse capture sits within a day of it. Stops on an empty load rather than make everyone eligible; no login. In the scheduled run's step table; it ran on 2026-12-22 |
| 02e | `02e_fact_fantasy_teams_derive.py` | `fact_fantasy_teams`, grain `(team_key, scorer_id)`: the current roster, from the newest `getTeamRosters` reply 04r saved (`roster_slot`, salary and contract are Fantrax's; Starter / Bench / IR / Minors, as in `fact_roster_state`). The ledger adds `acquired_method` / `acquired_date` from the move that opened the copy's open stint, else `unknown`. `etl_cap` stamps `cap_hit` and `cap_exempt` (the Minors and IR slots are exempt; ADR-0016's #97 amendment). Fails in season with no saved reply; out of season builds from the ledger replay with slots blank. `--raw-dir` reads the replies from another folder. Written through the storage seam; no network |
| 02h | `02h_fact_team_cap.py` | `fact_team_cap`, grain `(season_id, team_key)`: the published cap table, this season and next (ADR-0016's #97 amendment), with `etl_cap`'s rules. This season is the `season` on `fact_fantasy_teams`, never the calendar. Each season's row carries only that season's Dead Money. Fantrax's Salary Remaining sits on the current-season row, from the newest `standings` reply `04s` saved for that season; the Review check `salary_remaining` compares it on Fantrax's basis on the same league day. `--raw-dir` reads the replies from another folder. Rewrites the whole table; no network |
| 02k | `02k_fact_contract_move.py` | `fact_contract_move`, grain `(list_name, team_key, scorer_id)`: the commissioners' three contract lists (#545), built by `etl_contract_moves` off the current roster. Minor to 1st both ways (a Minor past 20 games, or an eligible draft pick or dropped Minor on `1st` or `FA`; eligibility is Fantrax's newest list, or nflverse's count once that is newer, and the reason names which says a copy is due), Expiring (`X`, `6th`, `Tag`) and the re-sign Decision table (`2nd`, `FA`). A row exists only inside its window (7 days before its date, and past it for Minor to 1st and Expiring; a Decision row ends on the re-sign deadline day, none after it, PR #1152), so the table may hold zero rows (`shrinks_by_design`). It needs `02e` alone and runs every day, reading the ledger and 04v's eligibility as stored (a copy on `FA` now whose open stint on the ledger holds another label is left out of the move back to Minor, and the run logs the count). Dates come from `dim_choice_window` (`resign` for `2nd`, `fa_keep` for `FA`) and from the last period in `dim_scoring_period`, not from `LeagueConfig` settings (PR #1152). Fails and writes nothing when the roster, Fantrax's eligibility capture or the teams are empty or missing. Rewrites the whole table; no network |
| 02l | `02l_contract_choices.py` | `fact_contract_choices`, grain `(season_id, team_key, scorer_id, choice_kind)`, and `dim_choice_window`, grain `(season_id, choice_kind)`: the owners' choices, public once their deadline has passed, and every deadline, open ones too (ADR-0025 decision 3, #962). It reads `app.contract_choices` and `ops.choice_deadline` through `etl.read_source` as `etl_writer`, whose policy shows a choice only after its deadline, so the step has no filter of its own; it never reads `changed_by` or `locked_value`. It writes only the rows that are new or differ (a commissioner's correction is carried; a run with nothing changed writes nothing). A published choice is never unpublished: if one is gone from the source, if the source no longer shows a deadline for a window whose choices are published, or if it shows no deadline at all, it fails and writes nothing. A deadline is copied as it stands: the database refuses to move or delete one that has passed. With no database it says so and exits 0. Runs every day in its own `contract_choices` Chain, so a failure holds only these two tables, not the rosters. The first publication is the first Daily Run after the owner's merge: both tables are tracked as empty snapshots, so that run fills and publishes them by its data PR, with no hand run of `scripts/export_tables.py` |
| 02m | `02m_fact_rollover_label.py` | `fact_rollover_label`, grain `(season_id, team_key, scorer_id)`: each rostered copy's expected 2027-28 label and salary, for GM Desk's checklist (#964) and the check after the rollover (#963) (#559, ADR-0024). `1st` becomes `2nd` at the same salary; a `Minor` stays `Minor` while `etl_minor_eligibility`'s newest list holds the player and becomes `2nd` off it; an `FA` copy with a `keep` choice becomes `X` at its price in `fact_salary_price_list`, one with `let_go`, no choice or claimed after the deadline returns to the pool (`decision`: `kept`, `let_go`, `no_choice`, `not_applicable`). `no_choice` is told from `not_applicable` by the ledger, `fact_roster_transactions`, as it stood at the `fa_keep` deadline on the New York clock: an open stint of that team then is `no_choice`. A ledger that does not reach the deadline, or a player kept by another team of the same Conference, gives a row to check by hand. Before the deadline an `FA` copy has an empty `decision`. The row remembers the label and salary a copy had before it was relabelled (`contract_was`, `salary_was`); what is expected of it follows the keep choice, the price list and the eligibility list as they stand. Once `fact_fantasy_teams` holds the next season, the Review check `rollover_label` (`etl_checks`, #963) compares that roster with these rows and files one finding per copy whose label, salary or return to the pool is not as expected; it reads "not compared" before the rollover and never blocks a run. The Review check `claimed_contract` (#1004) looks at the copies that check leaves out, those that came in after the rollover and left the pool by a claim (read off the player's first move of the season in the ledger, not off `acquired_method`), and files one finding per copy that does not show `FA` at the minimum salary of `dim_contract`; from the first draft of the year (`FIRST_DRAFT_2027`) a copy with no move in the ledger is counted, not filed, and a ledger captured before that day is not compared. A label with no rule, a kept player with no price, or a ledger that does not reach the deadline makes a row whose `action` says so and a count in the log; none stops the step. It reads published tables only (never schema `app`), needs `02e` alone, runs every day in its own `rollover_label` Chain, so a failure holds only this table, and builds only while `fact_fantasy_teams` holds 2026-2027 and the roster has a read time (a roster whose `roster_captured_at` is empty in every row is only a replay of the ledger, so the step writes nothing and succeeds). Rewrites the whole table; no network |
| 03b | `03b_walterfootball_rankings.ipynb` | WalterFootball positional ranks (scraped) |
| 03d | `03d_draftsharks_rankings.ipynb` | DraftSharks top-90 (scraped) |
| 03x | `03x_manual_rankings.ipynb` | RotoBaller, mystery_iono, FantasyCalc (Excel) |
| 03y | `03y_dim_player_alias.ipynb` | `dim_player_alias` (backfill from archived reviews). Not run any more: it would remove the decisions made on the review page; #392 archives it |
| 03z | `03z_apply_fuzzy_review.ipynb` | Applies the review page's decisions on `ops.review_fuzzy_matches` (scheduled as `scripts/apply_fuzzy_review.py`) |
| 04a | `04a_fantrax_weekly_scrape.py` | `fact_fantrax_adp` — **not run since 2026-11-28** (#760). The sign-in and browser capture were removed 2026-12-26 (#857). What stays: the parser of saved Players-grid JSON (`player_stats_to_frame`, `check_universe`, `load_fact`), the config (`CFG`) and the week label (`derive_week_label`) that `run_pipeline.py`, `04s`, `04v` read |
| 04c | `04c_dim_dynasty_metric.ipynb` | `dim_dynasty_metric` — curated index for `metric_key` (label/group/order/direction); matrix column axis. A Close Day step of the `dynasty_profile` Chain, before `04h` (its `dsros_` keys have a foreign key to this table) |
| 04d | `04d_draftpick_value_curve.ipynb` | `dim_pick_value_curve` — DraftSharks dynasty TE-premium-SF (flat per-round) pick-value buckets by `(snapshot_date, source_name, draft_year, round, tier)`. Not part of the player-identity EAV — mouserat_trade-bud pick valuation, resolved to real `fact_draft_pick` rows in that project's backend |
| 04h | `04h_draftsharks_boards.ipynb` | Every DraftSharks board in one pull (#413), a Close Day step of the `dynasty_profile` Chain after `04c`: dynasty SF and TEPP (`ds_` keys: ranks, `ds_value`, `ds_adp`, 1/3/5/10-yr projections, `analysis`), redraft TEPP (`dsr_` ranks) and rest-of-season TEPP (`dsros_` ranks) → `fact_dynasty_ranking_metrics` + `dim_dynasty_crosswalk`. Public GET of each board's `load-rows`, 250 rows a page, 5 s apart, no login. One write under `source_name = DynastySharks`, so no board wipes another; a board that fails, falls under its row floor or is still full at the page cap fails the step and nothing is written. IDP rows stay; a raw position `dim_position` marks not fantasy-relevant (K) drops, and one it lacks (team DEF, ROS TQB and TK) drops with a warning and a count. `ds_adp` only from a number above zero. Ranks are the vendor's own cells, never filled from row order. The crosswalk keeps the rows of players no longer listed. The one DynastySharks step: it replaced the hand-saved sheets and the by-hand pull (#484) |
| 04m | `04m_fantrax_matchup_scores.py` | Fantrax's published API (key required since 2026-12-16, #849), `getMatchupScores?period=N` — **scheduled script** (after 04p, in-season only), **with `--live`** (#520): builds `fact_matchup`'s mirrored rows for every regular-season period that has ended, `closed` ones included, compares them with the rows on hand and prints the differences as `[shadow]` count lines, which the pipeline carries into its notice. With `--live` it writes `fact_matchup`, only the periods not `closed`, and only when no period it compared differs; an error or a differing period fails the step with one `[fail]` line on stderr naming the error's kind or the period numbers only. Without `--live` (shadow) it writes nothing, and an error, a table read included, never fails the step. `--raw FILE ...` compares saved replies with no call and no write. Each reply is saved stamped `captured_at` and `season_id` |
| 04p | `04p_fantrax_league_info.py` | Fantrax's published API (key required since 2026-12-16, #849), `getLeagueInfo` — **scheduled script** (after 01f): `dim_scoring_period` (all 17 Scoring Periods with exact bounds, `is_playoff`, and the Update-Set state `open` / `closing` / `closed`) + `dim_division` (the season's Division name per Conference; replaces the Sheet-sourced `01g`, now in `archive/`). Fails, and holds the Chain, unless each Fantrax division maps to exactly one Conference. Closes a period once the following period has ended and its Close checks pass on the stored tables (`etl_checks.close_errors`: Roster State covers 28 teams; Matchups hold every team once and mirror; each Matchup score is the team's Starter sum). A period that fails stays `closing` and is logged; a `closed` period is frozen (no re-open until #93) |
| 04q | `04q_period_points.py` | No table: a **shadow** (#522, scheduled script after `04r`, `04m`, `01h` and `02i`, Chain `baseline`, no need). Works out each rostered player's points per Scoring Period from nflverse week counts and the league's own rules (`etl_scoring.py`, the functions `02i` scores with), adds up each team's Starters and compares the sum with `fact_matchup`'s `fpts_for`, once at each player's own position and once at the lineup slot his row of the roster reply `04r` saved gives him (a shared slot is paid as Fantrax pays it: `ID` as LB, `RWT` and `SFX` as WR, `etl_scoring.SHARED_SLOTS`; a two-sided player keeps the points of both his positions; the Starters per code print on lines of their own); also each row of `fact_period_scoring` against our own-position points by `02i`'s bar. Prints `[shadow]` count lines only (no key, id or name; the pipeline keeps them for the notice); an error prints its type and the step exits 0. Makes no call to Fantrax |
| 04r | `04r_fantrax_roster_state.py` | Fantrax's published API (key required since 2026-12-16, #849), `getTeamRosters?period=N` — **scheduled script** (after 04p): `fact_roster_state`, the Roster State of each regular-season Scoring Period (Roster Slot `Starter` / `Bench` / `IR` / `Minors`, salary, contract), replace-by-`(season_id, period)`. Reads every period that has started and is not `closed`, never one past the period Fantrax calls current (Fantrax answers a future period with the current roster). Fails, and holds the Chain, on a reply for the wrong period, a team set other than `dim_fantasy_teams`', an unknown status or a contract not in `dim_contract`. `02d` and `04e` read it. Every reply it saves is stamped `captured_at` and `season_id`; the current (no-period) roster is read and kept on every run, all year, even when the league's season is not yet in `dim_scoring_period` (then no Roster State is written). `02e` builds `fact_fantasy_teams` from the newest saved reply (#97) |
| — | `scripts/roster_shadow.py` | `ops.fact_roster_capture`, a **private** table (no Chain, never published; #551 brief 3): the day's rosters, kept and never overwritten. A hook of `run_pipeline.py` outside every Chain, beside the access loads: it runs after the Chains' steps when no subset is named or `--steps roster_shadow` names it, never under `--dry-run` or `--no-commit`, with a 300 s limit, and gets the instant the run began (`--since`). It reads the roster reply `04r` saved and the league reply `04p` saved (each must be stamped `captured_at` at or after that instant, else nothing is written and one line names the reply; the step passes) and writes one capture through the seam, upsert on `(captured_at, conference, scorer_id)`: every rostered copy, and every copy the capture before it held on a team, or with no team and a status other than `FA`, that is on no roster now (empty `team_key`, the league reply's `pool_status`, or empty where that reply does not list him). `season_id` is the `dim_season` season of the capture day, never the season a reply names; ADR-0024's season hold does not stop a capture. A division of `playerInfo` is matched to a Conference through `teamInfo` and `dim_fantasy_teams`, names trimmed. A reply that lacks a team, holds a player twice in a Conference, or has another shape writes nothing and fails the step (a count, no value), which turns the run red and holds no Chain. Prints `[shadow]` count lines only. Makes no call to Fantrax; `etl_roster_diff.py` reads the table's columns by its `CAPTURE_COLS` names |
| 04s | `04s_fantrax_inseason_capture.py` | **not run since 2026-11-28** (#760). The capture and its sign-in were removed 2026-12-26 (#857); it only loads from the saved files, with no browser and no login (`--from-raw` is kept as a no-op flag). The saved files: `data/raw/fantrax_inseason_{season}_schedule.json` (every week's matchups and scores) + `_p{NN}.json` per Scoring Period (`getLiveScoringStats` with the bench view, so Starters and non-starters; the plain `getStandings`, never loaded: it carries Fantrax's Salary Remaining for #97). Each file is stamped `captured_at`. It loads every period whose games are final: `fact_period_scoring` (each rostered player's points, split by Unit, with `is_starter`) and `fact_matchup` (two mirrored rows per matchup), both replace-by-(season_id, period). Default periods: every regular-season period that has started and is not closed; a period outside that list is never loaded. No standings table is built: Standings are derived from `fact_matchup` (win percentage, then points for) |
| 04t | `04t_fantrax_transaction_history.py` | **retired** (#857): it signed in to Fantrax (not run since 2026-11-28, #760), and its capture is removed; the file is an exit notice until `run_pipeline.py` drops the retired steps that name it. The raw trade-history files it wrote, `data/raw/fantrax_txn_history_{season}.json` (`getTransactionDetailsHistory`), are still parsed by `02d` into `fact_roster_transactions` `trade`/`trade_away` events (player assets) + `fact_trade_log` (all traded assets, incl. picks; trade-activity signal for mouserat_trade-bud) |
| 04u | `04u_fantrax_public_api.py` | Fantrax's published API (key required since 2026-12-16, #849), `fxea/general` REST API: `getDraftPicks` → `fact_draft_pick_future` (the owner of every future pick, incl. pick-for-pick trades) — **scheduled script**, step `04u_future_picks` (#394), every run in all phases, no need, in the `future_picks` Chain alone, so a failure holds only this table. One call, no sign-in. Refuses a reply that is not whole before it writes: no pick (`empty_reply`), a team the table lacks, a pick twice, a season short of picks, a pick year with no season in the **published** `dim_season` (`season_missing`: Fantrax can open a pick year in February, `01f` adds its season on 1 March, and the pick year waits until the run after the one in which `fantrax_core` published that season; the published rows stay meanwhile). A draft season that has left the reply keeps its rows. `division_id` comes from the reply, else the stored table, else the two ids of this league. The stop for another league id (`division_id_unknown`) comes only when neither the reply nor the stored table holds the id; after a renewal the stored ids are used until the reply names others. Prints four counts, or one `[error] kind=… count=…` line (no key, team or id; a failed call's kind is `no_key`, `refused`, `no_answer` or `unreadable`) |
| 04v | `04v_minor_contracts.py` | Minors eligibility — **not run since 2026-11-28** (#760); the pull and its sign-in were removed 2026-12-26 (#857), leaving the parser and loader of the saved filter pulls (`eligibility_to_frame`, `load_eligibility`): Fantrax's own minors-eligibility verdict (GP ≤ 20) → `fact_minor_eligibility`. `02d` reads it for the `Minor` default when no Roster State row covers a move, for the days it covers; nflverse's count (`02j`) is the verdict after its newest capture (ADR-0019). Roster Slots, salaries and contracts come from `04r`, not from here |
| 04w | `04w_fantrax_draft_results.py` | **retired** (#857): it signed in to Fantrax (not run since 2026-11-28, #760), and its capture is removed; the file is an exit notice until `run_pipeline.py` drops the `LOGIN_SCRIPTS` list that names it. The raw `getDraftResults` JSON per division it wrote (live startup-draft capture) is still parsed by `02d` |
| 04z | `04z_fantrax_crosswalk.ipynb` | `dim_fantrax_crosswalk`; back-fills fact FKs. Name and NFL team come from Fantrax's published `getPlayerIds` call, not 04a's grid; league eligibility (`position_raw`) and `is_rookie` still come from 04a until it is retired (#519, #523) |

The `.py` rows (`02d`, `02e`, `02f`, `02h`, `02k`, `02l`, `02m`, `04a`, `04m`, `04p`, `04q`, `04r`, `04s`, `04v`, `04w`) are the headless Fantrax
replay and public-API cluster — launched via `run.ps1` (see above), not notebooks. None of them signs in to Fantrax
(#857), and `tests/test_no_fantrax_login.py` holds that.

## Scheduled pipeline (orchestrator)

Since 2026-11-28 the orchestrator skips every step that signs in to Fantrax and
every step that needs one (#760). They are still listed in the order below; their
tables keep their last published rows.

The weekly refresh runs through `scripts/run_pipeline.py`, a **phase-aware
orchestrator** (INSEASON / PRESEASON / OFFSEASON, derived from 04a's week
label + the season calendar). It runs, in dependency order:
`01f → 04p → 04r → (04m, in-season) → 01e → 02a → (02g, in-season) → 02j → 01h → 02i → 04q (a shadow, #522) → 02e → 02h → 02k → 02l → 02m`; the Fantrax logged-in steps `04s`, `04a`, `04t`, `04z`, `04a --backfill-gp`, `04v`, `02d` and `02f` are retired (#760) and the orchestrator names them without running them,
then the Close Day steps `03b → 03d → 04c → 04h`,
surfaces review-queue row counts, commits refreshed
`data/*.parquet` (allowlisted data-only commit — see CONTRIBUTING.md), and
notifies via Discord webhook (`DISCORD_WEBHOOK_URL` in `.env`, optional). It
posts no contract lists: step `02k` builds `fact_contract_move`, and GM Desk's
Contracts page shows it (#965).

- Entry point: `.\run_weekly.ps1` (console log →
  `data\outputs\pipeline_runs\`); register the Windows scheduled task
  reproducibly with `.\scripts\register_scheduled_task.ps1` (default
  Thursday 06:00; `-Unregister` to remove).
- Testing: `.\run.ps1 scripts\run_pipeline.py --dry-run [--phase X]
  [--steps a,b] [--no-commit] [--no-push]`.
- `--profile dynasty` appends `04y` (`04c` and `04h` now run on each Close
  Day without it).
- **Review queues** (#789): a row of `ops.review_fuzzy_matches`,
  `ops.review_fantrax_crosswalk` or `ops.review_dynasty_crosswalk` is decided on the
  review page, which writes `app.review_decision`; no file carries a decision. Each
  daily run applies the live decisions on the open rows, in one transaction that locks
  the rows first: `03z_apply_fuzzy_review` (`scripts/apply_fuzzy_review.py`, the
  `03z` notebook is the same call by hand; it runs before `03b`) writes
  `dim_rookie_prospect` and `dim_player_alias`, and `04z_apply_review`
  (`scripts/apply_fantrax_crosswalk_review.py`) writes
  `dim_fantrax_crosswalk_override`, which `04z` reads first. `04h_apply_review`
  (`scripts/apply_dynasty_crosswalk_review.py`, before `04c` and `04h`) keeps a
  decision on the player's own row of `dim_dynasty_crosswalk` (`match_method`
  `manual`, or `new` for a player in no registry); `04h` reads those rows
  first (`etl.stored_manual_overrides`), a name in their own `MANUAL_OVERRIDES` winning
  over a stored row, so the next rebuild keeps the decision. A dynasty row has no guess
  id, so `same_player` is refused there: the page's decision names a candidate. A
  decision the checks refuse leaves its row open. The run log is public, so it holds
  each kind of reason with how many decisions it stopped and no value of a row (no
  key, name, source id or gsis_id); which row it is, a person sees on the review page.
  The run's summary keeps the count line, and the weekly digest shows, per queue, the
  decisions that stand refused at that run (a refused row is counted again each day,
  so it is no sum) and says that the reasons are in the run log; an unreadable count
  reads "not read", never 0. One clean name is one rookie: a `new_player` whose clean
  name a prospect already has is refused, and so are two decisions of one run that give
  one clean name two different players (of two `new_player` rows, the one that names a
  school makes the prospect). A stored `new` stops the fuzzy guess and gives way to an
  exact name match the registry gained since; a stored `manual` id stays until a
  notebook's `MANUAL_OVERRIDES` replaces it. A withdrawn decision, and one on a row a
  changed guess closed, is never applied. A decision stamped `applied:` whose write is
  no longer in its target table (a held Chain reloaded the table from the snapshot, a
  step failed past its commit, a run never published) is applied again by the same
  step at its next start, whichever run stamped it: the newest applied decision of a
  target key only, never one whose key has an open row (a person is asked again on the
  page), with the checks run again (a refusal opens the row), and the count line says
  how many it applied again. A rookie decision is lost when `dim_player_alias` lacks
  its name and position or points back where an older decision of it pointed; a
  prospect missing while his alias stands was removed by `01a`, and stays removed. A
  dynasty decision is lost when the player's row is `review` or `unmatched` again or
  gone; a Fantrax one when `dim_fantrax_crosswalk_override` has no row for the
  `scorer_id`. The apply steps print "nothing applied" without a database.
  The same transaction of `04h_apply_review` sets the chosen id on the
  `fact_dynasty_ranking_metrics` rows already loaded (#1040), so a dynasty decision shows in
  the rankings at the next daily run: the rows of the review row's `source` and
  `source_player_id` in that source's newest `snapshot_date` whose `gsis_id` is empty, and
  only that column. A row that holds an id, an older snapshot, a `new_player`, a refused,
  a withdrawn and a `not_sure` decision are left alone, and the dynasty count line ends
  with how many ranking rows it corrected. The ranking rows share the Chain of the
  crosswalk row, so a held Chain that is reloaded loses both and the decision applied
  again corrects both; the rule of what is lost is the crosswalk's alone. No run files `review_fantrax_crosswalk` today (04z needs the retired
  Fantrax pulls); its stored open rows stay decidable.
- **Never scheduled**: the live-draft chain (`04w` is retired, #857; `02d → 02f → 02e → 05a` read its saved files) and the
  manual-Excel rookie steps (`03x`, `03y`).
  The Record a crosswalk override workflow stays for a Fantrax `scorer_id` that is
  not in the queue: Actions → Record a crosswalk override → Run workflow (on `main`), then
  enter the Fantrax `scorer_id` and a registry `gsis_id` (or `new`); tick
  `replace` to change a decision that already exists. It writes one row to
  `dim_fantrax_crosswalk_override`; the row is stored, and `04z` uses it once `04z`
  runs again (#523): it is off the schedule since #760. The same holds for a Fantrax
  decision made on the review page
  (`scripts/record_crosswalk_override.py`; its check is `etl.crosswalk_override_problems`,
  the one the apply step uses). No step writes to Fantrax — the one
  write-side path (`04v --apply`) was removed along with its contract
  worklist (ADR-0011).

### Dynasty rankings (04) — single EAV fact

Dynasty sources expose **incompatible metric vocabularies** (e.g. DynastySharks
1/3/5/10-yr projections beside plain ranks). The 2026-06-12
refactor (ADR-0002) collapsed the former two-layer backbone+companion model into **one
long EAV fact** — even rank is just another metric:
- `fact_dynasty_ranking_metrics` — **long EAV** (`metric_key → metric_num/metric_text`),
  grain `snapshot_date × source_name × source_player_id × format`. Overall/positional rank
  fold in as source-prefixed metric_keys (`ds_overall_rank`, `dsr_positional_rank`, …);
  new sources/metrics add rows, never columns. (The separate `fact_dynasty_rankings`
  ranking backbone is **retired**.)
- `dim_dynasty_crosswalk` — `(source, source_player_id) → gsis_id + player_key` (unified across sources).
- `dim_dynasty_metric` — curated index for `metric_key` (`metric_label`/`metric_group`/`metric_order`/`direction`); use as the matrix **column axis**, sort `metric_label` by `metric_order`. The 6 per-source rank rows are generated from `SOURCE_PREFIX`.

Formats are a dimension (`SF`, `TEPP`, `IDP`, …). Sources: DynastySharks =
`04h` (every board, on each Close Day; it replaced the scrape and the manual
Excel, #484). Identity is resolved by the
**shared** `etl_helpers.resolve_dynasty_crosswalk` (one matcher for all sources;
each source notebook upserts its own rows + passes nickname overrides).

## Credentials (not in git)

- `.env` — the local secrets named in `.env.example`. Gitignored. It needs no Fantrax
  login: no script of this project signs in to Fantrax since 2026-11-28 (#760).
