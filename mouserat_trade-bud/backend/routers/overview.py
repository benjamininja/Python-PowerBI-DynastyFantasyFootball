"""The backend of GM Desk's overview page (#999): per team, its cap room, its age, its activity
and its rank at each position, on the two sets of players, for the page to pick, sort and draw.

The page works out no number, so every one is made here, once, by the code that already owns it
(ADR-0012: computed here, only exported): the ranks and the averages by positional_strength, the age
and the activity by profiles (the trade tool's team profile reads the same functions, so the two
pages agree), the cap room by data_access. Nothing here is written back, and no choice state is read."""

from __future__ import annotations

import pandas as pd
from fastapi import APIRouter

import data_access as da
import positional_strength as ps
import profiles

router = APIRouter(prefix="/overview", tags=["overview"])

# The setting whose values the page shows: the trade tool's balanced one.
STANCE = "balanced"
# The two sets of players an age and a rank can be worked on (positional_strength._PLAYER_SETS).
SETS = ("contract", "all")


def _number(value) -> float | None:
    return None if pd.isna(value) else float(value)


def _positions() -> list[dict]:
    """The seven positions in dim_position's order, side of ball first and the position
    within it second, each with its side. A group stands once, by the same tie-break as
    positional_strength._position_sort_order: the first position_raw alphabetically."""
    table = da.read_parquet("dim_position").sort_values("position_raw", kind="stable")
    table = table.drop_duplicates("position_group")
    table = table[table["position_group"].isin(ps._POSITIONS)]
    table = table.sort_values(["side_of_ball_sort_order", "position_sort_order"], kind="stable")
    return [{"position": group, "side": str(side).strip().lower()}
            for group, side in zip(table["position_group"], table["side_of_ball"])]


def _next_season(season_id: str | None) -> str | None:
    """The season after `season_id` in dim_season: the next start year."""
    if season_id is None:
        return None
    seasons = da.read_parquet("dim_season")
    mine = seasons[seasons["season_id"] == season_id]
    if mine.empty:
        return None
    following = seasons[seasons["season_start_year"] == int(mine["season_start_year"].iloc[0]) + 1]
    return None if following.empty else str(following["season_id"].iloc[0])


def _roster_captured_at(season_id: str | None) -> str | None:
    """The oldest read instant among the season's rows of fact_fantasy_teams: the roster
    is as old as its oldest row. None when no row holds one."""
    roster = da.read_parquet("fact_fantasy_teams")
    captured = pd.to_datetime(roster.loc[roster["season"] == season_id, "roster_captured_at"],
                              utc=True, errors="coerce").dropna()
    return None if captured.empty else captured.min().isoformat()


def _values_week() -> str | None:
    """The newest snapshot_date of the ranks the balanced setting reads, as an ISO day. The
    boards carry the date of their week, which can lie ahead of the day they were read."""
    eav = da.read_parquet("fact_dynasty_ranking_metrics")
    days = pd.to_datetime(eav.loc[eav["metric_key"].isin(da._STANCE_RANK_KEYS[STANCE]), "snapshot_date"],
                          errors="coerce").dropna()
    return None if days.empty else days.max().date().isoformat()


def _set_block(chosen: str, team_key: str, positions: list[dict], strength: pd.DataFrame,
               middle: pd.Series, ages: pd.Series, players: pd.Series) -> dict:
    """One team's figures on one set: its age, the copies counted, and per position the
    rank, the value and its distance from the middle of the league. Where no copy of the
    league has a value at a position those three are null and top_third is false."""
    cells = {}
    for entry in positions:
        group = entry["position"]
        row = strength.loc[(team_key, group)]
        has_values = bool(row["has_values"])
        cells[group] = {
            "rank": int(row["rank"]) if has_values else None,
            "value": float(row["avg_value"]) if has_values else None,
            "from_middle": float(row["avg_value"] - middle[group]) if has_values else None,
            "count": int(row["position_count"]),
            "valued_count": int(row["valued_count"]),
            "top_third": has_values and row["label"] == "surplus",
            "has_values": has_values,
        }
    return {"age": _number(ages.get(team_key, float("nan"))),
            "players": int(players.get(team_key, 0)),
            "positions": cells}


@router.get("")
def overview() -> dict:
    season_id = profiles.roster_season()
    positions = _positions()
    league = da.teams_with_cap().sort_values("team_key")
    activity = profiles.league_activity()

    roster = da.read_parquet("fact_fantasy_teams")
    strength = {s: ps.league_positional_strength(STANCE, s) for s in SETS}
    median = {s: f.groupby("position_group")["avg_value"].median() for s, f in strength.items()}
    by_team = {s: f.set_index(["team_key", "position_group"]) for s, f in strength.items()}
    ages = {s: profiles.league_avg_age(s) for s in SETS}
    players = {s: ps._pick_players(roster, s).groupby("team_key").size() for s in SETS}

    teams = []
    for row in league.itertuples(index=False):
        mine = activity.loc[row.team_key]
        teams.append({
            "team_key": row.team_key,
            "team_name": None if pd.isna(row.team_name) else str(row.team_name),
            "conference": None if pd.isna(row.conference) else str(row.conference),
            "division": None if pd.isna(row.division) else str(row.division),
            "cap_room": _number(row.remaining_cap_current_yr),
            "cap_room_next": _number(row.remaining_cap_next_yr),
            "activity": str(mine["activity"]),
            "activity_score": float(mine["activity_score"]),
            "pieces_out": int(mine["pieces_out"]),
            "pieces_in": int(mine["pieces_in"]),
            "waiver_moves": int(mine["waiver_moves"]),
            "free_agent_moves": int(mine["free_agent_moves"]),
            "sets": {s: _set_block(s, row.team_key, positions, by_team[s], median[s], ages[s], players[s])
                     for s in SETS},
        })
    return {
        "season_id": season_id,
        "next_season_id": _next_season(season_id),
        "roster_captured_at": _roster_captured_at(season_id),
        "dead_money_as_of": da.dead_money_as_of(),
        "values_week": _values_week(),
        "n_teams": len(teams),
        "positions": positions,
        "teams": teams,
    }
