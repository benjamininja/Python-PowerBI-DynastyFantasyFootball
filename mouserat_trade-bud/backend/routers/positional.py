from __future__ import annotations

from fastapi import APIRouter

import positional_strength as ps

router = APIRouter(prefix="/teams", tags=["positional-strength"])
league_router = APIRouter(prefix="/positional-strength", tags=["positional-strength"])


@router.get("/{team_key}/positional-strength")
def team_positional_strength(team_key: str, stance: str = "balanced") -> list[dict]:
    return ps.positional_strength(team_key, stance)


@league_router.get("/league")
def league_positional_strength(stance: str = "balanced", players: str = "all") -> list[dict]:
    return ps.league_positional_strength(stance, players).to_dict(orient="records")
