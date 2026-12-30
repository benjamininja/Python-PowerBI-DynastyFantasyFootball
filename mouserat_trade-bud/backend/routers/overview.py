"""The backend of GM Desk's overview page (#999): per team, its cap room, its age, its activity
and its rank at each position, on the two sets of players, for the page to pick, sort and draw.

The page works out no number, so every one is made here, once, by the code that already owns it
(ADR-0012: computed here, only exported): the ranks and the averages by positional_strength, the age
and the activity by profiles (the trade tool's team profile reads the same functions, so the two
pages agree), the cap room by data_access. The dates the page lists (`coming_up`) and the commissioners' moves due
(`moves_due`) are facts too, with no sentence: the page words them. Nothing here is written back, and
no choice state is read."""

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
    """The oldest read instant among the season's rows of fact_fantasy_teams, from
    data_access (the Contracts page names the day of the same read)."""
    return da.roster_captured_at(season_id)


def _values_week() -> str | None:
    """The newest snapshot_date of the ranks the balanced setting reads, as an ISO day. The
    boards carry the date of their week, which can lie ahead of the day they were read."""
    eav = da.read_parquet("fact_dynasty_ranking_metrics")
    days = pd.to_datetime(eav.loc[eav["metric_key"].isin(da._STANCE_RANK_KEYS[STANCE]), "snapshot_date"],
                          errors="coerce").dropna()
    return None if days.empty else days.max().date().isoformat()


def _utc(value) -> pd.Timestamp | None:
    """A stored instant as a UTC timestamp, or None where the cell is empty."""
    stamp = pd.to_datetime(value, utc=True, errors="coerce")
    return None if pd.isna(stamp) else stamp


def _fact(kind: str, at: str, week=None, last=None, playoff=None) -> dict:
    return {"kind": kind, "at": at, "week": week, "last": last, "playoff": playoff}


def _coming_up(season_id: str | None, next_season_id: str | None) -> list[dict]:
    """The facts the page dates its lines from, no sentence: the lineup of each Scoring Period
    of the roster's season, the end of the last one (the season's results), the free agent keep
    window's deadline and final instant, and the next season's first day. An instant is UTC in
    ISO form; the season's start is a plain ISO day, which the page prints as it stands. A source
    with no row, or an empty cell, gives no entry. Sorted by time; past dates stay in, the page
    drops them by the reader's own clock."""
    if season_id is None:
        return []
    found: list[tuple[pd.Timestamp, int, dict]] = []

    def add(stamp: pd.Timestamp | None, kind: str, *more) -> None:
        if stamp is not None:
            found.append((stamp, len(found), _fact(kind, stamp.isoformat(), *more)))

    periods = da.read_parquet("dim_scoring_period")
    periods = periods[periods["season_id"] == season_id].dropna(subset=["period"]).sort_values("period")
    last = periods["period"].max() if len(periods) else None
    for row in periods.itertuples(index=False):
        add(_utc(row.start_at), "lineup", int(row.period), bool(row.period == last), bool(row.is_playoff))
    if len(periods):
        add(_utc(periods["end_at"].iloc[-1]), "results")

    windows = da.read_parquet("dim_choice_window")
    windows = windows[(windows["season_id"] == season_id) & (windows["choice_kind"] == "fa_keep")]
    if len(windows):
        add(_utc(windows["deadline_at"].iloc[0]), "choices_due")
        add(_utc(windows["final_at"].iloc[0]), "choices_final")

    if next_season_id is not None:
        seasons = da.read_parquet("dim_season")
        start = pd.to_datetime(seasons.loc[seasons["season_id"] == next_season_id,
                                           "season_fantasy_start_date"], errors="coerce").dropna()
        if len(start):
            day = start.iloc[0].date()
            found.append((pd.Timestamp(day, tz="UTC"), len(found), _fact("season_start", day.isoformat())))

    return [fact for _, _, fact in sorted(found, key=lambda item: (item[0], item[1]))]


def _moves_due() -> list[dict]:
    """Per list and destination of the commissioners' contract lists, how many rows are due now
    (fact_contract_move.status). A group with only rows due within the week counts 0."""
    moves = da.read_parquet("fact_contract_move")
    if moves.empty:
        return []
    counts = (moves.assign(_now=moves["status"] == "Due now")
              .groupby(["list_name", "move_to"], dropna=True)["_now"].sum())
    return [{"list_name": str(name), "move_to": str(to), "count": int(count)}
            for (name, to), count in sorted(counts.items())]


def _conference_names(season_id: str | None) -> dict[str, str]:
    """The season's name of each conference's division (dim_division), by conference."""
    if season_id is None:
        return {}
    table = da.read_parquet("dim_division")
    table = table[table["season_id"] == season_id].dropna(subset=["conference", "division_name"])
    return dict(zip(table["conference"], table["division_name"].astype(str)))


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

    conference_names = _conference_names(season_id)
    next_season_id = _next_season(season_id)
    teams = []
    for row in league.itertuples(index=False):
        mine = activity.loc[row.team_key]
        teams.append({
            "team_key": row.team_key,
            "team_name": None if pd.isna(row.team_name) else str(row.team_name),
            "conference": None if pd.isna(row.conference) else str(row.conference),
            "conference_name": None if pd.isna(row.conference) else conference_names.get(str(row.conference)),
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
        "next_season_id": next_season_id,
        "roster_captured_at": _roster_captured_at(season_id),
        "dead_money_as_of": da.dead_money_as_of(),
        "values_week": _values_week(),
        "n_teams": len(teams),
        "positions": positions,
        "coming_up": _coming_up(season_id, next_season_id),
        "moves_due": _moves_due(),
        "teams": teams,
    }
