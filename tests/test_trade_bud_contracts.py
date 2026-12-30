"""The backend of GM Desk's Contracts page (#868, PR 1a): the router, and the file the exporter writes from it.
Made-up teams, players, prices and moves only; no test reads a published table."""
import json
import re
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

from routers import contracts  # noqa: E402

TODAY = pd.Timestamp("2026-12-26")
CAPTURED = pd.Timestamp("2026-11-22T15:30:00", tz="UTC")
ROSTER_READ = pd.Timestamp("2026-12-27T15:00:00", tz="UTC")


def _cap_rows(team_key, with_next=True):
    rows = [{"season_id": "2026-2027", "team_key": team_key, "is_current_season": True, "original_cap": 100.0,
             "reinvestment_cap": 0.0, "charged_salary": 60.0, "ir_salary": 5.0, "minors_salary": 2.0,
             "dead_money": 15.0, "cap_room": 20.0, "roster_captured_at": CAPTURED}]
    if with_next:
        rows.append({"season_id": "2027-2028", "team_key": team_key, "is_current_season": False,
                     "original_cap": 100.0, "reinvestment_cap": 0.0, "charged_salary": 50.0, "ir_salary": 0.0,
                     "minors_salary": 0.0, "dead_money": 10.0, "cap_room": 40.0, "roster_captured_at": pd.NaT})
    return rows


def _roster_rows():
    def row(team, scorer, gsis, contract, value, slot):
        return {"team_key": team, "scorer_id": scorer, "gsis_id": gsis, "contract_id": contract,
                "contract_value": value, "roster_slot": slot, "season": "2026-2027",
                "ledger_captured_at": pd.Timestamp("2026-12-03T15:00:00", tz="UTC"),
                "roster_captured_at": ROSTER_READ}
    return [
        row("T1", "s1", "g1", "FA", 5.0, "Starter"),
        row("T1", "s12", "g7", "FA", 1.0, "Bench"),
        row("T1", "s2", "g4", "1st", 9.0, "Starter"),
        row("T1", "s10", "g8", "1st", 6.0, "Bench"),
        row("T1", "s11", "g9", "1st", 6.0, "Bench"),
        row("T1", "s3", "g3", "2nd", 3.0, "Starter"),
        row("T1", "s4", "g2", "X", 4.0, "Bench"),
        row("T1", "s5", None, "Minor", 0.5, "Minors"),
        row("T1", "s6", "g6", "1st", 1.0, "Bench"),
        row("T1", "s7", None, "FA", 2.0, "Bench"),
        row("T2", "s8", "g5", "1st", 2.0, "Starter"),
        row("T2", "s9", "g10", "2nd", float("nan"), "Bench"),
        row("T9", "s20", "g1", "1st", 99.0, "Bench"),
    ]


def _eligibility(rows):
    """(gsis_id, capture_date, career_games) as fact_nfl_minor_eligibility holds them."""
    return pd.DataFrame([{"gsis_id": g, "season": 2026, "week": "16", "capture_date": day,
                          "career_games": games, "eligible": games <= 20} for g, day, games in rows],
                        columns=["gsis_id", "season", "week", "capture_date", "career_games", "eligible"])


def _move(list_name, team, scorer, move_to, reason, status):
    return {"list_name": list_name, "team_key": team, "scorer_id": scorer, "move_to": move_to,
            "reason": reason, "status": status}


def _tables():
    return {
        "dim_season": pd.DataFrame({"season_id": ["2025-2026", "2026-2027", "2027-2028"],
                                    "season_start_year": [2025, 2026, 2027]}),
        "dim_fantasy_teams": pd.DataFrame({
            "team_key": ["T2", "T1", "T3"], "team_name": ["Team Two", "Team One", "Team Three"],
            "fantrax_team_id": ["fx2", "fx1", None],
            "conference": ["East", "East", "West"], "division": ["North", "North", "South"]}),
        "fact_nfl_minor_eligibility": _eligibility([
            ("g2", "2026-12-20", 10), ("g2", "2026-12-27", 18), ("g3", "2026-12-27", 40),
            ("g6", "2026-12-27", 3), ("g9", "2026-12-20", 5)]),
        "dim_gsis_link": pd.DataFrame({"old_gsis_id": ["g-old"], "new_gsis_id": ["g-new"],
                                       "method": ["x"], "decided_date": ["2026-12-01"]}),
        "dim_position": pd.DataFrame({
            # The published table also holds OL, ST and Pick: groups that are no roster position.
            "position_raw": ["QB", "RB", "WR", "TE", "DL", "DE", "LB", "DB", "OL", "ST", "Pick"],
            "position_group": ["QB", "RB", "WR", "TE", "DL", "DL", "LB", "DB", "OL", "ST", "Pick"],
            "side_of_ball": ["Offense"] * 4 + ["Defense"] * 4 + ["Offense", "Special Teams", None],
            "side_of_ball_sort_order": [1, 1, 1, 1, 2, 2, 2, 2, 1, 3, 4],
            "position_sort_order": [1, 2, 3, 4, 5, 5, 6, 7, 8, 9, 10]}),
        "dim_nfl_players": pd.DataFrame({
            "gsis_id": ["g1", "g2", "g3", "g4", "g5", "g6", "g7", "g8", "g9", "g10", None],
            "display_name": ["Pat Placeholder", "Quinn Sample", "Robin Example", "Sam Stand", "Tess Test",
                             "Uma Unmapped", "Vic Vee", "Wes West", "Abe Able", "Zed Zero", "No Key"],
            "position": ["WR", "DL", "QB", "WR", "DE", "XX", "WR", "WR", "WR", "WR", "TE"],
            "team_abbr": ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG", "HHH", "III", None, "KKK"],
            "birth_date": ["2000-06-15", None, "1990-12-26", "2000-12-27", "not a date", "1995-01-01",
                           "1999-01-01", "1999-01-01", "1999-01-01", "1999-01-01", "1999-01-01"]}),
        "dim_fantrax_crosswalk": pd.DataFrame({
            "scorer_id": ["s5", "s20", "s1"], "player_name": ["Cal Crosswalk", "Not Listed", "Wrong Name"],
            "position_raw": ["DL,LB", "RB", "DB"], "nfl_team": ["XYZ", "XYZ", "WRONG"]}),
        "fact_fantasy_teams": pd.DataFrame(_roster_rows()),
        "fact_team_cap": pd.DataFrame(_cap_rows("T1") + _cap_rows("T2", with_next=False) + _cap_rows("T3")),
        "fact_dead_money": pd.DataFrame({
            "transaction_id": ["t1"], "scorer_id": ["s30"], "team_key": ["T1"], "season_id": ["2026-2027"],
            "drop_date": [pd.Timestamp("2026-11-02")], "gsis_id": [None], "contract_id": ["1st"],
            "contract_value": [20.0], "cap_hit_pct": [0.5], "dead_money": [10.0], "contract_source": ["roster"]}),
        "fact_salary_price_list": pd.DataFrame({
            "season": [2027, 2027, 2027, 2026], "scorer_id": ["s1", "s12", "s2", "s1"],
            "salary": [7.0, 8.5, float("nan"), 111.0]}),
        "fact_contract_move": pd.DataFrame([
            _move("expiring", "T1", "s4", "Tag", "Contract ends", "Due now"),
            _move("minor-to-1st", "T1", "s4", "1st", "Past 20 games", "Due within 7 days"),
            _move("minor-to-1st", "T1", "s5", "1st", "Past 20 games", "Due now"),
            _move("decision", "T1", "s5", "Re-sign", "Year 2", "Due now"),
            _move("decision", "T1", "s3", "Re-sign", "Year 2", "Due now"),
            _move("expiring", "T2", "s4", "Tag", "Other team", "Due now"),
            _move("expiring", "T1", "s-gone", "Tag", "Not on the roster", "Due now"),
        ]),
        "dim_scoring_period": pd.DataFrame({
            "season_id": ["2026-2027", "2026-2027", "2026-2027", "2027-2028", "2025-2026"],
            "period": [17, 1, 2, 1, 18],
            "end_date": pd.to_datetime(["2027-01-10", "2026-09-10", "2026-09-17", "2027-09-16", "2026-01-12"])}),
        "dim_contract": pd.DataFrame({
            "contract_id": ["FA", "Minor", "1st", "2nd", "X", "Tag"],
            "contract_year": [None, None, 1, 2, 1, 1], "total_years": [None, None, 2, 2, 1, 1]}),
        "fact_rollover_label": _labels([]),
    }


LABEL_COLUMNS = ["season_id", "team_key", "scorer_id", "gsis_id", "contract_now", "salary_now", "contract_was",
                 "salary_was", "decision", "contract_next", "salary_next", "action"]


def _label(team, scorer, now, decision, label, salary, action=None, season="2026-2027"):
    return {"season_id": season, "team_key": team, "scorer_id": scorer, "gsis_id": None, "contract_now": now,
            "salary_now": 1.0, "contract_was": None, "salary_was": None, "decision": decision,
            "contract_next": label, "salary_next": salary, "action": action}


def _labels(rows):
    return pd.DataFrame(rows, columns=LABEL_COLUMNS)


def _run(monkeypatch, tables=None):
    tables = _tables() if tables is None else tables
    monkeypatch.setattr(contracts.da, "read_parquet", lambda name: tables[name])
    monkeypatch.setattr(contracts, "_today", lambda: TODAY)
    return contracts.contracts()


def _team(out, key):
    return next(t for t in out["teams"] if t["team_key"] == key)


def _players(out, key):
    return {p["scorer_id"]: p for p in _team(out, key)["players"]}


def test_the_file_has_one_entry_per_team_sorted_by_team_key_with_its_own_fields(monkeypatch):
    out = _run(monkeypatch)
    assert out["season_id"] == "2026-2027" and out["price_season"] == 2027
    assert [t["team_key"] for t in out["teams"]] == ["T1", "T2", "T3"]
    t1 = _team(out, "T1")
    assert (t1["team_name"], t1["conference"], t1["division"]) == ("Team One", "East", "North")
    assert t1["roster_captured_at"] == "2026-11-22T15:30:00+00:00"
    assert [p for p in _team(out, "T3")["players"]] == []
    assert "T9" not in [t["team_key"] for t in out["teams"]], "a roster row of a team the dimension lacks is not listed"


def test_the_cap_and_the_drops_are_the_figures_of_the_cap_tables_as_they_are(monkeypatch):
    out = _run(monkeypatch)
    t1 = _team(out, "T1")
    assert [(s["season_id"], s["is_current_season"]) for s in t1["seasons"]] == [("2026-2027", True), ("2027-2028", False)]
    assert t1["seasons"][0]["cap_room"] == 20.0 and t1["seasons"][0]["dead_money"] == 15.0
    assert [d["scorer_id"] for d in t1["drops"]] == ["s30"]
    assert t1["drops"][0]["charges"] == [{"season_id": "2026-2027", "cap_hit_pct": 0.5, "dead_money": 10.0}]
    assert out["dead_money_as_of"] == "2026-12-03"


def test_a_team_with_no_next_season_cap_row_gives_one_season_and_none_gives_none(monkeypatch):
    out = _run(monkeypatch)
    assert [s["season_id"] for s in _team(out, "T2")["seasons"]] == ["2026-2027"]
    tables = _tables()
    tables["fact_team_cap"] = tables["fact_team_cap"][tables["fact_team_cap"]["team_key"] != "T3"]
    t3 = _team(_run(monkeypatch, tables), "T3")
    assert t3["seasons"] == [] and t3["roster_captured_at"] is None and t3["drops"] == []


def test_a_player_row_carries_the_fields_the_page_prints(monkeypatch):
    p = _players(_run(monkeypatch), "T1")["s1"]
    assert p == {"scorer_id": "s1", "name": "Pat Placeholder", "position": "WR", "nfl_team": "AAA", "age": 26,
                 "contract_id": "FA", "salary": 5.0, "roster_slot": "Starter", "price": 7.0,
                 "choice_kind": "fa_keep", "moves": [], "due": True, "rollover": None, "minor_games": None,
                 "seasons": 1, "seasons_if_kept": 2}


def test_seasons_counts_this_season_total_years_minus_contract_year_plus_one(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert (t1["s2"]["seasons"], t1["s3"]["seasons"], t1["s4"]["seasons"]) == (2, 1, 1)
    assert all(p["seasons_if_kept"] is None for p in t1.values() if p["contract_id"] != "FA")


def test_an_fa_copy_is_on_this_season_only_and_holds_the_x_contract_season_more_once_kept(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert (t1["s1"]["seasons"], t1["s1"]["seasons_if_kept"]) == (1, 2)
    assert (t1["s7"]["seasons"], t1["s7"]["seasons_if_kept"]) == (1, 2)


def test_a_minor_has_the_seasons_of_the_first_year_of_1st_and_none_where_it_is_not_held(monkeypatch):
    assert _players(_run(monkeypatch), "T1")["s5"]["seasons"] == 2
    tables = _tables()
    tables["dim_contract"] = tables["dim_contract"][~tables["dim_contract"]["contract_id"].isin(["1st", "X"])]
    out = _run(monkeypatch, tables)
    t1 = _players(out, "T1")
    assert t1["s5"]["seasons"] is None and t1["s2"]["seasons"] is None
    assert (t1["s1"]["seasons"], t1["s1"]["seasons_if_kept"]) == (1, None)


def test_a_contract_with_no_term_has_no_seasons():
    assert contracts._seasons_left("Odd", {"Odd": (None, None)}) is None
    assert contracts._seasons_left(float("nan"), {}) is None
    assert contracts._seasons_left("Odd", {"Odd": (3, 2)}) is None


def test_an_age_is_whole_years_to_the_day_and_null_when_the_date_is_missing_or_bad(monkeypatch):
    out = _run(monkeypatch)
    t1, t2 = _players(out, "T1"), _players(out, "T2")
    assert t1["s3"]["age"] == 36, "a birthday today counts"
    assert t1["s2"]["age"] == 25, "a birthday tomorrow does not"
    assert t1["s4"]["age"] is None and t2["s8"]["age"] is None


def test_the_price_is_the_next_seasons_and_only_on_a_free_agent_copy(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert t1["s12"]["price"] == 8.5
    assert t1["s2"]["price"] is None and t1["s3"]["price"] is None, "no price off an FA copy"
    assert t1["s7"]["price"] is None, "an FA copy the pull did not hold has no price, never zero"
    tables = _tables()
    tables["fact_salary_price_list"] = pd.DataFrame({"season": [2026], "scorer_id": ["s1"], "salary": [5.0]})
    assert all(p["price"] is None for t in _run(monkeypatch, tables)["teams"] for p in t["players"])


def test_an_fa_copy_whose_salary_in_the_price_list_is_not_a_number_has_no_price(monkeypatch):
    tables = _tables()
    tables["fact_salary_price_list"].loc[tables["fact_salary_price_list"]["scorer_id"] == "s12", "salary"] = float("nan")
    t1 = _players(_run(monkeypatch, tables), "T1")
    assert t1["s12"]["price"] is None, "a NaN salary is no price, never zero"
    assert t1["s1"]["price"] == 7.0


def test_choice_kind_is_fa_keep_for_an_fa_copy_and_null_for_every_other_contract(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert {s for s, p in t1.items() if p["choice_kind"] == "fa_keep"} == {"s1", "s12", "s7"}
    assert t1["s3"]["contract_id"] == "2nd" and t1["s3"]["choice_kind"] is None, "the Year-2 kind waits for #560"


def test_a_player_has_the_moves_of_the_two_lists_of_its_own_team_and_none_of_the_decision_list(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert t1["s4"]["moves"] == [
        {"list_name": "minor-to-1st", "move_to": "1st", "reason": "Past 20 games", "status": "Due within 7 days"},
        {"list_name": "expiring", "move_to": "Tag", "reason": "Contract ends", "status": "Due now"}]
    assert [m["list_name"] for m in t1["s5"]["moves"]] == ["minor-to-1st"]
    assert t1["s3"]["moves"] == [], "a decision row is left out"
    assert _players(_run(monkeypatch), "T2")["s8"]["moves"] == []
    assert "s-gone" not in t1


def test_due_is_true_for_a_move_or_a_choice_kind_and_false_otherwise(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert {s for s, p in t1.items() if p["due"]} == {"s1", "s12", "s7", "s4", "s5"}


def test_no_move_table_rows_gives_no_moves_and_a_due_fa_copy_only(monkeypatch):
    tables = _tables()
    tables["fact_contract_move"] = tables["fact_contract_move"].iloc[0:0]
    t1 = _players(_run(monkeypatch, tables), "T1")
    assert all(p["moves"] == [] for p in t1.values())
    assert {s for s, p in t1.items() if p["due"]} == {"s1", "s12", "s7"}


def test_players_are_in_offense_then_defense_order_and_a_team_roster_is_one_list(monkeypatch):
    t1 = _team(_run(monkeypatch), "T1")
    assert [p["scorer_id"] for p in t1["players"]] == [
        "s3",
        "s12", "s1", "s2", "s11", "s10",
        "s4", "s5",
        "s7", "s6"]


def test_within_a_position_the_highest_price_comes_first_then_salary_then_name(monkeypatch):
    wr = [p for p in _team(_run(monkeypatch), "T1")["players"] if p["position"] == "WR"]
    assert [(p["scorer_id"], p["price"], p["salary"]) for p in wr] == [
        ("s12", 8.5, 1.0), ("s1", 7.0, 5.0), ("s2", None, 9.0), ("s11", None, 6.0), ("s10", None, 6.0)]
    assert [p["name"] for p in wr[3:]] == ["Abe Able", "Wes West"], "a tie on salary goes by name"


def test_a_tie_on_everything_goes_by_scorer_id_and_a_null_salary_comes_last_of_its_price(monkeypatch):
    tables = _tables()
    tables["fact_fantasy_teams"] = pd.DataFrame(_roster_rows()[:0] + [
        {"team_key": "T1", "scorer_id": s, "gsis_id": None, "contract_id": "1st", "contract_value": v,
         "roster_slot": "Bench", "season": "2026-2027", "ledger_captured_at": pd.NaT}
        for s, v in (("s2", 4.0), ("s1", 4.0), ("s3", float("nan")))])
    tables["dim_fantrax_crosswalk"] = pd.DataFrame({
        "scorer_id": ["s1", "s2", "s3"], "player_name": ["Same Name"] * 3, "position_raw": ["RB"] * 3,
        "nfl_team": ["AAA"] * 3})
    assert [p["scorer_id"] for p in _team(_run(monkeypatch, tables), "T1")["players"]] == ["s1", "s2", "s3"]


def test_a_copy_with_no_known_position_comes_last_and_is_in_no_range(monkeypatch):
    out = _run(monkeypatch)
    t1 = _team(out, "T1")["players"]
    assert [p["scorer_id"] for p in t1[-2:]] == ["s7", "s6"], "no position at all, then a position the table lacks"
    assert [p["position"] for p in t1[-2:]] == [None, None]
    assert all(g["high"] != 2.0 for g in out["salary_range"].values()), "the 2.0 of the no-position copy is in no range"
    assert out["salary_range"]["DL"]["high"] == 4.0


def test_a_position_comes_from_the_player_table_and_else_the_first_of_the_crosswalks(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert t1["s5"]["position"] == "DL", "DL,LB gives the first position"
    assert t1["s5"]["name"] == "Cal Crosswalk" and t1["s5"]["nfl_team"] == "XYZ"
    assert t1["s1"]["position"] == "WR" and t1["s1"]["nfl_team"] == "AAA", "the player table comes first"
    assert _players(_run(monkeypatch), "T2")["s8"]["position"] == "DL", "a raw position goes to its group"
    assert t1["s7"]["name"] is None and t1["s7"]["nfl_team"] is None


def test_a_copy_the_crosswalk_alone_knows_keeps_its_group_when_the_player_row_has_no_position(monkeypatch):
    tables = _tables()
    tables["dim_nfl_players"].loc[tables["dim_nfl_players"]["gsis_id"] == "g3", "position"] = None
    tables["dim_fantrax_crosswalk"] = pd.concat([tables["dim_fantrax_crosswalk"], pd.DataFrame({
        "scorer_id": ["s3"], "player_name": ["Other"], "position_raw": ["QB,RB"], "nfl_team": ["ZZZ"]})])
    p = _players(_run(monkeypatch, tables), "T1")["s3"]
    assert (p["name"], p["position"]) == ("Robin Example", "QB")


def test_the_salary_range_of_a_group_is_the_lowest_median_and_highest_over_the_league(monkeypatch):
    rng = _run(monkeypatch)["salary_range"]
    assert rng["WR"] == {"low": 1.0, "median": 6.0, "high": 9.0}, "no NaN salary and no copy of an unlisted team is in"
    assert rng["DL"] == {"low": 0.5, "median": 2.0, "high": 4.0}
    assert rng["QB"] == {"low": 3.0, "median": 3.0, "high": 3.0}


def test_a_group_with_no_copy_has_null_for_all_three_and_the_groups_come_in_display_order(monkeypatch):
    rng = _run(monkeypatch)["salary_range"]
    assert list(rng) == ["QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB", "ST", "Pick"]
    for group in ("RB", "TE", "LB", "DB", "OL", "ST", "Pick"):
        assert rng[group] == {"low": None, "median": None, "high": None}


def test_positions_lists_the_seven_roster_positions_with_their_side_in_display_order_and_no_other_group(monkeypatch):
    # dim_position also holds OL, ST and Pick, and the salary range keeps them; the Position row of the page does not
    # take them, so the last missing position of a side can turn into the side (as routers/overview.py limits its list).
    assert list(_run(monkeypatch)["salary_range"]) == ["QB", "RB", "WR", "TE", "OL", "DL", "LB", "DB", "ST", "Pick"]
    assert _run(monkeypatch)["positions"] == [
        {"position": "QB", "side": "offense"}, {"position": "RB", "side": "offense"},
        {"position": "WR", "side": "offense"}, {"position": "TE", "side": "offense"},
        {"position": "DL", "side": "defense"}, {"position": "LB", "side": "defense"},
        {"position": "DB", "side": "defense"}]


def test_a_side_missing_from_dim_position_is_null_and_the_group_stays(monkeypatch):
    tables = _tables()
    tables["dim_position"].loc[tables["dim_position"]["position_raw"] == "TE", "side_of_ball"] = None
    out = _run(monkeypatch, tables)["positions"]
    assert {"position": "TE", "side": None} in out
    assert [p["position"] for p in out] == ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]


def test_a_dim_position_with_no_side_column_gives_every_side_null(monkeypatch):
    tables = _tables()
    tables["dim_position"] = tables["dim_position"].drop(columns=["side_of_ball"])
    out = _run(monkeypatch, tables)["positions"]
    assert [p["position"] for p in out] == ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]
    assert all(p["side"] is None for p in out)


def test_the_expiring_list_opens_seven_days_before_the_end_of_the_last_period_of_the_season(monkeypatch):
    assert _run(monkeypatch)["expiring_opens_on"] == "2027-01-03"


def test_no_period_for_the_season_gives_a_null_day_never_a_guess(monkeypatch):
    tables = _tables()
    tables["dim_scoring_period"] = tables["dim_scoring_period"][tables["dim_scoring_period"]["season_id"] != "2026-2027"]
    out = _run(monkeypatch, tables)
    assert "expiring_opens_on" in out and out["expiring_opens_on"] is None
    assert [t["team_key"] for t in out["teams"]] == ["T1", "T2", "T3"]


def test_the_window_is_the_seven_days_of_the_etl_lists_and_so_are_the_list_names():
    sys.path.insert(0, str(REPO / "notebooks"))
    import etl_contract_moves as moves
    assert contracts.SOON_DAYS == moves.SOON_DAYS
    assert set(contracts.MOVE_LISTS) == {moves.LIST_MINOR, moves.LIST_EXPIRING}
    assert contracts.FA_CONTRACT == moves.FA and contracts.FA_KIND == "fa_keep"


def test_a_team_carries_its_fantrax_team_id_and_null_where_the_dimension_has_none(monkeypatch):
    out = _run(monkeypatch)
    assert [(t["team_key"], t["fantrax_team_id"]) for t in out["teams"]] == [("T1", "fx1"), ("T2", "fx2"), ("T3", None)]


def _with_copies(tables, rows):
    """The roster with more copies on T1: (scorer_id, gsis_id, contract_id)."""
    more = pd.DataFrame([{"team_key": "T1", "scorer_id": s, "gsis_id": g, "contract_id": c, "contract_value": 1.0,
                          "roster_slot": "Minors", "season": "2026-2027",
                          "ledger_captured_at": pd.Timestamp("2026-12-03T15:00:00", tz="UTC"),
                          "roster_captured_at": ROSTER_READ} for s, g, c in rows])
    tables["fact_fantasy_teams"] = pd.concat([tables["fact_fantasy_teams"], more], ignore_index=True)
    return tables


def test_a_copy_on_a_minor_list_row_carries_the_games_played_the_limit_and_what_is_left(monkeypatch):
    out = _run(monkeypatch)
    t1 = _players(out, "T1")
    assert t1["s4"]["minor_games"] == {"played": 18, "limit": 20, "left": 2}, "the newest capture, not the older one"
    assert out["minor_games_as_of"] == "2026-12-27"


def test_a_copy_is_given_games_only_when_it_is_on_minor_or_on_the_minor_to_1st_list(monkeypatch):
    t1 = _players(_run(monkeypatch), "T1")
    assert t1["s6"]["minor_games"] is None, "a 1st-contract copy with a count and no row has none"
    assert t1["s2"]["minor_games"] is None and t1["s1"]["minor_games"] is None
    assert t1["s3"]["minor_games"] is None, "a decision row is no minor-to-1st row"
    assert all(p["minor_games"] is None for p in _players(_run(monkeypatch), "T2").values())


def test_a_minor_with_no_count_has_the_limit_and_null_played_and_left(monkeypatch):
    s5 = _players(_run(monkeypatch), "T1")["s5"]
    assert s5["minor_games"] == {"played": None, "limit": 20, "left": None}, "no gsis_id: no count, never zero"


def test_a_minor_with_a_count_on_a_contract_minor_and_no_list_row_has_it(monkeypatch):
    tables = _with_copies(_tables(), [("s40", "g3", "Minor")])
    assert _players(_run(monkeypatch, tables), "T1")["s40"]["minor_games"] == {"played": 40, "limit": 20, "left": 0}


def test_what_is_left_is_never_below_zero_and_zero_games_is_a_count(monkeypatch):
    tables = _with_copies(_tables(), [("s41", "g3", "Minor"), ("s42", "g11", "Minor")])
    tables["fact_nfl_minor_eligibility"] = _eligibility([("g3", "2026-12-27", 23), ("g11", "2026-12-27", 0)])
    t1 = _players(_run(monkeypatch, tables), "T1")
    assert t1["s41"]["minor_games"] == {"played": 23, "limit": 20, "left": 0}
    assert t1["s42"]["minor_games"] == {"played": 0, "limit": 20, "left": 20}


def test_a_player_the_newest_capture_does_not_hold_has_no_count_even_if_an_older_one_does(monkeypatch):
    tables = _with_copies(_tables(), [("s43", "g9", "Minor")])
    assert _players(_run(monkeypatch, tables), "T1")["s43"]["minor_games"] == {"played": None, "limit": 20, "left": None}


def test_a_roster_id_replaced_by_a_newer_one_is_looked_up_by_the_newest_id(monkeypatch):
    tables = _with_copies(_tables(), [("s44", "g-old", "Minor")])
    tables["fact_nfl_minor_eligibility"] = _eligibility([("g-new", "2026-12-27", 7)])
    assert _players(_run(monkeypatch, tables), "T1")["s44"]["minor_games"] == {"played": 7, "limit": 20, "left": 13}


@pytest.mark.parametrize("old, new, played", [(5, 7, 7), (9, 7, 9)])
def test_a_player_holding_two_ids_in_the_newest_capture_has_the_larger_count(monkeypatch, old, new, played):
    tables = _with_copies(_tables(), [("s45", "g-new", "Minor")])
    tables["fact_nfl_minor_eligibility"] = _eligibility([("g-old", "2026-12-27", old), ("g-new", "2026-12-27", new)])
    assert _players(_run(monkeypatch, tables), "T1")["s45"]["minor_games"]["played"] == played


def test_a_chain_of_links_is_followed_to_the_newest_id_like_the_etls_own_map(monkeypatch):
    sys.path.insert(0, str(REPO / "notebooks"))
    import etl_helpers as etl
    links = pd.DataFrame({"old_gsis_id": ["a", "b"], "new_gsis_id": ["b", "c"]})
    ids = pd.Series(["a", "b", "c", "z", None])
    assert contracts.da.current_gsis(ids, links).tolist()[:4] == etl.current_gsis(ids, links).tolist()[:4] == ["c", "c", "c", "z"]
    assert contracts.da.current_gsis(ids, links).isna().tolist() == [False, False, False, False, True]
    assert contracts.da.current_gsis(ids, links.iloc[0:0]).tolist()[:4] == ["a", "b", "c", "z"]


def test_a_loop_in_the_links_does_not_hang_the_file(monkeypatch):
    tables = _with_copies(_tables(), [("s46", "ga", "Minor")])
    tables["dim_gsis_link"] = pd.DataFrame({"old_gsis_id": ["ga", "gb"], "new_gsis_id": ["gb", "ga"]})
    tables["fact_nfl_minor_eligibility"] = _eligibility([("ga", "2026-12-27", 4)])
    assert _players(_run(monkeypatch, tables), "T1")["s46"]["minor_games"]["limit"] == 20


def test_no_eligibility_rows_give_a_null_day_and_null_counts_never_a_guess(monkeypatch):
    tables = _tables()
    tables["fact_nfl_minor_eligibility"] = tables["fact_nfl_minor_eligibility"].iloc[0:0]
    out = _run(monkeypatch, tables)
    assert "minor_games_as_of" in out and out["minor_games_as_of"] is None
    assert _players(out, "T1")["s4"]["minor_games"] == {"played": None, "limit": 20, "left": None}


def test_the_day_of_the_counts_is_the_newest_capture_date_as_an_iso_day_even_from_a_timestamp(monkeypatch):
    tables = _tables()
    tables["fact_nfl_minor_eligibility"]["capture_date"] = pd.to_datetime(tables["fact_nfl_minor_eligibility"]["capture_date"])
    assert _run(monkeypatch, tables)["minor_games_as_of"] == "2026-12-27"


def test_the_games_limit_is_the_one_of_the_etls_minors_eligibility_step():
    import importlib
    sys.path.insert(0, str(REPO / "notebooks"))
    step = importlib.import_module("02j_nflverse_minor_eligibility")
    assert contracts.GAMES_LIMIT == step.GAMES_LIMIT == 20
    assert contracts.da.MINOR_CONTRACT == "Minor"


def test_an_unknown_season_gives_no_season_no_price_and_an_empty_file_is_still_a_file(monkeypatch):
    tables = _tables()
    tables["fact_fantasy_teams"] = tables["fact_fantasy_teams"].iloc[0:0]
    out = _run(monkeypatch, tables)
    assert out["season_id"] is None and out["price_season"] is None and out["expiring_opens_on"] is None
    assert [len(t["players"]) for t in out["teams"]] == [0, 0, 0]
    assert all(g == {"low": None, "median": None, "high": None} for g in out["salary_range"].values())


def test_the_payload_is_browser_strict_json_through_the_exporters_own_writer(monkeypatch, tmp_path):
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
    assert _players(parsed, "T2")["s9"]["salary"] is None
    assert _team(parsed, "T1")["seasons"][0]["cap_room"] is None
    assert _players(parsed, "T1")["s1"]["price"] == 7.0


def test_the_exporter_writes_contracts_json_from_the_router_and_prints_its_counts():
    src = (REPO / "mouserat_trade-bud" / "export_static.py").read_text(encoding="utf-8")
    assert re.search(r"^from routers import contracts as contracts_router", src, flags=re.M)
    assert "contracts_router.contracts()" in src
    assert '_write_json(data_dir / "contracts.json"' in src
    assert re.search(r"\[ok\] contracts\.json .*teams.*players.*moves", src.replace("\n", " "))


def test_the_local_dev_server_includes_the_contracts_router():
    text = (_BACKEND / "main.py").read_text(encoding="utf-8")
    assert re.search(r"^from routers import .*\bcontracts\b", text, flags=re.M)
    assert "app.include_router(contracts.router)" in text


def test_the_readme_lists_the_router_and_the_file():
    text = (REPO / "mouserat_trade-bud" / "README.md").read_text(encoding="utf-8")
    assert "contracts" in text and "data/contracts.json" in text


def test_the_dev_server_serves_the_route():
    if not hasattr(sys.modules["fastapi"], "FastAPI"):
        pytest.skip("the real fastapi is not installed")
    import importlib.util
    spec = importlib.util.spec_from_file_location("trade_bud_dev_server_contracts", _BACKEND / "main.py")
    server = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(server)
    assert "/contracts/roster" in {route.path for route in server.app.routes}


PUBLISHED = [
    _label("T1", "s1", "FA", "kept", "X", 7.0),
    _label("T1", "s12", "FA", "kept", "X", None),
    _label("T1", "s7", "FA", "let_go", None, None),
    _label("T1", "s2", "1st", None, "2nd", 9.0),
    _label("T3", "s300", "FA", "kept", "X", 5.0),
    _label("T2", "s8", "1st", None, "2nd", 2.0),
]


def _published(monkeypatch, rows=PUBLISHED):
    tables = _tables()
    tables["fact_rollover_label"] = _labels(rows)
    return _run(monkeypatch, tables)


def _room(out, key):
    return _team(out, key)["next_cap_room_after_kept"]


def test_a_copy_carries_its_published_row_and_a_copy_with_none_carries_null(monkeypatch):
    out = _published(monkeypatch)
    t1 = _players(out, "T1")
    assert t1["s1"]["rollover"] == {"decision": "kept", "contract_next": "X", "salary_next": 7.0, "action": None}
    assert t1["s7"]["rollover"] == {"decision": "let_go", "contract_next": None, "salary_next": None, "action": None}
    assert t1["s2"]["rollover"] == {"decision": None, "contract_next": "2nd", "salary_next": 9.0, "action": None}
    assert t1["s3"]["rollover"] is None, "a copy claimed since the last run has no row"
    assert out["rollover_as_of"] == "2026-12-27"


def test_the_day_of_the_rows_is_the_day_of_the_roster_read_not_of_the_ledger(monkeypatch):
    out = _published(monkeypatch)
    assert out["dead_money_as_of"] == "2026-12-03", "the ledger's day is another day, and stays its own field"
    assert out["rollover_as_of"] == "2026-12-27" != out["dead_money_as_of"]


def test_the_day_is_the_oldest_roster_read_on_the_leagues_eastern_clock_and_none_with_no_read(monkeypatch):
    tables = _tables()
    tables["fact_rollover_label"] = _labels(PUBLISHED)
    roster = tables["fact_fantasy_teams"].copy()
    roster.loc[roster.index[0], "roster_captured_at"] = pd.Timestamp("2026-12-26T02:00:00", tz="UTC")
    tables["fact_fantasy_teams"] = roster
    assert _run(monkeypatch, tables)["rollover_as_of"] == "2026-12-25", "21:00 Eastern on the 25th"
    tables["fact_fantasy_teams"] = roster.assign(roster_captured_at=pd.NaT)
    assert _run(monkeypatch, tables)["rollover_as_of"] is None, "no read time, no day: never the ledger's"


def test_an_empty_table_gives_no_row_no_day_and_no_cap_room_figure(monkeypatch):
    out = _run(monkeypatch)
    assert all(p["rollover"] is None for t in out["teams"] for p in t["players"])
    assert out["rollover_as_of"] is None
    assert [t["next_cap_room_after_kept"] for t in out["teams"]] == [None, None, None]


def test_the_row_is_joined_on_the_season_and_the_team_as_well_as_the_player(monkeypatch):
    over = _published(monkeypatch, [_label("T1", "s1", "FA", "kept", "X", 7.0, season="2025-2026")])
    assert _players(over, "T1")["s1"]["rollover"] is None, "rows of a season that is over match no copy of this one"
    assert over["rollover_as_of"] is None and _room(over, "T1") is None
    other = _published(monkeypatch, [_label("T2", "s1", "FA", "kept", "X", 7.0)])
    assert _players(other, "T1")["s1"]["rollover"] is None, "the same scorer on another team is not this copy"


def test_an_unexpected_decision_or_label_is_written_as_empty_and_action_stays_only_where_there_is_no_decision(monkeypatch):
    out = _published(monkeypatch, [
        _label("T1", "s1", "FA", "maybe", "ZZ", 7.0, action="Set by hand"),
        _label("T1", "s12", "FA", "kept", "X", 7.0, action="Release to the pool before the day"),
        _label("T1", "s7", "FA", "", "  ", None, action=" Check by hand: another team kept him "),
        _label("T1", "s2", "1st", None, "2nd", 9.0, action=float("nan"))])
    t1 = _players(out, "T1")
    assert t1["s1"]["rollover"] == {"decision": None, "contract_next": None, "salary_next": 7.0, "action": "Set by hand"}
    assert t1["s12"]["rollover"]["action"] is None, "no other row shows the commissioners' instruction"
    assert t1["s7"]["rollover"] == {"decision": None, "contract_next": None, "salary_next": None,
                                    "action": "Check by hand: another team kept him"}
    assert t1["s2"]["rollover"]["action"] is None


def test_a_copy_with_a_published_decision_is_due_whatever_its_label_is_today(monkeypatch):
    out = _published(monkeypatch, [_label("T1", "s6", "X", "kept", "X", 1.0), _label("T1", "s2", "1st", None, "2nd", 9.0)])
    t1 = _players(out, "T1")
    assert t1["s6"]["contract_id"] == "1st" and t1["s6"]["choice_kind"] is None and t1["s6"]["due"] is True
    assert t1["s2"]["due"] is False, "a label with no decision is not a decision"


def test_the_four_decisions_are_the_check_of_the_published_table():
    text = (REPO / "docs" / "data_model.yml").read_text(encoding="utf-8")
    (words,) = re.findall(r'name: fact_rollover_label\n(?:.*\n)*?\s+- "decision IN \(([^)]*)\)"', text)
    assert tuple(w.strip().strip("'") for w in words.split(",")) == contracts.DECISIONS


def test_the_cap_room_after_the_kept_free_agents_takes_their_prices_off_each_teams_next_season(monkeypatch):
    out = _published(monkeypatch, [r for r in PUBLISHED if r["scorer_id"] != "s12"])
    assert _room(out, "T1") == {"value": 33.0, "unpriced": []}
    assert _room(out, "T3") == {"value": 35.0, "unpriced": []}, "another team's kept player counts too"
    assert _room(out, "T2") == {"value": None, "unpriced": []}, "a team with no next season row has no figure"


def test_a_kept_player_with_no_price_makes_the_figure_unknown_and_is_named(monkeypatch):
    room = _room(_published(monkeypatch), "T1")
    assert room == {"value": None, "unpriced": ["Vic Vee"]}


def test_a_kept_player_relabelled_early_to_x_still_has_his_price_taken_off(monkeypatch):
    out = _published(monkeypatch, [_label("T1", "s1", "X", "kept", "X", 7.0)])
    assert _room(out, "T1") == {"value": 33.0, "unpriced": []}, "X is year 1 of 1: next season's row does not count it"
    unpriced = _published(monkeypatch, [_label("T1", "s12", "X", "kept", "X", None)])
    assert _room(unpriced, "T1") == {"value": None, "unpriced": ["Vic Vee"]}


def test_a_kept_copy_on_a_label_that_carries_into_next_season_is_not_taken_off_again(monkeypatch):
    out = _published(monkeypatch, [_label("T1", "s5", "Minor", "kept", "X", 7.0), _label("T1", "s12", "Minor", "kept", "X", None)])
    assert _room(out, "T1") == {"value": 40.0, "unpriced": []}, "already in the next season row, priced or not"
    termed = _published(monkeypatch, [_label("T1", "s3", "1st", "kept", "X", 7.0)])
    assert _room(termed, "T1") == {"value": 40.0, "unpriced": []}, "a termed contract with a year to come carries too"


def test_the_test_contract_table_gives_x_one_year_of_one_like_the_real_one():
    terms = _tables()["dim_contract"].set_index("contract_id")
    assert (terms.at["X", "contract_year"], terms.at["X", "total_years"]) == (1, 1)


def test_a_team_with_rows_and_no_kept_player_has_its_published_figure(monkeypatch):
    assert _room(_published(monkeypatch), "T3")["value"] == 35.0
    out = _published(monkeypatch, [_label("T1", "s2", "1st", None, "2nd", 9.0), _label("T1", "s7", "FA", "let_go", None, None)])
    assert _room(out, "T1") == {"value": 40.0, "unpriced": []}
    assert _room(out, "T3") is None, "no row, no figure"


WRITTEN_WHILE_OPEN = [
    _label("T1", "s1", "FA", None, None, None, action="Wait: the FA keep window is still open"),
    _label("T1", "s12", "FA", None, None, None, action="Wait: the FA keep window is still open"),
    _label("T1", "s7", "FA", None, None, None, action="Wait: the FA keep window is still open"),
    _label("T1", "s2", "1st", None, "2nd", 9.0),
    _label("T1", "s5", "Minor", None, "Minor", 0.5),
    _label("T3", "s300", "FA", None, None, None, action="Wait: the FA keep window is still open"),
]


def test_rows_written_while_the_window_was_open_are_no_decision_and_a_free_agent_copy_counts_as_one_with_no_row(monkeypatch):
    out = _published(monkeypatch, WRITTEN_WHILE_OPEN)
    t1 = _players(out, "T1")
    assert [t1[s]["rollover"] for s in ("s1", "s12", "s7")] == [None, None, None], "no action line, no 'wait'"
    assert t1["s2"]["rollover"] == {"decision": None, "contract_next": "2nd", "salary_next": 9.0, "action": None}
    assert t1["s5"]["rollover"]["contract_next"] == "Minor", "a copy that is not a free agent depends on no decision"
    assert t1["s1"]["due"] is True and t1["s12"]["choice_kind"] == "fa_keep"


def test_while_no_row_holds_a_decision_the_cap_room_stands_as_before_the_choices(monkeypatch):
    out = _published(monkeypatch, WRITTEN_WHILE_OPEN)
    assert [t["next_cap_room_after_kept"] for t in out["teams"]] == [None, None, None]
    tables = _tables()
    tables["fact_rollover_label"] = _labels(WRITTEN_WHILE_OPEN)
    monkeypatch.setattr(contracts.da, "read_parquet", lambda name: tables[name])
    assert contracts.da.next_cap_room_after_kept_free_agents("2026-2027") == {}


def test_a_decision_outside_the_four_words_is_not_a_published_decision(monkeypatch):
    out = _published(monkeypatch, [_label("T1", "s1", "FA", "maybe", None, None), _label("T1", "s7", "FA", " ", None, None)])
    assert _players(out, "T1")["s1"]["rollover"] is None and _room(out, "T1") is None


def test_with_only_free_agent_rows_and_no_decision_no_day_is_named(monkeypatch):
    out = _published(monkeypatch, [_label("T1", "s1", "FA", None, None, None, action="Wait: the FA keep window is still open")])
    assert out["rollover_as_of"] is None, "no copy carries a row, so no day is named"


def test_once_any_row_holds_a_decision_an_empty_decision_is_as_the_ticket_says(monkeypatch):
    out = _published(monkeypatch, WRITTEN_WHILE_OPEN + [_label("T3", "s301", "FA", "let_go", None, None)])
    t1 = _players(out, "T1")
    assert t1["s1"]["rollover"] == {"decision": None, "contract_next": None, "salary_next": None,
                                    "action": "Wait: the FA keep window is still open"}
    assert _room(out, "T1") == {"value": 40.0, "unpriced": []}
    assert out["rollover_as_of"] == "2026-12-27"


def test_the_figure_function_reads_the_season_it_is_given_and_none_gives_nothing(monkeypatch):
    tables = _tables()
    tables["fact_rollover_label"] = _labels(PUBLISHED)
    monkeypatch.setattr(contracts.da, "read_parquet", lambda name: tables[name])
    assert contracts.da.next_cap_room_after_kept_free_agents(None) == {}
    assert contracts.da.next_cap_room_after_kept_free_agents("2025-2026") == {}
    assert contracts.da.next_cap_room_after_kept_free_agents("2026-2027")["T3"] == {"value": 35.0, "unpriced": []}
    assert contracts.da.next_cap_room_after_kept_free_agents("2026-2027")["T1"] == {"value": None, "unpriced": ["s12"]}


def test_the_published_rows_reach_the_file_as_strict_json(monkeypatch, tmp_path):
    src = (REPO / "mouserat_trade-bud" / "export_static.py").read_text(encoding="utf-8")
    ns = {"json": json, "Path": Path, "pd": pd}
    exec(src[src.index("def _nulls_for_nan"): src.index("def export(")], ns)
    rows = [dict(r, salary_next=float("nan")) if r["scorer_id"] == "s12" else r for r in PUBLISHED]
    path = tmp_path / "contracts.json"
    ns["_write_json"](path, _published(monkeypatch, rows))
    parsed = json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda token: pytest.fail(token))
    assert _players(parsed, "T1")["s12"]["rollover"]["salary_next"] is None
    assert _room(parsed, "T1") == {"value": None, "unpriced": ["Vic Vee"]}
