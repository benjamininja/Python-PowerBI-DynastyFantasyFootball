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
        assert got.of(NEXT_SEASON).elig == []
        both = sources(pd.concat([state(("A01", "p1", 1, "1st")),
                                  state(("A01", "p2", 1, "1st"), season=NEXT_SEASON)]),
                       elig=elig)
        assert both.of(NEXT_SEASON).elig == [(pd.Timestamp("2027-09-17"), {"p2"})]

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

    def test_eligibility_of_2026_does_not_stamp_minor_on_a_2027_28_leg(self):
        rosters = pd.concat([state(("A02", "p1", 1, "1st")),
                             state(("A02", "p1", 1, "1st", SALARY, "2027-03-20"),
                                   season=NEXT_SEASON)])
        trade = [leg(rt.TRADE_IN, "p2", "B01", team_from="A01",
                     when=pd.Timestamp("2027-04-01 10:00"), period=2)]
        old_list = eligibility({"2026-09-17": ["p2"]}, season=2026)
        new_list = eligibility({"2027-04-15": ["p2"]}, season=2027)
        # A 2026 list names p2; the 2027-28 leg does not read it.
        got = rows_of(trade, sources(rosters, elig=old_list)).iloc[0]
        assert got["season_id"] == NEXT_SEASON and pd.isna(got["contract_id"])
        # A 2027 list that names p2 does.
        got = rows_of(trade, sources(rosters, elig=pd.concat([old_list, new_list]))).iloc[0]
        assert got["contract_id"] == rt.MINOR_CONTRACT_ID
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
