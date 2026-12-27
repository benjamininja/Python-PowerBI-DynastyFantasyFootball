"""The rules that turn two saved rosters into moves (#551, brief 2): notebooks/etl_roster_diff.py."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

import etl_roster_diff as rd

DAY1 = "2026-12-26T12:00:00Z"
DAY2 = "2026-12-27T12:00:00Z"
DAY3 = "2026-12-28T12:00:00Z"
GUARANTEED = frozenset({"1st", "2nd", "Tag"})
EAST, WEST = "East", "West"


def capture(at, *places, season="2026-2027"):
    """One capture. A place is (conference, scorer_id, team_key, contract_id, salary, pool_status);
    team_key None is free agency."""
    rows = [{"captured_at": pd.Timestamp(at), "capture_date": pd.Timestamp(at).date(),
             "season_id": season, "conference": conf, "scorer_id": sid, "team_key": team,
             "roster_slot": "Active" if team else None, "salary": salary, "contract_id": contract,
             "pool_status": status}
            for conf, sid, team, contract, salary, status in places]
    return pd.DataFrame(rows, columns=rd.CAPTURE_COLS)


def on(conf, sid, team, contract="1st", salary=10.0):
    return (conf, sid, team, contract, salary, "T")


def free(conf, sid, status="FA"):
    return (conf, sid, None, None, None, status)


def diff(before, after):
    return rd.diff_captures(before, after, GUARANTEED)


def rows_of(result, event_type):
    moves = result.moves
    return moves[moves["event_type"] == event_type]


def test_a_claim():
    before = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2"))
    after = capture(DAY2, on(EAST, "p1", "E1"), on(EAST, "p2", "E2", "FA", 1.0))
    res = diff(before, after)
    assert list(res.moves["event_type"]) == ["claim"]
    claim = res.moves.iloc[0]
    assert (claim.team_key, claim.scorer_id, claim.conference) == ("E2", "p2", EAST)
    assert (claim.contract_id, claim.contract_value) == ("FA", 1.0)
    assert claim.source == "diff" and claim.transaction_id.startswith("diff:")
    assert pd.isna(claim.claim_method) and pd.isna(claim.claim_bid) and pd.isna(claim.mark)
    assert claim.capture_from == pd.Timestamp(DAY1) and claim.capture_to == pd.Timestamp(DAY2)
    assert not claim.unsettled and pd.isna(claim.paired_with)
    assert res.counts["claim"] == 1 and res.counts["held"] == 0


def test_a_drop():
    before = capture(DAY1, on(EAST, "p1", "E1", "2nd", 14.0))
    after = capture(DAY2, free(EAST, "p1"))
    res = diff(before, after)
    assert list(res.moves["event_type"]) == ["drop"]
    drop = res.moves.iloc[0]
    assert (drop.team_key, drop.scorer_id) == ("E1", "p1")
    assert (drop.contract_id, drop.contract_value) == ("2nd", 14.0)
    assert drop.contract_source == "roster_state"
    assert drop.capture_from == pd.Timestamp(DAY1) and drop.capture_to == pd.Timestamp(DAY2)
    assert not drop.unsettled and pd.isna(drop.mark)
    assert res.settled.set_index("scorer_id").loc["p1", "team_key"] is None


def test_a_claim_with_its_drop():
    before = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2"))
    after = capture(DAY2, free(EAST, "p1"), on(EAST, "p2", "E1", "FA", 1.0))
    res = diff(before, after)
    claim, drop = rows_of(res, "claim").iloc[0], rows_of(res, "drop").iloc[0]
    assert claim.paired_with == drop.transaction_id
    assert drop.paired_with == claim.transaction_id
    assert claim.transaction_id != drop.transaction_id
    assert res.counts["paired"] == 1


def test_two_claims_and_one_drop_are_not_paired():
    before = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2"), free(EAST, "p3"))
    after = capture(DAY2, free(EAST, "p1"), on(EAST, "p2", "E1", "FA", 1.0),
                    on(EAST, "p3", "E1", "FA", 1.0))
    res = diff(before, after)
    assert sorted(res.moves["event_type"]) == ["claim", "claim", "drop"]
    assert res.moves["paired_with"].isna().all()
    assert res.counts["paired"] == 0


def test_a_two_way_trade():
    before = capture(DAY1, on(EAST, "p1", "E1", "3rd", 5.0), on(EAST, "p2", "E2", "X", 7.0))
    after = capture(DAY2, on(EAST, "p1", "E2", "3rd", 5.0), on(EAST, "p2", "E1", "X", 7.0))
    res = diff(before, after)
    assert res.counts["trade"] == 2 and res.counts["claim"] == 0 and res.counts["drop"] == 0
    assert len(res.moves) == 4
    for sid, left, joined in (("p1", "E1", "E2"), ("p2", "E2", "E1")):
        legs = res.moves[res.moves["scorer_id"] == sid].set_index("event_type")
        assert legs.loc["trade_away", "team_key"] == left
        assert legs.loc["trade", "team_key"] == joined
        assert legs["transaction_id"].nunique() == 1
        assert (legs["mark"] == "inferred").all()
        assert not legs["unsettled"].any()
    assert res.moves["transaction_id"].nunique() == 2


def test_a_trade_for_picks_only_is_one_way():
    before = capture(DAY1, on(EAST, "p1", "E1", "3rd", 5.0), on(EAST, "p2", "E2", "3rd", 6.0))
    after = capture(DAY2, on(EAST, "p1", "E2", "3rd", 5.0), on(EAST, "p2", "E2", "3rd", 6.0))
    res = diff(before, after)
    assert sorted(res.moves["event_type"]) == ["trade", "trade_away"]
    assert set(res.moves["scorer_id"]) == {"p1"}
    assert (res.moves["mark"] == "inferred").all()
    assert res.counts["trade"] == 1


def test_a_trade_on_a_guaranteed_contract_is_unsettled():
    before = capture(DAY1, on(EAST, "p1", "E1", "1st", 12.0), on(EAST, "p2", "E1", "3rd", 4.0))
    after = capture(DAY2, on(EAST, "p1", "E2", "1st", 12.0), on(EAST, "p2", "E2", "3rd", 4.0))
    res = diff(before, after)
    guaranteed = res.moves[res.moves["scorer_id"] == "p1"]
    other = res.moves[res.moves["scorer_id"] == "p2"]
    assert guaranteed["unsettled"].all() and len(guaranteed) == 2
    assert not other["unsettled"].any()
    assert res.counts["unsettled"] == 1


def test_the_guaranteed_list_comes_from_dim_contract():
    contracts = pd.DataFrame({"contract_id": ["Minor", "1st", "3rd", "Tag"],
                              "guaranteed": [False, True, False, True]})
    assert rd.guaranteed_contract_ids(contracts) == frozenset({"1st", "Tag"})
    before = capture(DAY1, on(EAST, "p1", "E1", "Tag", 9.0))
    after = capture(DAY2, on(EAST, "p1", "E2", "Tag", 9.0))
    res = rd.diff_captures(before, after, rd.guaranteed_contract_ids(contracts))
    assert res.moves["unsettled"].all()


def test_a_drop_another_team_claims_before_the_next_capture_reads_as_an_inferred_trade():
    before = capture(DAY1, on(EAST, "p1", "E1", "1st", 12.0))
    after = capture(DAY2, on(EAST, "p1", "E3", "FA", 1.0))
    res = diff(before, after)
    assert sorted(res.moves["event_type"]) == ["trade", "trade_away"]
    legs = res.moves.set_index("event_type")
    assert (legs.loc["trade_away", "team_key"], legs.loc["trade", "team_key"]) == ("E1", "E3")
    assert (legs["mark"] == "inferred").all()
    assert (legs["contract_id"] == "1st").all() and (legs["contract_value"] == 12.0).all()
    assert legs["unsettled"].all()


def test_on_no_roster_and_fa_is_a_drop():
    before = capture(DAY1, on(EAST, "p1", "E1"))
    after = capture(DAY2, free(EAST, "p1", "FA"))
    res = diff(before, after)
    assert list(res.moves["event_type"]) == ["drop"]
    assert res.held.empty and res.counts["held"] == 0


def test_on_no_roster_and_t_is_held_then_settled_as_a_drop():
    first = capture(DAY1, on(EAST, "p1", "E1", "2nd", 8.0))
    second = capture(DAY2, free(EAST, "p1", "T"))
    res = diff(first, second)
    assert res.moves.empty
    assert res.counts["held"] == 1 and list(res.held["scorer_id"]) == ["p1"]
    kept = res.settled.set_index("scorer_id").loc["p1"]
    assert kept.team_key == "E1" and kept.captured_at == pd.Timestamp(DAY1)

    third = capture(DAY3, free(EAST, "p1", "FA"))
    nxt = diff(res.settled, third)
    drop = nxt.moves.iloc[0]
    assert list(nxt.moves["event_type"]) == ["drop"]
    assert (drop.team_key, drop.contract_id, drop.contract_value) == ("E1", "2nd", 8.0)
    assert drop.capture_from == pd.Timestamp(DAY1) and drop.capture_to == pd.Timestamp(DAY3)


def test_on_no_roster_and_t_is_held_then_settled_as_a_claim():
    first = capture(DAY1, free(EAST, "p2"))
    second = capture(DAY2, free(EAST, "p2", "T"))
    res = diff(first, second)
    assert res.moves.empty and res.counts["held"] == 1
    assert res.settled.set_index("scorer_id").loc["p2", "captured_at"] == pd.Timestamp(DAY1)

    third = capture(DAY3, on(EAST, "p2", "E2", "FA", 1.0))
    nxt = diff(res.settled, third)
    assert list(nxt.moves["event_type"]) == ["claim"]
    claim = nxt.moves.iloc[0]
    assert (claim.team_key, claim.contract_id) == ("E2", "FA")
    assert claim.capture_from == pd.Timestamp(DAY1)


def test_the_same_player_moving_in_the_other_conference_only():
    before = capture(DAY1, on(EAST, "p1", "E1"), on(WEST, "p1", "W1"))
    after = capture(DAY2, on(EAST, "p1", "E1"), free(WEST, "p1"))
    res = diff(before, after)
    assert list(res.moves["event_type"]) == ["drop"]
    assert (res.moves.iloc[0].conference, res.moves.iloc[0].team_key) == (WEST, "W1")
    settled = res.settled.set_index("conference")
    assert settled.loc[EAST, "team_key"] == "E1"


def test_an_unchanged_day():
    before = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2"), on(WEST, "p3", "W1"))
    after = capture(DAY2, on(EAST, "p1", "E1"), free(EAST, "p2"), on(WEST, "p3", "W1"))
    res = diff(before, after)
    assert res.moves.empty and res.held.empty
    assert list(res.moves.columns) == rd.MOVE_COLS
    assert {k: res.counts[k] for k in ("claim", "drop", "trade", "held", "missing")} == {
        "claim": 0, "drop": 0, "trade": 0, "held": 0, "missing": 0}
    assert (res.settled["captured_at"] == pd.Timestamp(DAY2)).all()


def test_a_repeat_run_gives_the_same_ids():
    before = capture(DAY1, on(EAST, "p1", "E1"), on(EAST, "p2", "E2"), free(EAST, "p3"),
                     on(WEST, "p4", "W1"))
    after = capture(DAY2, on(EAST, "p1", "E2"), on(EAST, "p2", "E2"), on(EAST, "p3", "E1", "FA", 1.0),
                    free(WEST, "p4"))
    one = diff(before, after)
    two = diff(before, after)
    shuffled = diff(before.sample(frac=1, random_state=1), after.sample(frac=1, random_state=2))
    pd.testing.assert_frame_equal(one.moves, two.moves)
    pd.testing.assert_frame_equal(one.moves, shuffled.moves)
    assert not one.moves["transaction_id"].is_unique   # a trade holds two rows under one id
    assert one.moves["transaction_id"].nunique() == 3
    later = diff(before, capture(DAY3, on(EAST, "p1", "E2"), on(EAST, "p2", "E2"),
                                 on(EAST, "p3", "E1", "FA", 1.0), free(WEST, "p4")))
    assert set(later.moves["transaction_id"]).isdisjoint(one.moves["transaction_id"])


def test_a_first_capture_seeds_the_places_and_writes_no_move():
    res = diff(capture(DAY1), capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2", "T")))
    assert res.moves.empty
    assert res.counts["seeded"] == 1 and res.counts["held"] == 1
    assert list(res.settled["scorer_id"]) == ["p1"]


def test_a_player_with_no_settled_row_stood_in_free_agency():
    before = capture(DAY1, on(EAST, "p1", "E1"))
    after = capture(DAY2, on(EAST, "p1", "E1"), on(EAST, "p9", "E4", "FA", 1.0))
    res = diff(before, after)
    assert list(res.moves["event_type"]) == ["claim"]
    assert res.moves.iloc[0].capture_from == pd.Timestamp(DAY1)


def test_a_rostered_player_missing_from_the_capture_is_carried_forward():
    before = capture(DAY1, on(EAST, "p1", "E1"), on(EAST, "p2", "E1"))
    after = capture(DAY2, on(EAST, "p1", "E1"))
    res = diff(before, after)
    assert res.moves.empty and res.counts["missing"] == 1
    assert res.settled.set_index("scorer_id").loc["p2", "team_key"] == "E1"


def test_a_repeated_key_or_missing_column_is_named_without_a_row_value():
    twice = capture(DAY2, on(EAST, "p1", "E1"), on(EAST, "p1", "E2"))
    with pytest.raises(ValueError, match=r"capture holds 1 repeated"):
        diff(capture(DAY1, on(EAST, "p1", "E1")), twice)
    with pytest.raises(ValueError, match=r"capture lacks column\(s\) \['pool_status'\]"):
        diff(capture(DAY1, on(EAST, "p1", "E1")),
             capture(DAY2, on(EAST, "p1", "E1")).drop(columns="pool_status"))


def test_the_id_changes_with_the_instant_the_team_the_player_and_the_direction():
    base = rd.move_id(DAY2, "E1", "p1", "drop")
    assert base == rd.move_id(pd.Timestamp(DAY2), "E1", "p1", "drop")
    others = {rd.move_id(DAY3, "E1", "p1", "drop"), rd.move_id(DAY2, "E2", "p1", "drop"),
              rd.move_id(DAY2, "E1", "p2", "drop"), rd.move_id(DAY2, "E1", "p1", "claim")}
    assert base not in others and len(others) == 4


DAY4 = "2026-12-29T12:00:00Z"


def test_a_claim_of_a_player_dropped_earlier_lies_between_the_two_captures_before_it():
    one = diff(capture(DAY1), capture(DAY1, on(EAST, "p1", "E1"), on(EAST, "p9", "E9")))
    two = diff(one.settled, capture(DAY2, free(EAST, "p1"), on(EAST, "p9", "E9")))
    assert list(two.moves["event_type"]) == ["drop"]
    three = diff(two.settled, capture(DAY3, on(EAST, "p9", "E9")))
    assert three.moves.empty
    four = diff(three.settled, capture(DAY4, on(EAST, "p1", "E2", "FA", 1.0), on(EAST, "p9", "E9")))
    claim = four.moves.iloc[0]
    assert claim.event_type == "claim" and claim.team_key == "E2"
    assert claim.capture_from == pd.Timestamp(DAY3) and claim.capture_to == pd.Timestamp(DAY4)


def test_a_claim_and_a_drop_in_different_intervals_are_not_paired():
    one = diff(capture(DAY1), capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2")))
    two = diff(one.settled, capture(DAY2, free(EAST, "p1", "T"), free(EAST, "p2")))
    assert two.moves.empty and two.counts["held"] == 1
    three = diff(two.settled, capture(DAY3, free(EAST, "p1"), on(EAST, "p2", "E1", "FA", 1.0)))
    drop, claim = rows_of(three, "drop").iloc[0], rows_of(three, "claim").iloc[0]
    assert drop.capture_from == pd.Timestamp(DAY1) and claim.capture_from == pd.Timestamp(DAY2)
    assert pd.isna(drop.paired_with) and pd.isna(claim.paired_with)
    assert three.counts["paired"] == 0


def test_a_claim_of_one_team_and_a_drop_of_another_are_not_paired():
    before = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2"))
    after = capture(DAY2, free(EAST, "p1"), on(EAST, "p2", "E2", "FA", 1.0))
    res = diff(before, after)
    assert sorted(res.moves["event_type"]) == ["claim", "drop"]
    assert res.moves["paired_with"].isna().all() and res.counts["paired"] == 0


def test_on_a_team_then_held_then_on_another_team_is_a_trade_from_the_first():
    one = diff(capture(DAY1), capture(DAY1, on(EAST, "p1", "E1", "2nd", 8.0)))
    two = diff(one.settled, capture(DAY2, free(EAST, "p1", "T")))
    assert two.moves.empty
    three = diff(two.settled, capture(DAY3, on(EAST, "p1", "E2", "FA", 1.0)))
    legs = three.moves.set_index("event_type")
    assert (legs.loc["trade_away", "team_key"], legs.loc["trade", "team_key"]) == ("E1", "E2")
    assert (legs["contract_id"] == "2nd").all() and legs["unsettled"].all()
    assert (legs["capture_from"] == pd.Timestamp(DAY1)).all()


@pytest.mark.parametrize("nothing", [None, float("nan"), pd.NA, "", "  "])
def test_an_empty_team_key_reads_the_same_whatever_its_null(nothing):
    before = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2"))
    after = capture(DAY2, free(EAST, "p1"), on(EAST, "p2", "E2", "FA", 1.0))
    expected = diff(before, after)
    before["team_key"] = before["team_key"].astype(object).where(before["team_key"].notna(), nothing)
    after["team_key"] = after["team_key"].astype(object).where(after["team_key"].notna(), nothing)
    pd.testing.assert_frame_equal(diff(before, after).moves, expected.moves)


def test_a_capture_with_no_rows_a_second_instant_or_an_earlier_one_is_refused():
    before = capture(DAY1, on(EAST, "p1", "E1"))
    with pytest.raises(ValueError, match="capture holds no rows"):
        diff(before, capture(DAY2))
    mixed = pd.concat([capture(DAY2, on(EAST, "p1", "E1")), capture(DAY3, on(EAST, "p2", "E1"))])
    with pytest.raises(ValueError, match="capture holds 2 distinct captured_at instants"):
        diff(before, mixed)
    with pytest.raises(ValueError, match="capture is earlier than the newest instant settled holds"):
        diff(capture(DAY2, on(EAST, "p1", "E1")), capture(DAY1, on(EAST, "p1", "E2")))


def test_the_raw_capture_of_a_held_player_is_not_a_settled_place():
    raw = capture(DAY1, on(EAST, "p1", "E1"), free(EAST, "p2", "T"))
    with pytest.raises(ValueError, match=r"settled holds 1 row\(s\) with no team and a pool status other than FA"):
        diff(raw, capture(DAY2, on(EAST, "p1", "E1"), free(EAST, "p2")))


def test_the_moves_replayed_through_the_cap_replay_leave_the_roster_the_capture_shows():
    from etl_cap import open_stints

    days = [capture(DAY1, on(EAST, "p1", "E1"), on(EAST, "p2", "E2"), on(EAST, "p3", "E1"),
                    free(EAST, "p4")),
            capture(DAY2, free(EAST, "p1"), on(EAST, "p2", "E1"), on(EAST, "p3", "E1"),
                    on(EAST, "p4", "E2", "FA", 1.0)),
            capture(DAY3, on(EAST, "p1", "E2", "FA", 1.0), on(EAST, "p2", "E1"), free(EAST, "p3"),
                    on(EAST, "p4", "E2", "FA", 1.0))]
    seeded = diff(capture(DAY1), days[0])
    ledger = pd.DataFrame({"event_type": "startup_draft", "team_key": seeded.settled["team_key"],
                           "scorer_id": seeded.settled["scorer_id"]}).dropna(subset=["team_key"])
    places = seeded.settled
    for day in days[1:]:
        res = diff(places, day)
        places = res.settled
        ledger = pd.concat([ledger, res.moves[["event_type", "team_key", "scorer_id"]]], ignore_index=True)
    ledger["event_seq"] = range(len(ledger))
    stints = open_stints(ledger)
    on_roster = places[places["team_key"].notna()]
    assert set(zip(stints["team_key"], stints["scorer_id"])) == set(zip(on_roster["team_key"],
                                                                         on_roster["scorer_id"]))


NEXT_SEASON = "2027-2028"


def test_a_drop_from_one_season_to_the_next_is_unsettled():
    before = capture(DAY1, on(EAST, "p1", "E1", "3rd", 5.0))
    after = capture(DAY2, free(EAST, "p1"), season=NEXT_SEASON)
    res = diff(before, after)
    drop = res.moves.iloc[0]
    assert drop.event_type == "drop" and drop.unsettled
    assert res.counts["unsettled"] == 1 and res.counts["unsettled_season"] == 1
    assert res.counts["unsettled_guaranteed"] == 0


def test_a_trade_from_one_season_to_the_next_is_unsettled():
    before = capture(DAY1, on(EAST, "p1", "E1", "3rd", 5.0), on(EAST, "p2", "E1", "1st", 9.0))
    after = capture(DAY2, on(EAST, "p1", "E2", "3rd", 5.0), on(EAST, "p2", "E2", "1st", 9.0),
                    season=NEXT_SEASON)
    res = diff(before, after)
    assert res.moves["unsettled"].all() and len(res.moves) == 4
    assert res.counts["unsettled"] == 2
    assert res.counts["unsettled_season"] == 2 and res.counts["unsettled_guaranteed"] == 1


def test_a_claim_from_one_season_to_the_next_is_not_marked():
    before = capture(DAY1, free(EAST, "p1"), on(EAST, "p9", "E9"))
    after = capture(DAY2, on(EAST, "p1", "E2", "FA", 1.0), on(EAST, "p9", "E9"), season=NEXT_SEASON)
    res = diff(before, after)
    assert list(res.moves["event_type"]) == ["claim"]
    assert not res.moves.iloc[0].unsettled
    assert res.counts["unsettled"] == 0 and res.counts["unsettled_season"] == 0


def test_settled_holding_a_conference_the_capture_lacks_is_refused():
    before = capture(DAY1, on(EAST, "p1", "E1"), on(WEST, "p2", "W1"))
    after = capture(DAY2, on(EAST, "p1", "E1"))
    with pytest.raises(ValueError, match="1 only in settled, 0 only in capture"):
        diff(before, after)


def test_a_capture_holding_a_conference_settled_lacks_is_refused():
    before = capture(DAY1, on(EAST, "p1", "E1"))
    after = capture(DAY2, on(EAST, "p1", "E1"), on(WEST, "p2", "W1"))
    with pytest.raises(ValueError, match="0 only in settled, 1 only in capture"):
        diff(before, after)
