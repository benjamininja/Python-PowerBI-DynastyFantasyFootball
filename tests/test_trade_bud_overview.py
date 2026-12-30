"""GM Desk's overview page, its backend (#999, PR 1): the router and its file, and the trade tool's
team profile on the same age and the same activity counts.

Made-up teams, players, values and days only; no test reads a published table."""
import json
import re
import sys
import types
from datetime import date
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

import data_access as da  # noqa: E402
import positional_strength as ps  # noqa: E402
import profiles  # noqa: E402
from routers import overview, positional  # noqa: E402

POSITIONS = ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]
SEASON, OLDER, NEXT = "S26", "S25", "S27"
TODAY = pd.Timestamp(date.today())


def born(age):
    return TODAY - pd.Timedelta(days=int(age * 365.25))


def player(group, age=25.0, value=None, raw=None):
    return {"group": group, "age": age, "value": value, "raw": raw or group}


def world(teams=("T1", "T2", "T3"), players=None, roster=None, ledger=(), trades=(), no_next_cap=(),
          rank_rows=None, roster_times=None, periods=(), windows=(), divisions=(), moves=(), seasons=None):
    """The tables a backend call reads. roster: [(team, gsis, contract_id)]; ledger:
    [(season_id, event_type, team_key, claim_method)]; trades: [(transaction_id, from, to, pieces, day)];
    periods: [(season_id, period, start_at, end_at, is_playoff)]; windows: [(season_id, choice_kind,
    deadline_at, final_at)]; divisions: [(season_id, conference, division_name)]; moves: [(list_name,
    move_to, status)]; seasons: dim_season's rows when a test needs a different calendar."""
    players = players or {}
    roster = roster or [(teams[0], "unknown", "1st")]  # a roster always has rows, and so a season
    n = len(roster)
    times = roster_times or [pd.Timestamp("2026-12-20T15:00:00", tz="UTC")] * n
    legs = []
    for transaction_id, sender, receiver, pieces, day in trades:
        legs += [(transaction_id, len(legs) + k, sender, receiver, pd.Timestamp(day)) for k in range(pieces)]
    cap_rows = []
    for k, team in enumerate(teams):
        cap_rows.append((team, SEASON, True, 10.0 + k, 1.0, 2.0, 0.0, 100.0 - k))
        if team not in no_next_cap:
            cap_rows.append((team, NEXT, False, 5.0 + k, 0.0, 0.0, 0.0, 60.0 - k))
    return {
        "dim_fantasy_teams": pd.DataFrame({
            "team_key": list(teams), "team_name": [f"Name {t}" for t in teams],
            "conference": ["East" if k % 2 == 0 else "West" for k, _ in enumerate(teams)],
            "division": [f"Div {k % 3}" for k, _ in enumerate(teams)],
            "original_cap": [200.0] * len(teams), "reinvestment_cap": [0.0] * len(teams)}),
        "dim_position": pd.DataFrame({
            "position_raw": POSITIONS, "position_group": POSITIONS,
            "side_of_ball": ["Offense"] * 4 + ["Defense"] * 3,
            "side_of_ball_sort_order": [1, 1, 1, 1, 2, 2, 2], "position_sort_order": [1, 2, 3, 4, 5, 6, 7]}),
        "dim_nfl_players": pd.DataFrame({
            "gsis_id": list(players), "position_group": [p["group"] for p in players.values()],
            "birth_date": [born(p["age"]) for p in players.values()]}),
        "dim_fantrax_crosswalk": pd.DataFrame({
            "gsis_id": list(players), "position_raw": [p["raw"] for p in players.values()]}),
        "fact_fantasy_teams": pd.DataFrame({
            "team_key": [r[0] for r in roster], "gsis_id": [r[1] for r in roster],
            "contract_id": [r[2] for r in roster], "season": [SEASON] * n,
            "roster_captured_at": pd.Series(times, dtype="datetime64[us, UTC]"),
            "ledger_captured_at": pd.Series([pd.Timestamp("2026-11-22T15:30:00", tz="UTC")] * n,
                                            dtype="datetime64[us, UTC]")}),
        "fact_team_cap": pd.DataFrame(
            cap_rows, columns=["team_key", "season_id", "is_current_season", "charged_salary", "ir_salary",
                               "minors_salary", "dead_money", "cap_room"]),
        "dim_season": seasons if seasons is not None else pd.DataFrame({
            "season_id": [OLDER, SEASON, NEXT], "season_start_year": [2025, 2026, 2027],
            "season_fantasy_start_date": pd.to_datetime(["2025-03-01", "2026-03-01", "2027-03-01"]),
            "season_fantasy_end_date": pd.to_datetime(["2026-02-28", "2027-02-28", "2028-02-29"])}),
        "dim_scoring_period": pd.DataFrame(
            list(periods), columns=["season_id", "period", "start_at", "end_at", "is_playoff"]).assign(
                start_at=lambda f: pd.to_datetime(f["start_at"], utc=True),
                end_at=lambda f: pd.to_datetime(f["end_at"], utc=True)),
        "dim_choice_window": pd.DataFrame(
            list(windows), columns=["season_id", "choice_kind", "deadline_at", "final_at"]).assign(
                deadline_at=lambda f: pd.to_datetime(f["deadline_at"], utc=True),
                final_at=lambda f: pd.to_datetime(f["final_at"], utc=True)),
        "dim_division": pd.DataFrame(list(divisions), columns=["season_id", "conference", "division_name"]),
        "fact_contract_move": pd.DataFrame(list(moves), columns=["list_name", "move_to", "status"]),
        "fact_trade_log": pd.DataFrame(
            legs, columns=["transaction_id", "asset_id", "team_key_from", "team_key_to", "event_date"]),
        "fact_roster_transactions": pd.DataFrame(
            list(ledger), columns=["season_id", "event_type", "team_key", "claim_method"]),
        "fact_dynasty_ranking_metrics": pd.DataFrame(
            rank_rows if rank_rows is not None else [("ds_overall_rank", "2026-12-24")],
            columns=["metric_key", "snapshot_date"]).assign(
                snapshot_date=lambda f: pd.to_datetime(f["snapshot_date"])),
    }


def serve(monkeypatch, tables, players=None):
    monkeypatch.setattr(da, "read_parquet", lambda name: tables[name])
    held = {g: p["value"] for g, p in (players or {}).items() if p["value"] is not None}
    monkeypatch.setattr(da, "player_values", lambda stance: pd.DataFrame(
        {"gsis_id": list(held), "value": list(held.values())}))


def run(monkeypatch, **kw):
    tables = world(**kw)
    serve(monkeypatch, tables, kw.get("players"))
    return tables


def claims(season, team, method, count, event="claim"):
    return [(season, event, team, method)] * count


def team_row(out, team):
    return next(t for t in out["teams"] if t["team_key"] == team)


# --- the age ------------------------------------------------------------------------------------

AGES = {"a": player("WR", 24.0), "b": player("WR", 24.0), "c": player("WR", 36.0)}


def test_a_free_agent_moves_the_age_of_the_set_all_and_not_of_the_set_contract(monkeypatch):
    run(monkeypatch, teams=("T1",), players=AGES,
        roster=[("T1", "a", "1st"), ("T1", "b", "2nd"), ("T1", "c", "FA")])
    assert profiles.league_avg_age("contract")["T1"] == pytest.approx(24.0, abs=0.02)
    assert profiles.league_avg_age("all")["T1"] == pytest.approx(28.0, abs=0.02)


def test_a_minor_copy_moves_both_ages(monkeypatch):
    players = {"a": player("WR", 26.0), "b": player("WR", 20.0)}
    run(monkeypatch, teams=("T1",), players=players, roster=[("T1", "a", "1st"), ("T1", "b", "Minor")])
    for chosen in ("contract", "all"):
        assert profiles.league_avg_age(chosen)["T1"] == pytest.approx(23.0, abs=0.02)


def test_a_team_under_25_on_contract_and_over_it_with_free_agents_reads_future_focused(monkeypatch):
    run(monkeypatch, teams=("T1",), players=AGES,
        roster=[("T1", "a", "1st"), ("T1", "b", "2nd"), ("T1", "c", "FA")])
    got = profiles.infer_stance("T1")
    assert got["stance"] == "Future-Focused" and got["stance_confidence"] == "medium"
    assert got["avg_roster_age"] == pytest.approx(24.0, abs=0.02)
    assert profiles.league_avg_age("all")["T1"] > profiles._STANCE_OLD_AGE


def test_a_team_with_only_free_agents_has_no_age_and_reads_balanced(monkeypatch):
    run(monkeypatch, teams=("T1",), players=AGES, roster=[("T1", "c", "FA")])
    assert profiles.infer_stance("T1") == {"stance": "Balanced", "stance_confidence": "low",
                                           "avg_roster_age": None}


def test_the_age_cut_offs_are_the_old_ones():
    assert (profiles._STANCE_YOUNG_AGE, profiles._STANCE_OLD_AGE) == (25.0, 27.5)
    assert (profiles._STANCE_YOUNG_AGE_HIGH, profiles._STANCE_OLD_AGE_HIGH) == (23.0, 30.0)


def test_an_unknown_set_raises_value_error(monkeypatch):
    run(monkeypatch, teams=("T1",), players=AGES, roster=[("T1", "a", "1st")])
    with pytest.raises(ValueError):
        profiles.league_avg_age("everyone")


# --- the activity -------------------------------------------------------------------------------

def test_one_trade_of_twelve_pieces_counts_like_six_trades_of_two(monkeypatch):
    trades = [("big", "T1", "T9", 12, "2026-06-01")] + [(f"s{k}", "T2", "T9", 2, "2026-06-02") for k in range(6)]
    run(monkeypatch, teams=("T1", "T2", "T3", "T4"), trades=trades)
    act = profiles.league_activity()
    assert (act.loc["T1", "pieces_out"], act.loc["T2", "pieces_out"]) == (12, 12)
    assert (act.loc["T1", "trade_count"], act.loc["T2", "trade_count"]) == (1, 6)
    assert act.loc["T1", "activity_score"] == act.loc["T2", "activity_score"]
    assert act.loc["T1", "activity"] == act.loc["T2", "activity"] == "active"


def test_pieces_in_and_out_are_counted_for_each_side_of_a_trade(monkeypatch):
    run(monkeypatch, teams=("T1", "T2", "T3"), trades=[("x", "T1", "T2", 3, "2026-06-01"),
                                                        ("y", "T2", "T1", 1, "2026-06-02")])
    act = profiles.league_activity()
    assert act.loc["T1", ["pieces_out", "pieces_in", "trade_count"]].tolist() == [3, 1, 2]
    assert act.loc["T2", ["pieces_out", "pieces_in", "trade_count"]].tolist() == [1, 3, 2]
    assert act.loc["T3", ["pieces_out", "pieces_in", "trade_count"]].tolist() == [0, 0, 0]


def test_the_three_counts_weigh_the_same(monkeypatch):
    teams = tuple(f"T{k}" for k in range(1, 7))
    ledger = claims(SEASON, "T2", "waiver", 5) + claims(SEASON, "T3", "free_agent", 5)
    run(monkeypatch, teams=teams, trades=[("x", "T1", "T9", 5, "2026-06-01")], ledger=ledger)
    act = profiles.league_activity()
    assert act.loc["T1", "activity_score"] == act.loc["T2", "activity_score"] == act.loc["T3", "activity_score"]
    assert act.loc[["T1", "T2", "T3"], "activity"].tolist() == ["active"] * 3
    assert act.loc[["T4", "T5", "T6"], "activity"].tolist() == ["inactive"] * 3


def test_tied_teams_get_the_same_level_and_a_team_with_no_move_is_inactive(monkeypatch):
    teams = tuple(f"T{k}" for k in range(1, 7))
    ledger = (claims(SEASON, "T1", "waiver", 6) + claims(SEASON, "T2", "waiver", 2)
              + claims(SEASON, "T3", "waiver", 2) + claims(SEASON, "T4", "free_agent", 1, "drop"))
    run(monkeypatch, teams=teams, ledger=ledger)
    act = profiles.league_activity()
    assert act.loc["T2", "activity_score"] == act.loc["T3", "activity_score"]
    assert act.loc["T2", "activity"] == act.loc["T3", "activity"]
    assert act.loc[["T5", "T6"], "activity"].tolist() == ["inactive", "inactive"]
    assert act.loc[["T5", "T6"], "activity_score"].tolist() == [act.loc["T5", "activity_score"]] * 2
    assert act.loc["T1", "activity"] == "active"
    assert act.loc["T4", "activity"] in ("active", "occasional")


def test_the_level_is_active_at_or_above_the_last_team_of_the_top_third_and_occasional_below(monkeypatch):
    teams = tuple(f"T{k}" for k in range(1, 10))
    ledger = []
    for k, team in enumerate(teams[:6]):
        ledger += claims(SEASON, team, "waiver", 9 - k)
    run(monkeypatch, teams=teams, ledger=ledger)
    act = profiles.league_activity()
    assert act["activity"].tolist() == ["active"] * 3 + ["occasional"] * 3 + ["inactive"] * 3
    cut = act["activity_score"].sort_values(ascending=False).iloc[2]
    assert (act["activity_score"][act["activity"] == "active"] >= cut).all()


def test_every_team_tied_at_the_cut_is_active(monkeypatch):
    teams = tuple(f"T{k}" for k in range(1, 7))
    ledger = []
    for team in teams[:4]:
        ledger += claims(SEASON, team, "waiver", 5)
    ledger += claims(SEASON, "T5", "waiver", 1)
    run(monkeypatch, teams=teams, ledger=ledger)
    act = profiles.league_activity()
    assert act["activity"].tolist() == ["active"] * 4 + ["occasional", "inactive"]


def test_a_claim_and_the_drop_made_with_it_are_two_moves_and_a_drop_alone_is_none(monkeypatch):
    ledger = claims(SEASON, "T1", "waiver", 2) + claims(SEASON, "T1", "waiver", 2, "drop")
    ledger += [(SEASON, "drop", "T1", None)] * 3 + [(SEASON, "trade", "T1", None)] * 3
    ledger += claims(SEASON, "T1", "free_agent", 1)
    run(monkeypatch, teams=("T1", "T2"), ledger=ledger)
    act = profiles.league_activity()
    assert act.loc["T1", ["waiver_moves", "free_agent_moves"]].tolist() == [4, 1]


def test_a_trade_and_a_claim_of_another_season_count_for_nothing(monkeypatch):
    ledger = claims(OLDER, "T1", "waiver", 5) + claims(NEXT, "T1", "free_agent", 5) + claims(SEASON, "T1", "waiver", 1)
    trades = [("a", "T1", "T2", 2, "2026-02-28 23:59:59"), ("b", "T1", "T2", 2, "2027-03-01 00:00:00")]
    run(monkeypatch, teams=("T1", "T2", "T3"), ledger=ledger, trades=trades)
    act = profiles.league_activity()
    assert act.loc["T1", ["pieces_out", "pieces_in", "trade_count", "waiver_moves", "free_agent_moves"]].tolist() \
        == [0, 0, 0, 1, 0]
    assert act.loc["T2", ["pieces_out", "pieces_in"]].tolist() == [0, 0]


def test_a_trade_on_the_first_and_one_on_the_last_day_of_the_season_count(monkeypatch):
    trades = [("first", "T1", "T2", 1, "2026-03-01 00:00:00"), ("last", "T1", "T2", 2, "2027-02-28 20:15:00")]
    run(monkeypatch, teams=("T1", "T2", "T3"), trades=trades)
    act = profiles.league_activity()
    assert act.loc["T1", ["pieces_out", "trade_count"]].tolist() == [3, 2]
    assert act.loc["T2", "pieces_in"] == 3


def test_the_season_is_the_newest_one_of_the_roster(monkeypatch):
    tables = run(monkeypatch, teams=("T1", "T2"), players={"a": player("WR")}, roster=[("T1", "a", "1st")],
                 ledger=claims(OLDER, "T1", "waiver", 4) + claims(SEASON, "T1", "waiver", 2))
    tables["fact_fantasy_teams"] = pd.concat([
        tables["fact_fantasy_teams"].assign(season=OLDER), tables["fact_fantasy_teams"]], ignore_index=True)
    assert profiles.league_activity().loc["T1", "waiver_moves"] == 2


def test_the_trade_line_is_tiered_on_pieces_by_the_rank_rule(monkeypatch):
    teams = tuple(f"T{k}" for k in range(1, 7))
    trades = [(f"t{k}", team, "T9", pieces, "2026-06-01")
              for k, (team, pieces) in enumerate(zip(teams, [9, 6, 3, 1, 0, 0])) if pieces]
    run(monkeypatch, teams=teams, trades=trades)
    got = [profiles.infer_trade_activity(t) for t in teams]
    assert [g["trade_activity"] for g in got] == ["active", "active", "occasional", "occasional",
                                                    "inactive", "inactive"]
    assert [g["trade_pieces_out"] for g in got] == [9, 6, 3, 1, 0, 0]
    assert [g["trade_count"] for g in got] == [1, 1, 1, 1, 0, 0]
    assert [g["trade_activity_confidence"] for g in got] == ["medium"] * 4 + ["low"] * 2


def test_the_old_trade_cut_offs_are_gone():
    assert not hasattr(profiles, "_TRADE_ACTIVITY_ACTIVE")
    assert not hasattr(profiles, "_TRADE_ACTIVITY_OCCASIONAL")


def test_a_team_outside_the_league_is_inactive(monkeypatch):
    run(monkeypatch, teams=("T1", "T2"), trades=[("x", "T1", "T2", 2, "2026-06-01")])
    got = profiles.infer_trade_activity("Z99")
    assert got["trade_activity"] == "inactive" and got["trade_count"] == 0
    assert got["trade_pieces_out"] == got["trade_pieces_in"] == 0


def test_the_profile_carries_every_line(monkeypatch):
    run(monkeypatch, teams=("T1", "T2", "T3"), players=AGES, roster=[("T1", "a", "1st")],
        trades=[("x", "T1", "T2", 2, "2026-06-01")], ledger=claims(SEASON, "T1", "waiver", 3))
    for mode in ("my", "counterparty"):
        p = profiles.build_profile("T1", mode)
        assert p["trade_pieces_out"] == 2 and p["trade_pieces_in"] == 0 and p["trade_count"] == 1
        assert p["waiver_count"] == 3 and p["free_agent_count"] == 0
        assert {"stance", "avg_roster_age", "trade_activity", "waiver_activity", "free_agent_activity"} <= set(p)


# --- the positions ------------------------------------------------------------------------------

DUAL = {
    "q1": player("QB", 25, 80.0), "q2": player("QB", 25, 60.0), "q3": player("QB", 25, 40.0),
    "w1": player("WR", 25, 70.0), "w2": player("WR", 25, 50.0), "w3": player("WR", 25, 90.0),
    "d1": player("DL", 25, 55.0, raw="DL,LB"), "d2": player("DL", 25, 65.0), "l1": player("LB", 25, 45.0),
    "b1": player("DB", 25, None),
}
DUAL_ROSTER = [("T1", "q1", "1st"), ("T1", "w1", "FA"), ("T1", "d1", "1st"), ("T1", "b1", "1st"),
               ("T2", "q2", "1st"), ("T2", "w2", "1st"), ("T2", "l1", "FA"), ("T2", "d2", "1st"),
               ("T3", "q3", "FA"), ("T3", "w3", "1st")]


def positions_of(out, team, chosen):
    return team_row(out, team)["sets"][chosen]["positions"]


def test_a_player_with_two_positions_is_in_count_at_both_and_in_valued_count_at_one(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    out = overview.overview()
    for chosen in ("contract", "all"):
        t1 = positions_of(out, "T1", chosen)
        assert (t1["DL"]["count"], t1["DL"]["valued_count"]) == (1, 1)
        assert (t1["LB"]["count"], t1["LB"]["valued_count"]) == (1, 0)


def test_a_team_with_no_copy_whose_own_position_is_dl_has_valued_count_0_value_0_and_the_last_rank(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    out = overview.overview()
    for chosen in ("contract", "all"):
        t3 = positions_of(out, "T3", chosen)["DL"]
        assert (t3["count"], t3["valued_count"], t3["has_values"]) == (0, 0, True)
        assert t3["value"] == 0 and t3["rank"] == out["n_teams"]
    t1 = positions_of(out, "T1", "contract")["LB"]
    assert (t1["count"], t1["valued_count"]) == (1, 0)


def test_valued_count_counts_only_a_copy_with_a_value_of_its_own_and_the_rank_does_not_move(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    before = positions_of(overview.overview(), "T1", "all")["QB"]
    run(monkeypatch, players={**DUAL, "q4": player("QB", 25, None)}, roster=DUAL_ROSTER + [("T1", "q4", "1st")])
    after = positions_of(overview.overview(), "T1", "all")["QB"]
    assert (before["count"], before["valued_count"]) == (1, 1)
    assert (after["count"], after["valued_count"]) == (2, 1)
    assert after["value"] == before["value"] / 2, "the copy with no value is still 0 in the average"


def test_a_team_whose_only_copies_at_a_position_have_no_value_has_valued_count_0(monkeypatch):
    players = {**DUAL, "q4": player("QB", 25, None)}
    run(monkeypatch, players=players, roster=[r for r in DUAL_ROSTER if r[0] != "T3"] + [("T3", "q4", "1st"), ("T3", "w3", "1st")])
    t3 = positions_of(overview.overview(), "T3", "all")["QB"]
    assert (t3["count"], t3["valued_count"], t3["value"]) == (1, 0, 0)


def test_the_two_sets_hold_their_own_age_players_and_ranks(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    out = overview.overview()
    t1 = team_row(out, "T1")["sets"]
    assert (t1["contract"]["players"], t1["all"]["players"]) == (3, 4)
    assert positions_of(out, "T1", "contract")["WR"]["count"] == 0
    assert positions_of(out, "T1", "all")["WR"]["count"] == 1
    assert positions_of(out, "T3", "contract")["QB"]["value"] == 0
    assert positions_of(out, "T3", "all")["QB"]["value"] == 40.0


def test_the_ranks_in_the_file_equal_those_of_the_league_route(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    out = overview.overview()
    for chosen in ("contract", "all"):
        route = positional.league_positional_strength("balanced", chosen)
        assert len(route) == 3 * len(POSITIONS)
        for row in route:
            mine = positions_of(out, row["team_key"], chosen)[row["position_group"]]
            assert mine["count"] == row["position_count"] and mine["valued_count"] == row["valued_count"]
            assert mine["has_values"] is row["has_values"]
            assert mine["top_third"] is (row["has_values"] and row["label"] == "surplus")
            if row["has_values"]:
                assert (mine["rank"], mine["value"]) == (row["rank"], row["avg_value"])
            else:
                assert mine["rank"] is None


def test_has_values_false_gives_nulls_and_no_top_third_for_every_team(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    out = overview.overview()
    for chosen in ("contract", "all"):
        for team in out["teams"]:
            for position in ("RB", "TE", "DB"):
                cell = team["sets"][chosen]["positions"][position]
                assert cell["has_values"] is False
                assert (cell["rank"], cell["value"], cell["from_middle"]) == (None, None, None)
                assert cell["top_third"] is False
    assert positions_of(out, "T1", "all")["DB"]["count"] == 1


def test_top_third_is_true_only_for_a_surplus_label(monkeypatch):
    players = {f"w{k}": player("WR", 25, 10.0 * (k + 1)) for k in range(6)}
    teams = tuple(f"T{k}" for k in range(6))
    run(monkeypatch, teams=teams, players=players, roster=[(t, f"w{k}", "1st") for k, t in enumerate(teams)])
    out = overview.overview()
    flags = {t["team_key"]: t["sets"]["contract"]["positions"]["WR"]["top_third"] for t in out["teams"]}
    assert flags == {"T0": False, "T1": False, "T2": False, "T3": False, "T4": True, "T5": True}
    assert team_row(out, "T5")["sets"]["contract"]["positions"]["WR"]["rank"] == 1


def _wr_league(values):
    players = {f"w{k}": player("WR", 25, v) for k, v in enumerate(values)}
    teams = tuple(f"T{k}" for k in range(len(values)))
    return dict(teams=teams, players=players, roster=[(t, f"w{k}", "1st") for k, t in enumerate(teams)])


def test_from_middle_is_zero_for_the_median_of_an_odd_league(monkeypatch):
    run(monkeypatch, **_wr_league([10.0, 20.0, 50.0]))
    out = overview.overview()
    got = [positions_of(out, t, "contract")["WR"]["from_middle"] for t in ("T0", "T1", "T2")]
    assert got == [-10.0, 0, 30.0]


def test_the_median_of_an_even_league_lies_halfway_between_the_two_middle_teams(monkeypatch):
    run(monkeypatch, **_wr_league([10.0, 20.0, 30.0, 40.0]))
    out = overview.overview()
    got = [positions_of(out, t, "contract")["WR"]["from_middle"] for t in ("T0", "T1", "T2", "T3")]
    assert got == [-15.0, -5.0, 5.0, 15.0]


# --- the file -----------------------------------------------------------------------------------

def test_the_head_of_the_file(monkeypatch):
    times = [pd.Timestamp("2026-12-20T15:00:00", tz="UTC"), pd.Timestamp("2026-12-19T09:30:00", tz="UTC")]
    run(monkeypatch, teams=("T1", "T2"), players=DUAL, roster=[("T1", "q1", "1st"), ("T2", "q2", "1st")],
        roster_times=times, rank_rows=[("ds_overall_rank", "2026-12-24"), ("ds_overall_rank", "2026-12-31"),
                                       ("dsr_overall_rank", "2027-01-07")])
    out = overview.overview()
    assert (out["season_id"], out["next_season_id"], out["n_teams"]) == (SEASON, NEXT, 2)
    assert out["roster_captured_at"] == "2026-12-19T09:30:00+00:00"
    assert out["dead_money_as_of"] == "2026-11-22"
    assert out["values_week"] == "2026-12-31"


def test_the_values_week_is_null_when_the_balanced_ranks_have_no_row(monkeypatch):
    run(monkeypatch, teams=("T1",), players=DUAL, roster=[("T1", "q1", "1st")],
        rank_rows=[("dsr_overall_rank", "2027-01-07")])
    assert overview.overview()["values_week"] is None


def test_the_seven_positions_come_in_the_order_of_dim_position_with_their_side(monkeypatch):
    tables = run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    tables["dim_position"] = tables["dim_position"].iloc[::-1].reset_index(drop=True)
    out = overview.overview()
    assert [p["position"] for p in out["positions"]] == POSITIONS
    assert [p["side"] for p in out["positions"]] == ["offense"] * 4 + ["defense"] * 3


def test_the_teams_are_sorted_by_team_key_and_carry_their_cap_and_counts(monkeypatch):
    run(monkeypatch, teams=("T3", "T1", "T2"), players=DUAL, roster=DUAL_ROSTER,
        trades=[("x", "T2", "T3", 2, "2026-06-01")], ledger=claims(SEASON, "T2", "waiver", 3))
    out = overview.overview()
    assert [t["team_key"] for t in out["teams"]] == ["T1", "T2", "T3"]
    t2 = team_row(out, "T2")
    assert (t2["team_name"], t2["conference"], t2["division"]) == ("Name T2", "East", "Div 2")
    assert (t2["cap_room"], t2["cap_room_next"]) == (98.0, 58.0)
    assert (t2["pieces_out"], t2["pieces_in"], t2["waiver_moves"], t2["free_agent_moves"]) == (2, 0, 3, 0)
    assert set(t2["sets"]) == {"contract", "all"}
    assert t2["activity"] in ("active", "occasional", "inactive")
    assert isinstance(t2["activity_score"], float)


def test_the_cap_room_of_both_seasons_is_the_published_one(monkeypatch):
    run(monkeypatch, teams=("T1", "T2"), players=DUAL, roster=DUAL_ROSTER[:1])
    out = overview.overview()
    cap = da.read_parquet("fact_team_cap")
    for team in out["teams"]:
        mine = cap[cap["team_key"] == team["team_key"]]
        assert team["cap_room"] == float(mine[mine["is_current_season"]]["cap_room"].iloc[0])
        assert team["cap_room_next"] == float(mine[~mine["is_current_season"]]["cap_room"].iloc[0])


def test_a_team_with_no_next_season_cap_row_has_cap_room_next_null(monkeypatch):
    run(monkeypatch, teams=("T1", "T2"), players=DUAL, roster=DUAL_ROSTER[:1], no_next_cap=("T2",))
    out = overview.overview()
    assert team_row(out, "T2")["cap_room_next"] is None
    assert team_row(out, "T2")["cap_room"] is not None
    assert team_row(out, "T1")["cap_room_next"] is not None


def test_the_file_is_valid_json_with_no_nan(monkeypatch):
    run(monkeypatch, teams=("T1", "T2", "T3"), players=DUAL, roster=DUAL_ROSTER, no_next_cap=("T3",))
    text = json.dumps(overview.overview(), allow_nan=False)
    assert "NaN" not in text and "Infinity" not in text
    assert json.loads(text)["n_teams"] == 3


def test_the_file_is_written_through_the_exporters_own_writer(monkeypatch, tmp_path):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER, no_next_cap=("T3",))
    src = (_APP / "export_static.py").read_text(encoding="utf-8")
    ns = {"json": json, "Path": Path, "pd": pd}
    exec(src[src.index("def _nulls_for_nan"): src.index("def export(")], ns)
    path = tmp_path / "overview.json"
    assert ns["_write_json"](path, overview.overview()) > 0
    written = json.loads(path.read_text(encoding="utf-8"))
    assert len(written["teams"]) == 3 and len(written["positions"]) == 7
    assert [t["team_key"] for t in written["teams"]] == ["T1", "T2", "T3"]


def test_the_exporter_writes_the_file_from_the_router_and_prints_its_counts():
    src = (_APP / "export_static.py").read_text(encoding="utf-8")
    assert "from routers import overview as overview_router" in src
    assert "overview_router.overview()" in src
    assert '_write_json(data_dir / "overview.json"' in src
    assert re.search(r"\[ok\] overview\.json .*teams.*positions", src.replace("\n", " "))


def test_the_router_is_included_beside_contracts_and_listed_in_the_readme():
    main = (_BACKEND / "main.py").read_text(encoding="utf-8")
    assert "overview" in main.split("from routers import")[1].split("\n")[0]
    assert "app.include_router(overview.router)" in main
    readme = (_APP / "README.md").read_text(encoding="utf-8")
    assert "overview.json" in readme and "routers/overview.py" in readme


def test_the_words_surplus_and_need_are_not_in_the_file(monkeypatch):
    run(monkeypatch, players=DUAL, roster=DUAL_ROSTER)
    text = json.dumps(overview.overview()).lower()
    assert "surplus" not in text and "need" not in text


def test_the_set_is_written_once_for_both_files():
    src = (_BACKEND / "routers" / "overview.py").read_text(encoding="utf-8")
    assert '"FA"' not in src
    assert src.count("league_positional_strength(") == 1


# --- the profile and the file -------------------------------------------------------------------

def test_the_profile_and_the_file_give_the_same_age_on_contract_and_the_same_counts_for_every_team(monkeypatch):
    players = {**DUAL, "o1": player("RB", 31.0, 20.0), "o2": player("RB", 22.0, 30.0)}
    roster = DUAL_ROSTER + [("T2", "o1", "1st"), ("T3", "o2", "Minor"), ("T3", "o1", "FA")]
    trades = [("x", "T1", "T2", 4, "2026-06-01"), ("y", "T3", "T1", 1, "2027-02-28 10:00:00")]
    ledger = claims(SEASON, "T2", "waiver", 3) + claims(SEASON, "T3", "free_agent", 2) \
        + claims(SEASON, "T1", "waiver", 1, "drop")
    run(monkeypatch, players=players, roster=roster, trades=trades, ledger=ledger)
    out = overview.overview()
    for team in out["teams"]:
        p = profiles.build_profile(team["team_key"], "my")
        assert p["avg_roster_age"] == team["sets"]["contract"]["age"]
        assert (p["trade_pieces_out"], p["trade_pieces_in"]) == (team["pieces_out"], team["pieces_in"])
        assert (p["waiver_count"], p["free_agent_count"]) == (team["waiver_moves"], team["free_agent_moves"])
    assert team_row(out, "T3")["sets"]["all"]["age"] != team_row(out, "T3")["sets"]["contract"]["age"]


# --- the dates, the conference names and the moves due (#999, PR 2) ---------------------------------

PERIODS = [
    (SEASON, 2, "2026-09-17T00:00:00Z", "2026-09-24T00:00:00Z", False),
    (SEASON, 1, "2026-09-10T00:00:00Z", "2026-09-17T00:00:00Z", False),
    (SEASON, 3, "2026-09-24T00:00:00Z", "2026-10-01T00:00:00Z", True),
    (OLDER, 9, "2020-01-01T00:00:00Z", "2020-01-08T00:00:00Z", True),
]
WINDOWS = [
    (SEASON, "fa_keep", "2026-12-31T04:59:00Z", "2027-01-03T04:59:00Z"),
    (SEASON, "resign", "2026-06-01T04:59:00Z", "2026-06-02T04:59:00Z"),
    (OLDER, "fa_keep", "2020-01-01T04:59:00Z", "2020-01-02T04:59:00Z"),
]


def coming(out, kind=None):
    return [c for c in out["coming_up"] if kind is None or c["kind"] == kind]


def dated(monkeypatch, **kw):
    run(monkeypatch, teams=("T1", "T2"), players=DUAL, roster=DUAL_ROSTER[:1],
        **{"periods": PERIODS, "windows": WINDOWS, **kw})
    return overview.overview()


def test_every_kind_of_coming_up_has_its_instant_or_its_day(monkeypatch):
    out = dated(monkeypatch)
    assert {c["kind"] for c in out["coming_up"]} == {"lineup", "results", "choices_due", "choices_final", "season_start"}
    assert [(c["week"], c["at"]) for c in coming(out, "lineup")] == [
        (1, "2026-09-10T00:00:00+00:00"), (2, "2026-09-17T00:00:00+00:00"), (3, "2026-09-24T00:00:00+00:00")]
    assert [c["at"] for c in coming(out, "results")] == ["2026-10-01T00:00:00+00:00"]
    assert [c["at"] for c in coming(out, "choices_due")] == ["2026-12-31T04:59:00+00:00"]
    assert [c["at"] for c in coming(out, "choices_final")] == ["2027-01-03T04:59:00+00:00"]
    assert [c["at"] for c in coming(out, "season_start")] == ["2027-03-01"]


def test_a_fact_holds_the_other_three_fields_only_where_they_mean_something(monkeypatch):
    out = dated(monkeypatch)
    for c in coming(out):
        assert set(c) == {"kind", "at", "week", "last", "playoff"}
        if c["kind"] != "lineup":
            assert (c["week"], c["last"], c["playoff"]) == (None, None, None)
    assert [(c["week"], c["last"], c["playoff"]) for c in coming(out, "lineup")] == [
        (1, False, False), (2, False, False), (3, True, True)]


def test_only_the_roster_season_gives_periods_and_the_fa_keep_window(monkeypatch):
    out = dated(monkeypatch)
    assert len(coming(out, "lineup")) == 3 and len(coming(out, "choices_due")) == 1
    assert all(not c["at"].startswith("2020") for c in coming(out))


def test_the_list_is_sorted_by_time_and_holds_the_dates_that_have_passed(monkeypatch):
    out = dated(monkeypatch, periods=[(SEASON, 1, "2001-01-01T00:00:00Z", "2001-01-08T00:00:00Z", False)])
    instants = [pd.Timestamp(c["at"], tz="UTC") for c in out["coming_up"]]
    assert instants == sorted(instants)
    assert coming(out)[0]["at"] == "2001-01-01T00:00:00+00:00"
    assert [c["kind"] for c in coming(out)] == ["lineup", "results", "choices_due", "choices_final", "season_start"]


def test_the_last_period_is_the_highest_not_the_last_row_and_results_end_with_it(monkeypatch):
    out = dated(monkeypatch)
    assert [c["week"] for c in coming(out, "lineup") if c["last"]] == [3]
    assert coming(out, "results")[0]["at"] == "2026-10-01T00:00:00+00:00"


def test_a_source_with_no_row_gives_no_entry(monkeypatch):
    out = dated(monkeypatch, periods=[], windows=[(SEASON, "resign", "2026-06-01T04:59:00Z", "2026-06-02T04:59:00Z")])
    assert [c["kind"] for c in out["coming_up"]] == ["season_start"]
    assert dated(monkeypatch, periods=[], windows=[])["coming_up"][0]["kind"] == "season_start"


def test_a_window_with_a_missing_instant_gives_no_entry(monkeypatch):
    out = dated(monkeypatch, windows=[(SEASON, "fa_keep", None, "2027-01-03T04:59:00Z")])
    assert coming(out, "choices_due") == []
    assert [c["at"] for c in coming(out, "choices_final")] == ["2027-01-03T04:59:00+00:00"]


def test_a_season_with_no_next_one_gives_no_season_start(monkeypatch):
    seasons = pd.DataFrame({"season_id": [OLDER, SEASON], "season_start_year": [2025, 2026],
                            "season_fantasy_start_date": pd.to_datetime(["2025-03-01", "2026-03-01"]),
                            "season_fantasy_end_date": pd.to_datetime(["2026-02-28", "2027-02-28"])})
    out = dated(monkeypatch, seasons=seasons)
    assert out["next_season_id"] is None and coming(out, "season_start") == []
    assert len(coming(out)) == 6


def test_a_next_season_with_no_start_day_gives_no_season_start(monkeypatch):
    seasons = pd.DataFrame({"season_id": [OLDER, SEASON, NEXT], "season_start_year": [2025, 2026, 2027],
                            "season_fantasy_start_date": pd.to_datetime(["2025-03-01", "2026-03-01", None]),
                            "season_fantasy_end_date": pd.to_datetime(["2026-02-28", "2027-02-28", None])})
    assert coming(dated(monkeypatch, seasons=seasons), "season_start") == []


def test_moves_due_counts_the_rows_that_are_due_now_and_only_those(monkeypatch):
    moves = [("minor-to-1st", "1st", "Due now")] * 3 + [("minor-to-1st", "1st", "Due within 7 days")] * 2 \
        + [("minor-to-1st", "Minor", "Due now")] + [("expiring", "6th", "Due within 7 days")] * 4
    out = dated(monkeypatch, moves=moves)
    assert out["moves_due"] == [
        {"list_name": "expiring", "move_to": "6th", "count": 0},
        {"list_name": "minor-to-1st", "move_to": "1st", "count": 3},
        {"list_name": "minor-to-1st", "move_to": "Minor", "count": 1}]


def test_moves_due_is_empty_when_nothing_is_listed(monkeypatch):
    assert dated(monkeypatch)["moves_due"] == []


def test_each_team_carries_the_seasons_name_of_its_conference_or_null(monkeypatch):
    divisions = [(SEASON, "East", "Name East"), (OLDER, "West", "Old West"), (OLDER, "East", "Old East")]
    out = dated(monkeypatch, divisions=divisions)
    assert team_row(out, "T1")["conference_name"] == "Name East"
    assert team_row(out, "T2")["conference_name"] is None
    assert team_row(out, "T1")["conference"] == "East"


def test_the_conference_name_is_null_where_the_table_holds_no_row(monkeypatch):
    out = dated(monkeypatch)
    assert [t["conference_name"] for t in out["teams"]] == [None, None]


def test_the_dates_file_is_valid_json_with_no_nan(monkeypatch):
    out = dated(monkeypatch, moves=[("minor-to-1st", "1st", "Due now")],
                windows=[(SEASON, "fa_keep", None, None)])
    text = json.dumps(out, allow_nan=False)
    assert "NaN" not in text and json.loads(text)["moves_due"][0]["count"] == 1


def test_the_fields_of_before_keep_their_names(monkeypatch):
    out = dated(monkeypatch)
    assert {"season_id", "next_season_id", "roster_captured_at", "dead_money_as_of", "values_week", "n_teams",
            "positions", "teams"} <= set(out)
    assert {"team_key", "team_name", "conference", "division", "cap_room", "cap_room_next", "activity",
            "activity_score", "pieces_out", "pieces_in", "waiver_moves", "free_agent_moves", "sets"} \
        <= set(out["teams"][0])
