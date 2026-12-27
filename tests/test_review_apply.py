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

import etl_checks
import etl_helpers as etl
import etl_review_apply as apply

sys.path.insert(0, str(REPO / "scripts"))
import run_pipeline as rp  # noqa: E402

T1, T2, T3 = (pd.Timestamp(f"2026-12-{d} 11:17:00", tz="UTC") for d in (10, 11, 12))
RUN = pd.Timestamp("2026-12-26 09:00:00", tz="UTC")
KEYS = {apply.FUZZY: apply.FUZZY_KEY, apply.FANTRAX: apply.FANTRAX_KEY, apply.DYNASTY: apply.DYNASTY_KEY}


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
        assert report["refused"] == [apply.REASON_NOT_PROSPECT]
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]
        assert not etl.table_exists("dim_player_alias")

    def test_a_row_with_no_best_match_key_is_refused(self, fuzzy_store):
        self.file(best=None)
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player")])
        assert report["refused"] == [apply.REASON_NO_KEY]

    def test_a_best_match_that_is_no_prospect_any_more_is_refused(self, fuzzy_store):
        self.file(best="gone")
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player")])
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_GUESS_GONE]
        assert not etl.table_exists("dim_player_alias")

    def test_a_new_player_whose_clean_name_is_a_prospect_already_is_refused(self, fuzzy_store):
        etl.file_queue(self.NAME, pd.concat([fuzzy("Made Upp"), fuzzy("Other One", source="src2")]),
                       apply.FUZZY_KEY, now=T1)
        report = run_fuzzy([decision(self.NAME, ("Made Upp", "src1"), T1, "new_player", did="a"),
                            decision(self.NAME, ("Other One", "src2"), T1, "new_player", did="b")])
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_NAME_TAKEN] * 2
        assert len(etl.read_table("dim_rookie_prospect")) == 2 and not etl.table_exists("dim_player_alias")
        assert stored(self.NAME)["resolved_at"].isna().all()

    def test_a_prospect_name_is_taken_in_any_position_and_by_its_clean_name(self, fuzzy_store):
        row = fuzzy("MADE UPP Jr.").assign(new_position="RB", new_name_clean="made upp")
        etl.file_queue(self.NAME, row, apply.FUZZY_KEY, now=T1)
        report = run_fuzzy([decision(self.NAME, ("MADE UPP Jr.", "src1"), T1, "new_player")])
        assert report["refused"] == [apply.REASON_NAME_TAKEN]

    def two_rows_of_one_rookie(self, school_b="", school_d="Made Up U"):
        b = fuzzy("New Rookie", source="src1").assign(new_school=school_b)
        d = fuzzy("New Rookie", source="src2").assign(new_school=school_d)
        etl.file_queue(self.NAME, pd.concat([b, d]), apply.FUZZY_KEY, now=T1)
        return [decision(self.NAME, ("New Rookie", "src1"), T1, "new_player", did="a"),
                decision(self.NAME, ("New Rookie", "src2"), T1, "new_player", did="b")]

    def test_of_two_new_player_rows_of_one_run_the_one_naming_a_school_makes_the_prospect(self, fuzzy_store):
        report = run_fuzzy(self.two_rows_of_one_rookie())
        assert (report["applied"], report["refused"]) == (1, [apply.REASON_NAME_TAKEN])
        prospects = etl.read_table("dim_rookie_prospect")
        added = prospects[~prospects["player_key"].isin(["pk1", "pk2"])]
        assert len(added) == 1 and added.iloc[0].school_raw == "Made Up U"
        got = stored(self.NAME).set_index("source")
        assert pd.isna(got.loc["src1", "resolved_at"]) and got.loc["src2", "resolution"] == "applied:new_player"

    def test_two_new_player_rows_naming_two_schools_are_both_refused(self, fuzzy_store):
        report = run_fuzzy(self.two_rows_of_one_rookie(school_b="School A", school_d="School B"))
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_CONFLICT] * 2
        assert len(etl.read_table("dim_rookie_prospect")) == 2

    def test_two_new_player_rows_that_give_one_key_make_one_prospect(self, fuzzy_store):
        report = run_fuzzy(self.two_rows_of_one_rookie(school_b="", school_d=""))
        assert (report["applied"], report["refused"]) == (2, [])
        assert len(etl.read_table("dim_rookie_prospect")) == 3

    def test_two_decisions_that_lead_to_the_same_player_are_both_applied(self, fuzzy_store):
        etl.file_queue(self.NAME, pd.concat([fuzzy("A One", source="src1"), fuzzy("A One", source="src2")]),
                       apply.FUZZY_KEY, now=T1)
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player", did="a"),
                            decision(self.NAME, ("A One", "src2"), T1, "another_candidate", pkey="pk1", did="b")])
        assert (report["applied"], report["refused"]) == (2, [])
        assert len(etl.read_table("dim_player_alias")) == 1

    def test_two_decisions_that_give_one_name_two_players_are_both_refused(self, fuzzy_store):
        etl.file_queue(self.NAME, pd.concat([fuzzy("A One", source="src1"), fuzzy("A One", source="src2")]),
                       apply.FUZZY_KEY, now=T1)
        report = run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player", did="a"),
                            decision(self.NAME, ("A One", "src2"), T1, "another_candidate", pkey="pk2", did="b")])
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_CONFLICT] * 2
        assert not etl.table_exists("dim_player_alias") and stored(self.NAME)["resolved_at"].isna().all()

    def test_a_later_decision_replaces_a_stored_alias(self, fuzzy_store):
        self.file()
        run_fuzzy([decision(self.NAME, ("A One", "src1"), T1, "same_player")])
        etl.file_queue(self.NAME, fuzzy("A One", best="pk2"), apply.FUZZY_KEY, now=T2)
        run_fuzzy([decision(self.NAME, ("A One", "src1"), T2, "another_candidate", pkey="pk2")])
        assert etl.read_table("dim_player_alias").loc[0, "player_key"] == "pk2"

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
            "[review-apply] review_fuzzy_matches: applied 0, refused 1 (reasons in the run log), "
            "not sure 0, decision on a closed row 0",
            "[review-apply] review_fuzzy_matches: 1 refused: the chosen player_key is not in dim_rookie_prospect"]
        assert not any(value in line for line in lines for value in ("A One", "src1", "nope"))

    def test_each_kind_of_reason_is_one_line_with_its_count(self):
        lines = apply.report_lines(self.NAME, {"applied": 2, "refused": [apply.REASON_NO_KEY, apply.REASON_CONFLICT,
                                                                         apply.REASON_CONFLICT],
                                               "not_sure": 1, "closed": 3})
        assert lines[1:] == [f"[review-apply] review_fuzzy_matches: 2 refused: {apply.REASON_CONFLICT}",
                             f"[review-apply] review_fuzzy_matches: 1 refused: {apply.REASON_NO_KEY}"]
        assert apply.report_lines(self.NAME, apply.blank_report()) == [
            "[review-apply] review_fuzzy_matches: applied 0, refused 0, not sure 0, decision on a closed row 0"]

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
        assert report["refused"] == ["the gsis_id is already claimed by another scorer_id in dim_fantrax_crosswalk"]
        assert not etl.table_exists("dim_fantrax_crosswalk_override")
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]
        assert lines[0].startswith("[review-apply] review_fantrax_crosswalk: applied 0, refused 1 (reasons in the run log)")
        assert not any(value in line for line in lines for value in ("G2", "s1aaa", "s3ccc"))

    def test_a_guess_with_no_gsis_id_and_an_id_not_in_the_registry_are_refused(self, fantrax_store):
        self.file(gsis=None)
        etl.file_queue(self.NAME, pd.concat([fantrax("s1aaa"), fantrax("s2bbb")]), apply.FANTRAX_KEY, now=T1)
        report, _ = run_fantrax([
            decision(self.NAME, ("s1aaa",), T1, "same_player", did="a"),
            decision(self.NAME, ("s2bbb",), T1, "another_candidate", gsis="G9", did="b")])
        assert report["refused"] == ["no gsis_id to record", "the gsis_id is not in dim_nfl_players and is not new"]

    def test_two_decisions_in_one_run_cannot_claim_one_id(self, fantrax_store):
        etl.file_queue(self.NAME, pd.concat([fantrax("s1aaa", "G1"), fantrax("s2bbb", "G1")]),
                       apply.FANTRAX_KEY, now=T1)
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player", did="a"),
                                 decision(self.NAME, ("s2bbb",), T1, "same_player", did="b")])
        assert report["applied"] == 1 and len(report["refused"]) == 1
        assert report["refused"] == ["the gsis_id is already claimed by another scorer_id in "
                                     "dim_fantrax_crosswalk_override"]

    def test_an_existing_override_is_never_replaced(self, fantrax_store):
        seed("dim_fantrax_crosswalk_override", [{"scorer_id": "s1aaa", "gsis_id": "G3", "recorded_at": T1,
                                                 "origin": "form"}])
        self.file()
        report, _ = run_fantrax([decision(self.NAME, ("s1aaa",), T1, "same_player")])
        assert report["refused"] == ["the scorer_id already has an override"]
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


def dyn(uid, gsis=None, method="review", score=80, key=None, source="DS"):
    spid = uid.split("|", 1)[1]
    return pd.DataFrame([{"source": source, "source_player_id": spid, "source_player_name": f"Made Up {spid}",
                          "source_position": "WR", "source_team": "AAA", "gsis_id": gsis, "player_key": key,
                          "match_method": method, "match_score": score, "resolved_date": "2026-12-10",
                          "source_uid": uid, "action": ""}])


@pytest.fixture
def dynasty_store(store):
    seed("dim_nfl_players", [{"gsis_id": g, "display_name": f"Made Up {g}", "position": "WR", "status": "ACT",
                              "entry_year": 2020, "last_season": 2026} for g in ("G1", "G2", "G3")])
    seed("dim_dynasty_crosswalk", [
        dict(dyn("DS|aaa").iloc[0]),
        dict(dyn("DS|bbb").iloc[0]),
        dict(dyn("DS|ccc", gsis="G2", method="exact", score=100).iloc[0]),
        dict(dyn("KTC|ccc", gsis="G3", method="exact", score=100, source="KTC").iloc[0])])
    return store


def run_dynasty(rows):
    lines = []
    report = apply.apply_dynasty(decisions=decisions(*rows), now=RUN, out=lines.append)
    return report, lines


def crosswalk_row(uid):
    got = etl.read_table("dim_dynasty_crosswalk")
    return got[got["source_uid"] == uid].iloc[0]


class TestDynasty:
    NAME = apply.DYNASTY

    def file(self, uid="DS|aaa", key=None, score=80, now=T1):
        etl.file_queue(self.NAME, dyn(uid, key=key, score=score), apply.DYNASTY_KEY, now=now)

    def test_another_candidate_is_kept_on_the_players_row_and_the_review_row_stamped(self, dynasty_store):
        self.file()
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")])
        assert report["applied"] == 1
        row = crosswalk_row("DS|aaa")
        assert (row.gsis_id, row.match_method, row.match_score) == ("G1", "manual", 100)
        assert row.source_player_name == "Made Up aaa"
        assert len(etl.read_table("dim_dynasty_crosswalk")) == 4
        got = stored(self.NAME).iloc[0]
        assert (got.resolved_at, got.resolution) == (RUN, "applied:another_candidate")

    def test_new_player_is_kept_as_new_with_no_id(self, dynasty_store):
        self.file()
        run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "new_player")])
        row = crosswalk_row("DS|aaa")
        assert (row.match_method, row.match_score) == ("new", 100) and pd.isna(row.gsis_id)
        assert stored(self.NAME).iloc[0].resolution == "applied:new_player"

    def test_the_chosen_id_is_stored_as_its_newest_id(self, dynasty_store):
        seed(etl.GSIS_LINK_TABLE, [{"old_gsis_id": "OLD1", "new_gsis_id": "G1", "method": "smart_id",
                                    "decided_date": "2026-12-01"}])
        self.file()
        run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="OLD1")])
        assert crosswalk_row("DS|aaa").gsis_id == "G1"

    def test_same_player_is_refused_because_the_row_has_no_guess(self, dynasty_store):
        self.file()
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "same_player")])
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_NO_GUESS]
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]
        assert crosswalk_row("DS|aaa").match_method == "review"

    def test_a_player_key_alone_and_an_id_not_in_the_registry_are_refused(self, dynasty_store):
        etl.file_queue(self.NAME, pd.concat([dyn("DS|aaa"), dyn("DS|bbb")]), apply.DYNASTY_KEY, now=T1)
        report, _ = run_dynasty([
            decision(self.NAME, ("DS|aaa",), T1, "another_candidate", pkey="pk1", did="a"),
            decision(self.NAME, ("DS|bbb",), T1, "another_candidate", gsis="G9", did="b")])
        assert report["refused"] == [apply.REASON_NO_GSIS, apply.REASON_NOT_REGISTRY]
        assert stored(self.NAME)["resolved_at"].isna().all()

    def test_an_id_held_by_another_row_of_the_source_is_refused_but_another_source_may_hold_it(self, dynasty_store):
        self.file()
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G2")])
        assert report["refused"] == [apply.REASON_HELD]
        self.file("DS|bbb")
        report, _ = run_dynasty([decision(self.NAME, ("DS|bbb",), T1, "another_candidate", gsis="G3")])
        assert report["applied"] == 1

    def test_two_decisions_in_one_run_cannot_claim_one_id(self, dynasty_store):
        etl.file_queue(self.NAME, pd.concat([dyn("DS|aaa"), dyn("DS|bbb")]), apply.DYNASTY_KEY, now=T1)
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1", did="a"),
                                 decision(self.NAME, ("DS|bbb",), T1, "another_candidate", gsis="G1", did="b")])
        assert report["applied"] == 1 and len(report["refused"]) == 1
        assert report["refused"] == [apply.REASON_HELD]

    def test_a_withdrawn_decision_is_ignored(self, dynasty_store):
        self.file()
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1",
                                          withdrawn=True)])
        assert report["applied"] == 0 and crosswalk_row("DS|aaa").match_method == "review"

    def test_not_sure_leaves_the_row_open(self, dynasty_store):
        self.file()
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "not_sure")])
        assert (report["applied"], report["not_sure"]) == (0, 1)
        assert stored(self.NAME).iloc[0].isna()["resolved_at"]

    def test_a_second_run_applies_nothing_twice(self, dynasty_store):
        self.file()
        rows = [decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        run_dynasty(rows)
        before = (etl.read_table("dim_dynasty_crosswalk"), stored(self.NAME))
        report, _ = run_dynasty(rows)
        assert (report["applied"], report["closed"], report["refused"]) == (0, 0, [])
        pd.testing.assert_frame_equal(before[0], etl.read_table("dim_dynasty_crosswalk"))
        pd.testing.assert_frame_equal(before[1], stored(self.NAME))

    def test_a_decision_made_before_the_guess_changed_is_never_applied_to_the_new_guess(self, dynasty_store):
        self.file(key="pk1")
        self.file(key="pk2", now=T2)
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")])
        assert (report["applied"], report["closed"]) == (0, 1)
        assert list(stored(self.NAME)["resolution"].fillna("")) == [etl.GUESS_CHANGED, ""]
        assert crosswalk_row("DS|aaa").match_method == "review"

    def test_the_same_ids_with_a_new_score_keep_the_row_and_its_decision_stands(self, dynasty_store):
        self.file(score=75)
        self.file(score=82, now=T3)
        got = stored(self.NAME)
        assert len(got) == 1 and got.iloc[0].created_at == T1 and got.iloc[0].match_score == 82
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "new_player")])
        assert report["applied"] == 1

    def test_a_decision_on_a_closed_row_is_counted_not_applied(self, dynasty_store):
        self.file()
        etl.file_queue(self.NAME, dyn("DS|aaa").iloc[0:0], apply.DYNASTY_KEY, now=T2)
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "new_player")])
        assert (report["applied"], report["closed"]) == (0, 1)
        assert crosswalk_row("DS|aaa").match_method == "review"

    def test_the_counts_say_where_the_reasons_are(self, dynasty_store):
        self.file()
        _, lines = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "same_player")])
        assert lines == ["[review-apply] review_dynasty_crosswalk: applied 0, refused 1 "
                         "(reasons in the run log), not sure 0, decision on a closed row 0",
                         f"[review-apply] review_dynasty_crosswalk: 1 refused: {apply.REASON_NO_GUESS}"]

    def test_the_log_of_a_refused_id_holds_no_id_and_no_source_uid(self, dynasty_store):
        self.file()
        _, lines = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G2")])
        assert lines[1].endswith(apply.REASON_HELD)
        assert not any(value in line for line in lines for value in ("G2", "DS|aaa", "DS|ccc", "ccc"))


@pytest.fixture
def resolver_store(store):
    seed("dim_nfl_players", [{"gsis_id": g, "display_name": n, "position": "WR", "position_group": "WR",
                              "status": "ACT", "entry_year": 2020, "last_season": 2026}
                             for g, n in (("G1", "Alpha Alpha"), ("G2", "Bravo Bravo"))])
    seed("dim_rookie_prospect", [{"player_key": "pk9", "player_name": "Zed Zed", "position_raw": "WR",
                                  "fantasy_relevant": True, "school_raw": "Made Up U", "draft_year": 2027,
                                  "source": "seed", "added_date": "2026-12-01"}])
    return store


def idents(*names):
    return pd.DataFrame([{"source": "DS", "source_player_id": n.lower().replace(" ", "-"), "player_name": n,
                          "position_raw": "WR", "nfl_team": "AAA"} for n in names])


class TestTheRebuildKeepsADecision:
    def test_an_override_of_new_gives_no_id_and_the_method_new(self, resolver_store):
        got = etl.resolve_dynasty_crosswalk(idents("Qqq Rrr"), overrides={"qqq-rrr": etl.OVERRIDE_NEW})
        row = got.iloc[0]
        assert (row.match_method, row.match_score) == ("new", 100) and pd.isna(row.gsis_id)

    def test_a_named_override_is_still_manual(self, resolver_store):
        got = etl.resolve_dynasty_crosswalk(idents("Qqq Rrr"), overrides={"qqq-rrr": "G2"})
        assert (got.iloc[0].gsis_id, got.iloc[0].match_method) == ("G2", "manual")

    def test_stored_manual_overrides_reads_manual_and_new_rows_of_one_source(self):
        xw = pd.concat([dyn("DS|a", "G1", "manual"), dyn("DS|b", None, "new"), dyn("DS|c", None, "manual"),
                        dyn("DS|d", "G2", "exact"), dyn("DS|e", None, "review"),
                        dyn("KTC|a", "G3", "manual", source="KTC")], ignore_index=True)
        assert etl.stored_manual_overrides(xw, "DS") == {"a": "G1", "b": "new"}
        assert etl.stored_manual_overrides(None) == {} and etl.stored_manual_overrides(xw.iloc[0:0]) == {}

    def test_the_notebooks_own_entry_wins_over_a_stored_row(self):
        xw = dyn("DS|a", "G1", "manual")
        assert {**etl.stored_manual_overrides(xw, "DS"), **{"a": "G2"}} == {"a": "G2"}

    def test_a_stored_new_gives_way_to_an_exact_name_match_the_registry_gained_since(self, resolver_store):
        got = etl.resolve_dynasty_crosswalk(idents("Alpha Alpha"), overrides={"alpha-alpha": etl.OVERRIDE_NEW})
        row = got.iloc[0]
        assert (row.gsis_id, row.match_method, row.match_score) == ("G1", "exact", 100)

    def test_a_stored_new_still_stops_the_fuzzy_guess_the_person_refused(self, resolver_store):
        who = idents("Alpha Alpa", "Qqq Rrr")
        plain = etl.resolve_dynasty_crosswalk(who).set_index("source_player_id")
        assert plain.loc["alpha-alpa", "match_method"] == "fuzzy"
        kept = etl.resolve_dynasty_crosswalk(
            who, overrides={"alpha-alpa": etl.OVERRIDE_NEW, "qqq-rrr": etl.OVERRIDE_NEW}).set_index("source_player_id")
        assert kept.loc[["alpha-alpa", "qqq-rrr"], "match_method"].tolist() == ["new", "new"]
        assert kept["gsis_id"].isna().all()

    def test_a_manual_id_has_no_such_end(self, resolver_store):
        got = etl.resolve_dynasty_crosswalk(idents("Alpha Alpha"), overrides={"alpha-alpha": "G2"})
        assert (got.iloc[0].gsis_id, got.iloc[0].match_method) == ("G2", "manual")

    def test_a_rebuild_through_the_resolver_keeps_a_decided_row(self, resolver_store):
        who = idents("Qqq Rrr", "Sss Ttt", "Zed Zed")
        stored_rows = pd.concat([dyn("DS|qqq-rrr", "G2", "manual"), dyn("DS|sss-ttt", None, "new")],
                                ignore_index=True)
        first = etl.resolve_dynasty_crosswalk(who).set_index("source_player_id")
        assert first.loc[["qqq-rrr", "sss-ttt"], "match_method"].isin(["review", "unmatched"]).all()
        rebuilt = etl.resolve_dynasty_crosswalk(
            who, overrides=etl.stored_manual_overrides(stored_rows, "DS")).set_index("source_player_id")
        assert (rebuilt.loc["qqq-rrr", "gsis_id"], rebuilt.loc["qqq-rrr", "match_method"]) == ("G2", "manual")
        assert rebuilt.loc["sss-ttt", "match_method"] == "new" and pd.isna(rebuilt.loc["sss-ttt", "gsis_id"])
        assert rebuilt.loc["zed-zed", "match_method"] == "rookie"


CHAINS = etl_checks.chain_tables(etl_checks.load_registry())


def put_back(name, frame):
    etl.write_table(name, frame, mode="replace")


def step(name, status="ok"):
    return [{"name": name, "status": status, "detail": ""}]


class TestAHeldChainTakesTheDecisionBack:
    """F1 of #1036: a decision stays stamped `applied:` only if what it wrote
    survives the run; where a reload put its tables back, its row is open again
    and the next run applies the live decision again."""

    def test_the_targets_of_each_apply_step_are_the_tables_its_planner_writes_and_their_chain(self):
        for step_name, (queue, targets) in rp.APPLY_STEPS.items():
            chain = next(s["chain"] for s in rp.build_steps(None) if s["name"] == step_name)
            held = [t for t in targets if t in CHAINS.get(chain, [])]
            assert held == ([] if queue == apply.FANTRAX else list(targets)), step_name
        assert not any("dim_fantrax_crosswalk_override" in tables for tables in CHAINS.values())
        assert not any(q in tables for tables in CHAINS.values() for q in KEYS)

    def test_a_held_rookie_chain_opens_the_fuzzy_decision_again_and_the_next_run_applies_it(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        before = etl.read_table("dim_rookie_prospect")
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "new_player")]
        assert run_fuzzy(rows)["applied"] == 1
        assert stored(apply.FUZZY).iloc[0].resolution == "applied:new_player"
        put_back("dim_rookie_prospect", before)
        put_back("dim_player_alias", etl.empty_frame(etl._table_entry("dim_player_alias")))
        lines, ok = rp.reopen_lost_decisions(step("03z_apply_fuzzy_review"), set(CHAINS["rookie"]), RUN)
        assert ok and lines == ["[review-apply] review_fuzzy_matches: 1 applied decision(s) opened again, "
                                "dim_player_alias, dim_rookie_prospect reloaded from the snapshot"]
        row = stored(apply.FUZZY).iloc[0]
        assert pd.isna(row.resolved_at) and pd.isna(row.resolution) and row.created_at == T1
        assert run_fuzzy(rows)["applied"] == 1
        assert len(etl.read_table("dim_rookie_prospect")) == 3
        assert stored(apply.FUZZY).iloc[0].resolution == "applied:new_player"

    def test_a_held_dynasty_profile_chain_opens_the_dynasty_decision_again_and_the_next_run_applies_it(
            self, dynasty_store):
        etl.file_queue(apply.DYNASTY, dyn("DS|aaa"), apply.DYNASTY_KEY, now=T1)
        before = etl.read_table("dim_dynasty_crosswalk")
        rows = [decision(apply.DYNASTY, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        assert run_dynasty(rows)[0]["applied"] == 1
        put_back("dim_dynasty_crosswalk", before)
        lines, ok = rp.reopen_lost_decisions(step("04h_apply_review"), set(CHAINS["dynasty_profile"]), RUN)
        assert ok and lines == ["[review-apply] review_dynasty_crosswalk: 1 applied decision(s) opened again, "
                                "dim_dynasty_crosswalk reloaded from the snapshot"]
        row = stored(apply.DYNASTY).iloc[0]
        assert pd.isna(row.resolved_at) and pd.isna(row.resolution)
        assert run_dynasty(rows)[0]["applied"] == 1
        assert crosswalk_row("DS|aaa").gsis_id == "G1"

    def test_a_chain_that_passes_keeps_its_stamp(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        run_fuzzy([decision(apply.FUZZY, ("A One", "src1"), T1, "same_player")])
        for reloaded in (set(), {"dim_nfl_players"}, set(CHAINS["fantrax_core"])):
            lines, ok = rp.reopen_lost_decisions(step("03z_apply_fuzzy_review"), reloaded, RUN)
            assert (lines, ok) == ([], True)
        assert stored(apply.FUZZY).iloc[0].resolution == "applied:same_player"

    def test_a_held_fantrax_core_chain_never_takes_the_override_table_back(self, fantrax_store):
        etl.file_queue(apply.FANTRAX, fantrax("s1aaa", "G1"), apply.FANTRAX_KEY, now=T1)
        run_fantrax([decision(apply.FANTRAX, ("s1aaa",), T1, "same_player")])
        lines, ok = rp.reopen_lost_decisions(step("04z_apply_review"), set(CHAINS["fantrax_core"]), RUN)
        assert (lines, ok) == ([], True)
        assert stored(apply.FANTRAX).iloc[0].resolution == "applied:same_player"
        assert etl.read_table("dim_fantrax_crosswalk_override").loc[0, "gsis_id"] == "G1"

    def test_a_step_that_failed_or_a_decision_of_an_earlier_run_is_left_as_it_is(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        run_fuzzy([decision(apply.FUZZY, ("A One", "src1"), T1, "same_player")])
        assert rp.reopen_lost_decisions(step("03z_apply_fuzzy_review", "failed"), set(CHAINS["rookie"]), RUN) == ([], True)
        later = RUN + pd.Timedelta(hours=1)
        lines, ok = rp.reopen_lost_decisions(step("03z_apply_fuzzy_review"), set(CHAINS["rookie"]), later)
        assert ok and "0 applied decision(s) opened again" in lines[0]
        assert stored(apply.FUZZY).iloc[0].resolution == "applied:same_player"

    def test_a_reopening_that_fails_fails_the_run_and_names_only_the_error_type(self):
        def boom(queue, since):
            raise etl.StorageError("a value of a row")
        lines, ok = rp.reopen_lost_decisions(step("04h_apply_review"), {"dim_dynasty_crosswalk"}, RUN, reopen=boom)
        assert not ok
        assert lines == ["[review-apply] review_dynasty_crosswalk: FAILED to open the applied decisions again "
                         "(StorageError); dim_dynasty_crosswalk reloaded from the snapshot"]

    def test_a_decision_made_by_hand_or_cleared_is_not_opened_again(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        etl.file_queue(apply.FUZZY, fuzzy("B Two"), apply.FUZZY_KEY, now=T2, within={"source": {"src1"}})
        assert etl.reopen_applied(apply.FUZZY, RUN) == 0
        assert list(stored(apply.FUZZY)["resolution"].fillna("")) == ["cleared", ""]
