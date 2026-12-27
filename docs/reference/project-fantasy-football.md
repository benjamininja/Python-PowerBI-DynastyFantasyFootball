# Fantasy Football League — Project Context

> Moved here from `.claude/memory/` on 2026-12-26 (#633). Parts of this note are
> history and were not checked again in the move. Where it and the code disagree,
> the code is right: correct the note in the PR that changes the code.

## Branch Convention

- `main` — stable/production. **Never commit directly.**
- Work on a **feature branch → `main` via PR**; **squash-merge without `--delete-branch`** (GitHub deletes the branch; from a worktree the flag can remove the worktree too). The conventions are in `CONTRIBUTING.md`. One logical change per PR (e.g. model vs ETL, refactor vs bot) — merge the PR whose schema the other reads first.
- Commit only when asked; leave unrelated working-tree changes (e.g. `pbi/Mouserat2.pbix`, untracked `skills/`, `workspace/`) out unless told otherwise.
- **Push rule (GitHub email privacy ON)**: commits must use the noreply author email `38588919+benjamininja@users.noreply.github.com` or `git push` is rejected ("push declined due to email privacy restrictions"). Repo `user.email` is set to it; if a commit slips through with `<redacted>`, `git commit --amend --reset-author` before pushing.
- **Owner PII never goes in git (repo is PUBLIC)** — manager emails, Fantrax usernames, names live only in Supabase `shared.owner` (grill #87). Gate: `scripts/check_pii.py` (pre-commit `check-pii` + CI `pii-scan`) blocks email-shaped strings in text/parquet and saved outputs in owner-sheet notebooks; `nbstripout --keep-id` on 01c. 01c skips `*email*` columns at read time. Names/usernames aren't machine-detectable — review by hand. (#95, 2026-09-27)

## Power BI layer

- Beyond the binary `pbi/Mouserat2.pbix`, there is now a **PBIP project** (TMDL model + PBIR report) at `pbi/mouserat2/` — **see [powerbi-semantic-model.md](powerbi-semantic-model.md)** for naming convention, rename-cascade, dynasty measures, and Prep-for-AI gates. Model table/column names are PascalCase; parquet/ETL stay snake_case (bridged by `sourceColumn`).

## Discord bot layer

- **`discord_bot/`** (PR #7) — a `discord.py` command bot that fetches dynasty parquet from this repo via the **authenticated GitHub contents API** and posts a per-position rankings board. v1 = `/rankings` (hybrid slash+prefix). Authored from the **`discord-bot-github-fetch`** skill (`~/.claude/skills/`) — that skill is the source of truth for architecture, config, security gates, Railway deploy, first-run setup, and triage; keep it in sync.
- **Commands** (one cog per command, as `/rankings`): `/rankings`, `/player`, `/cap`, `/roster`, `/contract-moves`. `/adp` is gone with the `adp` column (#521). `cap.py`/`roster.py` read the published cap tables through `discord_bot/capmath.py` (see "Cap architecture" below), not a cached `dim_fantasy_teams` column.
- **Status (merged to main 2026-06-14, PR #10)**: scaffolded, hardened (code-review + simplify), and run on the owner's PC until December 2026. **Offline since then**: no host runs the bot, and its next host is the owner's choice in February 2027 (#875). Hardening (config guild-id guard, null-safe rendering, `asyncio.to_thread` fetch, `len(embed)` cap, fail-fast startup, `railway.json`, `.botvenv/` ignore) **plus the `rankings.py` rewrite onto the single-EAV schema** (reads `fact_dynasty_ranking_metrics` + `dim_nfl_players`, joins on `gsis_id`, groups by `position_group`, re-ranks 1..N — ADR-0002) are now on `main`. Local test venv = `discord_bot/.botvenv/` (gitignored, untracked).
- **Privacy = standing policy (2026-06-08)**: bot replies are **private by default**, public **only on explicit per-invocation opt-in** — every command must follow this. Ephemeral is interaction-only, so: slash defers `ephemeral=not share` with both a `share:true` option and a requester-restricted "Post publicly" button (`ShareView`); prefix can't be ephemeral, so in a public channel it **DMs the requester** (📬 react; redirect + no data if DMs closed), and replies in-place when already in a DM. Closed-DM/error paths never leak data; generic user error + `log.exception` server-side. Routing lives in `_deliver_embeds`/`_deliver_text` for reuse.
- **Data caveat baked into the bot**: `/rankings` is **format-scoped** and auto-picks the preferred source per format (`_PREFERRED_SOURCE` in `rankings.py`): `SF`/`TEPP` read DynastySharks, and `IDP` answers "No IDP ranking source yet" (FantasyPros and KTC are rejected, ADR-0022).
- **First-run is gated by Discord setup, not code** (the actual blockers we hit): invite must use **Guild Install + `bot` + `applications.commands`** scopes (missing `applications.commands` → `403 50001 Missing Access` on slash sync though login succeeds); **Message Content intent** must be ON (else `PrivilegedIntentsRequired`); `DISCORD_GUILD_ID` must match the server. Full triage in the skill's `references/railway-deploy.md`.
- **Least-privilege invite permissions = integer `85056`** — exactly five: View Channels, Send Messages, Embed Links, Read Message History, Add Reactions (the 📬 react). **Never Administrator/Manage\***; `Use Slash Commands` permission not needed (scope handles it); DM path needs no guild perm but per-channel overrides still win.
- **Crash-loop guards** (Railway): bot fails fast with `SystemExit(1)` on `LoginFailure`/`PrivilegedIntentsRequired` (in `main`) and sync `Forbidden` (in `setup_hook`, not wrapped around the whole gateway); `railway.json` bounds restarts (`ON_FAILURE`, `restartPolicyMaxRetries: 5`). `railway.json` is the **single** start-command source — no `Procfile` (Railway silently overrides it). Self-trigger loop is non-issue: `process_commands` ignores bot authors.
- **Local testing**: can't run a slash command from an editor — monkeypatch `rankings.fetch_parquet` to read the local parquet, build embeds, assert Discord limits, exercise error paths; one live authenticated fetch confirms the network path. Live command test = `python bot.py` + type `/rankings` in the Discord client.
- **Hosting (planned)**: Railway worker (deploy from GitHub, `rootDirectory: discord_bot`, secrets as service variables). The `use-railway` plugin/skill drives the Railway ops. Bot config lives in gitignored `discord_bot/.env` locally (Discord bot token + least-priv GitHub PAT, Contents read-only). **Never deployed to Railway**; the bot is offline since December 2026 (#875).

## GitHub security posture (2026-07-17)

- Repo is **public**. `/security-review` run against the just-merged 6-PR chain
  (Yo-Yo apply automation, pipeline orchestrator, cap honesty, model cleanup)
  found no high-confidence vulnerabilities — subprocess calls use list-form
  args (no shell injection), the run_pipeline.py data-commit allowlist is
  regex-reverified against actually-staged paths, no secrets logged.
- **Dependabot alerts, security updates, malware alerts, grouped security
  updates: all enabled** (user, via repo Settings → Code security). Version
  updates deliberately **left off** — `requirements.txt` is hand-curated/
  loosely-pinned per CLAUDE.md convention, so routine version-bump PRs aren't
  worth the churn; CVE-driven alerts cover the actual risk.
- **Code scanning (CodeQL): not configured.** Not yet decided whether to add —
  revisit if the repo takes on more externally-exposed surface (currently just
  local ETL + a Discord bot pulling from GitHub Contents API).

## Secret hygiene (remediated 2026-06-08)

- `notebooks/.env` had been **tracked since 66b79d8** (`*.env` only ignores *untracked* files). Untracked via `git rm --cached` (PR #8); local copy kept. `.gitignore` hardened so every `.env` variant is ignored (`.env`, `*.env`, `.env.*`) while `.env.example` stays tracked (`!**/.env.example`).
- **Credential rotation: DONE** (user, 2026-06-08) and `.env` files updated. The newer Discord/GitHub keys were never committed (working-tree only). Only the `git filter-repo` history scrub of `notebooks/.env` may remain outstanding (user-owned; low urgency since creds are rotated).

## Secrets and destinations (names only, as of 2026-10-11)

Values live in the owner's root `.env` and in the GitHub `etl` environment
(deploys from `main` only). `.env.example` lists every name.

| Name | What it is |
|---|---|
| `SUPABASE_DB_URL` | Supabase Postgres, session pooler. Project ref `vulbdywraotfodcmlawy`, AWS `us-east-1` (#76) |
| `FANTRAX_API_KEY_FOOTBALL` | Fantrax API key for the public `fxea` calls (#849). No script signs in to Fantrax since 2026-11-28 (#760), so no login or two-factor secret is kept |
| `DISCORD_WEBHOOK_URL` | Where the pipeline posts today; currently the same address as `_dev` |
| `DISCORD_WEBHOOK_URL_dev` | Development channel |
| `DISCORD_WEBHOOK_URL_admin` | Admin server |
| `DISCORD_WEBHOOK_URL_main` | Main league chat |

GitHub secret names are the same in upper case (`_DEV`, `_ADMIN`, `_MAIN`).
Planned for #116: a `DISCORD_WEBHOOK_TARGET` setting (`dev`, `admin`,
`main`) that picks the destination, in `.env` and as a repository variable.
Until then `run_pipeline.py` reads the plain name only.

## Supabase access (as of 2026-11-03)

Project `DynastyFantasyFootball`, ref `vulbdywraotfodcmlawy`, AWS
`us-east-1`. The plan, the version and the state of the `public` schema are live
facts that `main` does not show (2026-11-03: Postgres 17.11, Free plan, `public`
empty). Two ways in:

1. **`SUPABASE_DB_URL`** (root `.env`, GitHub `etl` environment): the session
   pooler. The migrations define the least-privilege `etl_writer` role (#108).
   This is the only path pipeline code uses, and only through the
   `etl_helpers` storage seam (ADR-0014).
2. **`supabase-dynasty`**, a user-level MCP server added by the owner on
   2026-11-03. It is scoped to project `vulbdywraotfodcmlawy` with
   `read_only=true`, and the server enforces it: any write fails with
   SQLSTATE 25006. It has 10 tools: `execute_sql`,
   `generate_typescript_types`, `get_advisors`, `get_project_url`,
   `get_publishable_keys`, `list_extensions`, `list_migrations`,
   `list_tables`, `query_logs`, `search_docs`. The account-wide claude.ai
   connector is removed, and the plugin's server is signed out.

**Rule for agents:** `supabase-dynasty` is the one look-only path. Use
`execute_sql` with a `SELECT` only. Schema changes go through the
registry-generated migrations (ADR-0018), and data goes through the seam.
After each migration lands, run `get_advisors` (security and performance),
as in GOAL-RUN's "After a schema change lands".

**Skills:** the `supabase` and `supabase-postgres-best-practices` skills (from the
`supabase/agent-skills` repository) cover Supabase work; the look-only path
stays `supabase-dynasty`.

## Overview

Dynasty fantasy football league. Ben is the commissioner and data engineer.
Project path: `C:\source\Github\Python-PowerBI-DynastyFantasyFootball\`
Data path: `C:\source\Github\Python-PowerBI-DynastyFantasyFootball\data\`
Power BI file: `pbi\Mouserat2.pbix`

## League Structure

- 28 teams, 2 conferences, 14 teams each
- **Riddell conference** = A (A01–A14)
- **Wilson conference** = B (B01–B14)
- Salary cap: $300,000,000 per team
- FA minimum salary: $2,000,000
- Draft year in active development: 2026

## Team Owner Registry

Google Sheet (publicly viewable):
- Sheet ID: `1Fiz_KHH5bexSAHIfL0uVIqgHU6jTgnOmDs86kjR8TZc`
- GID: `178660131`
- Columns: Division, Team ID, Team Name, Team Abbreviation, Manager Email, Other Manager Email
- Team IDs match `team_key` format (A01, B01, etc.)

## Ranking Sources Registry

The sources, their status, terms and feeds are in `docs/SOURCES.md` (from `docs/sources.yml`); the steps are in `notebooks/README.md`. FantasyPros, KeepTradeCut and Dynasty League Football are rejected (ADR-0022) and are not read; their notebooks (`03a`, `03c`) are gone.

### Scraped Sources (03b, 03d)

**WalterFootball** (03b) — `<b>` tags in `<article>`, positional rank only
**DraftSharks** (03d) — `<ol><li>` list, top 90 free tier

### Manual Extraction Sources (03x)

File: `data/raw/RookieRankings_2026_ManualExtraction.xlsx` (gitignored `data/raw/`) — each sheet = one source.

| Sheet | source_name | source_site | phase | rows |
|---|---|---|---|---|
| rotoballer | RotoBaller | RotoBaller | post_draft | 100 |
| mystery_iono | mystery_iono | mystery_iono | post_draft | 48 |
| fantasycalc | FantasyCalc | FantasyCalc | post_draft | 70 |

## Contract Types (dim_contract)

All 11 rows unique — `contract_id` is the PK (seeded by `01b`; truth-up
2026-10-03, #113):

| contract_id | salary_type           | years | cap_hit_pct | guaranteed |
|-------------|-----------------------|-------|-------------|------------|
| Minor       | Fixed Salary          | none  | 0%          | No         |
| 1st         | Fixed Salary          | 1/3   | 50%         | Yes        |
| 2nd         | Fixed Salary          | 2/3   | 40%         | Yes        |
| 3rd         | Fixed Salary          | 3/3   | 0%          | No         |
| 4th         | New Value             | 1/3   | 50%         | Yes        |
| 5th         | New Value             | 2/3   | 40%         | Yes        |
| 6th         | New Value             | 3/3   | 0%          | No         |
| Tag         | New Salary            | 1     | 50%         | Yes        |
| X           | Fixed Salary          | 1     | 0%          | No         |
| FA          | League Minimum Salary | 1     | 0%          | No         |
| Pick        | N/A                   | 1     | 0%          | No         |

`contract_year` (1/2/3) tracks position within term for ETL advancement.
`Minor` is the stage before `1st` (ADR-0019): no term, so its year columns
are null. `cap_exempt` (True on FA and Pick) is descriptive only — nothing
reads it; the cap exemptions are by Roster Slot, Minors and IR
(`fact_fantasy_teams.cap_exempt`, #97).

## Notebook Inventory

The list of steps, their order, outputs and naming (`NN<letter>_name`) are in
[`notebooks/README.md`](../../notebooks/README.md); this note does not repeat them.
That file also says how to launch a script (`.\run.ps1 <script.py>` from the repo
root, which pins `.venv`; a bare `python x.py` picks the wrong interpreter) and how
the dependency lists and locks work. Shared helpers/config live in
`notebooks/etl_helpers.py` (imported, not copied). Headless notebook execution:
`.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace <nb>`,
**not** `python -m jupyter nbconvert`, which can dispatch to a different
interpreter via PATH.

What a step's note must keep, because its README row does not say it:
- `02e`: since 2026-07-11 `fact_fantasy_teams` is the **only** location for contract/salary/cap-hit data; nothing rolls up into `dim_fantasy_teams` (see "Cap architecture" below).
- `04z`: **universe extended 2026-07-11** — it unions in the scorer_ids of the saved draft-results JSON, not just `fact_fantrax_adp`. Draft-only picks (deep bench/IDP/unranked rookies) never appear in the grid and were falling through to null `gsis_id`/`player_key` downstream (`dim_roster_asset`, `02d`) without reaching a review queue, since they were outside its input universe.

## Fantrax Players grid (notebook 04a)

No script signs in to Fantrax since 2026-11-28 (#760); the sign-in and the browser
scrape were removed (#857, PR #993). `04a` keeps the parser of saved Players-grid
files for league `v744203wmmvjqzv6`, and `fact_fantrax_adp` keeps its published rows.
The shape of the files, the Rk rule and the partitions are in
[fantrax-players-grid.md](fantrax-players-grid.md); the table's columns are in
[data-model.md](data-model.md).
- **Identity crosswalk (04z)**: `dim_fantrax_crosswalk` maps `scorer_id` → `gsis_id` (via `dim_nfl_players`) + `player_key` (via `dim_rookie_prospect`). `dim_nfl_players` (full nflverse registry) covers ~100% — incl. signed rookies; `dim_rookie_prospect` only catches draft-class. So `gsis_id` is the universal key. 04a joins the crosswalk when it parses a saved file (`_load_crosswalk`); new `scorer_id`s stay null until 04z re-runs. Matcher: exact cleaned-name → disambiguate by **position** (strongest) / active status / team / recency → fuzzy ≥90.

## Roster-transactions ledger — BUILT + MERGED 2026-06-14 (ADR-0003/0004, PR #15)

Event-sourced `fact_roster_transactions` (acquisition ledger; `fact_fantasy_teams`
derived by replay). Grill 2026-06-14 (this session) corrected a load-bearing
assumption and resolved v1 scope — *full design in data-model.md + ADR-0003/0004,
live status in PLAN.md.*
- **Reality correction**: the league is at the **STARTUP DRAFT now, and it is a
  snake/linear DRAFT — NOT an auction** (auctions = FA / re-sign, next offseason,
  i.e. ~2027). The ADRs' `startup_auction` event is **misnamed** → use
  `startup_draft`. (ADR-0003/0004 text amendment pending Phase 0.)
- **v1 decisions**: full ADR-0004 (build `dim_roster_asset` + `dim_draft_pick` +
  `dim_season` + `pick_allocation`/`trade` + polymorphic `asset_id`). Each pick →
  Initial contract yr1 (`dim_contract` "1st", 0.50 cap_hit, guaranteed);
  `contract_value` = **the Fantrax `salary` field** (already in `fact_fantrax_adp`),
  as-of the pick. Pick horizon = **current + 2** (2026/2027/2028). `asset_id` =
  **monotonic integer sequence**, persisted in `dim_roster_asset`, never re-derived.
- **Source = `getDraftResults`**, once captured by `notebooks/04w_fantrax_draft_results.py`.
  That capture signed in and was removed (#857); the saved files
  `data/raw/fantrax_draftresults_{season}_{divisionId}.json` are what `02d` parses.
  Fantrax serves the draft board through a service worker, so a DevTools HAR
  records the response size but not the body: a HAR cannot stand in for the saved files.
- **Identity (in the parse step)**: player `scorerId → gsis_id/player_key` via
  `dim_fantrax_crosswalk` (04z); team `teamId → team_key` via
  `dim_fantasy_teams.fantrax_team_id` — the league **Sheet now carries the
  `Fantrax-TeamId` column** (ADR-0005 locked col; user added it 2026-06-14), so 01c
  ingests it (28/28). A name-match heuristic crosswalk (01g) was built then
  **retired** once the Sheet column landed (it had inferred the right mappings;
  re-running 01c also fixed drifted team names — A08 was a stale "Metallica").
- **Build outcome (S1–S4, verified on the live Riddell capture, `.venv`)**:
  `01f`→`dim_season`; `02d` (live-loop)→`dim_roster_asset` (137; monotonic
  `asset_id` minted on `scorer_id`, persisted) + `fact_draft_pick` (490 slots) +
  `fact_roster_transactions` (137 `startup_draft`); `02e`→12-col `fact_fantasy_teams`
  + cap rollup; `05a` got a non-destructive "Drafted By" availability column. 137/137
  picks resolve to gsis_id+salary.
- **Finding — startup picks WERE traded** (some teams hold 2 picks/round). So
  getDraftResults' slot `teamId` = *current* owner → `fact_draft_pick` (renamed from
  `dim_draft_pick`) is keyed on the slot `(draft_season, division_id, overall_slot)`,
  and `original_owner` is **inferred** by `02d` from round 1's slot order and the
  snake rule (`docs/data_model.yml`). Made-pick fact unaffected.
- **Status update 2026-07-11**: both divisions now live — Riddell 485/490 picks made,
  Wilson 450/490 (near-complete then). `02d`/`02e` scale to both
  divisions cleanly: 935 total picks, all 935 resolve to gsis_id/player_key (04z
  universe-extension fix, above) and cap-hit. 122 picks still have a null
  `contract_value` — that's Fantrax's own payload missing a `salary` field on those
  specific picks (draft-in-progress state), unrelated to identity resolution; re-check
  after Wilson finishes. `draftPicks.go` was never captured (`planned` in
  `docs/sources.yml`); pick ownership is read from the public `getDraftPicks` (`04u`).

## Cap architecture (changed 2026-07-11)

**Current rule (#97, 2026-10-31):** the ETL computes every cap figure once
(`notebooks/etl_cap.py`) and publishes `cap_hit`/`cap_exempt` on `fact_fantasy_teams`
and `fact_team_cap`; Dead Money is `fact_dead_money` (#96). The bot and trade-bud
only read those tables. The text below is the 2026-07-11 history and is out of
date where it differs (see data-model.md, "dim_fantasy_teams Cap Columns").

**`Fact_FantasyTeams`/`fact_fantasy_teams.parquet` is the only location for
contract/salary/cap-hit data.** `Dim_FantasyTeams`/`dim_fantasy_teams.parquet`
only carries `original_cap`/`reinvestment_cap` — the two cap facts true
independent of the roster. It used to also cache an ETL-frozen rollup
(`active_roster_salary`, `cap_hits_current_yr`, `remaining_cap_current_yr`,
etc., written by `02e`) that a real Power BI bug traced back to — see
powerbi-semantic-model.md "No ETL-frozen rollups" for the full root-cause
writeup. Fixed end-to-end, not just in PBI:
- **ETL** (`01c`, `02e`): schema trimmed, `02e` no longer writes anything back
  into `dim_fantasy_teams.parquet`.
- **Power BI**: `_Measures.tmdl` computes `'Active Roster Salary'` (`SUM(CapHit)`),
  `'Contract Value'` (`SUM(ContractValue)`, total deal size — different from
  Active Roster Salary, which is just this year's charge), `'Dead Money'`
  (`SUM(DeadMoney)`, previously unused anywhere in the report), `'Remaining
  Salary Cap'`, `'Percent of Cap Used/Remaining'`, `'Player Pct of Team Cap'` —
  all live off `Fact_FantasyTeams` + `Dim_FantasyTeams[OriginalCap|ReinvestmentCap]`.
- **Discord bot**: new `discord_bot/capmath.py` — `teams_with_cap(cfg)` computes
  the identical formula in pandas at read-time (`cap.py`/`roster.py` call it
  instead of reading a cached column). Kept in sync in the
  `discord-bot-github-fetch` skill.
- Dead money's actual home is `Fact_FantasyTeams.DeadMoney` (contract-value
  grain — needs a specific player's contract, which `Dim_Contract`'s shared
  10-row rule table can't hold). `Dim_Contract.Guaranteed` is the *rule* that
  determines whether a dropped contract carries dead money; the dollar amount
  is necessarily fact-grain.
- One formula, implemented twice on purpose (DAX + pandas — neither consumer
  has the other's engine), cached nowhere.

**Follow-on finding (same session, same principle)**: `Fact_FantasyTeams.CapHit`
and `.Conference` were ALSO redundant stored columns — `CapHit` = `ContractValue
x Dim_Contract.CapHitPct` (100% derivable once the missing `Fact_FantasyTeams.
ContractID → Dim_Contract.ContractID` relationship was added), `Conference` =
100% derivable via the existing `TeamKey → Dim_FantasyTeams.TeamKey`
relationship. Both removed from `fact_fantasy_teams.parquet`/`02e`/the TMDL;
`_Measures.tmdl` derives `CapHit` via `RELATED()`; `discord_bot/capmath.py`
gained `roster_with_cap_hit()` for the same join in pandas. `DeadMoney` was
**not** touched — no simple single-row formula exists yet (needs real
drop-event tracking, ledger `drop` event type doesn't exist); the user is
building the 3-version design (current/next/total year) live in `_Measures.tmdl`
themselves — superseded: Dead Money shipped as `fact_dead_money` (#96,
2026-10-11; `capmath` reads it; the DAX side shipped in #140, 2026-10-12). See PLAN.md "Dead
money". `dim_season.relative_nfl_season_number`
(one of that design's dependencies) is **built** (`01f`, 2026-07-11) — 0 =
season containing today via the fantasy window, negative=past/positive=future.
Not yet in the PBI model (`dim_season` isn't a TMDL table yet).

**New task (2026-07-11, not started)**: identify Minor League squad + plan the
draft-completion transition mechanics — **see PLAN.md "Active — identify Minor
League squad"**. Ties into the dead-money work above (a drop is a cap event).

## Dynasty Rankings (section 04) — single EAV fact

Whole-roster (veteran+rookie) dynasty value/ranks. Sources have **incompatible metric
vocabularies**, so everything is stored long/EAV. The one source today is DynastySharks
(KTC and FantasyPros are rejected, ADR-0022).
**Refactored 2026-06-12 (via /grill-me): the two-layer model collapsed to one fact** —
*see `data-model.md` for full schema + rationale.*
- **`fact_dynasty_ranking_metrics`** — the only dynasty fact. Grain `snapshot_date +
  source_name + source_player_id + format + metric_key → metric_num | metric_text`.
  `overall_rank`/`positional_rank` folded in as **source-prefixed** keys (`ds_*`, `dsr_*`, `dsros_*`);
  carries `gsis_id` for its own relationship to `dim_nfl_players` (player name/pos/team/age
  come from that dim; no-gsis players drop out). `fact_dynasty_rankings` backbone retired.
- **`dim_dynasty_crosswalk`** — unified `(source, source_player_id) → gsis_id + player_key + match_method` (all dynasty sources in ONE table, unlike per-source `dim_fantrax_crosswalk`).
- **`dim_dynasty_metric`** (04c) — curated `metric_key` index: `metric_label`, `metric_group` (incl. new `Rank`), `metric_order`, `value_type`, `direction`, and **`source_name`** (one source per key — the attribution source-of-truth now that the fact's `SourceName` is dropped from the model). Powers the PBI **matrix column axis**.
- **Composite** (04y): blends per-source ADPs (today `ds_adp` alone) → `composite_adp` (percentile-within-(source,format) → mean → re-rank) + `sources_count`, written as a `Composite` gsis-keyed partition.
- **Format** is a dimension (`SF`, `TEPP`, `IDP`, `1QB` reserved); time = **manual-cadence** snapshots (`snapshot_date`, now a real date). Load = replace-by-`(snapshot_date, source_name)`.
- **`source_uid` = `source_name|source_player_id`** on the fact + crosswalk — ETL identity key (`source_player_id` alone collides across sources); the fact now also joins `dim_nfl_players` directly via `gsis_id`.

### Sources & shared resolver — *see `data-model.md` for schemas + full detail*
- **DynastySharks** (04h, every board on each Close Day, public GET, no login).
- **Manual** (04x, retiring with #484): DynastySharks SF/TEPP from `data/raw/DynastyRankings_2026_ManualExtraction.xlsx`; Pos token `QB1`→QB+rank 1; `source_player_id` = name slug. Parse with `df.to_dict("records")` (itertuples mangles headers like `1yr. Proj`).
- **Identity**: shared `etl_helpers.resolve_dynasty_crosswalk` — ONE matcher for all sources (exact → disambiguate position/ACT/recency → fuzzy ≥90; `manual` override map for nickname vets; `rookie` fallback). Each notebook builds identities, calls it, upserts its `source` rows.
- Pre-refactor load 2026-06-06: ~2,089 backbone + 20,064 metric rows, gsis 99.5–99.8%, ~2 unresolved (2026 rookies absent from both registries). The counts have changed since (ranks became metric rows; backbone gone). Unresolved rows go to `ops.review_dynasty_crosswalk`.

## Fuzzy Review & Player Alias (dedup of repeated questions)

- **The review queues are tables, not files** (#789): `ops.review_fuzzy_matches`, `ops.review_fantrax_crosswalk` and `ops.review_dynasty_crosswalk`, decided on the review page, which writes `app.review_decision`. The daily run applies the decisions (`notebooks/README.md`, "Review queues"). Only the `data/review/` files the code still writes for its own checks remain, e.g. `review_trade_log_picks.csv`.
- **`dim_player_alias`** (03y) is a persistent decision/transformer table, key `(name_clean, position_raw)` → `player_key`, with `decision` (match|new). It stops the fuzzy review from re-asking the same player across sources/runs.
- **Why it was needed**: previously a `match` (manual *or* auto ≥90) recorded nothing — so the variant re-surfaced every run AND `ingest_ranking_source` dropped its ranking (clean name absent from `dim_rookie_prospect`). The alias fixes both: matchers (`add_players_from_source`) skip `(name_clean, position_raw)` already in alias; `ingest_ranking_source` folds alias into `name_to_key` (via `setdefault`) so variants attribute to the resolved key.
- **Auto-matches (≥90) are also recorded** to the alias (`decision="auto"`) by the matcher itself — they never reach the review queue, so the matcher must persist them or their rankings drop (this was a live bug: RotoBaller ingested 98/100 until fixed).
- **Apply flow (03z)**: `03z_apply_fuzzy_review` (`scripts/apply_fuzzy_review.py`) appends every live match/new decision to `dim_player_alias`; a row with no decision stays open.

## dim_rookie_prospect — Current State (as of 2026-05-30)

- Base 319 (nflverse combine) → **~470 players** after all ranking passes.
- Threshold: auto-link ≥ 90, review 70–89, new < 70. Repeat-review eliminated by `dim_player_alias` (03y/03z).
- Review rows are in `ops.review_fuzzy_matches`; `data/review/` is gitignored.

## Key Config Values (LeagueConfig dataclass)

```python
draft_year: int = 2026
total_cap: int = 300_000_000
num_teams: int = 28
num_conferences: int = 2
initial_contract_years: int = 3
extension_contract_years: int = 3
fa_minimum_salary: int = 2_000_000
data_dir: str = "data"
fuzzy_auto_threshold: int = 90
fuzzy_review_threshold: int = 70
team_sheet_id: str = "1Fiz_KHH5bexSAHIfL0uVIqgHU6jTgnOmDs86kjR8TZc"
team_sheet_gid: str = "178660131"
```

Cap hit % and dead money live in `dim_contract` rows — never in LeagueConfig.

## In-Season Tables

Built (#86, ADR-0017): `fact_nfl_snap_counts` and `fact_nfl_injuries`.
`fact_nfl_player_stats` was dropped by ADR-0017; the in-season tables are in
`docs/data_model.yml`.
