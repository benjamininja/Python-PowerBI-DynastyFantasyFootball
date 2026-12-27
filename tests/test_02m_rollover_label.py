"""Step 02m, each rostered copy's expected 2027-28 label and salary (#559, ADR-0024).

The rule against in-memory tables, row for row from the ticket; the step against
a store that stands in for the seam; its place in the run.
"""
import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import etl_checks as ec
import etl_helpers as etl
import etl_rollover as ro
import run_pipeline as rp
from etl_minor_eligibility import MinorEligibility

step = importlib.import_module("02m_fact_rollover_label")

SEASON = ro.ROLLOVER_SEASON
STAMP = "datetime64[us, UTC]"
NOW = pd.Timestamp("2026-12-01T12:00:00Z")
BEFORE = pd.Timestamp("2026-11-10T12:00:00Z")
DEADLINE = pd.Timestamp("2026-11-20T04:59:59Z")
FINAL = pd.Timestamp("2027-03-01T04:59:59Z")
P10_END = pd.Timestamp("2026-11-20T01:14:59Z")
P11_END = pd.Timestamp("2026-11-27T01:14:59Z")


def stamps(values):
    return pd.to_datetime(list(values), utc=True).astype(STAMP)


def roster(*rows, season=SEASON):
    """(team_key, scorer_id, contract_id, salary)."""
    return pd.DataFrame({
        "season": [season] * len(rows), "team_key": [r[0] for r in rows],
        "scorer_id": [r[1] for r in rows], "gsis_id": [f"g-{r[1]}" for r in rows],
        "contract_id": [r[2] for r in rows], "contract_value": [float(r[3]) for r in rows]})


def state(period, *rows, season=SEASON):
    """(team_key, scorer_id, contract_id) in one period of Roster State."""
    return pd.DataFrame({
        "season_id": [season] * len(rows), "period": [period] * len(rows),
        "team_key": [r[0] for r in rows], "scorer_id": [r[1] for r in rows],
        "contract_id": [r[2] for r in rows]})


def periods(season=SEASON):
    return pd.DataFrame({
        "season_id": [season] * 3, "period": [9, 10, 11],
        "end_at": stamps(["2026-11-13T01:14:59Z", P10_END, P11_END])})


def window(deadline=DEADLINE, kind="fa_keep", season=SEASON):
    return pd.DataFrame({"season_id": [season], "choice_kind": [kind],
                         "deadline_at": stamps([deadline]), "final_at": stamps([FINAL])})


def choices(*rows):
    """(team_key, scorer_id, choice)."""
    return pd.DataFrame({
        "season_id": [SEASON] * len(rows), "choice_kind": ["fa_keep"] * len(rows),
        "team_key": [r[0] for r in rows], "scorer_id": [r[1] for r in rows],
        "choice": [r[2] for r in rows]})


def no_choices():
    return choices()


def prices(**by_scorer):
    return pd.Series(by_scorer, dtype="float64")


def eligible(*ids):
    return MinorEligibility([(pd.Timestamp("2026-11-12"), set(ids))], pd.Timestamp("2026-11-12"), frozenset())


NO_LIST = MinorEligibility([], None, frozenset())


OTHERS_CHOICE = choices(("T9", "zz", "let_go"))


def build(rows, rs=None, win=None, made=None, price=None, elig=None, now=NOW):
    """`made` defaults to one choice of another copy, so the season has choices to
    read and a copy without one is a copy that made none."""
    return ro.build(rows, rs if rs is not None else state(10), periods(),
                    win if win is not None else window(),
                    made if made is not None else OTHERS_CHOICE,
                    price if price is not None else prices(),
                    elig if elig is not None else eligible(), now)


def one(frame, scorer):
    return frame[frame["scorer_id"] == scorer].iloc[0]


class TestTheRule:
    def test_a_first_becomes_a_second_at_the_same_salary(self):
        row = one(build(roster(("T1", "a", "1st", 4_000_000))), "a")
        assert (row["contract_next"], row["salary_next"], row["decision"]) == ("2nd", 4_000_000.0, None)
        assert row["action"] == ro.ACT_SECOND

    def test_an_eligible_minor_stays_a_minor_at_the_same_salary(self):
        row = one(build(roster(("T1", "a", "Minor", 1_000_000)), elig=eligible("a")), "a")
        assert (row["contract_next"], row["salary_next"], row["action"]) == ("Minor", 1_000_000.0, ro.ACT_STAY)

    def test_a_minor_past_game_20_becomes_a_second_at_the_same_salary(self):
        row = one(build(roster(("T1", "a", "Minor", 1_000_000)), elig=eligible("b")), "a")
        assert (row["contract_next"], row["salary_next"], row["action"]) == ("2nd", 1_000_000.0, ro.ACT_SECOND)

    def test_a_kept_free_agent_becomes_x_at_the_2027_price(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "keep")),
                    price=prices(a=7_500_000))
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["salary_next"], row["action"]) == \
            ("kept", "X", 7_500_000.0, ro.ACT_KEPT)

    def test_a_free_agent_let_go_returns_to_the_pool(self):
        row = one(build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "let_go"))), "a")
        assert (row["decision"], row["contract_next"], row["action"]) == ("let_go", None, ro.ACT_RELEASE)
        assert pd.isna(row["salary_next"])

    def test_no_choice_on_the_team_as_fa_in_the_deadlines_period_is_no_choice(self):
        row = one(build(roster(("T1", "a", "FA", 2_000_000)), rs=state(10, ("T1", "a", "FA"))), "a")
        assert (row["decision"], row["contract_next"], row["action"]) == ("no_choice", None, ro.ACT_RELEASE)

    def test_a_copy_not_on_that_team_then_is_not_applicable(self):
        rows = roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000))
        out = build(rows, rs=state(10, ("T2", "a", "FA"), ("T1", "c", "FA")))
        assert [one(out, s)["decision"] for s in ("a", "b")] == ["not_applicable", "not_applicable"]
        assert one(out, "a")["action"] == ro.ACT_RELEASE

    def test_the_period_read_is_the_last_one_that_ended_before_the_deadline(self):
        rows = roster(("T1", "a", "FA", 2_000_000))
        late = build(rows, rs=pd.concat([state(10, ("T1", "z", "FA")), state(11, ("T1", "a", "FA"))],
                                        ignore_index=True))
        assert (late.attrs["period"], one(late, "a")["decision"]) == (10, "not_applicable")

    def test_any_other_label_has_no_expected_label_and_says_to_check_by_hand(self):
        out = build(roster(("T1", "a", "2nd", 5_000_000), ("T1", "b", "X", 1_000_000)))
        for scorer, label in (("a", "2nd"), ("b", "X")):
            row = one(out, scorer)
            assert row["contract_next"] is None and pd.isna(row["salary_next"])
            assert row["action"] == ro.ACT_OTHER.format(label=label)
        assert out.attrs["counts"]["other label"] == 2


class TestAnOpenWindow:
    def test_before_the_deadline_a_free_agent_has_no_decision(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), rs=state(10, ("T1", "a", "FA")), now=BEFORE)
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == (None, None, ro.ACT_OPEN)
        assert out.attrs["counts"]["window open"] == 1

    def test_with_no_window_row_the_window_counts_as_open(self):
        empty_window = window().iloc[0:0]
        out = build(roster(("T1", "a", "FA", 2_000_000)), win=empty_window)
        assert one(out, "a")["decision"] is None and one(out, "a")["action"] == ro.ACT_OPEN

    def test_the_table_never_says_a_choice_is_missing_while_it_is_open(self):
        out = build(roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000)),
                    rs=state(10, ("T1", "a", "FA")), now=BEFORE)
        assert out["decision"].isna().all()

    def test_a_window_of_another_kind_is_not_the_keep_window(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), win=window(kind="resign"))
        assert one(out, "a")["action"] == ro.ACT_OPEN

    def test_the_other_labels_still_get_their_expected_label(self):
        out = build(roster(("T1", "a", "1st", 4_000_000)), now=BEFORE)
        assert one(out, "a")["contract_next"] == "2nd"


class TestAPassedWindowWithNoChoicesRead:
    """F1 of the review: no keep choice of the season to read is not "nobody chose"."""

    ROWS = roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000), ("T1", "c", "1st", 4_000_000))
    RS = state(10, ("T1", "a", "FA"))

    def test_no_choice_rows_at_all_says_so_and_sends_no_copy_to_the_pool(self):
        out = build(self.ROWS, rs=self.RS, made=no_choices())
        for scorer in ("a", "b"):
            row = one(out, scorer)
            assert pd.isna(row["decision"]) and pd.isna(row["contract_next"]) and pd.isna(row["salary_next"])
            assert row["action"] == ro.ACT_NO_CHOICES
        assert out.attrs["counts"]["choices unread"] == 2
        assert ro.ACT_RELEASE not in set(out["action"])

    def test_only_choices_of_another_kind_or_season_count_as_none(self):
        other = choices(("T1", "a", "keep")).assign(choice_kind="resign")
        old = choices(("T1", "a", "keep")).assign(season_id="2025-2026")
        for made in (other, old):
            out = build(self.ROWS, rs=self.RS, made=made)
            assert one(out, "a")["action"] == ro.ACT_NO_CHOICES

    def test_the_other_labels_are_untouched(self):
        assert one(build(self.ROWS, rs=self.RS, made=no_choices()), "c")["contract_next"] == "2nd"

    def test_one_keep_row_of_the_season_makes_the_rest_a_missed_choice(self):
        out = build(self.ROWS, rs=self.RS, made=choices(("T1", "a", "keep")), price=prices(a=3_000_000))
        assert [one(out, s)["decision"] for s in ("a", "b")] == ["kept", "not_applicable"]
        assert out.attrs["counts"]["choices unread"] == 0

    def test_an_open_window_still_says_it_is_open(self):
        out = build(self.ROWS, rs=self.RS, made=no_choices(), now=BEFORE)
        assert one(out, "a")["action"] == ro.ACT_OPEN


class TestACorrectedChoice:
    def test_the_stored_choice_decides_so_a_correction_carries(self):
        rows = roster(("T1", "a", "FA", 2_000_000))
        kept = build(rows, made=choices(("T1", "a", "keep")), price=prices(a=3_000_000))
        corrected = build(rows, made=choices(("T1", "a", "let_go")), price=prices(a=3_000_000))
        assert (one(kept, "a")["decision"], one(corrected, "a")["decision"]) == ("kept", "let_go")

    def test_a_choice_of_another_team_does_not_count(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), rs=state(10, ("T1", "z", "FA")),
                    made=choices(("T2", "a", "keep")))
        assert one(out, "a")["decision"] == "not_applicable"


class TestWhatTheRuleCannotPlace:
    def test_a_kept_player_with_no_price_makes_a_row_that_says_so_and_a_count(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "keep")))
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == ("kept", "X", ro.ACT_NO_PRICE)
        assert pd.isna(row["salary_next"]) and out.attrs["counts"]["no price"] == 1

    def test_a_player_the_price_list_does_not_hold_has_no_price(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "keep")),
                    price=prices(z=1_000_000))
        assert one(out, "a")["action"] == ro.ACT_NO_PRICE

    def test_a_deadline_period_with_no_roster_state_says_to_check_by_hand(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), rs=state(9, ("T1", "a", "FA")))
        row = one(out, "a")
        assert (row["decision"], row["action"]) == (None, ro.ACT_UNREAD)
        assert out.attrs["counts"]["period unread"] == 1

    def test_no_period_ended_before_the_deadline(self):
        early = pd.Timestamp("2026-09-01T00:00:00Z")
        out = build(roster(("T1", "a", "FA", 2_000_000)), win=window(early), now=NOW)
        assert one(out, "a")["action"] == ro.ACT_UNREAD

    def test_a_minor_with_no_eligibility_list_says_to_check_by_hand(self):
        out = build(roster(("T1", "a", "Minor", 1_000_000)), elig=NO_LIST)
        assert one(out, "a")["action"] == ro.ACT_NO_LIST and out.attrs["counts"]["no minors list"] == 1

    def test_a_chosen_player_needs_no_roster_state(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), rs=state(9), made=choices(("T1", "a", "let_go")))
        assert one(out, "a")["decision"] == "let_go"


class TestTheFrame:
    def test_one_row_per_rostered_copy_in_the_registry_columns(self):
        rows = roster(("T1", "a", "1st", 1), ("T1", "b", "FA", 2), ("T2", "a", "Minor", 3))
        out = build(rows)
        assert list(out.columns) == ro.COLUMNS == [c["name"] for c in ec.load_registry()["fact_rollover_label"]["columns"]]
        assert len(out) == 3 and not out.duplicated(ro.KEY).any()

    def test_the_decision_is_for_free_agents_only(self):
        out = build(roster(("T1", "a", "1st", 1), ("T1", "b", "Minor", 2), ("T1", "c", "FA", 3)),
                    rs=state(10, ("T1", "z", "FA")))
        assert out["decision"].notna().sum() == 1

    def test_the_rows_carry_the_rosters_label_and_salary(self):
        row = one(build(roster(("T1", "a", "1st", 4_250_000))), "a")
        assert (row["contract_now"], row["salary_now"], row["season_id"]) == ("1st", 4_250_000.0, SEASON)

    def test_an_empty_roster_gives_an_empty_frame_in_the_columns(self):
        out = build(roster())
        assert out.empty and list(out.columns) == ro.COLUMNS

    def test_the_decisions_are_the_registrys(self):
        check = ec.load_registry()["fact_rollover_label"]["checks"][0]
        assert all(f"'{d}'" in check for d in ro.DECISIONS)


class Store:
    def __init__(self, **tables):
        self.tables = tables
        self.writes = []

    def read_table(self, name, columns=None):
        if name not in self.tables:
            raise etl.TableNotFound(name)
        return self.tables[name].copy()

    def table_exists(self, name):
        return name in self.tables

    def write_table(self, name, df, **_):
        self.writes.append((name, len(df)))
        return len(df)


def fantrax_list():
    return pd.DataFrame({"scorer_id": ["a"], "capture_date": [pd.Timestamp("2026-11-12")]})


def store_of(monkeypatch, rows, **extra):
    tables = {"fact_fantasy_teams": rows, "fact_roster_state": state(10, ("T1", "b", "FA")),
              "dim_scoring_period": periods(), "dim_choice_window": window(),
              "fact_contract_choices": choices(("T1", "b", "keep")),
              "fact_minor_eligibility": fantrax_list(),
              "dim_fantrax_crosswalk": pd.DataFrame({"scorer_id": ["a"], "gsis_id": ["g-a"]}),
              "fact_salary_price_list": pd.DataFrame({"season": [2027], "scorer_id": ["b"],
                                                      "salary": [6_000_000.0], "pulled_on": ["2026-11-12"]}),
              **extra}
    s = Store(**tables)
    for name in ("read_table", "table_exists", "write_table"):
        monkeypatch.setattr(etl, name, getattr(s, name))
    monkeypatch.setattr(etl, "price_list", lambda season=None: _price(s, season))
    return s


def _price(s, season):
    prices_ = s.read_table("fact_salary_price_list")
    prices_ = prices_[prices_["season"] == season]
    if prices_.empty:
        raise etl.TableNotFound("price list")
    return prices_.set_index("scorer_id")["salary"]


class TestTheStep:
    def test_it_writes_the_whole_table_and_prints_counts_only(self, monkeypatch, capsys):
        s = store_of(monkeypatch, roster(("T1", "a", "Minor", 1_000_000), ("T1", "b", "FA", 2_000_000),
                                          ("T1", "c", "2nd", 5_000_000)))
        assert step.main() == 0
        assert s.writes == [("fact_rollover_label", 3)]
        out = capsys.readouterr().out
        assert "other label" in out and "'other label': 1" in out
        for secret in ("g-a", "T1", "1000000", "6000000"):
            assert secret not in out

    def test_a_roster_of_2027_28_leaves_the_table_alone(self, monkeypatch, capsys):
        s = store_of(monkeypatch, roster(("T1", "a", "1st", 1), season="2027-2028"))
        assert step.main() == 0
        assert s.writes == []
        assert "nothing written" in capsys.readouterr().out

    def test_a_roster_of_two_seasons_is_not_built_either(self, monkeypatch):
        mixed = pd.concat([roster(("T1", "a", "1st", 1)), roster(("T1", "b", "1st", 1), season="2027-2028")],
                          ignore_index=True)
        s = store_of(monkeypatch, mixed)
        assert step.main() == 0 and s.writes == []

    def test_it_fails_when_the_roster_is_empty_and_writes_nothing(self, monkeypatch):
        s = store_of(monkeypatch, roster())
        with pytest.raises(RuntimeError, match="fact_fantasy_teams holds no rows"):
            step.main()
        assert s.writes == []

    def test_it_fails_on_a_missing_calendar_and_writes_nothing(self, monkeypatch):
        s = store_of(monkeypatch, roster(("T1", "a", "1st", 1)))
        del s.tables["dim_scoring_period"]
        with pytest.raises(RuntimeError, match="dim_scoring_period is missing"):
            step.main()
        assert s.writes == []

    def test_no_choices_or_prices_yet_does_not_stop_it(self, monkeypatch):
        s = store_of(monkeypatch, roster(("T1", "b", "FA", 2_000_000)))
        del s.tables["fact_contract_choices"], s.tables["dim_choice_window"], s.tables["fact_salary_price_list"]
        assert step.main() == 0 and s.writes == [("fact_rollover_label", 1)]

    def test_a_missing_choices_table_after_the_deadline_writes_rows_that_say_so(self, monkeypatch, capsys):
        s = store_of(monkeypatch, roster(("T1", "b", "FA", 2_000_000), ("T1", "c", "1st", 4_000_000)))
        del s.tables["fact_contract_choices"]
        assert step.main() == 0
        assert s.writes == [("fact_rollover_label", 2)]
        assert "'choices unread': 1" in capsys.readouterr().out

    def test_a_missing_fantrax_eligibility_table_makes_minor_rows_that_say_so(self, monkeypatch, capsys):
        s = store_of(monkeypatch, roster(("T1", "a", "Minor", 1_000_000)))
        del s.tables["fact_minor_eligibility"]
        assert step.main() == 0
        assert s.writes == [("fact_rollover_label", 1)]
        assert "'no minors list': 1" in capsys.readouterr().out

    def test_an_empty_fantrax_eligibility_table_is_the_same(self, monkeypatch, capsys):
        s = store_of(monkeypatch, roster(("T1", "a", "Minor", 1_000_000)))
        s.tables["fact_minor_eligibility"] = fantrax_list().iloc[0:0]
        assert step.main() == 0
        assert "'no minors list': 1" in capsys.readouterr().out

    def test_a_kept_player_reads_his_price_through_the_price_list(self, monkeypatch):
        rows = roster(("T1", "b", "FA", 2_000_000))
        store_of(monkeypatch, rows)
        built = step.build(rows, NOW)
        row = one(built, "b")
        assert (row["decision"], row["salary_next"]) == ("kept", 6_000_000.0)


class TestItsPlaceInTheRun:
    STEPS = rp.build_steps(None)
    BY_NAME = {s["name"]: s for s in STEPS}

    def test_it_needs_the_roster_alone_and_runs_every_day_in_every_phase(self):
        s = self.BY_NAME["02m_rollover_label"]
        assert (s["needs"], s["chain"], s["cadence"]) == (["02e_derive"], "rollover_label", "daily")
        assert s["phases"] == {"INSEASON", "PRESEASON", "OFFSEASON"}
        assert s["cmd"][-1].endswith("02m_fact_rollover_label.py")

    def test_it_follows_the_roster_and_the_choices_in_the_list(self):
        names = [s["name"] for s in self.STEPS]
        assert names.index("02e_derive") < names.index("02l_contract_choices") < names.index("02m_rollover_label")

    def test_it_has_a_chain_of_its_own_so_a_failure_holds_only_its_table(self):
        assert {s["name"] for s in self.STEPS if s["chain"] == "rollover_label"} == {"02m_rollover_label"}
        assert ec.chain_tables(ec.load_registry())["rollover_label"] == ["fact_rollover_label"]
        plan = rp.plan_publish(self.STEPS, [{"name": "02m_rollover_label", "status": "failed"},
                                            {"name": "02e_derive", "status": "ok"}], [],
                               ec.chain_tables(ec.load_registry()))
        assert plan["restore"] == ["fact_rollover_label"] and plan["passed"] == ["fantrax_core"]

    def test_it_signs_in_to_nothing_and_is_not_retired(self):
        s = self.BY_NAME["02m_rollover_label"]
        assert not rp.signs_in(s) and not s["retired"]

    def test_the_table_is_registered_with_its_columns_and_a_snapshot(self):
        entry = ec.load_registry()["fact_rollover_label"]
        assert entry["pk"] == ro.KEY and not entry.get("shrinks_by_design")
        assert (REPO / "data" / "fact_rollover_label.parquet").exists()
