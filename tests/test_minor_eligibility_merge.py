"""The merged minors eligibility (#524, ADR-0019's amendment of 2026-12-23).

Fantrax's lists stand for the days they cover. After Fantrax's newest capture,
nflverse's count is the verdict, and a scorer nflverse cannot place keeps
Fantrax's last verdict. Made-up frames only; nothing reads data/.
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

import pandas as pd
import pytest

import etl_minor_eligibility as me

rt = importlib.import_module("02d_fact_roster_transactions")

YEAR = 2026
LAST = "2026-11-22"          # Fantrax's newest capture
WEEK_LATER, TWO_WEEKS = "2026-11-25", "2026-11-28"

CROSSWALK = pd.DataFrame({
    "scorer_id": ["s1", "s2", "s3", "s4", "s5", "s6"],
    "gsis_id": ["g1", "g2", "g3", None, "g5", "g6"]})


def fantrax(by_day, season=YEAR):
    return pd.DataFrame([{"season": season, "capture_date": day, "scorer_id": s}
                         for day, ids in by_day.items() for s in ids])


def nflverse(by_day, season=YEAR):
    """by_day: {capture_date: [(gsis_id, career_games), ...]}."""
    return pd.DataFrame([{"gsis_id": g, "season": season, "week": "01", "capture_date": day,
                          "career_games": n, "eligible": n <= 20}
                         for day, rows in by_day.items() for g, n in rows])


def day(text):
    return pd.Timestamp(text)


FANTRAX = fantrax({"2026-11-12": ["s1", "s2", "s3", "s4", "s5"],
                   LAST: ["s1", "s2", "s3", "s4", "s5"]})


class TestDaysFantraxCovers:
    def test_with_no_nflverse_the_result_is_fantrax_s_lists_alone(self):
        got = me.merge(FANTRAX, None, CROSSWALK)
        assert got.captures == me.fantrax_captures(FANTRAX)
        assert got.fantrax_through == day(LAST) and not got.nflverse_past

    @pytest.mark.parametrize("capture", ["2026-11-01", "2026-11-12", LAST])
    def test_an_nflverse_capture_on_or_before_fantrax_s_newest_day_adds_nothing(self, capture):
        got = me.merge(FANTRAX, nflverse({capture: [("g1", 30), ("g2", 30)]}), CROSSWALK)
        assert got.captures == me.fantrax_captures(FANTRAX)
        assert not got.from_nflverse

    def test_the_old_entries_are_the_same_with_nflverse_after_them(self):
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 5)]}), CROSSWALK)
        assert got.captures[:2] == me.fantrax_captures(FANTRAX)

    def test_the_season_filter_keeps_one_season_of_each(self):
        old = fantrax({"2025-11-20": ["s9"]}, season=2025)
        got = me.merge(pd.concat([old, FANTRAX]), nflverse({WEEK_LATER: [("g1", 5)]}, season=2025),
                       CROSSWALK, season=YEAR)
        assert [d for d, _ in got.captures] == [day("2026-11-12"), day(LAST)]


class TestDaysAfter:
    def merged(self, rows, **kw):
        return me.merge(FANTRAX, nflverse({WEEK_LATER: rows}), CROSSWALK, **kw)

    def test_one_entry_per_nflverse_day_after_fantrax_s_newest(self):
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 5)], TWO_WEEKS: [("g1", 6)]}), CROSSWALK)
        assert [d for d, _ in got.captures[2:]] == [day(WEEK_LATER), day(TWO_WEEKS)]
        assert got.from_nflverse and got.newest_day == day(TWO_WEEKS)

    def test_nflverse_s_count_is_the_verdict_through_20_games(self):
        got = self.merged([("g1", 20), ("g2", 21), ("g3", 5)])
        assert {"s1", "s3"} <= got.newest_ids and "s2" not in got.newest_ids

    def test_a_scorer_nflverse_counts_past_20_is_named_when_fantrax_still_held_it(self):
        got = self.merged([("g1", 20), ("g2", 21), ("g3", 40)])
        assert got.nflverse_past == frozenset({"s2", "s3"})

    def test_a_scorer_with_no_gsis_id_keeps_fantrax_s_last_verdict(self):
        got = self.merged([("g1", 5)])
        assert "s4" in got.newest_ids

    def test_a_gsis_id_outside_the_pool_keeps_fantrax_s_last_verdict(self):
        got = self.merged([("g1", 5)])
        assert "s5" in got.newest_ids and "s5" not in got.nflverse_past

    def test_a_scorer_off_fantrax_s_last_list_and_unplaceable_stays_off(self):
        got = self.merged([("g1", 5)])
        assert "s6" not in got.newest_ids

    def test_a_scorer_off_fantrax_s_list_that_nflverse_counts_eligible_is_in(self):
        got = self.merged([("g6", 3)])
        assert "s6" in got.newest_ids

    def test_only_the_newest_nflverse_day_names_who_is_past(self):
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g2", 20)], TWO_WEEKS: [("g2", 21)]}), CROSSWALK)
        assert "s2" in got.captures[2][1] and "s2" not in got.captures[3][1]
        assert "s2" in got.nflverse_past

    def test_an_old_gsis_id_in_the_crosswalk_follows_the_link(self):
        links = pd.DataFrame({"old_gsis_id": ["g1"], "new_gsis_id": ["g9"]})
        got = self.merged([("g9", 5), ("g2", 5)], links=links)
        assert "s1" in got.newest_ids and "s1" not in got.nflverse_past

    def test_an_old_gsis_id_in_the_nflverse_capture_follows_the_link(self):
        links = pd.DataFrame({"old_gsis_id": ["g1"], "new_gsis_id": ["g9"]})
        crosswalk = CROSSWALK.assign(gsis_id=["g9", "g2", "g3", None, "g5", "g6"])
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 30), ("g2", 5)]}), crosswalk, links=links)
        assert "s1" not in got.newest_ids and "s1" in got.nflverse_past

    def test_an_old_gsis_id_on_both_sides_still_meets(self):
        links = pd.DataFrame({"old_gsis_id": ["g1"], "new_gsis_id": ["g9"]})
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 30), ("g2", 5)]}), CROSSWALK, links=links)
        assert "s1" not in got.newest_ids and "s1" in got.nflverse_past

    def test_an_old_gsis_id_in_the_nflverse_capture_names_an_eligible_scorer(self):
        links = pd.DataFrame({"old_gsis_id": ["g6"], "new_gsis_id": ["g9"]})
        crosswalk = CROSSWALK.assign(gsis_id=["g1", "g2", "g3", None, "g5", "g9"])
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g6", 3)]}), crosswalk, links=links)
        assert "s6" in got.newest_ids

    @pytest.mark.parametrize("old_first", [True, False])
    def test_an_old_and_a_new_id_in_one_capture_keep_the_larger_count(self, old_first):
        links = pd.DataFrame({"old_gsis_id": ["g1"], "new_gsis_id": ["g9"]})
        crosswalk = CROSSWALK.assign(gsis_id=["g9", "g2", "g3", None, "g5", "g6"])
        rows = [("g1", 30), ("g9", 0)]
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: rows if old_first else rows[::-1]}),
                       crosswalk, links=links)
        assert "s1" not in got.newest_ids and "s1" in got.nflverse_past

    def test_a_gsis_id_two_scorers_share_gives_both_the_verdict(self):
        crosswalk = pd.concat([CROSSWALK, pd.DataFrame({"scorer_id": ["s7"], "gsis_id": ["g1"]})])
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 5)]}), crosswalk)
        assert {"s1", "s7"} <= got.newest_ids

    def test_no_crosswalk_leaves_fantrax_s_lists_alone(self):
        got = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 30)]}), None)
        assert got.captures == me.fantrax_captures(FANTRAX)

    def test_no_fantrax_capture_leaves_nflverse_s_entries_alone(self):
        got = me.merge(None, nflverse({WEEK_LATER: [("g1", 5), ("g2", 30)]}), CROSSWALK)
        assert got.captures == [(day(WEEK_LATER), {"s1"})] and got.fantrax_through is None

    def test_an_empty_nflverse_table_changes_nothing(self):
        empty = pd.DataFrame(columns=["gsis_id", "capture_date", "career_games", "eligible"])
        assert me.merge(FANTRAX, empty, CROSSWALK).captures == me.fantrax_captures(FANTRAX)


class TestTheFirstListOfANewSeason:
    """A season with no Fantrax capture of its own starts from the last entry of
    the season before, as merge() gives it (rule 3, ADR-0019 amendment of
    2026-12-23): a player nflverse cannot place there keeps his last verdict."""
    NEW_DAY = "2027-04-05"

    def new_list(self, rows):
        return pd.concat([nflverse({WEEK_LATER: [("g1", 5), ("g2", 25)]}),
                          nflverse({self.NEW_DAY: rows}, season=2027)])

    def merged(self, rows, **kw):
        return me.merge(FANTRAX, self.new_list(rows), CROSSWALK, season=2027, **kw)

    def test_the_old_season_s_last_entry_is_what_a_player_nflverse_cannot_place_keeps(self):
        old = me.merge(FANTRAX, self.new_list([("g1", 5)]), CROSSWALK, season=YEAR)
        assert "s2" not in old.newest_ids
        got = self.merged([("g1", 5)])
        # s2 left the 2026 list by nflverse's count; s3 has no row in the 2027
        # capture, s4 has no gsis_id, s5 is outside its pool: all keep 2026's verdict.
        assert [d for d, _ in got.captures] == [day(self.NEW_DAY)]
        assert got.newest_ids == {"s1", "s3", "s4", "s5"} == old.newest_ids
        assert got.fantrax_through is None

    def test_a_player_the_new_list_places_is_decided_by_it_alone(self):
        got = self.merged([("g1", 25), ("g3", 5), ("g6", 3)])
        assert "s1" not in got.newest_ids and "s1" in got.nflverse_past
        assert "s3" in got.newest_ids
        assert "s6" in got.newest_ids        # off the 2026 list, counted eligible
        assert {"s4", "s5"} <= got.newest_ids

    def test_a_player_off_the_old_list_nflverse_cannot_place_stays_off(self):
        assert "s6" not in self.merged([("g1", 5)]).newest_ids

    def test_a_season_with_a_fantrax_capture_of_its_own_carries_nothing(self):
        own = fantrax({"2027-03-20": ["s6"]}, season=2027)
        got = me.merge(pd.concat([FANTRAX, own]), self.new_list([("g1", 5)]), CROSSWALK, season=2027)
        assert got.captures[0] == (day("2027-03-20"), {"s6"})
        # Its own list is what nflverse's entry starts from; the 2026 list is not read.
        assert got.newest_ids == {"s1", "s6"} and got.fantrax_through == day("2027-03-20")

    def test_with_no_nflverse_or_crosswalk_a_new_season_is_empty(self):
        assert me.merge(FANTRAX, None, CROSSWALK, season=2027).captures == []
        assert me.merge(FANTRAX, self.new_list([("g1", 5)]), None, season=2027).captures == []

    def test_the_first_season_there_is_has_nothing_to_carry(self):
        got = me.merge(None, nflverse({WEEK_LATER: [("g1", 5)]}), CROSSWALK, season=YEAR)
        assert got.captures == [(day(WEEK_LATER), {"s1"})]

    def test_a_call_with_no_season_reads_the_same_days_as_before(self):
        got = me.merge(FANTRAX, self.new_list([("g1", 5)]), CROSSWALK)
        assert [d for d, _ in got.captures] == [day("2026-11-12"), day(LAST), day(WEEK_LATER),
                                                day(self.NEW_DAY)]
        assert got.fantrax_through == day(LAST) and got.from_nflverse

    def test_a_call_with_no_season_gives_each_season_its_own_entries(self):
        nv = pd.concat([nflverse({WEEK_LATER: [("g1", 5), ("g3", 25), ("g6", 3)]}),
                        nflverse({self.NEW_DAY: [("g1", 5)]}, season=2027)])
        whole = me.merge(FANTRAX, nv, CROSSWALK)
        by_season = [me.merge(FANTRAX, nv, CROSSWALK, season=y) for y in (YEAR, 2027)]
        assert whole.captures == by_season[0].captures + by_season[1].captures
        assert whole.fantrax_through == day(LAST)
        # Measured against Fantrax's newest list: s3 is on it and the newest entry
        # leaves him out. The 2027 call alone measures against 2026's last entry.
        assert whole.nflverse_past == frozenset({"s3"}) and not by_season[1].nflverse_past
        # s3 was counted past game 20 in 2026 and has no row in the first 2027
        # capture: off, as in the season's own call. s6 was counted eligible in
        # 2026 and is off Fantrax's list: on, the reverse case.
        assert "s3" not in whole.newest_ids and "s6" in whole.newest_ids
        assert whole.newest_ids == by_season[1].newest_ids

    def test_a_player_off_fantrax_s_list_is_never_named_past_by_it(self):
        nv = pd.concat([nflverse({WEEK_LATER: [("g1", 5), ("g6", 3)]}),
                        nflverse({self.NEW_DAY: [("g1", 5), ("g6", 25)]}, season=2027)])
        whole = me.merge(FANTRAX, nv, CROSSWALK)
        assert "s6" not in whole.newest_ids and "s6" not in whole.nflverse_past

    def test_with_one_season_on_file_a_call_with_no_season_changes_nothing(self):
        one = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 5), ("g2", 25)]}), CROSSWALK)
        same = me.merge(FANTRAX, nflverse({WEEK_LATER: [("g1", 5), ("g2", 25)]}), CROSSWALK,
                        season=YEAR)
        assert one == same

    def test_tables_with_no_season_column_read_as_before(self):
        plain = nflverse({WEEK_LATER: [("g1", 5)]}).drop(columns="season")
        got = me.merge(FANTRAX, plain, CROSSWALK)
        assert [d for d, _ in got.captures][-1] == day(WEEK_LATER) and len(got.captures) == 3


CONTRACTS = pd.DataFrame({"contract_id": ["Minor", "1st", "FA"],
                          "contract_year": pd.array([pd.NA, 1, 1], dtype="Int64")})


def source(nv=None, crosswalk=CROSSWALK, links=None):
    return rt.contract_source(None, None, FANTRAX, CONTRACTS, season_id="2026-2027", season=YEAR,
                              nflverse=nv, crosswalk=crosswalk, links=links)


class TestInTheLedger:
    NV = nflverse({WEEK_LATER: [("g1", 5), ("g2", 25)]})

    @pytest.mark.parametrize("move_day", ["2026-11-01", "2026-11-12", "2026-11-18", LAST])
    @pytest.mark.parametrize("scorer", ["s1", "s2", "s4", "s6"])
    def test_a_move_on_or_before_fantrax_s_newest_capture_reads_what_it_read_before(self, move_day, scorer):
        for kind in (rt.EVENT_TYPE, rt.CLAIM_EVENT, rt.DROP_EVENT):
            for inherited in (None, "Minor", "1st"):
                assert (rt.resolve_contract(source(self.NV), kind, scorer, day(move_day), inherited)
                        == rt.resolve_contract(source(), kind, scorer, day(move_day), inherited))

    def test_a_move_after_fantrax_s_newest_capture_reads_nflverse_s_count(self):
        src = source(self.NV)
        past = rt.resolve_contract(src, rt.EVENT_TYPE, "s2", day("2026-11-24"), None)
        eligible = rt.resolve_contract(src, rt.EVENT_TYPE, "s1", day("2026-11-24"), None)
        assert (past.contract_id, eligible.contract_id) == ("Minor", "Minor")
        later = rt.resolve_contract(src, rt.EVENT_TYPE, "s2", day("2026-11-26"), None)
        assert later.contract_id == "1st" and not later.left_list

    def test_a_scorer_nflverse_cannot_place_stays_eligible_after_the_last_list(self):
        got = rt.resolve_contract(source(self.NV), rt.EVENT_TYPE, "s4", day("2026-11-26"), None)
        assert got.contract_id == "Minor"

    def test_the_staleness_clock_runs_from_the_newest_capture_of_the_merged_list(self):
        move = day("2026-12-01")
        assert rt.resolve_contract(source(), rt.EVENT_TYPE, "s1", move, None).stale_capture
        assert not rt.resolve_contract(source(self.NV), rt.EVENT_TYPE, "s1", move, None).stale_capture

    def test_the_source_carries_fantrax_s_newest_day(self):
        assert source(self.NV).fantrax_through == day(LAST)

    def test_index_eligibility_is_fantrax_s_captures_alone(self):
        assert rt.index_eligibility(FANTRAX, YEAR) == me.fantrax_captures(FANTRAX, YEAR)


class TestTheReport:
    def test_a_newest_capture_after_fantrax_s_names_nflverse_and_the_clock_s_step(self):
        elig = [(day(LAST), {"s1"}), (day(WEEK_LATER), {"s1"})]
        flags = {"observed": 0, "preseason": 0, "after_newest": 2, "left_list": 0, "stale_capture": 4}
        lines = rt.sourcing_report(elig, [flags], day(LAST))
        assert "(2026-11-25, nflverse's, after Fantrax's last list of 2026-11-22)" in lines[0]
        assert lines[1].endswith("(run 02j)")

    def test_a_fantrax_newest_capture_keeps_its_text(self):
        elig = [(day(LAST), {"s1"})]
        flags = {"observed": 0, "preseason": 0, "after_newest": 1, "left_list": 0, "stale_capture": 1}
        lines = rt.sourcing_report(elig, [flags], day(LAST))
        assert "(2026-11-22);" in lines[0] and lines[1].endswith("(run 04v)")
