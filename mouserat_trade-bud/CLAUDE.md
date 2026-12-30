# `mouserat_trade-bud/` — trade tool standards

Dynasty trade-diagnostic app, published to GitHub Pages as **fully static
JSON with no backend** ([ADR-0012](../docs/adr/0012-static-export-for-trade-bud.md),
[subfolder README](README.md)). The FastAPI app under
`backend/` is a **local dev server only** — production has no server, no
database, no secrets. The owners' app, GM Desk, is the one exception
(`app.html`, `contracts.html` and `review.html` in `frontend/`;
[ADR-0025](../docs/adr/0025-owner-write-path-contract-choices.md),
[ADR-0026](../docs/adr/0026-app-roles-commissioner-actions-and-phases.md)):
its pages reach the `app` schema through the Supabase Data API, holding the
publishable key and no other. `app.html` is open to everyone and writes
nothing; `contracts.html` and `review.html` need a sign-in, and they write.
Production still has no server of its own and no secret.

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
- **The app's pages** share one script: `desk.js` alone holds the banner, the
  sign-in with Discord through Supabase Auth, the session (kept for the tab
  only) and the one client. The pages load one pinned `supabase-js` build with
  an integrity hash, their content security policy names the one backend, every
  value is written as text, and they read no Discord id. Row-level security is
  the boundary, never the page. `tests/test_desk_banner.py`,
  `tests/test_app_page.py`, `tests/test_contracts_page.py` and
  `tests/test_review_page.py` hold these. `app.html` is the site's front page,
  and a sign-in made on any page comes back to it; `index.html` only sends the
  visitor on to it. The Contracts page (#868) takes its rosters, prices and cap
  figures from `routers/contracts.py` through `data/contracts.json`.
- **A page change is looked at as each role before its merge** (the owner,
  2026-12-30, #1164). It holds for `app.html`, `contracts.html`,
  `review.html`, their scripts and `desk.css`. The look is in the local preview
  (`preview.py`), as a visitor, as an owner and as a commissioner, also as
  the app admin where the change touches what that role sees, and as a
  commissioner who owns a team once the preview offers one. The manager's
  re-proof on the PR lists each role it looked at, and the merge question
  names the roles for the owner to try. The preview's sign-in and saved
  data are pretend, so it proves no rule of the database.
- **The preview shows figures that are not live yet** with a short script
  outside the repository: the whole export that `--data` takes needs
  `fastapi`, which the owner's `.venv` does not have. It runs the branch's
  own router function on the published tables, with `fastapi` stubbed, and
  serves that one file beside the live site's others: the recipe for
  `overview.json` is on
  [#999](https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/issues/999#issuecomment-8186958132),
  and `contracts.json` goes the same way with `routers.contracts`. The
  preview's keep window is always open; for a passed one such a script
  replaces `windows` of `tests/app_page_contracts.py` with one that returns
  `windows("passed")`, before the preview starts, which then still puts the
  published season on it. No file of the repository changes for either.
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
