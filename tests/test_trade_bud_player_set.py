"""The league's position ranks on a second set of players (#998, PR 1): all copies, or contract players only.
Made-up teams, players and values only; no test reads a published table."""
import json
import re
import sys
import types
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
_APP = REPO / "mouserat_trade-bud"
_BACKEND = _APP / "backend"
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

import positional_strength as ps  # noqa: E402
from routers import positional  # noqa: E402

_GROUPS = {"gA": "WR", "gB": "WR", "gC": "WR", "gD": "WR", "gE": "WR",
           "gQ1": "QB", "gQ2": "QB", "gX": "DB", "gL": "LB"}
_VALUES = {"gA": 80.0, "gB": 60.0, "gC": 40.0, "gD": 90.0, "gE": 50.0, "gQ1": 50.0, "gQ2": 70.0, "gL": 55.0}
_ROSTER = [
    ("T1", "gA", "1st"), ("T1", "gB", "Minor"), ("T1", "gQ1", "FA"), ("T1", "gX", "1st"),
    ("T2", "gC", "1st"), ("T2", "gD", "FA"), ("T2", "gQ2", "1st"), ("T2", "gL", "FA"),
    ("T3", "gE", "1st"), ("T3", "gQ1", "1st"),
]
_POSITIONS = ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]


def _tables(roster=None):
    roster = _ROSTER if roster is None else roster
    return {
        "dim_fantasy_teams": pd.DataFrame({"team_key": ["T2", "T1", "T3"]}),
        "dim_position": pd.DataFrame({
            "position_raw": _POSITIONS, "position_group": _POSITIONS,
            "side_of_ball_sort_order": [1, 1, 1, 1, 2, 2, 2], "position_sort_order": [1, 2, 3, 4, 5, 6, 7]}),
        "dim_nfl_players": pd.DataFrame({"gsis_id": list(_GROUPS), "position_group": list(_GROUPS.values())}),
        "dim_fantrax_crosswalk": pd.DataFrame({"gsis_id": list(_GROUPS), "position_raw": list(_GROUPS.values())}),
        "fact_fantasy_teams": pd.DataFrame(roster, columns=["team_key", "gsis_id", "contract_id"]),
    }


def _serve(monkeypatch, roster=None):
    tables = _tables(roster)
    monkeypatch.setattr(ps.da, "read_parquet", lambda name: tables[name])
    monkeypatch.setattr(
        ps.da, "player_values",
        lambda stance: pd.DataFrame({"gsis_id": list(_VALUES), "value": list(_VALUES.values())}),
    )


def _rows(frame):
    return frame.set_index(["team_key", "position_group"])


def test_a_free_agent_moves_a_teams_rank_in_the_set_all_and_not_in_the_set_contract(monkeypatch):
    _serve(monkeypatch)
    everyone = _rows(ps.league_positional_strength("balanced", "all"))
    contract = _rows(ps.league_positional_strength("balanced", "contract"))
    assert [everyone.loc[(t, "WR"), "rank"] for t in ("T1", "T2", "T3")] == [1, 2, 3]
    assert everyone.loc[("T2", "WR"), "avg_value"] == 65.0
    assert [contract.loc[(t, "WR"), "rank"] for t in ("T1", "T2", "T3")] == [1, 3, 2]
    assert contract.loc[("T2", "WR"), "avg_value"] == 40.0
    assert contract.loc[("T2", "WR"), "label"] == "need"
    assert everyone.loc[("T2", "WR"), "label"] == "neutral"


def test_a_minor_copy_counts_in_both_sets_for_the_value_and_the_headcount(monkeypatch):
    _serve(monkeypatch)
    for players in ("all", "contract"):
        rows = _rows(ps.league_positional_strength("balanced", players))
        assert rows.loc[("T1", "WR"), "avg_value"] == 70.0
        assert rows.loc[("T1", "WR"), "position_count"] == 2


def test_a_player_rostered_twice_counts_for_the_team_on_a_contract_only_in_the_set_contract(monkeypatch):
    _serve(monkeypatch)
    everyone = _rows(ps.league_positional_strength("balanced", "all"))
    contract = _rows(ps.league_positional_strength("balanced", "contract"))
    assert everyone.loc[("T1", "QB"), "position_count"] == 1
    assert everyone.loc[("T3", "QB"), "position_count"] == 1
    assert contract.loc[("T1", "QB"), "position_count"] == 0
    assert contract.loc[("T3", "QB"), "position_count"] == 1
    assert contract.loc[("T3", "QB"), "avg_value"] == 50.0


def test_a_team_whose_only_player_at_a_position_is_a_free_agent_ranks_last_with_a_count_of_zero(monkeypatch):
    _serve(monkeypatch)
    contract = _rows(ps.league_positional_strength("balanced", "contract"))
    row = contract.loc[("T1", "QB")]
    assert row["avg_value"] == 0 and row["position_count"] == 0
    assert row["rank"] == row["n_teams"] == 3
    assert row["label"] == "need"
    assert contract.loc[("T2", "LB"), "position_count"] == 0
    assert contract.loc[("T2", "LB"), "avg_value"] == 0


def test_a_copy_with_no_label_counts_as_a_contract_player(monkeypatch):
    roster = [(t, g, None if g == "gE" else c) for t, g, c in _ROSTER]
    _serve(monkeypatch, roster)
    contract = _rows(ps.league_positional_strength("balanced", "contract"))
    assert contract.loc[("T3", "WR"), "avg_value"] == 50.0
    assert contract.loc[("T3", "WR"), "position_count"] == 1


def test_has_values_is_false_at_a_position_where_no_copy_has_a_value_and_true_at_the_others(monkeypatch):
    _serve(monkeypatch)
    for players in ("all", "contract"):
        rows = _rows(ps.league_positional_strength("balanced", players))
        for pos in ("WR", "QB"):
            assert rows.xs(pos, level="position_group")["has_values"].all()
        for pos in ("DB", "TE", "RB", "DL"):
            assert not rows.xs(pos, level="position_group")["has_values"].any()
        assert rows["has_values"].dtype == bool


def test_has_values_follows_the_set_a_value_held_only_by_a_free_agent_does_not_count_in_the_set_contract(monkeypatch):
    _serve(monkeypatch)
    everyone = _rows(ps.league_positional_strength("balanced", "all"))
    contract = _rows(ps.league_positional_strength("balanced", "contract"))
    assert everyone.xs("LB", level="position_group")["has_values"].all()
    assert not contract.xs("LB", level="position_group")["has_values"].any()


def test_a_position_with_no_value_keeps_its_rank_in_the_row(monkeypatch):
    _serve(monkeypatch)
    rows = _rows(ps.league_positional_strength("balanced", "all"))
    assert (rows.xs("DB", level="position_group")["rank"] == 1).all()
    assert (rows.xs("DB", level="position_group")["avg_value"] == 0).all()
    assert rows.loc[("T1", "DB"), "position_count"] == 1


def test_both_sets_have_every_team_at_every_position(monkeypatch):
    _serve(monkeypatch)
    for players in ("all", "contract"):
        out = ps.league_positional_strength("balanced", players)
        assert len(out) == 3 * len(_POSITIONS)
        assert (out["n_teams"] == 3).all()


def test_with_no_players_argument_the_answer_equals_the_set_all_row_for_row(monkeypatch):
    _serve(monkeypatch)
    pd.testing.assert_frame_equal(
        ps.league_positional_strength("balanced"), ps.league_positional_strength("balanced", "all"))
    assert positional.league_positional_strength("balanced") == positional.league_positional_strength("balanced", "all")


def test_the_router_gives_the_set_contract_when_asked(monkeypatch):
    _serve(monkeypatch)
    rows = positional.league_positional_strength("balanced", "contract")
    t2_wr = next(r for r in rows if r["team_key"] == "T2" and r["position_group"] == "WR")
    assert t2_wr["rank"] == 3
    assert all(isinstance(r["has_values"], bool) for r in rows)


def test_an_unknown_set_raises_value_error_as_an_unknown_stance_does(monkeypatch):
    _serve(monkeypatch)
    for bad in ("everyone", "", "ALL", None):
        with pytest.raises(ValueError):
            ps.league_positional_strength("balanced", bad)
        with pytest.raises(ValueError):
            positional.league_positional_strength("balanced", bad)


def test_the_set_is_picked_on_the_roster_before_the_headcount_and_the_average_are_grouped():
    src = (_BACKEND / "positional_strength.py").read_text(encoding="utf-8")
    assert src.count('"FA"') == 1
    assert "def _pick_players" in src


def test_the_player_set_is_written_once_for_both_files():
    src = (_BACKEND / "positional_strength.py").read_text(encoding="utf-8")
    assert src.count("def _team_position_strength") == 1
    assert src.count("def _multi_position_counts") == 1
    assert src.count("def league_positional_strength") == 1


def test_the_team_route_and_its_function_keep_their_signature():
    import inspect
    assert list(inspect.signature(ps.positional_strength).parameters) == ["team_key", "stance"]
    assert list(inspect.signature(positional.team_positional_strength).parameters) == ["team_key", "stance"]


def test_has_values_is_a_json_boolean_through_the_exporters_own_writer(monkeypatch, tmp_path):
    _serve(monkeypatch)
    src = (_APP / "export_static.py").read_text(encoding="utf-8")
    ns = {"json": json, "Path": Path, "pd": pd}
    exec(src[src.index("def _nulls_for_nan"): src.index("def export(")], ns)
    path = tmp_path / "positional-league-contract.json"
    ns["_write_json"](path, {"balanced": positional.league_positional_strength("balanced", "contract")})
    rows = json.loads(path.read_text(encoding="utf-8"))["balanced"]
    assert len(rows) == 3 * len(_POSITIONS)
    flags = {(r["team_key"], r["position_group"]): r["has_values"] for r in rows}
    assert flags[("T1", "WR")] is True
    assert flags[("T1", "DB")] is False


def test_the_exporter_writes_the_second_file_from_the_router_by_its_own_writer_and_prints_its_count():
    src = (_APP / "export_static.py").read_text(encoding="utf-8")
    assert 'positional_router.league_positional_strength(s, "contract")' in src
    assert '_write_json(data_dir / "positional-league-contract.json"' in src
    assert re.search(r"\[ok\] positional-league-contract\.json .*rows across", src.replace("\n", " "))
    assert '_write_json(data_dir / "positional-league.json"' in src
    assert '"positional_rows": n_rows' in src


def test_the_readme_lists_the_second_file():
    text = (_APP / "README.md").read_text(encoding="utf-8")
    assert "positional-league-contract.json" in text
