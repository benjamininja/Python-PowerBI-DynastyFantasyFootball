# RESUME — facts that still wait for a home

Cut on 2026-12-24 from 2,311 lines, on Ben's ask of that evening (#884
issuecomment-8045269933). What stood here was history of October 2026, or stands
elsewhere now. The inventory, line by line and with the old standing rules,
is #633 issuecomment-8043960992. The last long version is at commit
`0dc27c9`.

Each fact below was read again in the code at `7986a71` on 2026-12-24. Part 3
of #633 moves it to its home, then removes this file.

1. **A test can write into the real `data/`.** `write_table` builds its path
   from `CFG.data_dir`, so a test that patches only a module's `*_PATH` still
   writes there. Patch `CFG.data_dir`, and check `git status data/` after a
   test run. The guard in `tests/conftest.py` covers the database only.
   Home: `CONTRIBUTING.md`, tests.
2. **`nbconvert --execute --inplace` rewrites a notebook's metadata** (run
   timestamps, cell ids). To rerun one without that, pass `--output-dir`
   outside the repo and `--output`. Home: `notebooks/README.md`.
3. **An agent never enables auto-merge on a PR.** No rule text says so; it
   stands only as a deny rule in the settings files. Home: `GOAL-RUN.md`,
   "Never".
4. **`scripts/check_pii.py` raises on a file outside the repo** (line 106). A
   draft is copied inside it, scanned, then removed. Better fixed than
   written down: dff-planner rules. Home if not fixed: `CONTRIBUTING.md`.
5. **A file can show ` M` with an empty `git diff` on Windows**
   (`core.autocrlf=true`, no `.gitattributes`). It holds no change: leave it
   out, and `git add` clears the flag. Home: `CONTRIBUTING.md`.
6. **Open, no ticket, etl lane.** In `02d`, `_KIND_ORDER` puts a drop before a
   claim at the same timestamp. A claim and a drop of one copy by one team in
   the same minute then give a false `no_stint` drop and a stint left open.
   No such pair was in the published ledger when it was counted.
7. **A stray copy in `data/raw/` stops `02d`.** It reads every file that
   matches `fantrax_txn_history_*.json`, and a backup copy fails the ledger
   key check. Home: `data-model.md`, or where part 2 of #633 moves it.
8. **Open, no ticket, etl lane.** `run_pipeline.py` does not check the names
   given to `--steps`. A mistyped name, or a comma list PowerShell split,
   runs no step and raises no error.
