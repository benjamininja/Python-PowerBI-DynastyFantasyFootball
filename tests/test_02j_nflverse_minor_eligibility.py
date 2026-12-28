"""02j: minors eligibility from nflverse career games (#524).

The rule (planner ruling on #524, the games rule of #473 Q7): a game is a
regular-season game with a snap from 2012 on, a regular-season stats row
before it; playoffs never count; eligible while the count is 20 or fewer.
The builders are I/O free and tested on small frames; main() runs against a
temp data dir with the nflverse loads patched out.
"""
import importlib
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebooks"))
import etl_helpers as etl

ne = importlib.import_module("02j_nflverse_minor_eligibility")

NO_LINKS = pd.DataFrame()
PERIODS = pd.DataFrame({
    "season_id": ["2026-2027"] * 2,
    "period": [1, 2],
    "start_date": pd.to_datetime(["2026-09-09", "2026-09-17"]),
    "end_date": pd.to_datetime(["2026-09-17", "2026-09-24"]),
})
LOOKUP = pd.Series({"p1": "g1", "p2": "g2"})


def snap(pfr, game, season=2026, kind="REG", off=10.0, de=0.0, st=0.0, pos="WR"):
    return {"game_id": game, "season": season, "game_type": kind, "pfr_player_id": pfr,
            "position": pos, "offense_snaps": off, "defense_snaps": de, "st_snaps": st}


def players(*rows):
    return pd.DataFrame(rows, columns=["gsis_id", "pfr_id", "last_season"])


SEASON = "2026-2027"
SEASONS = pd.DataFrame({
    "season_id": ["2026-2027", "2027-2028"],
    "season_fantasy_start_date": pd.to_datetime(["2026-03-01", "2027-03-01"]),
    "season_fantasy_end_date": pd.to_datetime(["2027-02-28", "2028-02-29"]),
})
NEXT_PERIODS = PERIODS.assign(season_id="2027-2028",
                              start_date=PERIODS["start_date"] + pd.Timedelta(days=365),
                              end_date=PERIODS["end_date"] + pd.Timedelta(days=365))


class TestSeasonAndWeek:
    def test_the_season_is_the_first_year_of_the_league_season(self):
        assert ne.current_season("2026-2027") == 2026
        assert ne.current_season("2027-2028") == 2027

    def test_the_season_of_a_day_is_the_dim_season_span_holding_it(self):
        assert ne.season_id_of_day(date(2027, 2, 28), SEASONS) == "2026-2027"
        assert ne.season_id_of_day(date(2027, 3, 1), SEASONS) == "2027-2028"

    def test_a_day_no_span_holds_has_no_season(self):
        with pytest.raises(ValueError, match="no dim_season span holds"):
            ne.season_id_of_day(date(2029, 3, 1), SEASONS)

    def test_the_week_is_the_two_digit_period_holding_the_day(self):
        assert ne.week_label(date(2026, 9, 10), PERIODS, SEASON) == "01"
        assert ne.week_label(date(2026, 9, 20), PERIODS, SEASON) == "02"

    def test_a_day_before_the_first_period_is_pre(self):
        assert ne.week_label(date(2026, 7, 1), PERIODS, SEASON) == "PRE"

    def test_a_day_after_the_last_period_is_post(self):
        assert ne.week_label(date(2026, 9, 25), PERIODS, SEASON) == "POST"
        assert ne.week_label(date(2027, 1, 20), PERIODS, SEASON) == "POST"

    def test_the_last_day_of_the_last_period_still_holds_its_two_digits(self):
        assert ne.week_label(date(2026, 9, 24), PERIODS, SEASON) == "02"

    def test_a_day_between_two_seasons_is_pre_of_the_next_season_with_no_period_yet(self):
        assert ne.week_label(date(2027, 3, 5), PERIODS, "2027-2028") == "PRE"

    def test_an_early_renewal_leaves_the_day_in_the_season_it_is_in(self):
        both = pd.concat([PERIODS, NEXT_PERIODS])
        assert ne.week_label(date(2027, 2, 20), both, SEASON) == "POST"
        assert ne.week_label(date(2027, 2, 20), both, ne.season_id_of_day(date(2027, 2, 20), SEASONS)) == "POST"

    def test_the_periods_of_another_season_are_not_read(self):
        both = pd.concat([PERIODS.assign(season_id="2025-2026",
                                         start_date=PERIODS["start_date"] - pd.Timedelta(days=365),
                                         end_date=PERIODS["end_date"] - pd.Timedelta(days=365)), PERIODS])
        assert ne.week_label(date(2025, 9, 10), both, SEASON) == "PRE"
        assert ne.week_label(date(2026, 3, 1), both, SEASON) == "PRE"


class TestPfrLookup:
    def test_both_sources_fill_the_map_and_the_player_dim_wins_a_clash(self):
        ids = pd.DataFrame({"pfr_id": ["p1", "p2", None], "gsis_id": ["gX", "g2", "g3"]})
        dim = players(("g1", "p1", 2026), ("g4", None, 2026))
        got = ne.pfr_lookup(dim, ids)
        assert got.to_dict() == {"p1": "g1", "p2": "g2"}


class TestSnapGames:
    def test_a_regular_season_game_with_a_snap_counts_once(self):
        snaps = pd.DataFrame([snap("p1", "g-a"), snap("p1", "g-b"), snap("p1", "g-b")])
        got, _ = ne.snap_games(snaps, LOOKUP)
        assert got.to_dict() == {"g1": 2}

    def test_a_playoff_game_never_counts(self):
        got, _ = ne.snap_games(pd.DataFrame([snap("p1", "g-a", kind="POST"),
                                             snap("p1", "g-b", kind="REG")]), LOOKUP)
        assert got.to_dict() == {"g1": 1}

    def test_a_snap_on_any_unit_counts_and_no_snap_does_not(self):
        snaps = pd.DataFrame([snap("p1", "g-a", off=0.0, st=3.0), snap("p2", "g-b", off=0.0),
                              snap("p2", "g-c", off=None, de=None, st=None)])
        got, _ = ne.snap_games(snaps, LOOKUP)
        assert got.to_dict() == {"g1": 1}

    def test_a_season_before_2012_is_left_to_the_stats_rows(self):
        got, _ = ne.snap_games(pd.DataFrame([snap("p1", "g-old", season=2011),
                                             snap("p1", "g-new")]), LOOKUP)
        assert got.to_dict() == {"g1": 1}

    def test_a_row_with_no_gsis_id_is_counted_by_position_and_left_out(self):
        snaps = pd.DataFrame([snap("p1", "g-a"), snap("x9", "g-a", pos="T"), snap("x8", "g-b", pos="T")])
        got, unmapped = ne.snap_games(snaps, LOOKUP)
        assert got.to_dict() == {"g1": 1} and unmapped == {"T": 2}


class TestStatGames:
    def test_the_games_column_is_summed_for_seasons_before_2012_only(self):
        stats = pd.DataFrame({"player_id": ["g1", "g1", "g1", None],
                              "season": [2010, 2011, 2012, 2010], "games": [10, 6, 16, 3]})
        assert ne.stat_games(stats).to_dict() == {"g1": 16}


class TestCareerGames:
    def test_the_two_counts_are_added(self):
        got = ne.career_games(pd.Series({"g1": 5}), pd.Series({"g1": 7, "g2": 2}), NO_LINKS)
        assert got.to_dict() == {"g1": 12, "g2": 2}

    def test_a_renumbered_player_keeps_one_count(self):
        links = pd.DataFrame([["old1", "g1", "x", "2026-01-01"]], columns=etl.GSIS_LINK_COLUMNS)
        got = ne.career_games(pd.Series({"g1": 5}), pd.Series({"old1": 7}), links)
        assert got.to_dict() == {"g1": 12}


class TestBuildEligibility:
    def build(self, games, players_frame, links=NO_LINKS):
        return ne.build_eligibility(players_frame, pd.Series(games, dtype="int64"), 2026, "02",
                                    "2026-09-18", links).set_index("gsis_id")

    def test_twenty_games_is_eligible_and_twenty_one_is_not(self):
        df = self.build({"g1": 20, "g2": 21},
                        players(("g1", "p1", 2026), ("g2", "p2", 2026)))
        assert df["eligible"].to_dict() == {"g1": True, "g2": False}
        assert df["career_games"].to_dict() == {"g1": 20, "g2": 21}

    def test_a_player_with_no_game_has_zero_and_is_eligible(self):
        df = self.build({"g1": 3}, players(("g1", "p1", 2026), ("g5", "p5", 2026)))
        assert df.loc["g5", "career_games"] == 0 and bool(df.loc["g5", "eligible"])

    def test_the_pool_is_this_season_and_last_season_s_players(self):
        df = self.build({"g1": 3}, players(("g1", "p1", 2026), ("g2", "p2", 2025), ("g3", "p3", 2024)))
        assert sorted(df.index) == ["g1", "g2"]

    def test_an_id_a_newer_one_replaced_is_not_a_player(self):
        links = pd.DataFrame([["old1", "g1", "x", "2026-01-01"]], columns=etl.GSIS_LINK_COLUMNS)
        df = self.build({"g1": 3}, players(("g1", "p1", 2026), ("old1", "p1", 2026)), links)
        assert list(df.index) == ["g1"]

    def test_the_columns_and_types_are_the_registry_s(self):
        df = ne.build_eligibility(players(("g1", "p1", 2026)), pd.Series({"g1": 3}), 2026, "02",
                                  "2026-09-18", NO_LINKS)
        assert list(df.columns) == list(ne.DTYPES)
        assert [str(df[c].dtype) for c in ("season", "career_games", "eligible")] == [
            "int64", "int64", "bool"]

    def test_an_empty_count_stops_the_build_rather_than_make_everyone_eligible(self):
        with pytest.raises(ValueError, match="came back empty"):
            ne.build_eligibility(players(("g1", "p1", 2026)), pd.Series(dtype="int64"), 2026, "02",
                                 "2026-09-18", NO_LINKS)


LINK_OLD_TO_G1 = pd.DataFrame([["old1", "g1", "smart_id", "2026-11-18"]], columns=etl.GSIS_LINK_COLUMNS)


def capture(rows, week="10"):
    return pd.DataFrame([(g, 2026, week, "2026-11-17", n, n <= ne.GAMES_LIMIT) for g, n in rows],
                        columns=list(ne.DTYPES)).astype(ne.DTYPES)


class TestRemapHistory:
    def test_a_stored_old_id_moves_to_its_newest_id(self):
        got = ne.remap_history(capture([("old1", 5), ("g2", 3)]), LINK_OLD_TO_G1)
        assert got.set_index("gsis_id")["career_games"].to_dict() == {"g1": 5, "g2": 3}

    def test_a_chain_ends_on_the_newest_id(self):
        links = pd.DataFrame([["a", "b", "x", "2026-11-01"], ["b", "g1", "x", "2026-11-18"]],
                             columns=etl.GSIS_LINK_COLUMNS)
        assert ne.remap_history(capture([("a", 5)]), links)["gsis_id"].tolist() == ["g1"]

    def test_two_rows_that_share_a_key_keep_the_larger_count(self):
        got = ne.remap_history(capture([("old1", 5), ("g1", 9)]), LINK_OLD_TO_G1)
        assert got["career_games"].tolist() == [9] and got["gsis_id"].tolist() == ["g1"]

    def test_an_unlinked_id_stays_and_no_links_change_nothing(self):
        stored = capture([("old1", 5), ("g2", 3)])
        assert ne.remap_history(stored, NO_LINKS)["gsis_id"].tolist() == ["g2", "old1"]
        assert ne.remap_history(stored, LINK_OLD_TO_G1.assign(old_gsis_id="zz"))["gsis_id"].tolist() == [
            "g2", "old1"]

    def test_the_key_stays_unique_across_weeks(self):
        stored = pd.concat([capture([("old1", 5), ("g1", 5)], "10"), capture([("old1", 6)], "11")])
        got = ne.remap_history(stored, LINK_OLD_TO_G1)
        assert not got.duplicated(ne.KEY).any() and len(got) == 2


class TestMain:
    SNAPS = pd.DataFrame([snap("p1", "g-a"), snap("p1", "g-b"), snap("p2", "g-a"),
                          snap("x9", "g-a", pos="T")])
    STATS = pd.DataFrame({"player_id": ["g2"], "season": [2010], "games": [30]})
    IDS = pd.DataFrame({"pfr_id": ["p1", "p2"], "gsis_id": ["g1", "g2"]})

    @pytest.fixture
    def env(self, tmp_path, monkeypatch):
        monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
        root = Path(__file__).resolve().parents[1] / "data"
        published = pd.read_parquet(root / "dim_scoring_period.parquet")
        etl.write_table("dim_scoring_period", published[published["season_id"] == "2026-2027"])
        etl.write_table("dim_season", pd.read_parquet(root / "dim_season.parquet"))
        dim = pd.read_parquet(root / "dim_nfl_players.parquet").iloc[:3].copy()
        dim["gsis_id"], dim["pfr_id"], dim["last_season"] = ["g1", "g2", "g3"], ["p1", "p2", None], 2026
        etl.write_table("dim_nfl_players", dim)
        frames = {"snaps": self.SNAPS, "stats": self.STATS, "ids": self.IDS}
        monkeypatch.setattr(ne, "load_nflverse", lambda season: frames)
        return tmp_path

    def test_it_writes_one_capture_through_the_seam(self, env, capsys):
        assert ne.main() == 0
        df = etl.read_table(ne.TABLE).set_index("gsis_id")
        assert df["career_games"].to_dict() == {"g1": 2, "g2": 31, "g3": 0}
        assert df["eligible"].to_dict() == {"g1": True, "g2": False, "g3": True}
        assert df["capture_date"].nunique() == 1
        assert "1 snap row(s) with no gsis_id, by position: {'T': 1}" in capsys.readouterr().out

    def test_a_rerun_replaces_its_week_and_keeps_another(self, env):
        ne.main()
        old = etl.read_table(ne.TABLE).assign(week="01")
        etl.write_table(ne.TABLE, old, mode="replace_partition", keys=("season", "week"))
        ne.main()
        now = etl.read_table(ne.TABLE)
        assert now["week"].nunique() == 2 and len(now) == 6

    def test_a_link_added_after_a_capture_moves_that_capture_s_id(self, env):
        ne.main()
        etl.write_table(ne.TABLE, capture([("g2", 31), ("g9", 4)], "10"), mode="replace_partition",
                        keys=("season", "week"))
        etl.write_table(etl.GSIS_LINK_TABLE,
                        pd.DataFrame([["g9", "g3", "smart_id", "2026-11-18"]], columns=etl.GSIS_LINK_COLUMNS))
        ne.main()
        now = etl.read_table(ne.TABLE)
        week10 = now[now["week"] == "10"].set_index("gsis_id")["career_games"].to_dict()
        assert week10 == {"g2": 31, "g3": 4}
        assert not now["gsis_id"].isin(["g9"]).any()

    @pytest.fixture
    def season(self, env, monkeypatch):
        table = etl.read_table("dim_scoring_period")
        newest = table[table["season_id"] == table["season_id"].max()]
        first, last = newest["start_date"].min(), newest["end_date"].max()

        def run_on(day):
            monkeypatch.setattr(etl, "league_date", lambda: day)
            ne.main()
            return etl.read_table(ne.TABLE)

        before = (first - pd.Timedelta(days=30)).date()
        after = (last + pd.Timedelta(days=10)).date()
        return run_on, before, after, newest, table

    def test_a_run_after_the_last_period_leaves_the_preseason_capture_as_it_was(self, season):
        run_on, before, after, _, _ = season
        pre = run_on(before)
        assert set(pre["week"]) == {"PRE"}
        both = run_on(after)
        assert set(both["week"]) == {"PRE", "POST"}
        kept = both[both["week"] == "PRE"].reset_index(drop=True)
        pd.testing.assert_frame_equal(kept, pre.reset_index(drop=True))
        post = both[both["week"] == "POST"]
        assert set(post["capture_date"]) == {after.isoformat()}
        assert set(post["season"]) == set(pre["season"])

    def test_a_second_run_after_the_last_period_replaces_the_post_rows_only(self, season, monkeypatch):
        run_on, before, after, _, _ = season
        pre = run_on(before)
        first = run_on(after)
        later = (pd.Timestamp(after) + pd.Timedelta(days=3)).date()
        second = run_on(later)
        assert len(second) == len(first)
        assert set(second.loc[second["week"] == "POST", "capture_date"]) == {later.isoformat()}
        pd.testing.assert_frame_equal(second[second["week"] == "PRE"].reset_index(drop=True),
                                      pre.reset_index(drop=True))

    def test_a_day_between_two_seasons_is_pre_of_the_newest_season(self, season):
        run_on, _, _, newest, table = season
        gap = newest["start_date"].min() - pd.Timedelta(days=10)
        older = table.assign(season_id="2020-2021",
                             start_date=table["start_date"] - pd.Timedelta(days=3650),
                             end_date=table["end_date"] - pd.Timedelta(days=3650))
        older = older[older["season_id"] == "2020-2021"]
        etl.write_table("dim_scoring_period", pd.concat([older, table], ignore_index=True))
        got = run_on(gap.date())
        assert set(got["week"]) == {"PRE"}

    def test_an_early_renewal_writes_no_2027_row_before_march_first(self, season):
        run_on, _, _, newest, table = season
        renewed = newest.assign(season_id="2027-2028",
                                start_date=newest["start_date"] + pd.Timedelta(days=365),
                                end_date=newest["end_date"] + pd.Timedelta(days=365))
        etl.write_table("dim_scoring_period", pd.concat([table, renewed], ignore_index=True))
        got = run_on(date(2027, 2, 20))
        assert set(got["season"]) == {2026} and set(got["week"]) == {"POST"}

    def test_a_late_renewal_writes_no_post_row_under_2027(self, season):
        run_on, _, _, _, _ = season
        got = run_on(date(2027, 3, 5))
        assert set(got["season"]) == {2027} and set(got["week"]) == {"PRE"}

    def test_a_day_no_dim_season_span_holds_writes_nothing(self, season):
        run_on, _, _, _, _ = season
        with pytest.raises(ValueError, match="no dim_season span holds"):
            run_on(date(2031, 3, 5))
        assert not etl.table_exists(ne.TABLE)

    def test_an_empty_load_writes_nothing(self, env, monkeypatch):
        empty = {"snaps": self.SNAPS.iloc[:0], "stats": self.STATS.iloc[:0], "ids": self.IDS}
        monkeypatch.setattr(ne, "load_nflverse", lambda season: empty)
        with pytest.raises(ValueError, match="came back empty"):
            ne.main()
        assert not etl.table_exists(ne.TABLE)
