"""The candidate list of GM Desk's contract choices page (ADR-0025 decision 9,
#682): per team, its Year-2 copies (contract `2nd`, choice kind `resign`) and its
FA copies (contract `FA`, choice kind `fa_keep`) from the published
fact_fantasy_teams, each with its locked price from fact_salary_price_list.
A name comes from dim_nfl_players, else from dim_fantrax_crosswalk by scorer id;
a position comes from dim_nfl_players only, so a copy named from the crosswalk
has none.

Computed here and only exported (ADR-0012). The choices themselves are never
read here: they come live from the Data API, under row-level security."""

from __future__ import annotations

import pandas as pd
from fastapi import APIRouter

import data_access as da

router = APIRouter(prefix="/choices", tags=["choices"])

# The two contracts the re-sign decision is made on (bylaws 12.2, 12.3 and 5.2),
# the same two as notebooks/etl_contract_moves.DECISION_CONTRACTS.
KIND_BY_CONTRACT = {"2nd": "resign", "FA": "fa_keep"}
KIND_ORDER = {"resign": 0, "fa_keep": 1}


def _text(value) -> str | None:
    return None if pd.isna(value) else str(value)


def _price_season(season_id: str | None) -> int | None:
    """The price list's season for the season the roster is in: the list's
    season is a start year and takes effect for the next one, so dim_season's
    season_start_year plus one (the rule scripts/load_contract_choices.py uses)."""
    if season_id is None:
        return None
    seasons = da.read_parquet("dim_season")
    start = seasons.loc[seasons["season_id"] == season_id, "season_start_year"]
    return int(start.iloc[0]) + 1 if len(start) else None


def _prices(price_season: int | None) -> dict[str, float]:
    """scorer_id -> salary for that season. A copy the pull did not hold is
    absent, and so is every copy while the list has no row for the season."""
    if price_season is None:
        return {}
    prices = da.read_parquet("fact_salary_price_list")
    prices = prices[(prices["season"] == price_season) & prices["salary"].notna()]
    return {str(s): float(v) for s, v in zip(prices["scorer_id"], prices["salary"])}


@router.get("/candidates")
def candidates() -> dict:
    roster = da.roster_with_cap_hit()
    seasons = roster["season"].dropna()
    season_id = str(seasons.max()) if len(seasons) else None
    price_season = _price_season(season_id)
    price = _prices(price_season)

    players = da.read_parquet("dim_nfl_players")[["gsis_id", "display_name", "position"]]
    players = players.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")

    listed = da.read_parquet("dim_fantrax_crosswalk")[["scorer_id", "player_name"]]
    listed = listed.dropna(subset=["scorer_id", "player_name"]).drop_duplicates("scorer_id")
    fantrax_name = {str(s): str(n) for s, n in zip(listed["scorer_id"], listed["player_name"])}

    copies = roster[roster["contract_id"].isin(KIND_BY_CONTRACT)]
    by_team: dict[str, list[dict]] = {}
    for row in copies.itertuples(index=False):
        scorer_id = str(row.scorer_id)
        known = pd.notna(row.gsis_id) and row.gsis_id in players.index
        by_team.setdefault(row.team_key, []).append({
            "scorer_id": scorer_id,
            "name": (_text(players.at[row.gsis_id, "display_name"]) if known else None)
                    or fantrax_name.get(scorer_id),
            "position": _text(players.at[row.gsis_id, "position"]) if known else None,
            "choice_kind": KIND_BY_CONTRACT[row.contract_id],
            "price": price.get(scorer_id),
        })

    teams = da.read_parquet("dim_fantasy_teams")[["team_key", "team_name"]]
    out = []
    for team_key, team_name in sorted(zip(teams["team_key"], teams["team_name"])):
        rows = sorted(by_team.get(team_key, []),
                      key=lambda c: (KIND_ORDER[c["choice_kind"]], c["name"] or "", c["scorer_id"]))
        out.append({"team_key": team_key, "team_name": _text(team_name), "candidates": rows})
    return {"season_id": season_id, "price_season": price_season, "teams": out}
