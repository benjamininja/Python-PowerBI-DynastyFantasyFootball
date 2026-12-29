# `mouserat_trade-bud/` — trade tool standards

Dynasty trade-diagnostic app, published to GitHub Pages as **fully static
JSON with no backend** ([ADR-0012](../docs/adr/0012-static-export-for-trade-bud.md),
[subfolder README](README.md)). The FastAPI app under
`backend/` is a **local dev server only** — production has no server, no
database, no secrets. The owners' app is the one exception
(`frontend/app.html` and `app.js`;
[ADR-0025](../docs/adr/0025-owner-write-path-contract-choices.md),
[ADR-0026](../docs/adr/0026-app-roles-commissioner-actions-and-phases.md)): a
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
