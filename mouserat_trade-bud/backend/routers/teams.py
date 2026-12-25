from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

import data_access as da
import profiles

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("")
def list_teams() -> list[dict]:
    teams = da.teams_with_cap()
    cols = ["team_key", "team_name", "conference", "division", "remaining_cap_current_yr",
            "remaining_cap_next_yr"]
    return teams[cols].to_dict(orient="records")


@router.get("/dead-money-as-of")
def dead_money_as_of() -> str | None:
    """The day the Dead Money inside cap room is from, for the line the trade page
    shows beside it (#927)."""
    return da.dead_money_as_of()


def _require_team(team_key: str) -> None:
    teams = da.read_parquet("dim_fantasy_teams")
    if team_key not in set(teams["team_key"]):
        raise HTTPException(status_code=404, detail=f"Unknown team_key {team_key!r}")


@router.get("/{team_key}/profile")
def team_profile(team_key: str, mode: str = Query("my", pattern="^(my|counterparty)$")) -> dict:
    _require_team(team_key)
    return profiles.build_profile(team_key, mode)
