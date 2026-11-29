"""Seed and apply the team-name crosswalk dim_fantasy_team_alias (#770).

Teams change their names often. A source that names a team only by its name
(the owner's hand download of the transaction history, a pick's owner hint)
resolves it through this crosswalk first, then the current names of
dim_fantasy_teams. This command is the only writer of the crosswalk.

The crosswalk holds one row per name and team (#819). A name it holds for two
teams never resolves on its own: each ledger row that carries it goes to the
owner's list as two_teams.

- With no argument, the seed: every pair of name and team id the stored
  tables give that the crosswalk does not hold yet. These are the current
  names of dim_fantasy_teams, and the names the 04t capture in the raw folder
  gives beside a teamId, when a capture is there. A seed row is `decision
  seed`. A stored row is never changed or removed, so a name a source gives
  to a second team gains a second row. The output counts the names the
  crosswalk then holds for two teams.
- `--apply`: the owner's list, data/review/review_team_names.csv, as the
  loader wrote it and the owner filled it. Each row with a team id is
  written: `guess` for a taken guess left as the loader filled it, else
  `owner`. An id not in dim_fantasy_teams, a name the file gives two ids, or
  a name etl.team_names holds ambiguous (the crosswalk and the current names
  give it two teams) is refused and counted: a team id answers a name, so it
  cannot settle a name two teams carried. An answer
  for a name whose one stored row is `owner` or `guess` replaces that row; an
  answer that gives a `seed` name another team is a second row. A blank row
  writes nothing.

Output is counts only: no team name or id. No network request.

Run from the repo root:
    .venv/Scripts/python.exe scripts/load_team_names.py
    .venv/Scripts/python.exe scripts/load_team_names.py --apply
"""
import argparse
import glob
import importlib
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_helpers as etl

rt = importlib.import_module("02d_fact_roster_transactions")

TABLE = etl.TEAM_ALIAS_TABLE
COLUMNS = ["name_clean", "fantrax_team_id", "decision", "score", "source", "recorded_at"]
TEAM_CELLS = ("team", "from", "to")
REVIEW_PATH = etl.TEAM_NAME_REVIEW_PATH
SEED_SOURCES = ("dim_fantasy_teams", "txn_capture")


def stored() -> pd.DataFrame:
    """The crosswalk as stored, or no rows."""
    if etl.table_exists(TABLE):
        return etl.read_table(TABLE)
    return pd.DataFrame(columns=COLUMNS)


def capture_pairs() -> tuple[list, int]:
    """(name, teamId) of every team cell of the 04t capture(s) that carries
    both, and the number of capture files read."""
    files = sorted(glob.glob(rt.TXN_GLOB))
    pairs = []
    for path in files:
        for row in rt.rows_from_pages(json.loads(Path(path).read_text(encoding="utf-8"))):
            for cell in row.get("cells") or []:
                if (cell.get("key") in TEAM_CELLS and cell.get("teamId")
                        and isinstance(cell.get("content"), str)):
                    pairs.append((cell["content"], cell["teamId"]))
    return pairs, len(files)


def _frame(rows: list) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=COLUMNS)
    frame["score"] = frame["score"].astype("Int64")
    frame["recorded_at"] = pd.to_datetime(frame["recorded_at"], utc=True)
    return frame


def two_team_names(pairs) -> int:
    """The names that (name_clean, fantrax_team_id) `pairs` give to more than one team."""
    teams_of = {}
    for name, team_id in pairs:
        teams_of.setdefault(name, set()).add(team_id)
    return sum(1 for found in teams_of.values() if len(found) > 1)


def seed_rows(teams: pd.DataFrame, held: pd.DataFrame, capture: list, now) -> tuple:
    """(the new seed rows, counts): every pair of name and team the sources give
    that `held` does not hold yet (#819). A stored row is never changed. The
    current names come first, so a pair both sources give is recorded as from
    dim_fantasy_teams. `two_teams` counts the names held for two teams after the
    write, a row of any team id included."""
    sources = [(etl.clean_team_name(n), t, SEED_SOURCES[0])
               for n, t in zip(teams["team_name"], teams["fantrax_team_id"])]
    sources += [(etl.clean_team_name(n), t, SEED_SOURCES[1]) for n, t in capture]
    valid = set(teams["fantrax_team_id"])
    counts = {"unknown_id": 0, "stored": 0}
    source = {}
    for name, team_id, src in sources:
        if not name:
            continue
        if team_id not in valid:
            counts["unknown_id"] += 1
            continue
        source.setdefault((name, team_id), src)
    have = set(zip(held["name_clean"], held["fantrax_team_id"]))
    rows = []
    for (name, team_id), src in sorted(source.items()):
        if (name, team_id) in have:
            counts["stored"] += 1
        else:
            rows.append((name, team_id, "seed", None, src, now))
    counts["new"] = len(rows)
    counts["two_teams"] = two_team_names(have | set(source))
    return _frame(rows), counts


def apply_rows(review: pd.DataFrame, teams: pd.DataFrame, held: pd.DataFrame, now) -> tuple:
    """(the rows the owner's list writes, counts). Each name answered is written
    whole, for `replace_partition` on `name_clean`: its stored `seed` row of
    another team where one is kept, then the answer (#819)."""
    missing = [c for c in etl.TEAM_NAME_REVIEW_COLS if c not in review.columns]
    if missing:
        raise SystemExit(f"[error] {REVIEW_PATH.name} lacks the column(s) {missing} -- "
                         f"run the loader again to rebuild it")
    key_of = dict(zip(teams["team_key"], teams["fantrax_team_id"]))
    valid = set(teams["fantrax_team_id"])
    review = review.assign(fantrax_team_id=review["fantrax_team_id"].fillna("").astype(str).str.strip(),
                           name_clean=review["name"].map(etl.clean_team_name))
    filled = review[(review["fantrax_team_id"] != "") & (review["name_clean"] != "")]
    counts = {"blank": len(review) - len(filled), "unknown_id": 0, "two_ids": 0, "two_teams": 0,
              "unchanged": 0, "replaced": 0, "added": 0, "guess": 0, "owner": 0}
    two_ids = set(filled.groupby("name_clean")["fantrax_team_id"].nunique().loc[lambda s: s > 1].index)
    ambiguous = etl.team_names(teams, held).ambiguous
    have = {}
    for r in held[COLUMNS].itertuples(index=False):
        have.setdefault(r.name_clean, []).append(tuple(r))
    rows, done = [], set()
    for r in filled.itertuples():
        if r.name_clean in two_ids:
            counts["two_ids"] += 1
            continue
        if r.name_clean in ambiguous:
            counts["two_teams"] += 1
            continue
        stored_rows = have.get(r.name_clean, [])
        if r.fantrax_team_id not in valid:
            counts["unknown_id"] += 1
            continue
        if r.name_clean in done:
            continue
        done.add(r.name_clean)
        guess = r.reason == "guess_90" and key_of.get(r.best_guess_team_key) == r.fantrax_team_id
        decision = "guess" if guess else "owner"
        before = stored_rows[0] if stored_rows else None
        if before is not None and before[1:3] == (r.fantrax_team_id, decision):
            counts["unchanged"] += 1
            continue
        kept = [before] if before is not None and before[2] == "seed" and before[1] != r.fantrax_team_id else []
        if kept:
            counts["added"] += 1
        elif before is not None:
            counts["replaced"] += 1
        counts[decision] += 1
        score = (int(float(r.best_guess_score))
                 if guess and pd.notna(pd.to_numeric(r.best_guess_score, errors="coerce")) else None)
        rows += kept + [(r.name_clean, r.fantrax_team_id, decision, score, "review_file", now)]
    return _frame(rows), counts


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Seed the team-name crosswalk, or apply the owner's list.")
    parser.add_argument("--apply", action="store_true",
                        help=f"write the owner's filled {REVIEW_PATH.name} into the crosswalk")
    return parser.parse_args(argv)


def main(argv=None) -> dict:
    args = parse_args(argv)
    teams = etl.read_table("dim_fantasy_teams")
    held = stored()
    now = pd.Timestamp.now(tz="UTC")
    if args.apply:
        if not REVIEW_PATH.exists():
            raise SystemExit(f"[error] no {REVIEW_PATH.name} to apply -- the loader writes it")
        rows, counts = apply_rows(pd.read_csv(REVIEW_PATH, dtype=str), teams, held, now)
        print(f"[info] {REVIEW_PATH.name}: {counts['owner']} owner row(s) and {counts['guess']} "
              f"guess row(s) to write ({counts['replaced']} replace a stored row, {counts['added']} "
              f"give a seed name a second team), {counts['unchanged']} already stored, "
              f"{counts['blank']} blank")
        if counts["unknown_id"] or counts["two_ids"] or counts["two_teams"]:
            print(f"[warn] refused: {counts['unknown_id']} row(s) whose team id is not in "
                  f"dim_fantasy_teams, {counts['two_ids']} row(s) of a name given two team ids, "
                  f"{counts['two_teams']} row(s) of a name held for two teams")
        write = {"mode": "replace_partition", "keys": ["name_clean"]}
    else:
        capture, files = capture_pairs()
        if not files:
            print("[info] no 04t capture in the raw folder -- seeding from the current names only")
        rows, counts = seed_rows(teams, held, capture, now)
        print(f"[info] seed: {len(teams)} current name(s), {len(capture)} capture team cell(s) "
              f"from {files} file(s); {counts['new']} new row(s), {counts['stored']} pair(s) already stored, "
              f"{counts['unknown_id']} cell(s) with a team id not in dim_fantasy_teams; "
              f"{counts['two_teams']} name(s) held for two teams")
        if counts["two_teams"]:
            print(f"[warn] {counts['two_teams']} name(s) held for two teams -- each ledger row that "
                  f"carries one goes to the owner's list; post this count on #819 for the planner "
                  f"(a store for the owner's answer per row)")
        write = {"mode": "upsert"}
    if len(rows):
        total = etl.write_table(TABLE, rows, **write)
        print(f"[ok] {TABLE}: {len(rows)} row(s) written, {total} in all")
    else:
        print(f"[ok] {TABLE}: nothing to write")
    return counts


if __name__ == "__main__":
    main()
