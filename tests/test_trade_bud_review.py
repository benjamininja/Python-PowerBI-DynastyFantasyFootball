"""The lookup file of GM Desk's review queue page (#788): the router, and the file the exporter writes from it.
Made-up players and prospects only."""
import json
import sys
import types
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
_BACKEND = REPO / "mouserat_trade-bud" / "backend"
sys.path.insert(0, str(_BACKEND))

try:
    import fastapi  # noqa: F401
except ImportError:
    class _Router:
        def __init__(self, *a, **k):
            pass

        def get(self, *a, **k):
            return lambda fn: fn

    _stub = types.ModuleType("fastapi")
    _stub.APIRouter = _Router
    sys.modules["fastapi"] = _stub

from routers import review  # noqa: E402


def _tables():
    return {
        "dim_nfl_players": pd.DataFrame({
            "gsis_id": ["g1", "g2", "g3", "g4", None, "g1", "g5", "g6"],
            "display_name": ["Pat Placeholder", "Old Timer", "Quinn Sample", "Robin Example", "No Key", "Pat Duplicate",
                             "Pat Placeholder", "Quinn Sample"],
            "position": ["WR", "QB", "DL", None, "TE", "WR", "WR", "DL"],
            "team_abbr": ["AAA", None, "BBB", "CCC", "DDD", "AAA", "AAA", "BBB"],
            "college_name": ["Test State", "Old U", None, "Sample Tech", "No U", "Test State", "Test State", None],
            "draft_year": [2024.0, 2010.0, float("nan"), 2025.0, 2020.0, 2024.0, 2024.0, float("nan")],
            "last_season": [2026, 2023, 2025, 2024, 2026, 2026, 2026, 2026],
            "status": ["ACT", "RET", "ACT", "ACT", "ACT", "ACT", "DROPPED", "ACT"],
        }),
        "dim_gsis_link": pd.DataFrame({"old_gsis_id": ["g6", None], "new_gsis_id": ["g3", "g1"]}),
        "dim_rookie_prospect": pd.DataFrame({
            "player_key": ["k2", "k1", None, "k1"],
            "player_name": ["Zed Zero", "Ann Alpha", "No Key", "Ann Duplicate"],
            "position_group": ["WR", "DB", "QB", "DB"],
            "school_canonical": ["Test State", None, "Nowhere", "Test State"],
            "draft_year": [2027, 2027, 2027, 2027],
        }),
    }


def _run(monkeypatch, tables=None):
    tables = tables or _tables()
    monkeypatch.setattr(review.da, "read_parquet", lambda name: tables[name])
    return review.lookup()


def test_the_cut_keeps_this_season_and_the_one_before_by_the_tables_own_latest(monkeypatch):
    out = _run(monkeypatch)
    assert out["last_season_cut"] == 2025
    assert [p["gsis_id"] for p in out["players"]] == ["g1", "g3"]


def test_a_superseded_row_is_not_offered_beside_the_live_one_of_the_same_player(monkeypatch):
    out = _run(monkeypatch)
    ids = [p["gsis_id"] for p in out["players"]]
    assert "g5" not in ids, "a DROPPED row"
    assert "g6" not in ids, "an id dim_gsis_link says was replaced"
    names = [p["name"] for p in out["players"]]
    assert sorted(names) == sorted(set(names)), "each player once"


def test_an_older_player_and_a_row_with_no_id_are_not_published(monkeypatch):
    ids = {p["gsis_id"] for p in _run(monkeypatch)["players"]}
    assert "g2" not in ids and "g4" not in ids, "last seen before the cut"
    assert all(i for i in ids)


def test_a_player_carries_only_the_named_fields_with_nulls_for_gaps(monkeypatch):
    by_id = {p["gsis_id"]: p for p in _run(monkeypatch)["players"]}
    assert by_id["g1"] == {"gsis_id": "g1", "name": "Pat Placeholder", "position": "WR", "team": "AAA",
                           "school": "Test State", "draft_year": 2024}
    assert by_id["g3"] == {"gsis_id": "g3", "name": "Quinn Sample", "position": "DL", "team": "BBB",
                           "school": None, "draft_year": None}


def test_every_prospect_with_a_key_ships_once_in_name_order(monkeypatch):
    out = _run(monkeypatch)
    assert [p["player_key"] for p in out["prospects"]] == ["k1", "k2"]
    assert out["prospects"][0] == {"player_key": "k1", "name": "Ann Alpha", "position": "DB",
                                   "school": None, "draft_year": 2027}


def test_an_empty_player_table_gives_no_cut_and_an_empty_list(monkeypatch):
    tables = _tables()
    tables["dim_nfl_players"] = tables["dim_nfl_players"].iloc[0:0]
    out = _run(monkeypatch, tables)
    assert out["last_season_cut"] is None and out["players"] == []
    assert len(out["prospects"]) == 2


def test_the_payload_is_browser_strict_json(monkeypatch, tmp_path):
    src = (REPO / "mouserat_trade-bud" / "export_static.py").read_text(encoding="utf-8")
    ns = {"json": json, "Path": Path, "pd": pd}
    exec(src[src.index("def _nulls_for_nan"): src.index("def export(")], ns)
    path = tmp_path / "review.json"
    ns["_write_json"](path, _run(monkeypatch))
    text = path.read_text(encoding="utf-8")
    assert "NaN" not in text and "Infinity" not in text and "<NA>" not in text

    def refuse(token):
        raise ValueError(token)

    parsed = json.loads(text, parse_constant=refuse)
    assert parsed["players"][1]["draft_year"] is None


def test_the_exporter_writes_review_json_from_the_router():
    export = (REPO / "mouserat_trade-bud" / "export_static.py").read_text(encoding="utf-8")
    assert "review_router.lookup()" in export and '"review.json"' in export
