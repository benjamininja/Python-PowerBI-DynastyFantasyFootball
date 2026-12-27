"""The figures of GM Desk's team page (#867): per team, its cap for this season
and the next, and every dead money charge with its reason.

The ETL computes every figure once and publishes it (ADR-0016's #97 amendment):
fact_team_cap holds the two seasons per team, fact_dead_money one row per drop and
season charged. This router reads and joins them and does no cap math; the page
prints what it is given. The file also carries `dead_money_as_of` (#927): the day the Dead
Money is from, as da.dead_money_as_of() works it out, for the line the page shows beside it.
Computed here and only exported (ADR-0012)."""

from __future__ import annotations

import pandas as pd
from fastapi import APIRouter

import data_access as da

router = APIRouter(prefix="/team", tags=["team"])

SEASON_FIELDS = ("original_cap", "reinvestment_cap", "charged_salary", "ir_salary",
                 "minors_salary", "dead_money", "cap_room")
ASSUMED_SOURCE = "default"


def _text(value) -> str | None:
    return None if pd.isna(value) else str(value)


def _number(value) -> float | None:
    return None if pd.isna(value) else float(value)


def _instant(value) -> str | None:
    return None if pd.isna(value) else pd.Timestamp(value).isoformat()


def _day(value) -> str | None:
    """The ledger's drop_date is a naive timestamp: the page shows its calendar day
    as written, never shifted by a time zone."""
    return None if pd.isna(value) else pd.Timestamp(value).date().isoformat()


def _names()-> tuple[pd.DataFrame, pd.Series]:
    """The player dimension by gsis_id, and the crosswalk's name by scorer_id: the
    fallback for a drop whose player the dimension does not hold."""
    players = da.read_parquet("dim_nfl_players")[["gsis_id", "display_name", "position"]]
    players = players.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    crosswalk = da.read_parquet("dim_fantrax_crosswalk")[["scorer_id", "player_name"]]
    crosswalk = crosswalk.dropna(subset=["scorer_id", "player_name"]).drop_duplicates("scorer_id")
    return players, crosswalk.set_index("scorer_id")["player_name"]


def _seasons(cap: pd.DataFrame) -> list[dict]:
    rows = cap.sort_values("is_current_season", ascending=False)
    return [{"season_id": str(r.season_id), "is_current_season": bool(r.is_current_season),
             **{field: _number(getattr(r, field)) for field in SEASON_FIELDS}}
            for r in rows.itertuples(index=False)]


def _drops(dead: pd.DataFrame, players: pd.DataFrame, by_scorer: pd.Series) -> list[dict]:
    out = []
    for (_, scorer_id), group in dead.groupby(["transaction_id", "scorer_id"], sort=False):
        first = group.iloc[0]
        known = pd.notna(first["gsis_id"]) and first["gsis_id"] in players.index
        name = _text(players.at[first["gsis_id"], "display_name"]) if known else None
        if name is None:
            name = _text(by_scorer.get(str(scorer_id)))
        charges = group.sort_values("season_id")
        out.append({
            "scorer_id": str(scorer_id),
            "name": name,
            "position": _text(players.at[first["gsis_id"], "position"]) if known else None,
            "drop_date": _day(first["drop_date"]),
            "contract_id": _text(first["contract_id"]),
            "contract_value": _number(first["contract_value"]),
            "assumed": first["contract_source"] == ASSUMED_SOURCE,
            "charges": [{"season_id": str(c.season_id), "cap_hit_pct": _number(c.cap_hit_pct),
                         "dead_money": _number(c.dead_money)} for c in charges.itertuples(index=False)],
        })
    return sorted(out, key=lambda d: (d["drop_date"] or "", d["scorer_id"]))


def _charged(dead: pd.DataFrame, team_key: str, cap: pd.DataFrame) -> pd.DataFrame:
    """The team's charges of the seasons fact_team_cap holds for it, and no other:
    the list and the columns above it are the same two seasons, whatever the date
    (#907 is the backlog item for past seasons). A drop with no charge left has no
    row here, so it is not listed."""
    seasons = set(cap["season_id"])
    return dead[(dead["team_key"] == team_key) & dead["season_id"].isin(seasons)]


@router.get("/cap")
def cap() -> dict:
    teams = da.read_parquet("dim_fantasy_teams")[["team_key", "team_name"]]
    cap_rows = da.read_parquet("fact_team_cap")
    dead = da.read_parquet("fact_dead_money")
    players, by_scorer = _names()

    out = []
    for team_key, team_name in sorted(zip(teams["team_key"], teams["team_name"])):
        mine = cap_rows[cap_rows["team_key"] == team_key]
        current = mine[mine["is_current_season"] == True]  # noqa: E712 -- a nullable boolean column
        out.append({
            "team_key": team_key,
            "team_name": _text(team_name),
            "roster_captured_at": _instant(current["roster_captured_at"].iloc[0]) if len(current) else None,
            "seasons": _seasons(mine),
            "drops": _drops(_charged(dead, team_key, mine), players, by_scorer),
        })
    return {"teams": out, "dead_money_as_of": da.dead_money_as_of()}
