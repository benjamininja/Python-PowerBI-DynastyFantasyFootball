"""04q: the shadow that compares our points per Scoring Period with Fantrax's
team scores (#522).

Every table is made up and held in a temp data dir; the nflverse load is
passed in and no test calls Fantrax or nflverse. Ids are invented.
"""
import importlib
import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import etl_helpers as etl
import etl_scoring as es

pp = importlib.import_module("04q_period_points")

SEASON = "2026-2027"
POSITIONS7 = ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]
NO_LINKS = pd.DataFrame(columns=etl.GSIS_LINK_COLUMNS)
LOOKUP = pd.Series({"QB": "QB", "LB": "LB", "DB": "DB", "S": "DB", "K": "K"})

CATEGORIES = pd.DataFrame({
    "category_id": ["2870", "3120"], "category_code": ["YDS", "TkS"],
    "category_name": ["Passing Yards", "Solo Tackles"],
    "category_group": ["Passing", "Defense, tackles"], "group_sort_order": [1, 5],
    "unit": ["Offense", "Defense"],
    "nflverse_columns": ["passing_yards", "def_tackles_solo+def_tackles_with_assist"],
})


def rules():
    rows = []
    for pos in POSITIONS7:
        rows += [("2870", pos, 0.04), ("3120", pos, {"DB": 2.0, "LB": 1.5}.get(pos, 1.0))]
    df = pd.DataFrame(rows, columns=["category_id", "position", "points"])
    df["season_id"] = SEASON
    return df


def week(pid, game, py=0.0, tks=0.0):
    return {"player_id": pid, "season": 2026, "week": 1, "season_type": "REG", "game_id": game,
            "passing_yards": py, "def_tackles_solo": tks, "def_tackles_with_assist": 0.0}


# g1 QB: 10 points in period 1 and 10 in period 2. g2 DB: 5 tackles, 10 points as a DB, 7.5 as a LB.
# g3 LB: 4 tackles, 6 points.
WEEKS = pd.DataFrame([week("g1", "G1", py=250), week("g1", "G2", py=250), week("g2", "G1", tks=5),
                      week("g3", "G1", tks=4)])
SCHEDULE = pd.DataFrame({"game_id": ["G1", "G2"], "gameday": ["2026-09-13", "2026-09-20"],
                         "week": [1, 2], "game_type": ["REG", "REG"]})
PERIODS = pd.DataFrame({
    "season_id": [SEASON] * 4, "period": [1, 2, 3, 4],
    "start_date": pd.to_datetime(["2026-09-09", "2026-09-17", "2026-09-24", "2026-10-01"]),
    "end_date": pd.to_datetime(["2026-09-17", "2026-09-24", "2026-10-01", "2026-10-08"]),
    "is_playoff": [False, False, False, True], "update_set_state": ["closed", "closing", None, None],
})
PLAYERS = pd.DataFrame({"gsis_id": ["g1", "g2", "g3"], "pfr_id": ["p1", "p2", "p3"], "status": ["ACT"] * 3})
CROSSWALK = pd.DataFrame({"scorer_id": ["s1", "s2", "s3"], "gsis_id": ["g1", "g2", "g3"],
                          "position_raw": ["QB", "S", "LB"]})
POSITION_DIM = pd.DataFrame({"position_raw": ["QB", "LB", "DB", "S", "K"],
                             "position_group": ["QB", "LB", "DB", "DB", "K"]})
TEAMS = pd.DataFrame({"fantrax_team_id": ["t1", "t2"], "team_key": ["T1", "T2"]})


def state_rows():
    rows = [(1, "T1", "s1", "Starter"), (1, "T1", "s2", "Starter"), (1, "T1", "s3", "Bench"),
            (1, "T2", "s3", "Starter"), (1, "T2", "s9", "Starter"),
            (2, "T1", "s1", "Starter"), (3, "T1", "s1", "Starter")]
    df = pd.DataFrame(rows, columns=["period", "team_key", "scorer_id", "roster_slot"])
    df["season_id"] = SEASON
    return df


def matchup_rows(t1=20.0, t2=6.5, p2=10.0):
    df = pd.DataFrame({"period": [1, 1, 2], "team_key": ["T1", "T2", "T1"], "fpts_for": [t1, t2, p2]})
    df["season_id"] = SEASON
    return df


def scoring_rows():
    df = pd.DataFrame({"period": [1, 1, 1, 1], "team_key": ["T1", "T1", "T2", "T2"],
                       "scorer_id": ["s1", "s2", "s3", "s7"], "fpts": [10.0, 10.0, 9.0, 3.0]})
    df["season_id"] = SEASON
    return df


def reply(period=1, season=SEASON):
    return {"captured_at": "2026-09-16T12:00:00+00:00", "season_id": season, "period": period,
            "rosters": {"t1": {"rosterItems": [{"id": "s1", "position": "QB", "status": "ACTIVE"},
                                               {"id": "s2", "position": "LB", "status": "ACTIVE"}]},
                        "t2": {"rosterItems": [{"id": "s3", "position": "ZZ", "status": "ACTIVE"}]}}}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    tables = {"dim_scoring_period": PERIODS, "dim_scoring_category": CATEGORIES,
              "dim_fantrax_scoring_rule": rules(), "dim_nfl_players": PLAYERS,
              "dim_fantrax_crosswalk": CROSSWALK, "dim_position": POSITION_DIM, "dim_fantasy_teams": TEAMS,
              "fact_roster_state": state_rows(), "fact_matchup": matchup_rows(),
              "fact_period_scoring": scoring_rows()}
    for name, df in tables.items():
        df.to_parquet(tmp_path / f"{name}.parquet", index=False)
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "fantrax_public_rosters_2026_p01.json").write_text(json.dumps(reply()), encoding="utf-8")
    return tmp_path, raw


def lines_of(raw):
    return pp.run(weeks_loader=lambda year: (WEEKS, SCHEDULE), raw_dir=raw)


class TestBars:
    def test_a_team_inside_and_one_outside_each_bar(self):
        theirs = pd.Series([100.0] * 6)
        ours = pd.Series([100.0, 100.01, 100.9, 101.5, 105.0, 99.0])
        got = pp.bar_counts(ours, theirs)
        # within 0.01: 100.0, 100.01 | within 1 point: those and 100.9, 99.0 | within 2 percent: those and 101.5
        assert got == {"compared": 6, "cent": 2, "point": 4, "percent": 5}

    def test_inside_a_point_and_outside_two_percent(self):
        got = pp.bar_counts(pd.Series([1.5]), pd.Series([1.0]))
        assert (got["cent"], got["point"], got["percent"]) == (0, 1, 0)

    def test_a_team_with_no_score_is_not_compared_and_inside_no_bar(self):
        got = pp.bar_counts(pd.Series([0.0, 5.0]), pd.Series([float("nan"), 5.0]))
        assert got == {"compared": 1, "cent": 1, "point": 1, "percent": 1}

    def test_no_team_scored_is_no_pass(self):
        got = pp.bar_counts(pd.Series([0.0]), pd.Series([float("nan")]))
        assert got == {"compared": 0, "cent": 0, "point": 0, "percent": 0}


class TestPeriods:
    def test_only_regular_periods_with_rows_in_both_tables_are_compared(self):
        state, matchup = state_rows(), matchup_rows()
        assert pp.periods_to_compare(PERIODS, state, matchup, SEASON) == [1, 2]

    def test_a_period_with_no_team_score_is_not_compared(self):
        assert pp.periods_to_compare(PERIODS, state_rows(), matchup_rows().query("period == 1"), SEASON) == [1]

    def test_a_playoff_period_with_rows_is_still_left_out(self):
        state = pd.concat([state_rows(), state_rows().assign(period=4)])
        matchup = pd.concat([matchup_rows(), matchup_rows().assign(period=4)])
        assert pp.periods_to_compare(PERIODS, state, matchup, SEASON) == [1, 2]

    def test_runs_of_periods(self):
        assert pp.spans([1, 2, 3, 5, 7, 8]) == "1 to 3, 5, 7 to 8"


class TestReplyPosition:
    def counts(self):
        frame = pd.DataFrame({"gsis_id": ["g2"], "period": [1], "passing_yards": [0.0],
                              "def_tackles_solo": [5.0], "def_tackles_with_assist": [0.0]})
        colmap, _ = es.column_map(CATEGORIES, es.rule_points(rules(), CATEGORIES)[1])
        return frame, colmap, es.rule_points(rules(), CATEGORIES)[1]

    def test_a_db_is_paid_at_lb_by_the_reply(self):
        frame, colmap, points = self.counts()
        wanted = pd.DataFrame({"gsis_id": ["g2", "g2"], "period": [1, 1], "position": ["LB", "DB"]})
        got = pp.points_at(frame, wanted, colmap, points)
        assert got[("g2", 1, "LB")] == pytest.approx(7.5)
        assert got[("g2", 1, "DB")] == pytest.approx(10.0)

    def test_a_code_dim_position_lacks_is_counted_and_not_mapped(self):
        starters = pd.DataFrame({"period": [1, 1], "team_key": ["T1", "T1"], "scorer_id": ["s1", "s2"],
                                 "gsis_id": ["g1", "g2"]})
        replies = pd.DataFrame({"period": [1, 1], "team_key": ["T1", "T1"], "scorer_id": ["s1", "s2"],
                                "code": ["QB", "ZZ"]})
        got = pp.attach_reply(starters, replies, LOOKUP)
        assert got["reply_pos"].tolist()[0] == "QB" and pd.isna(got["reply_pos"].tolist()[1])
        assert got["code"].tolist() == ["QB", "ZZ"]

    def test_a_code_outside_the_leagues_seven_does_not_map(self):
        starters = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "gsis_id": ["g1"]})
        replies = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "code": ["K"]})
        assert pd.isna(pp.attach_reply(starters, replies, LOOKUP)["reply_pos"].iloc[0])

    def test_a_starter_with_no_row_in_a_saved_reply_is_counted_under_no_row(self):
        starters = pd.DataFrame({"period": [1, 2], "team_key": ["T1", "T1"], "scorer_id": ["s1", "s1"],
                                 "gsis_id": ["g1", "g1"]})
        replies = pd.DataFrame({"period": [1], "team_key": ["T2"], "scorer_id": ["s5"], "code": ["QB"]})
        got = pp.attach_reply(starters, replies, LOOKUP)
        assert got["code"].tolist()[0] == pp.NO_ROW and pd.isna(got["code"].tolist()[1])
        assert got["has_reply"].tolist() == [True, False]

    @pytest.mark.parametrize("raw, want", [("DB", "DB"), (" WR,TE ", "WR,TE"), ("", "(empty)"),
                                           (None, "(empty)"), (7, "(empty)"),
                                           ("@everyone hello", "(other)"), ("x" * 30, "(other)")])
    def test_a_code_with_free_text_never_reaches_a_line(self, raw, want):
        assert pp.clean_code(raw) == want

    def test_the_reply_of_another_season_or_period_is_not_read(self, tmp_path):
        (tmp_path / "fantrax_public_rosters_2026_p01.json").write_text(json.dumps(reply(season="2025-2026")))
        (tmp_path / "fantrax_public_rosters_2026_p02.json").write_text(json.dumps(reply(period=5)))
        assert pp.read_replies(tmp_path, 2026, [1, 2, 3], TEAMS, SEASON).empty

    def test_a_reply_with_no_period_is_left_out_and_a_period_echoed_as_text_is_read(self, tmp_path):
        no_period = reply()
        del no_period["period"]
        (tmp_path / "fantrax_public_rosters_2026_p01.json").write_text(json.dumps(no_period))
        (tmp_path / "fantrax_public_rosters_2026_p02.json").write_text(json.dumps(reply(period="2")))
        got = pp.read_replies(tmp_path, 2026, [1, 2], TEAMS, SEASON)
        assert set(got["period"]) == {2}

    def test_a_starter_whose_reply_row_has_no_code_is_not_counted_as_having_no_row(self):
        starters = pd.DataFrame({"period": [1, 1], "team_key": ["T1", "T1"], "scorer_id": ["s1", "s2"],
                                 "gsis_id": ["g1", "g2"]})
        replies = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "code": ["(empty)"]})
        got = pp.attach_reply(starters, replies, LOOKUP)
        assert got["code"].tolist() == ["(empty)", pp.NO_ROW]


class TestStarters:
    def test_a_starter_with_no_gsis_id_is_kept_with_no_id(self):
        xw = pd.Series({"s1": "g1"})
        got = pp.starter_rows(state_rows(), SEASON, [1], xw)
        assert len(got) == 4                      # bench left out
        assert got["gsis_id"].isna().sum() == 3   # s2, s3 and s9 are not in this crosswalk

    def test_the_position_is_the_scored_histories_else_the_crosswalks(self):
        got = pp.position_map(["g1", "g2", "g3"], pd.Series({"g1": "RB"}, dtype="object"),
                              pd.Series({"g1": "QB", "g2": "DB"}, dtype="object"))
        assert got["g1"] == "RB" and got["g2"] == "DB" and pd.isna(got["g3"])


class TestOwnPositionUnknown:
    """F1 of PR #1153: a Starter with no known own position is no difference."""

    def starters(self, reply_pos):
        return pd.DataFrame({"period": [1, 1], "team_key": ["T1", "T1"], "scorer_id": ["s1", "s9"],
                             "gsis_id": ["g1", None], "reply_pos": reply_pos, "has_reply": True,
                             "code": ["QB", "QB"]})

    def test_a_starter_with_no_known_position_is_counted_apart_and_not_as_differing(self):
        starters = self.starters(["QB", "QB"])
        own = pd.Series(["QB", None], dtype="object")
        got = pp.starter_points(starters, pd.Series(dtype="float64"), pd.Series(dtype="float64"), own)
        assert got["differs"].tolist() == [False, False]
        assert got["own_unknown"].tolist() == [False, True]

    def test_a_real_difference_is_still_counted(self):
        starters = self.starters(["LB", "QB"])
        own = pd.Series(["DB", None], dtype="object")
        got = pp.starter_points(starters, pd.Series(dtype="float64"), pd.Series(dtype="float64"), own)
        assert got["differs"].tolist() == [True, False]
        assert got["own_unknown"].tolist() == [False, True]

    def test_an_unmapped_code_is_neither(self):
        starters = self.starters([None, None])
        own = pd.Series(["QB", None], dtype="object")
        got = pp.starter_points(starters, pd.Series(dtype="float64"), pd.Series(dtype="float64"), own)
        assert not got["differs"].any() and not got["own_unknown"].any()

    def test_the_line_counts_a_starter_with_no_gsis_id_and_a_reply_row_apart(self, world):
        tmp, raw = world
        body = reply()
        body["rosters"]["t2"]["rosterItems"].append({"id": "s9", "position": "QB", "status": "ACTIVE"})
        (raw / "fantrax_public_rosters_2026_p01.json").write_text(json.dumps(body), encoding="utf-8")
        line = [x for x in lines_of(raw) if "replies read" in x][0]
        assert line.endswith("differ from own position 1; own position unknown 1; code not mapped 1")

    def test_the_replies_line_holds_the_totals_and_no_codes(self):
        codes = [f"CODE{i:02d}" for i in range(40)]
        starters = pd.DataFrame({"period": 1, "has_reply": True, "code": codes, "reply_pos": [None] * 40,
                                 "differs": False, "own_unknown": False})
        line = pp.reply_line(starters)
        assert line == ("[shadow] replies read, periods 1: 40 Starters; differ from own position 0; "
                        "own position unknown 0; code not mapped 40")


SLOT_CATEGORIES = pd.DataFrame({
    "category_id": ["2870", "3120", "5000"], "category_code": ["YDS", "TkS", "REC"],
    "category_name": ["Passing Yards", "Solo Tackles", "Receptions"],
    "category_group": ["Passing", "Defense, tackles", "Receiving"], "group_sort_order": [1, 5, 3],
    "unit": ["Offense", "Defense", "Offense"],
    "nflverse_columns": ["passing_yards", "def_tackles_solo", "receptions"],
})
# Tackles: DB 2.0, DL 3.0, LB 1.5, nobody else. Receptions: TE 1.5, WR/RB/QB 1.0, the defence 0.
SLOT_POINTS = {"2870": dict.fromkeys(POSITIONS7, 0.04),
               "3120": {"QB": 0.0, "RB": 0.0, "WR": 0.0, "TE": 0.0, "DL": 3.0, "LB": 1.5, "DB": 2.0},
               "5000": {"QB": 1.0, "RB": 1.0, "WR": 1.0, "TE": 1.5, "DL": 0.0, "LB": 0.0, "DB": 0.0}}


def slot_points():
    rows = [(cat, pos, pts) for cat, by_pos in SLOT_POINTS.items() for pos, pts in by_pos.items()]
    return pd.DataFrame(rows, columns=["category_id", "position", "points"]).set_index(
        ["category_id", "position"])["points"]


def slot_counts(gsis_id, tackles=0.0, receptions=0.0):
    return pd.DataFrame({"gsis_id": [gsis_id], "period": [1], "passing_yards": [0.0],
                         "def_tackles_solo": [tackles], "receptions": [receptions]})


def paid(gsis_id, slot_pos, listed=(), tackles=0.0, receptions=0.0):
    """The points of one player in a slot paid as `slot_pos`, with his Fantrax list `listed`."""
    points = slot_points()
    colmap, _ = es.column_map(SLOT_CATEGORIES, points)
    wanted = pd.DataFrame({"gsis_id": [gsis_id], "period": [1], "position": [slot_pos]})
    lists = pd.Series({gsis_id: tuple(listed)} if listed else {}, dtype="object")
    got = pp.points_at(slot_counts(gsis_id, tackles, receptions), wanted, colmap, points, lists)
    return got[(gsis_id, 1, slot_pos)]


class TestSharedSlots:
    """Brief 2 of #522: ID is paid as LB, RWT and SFX as WR (`etl_scoring.SHARED_SLOTS`)."""

    def test_the_constant_is_the_three_slots_and_their_default_paying_position(self):
        assert es.SHARED_SLOTS == {"ID": "LB", "RWT": "WR", "SFX": "WR"}

    def test_a_slot_is_no_position(self):
        assert not set(es.SHARED_SLOTS) & set(es.LEAGUE_POSITIONS)

    @pytest.mark.parametrize("code, want", [("ID", "LB"), ("RWT", "WR"), ("SFX", "WR"), ("DB", "DB"),
                                            ("S", "DB")])
    def test_the_reply_position_is_the_constant_first_else_dim_position(self, code, want):
        starters = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "gsis_id": ["g1"]})
        replies = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "code": [code]})
        assert pp.attach_reply(starters, replies, LOOKUP)["reply_pos"].iloc[0] == want

    def test_the_constant_wins_over_dim_position(self):
        starters = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "gsis_id": ["g1"]})
        replies = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "code": ["ID"]})
        got = pp.attach_reply(starters, replies, pd.Series({"ID": "DB"}))
        assert got["reply_pos"].iloc[0] == "LB"

    def test_a_code_nobody_knows_stays_not_mapped(self):
        starters = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "gsis_id": ["g1"]})
        replies = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "code": ["ZZ"]})
        assert pd.isna(pp.attach_reply(starters, replies, LOOKUP)["reply_pos"].iloc[0])

    def test_a_db_in_id_is_paid_as_a_lb(self):
        assert paid("g2", "LB", tackles=5) == pytest.approx(7.5)
        assert paid("g2", "DB", tackles=5) == pytest.approx(10.0)

    def test_a_dl_in_id_is_paid_as_a_lb(self):
        assert paid("g4", "LB", tackles=5) == pytest.approx(7.5)
        assert paid("g4", "DL", tackles=5) == pytest.approx(15.0)

    def test_a_lb_in_id_is_paid_the_same(self):
        assert paid("g3", "LB", tackles=4) == pytest.approx(6.0)

    @pytest.mark.parametrize("slot", ["RWT", "SFX"])
    def test_a_te_in_rwt_and_sfx_is_paid_as_a_wr(self, slot):
        assert paid("g5", es.SHARED_SLOTS[slot], receptions=4) == pytest.approx(4.0)
        assert paid("g5", "TE", receptions=4) == pytest.approx(6.0)

    def test_a_qb_in_sfx_is_paid_the_same(self):
        got = pp.points_at(
            pd.DataFrame({"gsis_id": ["g1"], "period": [1], "passing_yards": [250.0],
                          "def_tackles_solo": [0.0], "receptions": [0.0]}),
            pd.DataFrame({"gsis_id": ["g1"], "period": [1], "position": [es.SHARED_SLOTS["SFX"]]}),
            es.column_map(SLOT_CATEGORIES, slot_points())[0], slot_points())
        assert got[("g1", 1, "WR")] == pytest.approx(10.0)

    @pytest.mark.parametrize("slot", ["WR", "RWT", "SFX"])
    def test_a_wr_and_db_keeps_both_sides_in_a_wr_slot(self, slot):
        # receptions 4 at WR = 4.0; tackles 5 paid by his DB listing = 10.0
        assert paid("g6", es.SHARED_SLOTS.get(slot, slot), ("WR", "DB"), tackles=5, receptions=4) \
            == pytest.approx(14.0)

    def test_a_wr_and_db_in_id_is_paid_as_a_lb_then_by_his_list(self):
        # tackles 5 at LB = 7.5; receptions 4: LB pays none, WR 1.0 = 4.0
        assert paid("g6", es.SHARED_SLOTS["ID"], ("WR", "DB"), tackles=5, receptions=4) == pytest.approx(11.5)

    def test_the_list_never_repeats_the_slot_position_or_adds_a_non_league_one(self):
        assert pp.pay_tuple("WR", ("WR", "DB")) == ("WR", "DB")
        assert pp.pay_tuple("LB", ("WR", "DB")) == ("LB", "WR", "DB")
        assert pp.pay_tuple("LB", ("K", "DB")) == ("LB", "DB")
        assert pp.pay_tuple("LB", ()) == ("LB",)

    def test_a_player_with_no_list_is_paid_at_the_slot_position_alone(self):
        assert paid("g2", "LB", tackles=5) == pytest.approx(7.5)


class TestSlotDiffers:
    """A Starter differs only when the slot pays other points than his own position."""

    ALIKE = staticmethod(pp.pay_alike(slot_points()))

    def counted(self, own, slot):
        starters = pd.DataFrame({"period": [1], "team_key": ["T1"], "scorer_id": ["s1"], "gsis_id": ["g1"],
                                 "reply_pos": [es.SHARED_SLOTS.get(slot, slot)], "has_reply": True,
                                 "code": [slot]})
        got = pp.starter_points(starters, pd.Series(dtype="float64"), pd.Series(dtype="float64"),
                                pd.Series([own], dtype="object"), self.ALIKE)
        return bool(got["differs"].iloc[0])

    @pytest.mark.parametrize("own, slot", [("DB", "ID"), ("DL", "ID"), ("TE", "RWT"), ("TE", "SFX"),
                                           ("DB", "LB"), ("WR", "TE"), ("LB", "DB")])
    def test_a_slot_that_pays_other_points_counts(self, own, slot):
        assert self.counted(own, slot)

    @pytest.mark.parametrize("own, slot", [("LB", "ID"), ("QB", "SFX"), ("RB", "SFX"), ("WR", "SFX"),
                                           ("RB", "RWT"), ("WR", "RWT"), ("QB", "QB"), ("TE", "TE"),
                                           ("QB", "RWT")])
    def test_a_slot_that_pays_the_same_points_does_not(self, own, slot):
        assert not self.counted(own, slot)

    def test_a_position_the_rules_lack_is_not_alike(self):
        assert not self.ALIKE("K", "QB")


class TestCodesLines:
    LEAGUE_SLOTS = ["QB", "RB", "WR", "TE", "DL", "LB", "DB", "ID", "RWT", "SFX"]

    def starters(self, codes):
        return pd.DataFrame({"period": 11, "has_reply": True, "code": codes})

    def test_every_slot_of_the_league_and_the_three_words_in_one_whole_line(self):
        words = [pp.NO_ROW, pp.EMPTY_CODE, pp.OTHER_CODE]
        codes = [c for c in self.LEAGUE_SLOTS + words for _ in range(111)]
        lines = pp.codes_lines(self.starters(codes))
        assert len(lines) == 1 and len(lines[0]) < 200
        for code in self.LEAGUE_SLOTS + words:
            assert f"{code} 111" in lines[0]
        assert lines[0].startswith("[shadow] Starters by code, periods 11: ")

    def test_a_long_list_goes_over_several_lines_and_loses_no_code(self):
        codes = [f"CODE{i:02d}" for i in range(40)]
        lines = pp.codes_lines(self.starters(codes))
        assert len(lines) > 1 and all(len(x) <= 200 for x in lines)
        assert all(not x.endswith("...") for x in lines)
        for code in codes:
            assert sum(f"{code} 1" in x for x in lines) == 1

    def test_no_saved_reply_has_no_codes_line(self):
        assert pp.codes_lines(self.starters([]).assign(has_reply=False)) == []


class TestSharedSlotsRun:
    def slot_reply(self):
        body = reply()
        body["rosters"]["t1"]["rosterItems"] = [{"id": "s1", "position": "SFX", "status": "ACTIVE"},
                                                {"id": "s2", "position": "ID", "status": "ACTIVE"}]
        return body

    def test_a_db_in_id_makes_its_team_match_and_is_counted_as_differing(self, world):
        tmp, raw = world
        matchup_rows(t1=17.5).to_parquet(tmp / "fact_matchup.parquet", index=False)
        (raw / "fantrax_public_rosters_2026_p01.json").write_text(json.dumps(self.slot_reply()), encoding="utf-8")
        lines = lines_of(raw)
        # T1: the QB in SFX 10.0 + the DB in ID as a LB 7.5 = 17.5; T2 stays outside
        assert "reply position within 0.01 1," in lines[0]
        assert "differ from own position 1; own position unknown 0; code not mapped 2" in \
            [x for x in lines if "replies read" in x][0]
        assert [x for x in lines if "Starters by code" in x] == [
            "[shadow] Starters by code, periods 1: (no row) 1, ID 1, SFX 1, ZZ 1"]

    def test_no_line_holds_a_key_an_id_or_a_name(self, world):
        _, raw = world
        (raw / "fantrax_public_rosters_2026_p01.json").write_text(json.dumps(self.slot_reply()), encoding="utf-8")
        for text in lines_of(raw):
            assert len(text) <= 200 and text.startswith("[shadow] ")
            assert not re.search(r"\b(T\d|t\d|s\d|g\d|p\d)\b", text)


class TestRun:
    def test_the_lines(self, world):
        _, raw = world
        lines = lines_of(raw)
        assert lines == [
            "[shadow] period 1: 2 teams compared; own position within 0.01 1, 1 point 2, 2 percent 1; "
            "reply position within 0.01 0, 1 point 1, 2 percent 0; Starters with no gsis_id 1",
            "[shadow] period 2: 1 teams compared; own position within 0.01 1, 1 point 1, 2 percent 1; "
            "reply position no saved reply; Starters with no gsis_id 0",
            "[shadow] Period Scoring, periods 1: 3 player rows compared, 2 inside the bar, 1 outside "
            "(by position: LB 1); 1 rows with no gsis_id",
            "[shadow] replies read, periods 1: 4 Starters; differ from own position 1; own position unknown 0; "
            "code not mapped 2",
            "[shadow] Starters by code, periods 1: (no row) 1, LB 1, QB 1, ZZ 1",
            "[shadow] playoff periods 4 not compared (no Roster State, team score or Period Scoring)"]

    def test_the_bench_is_not_summed(self, world):
        _, raw = world
        assert "period 1: 2 teams compared; own position within 0.01 1" in lines_of(raw)[0]

    def test_a_period_with_no_team_score_has_no_line_and_no_pass(self, world):
        _, raw = world
        assert not [x for x in lines_of(raw) if "period 3:" in x]

    def test_a_period_with_no_saved_reply_says_so(self, world):
        _, raw = world
        assert "reply position no saved reply" in lines_of(raw)[1]

    def test_no_saved_reply_at_all_says_so_in_the_replies_line(self, world, tmp_path):
        empty = tmp_path / "none"
        empty.mkdir()
        lines = lines_of(empty)
        assert "reply position no saved reply" in lines[0]
        assert "no roster reply is saved" in [x for x in lines if "reply" in x and "not compared" in x][0]

    def test_no_period_to_compare_is_one_line(self, world):
        tmp, raw = world
        pd.DataFrame({"season_id": [], "period": [], "team_key": [], "fpts_for": []}).astype(
            {"period": "int64", "fpts_for": "float64"}).to_parquet(tmp / "fact_matchup.parquet", index=False)
        lines = lines_of(raw)
        assert len(lines) == 1 and "nothing compared" in lines[0]

    def test_a_team_with_no_score_is_never_a_pass(self, world):
        tmp, raw = world
        matchup_rows(t2=float("nan")).to_parquet(tmp / "fact_matchup.parquet", index=False)
        assert lines_of(raw)[0].startswith("[shadow] period 1: 1 teams compared;")

    def test_a_db_paid_at_lb_by_the_reply_leaves_its_team_outside_the_reply_bars(self, world):
        _, raw = world
        first = lines_of(raw)[0]      # T1: 20.0 at the own position, 17.5 with the DB paid as a LB
        assert "own position within 0.01 1" in first and "reply position within 0.01 0" in first

    def test_every_line_is_short_and_holds_no_key_id_or_name(self, world):
        _, raw = world
        for text in lines_of(raw):
            assert len(text) <= 200 and text.startswith("[shadow] ")
            assert not re.search(r"\b(T\d|t\d|s\d|g\d|p\d)\b", text)

    def test_nothing_is_written(self, world):
        tmp, raw = world
        before = sorted(p.name for p in tmp.iterdir())
        lines_of(raw)
        assert sorted(p.name for p in tmp.iterdir()) == before


class TestMain:
    def test_an_error_prints_its_type_alone_and_exits_0(self, monkeypatch, capsys):
        def boom(*a, **k):
            raise KeyError("T1 s1 g1 Some Name")
        monkeypatch.setattr(pp, "run", boom)
        assert pp.main() == 0
        out = capsys.readouterr().out
        assert out == "[shadow] period points failed, nothing compared (KeyError)\n"

    def test_it_prints_the_lines_and_exits_0(self, world, monkeypatch, capsys):
        _, raw = world
        real = pp.run
        monkeypatch.setattr(pp, "run", lambda: real(weeks_loader=lambda year: (WEEKS, SCHEDULE), raw_dir=raw))
        assert pp.main() == 0
        assert capsys.readouterr().out.count("[shadow]") == 6

    def test_a_long_line_is_cut_at_200(self):
        assert len(pp.shadow("x" * 500)) == 200
