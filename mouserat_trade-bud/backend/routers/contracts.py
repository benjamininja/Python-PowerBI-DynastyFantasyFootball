"""The backend of GM Desk's Contracts page (#868): per team, every rostered copy with its
contract, its position group, the price of the FA choice and the commissioners' moves due on
it, beside the team's cap and dead money.

The ETL computes every figure once and publishes it; this router reads and joins the
published tables and computes none of the cap figures (ADR-0016's #97 amendment). It reuses
the helpers of routers/choices.py and routers/team.py by import and changes neither, so the
two older pages keep working; a later PR of #868 moves the helpers here.
Computed here and only exported (ADR-0012). No choice and no share state is read: they stay
live under row-level security."""

from __future__ import annotations

from datetime import date

import pandas as pd
from fastapi import APIRouter

import data_access as da
from routers import assets, choices, team

router = APIRouter(prefix="/contracts", tags=["contracts"])

# The two lists of fact_contract_move this page shows, in the order a player's moves come
# (the decision list is left out: choice_kind says it). Held equal to the ETL's names by a test.
MOVE_LISTS = ("minor-to-1st", "expiring")
# The window of the ETL's lists: a list opens this many days before its deadline
# (notebooks/etl_contract_moves.SOON_DAYS; the backend may not import it, a test holds the two equal).
SOON_DAYS = 7
FA_CONTRACT = "FA"
FA_KIND = choices.KIND_BY_CONTRACT[FA_CONTRACT]
_LAST = float("inf")


def _today() -> pd.Timestamp:
    return pd.Timestamp(date.today())


def _age(birth_date, today: pd.Timestamp) -> int | None:
    """Whole years on `today`; None when the table has no usable date."""
    born = pd.to_datetime(birth_date, errors="coerce")
    if pd.isna(born):
        return None
    return int(today.year - born.year - ((today.month, today.day) < (born.month, born.day)))


def _expiring_opens_on(season_id: str | None) -> str | None:
    """The day the Expiring list opens: the end_date of the season's last scoring period
    of the published calendar minus SOON_DAYS, the window of etl_contract_moves.status_for.
    None when the calendar has no period for the season."""
    if season_id is None:
        return None
    periods = da.read_parquet("dim_scoring_period")
    mine = periods[(periods["season_id"] == season_id)].dropna(subset=["period", "end_date"])
    if mine.empty:
        return None
    end = pd.to_datetime(mine.loc[mine["period"].idxmax(), "end_date"], errors="coerce")
    return None if pd.isna(end) else (end - pd.Timedelta(days=SOON_DAYS)).date().isoformat()


def _first_position(value) -> str | None:
    """The crosswalk's position_raw is the league's eligibility, one or more positions
    comma-separated: the first is the one the copy is listed under."""
    if pd.isna(value):
        return None
    first = str(value).split(",")[0].strip()
    return first or None


def _moves() -> dict[tuple[str, str], list[dict]]:
    moves = da.read_parquet("fact_contract_move")
    moves = moves[moves["list_name"].isin(MOVE_LISTS)].dropna(subset=["team_key", "scorer_id"])
    moves = moves.assign(_order=moves["list_name"].map(MOVE_LISTS.index))
    out: dict[tuple[str, str], list[dict]] = {}
    for row in moves.sort_values("_order", kind="stable").itertuples(index=False):
        out.setdefault((str(row.team_key), str(row.scorer_id)), []).append({
            "list_name": row.list_name, "move_to": team._text(row.move_to),
            "reason": team._text(row.reason), "status": team._text(row.status)})
    return out


def _sort_key(player: dict, order: dict[str, tuple[float, float]]) -> tuple:
    """Offense then defense, by dim_position's two orders; within a position the highest
    price, then the highest salary, then the name, then scorer_id. What is unknown comes last."""
    side, position = order.get(player["position"], (_LAST, _LAST))
    price, salary, name = player["price"], player["salary"], player["name"]
    return (side, position, price is None, -(price or 0.0), salary is None, -(salary or 0.0),
            name is None, name or "", player["scorer_id"])


def _salary_range(players: list[dict], groups: list[str]) -> dict[str, dict]:
    out = {}
    for group in groups:
        salaries = pd.Series([p["salary"] for p in players
                              if p["position"] == group and p["salary"] is not None], dtype="float64")
        out[group] = ({"low": None, "median": None, "high": None} if salaries.empty else
                      {"low": float(salaries.min()), "median": float(salaries.median()),
                       "high": float(salaries.max())})
    return out


@router.get("/roster")
def contracts() -> dict:
    roster = da.roster_with_cap_hit()
    seasons = roster["season"].dropna()
    season_id = str(seasons.max()) if len(seasons) else None
    price_season = choices._price_season(season_id)
    price = choices._prices(price_season)

    teams = da.read_parquet("dim_fantasy_teams")[["team_key", "team_name", "conference", "division"]]
    cap_rows = da.read_parquet("fact_team_cap")
    dead = da.read_parquet("fact_dead_money")

    players, by_scorer = team._names()
    detail = da.read_parquet("dim_nfl_players")[["gsis_id", "team_abbr", "birth_date"]]
    detail = detail.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    crosswalk = da.read_parquet("dim_fantrax_crosswalk")[["scorer_id", "position_raw", "nfl_team"]]
    crosswalk = crosswalk.dropna(subset=["scorer_id"]).drop_duplicates("scorer_id").set_index("scorer_id")

    positions = da.read_parquet("dim_position").dropna(subset=["position_raw", "position_group"])
    group_of = positions.drop_duplicates("position_raw").set_index("position_raw")["position_group"]
    sort_order = assets._position_sort_order()
    order = {g: (float(s), float(p)) for g, s, p in zip(
        sort_order.index, sort_order["side_of_ball_sort_order"], sort_order["position_sort_order"])
        if pd.notna(s) and pd.notna(p)}
    groups = sorted(order, key=order.get)
    moves = _moves()
    today = _today()

    listed = set(teams["team_key"])
    by_team: dict[str, list[dict]] = {}
    for row in roster.itertuples(index=False):
        if pd.isna(row.team_key) or pd.isna(row.scorer_id) or row.team_key not in listed:
            continue
        scorer_id = str(row.scorer_id)
        known = pd.notna(row.gsis_id) and row.gsis_id in players.index
        listed_as = crosswalk.loc[scorer_id] if scorer_id in crosswalk.index else None
        raw = team._text(players.at[row.gsis_id, "position"]) if known else None
        if raw is None and listed_as is not None:
            raw = _first_position(listed_as["position_raw"])
        on_roster = pd.notna(row.gsis_id) and row.gsis_id in detail.index
        nfl_team = team._text(detail.at[row.gsis_id, "team_abbr"]) if on_roster else None
        if nfl_team is None and listed_as is not None:
            nfl_team = team._text(listed_as["nfl_team"])
        fa = row.contract_id == FA_CONTRACT
        copy_moves = moves.get((str(row.team_key), scorer_id), [])
        by_team.setdefault(row.team_key, []).append({
            "scorer_id": scorer_id,
            "name": (team._text(players.at[row.gsis_id, "display_name"]) if known else None)
                    or team._text(by_scorer.get(scorer_id)),
            "position": None if raw is None else team._text(group_of.get(raw)),
            "nfl_team": nfl_team,
            "age": _age(detail.at[row.gsis_id, "birth_date"], today) if on_roster else None,
            "contract_id": team._text(row.contract_id),
            "salary": team._number(row.contract_value),
            "roster_slot": team._text(row.roster_slot),
            "price": price.get(scorer_id) if fa else None,
            "choice_kind": FA_KIND if fa else None,
            "moves": copy_moves,
            "due": fa or bool(copy_moves),
        })

    league = [p for rows in by_team.values() for p in rows]
    out = []
    for team_key, team_name, conference, division in sorted(
            zip(teams["team_key"], teams["team_name"], teams["conference"], teams["division"])):
        mine = cap_rows[cap_rows["team_key"] == team_key]
        current = mine[mine["is_current_season"] == True]  # noqa: E712 -- a nullable boolean column
        out.append({
            "team_key": team_key,
            "team_name": team._text(team_name),
            "conference": team._text(conference),
            "division": team._text(division),
            "roster_captured_at": team._instant(current["roster_captured_at"].iloc[0]) if len(current) else None,
            "seasons": team._seasons(mine),
            "drops": team._drops(team._charged(dead, team_key, mine), players, by_scorer),
            "players": sorted(by_team.get(team_key, []), key=lambda p: _sort_key(p, order)),
        })
    return {
        "season_id": season_id,
        "price_season": price_season,
        "dead_money_as_of": da.dead_money_as_of(),
        "expiring_opens_on": _expiring_opens_on(season_id),
        "salary_range": _salary_range(league, groups),
        "teams": out,
    }
