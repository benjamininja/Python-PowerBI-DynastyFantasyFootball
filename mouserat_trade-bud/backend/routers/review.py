"""The lookup file of GM Desk's review queue page (#788): the players a guess or a
pick can name, from the published dim_nfl_players and dim_rookie_prospect.

dim_nfl_players is cut to the players seen this season or the one before (all of
it is 26k rows); dim_rookie_prospect ships whole. The cut only bounds what Pick
another can find: a key the page holds that is not in the file shows as details
not published. Names, positions, team codes, schools and draft years only.

Computed here and only exported (ADR-0012). The queue rows and the decisions are
never read here: they come live from the Data API, under row-level security."""

from __future__ import annotations

import pandas as pd
from fastapi import APIRouter

import data_access as da

router = APIRouter(prefix="/review", tags=["review"])

SEASONS_BACK = 1
# The status 01e gives a row whose id nflverse replaced (etl_helpers.DROPPED_STATUS); the
# live row of the same player is the one a pick may name.
DROPPED_STATUS = "DROPPED"


def _text(value) -> str | None:
    return None if pd.isna(value) else str(value)


def _year(value) -> int | None:
    return None if pd.isna(value) else int(value)


@router.get("/lookup")
def lookup() -> dict:
    nfl = da.read_parquet("dim_nfl_players")
    nfl = nfl.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id")
    replaced = set(da.read_parquet("dim_gsis_link")["old_gsis_id"].dropna())
    nfl = nfl[(nfl["status"] != DROPPED_STATUS) & ~nfl["gsis_id"].isin(replaced)]
    seen = nfl["last_season"].dropna()
    cut = int(seen.max()) - SEASONS_BACK if len(seen) else None
    kept = nfl[nfl["last_season"] >= cut] if cut is not None else nfl.iloc[0:0]
    players = [
        {"gsis_id": str(r.gsis_id), "name": _text(r.display_name), "position": _text(r.position),
         "team": _text(r.team_abbr), "school": _text(r.college_name), "draft_year": _year(r.draft_year)}
        for r in kept.sort_values(["display_name", "gsis_id"]).itertuples(index=False)
    ]

    prospects = da.read_parquet("dim_rookie_prospect")
    prospects = prospects.dropna(subset=["player_key"]).drop_duplicates("player_key")
    prospect_rows = [
        {"player_key": str(r.player_key), "name": _text(r.player_name), "position": _text(r.position_group),
         "school": _text(r.school_canonical), "draft_year": _year(r.draft_year)}
        for r in prospects.sort_values(["player_name", "player_key"]).itertuples(index=False)
    ]
    return {"last_season_cut": cut, "players": players, "prospects": prospect_rows}
