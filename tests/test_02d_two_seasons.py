"""02d reads each leg's own season (#558, brief 2; ADR-0024).

A transaction leg reads the Roster State, the preseason capture and the
eligibility lists of the season dim_season gives its date (the fantasy year
turns on Mar 1), not those of the startup season. These tests build the
sources by hand; only TestPublishedTables reads data/.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import pytest

from test_02d_contract_sourcing import (
    CONTRACTS, MINIMUM, NEXT_SEASON, SALARY, SEASON, SPANS, YEAR, base, eligibility, leg,
    preseason, resolve_all, rt, state)

ROOT = Path(__file__).resolve().parent.parent
FEB_28, MAR_1 = pd.Timestamp("2027-02-28 12:00"), pd.Timestamp("2027-03-01 09:00")


def sources(rosters=None, pre=None, elig=None):
    return rt.contract_sources(rosters, pre, elig, CONTRACTS)


def rows_of(legs, src, startup=None):
    return pd.DataFrame(resolve_all(legs, src, startup)[0])


class TestContractSources:
    def test_one_source_per_season_with_rows_and_the_startup_season(self):
        rosters = pd.concat([state(("A01", "p1", 1, "1st")),
                             state(("A01", "p1", 1, "2nd"), season=NEXT_SEASON)])
        got = sources(rosters)
        assert got.held == [SEASON, NEXT_SEASON]
        assert [s.contract_id for s in got.of(NEXT_SEASON).snaps[("A01", "p1")]] == ["2nd"]
        assert [s.contract_id for s in got.of(SEASON).snaps[("A01", "p1")]] == ["1st"]

    def test_the_startup_season_is_held_when_no_table_has_a_row(self):
        assert sources().held == [SEASON]

    def test_a_season_with_no_rows_reads_nothing(self):
        got = sources(state(("A01", "p1", 1, "1st")))
        assert not got.holds(NEXT_SEASON)
        empty = got.of(NEXT_SEASON)
        assert (empty.snaps, empty.preseason, empty.elig) == ({}, {}, [])
        assert got.of(pd.NA).snaps == {}

    def test_a_season_held_by_the_preseason_capture_alone(self):
        got = sources(pre=preseason(("A01", "p1", 5_000_000), season=NEXT_SEASON))
        assert got.held == [SEASON, NEXT_SEASON]
        assert set(got.of(NEXT_SEASON).preseason) == {("A01", "p1")}

    def test_eligibility_is_read_by_the_seasons_own_year(self):
        elig = pd.concat([eligibility({"2026-09-17": ["p1"]}, season=2026),
                          eligibility({"2027-09-17": ["p2"]}, season=2027)])
        got = sources(state(("A01", "p1", 1, "1st"), ("A01", "p2", 1, "1st")), elig=elig)
        assert got.of(SEASON).elig == [(pd.Timestamp("2026-09-17"), {"p1"})]
        both = sources(pd.concat([state(("A01", "p1", 1, "1st")),
                                  state(("A01", "p2", 1, "1st"), season=NEXT_SEASON)]),
                       elig=elig)
        assert both.of(NEXT_SEASON).elig == [(pd.Timestamp("2027-09-17"), {"p2"})]

    def test_a_season_with_no_list_reads_the_last_list_of_the_season_before(self):
        elig = eligibility({"2026-09-17": ["p1"], "2026-12-20": ["p2"]}, season=2026)
        got = sources(state(("A01", "p1", 1, "1st")), elig=elig)
        assert got.exact(NEXT_SEASON).elig == []
        assert got.of(NEXT_SEASON).elig == [(pd.Timestamp("2026-12-20"), {"p2"})]
        assert got.exact(NEXT_SEASON).fantrax_through is None
        assert got.of(pd.NA).elig == [] and got.of("2029-2030").elig == []
        assert got.of(SEASON).elig == [(pd.Timestamp("2026-09-17"), {"p1"}),
                                       (pd.Timestamp("2026-12-20"), {"p2"})]

    def test_a_season_with_lists_and_no_rows_reads_them_and_is_not_held(self):
        elig = pd.concat([eligibility({"2026-12-20": ["p1"]}, season=2026),
                          eligibility({"2027-09-17": ["p2"]}, season=2027)])
        got = sources(state(("A01", "p1", 1, "1st")), elig=elig)
        assert got.held == [SEASON]
        assert not got.holds(NEXT_SEASON) and got.listed_only == {NEXT_SEASON}
        assert got.of(NEXT_SEASON).elig == [(pd.Timestamp("2027-09-17"), {"p2"})]
        assert got.of(NEXT_SEASON).snaps == {} and got.of(NEXT_SEASON).preseason == {}
        assert got.newest_list is got.by_season[NEXT_SEASON]

    def test_the_season_year_is_the_first_year_of_the_season_id(self):
        assert rt.season_year(SEASON) == YEAR and rt.season_year(NEXT_SEASON) == YEAR + 1

    def test_a_bare_contract_source_counts_as_one_held_season(self):
        one = rt.contract_source(state(("A01", "p1", 1, "1st")), None, None, CONTRACTS,
                                 season_id=SEASON, season=YEAR)
        wrapped = rt.as_sources(one)
        assert wrapped.held == [SEASON] and wrapped.of(SEASON) is one
        assert rt.as_sources(wrapped) is wrapped


class TestEachLegReadsItsOwnSeason:
    STARTUP = base(("A01", 1, "1st", 9_000_000))        # p1 drafted by A01

    def src(self):
        return sources(pd.concat([
            state(("A01", "p1", 20, "2nd", SALARY, "2027-02-27")),
            state(("A01", "p1", 1, "FA", SALARY, "2027-03-08"), season=NEXT_SEASON)]))

    def test_a_leg_on_feb_28_is_a_2026_27_move_and_reads_its_roster(self):
        got = rows_of([leg(rt.DROP_EVENT, "p1", "A01", when=FEB_28, period=21)],
                      self.src(), self.STARTUP).iloc[0]
        assert (got["season_id"], got["period"]) == (SEASON, 21)
        assert (got["contract_id"], got["contract_source"]) == ("2nd", rt.FROM_STATE)

    def test_a_leg_on_mar_1_is_a_2027_28_move_and_reads_that_roster(self):
        got = rows_of([leg(rt.DROP_EVENT, "p1", "A01", when=MAR_1, period=2)],
                      self.src(), self.STARTUP).iloc[0]
        assert (got["season_id"], got["period"]) == (NEXT_SEASON, 2)
        assert (got["contract_id"], got["contract_source"]) == ("FA", rt.FROM_STATE)

    def test_a_claim_on_mar_1_with_only_2026_27_rosters_takes_its_default(self):
        src = sources(state(("A02", "p1", 20, "2nd", 8_200_000, "2027-02-27")))
        startup = base(("A01", 1, "1st", 9_000_000))
        # The same claim, a week before the season turns, reads the row.
        early = rows_of([leg(rt.CLAIM_EVENT, "p1", "A02", when=pd.Timestamp("2027-02-20 10:00"),
                             period=19)], src, startup).iloc[0]
        assert (early["season_id"], early["contract_id"], early["contract_value"]) == (
            SEASON, "2nd", 8_200_000)
        rows, _, fa_fallback, sourcing, priced = resolve_all(
            [leg(rt.CLAIM_EVENT, "p1", "A02", when=MAR_1, period=1)], src, startup)
        got = rows[0]
        assert got["season_id"] == NEXT_SEASON and pd.isna(got["period"])
        assert (got["contract_id"], got["contract_value"], got["contract_source"]) == (
            "FA", MINIMUM, rt.FROM_DEFAULT)
        assert sourcing["observed"] == 0 and priced == [] and fa_fallback == ["p1"]

    def test_a_claim_on_mar_1_reads_the_2027_28_preseason_capture_not_2026_27s(self):
        pre = pd.concat([preseason(("A02", "p1", 5_000_000, "2027-07-01"), contract="1st"),
                         preseason(("A02", "p1", 7_500_000, "2027-07-18"), season=NEXT_SEASON,
                                   contract="2nd")])
        # Both the 2026-27 row and capture are dated after the move: a leg that
        # read them would take "1st" and 5,000,000.
        src = sources(state(("A02", "p1", 1, "1st", SALARY, "2027-06-15")), pre)
        got = rows_of([leg(rt.CLAIM_EVENT, "p1", "A02", when=pd.Timestamp("2027-06-01 10:00"),
                           period=1)], src, base()).iloc[0]
        assert got["season_id"] == NEXT_SEASON
        assert (got["contract_id"], got["contract_value"], got["contract_source"]) == (
            "2nd", 7_500_000, rt.FROM_PRESEASON)

    def test_once_a_2027_list_exists_no_2026_list_is_read_for_a_2027_28_leg(self):
        rosters = pd.concat([state(("A02", "p1", 1, "1st")),
                             state(("A02", "p1", 1, "1st", SALARY, "2027-03-20"),
                                   season=NEXT_SEASON)])
        trade = [leg(rt.TRADE_IN, "p2", "B01", team_from="A01",
                     when=pd.Timestamp("2027-04-01 10:00"), period=2)]
        old_list = eligibility({"2026-09-17": ["p2"]}, season=2026)
        new_list = eligibility({"2027-04-15": ["p2"]}, season=2027)
        other_list = eligibility({"2027-04-15": ["p1"]}, season=2027)
        # No 2027 list yet: the last 2026 list, which names p2, stands in.
        got = rows_of(trade, sources(rosters, elig=old_list)).iloc[0]
        assert got["season_id"] == NEXT_SEASON and got["contract_id"] == rt.MINOR_CONTRACT_ID
        # A 2027 list that names p2 decides the same.
        got = rows_of(trade, sources(rosters, elig=pd.concat([old_list, new_list]))).iloc[0]
        assert got["contract_id"] == rt.MINOR_CONTRACT_ID
        # A 2027 list that does not name p2 decides, and the 2026 list is not read.
        got = rows_of(trade, sources(rosters, elig=pd.concat([old_list, other_list]))).iloc[0]
        assert pd.isna(got["contract_id"])
        # And a 2026 leg still reads the 2026 list.
        early = [leg(rt.TRADE_IN, "p2", "B01", team_from="A01",
                     when=pd.Timestamp("2026-09-10 10:00"), period=1)]
        got = rows_of(early, sources(rosters, elig=old_list)).iloc[0]
        assert got["season_id"] == SEASON and got["contract_id"] == rt.MINOR_CONTRACT_ID

    def test_a_drop_of_a_copy_that_joined_last_season_reads_this_seasons_periods(self):
        rosters = pd.concat([
            state(("A02", "p2", 8, "1st", SALARY, "2027-01-20")),
            state(("A02", "p2", 1, "FA", SALARY, "2027-03-08"),
                  ("A02", "p2", 2, "2nd", SALARY, "2027-03-15"), season=NEXT_SEASON)])
        legs = [leg(rt.CLAIM_EVENT, "p2", "A02", when=pd.Timestamp("2027-01-10 10:00"),
                    period=7, txn="claim"),
                leg(rt.DROP_EVENT, "p2", "A02", when=pd.Timestamp("2027-03-20 10:00"),
                    period=3, txn="drop")]
        rows = rows_of(legs, sources(rosters)).set_index("event_type")
        # The 2026-27 claim ignores a departure counted in 2027-28's periods.
        assert (rows.loc["claim", "season_id"], rows.loc["claim", "contract_id"]) == (SEASON, "1st")
        # Joined in period 7 of 2026-27: no stint on record in 2027-28.
        assert (rows.loc["drop", "season_id"], rows.loc["drop", "period"]) == (NEXT_SEASON, 3)
        assert (rows.loc["drop", "contract_id"], rows.loc["drop", "contract_source"]) == (
            "2nd", rt.FROM_STATE)


class TestAnInheritedMinorAfterMarchFirst:
    """ADR-0024 decision 6, note of 2026-12-24: a copy dropped after Mar 1, 2027
    keeps `Minor` while the last list of the season before names it (F2), and a
    list of its own season, rows or none, decides once it exists (F1)."""
    STARTUP = base(("A01", 1, rt.MINOR_CONTRACT_ID, 0.0))     # p1 drafted by A01 as a Minor
    APRIL_10 = pd.Timestamp("2027-04-10 10:00")
    LAST_2026_LIST = "2026-12-20"

    def drop(self, src, when=None):
        return rows_of([leg(rt.DROP_EVENT, "p1", "A01", when=when or self.APRIL_10, period=3)],
                       src, self.STARTUP).iloc[0]

    def lists(self, *, in_2026, in_2027=None):
        frames = [eligibility({"2026-09-17": ["p1"], self.LAST_2026_LIST: in_2026}, season=2026)]
        if in_2027 is not None:
            frames.append(eligibility({"2027-06-01": in_2027}, season=2027))
        return pd.concat(frames)

    def test_on_the_last_2026_list_the_minor_stays_minor_and_a_drop_is_free(self):
        got = self.drop(sources(elig=self.lists(in_2026=["p1"])))
        assert got["season_id"] == NEXT_SEASON and pd.isna(got["period"])
        assert got["contract_id"] == rt.MINOR_CONTRACT_ID
        assert got["contract_source"] == rt.FROM_DEFAULT

    def test_off_the_last_2026_list_the_player_has_graduated_and_a_drop_is_charged(self):
        # On the earlier list, off the last: the last one decides. He passed
        # game 20 in 2026-27, which was his year 1, so the 2027-28 leg is 2nd.
        got = self.drop(sources(elig=self.lists(in_2026=["p2"])))
        assert got["season_id"] == NEXT_SEASON
        assert got["contract_id"] == rt.SECOND_CONTRACT_ID == "2nd"
        assert got["contract_source"] == rt.FROM_DEFAULT

    def test_off_the_last_2026_list_a_2027_list_that_never_held_him_changes_nothing(self):
        got = self.drop(sources(elig=self.lists(in_2026=["p2"], in_2027=["p2"])),
                        when=pd.Timestamp("2027-07-01 10:00"))
        assert got["contract_id"] == rt.SECOND_CONTRACT_ID

    def test_a_trade_after_march_first_takes_the_same_label_as_a_drop(self):
        def traded(elig, when):
            rows = rows_of([leg(rt.TRADE_IN, "p1", "B01", team_from="A01", when=when, period=3)],
                           sources(elig=elig), self.STARTUP)
            return set(rows["contract_id"])
        assert traded(self.lists(in_2026=["p2"]), self.APRIL_10) == {"2nd"}
        assert traded(self.lists(in_2026=["p1"]), self.APRIL_10) == {"Minor"}
        assert traded(self.lists(in_2026=["p1"], in_2027=["p2"]),
                      pd.Timestamp("2027-07-01 10:00")) == {"1st"}

    def test_on_the_last_2026_list_and_off_a_2027_list_he_passed_it_in_2027_28(self):
        got = self.drop(sources(elig=self.lists(in_2026=["p1"], in_2027=["p2"])),
                        when=pd.Timestamp("2027-07-01 10:00"))
        assert got["contract_id"] == rt.DRAFT_CONTRACT_ID

    def test_on_a_2027_list_from_before_the_move_he_was_eligible_in_2027_28(self):
        # No 2026 list ever held him; a 2027 list did, and a later one does not.
        elig = pd.concat([eligibility({"2026-12-20": ["p2"]}, season=2026),
                          eligibility({"2027-05-01": ["p1"], "2027-06-01": ["p2"]}, season=2027)])
        got = self.drop(sources(elig=elig), when=pd.Timestamp("2027-07-01 10:00"))
        assert got["contract_id"] == rt.DRAFT_CONTRACT_ID

    def test_a_graduate_of_a_2026_27_leg_is_still_1st(self):
        got = self.drop(sources(elig=self.lists(in_2026=["p2"])),
                        when=pd.Timestamp("2027-01-10 10:00"))
        assert got["season_id"] == SEASON and got["contract_id"] == rt.DRAFT_CONTRACT_ID

    def test_a_2027_list_decides_with_no_2027_28_roster_state_or_preseason_row(self):
        rosters = state(("A01", "p1", 1, "1st"))
        src = sources(rosters, elig=self.lists(in_2026=["p1"], in_2027=["p2"]))
        assert not src.holds(NEXT_SEASON) and NEXT_SEASON not in src.held
        # The 2026 list names p1, the 2027 list does not: it has graduated.
        got = self.drop(src, when=pd.Timestamp("2027-07-01 10:00"))
        assert got["season_id"] == NEXT_SEASON and pd.isna(got["period"])
        assert got["contract_id"] == rt.DRAFT_CONTRACT_ID
        # And the other way round: off the 2026 list, on the 2027 one.
        src = sources(rosters, elig=self.lists(in_2026=["p2"], in_2027=["p1"]))
        got = self.drop(src, when=pd.Timestamp("2027-05-20 10:00"))
        assert got["contract_id"] == rt.MINOR_CONTRACT_ID

    def test_a_2026_27_drop_reads_its_own_list_whatever_2027_holds(self):
        src = sources(elig=self.lists(in_2026=["p2"], in_2027=["p1"]))
        got = self.drop(src, when=pd.Timestamp("2026-12-01 10:00"))
        assert got["season_id"] == SEASON and got["contract_id"] == rt.MINOR_CONTRACT_ID


class TestTheFirstListOf2027CannotPlaceAMinor:
    """N1: p1 is on the last 2026-27 list, and the first 2027 list (nflverse's
    alone, since 04v is retired) cannot place him: no row for his gsis_id. He
    keeps his last verdict, whoever reads it."""
    CROSSWALK = pd.DataFrame({"scorer_id": ["p1", "p2"], "gsis_id": ["g1", "g2"]})
    FANTRAX = eligibility({"2026-09-17": ["p1"], "2026-11-22": ["p1"]}, season=2026)
    NFLVERSE = pd.DataFrame([{"gsis_id": "g2", "season": 2027, "week": "PRE",
                              "capture_date": "2027-04-05", "career_games": 3, "eligible": True}])
    STARTUP = base(("A01", 1, rt.MINOR_CONTRACT_ID, 0.0))
    APRIL_10 = pd.Timestamp("2027-04-10 10:00")

    def src(self):
        return rt.contract_sources(None, None, self.FANTRAX, CONTRACTS,
                                   nflverse=self.NFLVERSE, crosswalk=self.CROSSWALK)

    def test_he_is_dropped_on_april_10_as_a_minor_and_the_drop_is_free(self):
        got = rows_of([leg(rt.DROP_EVENT, "p1", "A01", when=self.APRIL_10, period=3)],
                      self.src(), self.STARTUP).iloc[0]
        assert got["season_id"] == NEXT_SEASON
        assert got["contract_id"] == rt.MINOR_CONTRACT_ID
        assert got["contract_source"] == rt.FROM_DEFAULT

    def test_02d_and_the_contract_lists_give_him_one_verdict(self):
        import etl_contract_moves as cm
        lists = cm.eligibility(self.FANTRAX, self.NFLVERSE, self.CROSSWALK)
        own = self.src().of(NEXT_SEASON).elig
        assert [d for d, _ in own] == [pd.Timestamp("2027-04-05")]
        assert own[-1][1] == lists.newest_ids == {"p1", "p2"}
        for scorer in ("p1", "p2", "p3"):
            assert (rt.eligible_at(own, scorer, self.APRIL_10)
                    == rt.eligible_at(lists.captures, scorer, self.APRIL_10))
        assert rt.eligible_at(own, "p1", self.APRIL_10) == rt.ELIGIBLE_NEWEST
        assert rt.eligible_at(own, "p3", self.APRIL_10) is None

    def test_a_player_counted_past_game_20_in_2026_stays_off_for_every_reader(self):
        import etl_contract_moves as cm
        # p1 is on Fantrax's last list, a 2026 nflverse capture counts him past
        # game 20, and the first 2027 capture has no row for him. p2 is off
        # Fantrax's list, a 2026 capture counts him eligible, and the 2027 one
        # has no row for him either (R1 of the review, both ways).
        crosswalk = pd.DataFrame({"scorer_id": ["p1", "p2", "p3"], "gsis_id": ["g1", "g2", "g3"]})
        rows = [("g1", 2026, "2026-11-25", 25, False), ("g2", 2026, "2026-11-25", 3, True),
                ("g3", 2027, "2027-04-05", 4, True)]
        nflverse = pd.DataFrame([{"gsis_id": g, "season": s, "week": "01", "capture_date": d,
                                  "career_games": n, "eligible": e} for g, s, d, n, e in rows])
        own = rt.contract_sources(None, None, self.FANTRAX, CONTRACTS, nflverse=nflverse,
                                  crosswalk=crosswalk).of(NEXT_SEASON).elig
        lists = cm.eligibility(self.FANTRAX, nflverse, crosswalk)
        assert own[-1][1] == lists.newest_ids == {"p2", "p3"}
        for scorer in ("p1", "p2", "p3"):
            assert (rt.eligible_at(own, scorer, self.APRIL_10)
                    == rt.eligible_at(lists.captures, scorer, self.APRIL_10))

    def test_a_player_the_first_list_can_place_is_decided_by_it_alone(self):
        nflverse = pd.DataFrame([{"gsis_id": "g1", "season": 2027, "week": "PRE",
                                  "capture_date": "2027-04-05", "career_games": 25,
                                  "eligible": False}])
        src = rt.contract_sources(None, None, self.FANTRAX, CONTRACTS, nflverse=nflverse,
                                  crosswalk=self.CROSSWALK)
        got = rows_of([leg(rt.DROP_EVENT, "p1", "A01", when=self.APRIL_10 + pd.Timedelta(days=5),
                           period=3)], src, self.STARTUP).iloc[0]
        # Counted past game 20 by the 2027 list: on the last 2026 list, off this
        # one, so he passed game 20 in 2027-28 (year 1): `1st`, not `Minor`.
        assert got["contract_id"] == rt.DRAFT_CONTRACT_ID


class TestTheSourcingReportNamesItsSeason:
    FLAGS = {"observed": 0, "preseason": 0, "after_newest": 2, "left_list": 1, "stale_capture": 1}
    LIST = [(pd.Timestamp("2027-09-17"), {"p1"})]

    def test_the_report_names_the_season_of_its_list(self):
        lines = rt.sourcing_report(self.LIST, [self.FLAGS], None, NEXT_SEASON)
        assert all(NEXT_SEASON in line for line in lines) and len(lines) == 2
        assert "every season" in lines[0]

    def test_a_list_of_nflverse_alone_says_so_and_names_02j(self):
        lines = rt.sourcing_report(self.LIST, [self.FLAGS], None, NEXT_SEASON, nflverse_alone=True)
        assert "nflverse's, with no Fantrax list of its season" in lines[0]
        assert lines[1].endswith("(run 02j)") and "04v" not in "".join(lines)

    def test_the_report_without_a_season_reads_as_before(self):
        lines = rt.sourcing_report(self.LIST, [self.FLAGS])
        assert not any("season" in line for line in lines)

    def test_the_newest_list_is_the_one_of_the_newest_season_with_a_list(self):
        elig = pd.concat([eligibility({"2026-12-20": ["p1"]}, season=2026),
                          eligibility({"2027-09-17": ["p1"]}, season=2027)])
        got = sources(state(("A01", "p1", 1, "1st")), elig=elig)
        assert got.newest_list.season == NEXT_SEASON


class TestCheckPeriods:
    def lookups(self, src):
        return SimpleNamespace(spans=SPANS, src=src)

    def test_a_leg_of_a_held_season_with_no_period_stops_the_run(self):
        both = sources(pd.concat([state(("A01", "p1", 1, "1st")),
                                  state(("A01", "p1", 1, "1st"), season=NEXT_SEASON)]))
        unplaced = leg(rt.CLAIM_EVENT, "p1", "A01", when=MAR_1, period=None)
        with pytest.raises(RuntimeError, match=f"1 transaction leg.*of {NEXT_SEASON} carry no"):
            rt.check_periods([unplaced], self.lookups(both))

    def test_a_leg_of_a_season_nothing_is_held_for_needs_none(self):
        only_first = sources(state(("A01", "p1", 1, "1st")))
        unplaced = leg(rt.CLAIM_EVENT, "p1", "A01", when=MAR_1, period=None)
        rt.check_periods([unplaced], self.lookups(only_first))

    def test_the_startup_seasons_check_is_unchanged(self):
        unplaced = leg(rt.CLAIM_EVENT, "p1", "A01", when=pd.Timestamp("2026-09-20"), period=None)
        with pytest.raises(RuntimeError, match=f"of {SEASON} carry no"):
            rt.check_periods([unplaced], self.lookups(sources()), quiet=True)


PUBLISHED = ("fact_roster_state", "fact_preseason_salary", "fact_minor_eligibility",
             "fact_nfl_minor_eligibility", "dim_contract", "dim_fantrax_crosswalk",
             "dim_gsis_link")


@pytest.fixture(scope="module")
def published():
    missing = [t for t in PUBLISHED if not (ROOT / "data" / f"{t}.parquet").exists()]
    if missing:
        pytest.skip(f"published tables not on this checkout: {missing}")
    return {t: pd.read_parquet(ROOT / "data" / f"{t}.parquet") for t in PUBLISHED}


class TestPublishedTables:
    """For 2026-27 the indexes resolve_legs reads equal what `main` builds for
    that season today: contract_source() at its defaults, one season."""

    def build(self, published):
        args = (published["fact_roster_state"], published["fact_preseason_salary"],
                published["fact_minor_eligibility"], published["dim_contract"])
        extra = dict(nflverse=published["fact_nfl_minor_eligibility"],
                     crosswalk=published["dim_fantrax_crosswalk"], links=published["dim_gsis_link"])
        return args, extra

    def test_season_one_reads_what_main_builds(self, published):
        args, extra = self.build(published)
        today = rt.contract_source(*args, **extra)
        assert today.season == rt.STARTUP_SEASON_ID == SEASON
        # Not vacuous: the published season has rosters, a capture and lists.
        assert today.snaps and today.preseason and today.elig
        own = rt.contract_sources(*args, **extra).of(SEASON)
        assert own.snaps == today.snaps
        assert own.preseason == today.preseason
        assert own.elig == today.elig
        assert own.fantrax_through == today.fantrax_through

    def test_every_season_the_tables_hold_is_held(self, published):
        args, extra = self.build(published)
        held = rt.contract_sources(*args, **extra).held
        wanted = {rt.STARTUP_SEASON_ID} | set(published["fact_roster_state"]["season_id"]) | set(
            published["fact_preseason_salary"]["season_id"])
        assert held == sorted(wanted)
