"""The moves between two saved rosters (#551, brief 2).

The daily capture keeps where every player stands: on a team, or in the free
agency of his Conference (`ops.fact_roster_capture`, brief 3). Two captures
compared give the moves between them, in the shape `fact_roster_transactions`
holds them (`02d`): `claim`, `drop`, and for a trade a `trade_away` row on the
team the player left and a `trade` row on the team he joined, under one
`transaction_id`.

- Players are compared inside a Conference only: `(conference, scorer_id)`.
- Team to free agency is a `drop`; free agency to team is a `claim`; team to
  another team of the Conference is a trade, marked `inferred`.
- A player on no roster is a drop only when his `pool_status` is `FA`. Any
  other status means the two replies disagree: no move is written, he is
  counted as held, and the place he is compared with at the next capture stays
  his last settled one (`DiffResult.settled` keeps that row).
- A trade read on a contract `dim_contract` marks guaranteed is `unsettled`:
  nothing may charge Dead Money on it until a download or a commissioner
  settles it. The list is passed in (`guaranteed_contract_ids`), never typed.
- A drop or a trade whose two captures lie in two seasons (the `season_id` of
  the row it leaves differs from the new capture's) is `unsettled` too: its
  day is only known to lie between them, so it charges no Dead Money before a
  download gives its day. A claim is never marked for it. `counts` holds these
  apart from the trades on a guaranteed contract. A capture's `season_id` is the
  `dim_season` season of its `capture_date` (ADR-0024, point 1; brief 3 sets it).
- `no_stint` (`02d`'s mark on a drop by a team whose join the ledger lacks) is
  not set here: it needs the ledger, which the shadow never reads. It is the
  switch's to set, and `contract_source` here is `roster_state` or empty.
- Contract and salary come from the place left for a drop and a trade, and
  from the new capture for a claim.
- A claim and a drop pair (`paired_with`) only for a team with exactly one of
  each between the two captures.
- The claim type and the bid are empty (`02d` leaves both null where they
  cannot be told). `source` is `diff`.
- `transaction_id` is `diff:` and a hash of the new capture's instant, the
  team, the player and the direction: the same two inputs give the same ids.
  `capture_from` and `capture_to` are the two instants a move lies between.

The rows are not the whole ledger. They lack `asset_id`, `event_seq`,
`contract_year`, `status`, `gsis_id`, `draft_round`, `pick_in_round` and
`pick_overall` (`02d`'s `LEDGER_COLS`): the caller fills them (the asset bridge,
the sequence, dim_contract's year), and a replay of these rows by
`etl_cap.open_stints` needs `event_seq` first. They add `conference`, `mark`,
`unsettled`, `paired_with`, `capture_from` and `capture_to`.

Pure functions: frames in, a `DiffResult` out. Nothing here reads or writes a
table, a file or the network.
"""
from __future__ import annotations

import hashlib
from typing import NamedTuple

import pandas as pd

CAPTURE_COLS = ["captured_at", "capture_date", "season_id", "conference", "scorer_id",
                "team_key", "roster_slot", "salary", "contract_id", "pool_status"]
KEY = ["conference", "scorer_id"]

CLAIM_EVENT = "claim"
DROP_EVENT = "drop"
TRADE_AWAY = "trade_away"
TRADE_IN = "trade"
_EVENT_ORDER = {CLAIM_EVENT: 0, DROP_EVENT: 1, TRADE_AWAY: 2, TRADE_IN: 3}

SOURCE = "diff"
ID_PREFIX = "diff:"
MARK_INFERRED = "inferred"
POOL_FREE_AGENT = "FA"
FROM_CAPTURE = "roster_state"

MOVE_COLS = ["transaction_id", "season_id", "conference", "event_type", "team_key",
             "scorer_id", "event_date", "period", "contract_id", "contract_value",
             "contract_source", "source", "claim_method", "claim_bid", "mark",
             "unsettled", "paired_with", "capture_from", "capture_to"]


class DiffResult(NamedTuple):
    moves: pd.DataFrame     # MOVE_COLS, one row per ledger row
    held: pd.DataFrame      # capture rows on no roster that the pool still lists as taken
    settled: pd.DataFrame   # CAPTURE_COLS: the places to compare the next capture with
    counts: dict            # claim, drop, trade (moves, not rows), unsettled, paired, held, missing, seeded


def guaranteed_contract_ids(contracts: pd.DataFrame) -> frozenset:
    """The `contract_id`s dim_contract marks guaranteed (Dead Money applies on a drop)."""
    return frozenset(contracts.loc[contracts["guaranteed"].astype(bool), "contract_id"])


def _empty(value) -> bool:
    return value is None or bool(pd.isna(value)) or str(value).strip() == ""


def _is_free_agent(status) -> bool:
    return not _empty(status) and str(status).strip().upper() == POOL_FREE_AGENT


def _instant(value) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    return stamp.tz_localize("UTC") if stamp.tzinfo is None else stamp.tz_convert("UTC")


def move_id(capture_to, team_key, scorer_id, direction: str) -> str:
    """`diff:` and a hash of the new capture's instant, the team, the player and
    the direction (`claim`, `drop` or `trade`)."""
    text = "|".join([_instant(capture_to).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                     str(team_key), str(scorer_id), direction])
    return ID_PREFIX + hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]


def _rows(frame: pd.DataFrame, name: str) -> list:
    """A capture frame -> its rows as dicts, sorted by key, with an empty
    `team_key` as None. Names the fault, never a row value."""
    absent = [c for c in CAPTURE_COLS if c not in frame.columns]
    if absent:
        raise ValueError(f"{name} lacks column(s) {absent}")
    repeats = int(frame.duplicated(KEY).sum())
    if repeats:
        raise ValueError(f"{name} holds {repeats} repeated (conference, scorer_id) key(s)")
    rows = frame[CAPTURE_COLS].sort_values(KEY, kind="stable").to_dict("records")
    for row in rows:
        row["team_key"] = None if _empty(row["team_key"]) else row["team_key"]
    return rows


def _move_row(txn_id, event_type, team_key, held_on, new, from_instant, mark=None,
              unsettled=False) -> dict:
    """One ledger row. `held_on` is the capture row the contract and salary are
    read from; `new` the new capture's row."""
    contract_id = pd.NA if _empty(held_on["contract_id"]) else held_on["contract_id"]
    salary = held_on["salary"]
    return {
        "transaction_id": txn_id,
        "season_id": new["season_id"],
        "conference": new["conference"],
        "event_type": event_type,
        "team_key": team_key,
        "scorer_id": new["scorer_id"],
        "event_date": pd.Timestamp(new["capture_date"]).normalize(),
        "period": pd.NA,
        "contract_id": contract_id,
        "contract_value": float("nan") if _empty(salary) else float(salary),
        "contract_source": pd.NA if contract_id is pd.NA else FROM_CAPTURE,
        "source": SOURCE,
        "claim_method": pd.NA,
        "claim_bid": float("nan"),
        "mark": mark if mark is not None else pd.NA,
        "unsettled": unsettled,
        "paired_with": pd.NA,
        "capture_from": _instant(from_instant),
        "capture_to": _instant(new["captured_at"]),
    }


def _pair(moves: list) -> int:
    """Set `paired_with` on the claim and the drop of each team that has exactly
    one of each, and only when both lie between the same two captures (a drop
    of a player held over an earlier capture lies in a longer interval than a
    claim of a player who was free at it). Returns the number of pairs."""
    by_team = {}
    for m in moves:
        if m["event_type"] in (CLAIM_EVENT, DROP_EVENT):
            by_team.setdefault(m["team_key"], {CLAIM_EVENT: [], DROP_EVENT: []})[m["event_type"]].append(m)
    pairs = 0
    for kinds in by_team.values():
        if len(kinds[CLAIM_EVENT]) == 1 and len(kinds[DROP_EVENT]) == 1:
            claim, drop = kinds[CLAIM_EVENT][0], kinds[DROP_EVENT][0]
            if (claim["capture_from"], claim["capture_to"]) != (drop["capture_from"], drop["capture_to"]):
                continue
            claim["paired_with"], drop["paired_with"] = drop["transaction_id"], claim["transaction_id"]
            pairs += 1
    return pairs


def _frame(moves: list) -> pd.DataFrame:
    out = pd.DataFrame(moves, columns=MOVE_COLS)
    out["event_date"] = pd.to_datetime(out["event_date"])
    out["period"] = out["period"].astype("Int64")
    out["contract_value"] = out["contract_value"].astype("float64")
    out["claim_method"] = out["claim_method"].astype("string")
    out["claim_bid"] = out["claim_bid"].astype("float64")
    out["unsettled"] = out["unsettled"].astype("bool")
    out["capture_from"] = pd.to_datetime(out["capture_from"], utc=True)
    out["capture_to"] = pd.to_datetime(out["capture_to"], utc=True)
    order = out["event_type"].map(_EVENT_ORDER)
    return (out.assign(_order=order).sort_values(["transaction_id", "_order", "team_key"], kind="stable")
            .drop(columns="_order").reset_index(drop=True))


def diff_captures(settled: pd.DataFrame, capture: pd.DataFrame, guaranteed_ids) -> DiffResult:
    """The moves between the last settled places and a new capture.

    `settled` and `capture` hold the columns of `ops.fact_roster_capture`
    (`CAPTURE_COLS`), one row per `(conference, scorer_id)`; an empty
    `team_key` is the free agency of the Conference. `guaranteed_ids` is
    `guaranteed_contract_ids(dim_contract)`.

    A player with no row in `settled` stood in the free agency of his Conference
    (the capture keeps rows for rostered and just-dropped players only). An
    empty `settled` is a first capture: it seeds the places and writes no move.
    A player `settled` holds on a team and the capture lacks is carried forward
    and counted as missing: no move can be read. One `settled` holds in free
    agency and the capture lacks still stands there, so his row takes this
    capture's instant: a claim at the next capture lies between the two.

    Raises `ValueError`, naming the fault and a count and never a row value,
    for: a capture with no rows or with more than one instant; a capture
    earlier than the newest instant `settled` holds; a non-empty `settled`
    whose Conferences are not those of the capture; a `settled` row with no
    team and a pool status other than `FA` (the raw capture of a held player is
    not a settled place: pass `DiffResult.settled`)."""
    guaranteed = frozenset(guaranteed_ids)
    old_rows = _rows(settled, "settled") if settled is not None and len(settled) else []
    new_rows = _rows(capture, "capture")
    if not new_rows:
        raise ValueError("capture holds no rows")
    instants = {_instant(r["captured_at"]) for r in new_rows}
    if len(instants) != 1:
        raise ValueError(f"capture holds {len(instants)} distinct captured_at instants, expected 1")
    stray = sum(r["team_key"] is None and not _is_free_agent(r["pool_status"]) for r in old_rows)
    if stray:
        raise ValueError(f"settled holds {stray} row(s) with no team and a pool status "
                         f"other than {POOL_FREE_AGENT}: a held player's row is not a settled place")
    if old_rows:
        only_settled = {r["conference"] for r in old_rows} - {r["conference"] for r in new_rows}
        only_capture = {r["conference"] for r in new_rows} - {r["conference"] for r in old_rows}
        if only_settled or only_capture:
            raise ValueError(f"settled and capture hold different Conferences: {len(only_settled)} "
                             f"only in settled, {len(only_capture)} only in capture")
    seeded = not old_rows
    old = {(r["conference"], r["scorer_id"]): r for r in old_rows}
    prev_instant = max((r["captured_at"] for r in old_rows), key=_instant) if old_rows else None
    if prev_instant is not None and next(iter(instants)) < _instant(prev_instant):
        raise ValueError("capture is earlier than the newest instant settled holds")

    moves, held, kept = [], [], {}
    n_guaranteed = n_season = 0
    for new in new_rows:
        key = (new["conference"], new["scorer_id"])
        was = old.get(key)
        left = None if was is None else was["team_key"]      # the team he stood on, or None: free agency
        if new["team_key"] is None and not _is_free_agent(new["pool_status"]):
            held.append(new)
            if was is not None:
                kept[key] = was
            continue
        kept[key] = new
        if seeded or left == new["team_key"]:
            continue
        from_instant = prev_instant if was is None else was["captured_at"]
        if left is None:
            txn = move_id(new["captured_at"], new["team_key"], new["scorer_id"], CLAIM_EVENT)
            moves.append(_move_row(txn, CLAIM_EVENT, new["team_key"], new, new, from_instant))
            continue
        across = (not _empty(was["season_id"]) and not _empty(new["season_id"])
                  and was["season_id"] != new["season_id"])
        if new["team_key"] is None:
            txn = move_id(new["captured_at"], left, new["scorer_id"], DROP_EVENT)
            moves.append(_move_row(txn, DROP_EVENT, left, was, new, from_instant, unsettled=across))
            n_season += across
        else:
            txn = move_id(new["captured_at"], new["team_key"], new["scorer_id"], TRADE_IN)
            guarded = not _empty(was["contract_id"]) and was["contract_id"] in guaranteed
            for event_type, team in ((TRADE_AWAY, left), (TRADE_IN, new["team_key"])):
                moves.append(_move_row(txn, event_type, team, was, new, from_instant,
                                       mark=MARK_INFERRED, unsettled=guarded or across))
            n_guaranteed += guarded
            n_season += across

    new_keys = {(r["conference"], r["scorer_id"]) for r in new_rows}
    missing = 0
    for key, was in old.items():
        if key not in new_keys:
            if was["team_key"] is None:
                kept[key] = {**was, "captured_at": new_rows[0]["captured_at"],
                             "capture_date": new_rows[0]["capture_date"],
                             "season_id": new_rows[0]["season_id"]}
            else:
                kept[key] = was
                missing += 1

    pairs = _pair(moves)
    out = _frame(moves)
    ledger_rows = out["event_type"]
    counts = {"claim": int((ledger_rows == CLAIM_EVENT).sum()),
              "drop": int((ledger_rows == DROP_EVENT).sum()),
              "trade": int((ledger_rows == TRADE_IN).sum()),
              "unsettled": int(((ledger_rows != TRADE_AWAY) & out["unsettled"]).sum()),
              "unsettled_guaranteed": n_guaranteed, "unsettled_season": n_season,
              "paired": pairs, "held": len(held), "missing": missing,
              "seeded": len(new_rows) - len(held) if seeded else 0}
    places = pd.DataFrame([kept[k] for k in sorted(kept)], columns=CAPTURE_COLS)
    return DiffResult(out, pd.DataFrame(held, columns=CAPTURE_COLS), places, counts)
