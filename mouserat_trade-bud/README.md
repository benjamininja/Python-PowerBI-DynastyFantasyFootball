# mouserat_trade-bud

Dynasty trade-diagnostic tool for the league. Pick your team and a
counterparty, read each side's positional surplus/need, build a mixed
player+pick basket, and see the Pareto asymmetry and cap impact update live.

An open page of GM Desk, at
**<https://benjamininja.github.io/Python-PowerBI-DynastyFantasyFootball/trade.html>**

Adapted from [hod-decision-engine](https://github.com/Spunkylysis/hod-decision-engine)
(a baseball keeper-league app) but re-grounded in this league's actual domain:
points-based IDP dynasty football, draft picks as first-class tradeable assets,
positional strength instead of rotisserie category gaps. See
[ADR-0012](../docs/adr/0012-static-export-for-trade-bud.md) for the hosting
decision and [PLAN.md](../PLAN.md) for the design log.

## Two ways it runs, one source of truth

The same code serves both. **The backend is a dev tool; production has no
server at all.**

| | Local dev | Published site |
|---|---|---|
| Serves | `uvicorn main:app` on `:8420` | GitHub Pages, static files |
| Data | reads `data/*.parquet` per request | precomputed JSON, built in CI |
| Freshness | live, every request | as of the last deploy (`meta.json`) |
| Secrets | none | none |

`export_static.py` bridges them by **calling the router functions directly**
and writing their return values as JSON. It reimplements nothing —
`positional_strength.py`, `profiles.py`, `pick_value.py`, `pareto.py` and
`routers/*.py` remain the single source of truth for every number that reaches
the browser (the same don't-copy-paste rule `etl_helpers.py` follows).

## Layout

```
backend/            FastAPI app - local dev server + the exporter's source of truth
  data_access.py      parquet readers; reads the published cap tables (fact_team_cap, fact_fantasy_teams)
  positional_strength.py  per-team, per-position rank/gap vs the league
  profiles.py         stance / risk / activity inference + confidence tiers; the age on contract
                      and the league's activity (#999), read by the team profile and by the overview
  pick_value.py       draft-pick valuation off dim_pick_value_curve
  pareto.py           asset valuation + trade asymmetry math
  routers/            teams, assets, positional, trade, contracts, overview
  routers/contracts.py  GM Desk's Contracts page (#868): each team's roster with contract, position
                      group, FA price and due moves, beside its cap and dead money, and each
                      copy's published row of fact_rollover_label (#964: the decision and next
                      season's label and salary) with each team's next cap room less its kept free
                      agents (data_access.next_cap_room_after_kept_free_agents), each team's
                      Fantrax id, and per Minor (or copy on the minor-to-1st list) the career
                      games played, the limit and the games left (#1107, from 02j's newest
                      capture, `minor_games` with `minor_games_as_of`), each copy's `seasons`
                      and `seasons_if_kept` (from dim_contract) and the `positions` with their
                      side (data/contracts.json,
                      written by the exporter)
  routers/overview.py   GM Desk's overview page (#999): per team the cap room of this season and the
                      next, the age, the activity, the season's conference name and the rank at
                      each position on contract players and on all players; the dates of
                      `coming_up` (each Scoring Period's lineup, the season's last results, the
                      keep window's two instants, the next season's first day) and `moves_due`
                      (the contract moves due now, per list), as facts with no sentence; every
                      figure worked out here (data/overview.json, written by the exporter)
frontend/trade.html Single dependency-free page. No build step, no framework.
frontend/index.html The site's main address (#944): no script, no style; it sends the
                    visitor on to app.html, GM Desk's front page.
frontend/desk.js    GM Desk's one banner (#1065) for app.html, contracts.html and review.html:
                      the link "← All leagues" back to the page of the three leagues (#1154,
                      the one PORTAL_URL, same tab, drawn for everyone, above the logo),
                      the logo, the four tabs, Discord sign-in and sign-out, the one client
                      (the backend's address, the publishable key, the session kept for the
                      tab only) and the one read of app.my_teams and app.my_roles, which each
                      page's script then uses. Every value is written as text. It also holds
                      the one order of teams, `Desk.byLeagueOrder` (#1107): the conference,
                      then the team's name, then its key. The front page's block and table and
                      the Contracts page's list use it; Trade-Bud follows (#1108).
frontend/desk.css   The one style sheet of those three pages: the colors, the banner, the link, the tabs.
frontend/logo.webp  The banner's logo, already on main; the exporter and the preview carry it.
frontend/app.html   GM Desk's front page (#999): the league's overview, open to everyone. app.js
  app.js              reads data/overview.json (from routers/overview.py) and draws, with no
                      figure of its own: "Coming up" (the dates, dropped by the reader's own
                      clock, in Eastern days; a commissioner of football also sees the moves
                      due), a panel for the reader (signed out, owns a team, holds a role
                      only, neither), and the league team by team (filters, sortable
                      headings, the rank at each position, the columns' meanings). The
                      roles and teams are those desk.js read. Loads one pinned supabase-js
                      build, desk.js and its own script; its CSP pins network calls to the
                      page itself and the one backend, and it writes nothing.
frontend/contracts.html GM Desk's Contracts page (#868): the picker (with the whole league), the
  contracts.js        window line, the overview, three rows of filters with counts (Decision,
                      Contract, Position) and a search by name, one table of the whole roster
                      that the reader sorts (player, position, age, lineup, contract, seasons,
                      salary) with a row that opens, and dead money by drop; once the deadline
                      has passed, each free agent's published decision and every copy's next
                      season (#964); in the view of one team, under the lists, the panel Where
                      the team stands (#1107): a radar and a table of the team's league rank at
                      each position, from data/overview.json, with a switch between contract
                      players and all players and a list to compare with another team
                      (data/contracts.json, from routers/contracts.py); the owner's teams, the
                      window and the saved choices through the Data API. It writes the owner's
                      choices and the share switch through the Data API, only while a window is
                      open, and nothing else. Same session, same build and same client as the shell
                      (desk.js holds them).
frontend/review.html GM Desk's review queue page (#788): what the pipeline could not link, for a
  review.js           commissioner of football or an app admin, settled with one click each
                      (data/review.json, from routers/review.py; the rows and decisions come
                      through the Data API). The banner shows its tab to those two roles only.
frontend/choices.html The two retired addresses of GM Desk's choices and team pages (#868): no
  team.html           script, no style; each only sends the visitor on to contracts.html.
export_static.py    Renders every GET endpoint to JSON, positional-league.json (all players),
                    positional-league-contract.json (contract players only) and overview.json
                    (the overview page's one file); copies index.html,
                    trade.html, app.html, app.js, desk.js, desk.css, logo.webp, choices.html,
                    contracts.html, contracts.js, review.html, review.js, team.html
_site/              Build output. Gitignored - never committed.
```

## Running it

**Static site (what users get):**

```bash
python mouserat_trade-bud/export_static.py --out mouserat_trade-bud/_site
python -m http.server --directory mouserat_trade-bud/_site 8500
```

Then open <http://127.0.0.1:8500/>. It **must** be served over HTTP — opening
`_site/trade.html` as a `file://` path fails, because the relative `data/`
fetches are blocked.

**Backend dev server** (for changing endpoint logic):

```bash
cd mouserat_trade-bud/backend
uvicorn main:app --port 8420
```

There is no `--reload` in that invocation, so restart it after editing a `.py`.
Note the frontend no longer talks to it — it reads static JSON — so after a
backend change, re-run the exporter to see the effect in the browser.

**Local preview of GM Desk's pages** (for trying a change to a page on reload):

```bash
.venv/Scripts/python.exe mouserat_trade-bud/preview.py
```

Open <http://127.0.0.1:8510/app.html>. A bar headed **Local preview** stands at
the foot of the front page, the Contracts page and the review page, with two
lists. **Team** is Not signed in, No team, or one of the league's teams; **Role**
is No role, Commissioner of football or App admin. Pick another and the page you
are on loads again as that person, at the same address (query and hash kept).
Every pair can be chosen, so a team's owner who is also a commissioner is one
pick away. Not signed in shows what a visitor sees and turns the Role list off.
The page's own sign-in button works too (a team, a commissioner of football, an
app admin, or nobody), and the bar then shows who was chosen.
`--port` and `--data <folder>` change the port and take the `data` folder of a
local export instead of the live site's figures. Stop it with Ctrl+C.

- Pages come from `frontend/` at each request. The backend's address is swapped
  for the preview's own while serving, and the bar's one script tag is added to
  the three pages, so no page file changes and the bar is not on the live site.
- A change of person writes the pretend session where the page keeps its own
  (`sessionStorage`) and reloads. What a page saves stays until the preview
  stops, also across a change of person. A decision of a commissioner who owns
  a team reads "by you" for him, as the page compares the session's id.
- The sign-in is pretend and the backend is the browser tests' two fakes
  (`tests/app_page_contracts.py`, `tests/app_page_review.py`), so what a page
  saves lives until the preview stops and is never sent anywhere.
- It does **not** show real saved choices, test the real sign-in or the real
  rules (`test_migrations_apply.py` holds those), or hold the re-sign window,
  which the contracts fake does not answer. A change that needs a new backend
  number costs more than one of layout, words or order; export the figure
  locally and pass `--data`.
- The review page's rows are made up (the fake's own). Next to the live
  figures, each guess reads "details not published": that is the made-up rows
  meeting the live lookup file, not a fault of the page.
- It listens on 127.0.0.1 only, writes no file, and is not on the exporter's
  list of pages, so it never reaches the site. A second start on a port in use
  stops with a message; pass `--port` to use another.

## Deployment

`.github/workflows/pages.yml` rebuilds and deploys on every push to `main`
touching `data/**.parquet`, `mouserat_trade-bud/**`, or the workflow itself,
plus manual `workflow_dispatch`. A plain checkout is a complete build
environment: no secrets, no database, no scraping.

Because `scripts/run_pipeline.py` already commits refreshed `data/*.parquet`
to `main` on its scheduled run, **the site refreshes on the pipeline's cadence
for free** — no extra scheduling.

Nothing generated is committed. The site is rebuilt from parquet on every
deploy, so it cannot drift from the data the way a checked-in artifact could.

## Things that will bite you

- **NaN is not valid JSON.** These payloads carry real NaNs (a player with no
  contract value). `json.dumps` writes a bare `NaN` literal, which
  `JSON.parse` rejects *wholesale* — one missing value blanks a whole team.
  `_nulls_for_nan()` plus `allow_nan=False` handle it. Validate generated JSON
  the way a browser parses it; Python's `json.load` **accepts** `NaN` and will
  happily pass a file no browser can read.
- **Don't move the exporter's `lru_cache` into `data_access.py`.** It is a
  ~5x speedup that is only safe in a one-shot process. In the long-lived dev
  server it would serve stale data after a pipeline run until restarted.
- **The trade page's data calls go through one function**, `api(path)`, apart
  from `init()`'s read of `meta.json`. Keep it that way.
- **Trade math lives in two places on purpose.** Valuation is Python
  (`pareto.asset_value`, already baked into each asset's `value` field);
  only the ~6-line summation is duplicated in JS as `evaluateTradeLocal()`,
  because it takes live user input. Change one, check the other — the JS
  points at `backend/pareto.py` in a comment.
- **The same-conference rule is checked client-side only** on the static
  site. That is a UX affordance, not a control: the published app is a
  read-only calculator with no writes and no server to defend.

## Privacy

The site is public — this repo is public, so every number it shows is already
published as parquet. Pages changes *discoverability*, not exposure. A
`<meta name="robots" content="noindex">` keeps it out of search results while
staying shareable by link; delete that one line to make it fully public.
