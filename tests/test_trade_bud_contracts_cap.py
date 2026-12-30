"""The cap and dead money figures of GM Desk's Contracts page (#868, from the team page of #867):
the router's `teams` entries (seasons, drops, charges, names, the day), and the file the exporter writes.

Made-up teams, players and amounts in the router tests. The last class runs on the published
snapshot: every figure the file shares with data_access.teams_with_cap() (the reader that
tests/test_cap_consumers.py holds equal to the bot's) is equal to it, and a team's charges
add up to its dead money. The rest of the file, the roster and its moves, is in test_trade_bud_contracts.py."""
import json
import sys
import types
from pathlib import Path

import pandas as pd
import pytest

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

import data_access as da  # noqa: E402
from routers import contracts  # noqa: E402

CAPTURED = pd.Timestamp("2026-11-22T15:30:00", tz="UTC")


def _cap_rows(team_key, current_id="2026-2027", next_id="2027-2028", captured=CAPTURED):
    return [
        {"season_id": current_id, "team_key": team_key, "is_current_season": True, "original_cap": 100.0,
         "reinvestment_cap": 0.0, "charged_salary": 60.0, "ir_salary": 5.0, "minors_salary": 2.0,
         "dead_money": 15.0, "cap_room": 20.0, "roster_captured_at": captured},
        {"season_id": next_id, "team_key": team_key, "is_current_season": False, "original_cap": 100.0,
         "reinvestment_cap": 0.0, "charged_salary": 50.0, "ir_salary": 0.0, "minors_salary": 0.0,
         "dead_money": 10.0, "cap_room": 40.0, "roster_captured_at": pd.NaT},
    ]


def _drop(transaction_id, scorer_id, season_id, gsis_id, pct, money, source="roster", when="2026-11-02"):
    return {"transaction_id": transaction_id, "scorer_id": scorer_id, "team_key": "T1", "season_id": season_id,
            "drop_date": pd.Timestamp(when), "gsis_id": gsis_id, "contract_id": "1st", "contract_value": 20.0,
            "cap_hit_pct": pct, "dead_money": money, "contract_source": source}


def _ledger(first, second):
    """The roster table: one made-up copy per team, only to carry the ledger day of each."""
    return pd.DataFrame({
        "team_key": ["T1", "T2"], "scorer_id": ["r1", "r2"], "gsis_id": [None, None], "contract_id": ["1st", "1st"],
        "contract_value": [1.0, 1.0], "roster_slot": ["Bench", "Bench"], "season": ["2026-2027", "2026-2027"],
        "ledger_captured_at": pd.Series([first, second], dtype="datetime64[us, UTC]")})


def _tables():
    caps = _cap_rows("T2") + _cap_rows("T1")
    dead = [
        _drop("t1", "s1", "2026-2027", "g1", 0.5, 10.0),
        _drop("t1", "s1", "2027-2028", "g1", 0.4, 8.0),
        _drop("t2", "s2", "2026-2027", None, 0.25, 5.0, source="default", when="2026-10-01"),
        _drop("t3", "s3", "2027-2028", "g-unknown", 0.1, 2.0, when="2026-12-01"),
        _drop("t1", "s1", "2025-2026", "g1", 0.6, 12.0),
        _drop("t4", "s4", "2025-2026", "g1", 0.5, 9.0, when="2025-10-01"),
    ]
    return {
        "dim_season": pd.DataFrame({"season_id": ["2026-2027", "2027-2028"], "season_start_year": [2026, 2027]}),
        "dim_fantasy_teams": pd.DataFrame({"team_key": ["T2", "T1"], "team_name": ["Team Two", "Team One"],
                                           "fantrax_team_id": ["fx2", "fx1"],
                                           "conference": ["East", "East"], "division": ["North", "North"]}),
        "fact_nfl_minor_eligibility": pd.DataFrame(columns=["gsis_id", "season", "week", "capture_date",
                                                            "career_games", "eligible"]),
        "dim_gsis_link": pd.DataFrame(columns=["old_gsis_id", "new_gsis_id", "method", "decided_date"]),
        "dim_position": pd.DataFrame({"position_raw": ["WR", "TE"], "position_group": ["WR", "TE"],
                                      "side_of_ball_sort_order": [1, 1], "position_sort_order": [3, 4]}),
        "fact_team_cap": pd.DataFrame(caps),
        "fact_dead_money": pd.DataFrame(dead),
        "dim_nfl_players": pd.DataFrame({"gsis_id": ["g1", None], "display_name": ["Pat Placeholder", "No Key"],
                                         "position": ["WR", "TE"], "team_abbr": ["AAA", "BBB"],
                                         "birth_date": ["2000-06-15", "1999-01-01"]}),
        "dim_fantrax_crosswalk": pd.DataFrame({"scorer_id": ["s2", "s9"], "player_name": ["Quinn Crosswalk", "Other"],
                                               "position_raw": ["WR", "TE"], "nfl_team": ["CCC", "DDD"]}),
        "fact_fantasy_teams": _ledger(pd.Timestamp("2026-11-20T15:00:00", tz="UTC"),
                                      pd.Timestamp("2026-12-03T15:00:00", tz="UTC")),
        "fact_salary_price_list": pd.DataFrame({"season": [2027], "scorer_id": ["r1"], "salary": [1.0]}),
        "fact_contract_move": pd.DataFrame({"list_name": [], "team_key": [], "scorer_id": [], "move_to": [],
                                            "reason": [], "status": []}),
        "dim_scoring_period": pd.DataFrame({"season_id": ["2026-2027"], "period": [17],
                                            "end_date": pd.to_datetime(["2027-01-10"])}),
        "dim_contract": pd.DataFrame({"contract_id": ["FA", "1st"], "contract_year": [None, 1], "total_years": [None, 2]}),
        "fact_rollover_label": pd.DataFrame(columns=[
            "season_id", "team_key", "scorer_id", "gsis_id", "contract_now", "salary_now", "contract_was",
            "salary_was", "decision", "contract_next", "salary_next", "action"]),
    }


def _run(monkeypatch, tables=None):
    tables = tables or _tables()
    monkeypatch.setattr(contracts.da, "read_parquet", lambda name: tables[name])
    return contracts.contracts()


def _team(out, key):
    return next(t for t in out["teams"] if t["team_key"] == key)


def test_every_team_comes_sorted_with_its_two_seasons_this_one_first(monkeypatch):
    out = _run(monkeypatch)
    assert [t["team_key"] for t in out["teams"]] == ["T1", "T2"]
    t1 = _team(out, "T1")
    assert t1["team_name"] == "Team One"
    assert [(s["season_id"], s["is_current_season"]) for s in t1["seasons"]] == [("2026-2027", True), ("2027-2028", False)]
    assert t1["seasons"][0] == {"season_id": "2026-2027", "is_current_season": True, "original_cap": 100.0,
                                "reinvestment_cap": 0.0, "charged_salary": 60.0, "ir_salary": 5.0,
                                "minors_salary": 2.0, "dead_money": 15.0, "cap_room": 20.0}


def _etl_cap_table(tier):
    """What the ETL's own rule publishes for T1 (a tier of `tier` bought) and T2 (none)."""
    sys.path.insert(0, str(REPO / "notebooks"))
    try:
        import etl_cap
    finally:
        sys.path.remove(str(REPO / "notebooks"))
    teams = pd.DataFrame({"team_key": ["T1", "T2"], "original_cap": [100.0, 100.0],
                          "reinvestment_cap": [tier, 0.0]})
    rows = pd.DataFrame({"team_key": ["T1", "T2"], "roster_slot": ["Starter", "Starter"],
                         "contract_id": ["1st", "1st"], "contract_value": [60.0, 60.0], "season": "2026-2027"})
    rows = rows.join(etl_cap.stamp_cap(rows["roster_slot"], rows["contract_value"]))
    dead = pd.DataFrame({"team_key": ["T1"], "season_id": ["2026-2027"], "dead_money": [15.0]})
    contracts = pd.DataFrame({"contract_id": ["1st"], "contract_year": [1], "total_years": [2]})
    seasons = pd.DataFrame({"season_id": ["2026-2027", "2027-2028"], "season_start_year": [2026, 2027]})
    table = etl_cap.team_cap(rows, dead, teams, contracts, seasons)
    stamp = pd.Series(pd.NaT, index=table.index, dtype="datetime64[us, UTC]")
    stamp[table["is_current_season"]] = CAPTURED
    return table.assign(roster_captured_at=stamp)


def test_a_bought_tier_raises_this_seasons_cap_room_on_the_page_and_not_next_seasons(monkeypatch):
    seasons = {}
    for tier in (0.0, 5.0):
        tables = _tables()
        tables["fact_team_cap"] = _etl_cap_table(tier)
        seasons[tier] = _team(_run(monkeypatch, tables), "T1")["seasons"]
    (this_0, next_0), (this_5, next_5) = seasons[0.0], seasons[5.0]
    assert (this_0["cap_room"], this_5["cap_room"]) == (100.0 - 60.0 - 15.0, 100.0 + 5.0 - 60.0 - 15.0)
    assert (this_0["reinvestment_cap"], this_5["reinvestment_cap"]) == (0.0, 5.0)
    assert next_0["cap_room"] == next_5["cap_room"] and next_5["reinvestment_cap"] == 0.0


def test_the_day_of_the_figures_is_the_current_seasons_and_null_when_it_has_none(monkeypatch):
    out = _run(monkeypatch)
    assert _team(out, "T1")["roster_captured_at"] == "2026-11-22T15:30:00+00:00"
    tables = _tables()
    tables["fact_team_cap"] = pd.DataFrame(_cap_rows("T1", captured=pd.NaT) + _cap_rows("T2", captured=pd.NaT))
    assert _team(_run(monkeypatch, tables), "T1")["roster_captured_at"] is None


def test_a_drop_is_one_entry_with_a_charge_for_each_season_that_has_a_row(monkeypatch):
    drops = _team(_run(monkeypatch), "T1")["drops"]
    assert [d["scorer_id"] for d in drops] == ["s2", "s1", "s3"], "by drop date"
    both = drops[1]
    assert both == {"scorer_id": "s1", "name": "Pat Placeholder", "position": "WR", "drop_date": "2026-11-02",
                    "contract_id": "1st", "contract_value": 20.0, "assumed": False,
                    "charges": [{"season_id": "2026-2027", "cap_hit_pct": 0.5, "dead_money": 10.0},
                                {"season_id": "2027-2028", "cap_hit_pct": 0.4, "dead_money": 8.0}]}
    assert [c["season_id"] for c in drops[0]["charges"]] == ["2026-2027"], "no row, no charge, never a zero"
    assert [c["season_id"] for c in drops[2]["charges"]] == ["2027-2028"]


def test_a_charge_of_an_earlier_season_is_not_listed_and_a_drop_with_no_charge_left_is_not_listed(monkeypatch):
    t1 = _team(_run(monkeypatch), "T1")
    seasons = {s["season_id"] for s in t1["seasons"]}
    assert seasons == {"2026-2027", "2027-2028"}
    assert all(c["season_id"] in seasons for d in t1["drops"] for c in d["charges"])
    assert "s4" not in [d["scorer_id"] for d in t1["drops"]], "its only charge is of 2025-2026"
    s1 = next(d for d in t1["drops"] if d["scorer_id"] == "s1")
    assert [c["season_id"] for c in s1["charges"]] == ["2026-2027", "2027-2028"]


def test_the_list_is_the_seasons_the_cap_table_holds_not_the_date(monkeypatch):
    tables = _tables()
    tables["fact_team_cap"] = pd.DataFrame(_cap_rows("T1", "2025-2026", "2026-2027") + _cap_rows("T2"))
    drops = _team(_run(monkeypatch, tables), "T1")["drops"]
    assert {c["season_id"] for d in drops for c in d["charges"]} == {"2025-2026", "2026-2027"}
    assert "s4" in [d["scorer_id"] for d in drops]
    assert "s2" in [d["scorer_id"] for d in drops] and "s3" not in [d["scorer_id"] for d in drops]


def test_the_list_adds_up_to_the_two_columns_above_it(monkeypatch):
    t1 = _team(_run(monkeypatch), "T1")
    for season in t1["seasons"]:
        charged = sum(c["dead_money"] for d in t1["drops"] for c in d["charges"] if c["season_id"] == season["season_id"])
        assert charged == season["dead_money"], season["season_id"]


def test_a_team_over_the_cap_keeps_its_negative_room(monkeypatch):
    tables = _tables()
    over = tables["fact_team_cap"]["team_key"] == "T1"
    tables["fact_team_cap"].loc[over, "cap_room"] = [-5.0, -1.25]
    assert [s["cap_room"] for s in _team(_run(monkeypatch, tables), "T1")["seasons"]] == [-5.0, -1.25]


def test_a_name_the_player_dimension_lacks_comes_from_the_crosswalk_and_else_is_null(monkeypatch):
    drops = {d["scorer_id"]: d for d in _team(_run(monkeypatch), "T1")["drops"]}
    assert (drops["s2"]["name"], drops["s2"]["position"]) == ("Quinn Crosswalk", None)
    assert (drops["s3"]["name"], drops["s3"]["position"]) == (None, None)


def test_only_a_default_contract_source_is_an_assumed_contract(monkeypatch):
    drops = {d["scorer_id"]: d for d in _team(_run(monkeypatch), "T1")["drops"]}
    assert [drops[s]["assumed"] for s in ("s1", "s2", "s3")] == [False, True, False]


def test_a_team_with_no_drop_has_an_empty_list(monkeypatch):
    assert _team(_run(monkeypatch), "T2")["drops"] == []


def test_a_figure_the_table_lacks_stays_null_never_zero(monkeypatch):
    tables = _tables()
    tables["fact_team_cap"].loc[tables["fact_team_cap"]["team_key"] == "T1", "cap_room"] = float("nan")
    t1 = _team(_run(monkeypatch, tables), "T1")
    assert all(s["cap_room"] is None for s in t1["seasons"])


def test_the_file_carries_the_day_the_dead_money_is_from_as_the_one_function_works_it_out(monkeypatch):
    out = _run(monkeypatch)
    assert out["dead_money_as_of"] == "2026-12-03" == da.dead_money_as_of()


def test_a_table_with_no_ledger_date_gives_a_null_day_never_a_guess(monkeypatch):
    tables = _tables()
    tables["fact_fantasy_teams"] = _ledger(pd.NaT, pd.NaT)
    out = _run(monkeypatch, tables)
    assert "dead_money_as_of" in out and out["dead_money_as_of"] is None
    assert [t["team_key"] for t in out["teams"]] == ["T1", "T2"]


def test_the_payload_is_browser_strict_json(monkeypatch, tmp_path):
    src = (REPO / "mouserat_trade-bud" / "export_static.py").read_text(encoding="utf-8")
    ns = {"json": json, "Path": Path, "pd": pd}
    exec(src[src.index("def _nulls_for_nan"): src.index("def export(")], ns)
    path = tmp_path / "contracts.json"
    tables = _tables()
    tables["fact_team_cap"].loc[0, "cap_room"] = float("nan")
    ns["_write_json"](path, _run(monkeypatch, tables))
    text = path.read_text(encoding="utf-8")
    assert "NaN" not in text and "Infinity" not in text and "<NA>" not in text

    def refuse(token):
        raise ValueError(token)

    parsed = json.loads(text, parse_constant=refuse)
    assert _team(parsed, "T1")["drops"][1]["charges"][0]["dead_money"] == 10.0


def _same(a, b):
    return (a is None and pd.isna(b)) or (a is not None and a == b)


@pytest.fixture(scope="module")
def file():
    return contracts.contracts()


class TestPublishedSnapshot:
    def test_all_28_teams_and_both_seasons(self, file):
        assert len(file["teams"]) == 28
        assert all(len(t["seasons"]) == 2 for t in file["teams"])
        assert all([s["is_current_season"] for s in t["seasons"]] == [True, False] for t in file["teams"])

    def test_every_figure_the_cap_reader_also_returns_is_equal_to_it(self, file):
        reader = da.teams_with_cap().set_index("team_key")
        this_season = {"charged_salary": "active_roster_salary", "cap_room": "remaining_cap_current_yr",
                       "dead_money": "dead_money", "ir_salary": "ir_salary", "minors_salary": "minors_salary",
                       "original_cap": "original_cap", "reinvestment_cap": "reinvestment_cap"}
        next_season = {"cap_room": "remaining_cap_next_yr", "dead_money": "dead_money_next_yr"}
        for entry in file["teams"]:
            row = reader.loc[entry["team_key"]]
            now, later = entry["seasons"]
            for field, column in this_season.items():
                assert _same(now[field], row[column]), (entry["team_key"], field)
            for field, column in next_season.items():
                assert _same(later[field], row[column]), (entry["team_key"], field)

    def test_a_teams_charges_add_up_to_its_dead_money_in_each_season(self, file):
        for entry in file["teams"]:
            for season in entry["seasons"]:
                charged = [c["dead_money"] for d in entry["drops"] for c in d["charges"]
                           if c["season_id"] == season["season_id"]]
                assert sum(charged) == pytest.approx(season["dead_money"], abs=0.005), (entry["team_key"], season["season_id"])

    def test_the_file_holds_the_day_the_dead_money_is_from_or_null_where_the_table_has_none(self, file):
        assert "dead_money_as_of" in file
        assert file["dead_money_as_of"] == da.dead_money_as_of()

    def test_the_file_is_browser_strict_and_every_drop_has_a_charge(self, file):
        text = json.dumps(file, allow_nan=False, default=str)
        assert "NaN" not in text
        assert all(isinstance(d["scorer_id"], str) and d["charges"] for t in file["teams"] for d in t["drops"])
