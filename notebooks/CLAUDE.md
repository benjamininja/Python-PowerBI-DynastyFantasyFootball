# `notebooks/` & `scripts/` — Python / ETL standards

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
