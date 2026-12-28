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
AFTER = ("T9", "zz", "claim", "2026-11-22 09:00:00")


def stamps(values):
    return pd.to_datetime(list(values), utc=True).astype(STAMP)


def roster(*rows, season=SEASON):
    """(team_key, scorer_id, contract_id, salary)."""
    return pd.DataFrame({
        "season": [season] * len(rows), "team_key": [r[0] for r in rows],
        "scorer_id": [r[1] for r in rows], "gsis_id": [f"g-{r[1]}" for r in rows],
        "contract_id": [r[2] for r in rows], "contract_value": [float(r[3]) for r in rows],
        "roster_captured_at": pd.Series([NOW] * len(rows), dtype=STAMP)})


def ledger(*moves):
    """(team_key, scorer_id, event_type, event_date on the New York clock), oldest first."""
    return pd.DataFrame({
        "team_key": [m[0] for m in moves], "scorer_id": [m[1] for m in moves],
        "event_type": [m[2] for m in moves], "event_seq": list(range(1, len(moves) + 1)),
        "event_date": pd.to_datetime([m[3] for m in moves]).astype("datetime64[us]")})


def on_team(*copies):
    """A ledger that reaches past the deadline, with each (team_key, scorer_id) claimed before it."""
    return ledger(*[(t, s, "claim", "2026-11-10 12:00:00") for t, s in copies], AFTER)


TEAMS = pd.DataFrame({"team_key": ["T1", "T2", "T3", "T9"], "conference": ["East", "East", "West", "East"]})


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


def build(rows, led=None, win=None, made=None, price=None, elig=None, now=NOW, stored=None):
    """`made` defaults to one choice of another copy, so the season has choices to
    read and a copy without one is a copy that made none. `led` defaults to a
    ledger that reaches past the deadline and holds no copy of the roster."""
    return ro.build(rows, led if led is not None else on_team(), TEAMS,
                    win if win is not None else window(),
                    made if made is not None else OTHERS_CHOICE,
                    price if price is not None else prices(),
                    elig if elig is not None else eligible(), now, stored)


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

    def test_no_choice_on_the_team_at_the_deadline_is_no_choice(self):
        row = one(build(roster(("T1", "a", "FA", 2_000_000)), led=on_team(("T1", "a"))), "a")
        assert (row["decision"], row["contract_next"], row["action"]) == ("no_choice", None, ro.ACT_RELEASE)

    def test_a_copy_not_on_that_team_then_is_not_applicable(self):
        rows = roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000))
        out = build(rows, led=on_team(("T2", "a"), ("T1", "c")))
        assert [one(out, s)["decision"] for s in ("a", "b")] == ["not_applicable", "not_applicable"]
        assert one(out, "a")["action"] == ro.ACT_RELEASE

    def test_any_other_label_has_no_expected_label_and_says_to_check_by_hand(self):
        out = build(roster(("T1", "a", "2nd", 5_000_000), ("T1", "b", "X", 1_000_000)))
        for scorer, label in (("a", "2nd"), ("b", "X")):
            row = one(out, scorer)
            assert row["contract_next"] is None and pd.isna(row["salary_next"])
            assert row["action"] == ro.ACT_OTHER.format(label=label)
        assert out.attrs["counts"]["other label"] == 2


class TestTheLedgerAtTheDeadline:
    """F2 of the review: who was on the team is read from the ledger as it stood at
    the keep deadline, on the New York clock."""

    ROWS = roster(("T1", "a", "FA", 2_000_000))

    def test_a_copy_claimed_after_the_deadline_was_not_on_the_team(self):
        led = ledger(("T1", "a", "claim", "2026-11-20 09:00:00"), AFTER)
        assert one(build(self.ROWS, led=led), "a")["decision"] == "not_applicable"

    def test_a_copy_claimed_after_the_last_period_lock_and_before_the_deadline_was(self):
        led = ledger(("T1", "a", "claim", "2026-11-19 22:00:00"), AFTER)
        assert one(build(self.ROWS, led=led), "a")["decision"] == "no_choice"

    def test_a_copy_dropped_before_the_deadline_and_claimed_again_after_was_not(self):
        led = ledger(("T1", "a", "claim", "2026-11-01 09:00:00"), ("T1", "a", "drop", "2026-11-05 09:00:00"),
                     ("T1", "a", "claim", "2026-11-21 09:00:00"), AFTER)
        assert one(build(self.ROWS, led=led), "a")["decision"] == "not_applicable"

    def test_a_copy_traded_away_before_the_deadline_was_not_on_the_team(self):
        led = ledger(("T1", "a", "claim", "2026-11-01 09:00:00"), ("T1", "a", "trade_away", "2026-11-15 09:00:00"),
                     ("T1", "a", "claim", "2026-11-21 09:00:00"), AFTER)
        assert one(build(self.ROWS, led=led), "a")["decision"] == "not_applicable"

    def test_a_copy_traded_in_before_the_deadline_was_on_the_team(self):
        led = ledger(("T1", "a", "trade", "2026-11-18 09:00:00"), AFTER)
        assert one(build(self.ROWS, led=led), "a")["decision"] == "no_choice"

    def test_the_deadline_is_read_on_the_new_york_clock(self):
        late = ledger(("T1", "a", "claim", "2026-11-19 23:59:58"), AFTER)
        past = ledger(("T1", "a", "claim", "2026-11-20 00:00:01"), AFTER)
        assert one(build(self.ROWS, led=late), "a")["decision"] == "no_choice"
        assert one(build(self.ROWS, led=past), "a")["decision"] == "not_applicable"

    def test_an_empty_ledger_says_to_check_by_hand_and_counts_it(self):
        out = build(self.ROWS, led=ledger())
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == (None, None, ro.ACT_UNREAD)
        assert out.attrs["counts"]["ledger unread"] == 1

    def test_a_ledger_that_ends_before_the_deadline_says_the_same(self):
        led = ledger(("T1", "a", "claim", "2026-11-10 12:00:00"))
        row = one(build(self.ROWS, led=led), "a")
        assert (row["decision"], row["action"]) == (None, ro.ACT_UNREAD)

    def test_a_choice_needs_no_ledger(self):
        out = build(self.ROWS, led=ledger(), made=choices(("T1", "a", "let_go")))
        assert one(out, "a")["decision"] == "let_go"

    def test_the_deadline_period_inputs_are_gone(self):
        assert not hasattr(ro, "deadline_period") and not hasattr(ro, "on_fa_in_period")


class TestAKeepOfAnotherTeamOfTheConference:
    """F8 of the review: a keep may travel with a trade, which is the owner's to say."""

    ROWS = roster(("T1", "a", "FA", 2_000_000))

    def test_a_keep_of_another_team_of_the_conference_is_a_row_to_check_by_hand(self):
        out = build(self.ROWS, led=on_team(), made=choices(("T2", "a", "keep")), price=prices(a=1_000_000))
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == (None, None, ro.ACT_KEPT_ELSEWHERE)
        assert pd.isna(row["salary_next"]) and out.attrs["counts"]["kept elsewhere"] == 1

    def test_a_keep_in_the_other_conference_is_not_one(self):
        out = build(self.ROWS, made=choices(("T3", "a", "keep")))
        assert one(out, "a")["decision"] == "not_applicable"
        assert out.attrs["counts"]["kept elsewhere"] == 0

    def test_a_let_go_of_another_team_is_not_a_keep(self):
        assert one(build(self.ROWS, made=choices(("T2", "a", "let_go"))), "a")["decision"] == "not_applicable"

    def test_the_copys_own_choice_comes_first(self):
        out = build(self.ROWS, made=choices(("T2", "a", "keep"), ("T1", "a", "let_go")))
        assert one(out, "a")["decision"] == "let_go"

    def test_the_ledger_is_not_asked(self):
        out = build(self.ROWS, led=ledger(), made=choices(("T2", "a", "keep")))
        assert one(out, "a")["action"] == ro.ACT_KEPT_ELSEWHERE and out.attrs["counts"]["ledger unread"] == 0


class TestACopyRelabelledEarly:
    """F3 of the review: #963 compares Fantrax with the label that was right before
    the commissioners changed it, so the table keeps what it expected."""

    def stored(self, *rows):
        """(team_key, scorer_id, contract_was, salary_was)."""
        return pd.DataFrame({
            "season_id": [SEASON] * len(rows), "team_key": [r[0] for r in rows],
            "scorer_id": [r[1] for r in rows], "contract_was": [r[2] for r in rows],
            "salary_was": [r[3] for r in rows]})

    def test_a_first_relabelled_second_stays_expected_on_second(self):
        before = build(roster(("T1", "a", "1st", 4_000_000)))
        out = build(roster(("T1", "a", "2nd", 4_000_000)), stored=before)
        row = one(out, "a")
        assert (row["contract_now"], row["contract_next"], row["salary_next"], row["action"]) == \
            ("2nd", "2nd", 4_000_000.0, ro.ACT_DONE)
        assert out.attrs["relabelled"] == {"as expected": 1, "to check by hand": 0}
        assert out.attrs["counts"]["other label"] == 0

    def test_a_kept_free_agent_relabelled_x_stays_kept_at_its_price(self):
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "keep")),
                       price=prices(a=7_500_000))
        out = build(roster(("T1", "a", "X", 7_500_000)), made=choices(("T1", "a", "keep")),
                    price=prices(a=7_500_000), stored=before)
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["salary_next"], row["action"]) == \
            ("kept", "X", 7_500_000.0, ro.ACT_DONE)

    def test_a_kept_copy_with_no_price_never_says_done_once_relabelled(self):
        kept = choices(("T1", "a", "keep"))
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=kept)
        assert before.attrs["counts"]["no price"] == 1
        out = build(roster(("T1", "a", "X", 2_000_000)), made=kept, stored=before)
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == ("kept", "X", ro.ACT_NO_PRICE)
        assert pd.isna(row["salary_next"])
        assert out.attrs["counts"]["no price"] == 1
        assert out.attrs["relabelled"] == {"as expected": 0, "to check by hand": 1}
        again = build(roster(("T1", "a", "X", 2_000_000)), made=kept, stored=out)
        pd.testing.assert_frame_equal(out, again)

    def test_a_kept_copy_with_no_price_relabelled_wrongly_is_counted_once_and_says_both_labels(self):
        kept = choices(("T1", "a", "keep"))
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=kept)
        out = build(roster(("T1", "a", "2nd", 2_000_000)), made=kept, stored=before)
        assert one(out, "a")["action"] == ro.ACT_DIFFERS.format(expected="X", label="2nd")
        assert out.attrs["counts"]["no price"] == 1

    def test_the_relabelled_counts_apart_from_the_copies_the_rule_could_not_place(self):
        before = build(roster(("T1", "a", "1st", 4_000_000), ("T1", "b", "1st", 4_000_000)))
        out = build(roster(("T1", "a", "2nd", 4_000_000), ("T1", "b", "2nd", 3_000_000)), stored=before)
        assert out.attrs["relabelled"] == {"as expected": 1, "to check by hand": 1}
        assert out.attrs["counts"]["other label"] == 0 and "relabelled early" not in out.attrs["counts"]

    def test_the_right_label_at_another_salary_is_a_row_to_check_by_hand(self):
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "keep")),
                       price=prices(a=7_500_000))
        out = build(roster(("T1", "a", "X", 3_000_000)), made=choices(("T1", "a", "keep")),
                    price=prices(a=7_500_000), stored=before)
        assert one(out, "a")["action"] == ro.ACT_DIFFERS_SALARY.format(label="X")

    def test_a_keep_corrected_to_let_go_after_the_copy_went_to_x_follows_the_record(self):
        kept = build(roster(("T1", "a", "FA", 2_000_000)), made=choices(("T1", "a", "keep")),
                     price=prices(a=7_500_000))
        out = build(roster(("T1", "a", "X", 7_500_000)), made=choices(("T1", "a", "let_go")),
                    price=prices(a=7_500_000), stored=kept)
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == \
            ("let_go", None, ro.ACT_BACK_TO_POOL.format(label="X"))
        assert pd.isna(row["salary_next"])
        assert out.attrs["relabelled"] == {"as expected": 0, "to check by hand": 1}

    def test_a_stored_let_go_whose_copy_went_to_x_by_mistake_is_a_row_to_check_by_hand(self):
        let_go = choices(("T1", "a", "let_go"))
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=let_go)
        out = build(roster(("T1", "a", "X", 2_000_000)), made=let_go, stored=before)
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == \
            ("let_go", None, ro.ACT_BACK_TO_POOL.format(label="X"))

    def test_the_same_words_serve_no_choice_and_not_applicable(self):
        rows = roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000))
        led = on_team(("T1", "a"))
        before = build(rows, led=led)
        out = build(roster(("T1", "a", "X", 2_000_000), ("T1", "b", "X", 2_000_000)), led=led, stored=before)
        assert [one(out, s)["decision"] for s in ("a", "b")] == ["no_choice", "not_applicable"]
        assert {one(out, s)["action"] for s in ("a", "b")} == {ro.ACT_BACK_TO_POOL.format(label="X")}

    def test_an_eligible_minor_relabelled_second_too_early_who_then_passes_game_20_is_done(self):
        before = build(roster(("T1", "a", "Minor", 1_000_000)), elig=eligible("a"))
        out = build(roster(("T1", "a", "2nd", 1_000_000)), elig=eligible("b"), stored=before)
        row = one(out, "a")
        assert (row["contract_next"], row["salary_next"], row["action"]) == ("2nd", 1_000_000.0, ro.ACT_DONE)
        assert out.attrs["relabelled"] == {"as expected": 1, "to check by hand": 0}

    def test_a_relabelled_minor_with_no_list_says_to_check_by_hand_as_a_minor_does(self):
        before = build(roster(("T1", "a", "Minor", 1_000_000)), elig=eligible("a"))
        out = build(roster(("T1", "a", "2nd", 1_000_000)), elig=NO_LIST, stored=before)
        row = one(out, "a")
        assert (row["contract_next"], row["action"]) == (None, ro.ACT_NO_LIST)
        assert (row["contract_was"], row["salary_was"]) == ("Minor", 1_000_000.0)

    def test_a_price_listed_later_is_taken_up(self):
        kept = choices(("T1", "a", "keep"))
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=kept)
        later = build(roster(("T1", "a", "X", 7_500_000)), made=kept, price=prices(a=7_500_000), stored=before)
        row = one(later, "a")
        assert (row["decision"], row["contract_next"], row["salary_next"], row["action"]) == \
            ("kept", "X", 7_500_000.0, ro.ACT_DONE)
        assert later.attrs["counts"]["no price"] == 0

    def test_the_rows_of_a_copy_on_its_way_to_second_stay_as_stored(self):
        before = build(roster(("T1", "a", "1st", 4_000_000)))
        out = build(roster(("T1", "a", "2nd", 4_000_000)), elig=eligible("a"), stored=before)
        assert (one(out, "a")["contract_next"], one(out, "a")["action"]) == ("2nd", ro.ACT_DONE)

    def test_an_eligible_minor_relabelled_second_by_mistake_stays_expected_on_minor(self):
        before = build(roster(("T1", "a", "Minor", 1_000_000)), elig=eligible("a"))
        out = build(roster(("T1", "a", "2nd", 1_000_000)), elig=eligible("a"), stored=before)
        row = one(out, "a")
        assert (row["contract_next"], row["salary_next"]) == ("Minor", 1_000_000.0)
        assert row["action"] == ro.ACT_DIFFERS.format(expected="Minor", label="2nd")

    def test_a_second_run_gives_the_same_rows(self):
        before = build(roster(("T1", "a", "1st", 4_000_000), ("T1", "b", "Minor", 1_000_000)),
                       elig=eligible("b"))
        after = roster(("T1", "a", "2nd", 4_000_000), ("T1", "b", "2nd", 1_000_000))
        first = build(after, elig=eligible("b"), stored=before)
        second = build(after, elig=eligible("b"), stored=first)
        pd.testing.assert_frame_equal(first, second)

    def test_a_label_with_no_rule_and_no_memory_is_still_no_rule(self):
        other = self.stored(("T1", "z", "1st", 1.0))
        out = build(roster(("T1", "a", "2nd", 5_000_000)), stored=other)
        row = one(out, "a")
        assert row["action"] == ro.ACT_OTHER.format(label="2nd")
        assert pd.isna(row["contract_was"]) and pd.isna(row["salary_was"])

    def test_a_stored_row_with_no_memory_is_not_one(self):
        none_expected = self.stored(("T1", "a", None, None))
        out = build(roster(("T1", "a", "2nd", 5_000_000)), stored=none_expected)
        assert one(out, "a")["action"] == ro.ACT_OTHER.format(label="2nd")

    def test_a_stored_row_of_another_season_is_not_read(self):
        old = self.stored(("T1", "a", "1st", 5_000_000.0)).assign(season_id="2025-2026")
        assert one(build(roster(("T1", "a", "2nd", 5_000_000)), stored=old), "a")["action"] == \
            ro.ACT_OTHER.format(label="2nd")

    def test_a_label_with_a_rule_is_the_rules_and_is_the_memory_of_the_day(self):
        stale = self.stored(("T1", "a", "Minor", 1_000_000.0))
        out = build(roster(("T1", "a", "1st", 4_000_000)), stored=stale)
        row = one(out, "a")
        assert (row["contract_next"], row["action"]) == ("2nd", ro.ACT_SECOND)
        assert (row["contract_was"], row["salary_was"]) == ("1st", 4_000_000.0)

    def test_a_stored_row_gives_nothing_but_its_memory(self):
        kept = choices(("T1", "a", "keep"))
        before = build(roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "Minor", 1_000_000)),
                       made=kept, price=prices(a=7_500_000), elig=eligible("b"))
        scrambled = before.assign(decision="let_go", contract_next="2nd", salary_next=1.0, action="x")
        emptied = before.assign(decision=None, contract_next=None, salary_next=float("nan"), action="y")
        after = roster(("T1", "a", "X", 7_500_000), ("T1", "b", "2nd", 1_000_000))
        rows = [build(after, made=kept, price=prices(a=7_500_000), elig=eligible("b"), stored=s)
                for s in (before, scrambled, emptied)]
        pd.testing.assert_frame_equal(rows[0], rows[1])
        pd.testing.assert_frame_equal(rows[0], rows[2])

    @pytest.mark.parametrize("gap", ["choices", "window", "ledger", "eligibility"])
    def test_an_input_that_cannot_be_read_for_one_run_costs_that_days_row_only(self, gap):
        kept = choices(("T1", "a", "keep"))
        before = build(roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000),
                              ("T1", "c", "Minor", 1_000_000)),
                       made=kept, price=prices(a=7_500_000), elig=eligible("c"))
        after = roster(("T1", "a", "X", 7_500_000), ("T1", "b", "X", 2_000_000), ("T1", "c", "2nd", 1_000_000))
        full = dict(made=kept, price=prices(a=7_500_000), elig=eligible("c"), led=on_team(("T1", "b")))
        broken = dict(full)
        if gap == "choices":
            broken["made"] = no_choices()
        elif gap == "window":
            broken["win"] = window().iloc[0:0]
        elif gap == "ledger":
            broken["led"] = ledger()
        else:
            broken["elig"] = NO_LIST
        during = build(after, stored=before, **broken)
        assert (during["contract_was"].tolist(), during["salary_was"].tolist()) == \
            (before["contract_was"].tolist(), before["salary_was"].tolist())
        pd.testing.assert_frame_equal(build(after, stored=during, **full), build(after, stored=before, **full))

    @pytest.mark.parametrize("gap", ["choices", "window", "ledger", "eligibility"])
    def test_an_input_that_cannot_be_read_for_one_run_before_the_relabel_costs_nothing(self, gap):
        kept = choices(("T1", "a", "keep"))
        first = roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000),
                       ("T1", "c", "Minor", 1_000_000))
        after = roster(("T1", "a", "X", 7_500_000), ("T1", "b", "X", 2_000_000), ("T1", "c", "2nd", 1_000_000))
        full = dict(made=kept, price=prices(a=7_500_000), elig=eligible("c"), led=on_team(("T1", "b")))
        broken = dict(full)
        if gap == "choices":
            broken["made"] = no_choices()
        elif gap == "window":
            broken["win"] = window().iloc[0:0]
        elif gap == "ledger":
            broken["led"] = ledger()
        else:
            broken["elig"] = NO_LIST
        before = build(first, **full)
        during = build(first, stored=before, **broken)
        assert (during["contract_was"].tolist(), during["salary_was"].tolist()) == \
            (before["contract_was"].tolist(), before["salary_was"].tolist())
        pd.testing.assert_frame_equal(build(after, stored=during, **full), build(after, stored=before, **full))

    def test_a_kept_copy_on_first_says_expected_x_and_on_the_day_of_x_says_done(self):
        kept = choices(("T1", "a", "keep"))
        before = build(roster(("T1", "a", "FA", 2_000_000)), made=kept, price=prices(a=7_500_000))
        mistaken = build(roster(("T1", "a", "1st", 2_000_000)), made=kept, price=prices(a=7_500_000),
                         stored=before)
        row = one(mistaken, "a")
        assert (row["decision"], row["contract_next"], row["salary_next"]) == ("kept", "X", 7_500_000.0)
        assert row["action"] == ro.ACT_DIFFERS.format(expected="X", label="1st")
        assert (row["contract_was"], row["salary_was"]) == ("1st", 2_000_000.0)
        assert mistaken.attrs["choice_not_fa"] == 1
        corrected = build(roster(("T1", "a", "X", 7_500_000)), made=kept, price=prices(a=7_500_000),
                          stored=mistaken)
        assert (one(corrected, "a")["action"], corrected.attrs["choice_not_fa"]) == (ro.ACT_DONE, 1)

    def test_with_no_choice_stored_the_label_decides_a_first_is_a_first(self):
        before = build(roster(("T1", "a", "FA", 2_000_000)))
        out = build(roster(("T1", "a", "1st", 2_000_000)), stored=before)
        row = one(out, "a")
        assert (row["contract_next"], row["action"]) == ("2nd", ro.ACT_SECOND)
        assert out.attrs["choice_not_fa"] == 0

    def test_an_eligible_minor_that_leaves_the_list_for_one_run_and_comes_back_is_a_minor_again(self):
        day0 = build(roster(("T1", "a", "Minor", 1_000_000)), elig=eligible("a"))
        day1 = build(roster(("T1", "a", "2nd", 1_000_000)), elig=eligible("b"), stored=day0)
        assert one(day1, "a")["action"] == ro.ACT_DONE
        day2 = build(roster(("T1", "a", "2nd", 1_000_000)), elig=eligible("a"), stored=day1)
        row = one(day2, "a")
        assert (row["contract_next"], row["action"]) == ("Minor", ro.ACT_DIFFERS.format(expected="Minor",
                                                                                          label="2nd"))

    @pytest.mark.parametrize("was", ["1st", "Minor"])
    def test_a_stored_first_or_minor_with_no_salary_says_to_check_by_hand_not_that_no_price_is_listed(self, was):
        out = build(roster(("T1", "a", "2nd", 3_000_000)), elig=eligible("b"),
                    stored=self.stored(("T1", "a", was, None)))
        row = one(out, "a")
        assert row["action"] == ro.ACT_NO_SALARY and row["action"] != ro.ACT_NO_PRICE
        assert out.attrs["counts"]["no price"] == 0


class TestAnOpenWindow:
    def test_before_the_deadline_a_free_agent_has_no_decision(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), led=on_team(("T1", "a")), now=BEFORE)
        row = one(out, "a")
        assert (row["decision"], row["contract_next"], row["action"]) == (None, None, ro.ACT_OPEN)
        assert out.attrs["counts"]["window open"] == 1

    def test_with_no_window_row_the_window_counts_as_open(self):
        empty_window = window().iloc[0:0]
        out = build(roster(("T1", "a", "FA", 2_000_000)), win=empty_window)
        assert one(out, "a")["decision"] is None and one(out, "a")["action"] == ro.ACT_OPEN

    def test_the_table_never_says_a_choice_is_missing_while_it_is_open(self):
        out = build(roster(("T1", "a", "FA", 2_000_000), ("T1", "b", "FA", 2_000_000)),
                    led=on_team(("T1", "a")), now=BEFORE)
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
    RS = on_team(("T1", "a"))

    def test_no_choice_rows_at_all_says_so_and_sends_no_copy_to_the_pool(self):
        out = build(self.ROWS, led=self.RS, made=no_choices())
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
            out = build(self.ROWS, led=self.RS, made=made)
            assert one(out, "a")["action"] == ro.ACT_NO_CHOICES

    def test_the_other_labels_are_untouched(self):
        assert one(build(self.ROWS, led=self.RS, made=no_choices()), "c")["contract_next"] == "2nd"

    def test_one_keep_row_of_the_season_makes_the_rest_a_missed_choice(self):
        out = build(self.ROWS, led=self.RS, made=choices(("T1", "a", "keep")), price=prices(a=3_000_000))
        assert [one(out, s)["decision"] for s in ("a", "b")] == ["kept", "not_applicable"]
        assert out.attrs["counts"]["choices unread"] == 0

    def test_an_open_window_still_says_it_is_open(self):
        out = build(self.ROWS, led=self.RS, made=no_choices(), now=BEFORE)
        assert one(out, "a")["action"] == ro.ACT_OPEN


class TestACorrectedChoice:
    def test_the_stored_choice_decides_so_a_correction_carries(self):
        rows = roster(("T1", "a", "FA", 2_000_000))
        kept = build(rows, made=choices(("T1", "a", "keep")), price=prices(a=3_000_000))
        corrected = build(rows, made=choices(("T1", "a", "let_go")), price=prices(a=3_000_000))
        assert (one(kept, "a")["decision"], one(corrected, "a")["decision"]) == ("kept", "let_go")

    def test_a_choice_of_another_team_does_not_count(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), led=on_team(("T1", "z")),
                    made=choices(("T3", "a", "keep")))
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

    def test_a_ledger_before_the_deadline_makes_a_row_that_says_so_and_a_count(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), led=ledger(("T1", "a", "claim", "2026-09-01 09:00:00")))
        row = one(out, "a")
        assert (row["decision"], row["action"]) == (None, ro.ACT_UNREAD)
        assert out.attrs["counts"]["ledger unread"] == 1

    def test_a_minor_with_no_eligibility_list_says_to_check_by_hand(self):
        out = build(roster(("T1", "a", "Minor", 1_000_000)), elig=NO_LIST)
        assert one(out, "a")["action"] == ro.ACT_NO_LIST and out.attrs["counts"]["no minors list"] == 1

    def test_a_chosen_player_needs_no_roster_state(self):
        out = build(roster(("T1", "a", "FA", 2_000_000)), led=ledger(), made=choices(("T1", "a", "let_go")))
        assert one(out, "a")["decision"] == "let_go"


class TestTheFrame:
    def test_one_row_per_rostered_copy_in_the_registry_columns(self):
        rows = roster(("T1", "a", "1st", 1), ("T1", "b", "FA", 2), ("T2", "a", "Minor", 3))
        out = build(rows)
        assert list(out.columns) == ro.COLUMNS == [c["name"] for c in ec.load_registry()["fact_rollover_label"]["columns"]]
        assert len(out) == 3 and not out.duplicated(ro.KEY).any()

    def test_the_decision_is_for_free_agents_only(self):
        out = build(roster(("T1", "a", "1st", 1), ("T1", "b", "Minor", 2), ("T1", "c", "FA", 3)),
                    led=on_team(("T1", "z")))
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
    tables = {"fact_fantasy_teams": rows, "fact_roster_transactions": on_team(("T1", "b")),
              "dim_fantasy_teams": TEAMS, "dim_choice_window": window(),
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

    def test_a_roster_that_is_only_a_replay_writes_nothing_and_the_stored_rows_stay(self, monkeypatch, capsys):
        rows = roster(("T1", "c", "2nd", 4_000_000)).assign(roster_captured_at=pd.NaT)
        stored = pd.DataFrame({"season_id": [SEASON], "team_key": ["T1"], "scorer_id": ["c"],
                               "contract_was": ["1st"], "salary_was": [4_000_000.0]})
        s = store_of(monkeypatch, rows, fact_rollover_label=stored)
        assert step.main() == 0
        assert s.writes == []
        assert "replay" in capsys.readouterr().out
        pd.testing.assert_frame_equal(s.tables["fact_rollover_label"], stored)

    def test_a_roster_with_a_read_time_writes_as_before(self, monkeypatch):
        s = store_of(monkeypatch, roster(("T1", "c", "2nd", 4_000_000)))
        assert step.main() == 0
        assert s.writes == [("fact_rollover_label", 1)]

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

    def test_it_fails_on_a_missing_team_table_and_writes_nothing(self, monkeypatch):
        s = store_of(monkeypatch, roster(("T1", "a", "1st", 1)))
        del s.tables["dim_fantasy_teams"]
        with pytest.raises(RuntimeError, match="dim_fantasy_teams is missing"):
            step.main()
        assert s.writes == []

    def test_it_reads_neither_roster_state_nor_the_calendar(self, monkeypatch):
        s = store_of(monkeypatch, roster(("T1", "a", "1st", 1)))
        asked = []
        real = s.read_table
        monkeypatch.setattr(etl, "read_table", lambda name, columns=None: (asked.append(name), real(name))[1])
        assert step.main() == 0
        assert "fact_roster_state" not in asked and "dim_scoring_period" not in asked
        assert "fact_roster_transactions" in asked

    def test_a_missing_ledger_after_the_deadline_makes_rows_that_say_so(self, monkeypatch, capsys):
        s = store_of(monkeypatch, roster(("T1", "z", "FA", 2_000_000)))
        del s.tables["fact_roster_transactions"]
        assert step.main() == 0
        assert s.writes == [("fact_rollover_label", 1)]
        assert "'ledger unread': 1" in capsys.readouterr().out

    def test_it_reads_its_own_rows_so_a_relabelled_copy_keeps_its_expected_label(self, monkeypatch):
        rows = roster(("T1", "c", "2nd", 4_000_000))
        store_of(monkeypatch, rows, fact_rollover_label=pd.DataFrame({
            "season_id": [SEASON], "team_key": ["T1"], "scorer_id": ["c"], "contract_was": ["1st"],
            "salary_was": [4_000_000.0]}))
        row = one(step.build(rows, NOW), "c")
        assert (row["contract_next"], row["action"]) == ("2nd", ro.ACT_DONE)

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
