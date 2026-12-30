"""04p: the Update-Set state machine and the Division Gate (#117, ADR-0016
amendment decisions 12 and 14).

The parser tests on the real payload shape live in test_fantrax_parsers.py
(TestLeagueInfo). These run on hand-built inputs, because they need instants
and team layouts the capture does not hold: every state transition, a closed
period carried forward, and each way a division can fail to map to one
Conference.
"""
import importlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

import pandas as pd
import pytest

import etl_checks as ec
from conftest import closeable

lg = importlib.import_module("04p_fantrax_league_info")


def ts(text):
    return pd.Timestamp(text, tz="UTC")


START, END, NEXT_END = ts("2026-09-10 00:20"), ts("2026-09-18 00:14:59"), ts("2026-09-25 00:14:59")
SECOND = pd.Timedelta(seconds=1)


def state(now, is_playoff=False, prior=None, checks_pass=False, next_end_at=NEXT_END):
    return lg.update_set_state(START, END, next_end_at, now, is_playoff,
                               prior=prior, checks_pass=checks_pass)


class TestUpdateSetState:
    def test_not_started_has_no_state(self):
        assert state(START - SECOND) is None

    def test_open_from_the_first_instant_to_the_last(self):
        assert state(START) == "open"
        assert state(END) == "open"

    def test_closing_once_the_period_has_ended(self):
        assert state(END + SECOND) == "closing"

    def test_closing_while_the_next_period_is_in_play(self):
        # Checks passing is not enough: the following period must have ended.
        assert state(NEXT_END, checks_pass=True) == "closing"

    def test_closing_until_the_checks_pass(self):
        assert state(NEXT_END + SECOND, checks_pass=False) == "closing"

    def test_closed_when_the_next_period_has_ended_and_checks_pass(self):
        assert state(NEXT_END + SECOND, checks_pass=True) == "closed"

    def test_closed_stays_closed(self):
        # Frozen: failing checks, or a calendar that moved, do not reopen it.
        assert state(NEXT_END + SECOND, prior="closed", checks_pass=False) == "closed"
        assert state(START - SECOND, prior="closed") == "closed"

    def test_open_and_closing_are_not_sticky(self):
        assert state(END + SECOND, prior="open") == "closing"
        assert state(NEXT_END + SECOND, prior="closing", checks_pass=True) == "closed"

    def test_playoff_period_has_no_state(self):
        for now in (START - SECOND, START, END + SECOND, NEXT_END + SECOND):
            assert state(now, is_playoff=True, checks_pass=True) is None

    def test_last_period_never_closes_here(self):
        assert state(NEXT_END + SECOND, checks_pass=True, next_end_at=None) == "closing"


def info(n_periods=4, first_playoff=4, season_year=2026, first=None):
    """Weekly periods from 2026-09-10 00:15 UTC; the last one is a playoff."""
    first = ts("2026-09-10 00:15") if first is None else first
    week = pd.Timedelta(weeks=1)
    return {
        "seasonYear": season_year,
        "playoffs": {"lastRegularSeasonPeriod": first_playoff - 1,
                     "firstPlayoffPeriod": first_playoff},
        "scoringPeriods": [
            {"number": n,
             "startDate": (first + (n - 1) * week).isoformat(),
             "endDate": (first + n * week - SECOND).isoformat()}
            for n in range(1, n_periods + 1)],
    }


IN_PERIOD_3 = ts("2026-09-26 12:00")
AFTER_PERIOD_3 = ts("2026-10-02 12:00")


class TestParseScoringPeriods:
    def states(self, df):
        return {p: s if isinstance(s, str) else None
                for p, s in zip(df["period"], df["update_set_state"])}

    def test_no_period_closes_without_passing_checks(self):
        df = lg.parse_scoring_periods(info(), AFTER_PERIOD_3)
        assert self.states(df) == {1: "closing", 2: "closing", 3: "closing", 4: None}
        assert df["closed_at"].isna().all()

    def test_a_period_closes_when_its_checks_pass(self):
        df = lg.parse_scoring_periods(info(), IN_PERIOD_3, checks_passed={1, 2})
        # Period 2's follower (period 3) is still in play, so only 1 closes.
        assert self.states(df) == {1: "closed", 2: "closing", 3: "open", 4: None}
        assert df.set_index("period").loc[1, "closed_at"] == IN_PERIOD_3

    def test_a_closed_period_keeps_its_state_and_stamp(self):
        closed = lg.parse_scoring_periods(info(), IN_PERIOD_3, checks_passed={1})
        again = lg.parse_scoring_periods(info(), AFTER_PERIOD_3, prior=closed)
        row = again.set_index("period").loc[1]
        assert (row["update_set_state"], row["closed_at"]) == ("closed", IN_PERIOD_3)
        assert self.states(again)[2] == "closing"      # not carried: it was never closed

    def test_another_seasons_rows_are_not_read(self):
        closed = lg.parse_scoring_periods(info(), IN_PERIOD_3, checks_passed={1})
        closed["season_id"] = "2025-2026"
        again = lg.parse_scoring_periods(info(), AFTER_PERIOD_3, prior=closed)
        assert self.states(again)[1] == "closing"

    def test_rerun_at_the_same_instant_is_identical(self):
        first = lg.parse_scoring_periods(info(), IN_PERIOD_3)
        again = lg.parse_scoring_periods(info(), IN_PERIOD_3, prior=first)
        pd.testing.assert_frame_equal(first, again)

    def test_season_id_from_the_season_year(self):
        df = lg.parse_scoring_periods(info(season_year="2027"), IN_PERIOD_3)
        assert set(df["season_id"]) == {"2027-2028"}

    def test_periods_out_of_order_are_sorted(self):
        raw = info()
        raw["scoringPeriods"].reverse()
        assert list(lg.parse_scoring_periods(raw, IN_PERIOD_3)["period"]) == [1, 2, 3, 4]

    def test_a_missing_period_raises(self):
        raw = info()
        del raw["scoringPeriods"][1]
        with pytest.raises(ValueError, match="not numbered"):
            lg.parse_scoring_periods(raw, IN_PERIOD_3)

    def test_overlapping_periods_raise(self):
        raw = info()
        raw["scoringPeriods"][1]["startDate"] = raw["scoringPeriods"][0]["startDate"]
        with pytest.raises(ValueError, match="starts before"):
            lg.parse_scoring_periods(raw, IN_PERIOD_3)

    def test_a_period_that_ends_before_it_starts_raises(self):
        raw = info()
        p = raw["scoringPeriods"][0]
        p["startDate"], p["endDate"] = p["endDate"], p["startDate"]
        with pytest.raises(ValueError, match="does not start before"):
            lg.parse_scoring_periods(raw, IN_PERIOD_3)

    def test_playoff_keys_must_agree(self):
        raw = info()
        del raw["playoffs"]["firstPlayoffPeriod"]
        with pytest.raises(ValueError, match="firstPlayoffPeriod"):
            lg.parse_scoring_periods(raw, IN_PERIOD_3)
        raw = info()
        raw["playoffs"]["lastRegularSeasonPeriod"] = 1
        with pytest.raises(ValueError, match="lastRegularSeasonPeriod"):
            lg.parse_scoring_periods(raw, IN_PERIOD_3)


class TestClosing:
    """How 04p closes a period (#118): the calendar says which periods are
    due, the Close checks say which of those may close."""

    def states(self, df):
        return {p: s if isinstance(s, str) else None
                for p, s in zip(df["period"], df["update_set_state"])}

    def close(self, tables, now=AFTER_PERIOD_3, prior=None):
        checked = lg.close_checks("2026-2027", lg.periods_due(info(), now, prior),
                                  tables.__getitem__)
        passed = {n for n, errs in checked.items() if not errs}
        return checked, lg.parse_scoring_periods(info(), now, prior, checks_passed=passed)

    def test_the_closed_state_is_one_word_in_both_modules(self):
        assert lg.ec.CLOSED == lg.CLOSED

    def test_due_once_the_following_period_has_ended(self):
        assert lg.periods_due(info(), IN_PERIOD_3) == [1]
        # Period 3's follower is the playoff period 4, still in play.
        assert lg.periods_due(info(), AFTER_PERIOD_3) == [1, 2]

    def test_a_closed_period_is_not_due_again(self):
        closed = lg.parse_scoring_periods(info(), IN_PERIOD_3, checks_passed={1})
        assert lg.periods_due(info(), AFTER_PERIOD_3, prior=closed) == [2]

    def test_nothing_is_due_before_a_period_has_a_finished_follower(self):
        assert lg.periods_due(info(), ts("2026-09-12 12:00")) == []

    def test_periods_that_pass_close(self):
        checked, df = self.close(closeable(periods=(1, 2, 3)))
        assert checked == {1: [], 2: []}
        assert self.states(df) == {1: "closed", 2: "closed", 3: "closing", 4: None}
        assert (df.set_index("period").loc[[1, 2], "closed_at"] == AFTER_PERIOD_3).all()

    def test_one_edited_score_keeps_its_period_closing(self):
        tables = closeable(periods=(1, 2, 3))
        m = tables["fact_matchup"]
        m.loc[(m["period"] == 2) & (m["team_key"] == "T00"), "fpts_for"] += 0.5
        checked, df = self.close(tables)
        assert checked[1] == [] and checked[2] != []
        assert self.states(df) == {1: "closed", 2: "closing", 3: "closing", 4: None}
        assert pd.isna(df.set_index("period").loc[2, "closed_at"])

    def test_a_period_that_never_loaded_stays_closing(self):
        checked, df = self.close(closeable(periods=(1,)))
        assert checked[2] != []
        assert self.states(df)[2] == "closing"

    def test_a_table_that_cannot_be_read_stays_closing(self):
        def load(name):
            raise FileNotFoundError(f"{name}.parquet")
        assert lg.close_checks("2026-2027", [1], load) == {
            1: ["check raised: FileNotFoundError: dim_fantasy_teams.parquet"]}

    def test_a_failed_read_is_worded_as_describe_read_error_words_it(self):
        failure = RuntimeError("could not reach db.example.invalid as role etl_writer")

        def load(name):
            raise failure
        assert lg.close_checks("2026-2027", [1, 2], load) == {
            n: [f"check raised: {ec.describe_read_error(failure)}"] for n in (1, 2)}

    def test_a_driver_error_is_worded_without_its_message(self):
        psycopg = pytest.importorskip("psycopg")
        failure = psycopg.errors.UndefinedTable("relation secret-cell-91827 does not exist")

        def load(name):
            raise failure
        got = lg.close_checks("2026-2027", [1], load)
        assert got == {1: [f"check raised: {ec.describe_read_error(failure)}"]}
        assert "secret-cell-91827" not in got[1][0] and "UndefinedTable" in got[1][0]


FIRST_2027 = ts("2027-09-09 00:15")
IN_PERIOD_3_2027 = ts("2027-09-25 12:00")
AFTER_PERIOD_3_2027 = ts("2027-10-01 12:00")


def info_2027():
    return info(season_year=2027, first=FIRST_2027)


class TestSecondSeason:
    """A reply of seasonYear 2027 while the table holds 2026-27's periods
    (#558): the new season's parse reads and writes only its own rows."""

    def prior_2026(self):
        return lg.parse_scoring_periods(info(), AFTER_PERIOD_3, checks_passed={1, 2})

    def test_the_new_seasons_periods_are_written_and_the_old_rows_are_untouched(self):
        prior = self.prior_2026()
        before = prior.copy()
        assert (prior["update_set_state"].iloc[:2] == "closed").all()
        df = lg.parse_scoring_periods(info_2027(), IN_PERIOD_3_2027, prior=prior)
        assert set(df["season_id"]) == {"2027-2028"}
        assert list(df["period"]) == [1, 2, 3, 4]
        assert {p: s if isinstance(s, str) else None
                for p, s in zip(df["period"], df["update_set_state"])} == {
            1: "closing", 2: "closing", 3: "open", 4: None}
        assert df["closed_at"].isna().all()
        pd.testing.assert_frame_equal(prior, before)

    def test_no_closed_state_leaks_in_from_the_old_season_at_any_instant(self):
        prior = self.prior_2026()
        df = lg.parse_scoring_periods(info_2027(), AFTER_PERIOD_3_2027, prior=prior)
        assert not df["update_set_state"].eq("closed").any()
        assert df["closed_at"].isna().all()

    def test_a_replace_partition_write_keeps_every_old_row(self, tmp_path, monkeypatch):
        import etl_helpers as etl
        monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
        prior = self.prior_2026()
        etl.write_table("dim_scoring_period", prior, mode="replace_partition",
                        keys=("season_id",))
        new = lg.parse_scoring_periods(info_2027(), IN_PERIOD_3_2027,
                                       prior=etl.read_table("dim_scoring_period"))
        etl.write_table("dim_scoring_period", new, mode="replace_partition",
                        keys=("season_id",))
        both = etl.read_table("dim_scoring_period")
        old = both[both["season_id"] == "2026-2027"].reset_index(drop=True)
        pd.testing.assert_frame_equal(old, prior.reset_index(drop=True))
        assert set(both[both["season_id"] == "2027-2028"]["period"]) == {1, 2, 3, 4}

    def test_a_rerun_of_the_new_season_carries_only_its_own_closed_periods(self):
        prior = self.prior_2026()
        first = lg.parse_scoring_periods(info_2027(), AFTER_PERIOD_3_2027,
                                         prior=prior, checks_passed={1})
        both = pd.concat([prior, first], ignore_index=True)
        again = lg.parse_scoring_periods(info_2027(), AFTER_PERIOD_3_2027, prior=both)
        by = again.set_index("period")
        assert by.loc[1, "update_set_state"] == "closed"
        assert by.loc[1, "closed_at"] == AFTER_PERIOD_3_2027
        assert by.loc[2, "update_set_state"] == "closing"      # closed last season, not this one

    def test_periods_due_look_only_at_the_replys_own_season(self):
        prior = self.prior_2026()
        both = pd.concat([prior, lg.parse_scoring_periods(
            info_2027(), AFTER_PERIOD_3_2027, checks_passed={1})], ignore_index=True)
        assert lg.periods_due(info_2027(), AFTER_PERIOD_3_2027, prior) == [1, 2]
        assert lg.periods_due(info_2027(), AFTER_PERIOD_3_2027, both) == [2]
        assert lg.periods_due(info_2027(), AFTER_PERIOD_3_2027) == [1, 2]

    def test_close_checks_look_only_at_the_replys_own_season(self):
        old, new = closeable(periods=(1, 2, 3)), closeable(periods=(1,), season_id="2027-2028")
        tables = {name: pd.concat([old[name], new[name]], ignore_index=True)
                  if name != "dim_fantasy_teams" else old[name] for name in old}
        checked = lg.close_checks("2027-2028", [1, 2], tables.__getitem__)
        assert checked[1] == []
        assert checked[2] != []            # 2026-27's period 2 does not stand in for it


class TestMainSecondSeason:
    """04p's main() on a 2027 reply with 2026-27's rows in the three tables it
    writes (#900): each write is keyed by season_id and leaves the old rows."""

    TABLES = ("dim_scoring_period", "dim_division", "dim_fantrax_scoring_rule")

    @pytest.fixture
    def world(self, monkeypatch, tmp_path):
        import etl_helpers as etl
        monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path / "data"))
        (tmp_path / "data").mkdir()
        raw = json.loads((Path(__file__).parent / "fixtures" / "fantrax" / "league_info.json")
                         .read_text(encoding="utf-8"))
        new = {**raw, "seasonYear": 2027}
        names = sorted({t["division"].strip() for t in raw["teamInfo"].values()})
        teams = pd.DataFrame({
            "fantrax_team_id": list(raw["teamInfo"]),
            "conference": [("A", "B")[names.index(t["division"].strip())]
                           for t in raw["teamInfo"].values()]})
        pd.DataFrame({"season_id": ["2026-2027", "2027-2028"]}).to_parquet(
            tmp_path / "data" / "dim_season.parquet", index=False)
        teams.to_parquet(tmp_path / "data" / "dim_fantasy_teams.parquet", index=False)
        positions = pd.DataFrame({"position_raw": list(lg.LEAGUE_POSITIONS),
                                  "side_of_ball": ["Offense"] * 4 + ["Defense"] * 3})
        positions.to_parquet(tmp_path / "data" / "dim_position.parquet", index=False)
        now = pd.Timestamp.now(tz="UTC")
        old = {
            "dim_scoring_period": lg.parse_scoring_periods(raw, now),
            "dim_division": lg.parse_divisions(raw, teams, "2026-2027").assign(
                division_name=lambda d: "Old " + d["division_name"]),
            "dim_fantrax_scoring_rule": lg.parse_scoring_rules(
                raw, "2026-2027", now, positions).assign(points=lambda d: d["points"] + 0.25),
        }
        for name, df in old.items():
            etl.write_table(name, df)
        monkeypatch.setattr(lg, "FX_CFG", SimpleNamespace(raw_dir=str(tmp_path / "raw"),
                                                          fantrax_league_id="L"))
        monkeypatch.setattr(lg, "fantrax_public_get", lambda *a, **k: new)
        return old

    @pytest.mark.parametrize("table", TABLES)
    def test_each_write_keeps_every_2026_27_row(self, world, table):
        import etl_helpers as etl
        assert lg.main() == 0
        both = etl.read_table(table)
        kept = both[both["season_id"] == "2026-2027"].reset_index(drop=True)
        pd.testing.assert_frame_equal(kept, world[table].reset_index(drop=True))
        assert (both["season_id"] == "2027-2028").any()

    def test_the_saved_reply_carries_the_instant_of_the_call_and_the_rest_as_served(self, world):
        before = pd.Timestamp.now(tz="UTC")
        assert lg.main() == 0
        after = pd.Timestamp.now(tz="UTC")
        saved = json.loads((Path(lg.FX_CFG.raw_dir) / lg.RAW_NAME).read_text(encoding="utf-8"))
        stamp = pd.Timestamp(saved.pop("captured_at"))
        assert stamp.tzinfo is not None and before <= stamp <= after
        assert saved["seasonYear"] == 2027 and "teamInfo" in saved and "scoringPeriods" in saved


TEAMS = pd.DataFrame({"fantrax_team_id": ["t1", "t2", "t3", "t4"],
                      "conference": ["A", "A", "B", "B"]})


def team_info(divisions):
    return {"teamInfo": {tid: {"id": tid, "division": d} for tid, d in divisions.items()}}


GOOD = {"t1": "Riddell ", "t2": "Riddell ", "t3": "Wilson", "t4": "Wilson"}


class TestParseDivisions:
    def test_one_row_per_conference(self):
        df = lg.parse_divisions(team_info(GOOD), TEAMS, "2026-2027")
        assert list(df.columns) == ["season_id", "conference", "division_name"]
        assert list(zip(df["conference"], df["division_name"])) == [("A", "Riddell"), ("B", "Wilson")]

    def test_team_info_as_a_list(self):
        raw = {"teamInfo": list(team_info(GOOD)["teamInfo"].values())}
        assert len(lg.parse_divisions(raw, TEAMS, "2026-2027")) == 2

    def test_division_across_two_conferences_raises(self):
        with pytest.raises(ValueError, match="not one-to-one"):
            lg.parse_divisions(team_info({**GOOD, "t3": "Riddell"}), TEAMS, "2026-2027")

    def test_two_divisions_in_one_conference_raise(self):
        with pytest.raises(ValueError, match="not one-to-one"):
            lg.parse_divisions(team_info({**GOOD, "t2": "Spalding"}), TEAMS, "2026-2027")

    def test_unknown_team_raises(self):
        with pytest.raises(ValueError, match="not in dim_fantasy_teams"):
            lg.parse_divisions(team_info({**GOOD, "t9": "Wilson"}), TEAMS, "2026-2027")

    def test_blank_division_raises(self):
        with pytest.raises(ValueError, match="has no division"):
            lg.parse_divisions(team_info({**GOOD, "t4": " "}), TEAMS, "2026-2027")

    def test_conference_with_no_team_raises(self):
        only_a = {k: v for k, v in GOOD.items() if k in ("t1", "t2")}
        with pytest.raises(ValueError, match="no teamInfo team"):
            lg.parse_divisions(team_info(only_a), TEAMS, "2026-2027")
