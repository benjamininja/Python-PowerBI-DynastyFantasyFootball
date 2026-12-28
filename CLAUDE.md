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
> "Contributor agreement", and the code standards in this file. Commit under
> the contributor's own noreply address, never the owner's.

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
- **Skills**: The project's data rules stand in this file, `docs/reference/`
  and `docs/data_model.yml`, not in a skill. No session loads
  `fantasy-football-python`: it has left the catalog, and a copy that is
  still installed is out of date. `discord-bot-github-fetch` is the bot's source of truth (see
  `discord_bot/` below). `grill-me` stress-tests a data-model design before
  any build.
- **Code review at re-proof**: the shared `pr-code-reviewer` (from tools)
  reviews a builder's code PR against the `mrp-dff-code-review` skill
  (`.claude/skills/mrp-dff-code-review/SKILL.md`); it loads only when the
  reviewer's packet names it.
- **Execution loop**: long agentic builds follow the token-gated
  `grill/plan → consolidate → compact → execute → compact ↺` loop (compact at
  ~125K–150K tokens) — see
  [ADR-0001](docs/adr/0001-token-gated-grill-execute-loop.md). `PLAN.md` is the
  heartbeat, updated every seam; ADR/CONTEXT/memory crystallize on real signal.
- **Git**: feature branch → `main` via PR, squash-merge without
  `--delete-branch` (GitHub deletes the branch). One logical change per PR.
  The owner's commits use the GitHub noreply author email
  (`38588919+benjamininja@users.noreply.github.com`) — `user.email` is set to
  it in the owner's checkout; a contributor uses their own. Commit only when asked. **One codified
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

## `notebooks/` & `scripts/` — Python / ETL standards

- **Format**: `.ipynb` for every ETL notebook. Bare `.py` only for: a
  script the Daily Run starts (`04p_fantrax_league_info.py`), a CLI consumer
  (`05a_startup_draft_board.py`), or an apply/review utility in `scripts/`
  (`record_crosswalk_override.py`, run by its workflow). These share
  `etl_helpers` like notebooks do.
- **Naming**: `NN<letter>_name` — `01`=dim seeds, `02`=core facts,
  `03`=rookie-ranking pipeline, `04`=dynasty-ranking pipeline (incl. Fantrax).
  Letter = order within group; `x`/`y`/`z` reserved for late-stage/apply/
  resolver steps. `notebooks/README.md` is the source of truth for order.
- **Import bootstrap** (every notebook, CWD = repo root):
  ```python
  import sys
  from pathlib import Path
  for _p in (Path.cwd() / "notebooks", Path.cwd()):
      if (_p / "etl_helpers.py").exists():
          sys.path.insert(0, str(_p)); break
  import etl_helpers as etl
  from etl_helpers import CFG, DATA, REVIEW
  ```
- **Modular extraction rule**: if logic is needed by >1 notebook (matching,
  rank-folding, partition loads, source-prefix maps, sentinel-cleaning
  rules), it belongs in `etl_helpers.py`, not copy-pasted with "slight
  variation" per notebook — that's how the same bug gets fixed twice and
  missed once. `resolve_dynasty_crosswalk`, `read_table`/`write_table`,
  `fold_ranks_long`, `SOURCE_PREFIX`, `ZERO_IS_MISSING` are this pattern.
- **Editing `.ipynb` programmatically**: load JSON → mutate `cell["source"]`
  (`[l + "\n" for l in lines[:-1]] + lines[-1:]`) → `json.dump(nb, f,
  ensure_ascii=False, indent=1)`. Find cells by `cell["id"]`, never by index.
  Prefer a full-cell rebuild over >3 stacked patches in one session. The
  `normalize-notebooks` pre-commit hook (`scripts/normalize_notebooks.py`)
  rewrites that form on commit, so `NotebookEdit` is fine.
- **Notebook layout**: first cell is markdown with Purpose and Outputs; the
  second is setup (the bootstrap above, `CFG`). `LeagueConfig` holds every
  league value; logic hardcodes none. No `#` comments or docstrings in
  generated notebook code (they nest badly in generator scripts); narrative
  goes on the GitHub issue.
- **Data hygiene**: `nflreadpy` returns Polars, so call `.to_pandas()` at once.
  Check frame shapes and warn on transformer keys with no match.
- **Network calls**: wrap in try/except with descriptive errors;
  `etl._make_session()` gives retry/backoff (defaults `timeout=30`,
  `delay=2.0`, `retries=3`, `backoff_factor=2.0`, retry on 429/500/502/503/504).
  HTTP 200 ≠ success for JSON APIs — check the response body for logical
  errors (e.g. Fantrax `pageError.code`). A run loop wraps each source in its
  own try/except, so one timeout doesn't abort the batch; collect failures in
  `_failed` and report them at the end. A page's raw HTML or embedded JSON can
  hold a complete list that is not the one the page shows, so a new scraper's
  output is compared once with the page as shown.
- **f-strings**: single quotes inside a double-quoted f-string
  (`f"{'='*60}"`), never escaped quotes.
- **Fuzzy matching**: `thefuzz.fuzz.token_sort_ratio`, auto ≥90 / review
  70–89 / new <70, consult `dim_player_alias` first so decisions aren't
  re-asked.

## `pbi/` — Power BI / TMDL standards

PBIP project at `pbi/mouserat2/` (TMDL semantic model + PBIR report),
git-tracked source-control format — edit in place, user reviews the diff
(not a live Fabric model). Legacy `pbi/Mouserat2.pbix` is separate/untracked
in commits unless asked.

- **Naming**: tables `Fact_`/`Dim_` PascalCase; columns PascalCase. True
  initialisms UPPERCASE (NFL, ADP, GSIS, ID, UID); non-initialism shorthand is
  Title-case (`Ovr`, not `OVR`). **`sourceColumn` stays snake_case** — it maps
  to the parquet column; Power Query M is untouched. Relationships:
  `{FromTable}_to_{ToTable}_via_{Key}`.
- **Rename cascade**: a column/table rename touches table decl +
  `partition`/`sortByColumn`, DAX `Table[col]` refs, `relationships.tmdl`
  (`fromColumn`/`toColumn` + relationship names), `cultures/en-US.tmdl`
  (`ConceptualEntity`/`ConceptualProperty` + `"Table.col"` keys), and the
  report (`Entity`/`Property`/`nativeQueryRef`/`queryRef`). Build the
  `sourceColumn`→decl map first; never touch `File.Contents(...parquet)`
  paths or PQ source-column refs. Then check that each DAX, relationship and
  report reference still resolves: `tests/test_pbi_measure_refs.py` covers
  measures only.
- **Prep-for-AI gates**: every visible table/column/measure gets `///`
  description (≤200 chars, no filler) + matching `Synonyms` /
  `SynonymCollection` annotations (3–7 terms, identical in both). Hidden
  objects get `///` only, no synonyms. Never add phantom annotations
  (`Copilot_*`, `FDA_*`, `AI_*`) not already present.
- **Fidelity**: preserve `lineageTag`/`sourceLineageTag` verbatim and all
  non-AI annotations (`SummarizationSetBy`, `PBI_FormatHint`,
  `changedProperty`, `sortByColumn`) on every edit.
- **Power BI Desktop may be open and autosaving**: unrelated `pbi/` churn
  (`en-US.tmdl`, `visual.json`, `diagramLayout.json`, `Dim_*.tmdl`) can appear
  mid-session. Never `git add -A`; check `git diff --cached --stat` is
  feature-only before a commit. Before trusting an earlier read of a TMDL
  file, check its mtime (`ls -la --time-style=full-iso <file>`); if it changed
  without an edit of yours, stop and ask whether Desktop is open.
- **Dynasty model (post 2026-06-12)**: `fact_dynasty_ranking_metrics` is the
  only dynasty fact, with its own `GSISID` → `Dim_NFLPlayers` relationship.
  `MetricNum` and rank columns default `summarizeBy: average` (sums of ranks
  are meaningless). Source attribution lives on `Dim_DynastyMetric.SourceName`
  (one source per `MetricKey`), not on the fact.
- **Measures**: dynasty `_Measures` use latest-snapshot + average-across-format,
  filtered on the stable `MetricKey` (not the user-editable `MetricLabel`).
  `(total)` subtotal-correct variants live in `Dynasty Rankings - extra`. Raw
  `MetricNum` for trend visuals (latest-snapshot measures collapse history).

## `discord_bot/` — bot standards

Source of truth: the `discord-bot-github-fetch` skill
(`~/.claude/skills/discord-bot-github-fetch/`) — keep it in sync with any
architecture change here.

- **Commands**: `@commands.hybrid_command` (slash + prefix from one
  definition). Slash needs no privileged intent; prefix needs Message Content
  intent ON.
- **Data access**: `github_fetch.py` — authenticated GitHub Contents API
  (PAT scoped **Contents: Read-only, this repo only**), TTL-cached. The bot
  performs **no writes** to GitHub, ever. Don't add a second ad-hoc fetch path
  — extend `github_fetch.py`.
- **Privacy-by-default**: replies are ephemeral unless the user opts in via
  the `share:true` slash option or the `ShareView` "Post publicly" button.
  Prefix commands in a public channel DM the requester instead (📬 react;
  redirect if DMs closed). Routing goes through `_deliver_embeds`/
  `_deliver_text` — reuse, don't fork new delivery paths.
- **Embed limits**: build against `len(discord.Embed)` (Discord's own
  accounting of title+fields+footer vs the 6000-char total cap) and
  `_MAX_FIELDS_PER_EMBED`/`_MAX_FIELD_VALUE`, not a hand-summed estimate.
  Render with `pd.isna`-aware formatting — pandas `NaN`/`pd.NA` break naive
  `x or ""` / `int(x)`.
- **Failure modes**: fail fast at startup on `LoginFailure` /
  `PrivilegedIntentsRequired` (`SystemExit(1)` in `main`) and slash-sync
  `Forbidden` (in `setup_hook`, not the whole gateway). Runtime errors during
  a command: generic user-facing message + `log.exception` server-side —
  never leak stack traces or data into the reply.
- **Deploy**: the bot is offline since December 2026; it ran only on the
  owner's PC, Railway is the planned host and not a current one, and a merge to
  `main` puts no bot change live. The planned deploy: Railway,
  `rootDirectory: discord_bot`, secrets as service
  variables (never baked into image/repo). `railway.json` is the **single**
  start-command source — no `Procfile` (Railway silently prefers it and will
  override `railway.json`). Bounded restarts (`ON_FAILURE`,
  `restartPolicyMaxRetries: 5`).

## `mouserat_trade-bud/` — trade tool standards

Dynasty trade-diagnostic app, published to GitHub Pages as **fully static
JSON with no backend** ([ADR-0012](docs/adr/0012-static-export-for-trade-bud.md),
[subfolder README](mouserat_trade-bud/README.md)). The FastAPI app under
`backend/` is a **local dev server only** — production has no server, no
database, no secrets. The owners' app is the one exception
(`frontend/app.html` and `app.js`;
[ADR-0025](docs/adr/0025-owner-write-path-contract-choices.md),
[ADR-0026](docs/adr/0026-app-roles-commissioner-actions-and-phases.md)): a
signed-in page that reads and writes the `app` schema through the Supabase
Data API, holding the publishable key and no other. Production still has no
server of its own and no secret.

- **One source of truth**: `export_static.py` precomputes every GET endpoint by
  **calling the router functions directly**. Never reimplement endpoint logic
  in the exporter or in JS — `positional_strength.py`, `profiles.py`,
  `pick_value.py`, `pareto.py` and `routers/*.py` own every number. Three
  deliberate exceptions, each because its input is live:
  `evaluateTradeLocal()`, ~6 lines mirroring `pareto.evaluate_trade`'s
  summation; the trade page's two `whatIf...` cap room functions (ADR-0016's
  #97 amendment, decision 7); and `contracts.js`, which takes the prices of the
  free agents an owner keeps off next season's published `cap_room`. Valuation
  stays in Python.
- **Generated JSON must be browser-valid**: sanitize non-finite floats to
  `null` and dump with `allow_nan=False`. `json.dumps` writes a bare `NaN`
  literal that `JSON.parse` rejects *wholesale*, and Python's `json.load`
  accepts it — so validate the way the real consumer parses, not with a
  load sweep.
- **The exporter's `lru_cache` memoization stays in the exporter.** Moving it
  into `data_access.py` would make the long-lived dev server serve stale data
  after a pipeline run.
- **The trade-bud page is one dependency-free `trade.html`** — no framework,
  no build step, and all its data calls go through `api(path)`, apart from
  `init()`'s read of `meta.json`. Keep both properties.
- **The app's pages** (`app.html`, `app.js`) sign a person in with Discord
  through Supabase Auth and keep the session for the tab only. They load one
  pinned `supabase-js` build with an integrity hash, their content security
  policy names the one backend, every value is written as text, and they read
  no Discord id. Row-level security is the boundary, never the page.
  `tests/test_app_page.py` holds these. GM Desk's Contracts page
  (`contracts.html`, `contracts.js`, #868, `tests/test_contracts_page.py`), holds the
  same, takes its rosters, prices and cap figures from `routers/contracts.py` through
  `data/contracts.json`, and leaves the sign-in to `app.html`. `app.html` is the
  site's front page; `index.html` only sends the visitor on to it.
- **CI installs `docs/site/requirements.lock`, which is made from
  `backend/requirements.txt`** (and `docs/site/requirements.txt`), so
  `backend/requirements.txt` must still cover the whole
  import chain of the backend, which imports nothing from `discord_bot/` (it
  reads the published cap tables). The local `.venv` also has the root
  `requirements.txt`, so a gap here runs fine locally and fails only in CI.
  Test dependency changes in a clean venv, not against `.venv`.
- **Build output `_site/` is gitignored, never committed** — the site rebuilds
  from parquet on every deploy so it cannot drift from `data/`.
- Serve locally over HTTP (`python -m http.server --directory ... 8500`);
  `file://` breaks the relative `data/` fetches.

## `workspace/`, `skills/`, `archive/`

- `workspace/` is scratch space (VS Code workspace file, ad-hoc probe
  scripts). Remove one-shot patch/probe `.py` files after use — don't let
  them accumulate as pseudo-history.
- `skills/` holds repo-local reference docs (e.g. Deneb visuals
  instructions) — not code, read on demand.
- `archive/` is historical/retired artifacts (old `.pbix`, pre-parquet CSVs)
  — don't build against it.
