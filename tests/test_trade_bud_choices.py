"""The candidate list of GM Desk's choices page (#682): the router, and the file the exporter writes from it.
Made-up teams, players and prices only."""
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

from routers import choices  # noqa: E402


def _tables(prices=None, crosswalk=None):
    return {
        "dim_fantrax_crosswalk": pd.DataFrame({
            "scorer_id": ["s-other"], "player_name": ["Not On The List"],
        }) if crosswalk is None else crosswalk,
        "dim_season": pd.DataFrame({"season_id": ["2025-2026", "2026-2027", "2027-2028"],
                                    "season_start_year": [2025, 2026, 2027]}),
        "dim_fantasy_teams": pd.DataFrame({"team_key": ["T2", "T1", "T3"],
                                           "team_name": ["Team Two", "Team One", "Team Three"]}),
        "dim_nfl_players": pd.DataFrame({
            "gsis_id": ["g1", "g2", "g3", None],
            "display_name": ["Pat Placeholder", "Quinn Sample", "Robin Example", "No Key"],
            "position": ["WR", "DL", "QB", "TE"],
        }),
        "fact_salary_price_list": pd.DataFrame({
            "season": [2027, 2027, 2027, 2026],
            "scorer_id": ["s1", "s2", "s9", "s1"],
            "salary": [5_250_000.0, float("nan"), 1.0, 111.0],
        }) if prices is None else prices,
    }


def _roster():
    return pd.DataFrame({
        "team_key": ["T1", "T1", "T1", "T1", "T2", "T2"],
        "scorer_id": ["s1", "s2", "s3", "s4", "s5", "s6"],
        "gsis_id": ["g1", "g2", "g3", "g1", None, "g-unknown"],
        "contract_id": ["2nd", "2nd", "FA", "1st", "FA", "2nd"],
        "season": ["2026-2027"] * 6,
    })


def _run(monkeypatch, tables=None, roster=None):
    tables = tables or _tables()
    monkeypatch.setattr(choices.da, "read_parquet", lambda name: tables[name])
    monkeypatch.setattr(choices.da, "roster_with_cap_hit", lambda: _roster() if roster is None else roster)
    return choices.candidates()


def test_each_team_lists_its_year_2_and_fa_copies_and_no_other_copy(monkeypatch):
    out = _run(monkeypatch)
    assert out["season_id"] == "2026-2027" and out["price_season"] == 2027
    assert [t["team_key"] for t in out["teams"]] == ["T1", "T2", "T3"]
    t1, t2, t3 = out["teams"]
    assert t1["team_name"] == "Team One"
    assert [(c["scorer_id"], c["choice_kind"]) for c in t1["candidates"]] == [
        ("s1", "resign"), ("s2", "resign"), ("s3", "fa_keep")]
    assert [(c["scorer_id"], c["choice_kind"]) for c in t2["candidates"]] == [
        ("s6", "resign"), ("s5", "fa_keep")]
    assert t3["candidates"] == []


def test_a_candidate_carries_its_price_from_the_list_of_the_next_season(monkeypatch):
    t1 = _run(monkeypatch)["teams"][0]["candidates"]
    by_id = {c["scorer_id"]: c for c in t1}
    assert by_id["s1"]["price"] == 5_250_000.0
    assert by_id["s2"]["price"] is None, "a NaN salary is no price"
    assert by_id["s3"]["price"] is None, "a copy the pull did not hold has no price, never zero"
    assert by_id["s1"] == {"scorer_id": "s1", "name": "Pat Placeholder", "position": "WR",
                           "choice_kind": "resign", "price": 5_250_000.0}


def test_a_copy_with_no_known_player_keeps_a_null_name_and_position(monkeypatch):
    t2 = _run(monkeypatch)["teams"][1]["candidates"]
    assert [(c["name"], c["position"]) for c in t2] == [(None, None), (None, None)]


def test_a_copy_with_no_name_in_the_player_table_takes_it_from_the_fantrax_crosswalk(monkeypatch):
    crosswalk = pd.DataFrame({
        "scorer_id": ["s5", "s6", "s1", "s2"],
        "player_name": ["Sam Stand-In", None, "Wrong Name", "Quinn Crosswalk"],
    })
    t1, t2, _ = _run(monkeypatch, _tables(crosswalk=crosswalk))["teams"]
    assert [(c["scorer_id"], c["name"], c["position"]) for c in t2["candidates"]] == [
        ("s6", None, None), ("s5", "Sam Stand-In", None)]
    by_id = {c["scorer_id"]: c for c in t1["candidates"]}
    assert by_id["s1"]["name"] == "Pat Placeholder", "dim_nfl_players comes first"
    assert by_id["s2"]["name"] == "Quinn Sample"


def test_no_price_list_row_for_the_season_gives_every_copy_no_price(monkeypatch):
    old = pd.DataFrame({"season": [2026], "scorer_id": ["s1"], "salary": [5.0]})
    out = _run(monkeypatch, _tables(old))
    assert out["price_season"] == 2027
    assert all(c["price"] is None for t in out["teams"] for c in t["candidates"])


def test_an_unknown_season_gives_no_price_season_and_an_empty_file_is_still_a_file(monkeypatch):
    empty = _roster().iloc[0:0].assign(season=pd.Series(dtype="object"))
    out = _run(monkeypatch, roster=empty)
    assert out["season_id"] is None and out["price_season"] is None
    assert [len(t["candidates"]) for t in out["teams"]] == [0, 0, 0]


def test_the_two_contracts_are_the_ones_the_commissioners_decision_list_names():
    sys.path.insert(0, str(REPO / "notebooks"))
    import etl_contract_moves as moves
    assert set(choices.KIND_BY_CONTRACT) == set(moves.DECISION_CONTRACTS)


def test_the_payload_is_browser_strict_json(monkeypatch, tmp_path):
    src = (REPO / "mouserat_trade-bud" / "export_static.py").read_text(encoding="utf-8")
    ns = {"json": json, "Path": Path, "pd": pd}
    exec(src[src.index("def _nulls_for_nan"): src.index("def export(")], ns)
    path = tmp_path / "choices.json"
    ns["_write_json"](path, _run(monkeypatch))
    text = path.read_text(encoding="utf-8")
    assert "NaN" not in text and "Infinity" not in text and "<NA>" not in text

    def refuse(token):
        raise ValueError(token)

    parsed = json.loads(text, parse_constant=refuse)
    assert parsed["teams"][0]["candidates"][0]["price"] == 5_250_000.0
    assert parsed["teams"][0]["candidates"][1]["price"] is None
