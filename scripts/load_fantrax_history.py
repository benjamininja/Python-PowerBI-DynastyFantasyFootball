"""Load the owner's weekly hand download of the league's transaction history (#761).

The owner downloads two CSV files from the league's Transactions history page
in his own browser (view CLAIM_DROP and view TRADE, team filter on all teams)
into the raw folder. This command reads the newest file of each view, turns
each row into a row of 04t's capture shape, and hands them to 02d's own
parser and ledger build, which write `fact_roster_transactions` (its trade,
claim and drop rows), `fact_trade_log` and `dim_roster_asset` through the
storage seam. It makes no network request.

- A move already on the stored ledger keeps Fantrax's id; a new move gets a
  minted `hand:` id, a hash of what groups it, so the same file loads the
  same way twice.
- A team name resolves through the crosswalk dim_fantasy_team_alias, then
  the current names of dim_fantasy_teams, then a fuzzy guess of 90 or more
  (#770). A name the crosswalk and the current names give two teams, a team
  id no longer held included, resolves to neither: it is listed as
  two_teams, and each row that carries it is left out (#819). Every name not
  resolved by a stored name is listed, once, in
  data/review/review_team_names.csv for the owner: the names that need his
  team id first, the taken guesses last. `scripts/load_team_names.py --apply`
  writes that file into the crosswalk. A team id the owner filled survives a
  later run: it is carried onto its name, or its row kept until the
  crosswalk holds it (#773). `--write` refuses while a name
  resolves only by a guess not yet applied.
- A team or player still unresolved goes to
  data/review/review_txn_history.csv and is left out. A player is never
  guessed.
- Every load is first built in a shadow (the seam's capture mode, into
  data/review/txn_history_shadow/, its pick-review files beside it), and the
  run prints, as counts, how it agrees with the stored tables. The shadow
  holds one unit (#879): the ledger, the trade log and the asset table, and
  the tables that follow them, which 02f, 02e, 02h and 02k build from the
  shadow ledger (Dead Money, the current roster, the cap table, the contract
  lists). The Gates of the fantrax_core Chain then run on those seven tables.
  `--write` writes the store only when the shadow lost no stored ledger move
  or trade-log row and every Gate passes, and then writes all seven, in one
  transaction on Postgres (a refusal, a lost connection or an interrupt
  commits nothing). On the checkout's parquet files (ETL_STORAGE not set) it
  writes them one by one and puts the earlier ones back where one fails, and
  says that this is not the store the Daily Run publishes from. A refusal
  writes nothing. A shadow run reports the same and writes nothing.
- A hand load publishes with the Chain: the seven tables are fantrax_core's,
  so the next Daily Run publishes what `--write` stored on Postgres, as it
  publishes any table of a passing Chain. The load changes no publish rule
  and no Gate. If the Chain is held that day for any reason, the publish step
  reloads all seven tables from the snapshot and the load is gone: read that
  run, and load again. The season hold (ADR-0024, decision 10) is such a
  day: while the saved getTeamRosters reply's season is not the dim_season
  season of the league day, in either direction, `--write` refuses with a
  line that says why and writes nothing. A shadow load is unchanged.
- 02e builds the roster from the newest saved getTeamRosters reply (04r
  saves it, with no sign-in) in the raw folder, whatever its age, and the
  Daily Run moves the stored roster every day. So the load stops, building
  nothing, when that reply is older than the stored roster or there is none
  while the store holds one: run 04r and load again. With no reply and no
  stored roster, in season the load stops, and out of season the roster is
  built from the ledger replay. Every run prints when the reply was read.
- The load also stops, building nothing, when that reply was read before the
  newer download (the time in its name, read as Central, compared with the
  reply's time as two instants; a cut can stand in either download, so the
  reply must be as new as both): a player cut between the two would be charged
  twice, and the way out is the same 04r run. A reply as new as the newer
  download or newer goes on. A name with no time, on either download, cannot be
  compared: one line says so and the load goes on (#968).
- A load starts after that day's Daily Run has ended. The runner takes no lock,
  so a load that overlaps one is not guarded (#968).
- `ledger_captured_at` is the older download's `_hhmm` (the time the owner
  types into the file name from the PC's clock), read as Central time (the
  owner's ruling, #879) and stored in UTC. A download with a date and no time
  sets none: the stored value stays (02e's default), never null.
- A download of every submitted trade, completed or not, has the same columns
  as the right one. The load counts the different minutes of its trades that
  are no later than the newest stored trade and are not stored (a trade left
  out for a name is not counted): every run prints the count, above
  `OLDER_TRADES_MAX` it is a warning and `--write` refuses before the store is
  touched (#1181).
- Output is counts only: no name, scorer, team or pick (#761).

Run from the repo root, against the store (ETL_STORAGE=postgres and
SUPABASE_DB_URL, which -Store gives that one run):
    .\\run.ps1 -Store scripts\\load_fantrax_history.py [--write] [--raw-dir DIR]
"""
import argparse
import contextlib
import csv
import datetime
import hashlib
import importlib
import io
import os
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_checks
import etl_helpers as etl
from etl_helpers import DATA, REVIEW

rt = importlib.import_module("02d_fact_roster_transactions")
dead_money = importlib.import_module("02f_fact_dead_money")
derive = importlib.import_module("02e_fact_fantasy_teams_derive")
team_cap = importlib.import_module("02h_fact_team_cap")
contract_move = importlib.import_module("02k_fact_contract_move")

FILE_LABEL = {"CLAIM_DROP": "Claims+Drops", "TRADE": "Trade"}
HEADER = {"CLAIM_DROP": ["Player", "Team", "Position", "Type", "Team", "Bid", "Date (CST)", "Week"],
          "TRADE": ["Player", "Team", "Position", "From", "To", "Date (CST)", "Week"]}
COLUMNS = {"CLAIM_DROP": ["player", "nfl_team", "position", "type", "team", "bid", "date", "week"],
           "TRADE": ["player", "nfl_team", "position", "from", "to", "date", "week"]}
TYPE_CODE = {"Claim": "CLAIM", "Drop": "DROP"}
SKIPPED_TYPES = frozenset({"Lineup Change"})
DATE_FORMAT = "%a %b %d, %Y, %I:%M%p"
MINTED = "hand:"
PICK = re.compile(r"^(\d{4}) Draft Pick, Round (\d+)(?: Pick (\d+))?(?: \((.*)\))?$")
STAMP = re.compile(r"-(\d{8})(?:_(\d{4}))?\.csv$")
TYPED_TIME = re.compile(r"-(\d{8})_(\d{4})\.csv$")
DOWNLOAD_TZ = "America/Chicago"
SHADOW_DIR = REVIEW / "txn_history_shadow"
REVIEW_PATH = REVIEW / "review_txn_history.csv"
TEAM_REVIEW_PATH = etl.TEAM_NAME_REVIEW_PATH
REVIEW_COLS = ["view", "line", "player", "team", "reason"]
SHADOW_TABLES = ("fact_roster_transactions", "fact_trade_log", "dim_roster_asset")
# The unit (#879), in the order the store takes it: a table before the ones
# that refer to it.
UNIT_TABLES = ("dim_roster_asset", "fact_roster_transactions", "fact_trade_log", "fact_dead_money",
               "fact_fantasy_teams", "fact_team_cap", "fact_contract_move")
# What the Gates on the unit read besides the unit.
GATE_INPUTS = ("dim_fantasy_teams", "dim_contract", "dim_season")
GATE_VIEW = "gate_view"
HEAD_ROWS = etl_checks.head_row_count
# Older trades the store lacks that a load lets through. Not 0: a completed
# download can hold a few, one an earlier load left out for a name that
# resolves now (#1181).
OLDER_TRADES_MAX = 3


# ---- Files ---------------------------------------------------------------------
def newest_file(raw_dir, view: str):
    """The newest download of `view` in `raw_dir`: by the date and `_hhmm` in
    its name, then by file time. None when there is none."""
    files = list(Path(raw_dir).glob(f"Fantrax-Transaction-History-{FILE_LABEL[view]}-*.csv"))

    def order(path):
        return stamp_of(path) or "", path.stat().st_mtime
    return max(files, key=order) if files else None


def stamp_of(path):
    """The `YYYYMMDD_hhmm` a download's name carries, None when it has none."""
    m = STAMP.search(Path(path).name)
    return f"{m.group(1)}_{m.group(2) or '0000'}" if m else None


def unstamped_newer(raw_dir, view: str, chosen) -> int:
    """Downloads of `view` with no stamp in their name, newer on disk than `chosen`."""
    return sum(1 for p in Path(raw_dir).glob(f"Fantrax-Transaction-History-{FILE_LABEL[view]}-*.csv")
               if stamp_of(p) is None and p.stat().st_mtime > Path(chosen).stat().st_mtime)


def read_view(path, view: str) -> pd.DataFrame:
    """One downloaded file as text, its columns named by position (the
    Claims+Drops file has `Team` twice), and `line` its line in the file."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    if not rows or rows[0] != HEADER[view]:
        raise SystemExit(f"[error] {view}: the header is {rows[0] if rows else 'missing'}, "
                         f"expected {HEADER[view]} -- has the download changed shape?")
    frame = pd.DataFrame(rows[1:], columns=COLUMNS[view], dtype=str)
    frame["line"] = range(2, len(frame) + 2)
    return frame


def minute(text):
    """A `Date (CST)` cell as a timestamp, NaT when it does not read."""
    return pd.to_datetime(text, format=DATE_FORMAT, errors="coerce")


# ---- Names -> keys -------------------------------------------------------------
class Names:
    """Team and player lookups from the stored tables. A team name resolves
    through the crosswalk, then the current names, then a fuzzy guess of 90
    or more (#770); every name it cannot take goes on the owner's list."""

    def __init__(self, teams: pd.DataFrame, crosswalk: pd.DataFrame, roster: set,
                 aliases: pd.DataFrame | None = None):
        self.team_key = dict(zip(teams["fantrax_team_id"], teams["team_key"]))
        self.team_name = dict(zip(teams["team_key"], teams["team_name"]))
        # A crosswalk row whose team id dim_fantasy_teams no longer holds is
        # counted. etl.team_names still judges its name ambiguous by it (#819),
        # and it neither resolves nor seeds a guess.
        self.stale_aliases = 0
        if aliases is not None:
            self.stale_aliases = int((~aliases["fantrax_team_id"].isin(set(self.team_key))).sum())
        self.known = etl.team_names(teams, aliases)
        self.resolved = {}      # name_clean -> crosswalk | current | guess
        self.listed = {}        # name_clean -> [name as first seen, rows, TeamMatch]
        self.raw_forms = {}     # name as 02d keys a pick hint -> team_key, for each name resolved
        self.players = {}
        for r in crosswalk.itertuples():
            self.players.setdefault(etl.clean_name_for_match(r.player_name), []).append(r)
        self.roster = roster

    def team(self, name):
        """(team_key, fantrax_team_id), or (None, reason)."""
        clean = etl.clean_team_name(name)
        if not clean:
            return None, "unknown_team"
        if clean in self.known.ambiguous:
            self._list(clean, name, etl.TeamMatch(None, "two_teams", None, None))
            return None, "ambiguous_team"
        team_id, origin = self.known.lookup.get(clean, (None, None))
        if team_id in self.team_key:
            self.resolved[clean] = origin
            self.raw_forms[str(name).strip().lower()] = self.team_key[team_id]
            return self.team_key[team_id], team_id
        match = (self.listed[clean][2] if clean in self.listed
                 else etl.match_team_name(clean, self.known.known))
        self._list(clean, name, match)
        if match.fantrax_team_id in self.team_key:
            self.resolved[clean] = "guess"
            self.raw_forms[str(name).strip().lower()] = self.team_key[match.fantrax_team_id]
            return self.team_key[match.fantrax_team_id], match.fantrax_team_id
        return None, "unknown_team"

    def _list(self, clean, name, match):
        entry = self.listed.setdefault(clean, [str(name).strip(), 0, match])
        entry[1] += 1

    def guessed(self) -> int:
        """Names resolved only by a guess the crosswalk does not hold yet."""
        return sum(1 for how in self.resolved.values() if how == "guess")

    def name_counts(self) -> dict:
        """Distinct names: resolved by the crosswalk, by a current name, by a
        guess, and on the owner's list (two_teams, no_guess, guess_70_89)."""
        how = pd.Series(list(self.resolved.values()), dtype="object").value_counts()
        return {"crosswalk": int(how.get("crosswalk", 0)), "current": int(how.get("current", 0)),
                "guess": int(how.get("guess", 0)),
                "listed": sum(1 for _, _, m in self.listed.values() if m.fantrax_team_id is None)}

    def pick_hints(self) -> dict:
        """The whole of 02d's pick-hint lookup for this load (`hint.strip().lower()`
        -> team_key): every name the crosswalk or a current name resolves, and
        each name as this run saw it and resolved it. It replaces 02d's own
        lookup of current names, so a name this loader holds ambiguous, or
        lists, resolves to no team in 02d either."""
        out = {clean: self.team_key[team_id] for clean, (team_id, _) in self.known.lookup.items()
               if team_id in self.team_key}
        out.update(self.raw_forms)
        return out

    def review_frame(self) -> pd.DataFrame:
        """The owner's list: one row per distinct name not resolved by a stored
        name. The rows that need him come first, the taken guesses last."""
        rows = []
        for clean, (raw, n, m) in self.listed.items():
            guess_key = self.team_key.get(m.best_guess)
            rows.append({"name": raw, "rows": n, "reason": m.reason,
                         "best_guess_team_key": guess_key,
                         "best_guess_team_name": self.team_name.get(guess_key),
                         "best_guess_score": m.score,
                         "fantrax_team_id": m.fantrax_team_id})
        frame = pd.DataFrame(rows, columns=etl.TEAM_NAME_REVIEW_COLS)
        order = {r: i for i, r in enumerate(etl.TEAM_NAME_REASONS)}
        frame["_order"] = frame["reason"].map(order)
        frame = frame.sort_values(["_order", "rows", "name"], ascending=[True, False, True], kind="stable")
        frame["best_guess_score"] = frame["best_guess_score"].astype("Int64")
        return frame.drop(columns="_order").reset_index(drop=True)

    def player(self, name, nfl_team, position, team_key):
        """(scorer_id, None) for exactly one crosswalk row of this name, else
        (None, reason). The position, the fantasy team's Roster State and
        then the NFL team (last: the crosswalk's copy of it can be stale)
        narrow several rows, each only where it leaves one."""
        cands = self.players.get(etl.clean_name_for_match(name), [])
        positions = set(re.split(r"[,/ ]+", str(position).strip())) - {""}
        narrowing = (lambda c: bool(positions & set(re.split(r"[,/ ]+", str(c.position_raw)))),
                     lambda c: (team_key, c.scorer_id) in self.roster,
                     lambda c: c.nfl_team == nfl_team)
        for keep in narrowing:
            if len(cands) <= 1:
                break
            narrowed = [c for c in cands if keep(c)]
            cands = narrowed or cands
        if len(cands) == 1:
            return cands[0].scorer_id, None
        return None, "unknown_player" if not cands else "ambiguous_player"


# ---- Ids -----------------------------------------------------------------------
def mint(*parts) -> str:
    """A minted transaction id: the same parts give the same id."""
    return MINTED + hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:12]


def stored_ids(ledger, trade_log) -> tuple:
    """The ids the stored tables already give moves: (event type, scorer,
    team, minute) -> id from the ledger (a trade by its `trade` row), and
    (year, round, pick, from, to, minute) -> id for a pick leg."""
    moves = {}
    if ledger is not None:
        rows = ledger[ledger["event_type"].isin((rt.CLAIM_EVENT, rt.DROP_EVENT, rt.TRADE_IN))]
        for r in rows.itertuples():
            moves[(r.event_type, r.scorer_id, r.team_key, pd.Timestamp(r.event_date).floor("min"))] = r.transaction_id
    picks = {}
    if trade_log is not None:
        for r in trade_log[trade_log["asset_kind"] == "pick"].itertuples():
            pick = 0 if pd.isna(r.pick_in_round) else int(r.pick_in_round)
            picks[(int(r.draft_year), int(r.draft_round), pick, r.team_key_from, r.team_key_to,
                   pd.Timestamp(r.event_date).floor("min"))] = r.transaction_id
    return moves, picks


def older_trades(minutes, trade_log) -> int:
    """How many different minutes of `minutes` are no later than the newest
    `event_date` of `trade_log` (floored to the minute) and are not in it. A
    download of every submitted trade, completed or not, holds many; a
    completed one holds a few at most (#1181). No log, or an empty one, gives 0.
    It takes minutes, not rows, so the upload script can call it too."""
    if trade_log is None or trade_log.empty:
        return 0
    stored = pd.to_datetime(trade_log["event_date"]).dt.floor("min")
    newest, held = stored.max(), set(stored)
    return len({m for m in minutes if m <= newest and m not in held})


# ---- Rows of 04t's shape -------------------------------------------------------
def _cell(key, **kw):
    return {"key": key, **kw}


def claim_drop_rows(frame, names: Names, moves: dict, review: list, counts: dict) -> list:
    """Claims+Drops rows -> 04t rows. A claim and the drops of its team in the
    same minute share one minted id: the file does not pair them."""
    rows, minute_of = [], {}
    for r in frame.itertuples():
        if r.type in SKIPPED_TYPES:
            counts["skipped_type"] = counts.get("skipped_type", 0) + 1
            continue
        code = TYPE_CODE.get(r.type)
        (team_key, team_id), at = names.team(r.team), minute(r.date)
        reason = ("unknown_type" if code is None else team_id if team_key is None
                  else "bad_date" if pd.isna(at) else None)
        sid = None
        if reason is None:
            sid, reason = names.player(r.player, r.nfl_team, r.position, team_key)
        if reason is not None:
            review.append(("CLAIM_DROP", r.line, r.player, r.team, reason))
            continue
        event = rt.CLAIM_EVENT if code == "CLAIM" else rt.DROP_EVENT
        known = moves.get((event, sid, team_key, at))
        counts["reused" if known else "minted"] = counts.get("reused" if known else "minted", 0) + 1
        cells = [_cell("team", teamId=team_id), _cell("date", content=r.date),
                 _cell("week", content=r.week)]
        if code == "CLAIM":
            cells.append(_cell("bid", content=r.bid))
        rows.append({"txSetId": known or mint("claim_drop", at.isoformat(), team_key),
                     "transactionCode": code, "scorer": {"scorerId": sid}, "cells": cells})
        minute_of[(team_key, at)] = minute_of.get((team_key, at), []) + [code]
    # A drop whose team made another claim or drop in the same minute: the
    # file cannot say which claim it went with.
    counts["unsure_pairing"] = sum(codes.count("DROP") for codes in minute_of.values()
                                   if "CLAIM" in codes and len(codes) > 2)
    return rows


def _components(legs: list) -> list:
    """Legs of one minute -> a group number each: legs whose teams connect."""
    parent = {}

    def find(t):
        parent.setdefault(t, t)
        while parent[t] != t:
            t = parent[t]
        return t
    for leg in legs:
        parent[find(leg["from"])] = find(leg["to"])
    return [find(leg["from"]) for leg in legs]


def trade_rows(frame, names: Names, moves: dict, picks: dict, review: list, counts: dict,
               left_picks: list | None = None, minutes: list | None = None) -> list:
    """Trade rows -> 04t rows. The file has no trade id: legs of one minute
    whose teams connect are one trade. A trade the store already holds keeps
    its id; legs one minute groups but the store holds under several ids keep
    theirs, and a leg among them the store lacks is counted as ungroupable.
    A pick's owner hint is a team name too, so it is looked up (and listed)
    like the others. `left_picks` gets the (year, round) of each pick leg
    left out. `minutes` gets the minute of each leg kept."""
    legs = []
    for r in frame.itertuples():
        (from_key, from_id), (to_key, to_id), at = names.team(r[4]), names.team(r.to), minute(r.date)
        reason = (from_id if from_key is None else to_id if to_key is None
                  else "bad_date" if pd.isna(at) else None)
        pick = PICK.match(r.player.strip())
        if pick and pick.group(4):
            names.team(pick.group(4))
        sid = None
        if reason is None and pick is None:
            sid, reason = names.player(r.player, r.nfl_team, r.position, from_key)
        if reason is not None:
            review.append(("TRADE", r.line, r.player if pick is None else "", r[4], reason))
            if pick and left_picks is not None:
                left_picks.append((int(pick.group(1)), int(pick.group(2))))
            continue
        leg = {"row": r, "from": from_key, "to": to_key, "from_id": from_id, "to_id": to_id,
               "at": at, "sid": sid, "pick": pick.groups() if pick else None}
        if pick:
            year, rnd, slot, _ = leg["pick"]
            leg["known"] = picks.get((int(year), int(rnd), int(slot or 0), from_key, to_key, at))
        else:
            leg["known"] = moves.get((rt.TRADE_IN, sid, to_key, at))
        legs.append(leg)
        if minutes is not None:
            minutes.append(at)

    by_minute = {}
    for leg in legs:
        by_minute.setdefault(leg["at"], []).append(leg)
    for at, group in by_minute.items():
        roots = _components(group)
        for comp in set(roots):
            trade = [leg for leg, root in zip(group, roots) if root == comp]
            known = sorted({leg["known"] for leg in trade if leg["known"]})
            teams = sorted({t for leg in trade for t in (leg["from"], leg["to"])})
            fallback = known[0] if len(known) == 1 else mint("trade", at.isoformat(), *teams)
            for leg in trade:
                if leg["known"] is None and len(known) > 1:
                    counts["ungroupable_legs"] = counts.get("ungroupable_legs", 0) + 1
                leg["id"] = leg["known"] or fallback
                counts["reused" if leg["known"] else "minted"] = (
                    counts.get("reused" if leg["known"] else "minted", 0) + 1)

    rows = []
    for leg in legs:
        r = leg["row"]
        row = {"txSetId": leg["id"], "transactionCode": None,
               "scorer": {"scorerId": leg["sid"]} if leg["sid"] else None,
               "cells": [_cell("from", teamId=leg["from_id"]), _cell("to", teamId=leg["to_id"]),
                         _cell("date", content=r.date), _cell("week", content=r.week)]}
        if leg["pick"]:
            year, rnd, slot, owner = leg["pick"]
            info = f"Round <b>{rnd}</b>" + (f" Pick <b>{slot}</b>" if slot else "")
            row["draftPickDisplayParts"] = {"year": f"<b>{year}</b>",
                                            "roundInfo": info + (f" ({owner})" if owner else "")}
        rows.append(row)
    return rows


# ---- Agreement with the store --------------------------------------------------
def move_keys(ledger) -> set:
    """The stored trade / claim / drop moves, as (event type, scorer, team, minute)."""
    if ledger is None:
        return set()
    rows = ledger[ledger["event_type"].isin((rt.CLAIM_EVENT, rt.DROP_EVENT, rt.TRADE_IN))]
    return {(r.event_type, r.scorer_id, r.team_key, pd.Timestamp(r.event_date).floor("min"))
            for r in rows.itertuples()}


def agreement(before, after, key: list, ignore=()) -> dict:
    """Rows of `after` against `before` on `key`: same, changed, new, gone."""
    if before is None:
        return {"same": 0, "changed": 0, "new": len(after), "gone": 0}
    cols = [c for c in after.columns if c not in key and c not in ignore and c in before.columns]
    merged = before.merge(after, on=key, how="outer", suffixes=("_b", "_a"), indicator=True)
    both = merged[merged["_merge"] == "both"]
    differs = pd.Series(False, index=both.index)
    for c in cols:
        b, a = both[f"{c}_b"], both[f"{c}_a"]
        differs |= ~((b == a).fillna(False) | (b.isna() & a.isna()))
    return {"same": int((~differs).sum()), "changed": int(differs.sum()),
            "new": int((merged["_merge"] == "right_only").sum()),
            "gone": int((merged["_merge"] == "left_only").sum())}


def _read(name):
    return etl.read_table(name) if etl.table_exists(name) else None


def owner_filled(names: Names) -> pd.DataFrame:
    """The rows of the list already on disk with a team id the owner filled
    (#773): every filled row but a taken guess the loader filled itself, by
    the test `load_team_names.py --apply` uses. Keyed by the clean name; a
    name the owner gave two team ids keeps a row per id (#779). A list that
    lacks a column stops the run before the file is rewritten."""
    if not TEAM_REVIEW_PATH.exists():
        return pd.DataFrame(columns=etl.TEAM_NAME_REVIEW_COLS)
    old = pd.read_csv(TEAM_REVIEW_PATH, dtype=str)
    missing = [c for c in etl.TEAM_NAME_REVIEW_COLS if c not in old.columns]
    if missing:
        raise SystemExit(f"[error] {TEAM_REVIEW_PATH.name} lacks column(s) {missing} -- the file was "
                         f"left as it is; put the column(s) back and run again")
    old = old[etl.TEAM_NAME_REVIEW_COLS].copy()
    old["fantrax_team_id"] = old["fantrax_team_id"].fillna("").str.strip()
    id_of = {key: team_id for team_id, key in names.team_key.items()}
    guess = (old["reason"] == "guess_90") & (old["best_guess_team_key"].map(id_of) == old["fantrax_team_id"])
    old = old[(old["fantrax_team_id"] != "") & ~guess]
    old.index = old["name"].map(etl.clean_team_name)
    old = old[old.index != ""]
    return old[~old.assign(clean=old.index).duplicated(["clean", "fantrax_team_id"])]


def team_names_review(names: Names) -> None:
    """Write the owner's list of team names (#770) and print its counts.
    The file is rebuilt on every run. A team id the owner filled is carried
    onto its name while the name is still listed, and its row is kept while
    the crosswalk does not hold it yet (#773). A name the owner gave two team
    ids keeps every row he filled in place of its listed row, so `--apply`
    refuses the pair (#779). A run with nothing to list or keep removes it."""
    filled = owner_filled(names)
    frame = names.review_frame()
    two_ids = set(filled.index[filled.index.duplicated()])
    frame = frame[~frame["name"].map(etl.clean_team_name).isin(two_ids)].reset_index(drop=True)
    clean = frame["name"].map(etl.clean_team_name)
    carry = clean.isin(filled.index)
    conflict = filled.index.isin(two_ids)
    frame.loc[carry, "fantrax_team_id"] = clean[carry].map(filled.loc[~conflict, "fantrax_team_id"])
    held = {name: team_id for name, (team_id, _) in names.known.lookup.items()}
    stored = filled.index.map(lambda name: held.get(name)).to_numpy() == filled["fantrax_team_id"].to_numpy()
    keep = filled[conflict | (~filled.index.isin(set(clean)) & ~stored)]
    why = {"given two team ids": int(keep.index.isin(two_ids).sum()),
           "still ambiguous in the crosswalk": int((~keep.index.isin(two_ids)
                                                    & keep.index.isin(names.known.ambiguous)).sum())}
    why["not yet in the crosswalk"] = len(keep) - sum(why.values())
    blank = frame["fantrax_team_id"].fillna("").astype(str).str.strip() == ""
    need = int(((frame["reason"] != "guess_90") & blank).sum())
    owner_ids = int(((frame["reason"] != "guess_90") & ~blank).sum())
    if len(keep):
        keep = keep.assign(rows=pd.to_numeric(keep["rows"], errors="coerce").astype("Int64"),
                           best_guess_score=pd.to_numeric(keep["best_guess_score"],
                                                          errors="coerce").astype("Int64"))
        frame = pd.concat([frame, keep.reset_index(drop=True)], ignore_index=True)
    counts = names.name_counts()
    print(f"[info] team names: {counts['crosswalk']} resolved by the crosswalk, {counts['current']} "
          f"by a current name, {counts['guess']} taken by a guess of {etl.TEAM_NAME_TAKE} or more, "
          f"{counts['listed']} on the owner's list")
    if names.stale_aliases:
        print(f"[warn] {names.stale_aliases} crosswalk row(s) name a team id dim_fantasy_teams no "
              f"longer holds -- they resolve nothing, and a name one of them gives another team "
              f"stays on the owner's list")
    if len(filled):
        print(f"[info] {TEAM_REVIEW_PATH.name}: {int(carry.sum())} team id(s) the owner filled carried "
              f"onto the new list, {len(keep)} kept until the crosswalk holds them"
              + "".join(f", {n} {reason}" for reason, n in why.items() if n))
    if not len(frame):
        TEAM_REVIEW_PATH.unlink(missing_ok=True)
        return
    TEAM_REVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(TEAM_REVIEW_PATH, index=False)
    listed = frame.iloc[:len(frame) - len(keep)]
    by_reason = listed["reason"].value_counts().to_dict()
    print(f"[warn] {TEAM_REVIEW_PATH.name}: {need} name(s) need the owner's team id, {owner_ids} "
          f"filled by him, {len(listed) - need - owner_ids} taken guess(es) are only for him to look "
          f"over {by_reason}")


def pick_gaps(shadow_dir, left_picks: list) -> dict:
    """The picks the shadow build left with an owner Fantrax does not report,
    split by whether a pick leg left out of the load has the same draft year
    and round (and so may explain the gap)."""
    path = Path(shadow_dir) / rt.PICK_OWNER_REVIEW_PATH.name
    if not path.exists():
        return {"explained": 0, "not_explained": 0}
    gaps = pd.read_csv(path, dtype=str)
    year_round = {}
    for name in ("fact_draft_pick", "fact_draft_pick_future"):
        frame = _read(name)
        if frame is not None:
            year_round.update({ref: (int(str(season)[:4]), int(rnd)) for ref, season, rnd in
                               zip(frame["pick_ref"], frame["draft_season"], frame["round"])})
    left = set(left_picks)
    explained = int(gaps["pick_ref"].map(lambda ref: year_round.get(ref) in left).sum())
    return {"explained": explained, "not_explained": len(gaps) - explained}


# ---- The unit: the ledger and the tables that follow it (#879) -----------------
class UnitRefused(Exception):
    """The tables that follow the ledger could not be built; the text names the
    step and the kind of error, never a value."""


def download_stamp(paths: dict, newer: bool = False):
    """The older (or, with `newer`, the newer) download's `YYYYMMDD_hhmm`, the
    time the owner types into the name from the PC's clock, read as Central
    time (the owner's ruling, #879) and returned in UTC. None when a download's
    name carries no time (a date alone is no time)."""
    typed = [TYPED_TIME.search(Path(path).name) for path in paths.values()]
    if not typed or None in typed:
        return None
    pick = max if newer else min
    at = datetime.datetime.strptime(pick(f"{m.group(1)}_{m.group(2)}" for m in typed), "%Y%m%d_%H%M")
    return (pd.Timestamp(at).tz_localize(DOWNLOAD_TZ, ambiguous=True, nonexistent="shift_forward")
            .tz_convert("UTC"))


def ledger_stamp(paths: dict):
    """When the ledger was captured: the older download's time (`download_stamp`).
    None when a download's name carries no time: 02e then keeps the newest value
    the store holds, so a load never blanks the ledger's age. The ledger is
    complete only as of the older download."""
    return download_stamp(paths)


def roster_reply_at(raw_dir):
    """When the newest saved getTeamRosters reply in `raw_dir` was read (what
    02e builds the roster from), None when there is none."""
    newest = derive.rs.newest_reply(raw_dir)
    return None if newest is None else newest[2]


def season_hold_now(raw_dir) -> str | None:
    """The season hold's line (ADR-0024, decision 10) when the saved
    getTeamRosters reply is of a season that is not the dim_season season of
    the league day, in either direction; None when they agree or no reply is
    saved. The Daily Run puts the fantrax_core tables back to the snapshot on a
    held day, so a load written then is undone by the next run."""
    newest = derive.rs.newest_reply(raw_dir)
    if newest is None:
        return None
    spans = etl.season_spans(etl.read_table("dim_season"))
    return etl_checks.season_hold(newest[3], etl.league_date(), spans)


RUN_04R = (".\\run.ps1 -Store notebooks\\04r_fantrax_roster_state.py (a public call, no sign-in; "
           "without -Store it rewrites the checkout's data/ files), into the raw folder this load "
           "reads (04r saves to data/raw, so leave --raw-dir off), and load again")


def check_roster_reply(raw_dir) -> None:
    """02e builds the roster from the newest saved reply whatever its age, and
    since #926 the Daily Run moves the stored roster every day, so a reply on
    this PC older than the stored roster (or none at all) would put an old
    roster, and the contract lists built on it, over a newer one. Refuse
    that: nothing is built."""
    stored = _read("fact_fantasy_teams")
    stored_at = pd.NaT if stored is None else stored["roster_captured_at"].max()
    if pd.isna(stored_at):
        return
    reply_at = roster_reply_at(raw_dir)
    if reply_at is None or reply_at < stored_at:
        held = "none" if reply_at is None else f"read {reply_at.isoformat()}"
        raise UnitRefused(f"02e: the saved getTeamRosters reply in the raw folder is {held}, older than "
                          f"the roster in the store (read {stored_at.isoformat()}); run 04r with "
                          f"{RUN_04R}")


def check_download_time(raw_dir, newest_at) -> None:
    """A player cut between the saved roster reply and a download is still on
    the reply's roster, so the unit would charge his salary and his Dead Money
    both (F14, #968). The cut can stand in either download (one holds the
    claims and drops, the other the trades), so a reply is safe only when it is
    as new as both: refuse one read before the newer download (`newest_at`, its
    name's time, both as instants in UTC), and nothing is built. A reply as new
    or newer goes on (a cut made after the downloads is missing from the ledger
    until the next load). A name with no time on either download (`newest_at`
    None) cannot be compared: one line says so and the load goes on. With no
    saved reply there is nothing to compare. The name's time has a minute's
    resolution, so a reply read within the download's own minute passes."""
    reply_at = roster_reply_at(raw_dir)
    if reply_at is None:
        return
    if newest_at is None:
        print("[info] a download's name holds no time, so the saved getTeamRosters reply's age cannot "
              "be compared with the downloads'; going on without that check")
        return
    if reply_at < newest_at:
        raise UnitRefused(f"02e: the saved getTeamRosters reply in the raw folder was read "
                          f"{reply_at.isoformat()}, before the newer download ({newest_at.isoformat()}, "
                          f"the time in its name read as Central): a player cut between the two would "
                          f"be charged twice; run 04r with {RUN_04R}")


def build_unit(raw_dir, ledger_at, newest_at) -> dict:
    """02f, 02e, 02h and 02k, in that order, through their own `main`, inside
    capture mode: each reads the shadow ledger and what the one before wrote.
    Returns each table's row count. Their own output holds team keys, so it is
    held back; the loader prints counts. `ledger_at` None leaves 02e's own
    default (the newest stored value when the raw folder holds no capture).
    `newest_at` is the newer download's time, which the saved reply must be as
    new as (F14)."""
    check_roster_reply(raw_dir)
    check_download_time(raw_dir, newest_at)
    steps = (("02f", lambda: dead_money.main()),
             ("02e", lambda: derive.main(["--raw-dir", str(raw_dir)], ledger_at=ledger_at)),
             ("02h", lambda: team_cap.main(["--raw-dir", str(raw_dir)])),
             ("02k", lambda: contract_move.main()))
    for name, step in steps:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                step()
        except FileNotFoundError as exc:
            if name == "02e" and "getTeamRosters" in str(exc):
                raise UnitRefused("02e: no saved getTeamRosters reply in the raw folder during the "
                                  "season -- 04r saves one (a public call, no sign-in)") from None
            raise UnitRefused(f"{name}: {type(exc).__name__}") from None
        except Exception as exc:
            raise UnitRefused(f"{name}: {type(exc).__name__}") from None
    return {name: len(etl.read_table(name)) for name in UNIT_TABLES[3:]}


def gate_unit(shadow_dir) -> list:
    """The fantrax_core Gates, unchanged, on the seven tables of the unit as the
    shadow holds them. `run_suite` reads a folder, so the shadow's tables, the
    stored ones the shadow left alone and what the Gates read beside them are
    put in `gate_view` first. Returns one (check, table, findings) per Gate
    that failed; a Gate that could not run counts as failed with 0 findings."""
    view = Path(shadow_dir) / GATE_VIEW
    shutil.rmtree(view, ignore_errors=True)
    view.mkdir(parents=True)
    stored = {}
    for name in UNIT_TABLES + GATE_INPUTS:
        held = etl.captured_path(name, shadow_dir)
        if held.exists() and name in UNIT_TABLES:
            shutil.copy(held, view / held.name)
        elif etl.table_exists(name):
            stored[name] = etl.read_table(name)
    with etl.capturing(view):
        for name, frame in stored.items():
            etl.write_table(name, frame)
    suite = etl_checks.run_suite(UNIT_TABLES, data_dir=view, head_rows=HEAD_ROWS)
    return [(r.check, r.table, len(r.detail.split("; ")) if r.ran and r.detail else 0)
            for r in suite if r.tier == "gate" and not r.ok]


def write_unit(shadow_dir) -> int:
    """Write the shadow's tables to the store, all or none. A table the shadow
    did not write is the store's already. Returns how many were written.

    On Postgres, the one transaction of `load_published` (the one the publish
    step reloads a held Chain with): the foreign keys are deferred, the tables
    replace what they hold, and a refusal, a lost connection or an interrupt
    commits nothing; the same transaction locks the roster table and refuses
    when the stored roster was read after the one the unit was built from
    (a Daily Run that committed a newer one since the check of `build_unit`).
    On the checkout's parquet files (the seam has no write of
    several tables at once, `write_tables_once` being a first fill): each table
    is written in the order of UNIT_TABLES, and where one write fails, even by
    an interrupt, the earlier ones are put back."""
    names = [n for n in UNIT_TABLES if etl.captured_path(n, shadow_dir).exists()]
    backend = etl._backend()
    if backend is not None:
        url = os.environ.get(backend.URL_ENV)
        if not url:
            raise SystemExit(f"[error] --write: {backend.URL_ENV} is not set; nothing written to the store")
        frames = {name: etl.read_captured(name, shadow_dir) for name in names}
        built = (frames["fact_fantasy_teams"]["roster_captured_at"].max()
                 if "fact_fantasy_teams" in frames else pd.NaT)
        try:
            loaded = backend.load_published(url, frames, replace=True,
                                            built_roster_at=None if pd.isna(built) else built)
        except Exception as exc:
            raise SystemExit(f"[error] --write: the database load failed ({backend.describe(exc)}); "
                             f"nothing written to the store") from None
        if loaded.problems:
            raise SystemExit(f"[error] --write: the database refused the unit "
                             f"({len(loaded.problems)} problem(s); {backend.scrub(loaded.problems[0])}); "
                             f"nothing written to the store")
        return len(names)
    before = {name: _read(name) for name in UNIT_TABLES}
    done = []
    for name in names:
        try:
            etl.write_table(name, etl.read_captured(name, shadow_dir))
            done.append(name)
        except BaseException as exc:
            stuck = []
            for back in reversed(done + [name]):
                try:
                    old = before[back]
                    etl.write_table(back, old if old is not None else etl.empty_frame(etl._table_entry(back)))
                except Exception:
                    stuck.append(back)
            if not isinstance(exc, Exception):
                raise
            raise SystemExit(f"[error] --write: {name} was refused ({type(exc).__name__}); "
                             f"{len(done) + 1 - len(stuck)} table(s) put back"
                             + (f", {len(stuck)} could not be: {stuck}" if stuck else
                                "; the store is as it was"))
    return len(done)


def copy_review_files(shadow_dir) -> None:
    """The pick-review files a written load leaves where 02d leaves them."""
    for path in (rt.PICK_REVIEW_PATH, rt.PICK_OWNER_REVIEW_PATH):
        held = Path(shadow_dir) / path.name
        if held.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(held, path)
        else:
            path.unlink(missing_ok=True)


# ---- Run -----------------------------------------------------------------------
def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Load the hand-downloaded transaction history.")
    parser.add_argument("--raw-dir", type=Path, default=DATA / "raw",
                        help="folder holding the two downloads (default: data/raw)")
    parser.add_argument("--write", action="store_true",
                        help="write the store; without it the load is a shadow")
    parser.add_argument("--shadow-dir", type=Path, default=SHADOW_DIR,
                        help="where a shadow load writes its tables")
    return parser.parse_args(argv)


def main(argv=None) -> dict:
    args = parse_args(argv)
    paths = {view: newest_file(args.raw_dir, view) for view in FILE_LABEL}
    missing = [view for view, path in paths.items() if path is None]
    if missing:
        raise SystemExit(f"[error] no download of view(s) {missing} in the raw folder "
                         f"(Fantrax-Transaction-History-<view>-*.csv)")
    frames = {view: read_view(path, view) for view, path in paths.items()}
    print(f"[info] read {len(frames['CLAIM_DROP'])} Claims+Drops row(s) (download "
          f"{stamp_of(paths['CLAIM_DROP']) or 'with no stamp'}) and {len(frames['TRADE'])} Trade "
          f"row(s) (download {stamp_of(paths['TRADE']) or 'with no stamp'})")
    for view, path in paths.items():
        later = unstamped_newer(args.raw_dir, view, path)
        if later:
            print(f"[warn] {later} {view} download(s) with no `_hhmm` stamp in the name are newer "
                  f"on disk than the one read -- rename it with its stamp if it is this week's")

    lk = rt.load_lookups()
    state = _read("fact_roster_state")
    roster = set() if state is None else set(zip(state["team_key"], state["scorer_id"]))
    names = Names(etl.read_table("dim_fantasy_teams"), etl.read_table("dim_fantrax_crosswalk"), roster,
                  aliases=_read(etl.TEAM_ALIAS_TABLE))
    ledger, trade_log = _read("fact_roster_transactions"), _read("fact_trade_log")
    moves, picks = stored_ids(ledger, trade_log)

    review, counts, left_picks, trade_minutes = [], {}, [], []
    rows = (trade_rows(frames["TRADE"], names, moves, picks, review, counts, left_picks, trade_minutes)
            + claim_drop_rows(frames["CLAIM_DROP"], names, moves, review, counts))
    older = older_trades(trade_minutes, trade_log)
    too_old = older > OLDER_TRADES_MAX
    print(f"[warn] {older} trade(s) are older than the newest stored one and are not in the store "
          f"(the limit is {OLDER_TRADES_MAX}); is this the download with completed trades only?"
          if too_old else
          f"[info] {older} trade(s) are older than the newest stored one and are not in the store "
          f"(the limit is {OLDER_TRADES_MAX})")
    team_names_review(names)
    lk = lk._replace(name_lut=names.pick_hints())
    if review:
        REVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(review, columns=REVIEW_COLS).to_csv(REVIEW_PATH, index=False)
        by_reason = pd.Series([r[-1] for r in review]).value_counts().to_dict()
        print(f"[warn] {len(review)} row(s) name a team or player the stored tables cannot "
              f"name exactly ({by_reason}) -- left out, listed in {REVIEW_PATH.name}")
    elif REVIEW_PATH.exists():
        REVIEW_PATH.unlink()
    print(f"[info] ids: {counts.get('reused', 0)} move(s) keep the stored id, "
          f"{counts.get('minted', 0)} get a minted {MINTED} id; "
          f"{counts.get('skipped_type', 0)} lineup row(s) skipped")
    print("[info] not in the download, left blank or minted, never guessed: Fantrax's "
          "transaction id on a new move; the claim/drop pairing inside a minute "
          f"({counts.get('unsure_pairing', 0)} drop(s) share a minute with more than one move "
          f"of their team); a trade's grouping beyond its minute "
          f"({counts.get('ungroupable_legs', 0)} leg(s) the store holds apart)")

    trade_parsed, legs, stats = rt.parse_txn_rows(rows, lk.team_lut, lk.gsis_lut)
    rt.check_periods(legs, lk, quiet=True)
    loaded = {(l["kind"], l["scorer_id"], l["team_to"], pd.Timestamp(l["event_dt"]).floor("min"))
              for l in legs}
    store_only = move_keys(ledger) - loaded
    if store_only:
        by_type = pd.Series([k[0] for k in store_only]).value_counts().to_dict()
        by_season = (pd.Series([rt._season_id_for(k[3], lk.spans) for k in store_only], dtype="object")
                     .fillna("no season").value_counts().to_dict())
        print(f"[warn] {len(store_only)} stored move(s) are not in the download {by_type}; "
              f"by season {by_season}")
    startup = (ledger[ledger["event_type"] == rt.EVENT_TYPE] if ledger is not None
               else pd.DataFrame(columns=rt.LEDGER_COLS))

    def build(review_dir=None):
        slotted, future, ref2aid = rt.pick_assets()
        rt.post_moves(rows, trade_parsed, legs, stats, lk, slotted, future, ref2aid, startup,
                      quiet=True, review_dir=review_dir)
        return _read("fact_roster_transactions"), _read("fact_trade_log")

    # Every load is built in the shadow first, its pick-review files beside
    # it; `--write` then writes the store only when nothing stored is lost.
    args.shadow_dir.mkdir(parents=True, exist_ok=True)
    for name in UNIT_TABLES:
        etl.captured_path(name, args.shadow_dir).unlink(missing_ok=True)
    unit, refused = {}, None
    with etl.capturing(args.shadow_dir):
        new_ledger, new_log = build(review_dir=args.shadow_dir)
        try:
            unit = build_unit(args.raw_dir, ledger_stamp(paths), download_stamp(paths, newer=True))
        except UnitRefused as exc:
            refused = str(exc)
    failed = [] if refused else gate_unit(args.shadow_dir)

    reply_at = roster_reply_at(args.raw_dir)
    result = {"store_only": len(store_only), "review": len(review), "older_trades": older, **counts,
              "team_names": names.name_counts(),
              "pick_gaps": pick_gaps(args.shadow_dir, left_picks),
              "unit": unit, "unit_refused": refused, "roster_reply_at": reply_at,
              "gates_failed": [{"check": c, "table": t, "findings": n} for c, t, n in failed]}
    is_move = lambda f: None if f is None else f[f["event_type"].isin(rt.TXN_EVENT_TYPES)]
    if new_ledger is not None:
        result["ledger"] = agreement(is_move(ledger), is_move(new_ledger), rt.LEDGER_KEY, ("event_seq",))
    if new_log is not None:
        result["trade_log"] = agreement(trade_log, new_log, ["transaction_id", "asset_id"])
    if any(result["pick_gaps"].values()):
        print(f"[info] picks whose last owner Fantrax does not report: {result['pick_gaps']} "
              f"(explained = a left-out pick leg of the same draft year and round)")
    print(f"[ok] built in the shadow ({args.shadow_dir.name}); against the stored tables: "
          f"ledger moves {result.get('ledger')}, trade log {result.get('trade_log')}")
    print(f"[info] the roster is built from the saved getTeamRosters reply read "
          f"{'at ' + reply_at.isoformat() if reply_at is not None else 'never (none saved: the ledger replay)'}; "
          f"the ledger stamp is {ledger_stamp(paths) or 'not set by this load (the stored one stays)'}")
    if refused:
        print(f"[warn] the tables that follow the ledger were not built: {refused}")
    else:
        print(f"[ok] the tables that follow the ledger, built in the shadow: rows {unit}; "
              f"{len(failed)} fantrax_core Gate(s) failed on the seven tables of the unit")
    for check, table, findings in failed:
        print(f"[error] Gate {check} on {table}: {findings} message(s)")
    if args.write:
        if too_old:
            raise SystemExit(f"[error] --write: {older} trade(s) are older than the newest stored one and "
                             f"are not in the store (the limit is {OLDER_TRADES_MAX}); is this the download "
                             f"with completed trades only? Nothing written to the store")
        hold = season_hold_now(args.raw_dir)
        if hold:
            raise SystemExit(f"[error] --write: {hold} (ADR-0024, decision 10); the next Daily Run would put "
                             f"the tables back to the snapshot. Nothing written to the store; load again "
                             f"from the first day the two seasons agree")
        if names.guessed():
            raise SystemExit(f"[error] --write: {names.guessed()} team name(s) resolve only by a "
                             f"guess not yet applied -- run load_team_names.py --apply on "
                             f"{etl.TEAM_NAME_REVIEW_PATH.name} first; nothing written to the store")
        lost = {name: result[name]["gone"] for name in ("ledger", "trade_log")
                if result.get(name, {}).get("gone")}
        if lost or store_only:
            raise SystemExit(f"[error] --write would delete stored rows ({lost or 'ledger moves'}); "
                             f"nothing written to the store")
        if refused:
            raise SystemExit(f"[error] --write: {refused}; nothing written to the store")
        if failed:
            raise SystemExit(f"[error] --write: {len(failed)} fantrax_core Gate(s) failed on the "
                             f"shadow result ({', '.join(f'{c} {t}' for c, t, _ in failed)}); "
                             f"nothing written to the store")
        written = write_unit(args.shadow_dir)
        try:
            copy_review_files(args.shadow_dir)
        except OSError as exc:
            print(f"[warn] the tables are written, but the pick-review files could not be copied "
                  f"({type(exc).__name__}; is one open in another program?) -- copy them from the "
                  f"shadow folder by hand")
        if etl._backend() is None:
            print(f"[warn] written to the checkout's data/ files: {written} table(s), the Gates passed "
                  f"in the shadow. ETL_STORAGE is not postgres, so this is NOT the store the Daily Run "
                  f"publishes from; run it again with .\\run.ps1 -Store scripts\\load_fantrax_history.py "
                  f"--write")
        else:
            print(f"[ok] written to the Postgres store: {written} table(s) in one transaction, the Gates "
                  f"passed in the shadow. The next Daily Run publishes them with the fantrax_core Chain, "
                  f"unless that Chain is held that day (then the publish step reloads the seven tables "
                  f"from the snapshot and the load is gone: read that run, and load again)")
    return result


if __name__ == "__main__":
    main()
