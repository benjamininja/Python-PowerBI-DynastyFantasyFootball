"""02i: the scored history of the MouseRatPresents Baseline and its drift
check (#473 brief 4, ADR-0023).

The builders are I/O-free and tested on small frames. main() runs against a
temp data dir holding fake tables, with the nflverse loads patched out, so no
test touches the network or the published tables.
"""
import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import etl_helpers as etl

sh = importlib.import_module("02i_nflverse_scored_history")

POSITIONS7 = ["QB", "RB", "WR", "TE", "DL", "LB", "DB"]
NO_LINKS = pd.DataFrame(columns=etl.GSIS_LINK_COLUMNS)


def rules_frame(tks_dl=3.5):
    rows = []
    for pos in POSITIONS7:
        rows += [("2870", pos, 0.04), ("3218", pos, 0.1), ("256g", pos, 2.0),
                 ("3120", pos, {"DL": tks_dl, "DB": 2.0}.get(pos, 1.5))]
    df = pd.DataFrame(rows, columns=["category_id", "position", "points"])
    df["season_id"] = "2026-2027"
    df["category_code"] = df["category_id"]
    df["category_name"] = df["category_id"]
    df["scoring_group"] = "Offense"
    return df


CATEGORIES = pd.DataFrame({
    "category_id": ["2870", "3120", "3218", "256g"],
    "category_code": ["YDS", "TkS", "RtY", "BK"],
    "category_name": ["Passing Yards", "Solo Tackles", "Return Yards", "Blocked Kicks"],
    "category_group": ["Passing", "Defense, tackles", "Special teams", "Special teams"],
    "group_sort_order": [1, 5, 4, 4],
    "unit": ["Offense", "Defense", "Special Teams", "Special Teams"],
    "nflverse_columns": ["passing_yards", "def_tackles_solo+def_tackles_with_assist",
                         "kickoff_return_yards+punt_return_yards", None],
})
POSITIONS = pd.DataFrame({
    "position_raw": ["QB", "LB", "DE", "DL", "T", "CB"],
    "position_group": ["QB", "LB", "DL", "DL", "OL", "DB"],
})
PLAYERS = pd.DataFrame({"gsis_id": ["g1", "g2", "g3", "g4"], "pfr_id": ["p1", "p2", "p3", "p4"],
                        "status": ["ACT"] * 4})
CROSSWALK = pd.DataFrame({"scorer_id": ["s1", "s3"], "gsis_id": ["g1", "g3"],
                          "position_raw": ["QB", "DL,LB"]})
STAT_COLS = ["passing_yards", "def_tackles_solo", "def_tackles_with_assist", "kickoff_return_yards",
             "punt_return_yards"]


def stat(pid, season, pos, games, py=0.0, tks=0.0, kr=0.0, pr=0.0, tka=0.0):
    return {"player_id": pid, "season": season, "position": pos, "games": games, "passing_yards": py,
            "def_tackles_solo": tks, "def_tackles_with_assist": tka, "kickoff_return_yards": kr,
            "punt_return_yards": pr}


def season_stats():
    rows = [stat("g1", s, "QB", 16, py=4000) for s in range(2011, 2025)]
    rows += [stat("g1", 2025, "QB", 17, py=3000), stat("g2", 2025, "LB", 15, tks=80, kr=100),
             stat("g3", 2025, "DE", 16, tks=40), stat("g4", 2025, "T", 16),
             stat(None, 2025, None, 0), stat("g1", 2026, "QB", 2, py=500), stat("g3", 2026, "DE", 2, tks=6)]
    return pd.DataFrame(rows)


def snap(pfr, season, game, off=0.0, dfn=0.0, st=0.0):
    return {"game_type": "REG", "season": season, "game_id": game, "pfr_player_id": pfr,
            "offense_snaps": off, "defense_snaps": dfn, "st_snaps": st}


SNAPS = pd.DataFrame([snap("p1", 2025, "a", off=60), snap("p1", 2025, "b", off=55), snap("p1", 2025, "c", off=50),
                      snap("p3", 2025, "a", dfn=40), snap("p3", 2025, "b"), snap("p1", 2024, "z", off=1),
                      *[snap("p1", s, f"s{s}", off=1) for s in range(2013, 2024)]])


def week(pid, game, wk, py=0.0, tks=0.0, tka=0.0):
    return {"player_id": pid, "season": 2026, "week": wk, "season_type": "REG", "game_id": game,
            "passing_yards": py, "def_tackles_solo": tks, "def_tackles_with_assist": tka,
            "kickoff_return_yards": 0.0, "punt_return_yards": 0.0}


WEEKS = pd.DataFrame([week("g1", "G1", 1, py=250), week("g1", "G2", 2, py=250),
                      week("g3", "G1", 1, tks=3), week("g3", "G2", 2, tks=3), week(None, "G1", 1)])
SCHEDULE = pd.DataFrame({"game_id": ["G1", "G2"], "gameday": ["2026-09-13", "2026-09-20"], "week": [1, 2],
                         "game_type": ["REG", "REG"]})
PERIODS = pd.DataFrame({
    "season_id": ["2026-2027"] * 3, "period": [1, 2, 3],
    "start_date": pd.to_datetime(["2026-09-09", "2026-09-17", "2026-09-24"]),
    "end_date": pd.to_datetime(["2026-09-17", "2026-09-24", "2026-10-01"]),
    "is_playoff": [False] * 3, "update_set_state": ["closed", "open", None],
})
PERIOD_SCORING = pd.DataFrame({
    "season_id": ["2026-2027"] * 3, "period": [1, 1, 2], "team_key": ["t1", "t2", "t1"],
    "scorer_id": ["s1", "s3", "s1"], "is_starter": [True, False, True], "fpts": [10.0, 10.5, 99.0],
    "fpts_offense": [10.0, 0.0, 99.0], "fpts_defense": [0.0, 10.5, 0.0], "fpts_special_teams": [0.0] * 3,
})


def adp(g2_fpts=130.0, week2=(20.0, 21.0, 0.0)):
    return pd.DataFrame({
        "scorer_id": ["s1", "s2", "s3", "s9", "s1", "s1", "s3", "s2"],
        "season": [2025, 2025, 2025, 2025, 2026, 2026, 2026, 2026],
        "week": ["YTD", "YTD", "YTD", "YTD", "YTD", "02", "02", "02"],
        "position_raw": ["QB", "LB", "DL,LB", "WR", "QB", "QB", "DL,LB", "LB"],
        "fpts": [120.0, g2_fpts, 140.0, 300.0, 1.0, *week2],
        "games_played": [17.0, 15.0, 16.0, 4.0, 2.0, 2.0, 2.0, 0.0],
        "gsis_id": ["g1", "g2", "g3", "g9", "g1", "g1", "g3", "g2"]})


def points_series(rules=None):
    return sh.rule_points(rules_frame() if rules is None else rules, CATEGORIES)[1]


def build(stats=None, snaps=SNAPS, rules=None, crosswalk=None):
    points = points_series(rules)
    colmap, _ = sh.column_map(CATEGORIES, points)
    return sh.build_history(season_stats() if stats is None else stats, snaps, PLAYERS,
                            CROSSWALK if crosswalk is None else crosswalk,
                            POSITIONS, colmap, points, "2026-2027", NO_LINKS)


def two_sided_rules():
    rules = rules_frame(tks_dl=0.0)
    rules.loc[(rules["category_id"] == "3218") & (rules["position"] == "LB"), "points"] = 0.0
    return rules


def lists_of(crosswalk=None):
    lookup = POSITIONS.set_index("position_raw")["position_group"]
    return sh.fantrax_position_lists(CROSSWALK if crosswalk is None else crosswalk, lookup, NO_LINKS)


class TestScoring:
    def test_points_are_count_times_the_rules_points_for_the_position(self):
        stats, players, _ = build()
        got = stats.set_index(["gsis_id", "season", "category_id"])["points"]
        assert got[("g1", 2025, "2870")] == pytest.approx(120.0)
        assert got[("g2", 2025, "3120")] == pytest.approx(120.0)
        assert got[("g2", 2025, "3218")] == pytest.approx(10.0)
        assert got[("g3", 2025, "3120")] == pytest.approx(140.0)

    def test_the_default_fills_a_position_without_an_override(self):
        stats, _, _ = build()
        per = stats.set_index(["gsis_id", "season", "category_id"])
        assert per.loc[("g2", 2025, "3120"), "points"] / per.loc[("g2", 2025, "3120"), "stat_count"] == 1.5
        assert per.loc[("g3", 2025, "3120"), "points"] / per.loc[("g3", 2025, "3120"), "stat_count"] == 3.5

    def test_a_category_is_the_sum_of_its_columns(self):
        frame = season_stats()
        frame.loc[frame["player_id"] == "g2", "punt_return_yards"] = 20.0
        stats, _, _ = build(frame)
        row = stats[(stats["gsis_id"] == "g2") & (stats["category_id"] == "3218")].iloc[0]
        assert row["stat_count"] == 120.0 and row["points"] == pytest.approx(12.0)

    def test_a_player_with_one_solo_tackle_and_one_with_an_assist_is_paid_for_two(self):
        frame = pd.concat([season_stats(), pd.DataFrame([stat("g2", 2026, "LB", 1, tks=1, tka=1)])])
        stats, _, _ = build(frame)
        row = stats[(stats["gsis_id"] == "g2") & (stats["season"] == 2026)
                    & (stats["category_id"] == "3120")].iloc[0]
        assert (row["stat_count"], row["points"]) == (2.0, 3.0)

    def test_a_zero_count_writes_no_row(self):
        stats, players, _ = build()
        assert not ((stats["gsis_id"] == "g1") & (stats["category_id"] == "3120")).any()
        assert (stats["stat_count"] != 0).all()

    def test_a_category_with_no_column_scores_0_and_has_no_row(self):
        colmap, unmapped = sh.column_map(CATEGORIES, points_series())
        assert unmapped == ["256g"] and "256g" not in colmap
        stats, _, _ = build()
        assert "256g" not in set(stats["category_id"])

    def test_the_crosswalk_position_wins_first_listed(self):
        _, players, _ = build()
        g3 = players[(players["gsis_id"] == "g3") & (players["season"] == 2025)].iloc[0]
        g2 = players[(players["gsis_id"] == "g2") & (players["season"] == 2025)].iloc[0]
        assert (g3["position"], g3["position_source"]) == ("DL", "fantrax")
        assert (g2["position"], g2["position_source"]) == ("LB", "nflverse")
        assert set(players["rules_season_id"]) == {"2026-2027"}

    def test_a_player_with_no_league_position_is_left_out_and_counted(self):
        stats, players, info = build()
        assert "g4" not in set(players["gsis_id"])
        assert info["no_league_position"] == {"OL": 1}

    def test_an_unknown_id_and_a_null_id_are_dropped(self):
        frame = pd.concat([season_stats(), pd.DataFrame([stat("gX", 2025, "QB", 3, py=10)])])
        stats, players, info = build(frame)
        assert info["dropped_ids"] == 1 and "gX" not in set(players["gsis_id"])
        assert players["gsis_id"].notna().all()

    def test_an_old_id_is_moved_to_its_newest(self):
        frame = pd.concat([season_stats(), pd.DataFrame([stat("gOld", 2026, "LB", 1, tks=2)])])
        links = pd.DataFrame({"old_gsis_id": ["gOld"], "new_gsis_id": ["g2"], "method": ["smart_id"],
                              "decided_date": ["2026-11-01"]})
        points = points_series()
        colmap, _ = sh.column_map(CATEGORIES, points)
        stats, players, _ = sh.build_history(frame, SNAPS, PLAYERS, CROSSWALK, POSITIONS, colmap, points,
                                             "2026-2027", links)
        assert ((players["gsis_id"] == "g2") & (players["season"] == 2026)).any()
        assert "gOld" not in set(stats["gsis_id"])

    def test_every_stat_row_has_a_player_season_row(self):
        stats, players, _ = build()
        keys = set(map(tuple, players[["gsis_id", "season"]].to_numpy()))
        assert set(map(tuple, stats[["gsis_id", "season"]].to_numpy())) <= keys

    def test_a_counted_stat_that_pays_0_keeps_its_row(self):
        stats, _, _ = build(rules=two_sided_rules())
        row = stats[(stats["gsis_id"] == "g2") & (stats["category_id"] == "3218")].iloc[0]
        assert (row["stat_count"], row["points"]) == (100.0, 0.0)


class TestTwoSidedPlayers:
    def frame(self):
        frame = season_stats()
        frame.loc[frame["player_id"] == "g3", "kickoff_return_yards"] = 100.0
        return frame

    def test_the_position_lists_keep_the_league_positions_in_listed_order(self):
        cw = pd.DataFrame({"scorer_id": ["s1", "s3", "s5", "s6", "s7"],
                           "gsis_id": ["g1", "g3", "g5", "g6", "g7"],
                           "position_raw": ["QB,CB", "DE,LB,DL", "T,LB", "ZZ,LB", "LB"]})
        lists = lists_of(cw)
        assert lists.to_dict() == {"g1": ("QB", "DB"), "g3": ("DL", "LB"), "g5": ("OL",), "g7": ("LB",)}

    def test_the_first_listed_position_that_pays_the_category_is_paid(self):
        stats, players, _ = build(self.frame(), rules=two_sided_rules())
        per = stats.set_index(["gsis_id", "season", "category_id"])
        assert per.loc[("g3", 2025, "3120"), "points"] == pytest.approx(60.0)   # DL pays 0, LB 1.5 on 40
        assert per.loc[("g3", 2025, "3218"), "points"] == pytest.approx(10.0)   # DL pays 0.1: LB's 0 is not asked
        g3 = players[(players["gsis_id"] == "g3") & (players["season"] == 2025)].iloc[0]
        assert g3["position"] == "DL"

    def test_a_category_nobody_listed_pays_scores_0_and_keeps_its_row(self):
        rules = two_sided_rules()
        rules.loc[(rules["category_id"] == "3218") & (rules["position"] == "DL"), "points"] = 0.0
        stats, _, _ = build(self.frame(), rules=rules)
        row = stats[(stats["gsis_id"] == "g3") & (stats["season"] == 2025) & (stats["category_id"] == "3218")].iloc[0]
        assert (row["stat_count"], row["points"]) == (100.0, 0.0)

    def test_a_listed_position_the_rules_lack_fails_by_name(self):
        rules = two_sided_rules()
        rules = rules[~((rules["category_id"] == "3120") & (rules["position"] == "LB"))]
        with pytest.raises(ValueError, match="3120"):
            build(self.frame(), rules=rules)


class TestGames:
    def test_snaps_from_2012_stats_rows_before_and_a_fallback(self):
        _, players, info = build()
        games = players.set_index(["gsis_id", "season"])["games"]
        assert games[("g1", 2011)] == 16          # before 2012: stats rows
        assert games[("g1", 2025)] == 3           # snaps above 0
        assert games[("g3", 2025)] == 1           # a game with 0 snaps does not count
        assert games[("g1", 2024)] == 1
        assert games[("g2", 2025)] == 15          # no mapped snap game: stats rows
        assert info["games_from_stats_rows"] >= 1


class TestFailures:
    def test_a_mapped_column_the_frame_lacks_fails_by_name(self):
        colmap, _ = sh.column_map(CATEGORIES, points_series())
        with pytest.raises(ValueError, match="def_tackles_solo"):
            sh.check_columns(season_stats().drop(columns=["def_tackles_solo"]), colmap, "season stats")

    def test_the_confirmed_columns_are_listed(self):
        colmap, _ = sh.column_map(CATEGORIES, points_series())
        assert sh.check_columns(season_stats(), colmap, "season stats") == sorted(STAT_COLS)

    def test_a_rules_category_with_no_category_row_fails_by_name(self):
        rules = pd.concat([rules_frame(), rules_frame().assign(category_id="9999")])
        with pytest.raises(ValueError, match="9999"):
            sh.rule_points(rules, CATEGORIES)

    def test_the_newest_rules_season_scores(self):
        old = rules_frame(tks_dl=9.0).assign(season_id="2025-2026")
        season_id, points = sh.rule_points(pd.concat([old, rules_frame()]), CATEGORIES)
        assert season_id == "2026-2027" and points[("3120", "DL")] == 3.5


class TestDriftVerdict:
    def frame(self, ours, theirs, pos="QB"):
        return pd.DataFrame({"ours": ours, "theirs": theirs, "position": pos, "group": "Passing"})

    def test_inside_the_threshold_passes(self):
        fig = sh.figures(self.frame([100.0, 50.4], [100.0, 50.0]))
        assert fig["pass_share"] == 1.0 and fig["exact_share"] == 0.5
        assert sh.failures("2026-2027", fig) == []

    def test_a_player_passes_within_half_a_point_plus_2_percent(self):
        fig = sh.figures(self.frame([102.4, 102.6, 0.5, 0.6], [100.0, 100.0, 0.0, 0.0]))
        assert fig["pass_share"] == 0.5

    def test_the_95_percent_share_is_the_limit(self):
        fig = sh.figures(self.frame([100.0] * 19 + [200.0], [100.0] * 20))
        assert fig["pass_share"] == 0.95 and not any("compared pass" in f for f in sh.failures("x", fig))
        fig = sh.figures(self.frame([100.0] * 18 + [200.0] * 2, [100.0] * 20))
        assert fig["pass_share"] == 0.90
        assert any("compared pass" in f and "95%" in f for f in sh.failures("x", fig))

    def test_a_position_sum_off_by_more_than_1_percent_fails(self):
        fig = sh.figures(self.frame([101.0] * 10, [100.0] * 10))
        assert sh.failures("x", fig) == []
        fig = sh.figures(self.frame([102.0] * 10, [100.0] * 10))
        assert fig["pass_share"] == 1.0
        assert any("QB summed points differ" in f and "1%" in f for f in sh.failures("x", fig))

    def test_the_old_bar_and_the_exact_share_are_reported(self):
        fig = sh.figures(self.frame([103.0, 100.0], [100.0, 100.0]))
        assert (fig["pass_share"], fig["old_share"], fig["exact_share"]) == (0.5, 1.0, 0.5)


class TestOneFigurePerScorer:
    def rows(self, fpts_by_team, starters=None):
        teams = list(fpts_by_team)
        return pd.DataFrame({"scorer_id": "s1", "period": 1, "team_key": teams,
                             "is_starter": starters or [False] * len(teams),
                             "fpts": list(fpts_by_team.values()), "fpts_offense": list(fpts_by_team.values()),
                             "fpts_defense": 0.0, "fpts_special_teams": 0.0})

    def test_one_row_is_taken_as_it_is(self):
        one, many, disagree = sh.one_figure(self.rows({"t1": 12.0}))
        assert one["fpts"].tolist() == [12.0] and (many, disagree) == (0, 0)
        assert one["pair_kind"].isna().all() and one["low"].isna().all()

    def test_two_agreeing_rows_give_one_figure_not_a_sum(self):
        one, many, disagree = sh.one_figure(self.rows({"t1": 12.0, "t15": 12.005}))
        assert len(one) == 1 and one["fpts"].iloc[0] == pytest.approx(12.005) and (many, disagree) == (0, 0)
        assert one["pair_kind"].isna().all()

    def test_two_disagreeing_rows_give_the_higher_and_keep_the_lower(self):
        one, many, disagree = sh.one_figure(self.rows({"t1": 10.0, "t15": 12.5}, starters=[True, False]))
        assert (many, disagree) == (0, 1)
        row = one.iloc[0]
        assert (row["fpts"], row["fpts_offense"], row["low"], row["pair_kind"]) == (12.5, 12.5, 10.0, "mixed")

    @pytest.mark.parametrize("starters, kind", [([False, False], "both bench"), ([True, True], "both Starters")])
    def test_a_disagreeing_pair_is_split_by_starter(self, starters, kind):
        one, _, _ = sh.one_figure(self.rows({"t1": 8.0, "t15": 10.0}, starters=starters))
        assert one["pair_kind"].iloc[0] == kind

    def test_three_rows_are_counted(self):
        _, many, _ = sh.one_figure(self.rows({"t1": 12.0, "t15": 12.0, "t20": 12.0}))
        assert many == 1

    def test_the_pair_shares_test_the_higher_row_against_the_lower(self):
        df = pd.DataFrame({"ours": [12.5, 10.0, 5.0], "theirs": [12.5, 12.5, 5.0], "low": [10.0, 10.0, None],
                           "pair_kind": ["mixed", "both Starters", None]})
        assert sh.pair_counts(df) == {"pairs": 2, "both_bench": 0, "mixed": 1, "both_starters": 1,
                                      "inside_vs_higher": 0.5, "inside_vs_lower": 0.5}


class TestDiagnostics:
    def test_how_the_misses_miss(self):
        df = pd.DataFrame({"ours": [0.0, 0.0, 5.0, 9.6, 30.0, 10.0], "theirs": [0.0, 8.0, 10.0, 10.0, 10.0, 10.0],
                           "joined": [True, False, True, True, True, True]})
        assert sh.miss_counts(df) == {"compared": 6, "misses": 4, "ours_zero_theirs_above": 1, "near_half": 1,
                                      "near_equal": 1, "elsewhere": 1, "no_row_of_ours": 1}


class TestAdpAgainstOurPeriods:
    LOOKUP = POSITIONS.set_index("position_raw")["position_group"]

    def rows(self, ids, raw, fpts):
        return pd.DataFrame({"scorer_id": [f"s{i}" for i in ids], "gsis_id": ids, "position_raw": raw,
                             "fpts": fpts})

    def test_a_player_where_both_figures_are_0_is_left_out_and_a_player_of_ours_alone_is_in(self):
        adp_rows = self.rows(["a", "b", "c", "d"], ["QB", "DL,LB", "LB", "QB"], [20.0, 21.0, 0.0, 9.0])
        df = sh.adp_comparison(adp_rows, pd.Series({"a": 20.0, "b": 25.0, "e": 5.0}),
                               pd.Series({"e": "WR"}), self.LOOKUP, NO_LINKS)
        assert sorted(df["gsis_id"]) == ["a", "b", "d", "e"]
        row = df.set_index("gsis_id")
        assert (row.loc["e", "theirs"], row.loc["e", "ours"], row.loc["e", "position"]) == (0.0, 5.0, "WR")
        assert (row.loc["b", "position"], row.loc["d", "ours"]) == ("DL", 0.0)

    def test_a_position_the_league_does_not_score_is_left_out_and_counted(self):
        adp_rows = self.rows(["a", "k"], ["QB", "T"], [20.0, 9.0])
        df = sh.adp_comparison(adp_rows, pd.Series({"a": 20.0}), pd.Series(dtype="object"), self.LOOKUP, NO_LINKS)
        assert list(df["gsis_id"]) == ["a"] and df.attrs["not_league"] == 1

    def test_one_line_per_position_and_one_in_all(self, capsys):
        df = pd.DataFrame({"gsis_id": list("abc"), "position": ["QB", "QB", "DL"], "theirs": [20.0, 10.0, 21.0],
                           "ours": [20.0, 11.0, 21.0], "group": "all"})
        sh.print_adp_lines("2026-2027 periods 1 to 2 against fact_fantrax_adp week 02", df)
        out = capsys.readouterr().out.splitlines()
        assert out == [
            "[drift] 2026-2027 periods 1 to 2 against fact_fantrax_adp week 02: position DL: 1 players; exact "
            "(within 0.05) 100.0%; inside the bar 100.0%; inside the old bar 100.0%; summed gap +0.0 (+0.00%)",
            "[drift] 2026-2027 periods 1 to 2 against fact_fantrax_adp week 02: position QB: 2 players; exact "
            "(within 0.05) 50.0%; inside the bar 50.0%; inside the old bar 100.0%; summed gap +1.0 (+3.33%)",
            "[drift] 2026-2027 periods 1 to 2 against fact_fantrax_adp week 02: all positions: 3 players; exact "
            "(within 0.05) 66.7%; inside the bar 66.7%; inside the old bar 100.0%; summed gap +1.0 (+1.96%)"]

    def test_no_player_in_the_league_positions_prints_0_players_and_does_not_raise(self, capsys):
        df = pd.DataFrame({"gsis_id": pd.Series(dtype="str"), "position": pd.Series(dtype="str"),
                           "theirs": pd.Series(dtype="float64"), "ours": pd.Series(dtype="float64"),
                           "group": pd.Series(dtype="str")})
        sh.print_adp_lines("label", df)
        assert capsys.readouterr().out.splitlines() == ["[drift] label: all positions: 0 players compared"]


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    tables = {"dim_scoring_period": PERIODS, "dim_scoring_category": CATEGORIES,
              "dim_fantrax_scoring_rule": rules_frame(), "dim_nfl_players": PLAYERS,
              "dim_fantrax_crosswalk": CROSSWALK, "dim_position": POSITIONS,
              "fact_period_scoring": PERIOD_SCORING, "fact_fantrax_adp": adp()}
    for name, df in tables.items():
        df.to_parquet(tmp_path / f"{name}.parquet", index=False)
    frames = {"stats": season_stats(), "snaps": SNAPS, "weeks": WEEKS, "schedule": SCHEDULE}
    calls = []

    def load(seasons, week_seasons):
        calls.append((list(seasons), list(week_seasons)))
        return frames
    monkeypatch.setattr(sh, "load_nflverse", load)
    return tmp_path, calls


def serve(monkeypatch, **frames):
    served = {"stats": season_stats(), "snaps": SNAPS, "weeks": WEEKS, "schedule": SCHEDULE, **frames}
    calls = []

    def load(seasons, week_seasons):
        calls.append((list(seasons), list(week_seasons)))
        return served
    monkeypatch.setattr(sh, "load_nflverse", load)
    return calls


def past_row(gsis_id, season, category_id):
    stats = etl.read_table(sh.STAT_TABLE)
    return stats[(stats["gsis_id"] == gsis_id) & (stats["season"] == season)
                 & (stats["category_id"] == category_id)].iloc[0]


class TestMain:
    def test_it_writes_both_tables_and_the_drift_passes(self, world, capsys):
        tmp, calls = world
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert calls[0] == (list(range(2011, 2027)), [2026])
        stats, players = etl.read_table(sh.STAT_TABLE), etl.read_table(sh.PLAYER_TABLE)
        assert set(players["season"]) == set(range(2011, 2027))
        assert len(stats) and (stats["stat_count"] != 0).all()
        assert "drift inside the threshold" in out
        assert "2025 season totals: 3 compared" in out
        assert "2026-2027 period 1: 2 compared; exact (within 0.05) 100.0%" in out
        assert "held but not closed [2]" in out and "not compared (no Fantrax figure) [3]" in out
        assert "['BK']" in out and "has no nflverse column" in out
        assert "'no_row_of_ours': 0" in out
        assert "{'players': 2, 'more_than_one': 0, 'max_rows': 1}" in out
        assert "'nfl_weeks_stamped': 1" in out
        assert "0 of 28 rules rows of 2026-2027 pay 0" in out
        assert ("2026-2027 periods 1 to 2 against fact_fantrax_adp week 02: all positions: 2 players; exact "
                "(within 0.05) 100.0%; inside the bar 100.0%; inside the old bar 100.0%; "
                "summed gap +0.0 (+0.00%)") in out
        assert "2026-2027 periods 1 to 2 against fact_fantrax_adp week 02: position DL: 1 players" in out
        assert "tackle counts" not in out

    def test_an_unchanged_run_writes_nothing(self, world, capsys, monkeypatch):
        tmp, calls = world
        sh.main()
        capsys.readouterr()
        monkeypatch.setattr(sh, "write_table", lambda *a, **k: pytest.fail("a write on an unchanged run"))
        assert sh.main() == 0
        assert calls[1] == (list(range(2011, 2027)), [2026])
        assert "nothing written" in capsys.readouterr().out

    def test_a_write_that_fails_midway_is_made_good_by_the_next_run(self, world, capsys, monkeypatch):
        tmp, calls = world
        real = sh.write_table
        seen = []

        def second_fails(name, *a, **k):
            seen.append(name)
            if len(seen) == 2:
                raise RuntimeError("the second write failed")
            return real(name, *a, **k)
        monkeypatch.setattr(sh, "write_table", second_fails)
        with pytest.raises(RuntimeError, match="the second write failed"):
            sh.main()
        assert seen == [sh.STAT_TABLE, sh.PLAYER_TABLE]
        again = []
        monkeypatch.setattr(sh, "write_table", lambda name, *a, **k: again.append(name) or real(name, *a, **k))
        assert sh.main() == 0
        assert again == [sh.PLAYER_TABLE]
        stats, players = etl.read_table(sh.STAT_TABLE), etl.read_table(sh.PLAYER_TABLE)
        assert set(players["season"]) == set(range(2011, 2027)) == set(stats["season"])

    def test_a_rules_change_rescores_every_season(self, world, capsys):
        tmp, calls = world
        sh.main()
        rules = rules_frame(tks_dl=3.5)
        rules.loc[rules["category_id"] == "2870", "points"] = 0.05
        rules.to_parquet(tmp / "dim_fantrax_scoring_rule.parquet", index=False)
        adp(week2=(25.0, 21.0, 0.0)).assign(fpts=lambda d: d["fpts"].where(
            ~((d["scorer_id"] == "s1") & (d["season"] == 2025)), 150.0)).to_parquet(
            tmp / "fact_fantrax_adp.parquet", index=False)
        PERIOD_SCORING.assign(fpts=[12.5, 10.5, 99.0]).to_parquet(tmp / "fact_period_scoring.parquet",
                                                                 index=False)
        assert sh.main() == 0
        assert calls[1][0] == list(range(2011, 2027))
        stats = etl.read_table(sh.STAT_TABLE).set_index(["gsis_id", "season", "category_id"])
        assert stats.loc[("g1", 2011, "2870"), "points"] == pytest.approx(200.0)

    def test_a_changed_map_line_changes_the_past_seasons(self, world, capsys, monkeypatch):
        tmp, _ = world
        frame = season_stats()
        frame.loc[frame["player_id"] == "g2", "punt_return_yards"] = 20.0
        serve(monkeypatch, stats=frame)
        sh.main()
        assert past_row("g2", 2025, "3218")["stat_count"] == 120.0
        categories = CATEGORIES.assign(nflverse_columns=["passing_yards", "def_tackles_solo+def_tackles_with_assist",
                                                         "kickoff_return_yards", None])
        categories.to_parquet(tmp / "dim_scoring_category.parquet", index=False)
        assert sh.main() == 0
        assert past_row("g2", 2025, "3218")["stat_count"] == 100.0

    def test_a_new_category_comes_into_the_past_seasons(self, world, capsys, monkeypatch):
        tmp, _ = world
        frame = season_stats()
        frame.loc[(frame["player_id"] == "g3") & (frame["season"] == 2025), "def_tackles_with_assist"] = 4.0
        serve(monkeypatch, stats=frame)
        sh.main()
        assert not ((etl.read_table(sh.STAT_TABLE)["category_id"] == "9998").any())
        extra = pd.DataFrame({"category_id": ["9998"], "category_code": ["TkA"], "category_name": ["Assists"],
                              "category_group": ["Defense, tackles"], "group_sort_order": [5], "unit": ["Defense"],
                              "nflverse_columns": ["def_tackles_with_assist"]})
        pd.concat([CATEGORIES, extra]).to_parquet(tmp / "dim_scoring_category.parquet", index=False)
        more = rules_frame()
        pd.concat([more, more[more["category_id"] == "256g"].assign(category_id="9998", points=0.5)]).to_parquet(
            tmp / "dim_fantrax_scoring_rule.parquet", index=False)
        assert sh.main() == 0
        row = past_row("g3", 2025, "9998")
        assert (row["stat_count"], row["points"]) == (4.0, 2.0)

    def test_a_player_fantrax_lists_elsewhere_is_scored_there_in_every_season(self, world, capsys, monkeypatch):
        tmp, _ = world
        sh.main()
        assert past_row("g3", 2025, "3120")["points"] == pytest.approx(140.0)
        CROSSWALK.assign(position_raw=["QB", "LB"]).to_parquet(tmp / "dim_fantrax_crosswalk.parquet", index=False)
        PERIOD_SCORING.assign(fpts=[10.0, 4.5, 99.0], fpts_defense=[0.0, 4.5, 0.0]).to_parquet(
            tmp / "fact_period_scoring.parquet", index=False)
        assert sh.main() == 0
        assert past_row("g3", 2025, "3120")["points"] == pytest.approx(60.0)
        players = etl.read_table(sh.PLAYER_TABLE)
        assert set(players.loc[players["gsis_id"] == "g3", "position"]) == {"LB"}

    def test_a_season_that_leaves_the_window_is_gone_after_the_next_write(self, world, capsys, monkeypatch):
        tmp, calls = world
        sh.main()
        assert 2011 in set(etl.read_table(sh.PLAYER_TABLE)["season"])
        next_season = PERIODS.iloc[[0]].assign(season_id="2027-2028", period=1,
                                               start_date=pd.Timestamp("2027-09-09"),
                                               end_date=pd.Timestamp("2027-09-17"), update_set_state=None)
        pd.concat([PERIODS, next_season]).to_parquet(tmp / "dim_scoring_period.parquet", index=False)
        calls = serve(monkeypatch, snaps=pd.concat([SNAPS, pd.DataFrame([snap("p1", 2026, "s2026", off=1)])]))
        assert sh.main() == 0
        assert calls[-1][0] == list(range(2012, 2028))
        for table in (sh.STAT_TABLE, sh.PLAYER_TABLE):
            assert set(etl.read_table(table)["season"]) == set(range(2012, 2027))

    def test_a_missing_past_season_fails_by_name_and_writes_nothing(self, world, monkeypatch):
        tmp, _ = world
        frame = season_stats()
        serve(monkeypatch, stats=frame[frame["season"] != 2020])
        with pytest.raises(RuntimeError, match="2020"):
            sh.main()
        assert not (tmp / f"{sh.STAT_TABLE}.parquet").exists()
        assert not (tmp / f"{sh.PLAYER_TABLE}.parquet").exists()

    def test_a_past_season_with_stats_and_no_snap_rows_fails_by_name_and_writes_nothing(self, world, monkeypatch):
        tmp, _ = world
        serve(monkeypatch, snaps=SNAPS[SNAPS["season"] != 2020])
        with pytest.raises(RuntimeError, match="snap") as raised:
            sh.main()
        assert "2020" in str(raised.value)
        assert not (tmp / f"{sh.STAT_TABLE}.parquet").exists()
        assert not (tmp / f"{sh.PLAYER_TABLE}.parquet").exists()

    def test_2012_with_no_snap_rows_passes_on_its_stats_rows(self, world, capsys):
        tmp, _ = world
        assert sh.main() == 0
        games = etl.read_table(sh.PLAYER_TABLE).set_index(["gsis_id", "season"])["games"]
        assert games[("g1", 2012)] == 16 and games[("g1", 2013)] == 1
        assert "season 2012 has no regular-season snap rows" not in capsys.readouterr().out

    def test_the_newest_season_with_no_snap_rows_passes_and_is_printed(self, world, capsys):
        tmp, _ = world
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "season 2026 has no regular-season snap rows yet: its games come from the stats rows" in out
        assert (tmp / f"{sh.STAT_TABLE}.parquet").exists()

    def test_a_missing_newest_season_passes_while_none_of_it_is_stored(self, world, capsys, monkeypatch):
        tmp, _ = world
        frame = season_stats()
        serve(monkeypatch, stats=frame[frame["season"] != 2026])
        assert sh.main() == 0
        assert set(etl.read_table(sh.PLAYER_TABLE)["season"]) == set(range(2011, 2026))

    def test_a_missing_newest_season_fails_once_some_of_it_is_stored(self, world, monkeypatch):
        tmp, _ = world
        sh.main()
        before = etl.read_table(sh.STAT_TABLE)
        frame = season_stats()
        serve(monkeypatch, stats=frame[frame["season"] != 2026])
        with pytest.raises(RuntimeError, match="2026"):
            sh.main()
        pd.testing.assert_frame_equal(etl.read_table(sh.STAT_TABLE), before)
        assert 2026 in set(etl.read_table(sh.PLAYER_TABLE)["season"])

    def test_a_second_run_with_a_two_sided_player_writes_nothing(self, world, capsys, monkeypatch):
        tmp, calls = world
        two_sided_rules().to_parquet(tmp / "dim_fantrax_scoring_rule.parquet", index=False)
        PERIOD_SCORING.assign(fpts=[10.0, 4.5, 99.0], fpts_defense=[0.0, 4.5, 0.0]).to_parquet(
            tmp / "fact_period_scoring.parquet", index=False)
        assert sh.main() == 0
        stats = etl.read_table(sh.STAT_TABLE).set_index(["gsis_id", "season", "category_id"])
        assert stats.loc[("g3", 2025, "3120"), "points"] == pytest.approx(60.0)
        capsys.readouterr()
        monkeypatch.setattr(sh, "write_table", lambda *a, **k: pytest.fail("a write on an unchanged run"))
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "nothing written" in out
        assert "2 of 28 rules rows of 2026-2027 pay 0" in out

    def test_a_checkout_without_the_two_declarations_still_prints_the_report(self, world, capsys, monkeypatch):
        tmp, _ = world
        full = etl._registry()
        monkeypatch.setattr(etl, "_registry",
                            lambda: {k: v for k, v in full.items() if k not in (sh.STAT_TABLE, sh.PLAYER_TABLE)})
        PERIOD_SCORING.assign(fpts=[20.0, 10.5, 99.0]).to_parquet(tmp / "fact_period_scoring.parquet", index=False)
        with pytest.raises(sh.DriftError):
            sh.main()
        out = capsys.readouterr().out
        assert "fact_scored_season_stat is not declared in the registry of this checkout" in out
        assert "2026-2027 all compared periods: 2 compared" in out

    def test_2025_drift_is_printed_only(self, world, capsys):
        tmp, _ = world
        adp(g2_fpts=200.0).to_parquet(tmp / "fact_fantrax_adp.parquet", index=False)
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "2025 season totals: 3 compared" in out
        assert "printed only, does not fail the step: 2025: 66.7% of 3 compared pass" in out
        assert (tmp / f"{sh.STAT_TABLE}.parquet").exists()

    def test_2026_drift_past_the_bar_fails_before_any_write(self, world, capsys):
        tmp, _ = world
        PERIOD_SCORING.assign(fpts=[20.0, 10.5, 99.0]).to_parquet(tmp / "fact_period_scoring.parquet", index=False)
        with pytest.raises(sh.DriftError, match="2026-2027"):
            sh.main()
        assert not (tmp / f"{sh.STAT_TABLE}.parquet").exists()
        assert not (tmp / f"{sh.PLAYER_TABLE}.parquet").exists()

    def test_an_older_compared_season_is_printed_and_fails_nothing(self, world, capsys):
        tmp, _ = world
        pd.concat([rules_frame(), rules_frame().assign(season_id="2027-2028")]).to_parquet(
            tmp / "dim_fantrax_scoring_rule.parquet", index=False)
        PERIOD_SCORING.assign(fpts=[20.0, 10.5, 99.0]).to_parquet(tmp / "fact_period_scoring.parquet", index=False)
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "printed only, not gated" in out and "2026-2027: 50.0% of 2 compared pass" in out
        assert "drift was not checked" in out and "drift inside the threshold" not in out
        assert (tmp / f"{sh.STAT_TABLE}.parquet").exists()

    def test_a_run_with_no_closed_period_says_the_drift_was_not_checked(self, world, capsys):
        tmp, _ = world
        PERIODS.assign(update_set_state=None).to_parquet(tmp / "dim_scoring_period.parquet", index=False)
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "drift was not checked" in out and "drift inside the threshold" not in out

    def test_a_player_in_both_conferences_is_compared_once(self, world, capsys):
        tmp, _ = world
        second = PERIOD_SCORING.iloc[[0]].assign(team_key="t15")
        pd.concat([PERIOD_SCORING, second]).to_parquet(tmp / "fact_period_scoring.parquet", index=False)
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "2026-2027 period 1: 2 compared; exact (within 0.05) 100.0%" in out
        assert "0 scorer-period(s) whose rows disagree" in out

    def test_a_disagreeing_pair_compares_the_higher_and_does_not_fail(self, world, capsys):
        tmp, _ = world
        lower = PERIOD_SCORING.iloc[[0]].assign(team_key="t15", fpts=8.0, fpts_offense=8.0, is_starter=False)
        pd.concat([PERIOD_SCORING, lower]).to_parquet(tmp / "fact_period_scoring.parquet", index=False)
        assert sh.main() == 0
        out = capsys.readouterr().out
        assert "1 scorer-period(s) whose rows disagree" in out
        assert ("{'pairs': 1, 'both_bench': 0, 'mixed': 1, 'both_starters': 0, "
                "'inside_vs_higher': 1.0, 'inside_vs_lower': 0.0}") in out

    def test_a_third_row_fails_before_any_write(self, world):
        tmp, _ = world
        extra = [PERIOD_SCORING.iloc[[0]].assign(team_key=t) for t in ("t15", "t20")]
        pd.concat([PERIOD_SCORING, *extra]).to_parquet(tmp / "fact_period_scoring.parquet", index=False)
        with pytest.raises(sh.DriftError, match="more than 2 rows"):
            sh.main()
        assert not (tmp / f"{sh.STAT_TABLE}.parquet").exists()

    def test_a_missing_mapped_column_fails_before_any_write(self, world, monkeypatch):
        tmp, _ = world
        frames = {"stats": season_stats().drop(columns=["punt_return_yards"]), "snaps": SNAPS,
                  "weeks": WEEKS, "schedule": SCHEDULE}
        monkeypatch.setattr(sh, "load_nflverse", lambda seasons, week_seasons: frames)
        with pytest.raises(ValueError, match="punt_return_yards"):
            sh.main()
        assert not (tmp / f"{sh.STAT_TABLE}.parquet").exists()


class TestStampPeriodMoved:
    def test_02g_and_02i_share_the_one_in_etl_helpers(self):
        nv = importlib.import_module("02g_nflverse_inseason")
        assert nv.stamp_period is etl.stamp_period is sh.stamp_period
