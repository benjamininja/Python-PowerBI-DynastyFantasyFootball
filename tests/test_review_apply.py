"""#789: the runs apply the decisions the review queue page wrote. Made-up rows
only. The parquet store in a temp folder, with the decisions passed in as a
frame (the database holds them in production); the transaction itself, the lock
and a withdrawal that races the stamp are in test_review_apply_pg.py.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pytest

import etl_helpers as etl
import etl_review_apply as apply

T1, T2, T3 = (pd.Timestamp(f"2026-12-{d} 11:17:00", tz="UTC") for d in (10, 11, 12))
RUN = pd.Timestamp("2026-12-26 09:00:00", tz="UTC")
KEYS = {apply.FUZZY: apply.FUZZY_KEY, apply.FANTRAX: apply.FANTRAX_KEY}


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.delenv("ETL_STORAGE", raising=False)
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    return tmp_path


def seed(name, rows):
    cols = [c["name"] for c in etl._table_entry(name)["columns"]]
    etl.write_table(name, pd.DataFrame(rows).reindex(columns=cols))


def stored(name):
    return etl.read_table(name).sort_values("created_at").reset_index(drop=True)


def decision(table, key, created, kind, gsis=None, pkey=None, withdrawn=False, did="d1"):
    return {"decision_id": did, "review_table": table,
            "row_key": json.dumps(dict(zip(KEYS[table], key))), "row_created_at": created,
            "decision": kind, "chosen_gsis_id": gsis, "chosen_player_key": pkey, "withdrawn": withdrawn}


def decisions(*rows):
    cols = ["decision_id", "review_table", "row_key", "row_created_at", "decision",
            "chosen_gsis_id", "chosen_player_key", "withdrawn"]
    return pd.DataFrame(list(rows), columns=cols)


def fuzzy(name, source="src1", best="pk1", score=80):
    return pd.DataFrame([{"new_name": name, "new_name_clean": name.lower(), "new_position": "WR",
                          "new_school": "Made Up U", "best_match_name": "made upp", "best_match_key": best,
                          "fuzzy_score": score, "action": "", "source": source}])


def fantrax(scorer, gsis=None, score=80):
    return pd.DataFrame([{"scorer_id": scorer, "player_name": f"Made Up {scorer}", "position_raw": "WR",
                          "nfl_team": "AAA", "is_rookie": False, "gsis_id": gsis, "player_key": None,
                          "match_method": "review", "match_score": score, "resolved_date": "2026-12-10",
                          "action": ""}])


@pytest.fixture
def fuzzy_store(store):
    seed("dim_rookie_prospect", [
        {"player_key": "pk1", "player_name": "Made Upp", "player_name_clean": "made upp",
         "position_raw": "WR", "fantasy_relevant": True, "school_raw": "Made Up U",
         "draft_year": 2027, "source": "seed", "added_date": "2026-12-01"},
        {"player_key": "pk2", "player_name": "Other One", "player_name_clean": "other one",
         "position_raw": "WR", "fantasy_relevant": True, "school_raw": "Made Up U",
         "draft_year": 2027, "source": "seed", "added_date": "2026-12-01"}])
    seed("dim_position", [{"position_raw": "WR", "position_detail": "Wide Receiver", "position_group": "WR",
                           "position_sort_order": 3, "side_of_ball": "Offense", "side_of_ball_sort_order": 1,
                           "fantasy_relevant": True}])
    seed("dim_school", [{"school_raw": "Made Up U", "school_canonical": "Made Up University",
                         "school_abbr": "MUU", "conference": "Test"}])
    return store


def run_fuzzy(rows, **kw):
    return apply.apply_fuzzy(decisions=decisions(*rows), now=RUN, out=lambda line: None, **kw)


class TestFuzzy:
    NAME = apply.FUZZY

    def file(self, name="A One", **kw):
        etl.file_queue(self.NAME, fuzzy(name, **kw), apply.FUZZY_KEY, now=T1)

    def test_same_player_links_the_name_and_stamps_the_row(self, fuzzy_store):
        self.file()
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player")])
        assert report["applied"] == 1 and report["refused"] == []
        alias = etl.read_table("dim_player_alias")
        assert alias.loc[0, ["name_clean", "position_raw", "player_key", "decision"]].tolist() == [
            "a one", "WR", "pk1", "match"]
        row = stored(self.NAME).iloc[0]
        assert (row.resolved_at, row.resolution) == (RUN, "applied:same_player")
        assert len(etl.read_table("dim_rookie_prospect")) == 2

    def test_another_candidate_links_to_the_chosen_prospect(self, fuzzy_store):
        self.file()
        run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "another_candidate", pkey="pk2")])
        assert etl.read_table("dim_player_alias").loc[0, "player_key"] == "pk2"
        assert stored(self.NAME).iloc[0].resolution == "applied:another_candidate"

    def test_new_player_adds_a_prospect_and_an_alias(self, fuzzy_store):
        self.file()
        run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "new_player")])
        prospects = etl.read_table("dim_rookie_prospect")
        added = prospects[~prospects["player_key"].isin(["pk1", "pk2"])].iloc[0]
        assert (added.player_name, added.position_group, added.school_canonical) == ("A One", "WR", "Made Up University")
        alias = etl.read_table("dim_player_alias").iloc[0]
        assert (alias.player_key, alias.decision) == (added.player_key, "new")

    def test_a_chosen_player_key_that_is_not_a_prospect_is_refused_and_the_row_stays_open(self, fuzzy_store):
        self.file()
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "another_candidate", pkey="nope")])
        assert report["applied"] == 0
        assert report["refused"] == [("A One|src1", "the chosen player_key is not in dim_rookie_prospect")]
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]
        assert not etl.table_exists("dim_player_alias")

    def test_a_row_with_no_best_match_key_is_refused(self, fuzzy_store):
        self.file(best=None)
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player")])
        assert report["refused"] == [("A One|src1", "no player_key to link to")]

    def test_a_withdrawn_decision_is_ignored(self, fuzzy_store):
        self.file()
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player", withdrawn=True)])
        assert report["applied"] == 0 and not etl.table_exists("dim_player_alias")
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]

    def test_not_sure_applies_nothing_and_leaves_the_row_open(self, fuzzy_store):
        self.file()
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "not_sure")])
        assert (report["applied"], report["not_sure"]) == (0, 1)
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]

    def test_a_second_run_applies_nothing_twice(self, fuzzy_store):
        self.file()
        rows = [decision(self.NAME, ("A One", "src1"), T1, "new_player")]
        run_fuzzy(rows)
        before = (etl.read_table("dim_rookie_prospect"), etl.read_table("dim_player_alias"), stored(self.NAME))
        report = run_fuzzy(rows)
        assert (report["applied"], report["closed"]) == (0, 0)
        for was, now in zip(before, (etl.read_table("dim_rookie_prospect"), etl.read_table("dim_player_alias"),
                                     stored(self.NAME))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_decision_made_before_the_guess_changed_is_never_applied_to_the_new_guess(self, fuzzy_store):
        self.file(best="pk1")
        etl.file_queue(self.NAME, fuzzy("A One", best="pk2"), apply.FUZZY_KEY, now=T2)
        old = decision(self.NAME, ("A One", "src1"), T1, "same_player")
        report = run_fuzzy([old])
        assert (report["applied"], report["closed"]) == (0, 1)
        got = stored(self.NAME)
        assert list(got["resolution"].fillna("")) == [etl.GUESS_CHANGED, ""]
        assert got.loc[1, "created_at"] == T2 and pd.isna(got.loc[1, "resolved_at"])
        assert not etl.table_exists("dim_player_alias")

    def test_a_decision_on_the_new_row_applies_to_the_new_guess(self, fuzzy_store):
        self.file(best="pk1")
        etl.file_queue(self.NAME, fuzzy("A One", best="pk2"), apply.FUZZY_KEY, now=T2)
        run_fuzzy([decision(self.NAME, ("A One", "src1"), T2, "same_player")])
        assert etl.read_table("dim_player_alias").loc[0, "player_key"] == "pk2"

    def test_a_decision_on_a_row_a_run_cleared_is_counted_and_not_applied(self, fuzzy_store):
        self.file()
        etl.file_queue(self.NAME, fuzzy("B Two"), apply.FUZZY_KEY, now=T2, within={"source": {"src1"}})
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player")])
        assert (report["applied"], report["closed"]) == (0, 1)
        assert not etl.table_exists("dim_player_alias")

    def test_the_counts_and_refusals_are_the_log(self, fuzzy_store):
        self.file()
        lines = []
        apply.apply_fuzzy(decisions=decisions(decision(self.NAME, ("A One", "src1"), T1, "another_candidate",
                                                       pkey="nope")), now=RUN, out=lines.append)
        assert lines == [
            "[review-apply] review_fuzzy_matches: applied 0, refused 1 (reasons in the step's log), "
            "not sure 0, decision on a closed row 0",
            "[review-apply]   refused A One|src1: the chosen player_key is not in dim_rookie_prospect"]

    def test_with_no_database_and_no_decisions_it_applies_nothing(self, fuzzy_store):
        lines = []
        assert apply.apply_fuzzy(out=lines.append) is None
        assert "ETL_STORAGE is not postgres" in lines[0]

    def test_without_decisions_the_seam_refuses_under_parquet(self, fuzzy_store):
        with pytest.raises(etl.StorageError):
            etl.apply_review(self.NAME, apply.plan_fuzzy, apply.FUZZY_READS)


@pytest.fixture
def fantrax_store(store):
    seed("dim_nfl_players", [{"gsis_id": g, "entry_year": 2020, "last_season": 2026} for g in ("G1", "G2", "G3")])
    seed("dim_fantrax_crosswalk", [
        {"scorer_id": "s1aaa", "gsis_id": None, "match_score": 0},
        {"scorer_id": "s2bbb", "gsis_id": None, "match_score": 0},
        {"scorer_id": "s3ccc", "gsis_id": "G2", "match_score": 100}])
    return store


def run_fantrax(rows):
    lines = []
    report = apply.apply_fantrax(decisions=decisions(*rows), now=RUN, out=lines.append)
    return report, lines


class TestFantrax:
    NAME = apply.FANTRAX

    def file(self, scorer="s1aaa", gsis="G1", score=80):
        etl.file_queue(self.NAME, fantrax(scorer, gsis, score), apply.FANTRAX_KEY, now=T1)

    def test_same_player_records_the_guess_as_an_override_and_stamps_the_row(self, fantrax_store):
        self.file()
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player", did="dec-1")])
        assert report["applied"] == 1
        over = etl.read_table("dim_fantrax_crosswalk_override").iloc[0]
        assert (over.scorer_id, over.gsis_id, over.origin, over.note) == ("s1aaa", "G1", "apply_script",
                                                                          "review decision dec-1")
        row = stored(self.NAME).iloc[0]
        assert (row.resolved_at, row.resolution) == (RUN, "applied:same_player")

    def test_another_candidate_records_the_chosen_id(self, fantrax_store):
        self.file()
        run_fantrax([decision(self.NAME, ("s1aaa",), T1, "another_candidate", gsis="G3")])
        assert etl.read_table("dim_fantrax_crosswalk_override").loc[0, "gsis_id"] == "G3"

    def test_new_player_records_new(self, fantrax_store):
        self.file(gsis=None)
        run_fantrax([decision(self.NAME, ("s1aaa",), T1, "new_player")])
        assert etl.read_table("dim_fantrax_crosswalk_override").loc[0, "gsis_id"] == "new"

    def test_an_id_another_scorer_holds_is_refused_and_the_row_stays_open(self, fantrax_store):
        self.file(gsis="G2")
        report, lines = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player")])
        assert report["applied"] == 0
        assert report["refused"] == [("s1aaa", "gsis_id G2 is already claimed by scorer_id s3ccc "
                                               "in dim_fantrax_crosswalk")]
        assert not etl.table_exists("dim_fantrax_crosswalk_override")
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]
        assert lines[0].startswith("[review-apply] review_fantrax_crosswalk: applied 0, refused 1 (reasons in the step's log)")

    def test_a_guess_with_no_gsis_id_and_an_id_not_in_the_registry_are_refused(self, fantrax_store):
        self.file(gsis=None)
        etl.file_queue(self.NAME, pd.concat([fantrax("s1aaa"), fantrax("s2bbb")]), apply.FANTRAX_KEY, now=T1)
        report, _ = run_fantrax([
            decision(self.NAME, ("s1aaa",), T1, "same_player", did="a"),
            decision(self.NAME, ("s2bbb",), T1, "another_candidate", gsis="G9", did="b")])
        assert report["refused"] == [("s1aaa", "no gsis_id to record"),
                                     ("s2bbb", "gsis_id G9 is not in dim_nfl_players and is not new")]

    def test_two_decisions_in_one_run_cannot_claim_one_id(self, fantrax_store):
        etl.file_queue(self.NAME, pd.concat([fantrax("s1aaa", "G1"), fantrax("s2bbb", "G1")]),
                       apply.FANTRAX_KEY, now=T1)
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player", did="a"),
                                 decision(self.NAME, ("s2bbb",), T1, "same_player", did="b")])
        assert report["applied"] == 1 and len(report["refused"]) == 1
        assert "already claimed by scorer_id s1aaa in dim_fantrax_crosswalk_override" in report["refused"][0][1]

    def test_an_existing_override_is_never_replaced(self, fantrax_store):
        seed("dim_fantrax_crosswalk_override", [{"scorer_id": "s1aaa", "gsis_id": "G3", "recorded_at": T1,
                                                 "origin": "form"}])
        self.file()
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player")])
        assert report["refused"] == [("s1aaa", "scorer_id s1aaa already has an override; tick replace to change it")]
        assert etl.read_table("dim_fantrax_crosswalk_override").loc[0, "gsis_id"] == "G3"

    def test_a_withdrawn_decision_is_ignored(self, fantrax_store):
        self.file()
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player", withdrawn=True)])
        assert report["applied"] == 0 and not etl.table_exists("dim_fantrax_crosswalk_override")

    def test_not_sure_leaves_the_row_open(self, fantrax_store):
        self.file()
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "not_sure")])
        assert (report["applied"], report["not_sure"]) == (0, 1)
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]

    def test_a_second_run_applies_nothing_twice(self, fantrax_store):
        self.file()
        rows = [decision(self.NAME, ("s1aaa",), T1, "same_player")]
        run_fantrax(rows)
        before = (etl.read_table("dim_fantrax_crosswalk_override"), stored(self.NAME))
        report, _ = run_fantrax(rows)
        assert (report["applied"], report["closed"], report["refused"]) == (0, 0, [])
        pd.testing.assert_frame_equal(before[0], etl.read_table("dim_fantrax_crosswalk_override"))
        pd.testing.assert_frame_equal(before[1], stored(self.NAME))

    def test_a_decision_made_before_the_guess_changed_is_never_applied_to_the_new_guess(self, fantrax_store):
        self.file(gsis="G1")
        etl.file_queue(self.NAME, fantrax("s1aaa", "G3"), apply.FANTRAX_KEY, now=T2)
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player")])
        assert (report["applied"], report["closed"]) == (0, 1)
        got = stored(self.NAME)
        assert list(got["resolution"].fillna("")) == [etl.GUESS_CHANGED, ""]
        assert not etl.table_exists("dim_fantrax_crosswalk_override")
