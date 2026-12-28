# Regression-testing standard: pytest, pre-commit, CI and post-run checks

- Status: accepted — **BUILT 2026-07-11**; **amended 2026-10-03 (#88)**: post-run checks, publish gate and CI, designed through HITL grilling; foundation built (#115), in-season checks pending #116 ([amendment](#amendment-2026-10-03-publish-gate-post-run-checks-ci-88))
- Date: 2026-07-11
- Scope: `pyproject.toml`, `tests/`, `discord_bot/tests/test_offline_smoke.py`,
  `.pre-commit-config.yaml`, `requirements.txt`, `discord_bot/requirements.txt`

## Context

Regression testing has been flagged repeatedly as "painfully lacking" for
this repo — no `pytest`, no `pyproject.toml`, no `.pre-commit-config.yaml`,
no CI, at all, despite two real regression-testing artifacts already
existing in hand-rolled form: `discord_bot/tests/offline_smoke.py` (a script
run directly via `.botvenv`, not discovered by any standard runner) and
`scripts/check_sources.py`'s own `validate` mode (already deferred to
"wire into pre-commit" in this repo's own `PLAN.md` per ADR-0007).

Design was grilled and agreed in a prior session (general regression-testing
standard synthesized into `project-memory-template`'s
`docs/regression-testing-standard.md` in parallel), including a new
constraint: no JS/TS dashboard exists yet, but the standard shouldn't have to
be torn up when one shows up.

## Decision

1. **`pyproject.toml`** adds `[tool.pytest.ini_options]` scoping `.venv`'s
   pytest run to `tests/` only — `discord_bot/tests/` runs under its own
   `.botvenv`, per the repo's existing deliberate two-venv split. Two
   separate invocation commands, not a merged runner:
   ```
   .venv\Scripts\python.exe -m pytest tests\
   discord_bot\.botvenv\Scripts\python.exe -m pytest discord_bot\tests\
   ```
2. **`tests/test_etl_helpers.py`** — first real unit tests, covering the
   pure, I/O-free functions already isolated in `etl_helpers.py` per its own
   "modular extraction rule": `clean_player_name`, `clean_name_for_match`,
   `generate_player_key`, `parse_height_to_inches`, `fold_ranks_long`. The
   I/O-heavy functions (`resolve_dynasty_crosswalk`, `add_players_from_source`,
   `ingest_ranking_source`, `_make_session`) are integration-test candidates,
   deliberately out of scope for this pass.
3. **`discord_bot/tests/offline_smoke.py` → `test_offline_smoke.py`** —
   renamed to pytest's default discovery pattern, `main()`/`_check`/
   `_expect_error` wrapped into `test_rankings`/`test_adp`/`test_player`/
   `test_cap`/`test_roster` functions. Same assertions, same monkeypatched
   local-parquet fetch, same embed-limit checks — logic unchanged.
4. **`.pre-commit-config.yaml`** wires exactly one local hook: `check_sources.py
   validate` (the already-built ADR-0007 script), scoped to changes touching
   `docs/sources.yml`, `docs/SOURCES.md`, or `notebooks/`. It deliberately does
   **not** run the full pytest suite — pre-commit stays local/fast/advisory;
   see Alternatives rejected.
5. **`pytest>=8.0`** added to both `requirements.txt` and
   `discord_bot/requirements.txt` (mirrors the existing curated,
   loosely-pinned convention — not a `pip freeze`).

## Alternatives rejected

- **Running the full pytest suite in pre-commit** — too slow for a
  commit-time gate, and the wrong enforcement point for "tests must pass
  before merge" — that's CI's job (see Consequences/deferred below), not a
  local hook that only catches commits made through the tool that installed
  it.
- **A single merged test runner across both venvs** — would require
  collapsing the deliberate `.venv`/`.botvenv` split (see CLAUDE.md), for no
  real gain; two documented commands is simpler and matches
  `project-memory-template`'s own YAGNI stance (a wrapper script is future
  work if/when a third venv or suite appears).
- **`tox`/`nox` as the orchestrator instead of `pre-commit`** — Python-only;
  `pre-commit` was chosen specifically because a future non-Python surface
  (e.g. a `web/`-style dashboard folder with its own `package.json` +
  vitest/playwright) adds one more entry to `.pre-commit-config.yaml`
  without requiring the Python layout or venv split to change. See
  `project-memory-template/docs/regression-testing-standard.md`.

## Consequences

- `pytest tests/` and `pytest discord_bot/tests/` are now real, discoverable,
  standard-runner checks — no more manually remembering to invoke a
  standalone script.
- A deliberately broken pure function (e.g. `clean_player_name`) now fails a
  test instead of silently rotting until it surfaces downstream.
- `pre-commit run --all-files` catches `sources.yml`/notebook drift at
  commit time — the ADR-0007 deferred item is done.
- **Deferred, not built this pass** (logged here and in `PLAN.md`):
  - **CI (GitHub Actions)** — the architecturally correct place to gate
    merges on the full suite passing; a local hook only catches this
    machine's commits. Zero `.github/workflows/` exist today; this is
    from-scratch future work, not a small addendum. *Decided in the
    2026-10-03 amendment below (decision 14).*
  - **Power BI visual regression** — heavier lift (screenshot-diffing
    infrastructure); a seed idea in the general standard doc, not built.
  - **Python lint/format in pre-commit** — a separate decision (rule
    selection, auto-fix policy, how much existing code would flag);
    deserves its own grill session, not a rider on this one.

## Amendment 2026-10-03: publish gate, post-run checks, CI (#88)

Designed through HITL grilling on 2026-10-03
([#88](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/88)).
Foundation (decisions 3–6, 8, 13–16) built in
[#115](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/115);
the in-season checks wait for #116. The July decisions above stand.

- Amends:
  - [ADR-0014](0014-supabase-system-of-record-static-serving.md) decision 3: the publish unit is a Chain, not the whole run (decision 3).
  - [ADR-0018](0018-supabase-schema-and-rls.md) decision 11: `ops.review_check` gains `last_seen_at`, a `pending` state and one open row per finding (decisions 8 and 9).
- Settles the open item in [ADR-0019](0019-minor-is-a-pre-1st-contract-stage.md) decision 4: how a lagging graduation is told apart from a real mismatch (decision 9).
- Scope:
  - `scripts/run_pipeline.py`, a new `notebooks/etl_checks.py`, `docs/data_model.yml`
  - `.github/workflows/tests.yml`, `scripts/make_fixtures.py`, `tests/fixtures/fantrax/`
  - `ops.review_check` (ADR-0018)

### Context

- `run_pipeline.py` commits refreshed parquet even when a step has failed. Only `--dry-run` and `--no-commit` skip the commit. ADR-0014 decision 3 says to publish only a good run, and left the checks to #88.
- Since ADR-0014/0015 the snapshot publishes on every run (the daily run, each debounced Change Poll trigger, the weekly run), not once a week.
- One run mixes independent pipelines: the Fantrax core (`04a → 04z → 04v → 02d → 02e`, later `04t`/`04s`), the rookie scrapes `03a`–`03d` (external sites, every phase), the dynasty profile and nflverse (#86).
- ADR-0018 sends its dirty-edge FK checks here. ADR-0019 sends its Minor drift check here. ADR-0016 makes ledger replay a reconciliation check.
- No tests run in CI. The only workflows are `pii-scan` and `pages`.
- PR checks catch only email-shaped PII, so anything committed as a test fixture must be scrubbed by construction (ADR-0018 decision 10).

### Decision

1. **Every publish is gated.** One check suite runs before every publish, whatever triggered the run. An Update-Set's closing → closed step also runs Close checks. If they fail, it stays `closing` and an alert is sent.
2. **Two tiers.**
   - A **Gate check** fails when our pipeline produced something broken or incomplete. The publish is blocked, the last good snapshot keeps serving, and Discord alerts.
   - A **Review check** fails when the data faithfully mirrors Fantrax but disagrees with an expectation. It files to `ops.review_check`, and the publish goes ahead.
3. **The publish unit is a Chain.**
   - Each Chain (Fantrax core, rookie, dynasty profile, nflverse) publishes its own tables once its steps and Gate checks pass. Each Chain writes in one DB transaction.
   - A failed Chain keeps its last good tables, and the other Chains still publish.
   - Before cutover, a failed Chain's parquet is restored from git `HEAD`, so its files never reach the commit.

   *Amended at build (#115): the nflverse Chain starts now with `01e`; #86 adds to it. Each registry table carries one `chain:` (`docs/data_model.yml`), and each pipeline step carries the same tag. Tables with no Chain are manual-only: the pipeline never stages them, and they reach `main` by PR. A Chain with no step in the run is not judged.*

   *Amended at build (#614): a fifth Chain, `team_manifest`, holds `01c` and `dim_fantasy_teams` alone. The table is read from a private Google Sheet as a service account, so a missing or unreadable key file fails that step and holds only this Chain.*

   *Amended at build (#962): a sixth Chain, `contract_choices`, holds `02l` and `fact_contract_choices` and `dim_choice_window` alone. The step reads `app.contract_choices` and `ops.choice_deadline` as `etl_writer`, whose row-level security shows a choice only once its deadline has passed. The step fails, and holds only this Chain, so the rosters still publish, on any error of the read or the write, and in three cases of its own: a choice it published is gone from the source; the source shows no deadline for a window whose choices are published; the source shows no deadline at all. It copies a deadline as it stands: the database refuses to move or delete one that has passed.*

   *Amended at build (#559, PR #1062): a seventh Chain, `rollover_label`, holds `02m` and `fact_rollover_label` alone. In `fantrax_core` a failure of the step would hold the rosters and the cap table; in `contract_choices`, the owners' choices. The step runs after `02e` and fails when a table it cannot build without is missing or empty.*

   *Amended at build (#639, the owner's decision of 2026-11-25): the `gsis_id` re-key belongs to the `nflverse` Chain, and it is all or nothing. The `dim_gsis_link` row `nflverse` publishes and the id change in every published table that holds a `gsis_id` publish together, or none of it does. Where a table's own Chain did not run or was held, that table is put back to its published rows and only its id columns move to the newest id, so it publishes outside its Chain with nothing but the id change. When `nflverse` is not a passing Chain, no table is re-keyed from the run's link rows. A table whose key would break, a remapped table that fails its Gate, or any step of the re-key that raises puts every remapped table back to its published rows and holds `nflverse`; the other Chains publish as before. A restore that fails ends the run as failed. A rider's rows are its published rows, whose review findings were filed when they published, so an id-only change files no review finding; its Gate-tier failure counts and holds the re-key.*

   *Amended 2026-11-24 (#616, on Ben's answer, issues/616#issuecomment-7132412282): a manual-only table has a second route to `main`. On the owner's own command, `run_pipeline.py --publish-manual` followed by the table names, run on the owner's PC through `run.ps1` from the main checkout with the store settings in `.env`, exports the named tables from the store and lands them by the pipeline's data PR. It takes only a table declared in `docs/data_model.yml` with no `chain:`, published (not private), whose snapshot is already tracked at HEAD; it refuses a Chain table, an undeclared or private table and a new file before it reads the store. It runs the named tables' Gate checks (grain, schema, shrink) against the store and publishes nothing on a failure. It keeps every gate of a Chain publish: the `data/*.parquet` allowlist, change detection (no PR when nothing changed), the three required checks, and no push to `main`. The owner's command is the go; an agent never starts it on its own, and the Never lines that keep an agent off the live store hold.*

   *Noted 2026-12-27 (#731, 2026-11-27): the required checks are six now, no longer three. The list is kept in [CONTRIBUTING.md](../../CONTRIBUTING.md#required-checks).*
4. **Gate checks:**
   - a step exits non-zero;
   - grain uniqueness on each table's registry grain (the primary key enforces it after cutover);
   - row-count collapse (decision 6);
   - coverage: Roster State has 28 teams, 14 per Conference; Period Scoring has every Scoring Period from 1 to the last closed one; required keys (`scorer_id`, `team_key`, `period`) are non-null;
   - schema: columns and dtypes match `docs/data_model.yml`. This catches a renamed Fantrax field that leaves a parser silently writing an all-null column.

   *Amended at build (#115): grain uniqueness is checked over rows whose grain columns are all non-null, so a new duplicate still blocks. Rows with a null grain column file one `grain_null_key` Review finding per table, with the count in its detail. At build time these were `fact_fantasy_teams` (29), `fact_dynasty_ranking_metrics` (1,812 Composite rows) and `fact_trade_log` (125, until #109 gives it a key). Required keys are listed per table as `required_keys`, only where a key is never legitimately null.*

   *Amended 2026-10-14 (#97): `fact_fantasy_teams` is re-keyed on `(team_key, scorer_id)`, both always set, so it no longer files `grain_null_key`; a rostered copy with no `gsis_id` keeps its row.*

   *Built in #118: the Period Scoring coverage Gate (`etl_checks.scoring_coverage_errors`). Besides every Scoring Period from 1 to the last closed one, it requires 28 teams, 14 per Conference, in every period the table holds.*
5. **No FPts-YTD-non-decreasing check.** A drop during a closing period is a normal stat correction. A change to a closed period is Drift, which is already checked.
6. **Collapse** means a table shrinks by more than 20%, or to zero rows, against the last published snapshot.
   - A table can set its own limit in `docs/data_model.yml`.
   - A manual (`workflow_dispatch`) run can pass `--accept-shrink <table>` for a known rollover (since 2026-12-27, #1090, the `accept_shrink` input of `etl-daily.yml` passes it).
   - Growth never blocks.
   - *Amended 2026-11-14 (#545, planner ruling on Ben's answer): a table whose registry entry sets `shrinks_by_design: true` is exempt from the shrink Gate. The flag is for a table that holds only work still to do and is rewritten whole each run, so a falling count, or zero rows, is the success state. Today that is `fact_contract_move` alone; a test pins the flag to that one table, so a second table taking it is a deliberate change with its own ruling. The step that builds it fails and writes nothing when its Roster State input is empty or missing, and the tables it reads keep their own shrink Gates in the same Chain.*
   - *Amended 2026-12-27 (#559, PR #1062; the planner's ruling, [PR #1016](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/pull/1016#issuecomment-8098134893)): the flag holds two tables now. `dim_choice_window` holds four rows or fewer, so taking back one open deadline would trip the Gate, and the page would go on showing a deadline that no longer exists. The condition for the flag: the step that builds the table fails when it reads no deadline at all, or none for a window whose choices are published. The test pins the flag to these two tables.*
7. **Close checks:**
   - the period's Roster State covers all 28 teams;
   - every Starter in the period roster has an `ACTIVE` live-scoring entry;
   - per team, the Starter FPts sum equals Fantrax's `totalFpts` for the period, to 0.01.

   Matchup completeness waits for #81's fact model. *Defined in [ADR-0016's 2026-10-03 amendment](0016-roster-state-from-snapshot-ledger-is-provenance.md#amendment-2026-10-03-in-season-fact-model-81) (decision 10): all 14 matchups present, pairs mirror, and schedule FPts = `totalFpts` = the Starter sum.* Bench completeness is not checked: 15 non-starters were missing from `BENCH` in final period 1, unexplained ([#79](../research/inseason-schema-extraction.md)).

   *Built in #118 (`etl_checks.close_errors`, run by `04p` before it closes a period): the Roster State check, and the matchup check of ADR-0016's decision 10 (every team once, pairs mirror, each team's Matchup score equals its Starter sum). The `totalFpts` leg is enforced when `04s` loads the period. "Every Starter has an `ACTIVE` entry" is not built: it held in periods 1 and 2, but no team had had a bye yet, so it stays with #116, along with the alert. Until then a period that fails stays `closing` and the run log names the reasons.*
8. **Filing.**
   - `ops.review_check` holds one open row per `(check_name, table_name, row_key)`.
   - A repeat finding only updates `last_seen_at` and the run id.
   - When a run no longer sees it, the row auto-resolves (`resolution = 'cleared'`). A recurrence opens a new row.
   - This needs `last_seen_at` and a partial unique index on open rows.

   *Amended at build (#115): a repeat also refreshes `detail`, so a count in it stays current. Only a check that ran in this run can clear its rows, so a run of one Chain never clears another Chain's findings. A pipeline run files findings only for the tables it publishes.*
9. **Grace.** Each Review check has a `grace_periods` setting.
   - A finding inside its grace is filed as `pending` and is not surfaced. If it clears first, it resolves silently.
   - The Minor drift check uses one period, in both directions: an ineligible player still on `Minor`, and an eligible player on `1st` or `FA`. A player who passes 19 games in period N is due on `1st` only from N+1, and a claimed player can sit on `FA` until the commissioner flips them. *Amended 2026-11-14 (#544, [ADR-0019's amendment](0019-minor-is-a-pre-1st-contract-stage.md#amendment-2026-11-14-the-minor-ruling-544)): the limit is 20 games, so a player passes it at game 21. Under rule 2, an eligible player on `FA` who was never acquired through a draft, and was not a dropped Minor claimed while eligible, is not drift. An eligible player on `1st` or `FA` is drift only when the player was a draft pick, or a dropped Minor claimed while eligible.*
   - Replay reconciliation (`replay_reconcile`, ADR-0016) uses zero.
10. **Dirty edges file one row per distinct orphan key**, limited to what someone can act on.
    - `scorer_id`: only players in Roster State.
    - `position_raw`: one row per unmapped value, fixed by a `dim_position` row.
    - `player_key`: one row per distinct key.
    - Orphans outside that scope appear only as a count in the run summary.
11. **Drift sweep.** The daily run re-fetches every closed period (public `getTeamRosters(period)` and authed `getLiveScoringStats(period)`) and compares it with the closed Update-Set. Change Poll runs never sweep.
12. **Discord posts on events plus a daily digest.**
    - Posted immediately: a Gate failure, a Close-check failure, Drift, an Update-Set closing, and a poll-triggered publish.
    - New Review findings past their grace go into one counts-by-check line on the daily run's post, only when there are any.
    - *Amended 2026-11-29 by the owner ([#412](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/412); [ADR-0015](0015-etl-on-github-actions-owner-pii-confined.md), Consequences): the daily post stops. Posted the same day: a failed run or a held Chain, which a Gate failure is. Everything else in this decision, the Review counts included, goes into one weekly digest on Tuesday.* *Amended 2026-12-23 ([#876](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/876); ADR-0015): that failed run posts only when a failure starts, changes its cause or follows a run that cannot be read, and the first passing run after it posts once.*
13. **Parser tests on generated fixtures.**
    - A committed `scripts/make_fixtures.py` trims each `data/raw` payload: 2 teams, about 10 players, 1 period. It keeps only allowlisted keys, so owner and user fields are dropped by construction. The output goes to `tests/fixtures/fantrax/`, is committed, and is regenerated when Fantrax changes shape.
    - Covered parsers: `04a` `getPlayerStats`; `04s` standings, live scoring and roster info; `04t` transaction history; `04u` public rosters and picks; `02d` draft results; the `getLeagueInfo` periods.
    - *After #118: `04s` has no standings parser, because no standings table was built (ADR-0016's amendment, decision 11), and no roster-info parser, because its `getTeamRosterInfo` calls were dropped. Its fixtures cover the schedule and live scoring.*
14. **CI: `.github/workflows/tests.yml`, a required check.**
    - It runs on every PR and every push to `main`.
    - One job builds a clean venv from `requirements.txt` and runs `pytest tests/`. A second job does the same from `discord_bot/requirements.txt` for `discord_bot/tests/`.
    - ADR-0018's throwaway-Postgres migration check joins with #108.
15. **Run flags.**
    - `--dry-run` still prints the plan.
    - New `--check-only` runs the whole suite against the current store, with no steps, no publish and no Discord.
    - `--no-commit` runs steps and checks and stops before publishing.
16. **Where checks live.**
    - Table-level Gate checks (grain, schema, shrink limit, required keys) take their parameters from `docs/data_model.yml`.
    - Domain checks (coverage, Close checks, Minor drift, dirty edges, replay, Drift) are functions in `notebooks/etl_checks.py`, which `run_pipeline.py` runs after each Chain.
    - Before cutover, findings go to `data/review/review_check.csv` with the `ops.review_check` columns. The #77 seam later swaps that for the table.
17. **Two build issues under #70.**
    - (a) [#115](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/115): the foundation, buildable on today's parquet pipeline: decisions 3–6, 8 and 13–16, which also fix the commit-on-failure bug.
    - (b) [#116](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/116): the in-season checks, which need Update-Sets, per-period Roster State and `04t` in the pipeline: decisions 7 and 9–12, plus replay.

### Alternatives considered

- **Gating only the publish that closes an Update-Set.** Rejected: daily and poll publishes would go out unchecked. **No separate Close checks** was rejected too: a period could freeze while still incomplete.
- **A third Warn tier** (Discord only, no queue row). Rejected: two tiers are enough. **Blocking on every finding** was rejected as well: one oddity on Fantrax's side would freeze the snapshot.
- **The whole run as the publish unit** (ADR-0014 as written). Rejected: one broken external scraper would freeze league rosters and cap for days. **Per table** was rejected too: a fact could publish while a sibling table in the same Chain had failed.
- **An FPts-YTD check, as a Review check or a Gate check.** Rejected: Drift covers it, and a Gate would false-alarm on every stat correction.
- **Blocking only on zero rows, or one flat 50% limit.** Rejected: the first misses a parser that loses half the rows, and the second fits no table well.
- **Appending findings every run, or resolving them only by hand.** Rejected: the first means unbounded duplicates; with the second, rows stay open after Fantrax fixes the problem.
- **Filing drift immediately.** Rejected: every legitimate graduation lag would raise a finding. **Checking only when a period closes** was rejected too: it needs eligibility history that `fact_minor_eligibility` does not keep.
- **One finding per orphaned fact row.** Rejected: thousands of rows nobody acts on, such as 4,285 `scorer_id` orphans in `fact_minor_eligibility`. **Counts only** was rejected too: it gives no per-key lifecycle.
- **A drift sweep that is weekly only, or daily-recent plus weekly-full.** Rejected: Drift could sit unseen for days, and the full sweep costs at most about 34 calls.
- **Posting every finding immediately, or a summary on every run.** Rejected: both are noisy, and the second contradicts ADR-0015's rule that silence means success.
- **Hand-trimmed or synthetic fixtures.** Rejected: hand-trimmed ones are scrubbed by eye and drift from Fantrax, and synthetic ones cannot catch real shape drift.
- **Advisory or local-only tests.** Rejected: a red run would not block a merge, and the gap between `.venv` and a clean venv would stay invisible.
- **A full rehearsal mode into a scratch store.** Rejected for now: it needs the #77 seam to support a scratch target.
- **Waiting for cutover before building checks, or asserting inside each writer.** Rejected: the commit-on-failure bug is live today, and checks that span tables would have no home.
- **A new ADR, or recording this in issues only.** Not chosen: the owner amended this ADR in place.

### Consequences

- **The commit-on-failure bug is fixed by build (a) #115,** before any Actions cutover (#93).
- **ADR-0014's "a failed run publishes nothing" now reads per Chain.** A failed Chain publishes nothing; the other Chains still publish.
- **`ops.review_check` is no longer append-only.** The generator emits a partial unique index on open rows, and the writer upserts.
- **The registry grows check parameters,** a shrink limit and required keys, beside ADR-0018's `pk`/`fk`/`sql_type`.
- **A Close-check failure delays freezing.** Drift is measured only against Update-Sets that actually closed.
- **Fixture regeneration is a deliberate PR.** A changed fixture shows the Fantrax shape drift in review.
- **Wiring.** #93 is blocked by #115. #116 is blocked by #115, #81 and #93.
