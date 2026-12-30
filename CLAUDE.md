# CLAUDE.md

Project: 28-team, dual-conference IDP dynasty fantasy football league — ETL
(Python/pandas/parquet) + Power BI (PBIP/TMDL) + a Discord rankings bot.
League details: [README.md](README.md). Branch/PR/commit conventions:
[CONTRIBUTING.md](CONTRIBUTING.md).

> **Always read overarching developer preferences from
> `C:\Users\benha\.claude\memory\preferences.md` before generating code.**

> **A contributor's agent (any checkout but the owner's):** that file, the
> global memory, the session roles, `GOAL-RUN.md` and `NEEDS-OWNER.md` are the
> owner's side; skip them. Follow
> [CONTRIBUTING.md](CONTRIBUTING.md), "Contributors other than the owner" and
> "Contributor agreement", and the code standards in this file and in the
> `CLAUDE.md` of the folder you change. Commit under the contributor's own
> noreply address, never the owner's.

> Collaboration terms: before copying code between the league projects, read and follow https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/blob/main/CONTRIBUTORS.md

## Memory layout

Three places, different scopes:

- **`docs/reference/` (this repo, the project's own notes)** — moved here
  2026-12-26 (#633). A PR that changes what a note describes corrects the note:
  - [data-model.md](docs/reference/data-model.md) — full star-schema, table
    grains, dynasty single-EAV-fact design, pipelines
  - [powerbi-semantic-model.md](docs/reference/powerbi-semantic-model.md) —
    TMDL naming, rename cascade, Prep-for-AI gates, dynasty measures
  - [project-fantasy-football.md](docs/reference/project-fantasy-football.md) —
    league context, notebook inventory, source registries, branch/secret state
  - [mouserat-trade-bud.md](docs/reference/mouserat-trade-bud.md) — trade-bud tool
    architecture, static exporter, Pareto engine
  - [trade-bud-valuation.md](docs/reference/trade-bud-valuation.md) — valuation engine,
    sqrt VOR position ceiling (`dim_position_ceiling`), age tilt, stance scalars
  - [fantrax-players-grid.md](docs/reference/fantrax-players-grid.md) — Fantrax API
    `getPlayerStats` grid capture design
  - [startup-draft-board-05a.md](docs/reference/startup-draft-board-05a.md) —
    the startup draft board CLI (`05a`)
- **`.claude/memory/` (this repo, the sessions' own files)**:
  - [MEMORY.md](.claude/memory/MEMORY.md) — the index, one line per file
  - `*-MANAGER.md` on each manager's state branch — where a lane's manager
    left off
  - [PLANNER.md](.claude/memory/PLANNER.md) — where the planner session
    left off: maps, milestones, sweeps, gaps
  - [GOAL-RUN.md](.claude/memory/GOAL-RUN.md) — runbook for the staged `/goal`
    runs; `NEEDS-OWNER.md` — what waits on the owner: a local file in the
    main checkout, kept out of git
- **`C:\Users\benha\.claude\memory\` (global, cross-project)**:
  - `preferences.md` — working style, one line per rule: caveman lite,
    sessions, the plan gate before any change, how to ask Ben, decisions on
    rules and ADRs, git and GitHub, environment
  - `preferences-detail.md` — each rule's date and reason; `preferences.md`
    says when to read it
  - `MEMORY.md` — index across all of Ben's projects

Read the relevant `docs/reference/*.md` note before touching dynasty/PBI
tables — it has the grain, FK strategy, and FD rules that aren't obvious from
the parquet alone.

## Project-wide architectural rules

- **Principles**: [docs/PRINCIPLES.md](docs/PRINCIPLES.md) — owners are front
  and center; judge every change by what it puts in an owner's hands.
- **Session roles**: `.claude/agents/` holds three main-agent roles —
  `dff-planner` (decisions, maps, tickets, tiers, milestones, gaps),
  `dff-lane-manager`
  (dispatches and closes out builders) and `stage-builder` (works one brief
  or stage). Each points at the `session-rules` skill and
  `.claude/memory/GOAL-RUN.md`; the rules live there, not in the role files.
- **Dependencies**: `requirements.txt` (repo root) is the one list people edit
  and the source of truth for the `.venv` used by `run.ps1` — curated, loosely
  pinned (mirrors `discord_bot/requirements.txt`). `requirements.lock` beside it
  is generated from it (exact versions of every package), never edited by
  hand, and is what CI installs; so do `discord_bot/` and `docs/site/`, each
  with its own `.lock`. The refresh command is in `notebooks/README.md`.
  Hitting a `ModuleNotFoundError` while running a notebook/script means the
  package is missing from the loose list — add it there, refresh the lock,
  don't just `pip install` ad hoc.
- **Storage** (ADR-0014): Supabase Postgres is the **system of record** for
  every dim/fact table, written only through the `etl_helpers` storage seam.
  `data/*.parquet` is the **published snapshot**, exported after a good run;
  Power BI, the bot and trade-bud read only the snapshot, never the database.
  The owners' app is the one reader and writer of the `app` schema (ADR-0025).
  The PC runner writes Postgres through the seam when `ETL_STORAGE=postgres`
  is set; `data/*.parquet` stays the published snapshot, exported after a
  good run. CSV is only for human-review staging (`data/review/*.csv`).
- **Shared config/helpers**: `notebooks/etl_helpers.py` is the single source
  of truth — `LeagueConfig`/`CFG`/`DATA`/`REVIEW` (repo-root-anchored, CWD
  independent), `clean_player_name`, `generate_player_key`,
  `parse_height_to_inches`, `_make_session`, `resolve_dynasty_crosswalk`,
  `read_table`/`write_table` (the storage seam), `SOURCE_PREFIX`/
  `ZERO_IS_MISSING`/`fold_ranks_long`. Import it, never copy it. A table
  is read and written by name through `etl.read_table` / `etl.write_table`,
  never with `read_parquet` / `to_parquet` (`tests/test_storage_guard.py`
  fails on one). Other files use `DATA`/`REVIEW` — never a bare
  `"data/..."` string.
- **Identity model**: `gsis_id` (→ `dim_nfl_players`) is the long-term player
  FK everywhere; `player_key` (→ `dim_rookie_prospect`, MD5 of name+pos+school)
  is the interim pre-signing FK. Per-source crosswalks
  (`dim_fantrax_crosswalk`, `dim_dynasty_crosswalk`) resolve source-native IDs
  to both.
- **Dynasty fact = single EAV** (`fact_dynasty_ranking_metrics`, refactored
  2026-06-12): one row per `(snapshot_date, source_name, source_player_id,
  format, metric_key)`. New sources/metrics add **rows**, never columns. Each
  `metric_key` maps to exactly **one** `source_name` (the FD that lets source
  live in `dim_dynasty_metric`, not on the fact). See data-model.md before
  adding/renaming any `metric_key`.
- **Valuation model & stance routing**: Trade-bud valuations are stance-scoped
  (`contending` / `balanced` / `future`). Position scarcity uses `dim_position_ceiling`
  (`ceiling = sqrt(VOR)` rescaled to top = 100); Future-Focused applies an age tilt
  `clip(1 + (26 - age) * 0.03, 0.70, 1.20)`; draft picks receive stance scalars
  (contending 0.85, balanced 1.00, future 1.25). See `trade-bud-valuation.md`.
- **Transformer tables** (`dim_position`, `dim_school`): every notebook
  touching position/school joins these. Add a row for a new raw value — never
  add if/else downstream.
- **Communication**: caveman lite is the standing brevity preference. For any
  ambiguous architectural/design decision, use `grill-me` (rounds of up to
  four questions in one pop-up, recommended answer first; a question that
  depends on an open answer waits for the next round) and get explicit
  sign-off before writing code — don't present a fait accompli.
- **Skills**: The project's data rules stand in this file, the `CLAUDE.md` of
  each folder, `docs/reference/` and `docs/data_model.yml`, not in a skill.
  No session loads `fantasy-football-python`: it has left the catalog, and a
  copy that is still installed is out of date. `discord-bot-github-fetch` is the bot's source of truth (see
  `discord_bot/CLAUDE.md`). `grill-me` stress-tests a data-model design before
  any build.
- **Code review at re-proof**: the shared `pr-code-reviewer` (from tools)
  reviews a builder's code PR against the `mrp-dff-code-review` skill
  (`.claude/skills/mrp-dff-code-review/SKILL.md`); it loads only when the
  reviewer's packet names it.
- **Execution loop**: long agentic builds run in stages, with a save at each
  seam and no planned compact. When a session saves, and what follows, is in
  the `session-rules` skill; why builds are staged is in
  [ADR-0001](docs/adr/0001-token-gated-grill-execute-loop.md). `PLAN.md` is the
  heartbeat, updated every seam; ADR/CONTEXT/memory crystallize on real signal.
- **Git**: feature branch → `main` via PR, squash-merge without
  `--delete-branch` (GitHub deletes the branch). One logical change per PR.
  The owner's commits use the GitHub noreply author email
  (`38588919+benjamininja@users.noreply.github.com`) — `user.email` is set to
  it in the owner's checkout; a contributor uses their own. Commit only when asked.
  Never `git add -A`: name the files, and check before each commit that
  `git diff --cached --stat` lists this change's files only. **One codified
  exception**: `scripts/run_pipeline.py` (the scheduled orchestrator) lands the
  machine-generated published snapshot (`data/*.parquet`) by its own data PR,
  gated by the required checks, which it merges itself — only the passing
  Chains' tables, and a manual-only table only on the owner's
  `--publish-manual` command, never new ones (allowlist-verified,
  change-detected, never a push to `main` — CONTRIBUTING.md). One id-only
  exception (ADR-0008 amendment, #639): the `gsis_id` re-key belongs to the
  `nflverse` Chain and is all or nothing; a table of a Chain that did not run
  or was held, put back to its published rows with only its ids moved,
  publishes with the `nflverse` link row, or neither does.
- **Secrets**: never commit `.env`/`*.env`/`.env.*` (template `.env.example`
  is the exception), `data/.pw_profile/`, `data/raw/`, `data/review/`,
  `api_key.txt`. Bot/scraper code does no destructive or write-side calls to
  external services beyond what's specified.

## Rules of a folder

- [notebooks/CLAUDE.md](notebooks/CLAUDE.md) — Python / ETL standards
  (`notebooks/` and `scripts/`)
- [scripts/CLAUDE.md](scripts/CLAUDE.md) — says to read the file above
- [pbi/CLAUDE.md](pbi/CLAUDE.md) — Power BI / TMDL standards
- [discord_bot/CLAUDE.md](discord_bot/CLAUDE.md) — bot standards
- [mouserat_trade-bud/CLAUDE.md](mouserat_trade-bud/CLAUDE.md) — trade tool
  standards

Read it before you change a file there.

## `workspace/`, `skills/`, `archive/`

- `workspace/` is scratch space (VS Code workspace file, ad-hoc probe
  scripts). Remove one-shot patch/probe `.py` files after use — don't let
  them accumulate as pseudo-history.
- `skills/` holds repo-local reference docs (e.g. Deneb visuals
  instructions) — not code, read on demand.
- `archive/` is historical/retired artifacts (old `.pbix`, pre-parquet CSVs)
  — don't build against it.
