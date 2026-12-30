"""#789: the runs apply the decisions the review queue page wrote. Made-up rows
only. The parquet store in a temp folder, with the decisions passed in as a
frame (the database holds them in production); the transaction itself, the lock
and a withdrawal that races the stamp are in test_review_apply_pg.py.
"""
import inspect
import json
import re
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pytest

import etl_helpers as etl
import etl_review_apply as apply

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

    SRC_DT, SRC_NT = "WalterFootball_DT", "WalterFootball_NT"

    def one_player_two_positions(self, school_a="Made Up U", school_b="Made Up U", reverse=False):
        a = fuzzy("New Rookie", source=self.SRC_DT).assign(new_position="DT", new_school=school_a)
        b = fuzzy("New Rookie", source=self.SRC_NT).assign(new_position="NT", new_school=school_b)
        etl.file_queue(self.NAME, pd.concat([b, a] if reverse else [a, b]), apply.FUZZY_KEY, now=T1)
        return [decision(self.NAME, ("New Rookie", self.SRC_DT), T1, "new_player", did="a"),
                decision(self.NAME, ("New Rookie", self.SRC_NT), T1, "new_player", did="b")]

    @pytest.mark.parametrize("reverse", [False, True])
    def test_one_player_at_two_positions_is_one_prospect_and_one_alias_for_each_position(self, fuzzy_store, reverse):
        report = run_fuzzy(self.one_player_two_positions(reverse=reverse))
        assert (report["applied"], report["refused"]) == (2, [])
        prospects = etl.read_table("dim_rookie_prospect")
        added = prospects[~prospects["player_key"].isin(["pk1", "pk2"])]
        assert len(added) == 1 and added.iloc[0].position_raw == "DT" and added.iloc[0].draft_year == 2027
        aliases = etl.read_table("dim_player_alias").set_index("position_raw")
        assert sorted(aliases.index) == ["DT", "NT"]
        assert set(aliases["player_key"]) == {added.iloc[0].player_key} and set(aliases["decision"]) == {"new"}
        assert stored(self.NAME)["resolution"].tolist() == ["applied:new_player"] * 2

    def test_that_run_a_second_time_changes_nothing(self, fuzzy_store):
        rows = self.one_player_two_positions()
        run_fuzzy(rows)
        before = (etl.read_table("dim_rookie_prospect"), etl.read_table("dim_player_alias"), stored(self.NAME))
        report = run_fuzzy(rows)
        assert (report["applied"], report["refused"], report["again"]) == (0, [], 0)
        for was, now in zip(before, (etl.read_table("dim_rookie_prospect"), etl.read_table("dim_player_alias"),
                                     stored(self.NAME))):
            pd.testing.assert_frame_equal(was, now)

    def test_the_second_position_decided_in_a_later_run_joins_the_prospect_the_first_made(self, fuzzy_store):
        first = decision(self.NAME, ("New Rookie", self.SRC_DT), T1, "new_player", did="a")
        etl.file_queue(self.NAME, fuzzy("New Rookie", source=self.SRC_DT).assign(new_position="DT"),
                       apply.FUZZY_KEY, now=T1)
        run_fuzzy([first])
        assert len(etl.read_table("dim_rookie_prospect")) == 3
        etl.file_queue(self.NAME, fuzzy("New Rookie", source=self.SRC_NT).assign(new_position="NT"),
                       apply.FUZZY_KEY, now=T2, within={"source": {self.SRC_NT}})
        later = decision(self.NAME, ("New Rookie", self.SRC_NT), T2, "new_player", did="b")
        report = run_fuzzy([first, later])
        assert (report["applied"], report["refused"]) == (1, [])
        got = etl.read_table("dim_rookie_prospect")
        assert len(got) == 3
        key = got[~got["player_key"].isin(["pk1", "pk2"])].iloc[0].player_key
        assert etl.read_table("dim_player_alias").set_index("position_raw")["player_key"].to_dict() == {
            "DT": key, "NT": key}
        assert stored(self.NAME)["resolution"].tolist() == ["applied:new_player"] * 2

    def test_a_row_of_the_same_position_and_school_as_a_stored_prospect_stays_refused(self, fuzzy_store):
        run_fuzzy(self.one_player_two_positions()[:1])
        etl.file_queue(self.NAME, fuzzy("New Rookie", source="WalterFootball_DE").assign(new_position="DT"),
                       apply.FUZZY_KEY, now=T2, within={"source": {"WalterFootball_DE"}})
        report = run_fuzzy([decision(self.NAME, ("New Rookie", "WalterFootball_DE"), T2, "new_player", did="c")])
        assert (report["applied"], report["refused"]) == (0, [apply.REASON_NAME_TAKEN])

    def test_one_name_at_two_positions_with_two_schools_is_refused_for_both(self, fuzzy_store):
        report = run_fuzzy(self.one_player_two_positions(school_a="School A", school_b="School B"))
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_CONFLICT] * 2
        assert len(etl.read_table("dim_rookie_prospect")) == 2 and not etl.table_exists("dim_player_alias")

    def test_a_row_with_no_school_beside_two_positions_of_one_school_stays_refused(self, fuzzy_store):
        sources = {"WalterFootball_DT": ("DT", "Made Up U"), "WalterFootball_NT": ("NT", "Made Up U"),
                   "WalterFootball_OLB": ("OLB", "")}
        etl.file_queue(self.NAME, pd.concat([fuzzy("New Rookie", source=s).assign(new_position=p, new_school=u)
                                             for s, (p, u) in sources.items()]), apply.FUZZY_KEY, now=T1)
        report = run_fuzzy([decision(self.NAME, ("New Rookie", s), T1, "new_player", did=s) for s in sources])
        assert (report["applied"], report["refused"]) == (2, [apply.REASON_NAME_TAKEN])
        assert len(etl.read_table("dim_rookie_prospect")) == 3

    def test_a_decision_of_another_kind_beside_two_new_player_rows_is_a_conflict(self, fuzzy_store):
        rows = self.one_player_two_positions()
        rows[1] = decision(self.NAME, ("New Rookie", self.SRC_NT), T1, "same_player", did="b")
        report = run_fuzzy(rows)
        assert report["applied"] == 0 and report["refused"] == [apply.REASON_CONFLICT] * 2

    @pytest.mark.parametrize("source, year", [("WalterFootball_DE", etl.CFG.rookie_class_year),
                                              ("DraftSharks", etl.CFG.draft_year), ("src1", etl.CFG.draft_year)])
    def test_the_new_prospect_has_the_class_of_its_source(self, fuzzy_store, source, year):
        etl.file_queue(self.NAME, fuzzy("A One", source=source), apply.FUZZY_KEY, now=T1)
        run_fuzzy([decision(self.NAME, ("A One", source), T1, "new_player")])
        prospects = etl.read_table("dim_rookie_prospect")
        assert prospects[~prospects["player_key"].isin(["pk1", "pk2"])].iloc[0].draft_year == year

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
            "not sure 0, decision on a closed row 0, applied again 0",
            "[review-apply] review_fuzzy_matches: 1 refused: the chosen player_key is not in dim_rookie_prospect"]
        assert not any(value in line for line in lines for value in ("A One", "src1", "nope"))

    def test_each_kind_of_reason_is_one_line_with_its_count(self):
        lines = apply.report_lines(self.NAME, {"applied": 2, "refused": [apply.REASON_NO_KEY, apply.REASON_CONFLICT,
                                                                         apply.REASON_CONFLICT],
                                               "not_sure": 1, "closed": 3})
        assert lines[1:] == [f"[review-apply] review_fuzzy_matches: 2 refused: {apply.REASON_CONFLICT}",
                             f"[review-apply] review_fuzzy_matches: 1 refused: {apply.REASON_NO_KEY}"]
        assert apply.report_lines(self.NAME, apply.blank_report()) == [
            "[review-apply] review_fuzzy_matches: applied 0, refused 0, not sure 0, decision on a closed row 0, "
            "applied again 0"]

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
                         "(reasons in the run log), not sure 0, decision on a closed row 0, applied again 0, "
                         "ranking rows corrected 0",
                         f"[review-apply] review_dynasty_crosswalk: 1 refused: {apply.REASON_NO_GUESS}"]

    def test_the_log_of_a_refused_id_holds_no_id_and_no_source_uid(self, dynasty_store):
        self.file()
        _, lines = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G2")])
        assert lines[1].endswith(apply.REASON_HELD)
        assert not any(value in line for line in lines for value in ("G2", "DS|aaa", "DS|ccc", "ccc"))


OLD_SNAP, NEW_SNAP = pd.Timestamp("2026-12-13"), pd.Timestamp("2026-12-20")
RANKINGS = apply.RANKINGS
RANK_KEY = ["snapshot_date", "source_name", "source_player_id", "format", "metric_key"]


def rank_row(source, spid, snap, gsis=None, key="ds_overall_rank", num=1.0, fmt="SF"):
    return {"snapshot_date": snap, "source_name": source, "source_player_id": spid, "format": fmt,
            "source_uid": f"{source}|{spid}", "gsis_id": gsis, "metric_key": key, "metric_num": num,
            "metric_text": None}


def ranking():
    return etl.read_table(RANKINGS).sort_values(RANK_KEY).reset_index(drop=True)


def changed_rows(before, after):
    """The keys of the rows whose id changed, after checking that no other value
    of any row changed and no row was added or removed."""
    pd.testing.assert_frame_equal(before.drop(columns="gsis_id"), after.drop(columns="gsis_id"))
    moved = before["gsis_id"].fillna("") != after["gsis_id"].fillna("")
    return before.loc[moved, RANK_KEY].apply(tuple, axis=1).tolist() if moved.any() else []


@pytest.fixture
def ranking_store(dynasty_store):
    seed(RANKINGS, [
        rank_row("DS", "aaa", NEW_SNAP, key="ds_overall_rank", num=11.0),
        rank_row("DS", "aaa", NEW_SNAP, key="ds_positional_rank", num=5.0),
        rank_row("DS", "aaa", NEW_SNAP, gsis="G3", fmt="TEPP", num=12.0),
        rank_row("DS", "aaa", OLD_SNAP, num=14.0),
        rank_row("DS", "bbb", NEW_SNAP, num=21.0),
        rank_row("DS", "ccc", NEW_SNAP, gsis="G2", num=31.0),
        rank_row("KTC", "aaa", OLD_SNAP, num=41.0),
        rank_row("KTC", "kkk", OLD_SNAP, num=51.0)])
    return dynasty_store


def rank_key(source, spid, snap, fmt="SF", key="ds_overall_rank"):
    return (snap, source, spid, fmt, key)


class TestDynastyRankingRows:
    """#1040: the decision also sets its id on the rankings already loaded."""
    NAME = apply.DYNASTY

    def file(self, *uids, now=T1):
        rows = [dyn(u, source=u.split("|")[0]) for u in uids]
        etl.file_queue(self.NAME, pd.concat(rows), apply.DYNASTY_KEY, now=now)

    def test_another_candidate_sets_its_id_on_the_newest_rows_of_the_player_and_nothing_else_changes(
            self, ranking_store):
        self.file("DS|aaa")
        before = ranking()
        report, _ = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")])
        after = ranking()
        assert (report["applied"], report["ranked"]) == (1, 2)
        assert changed_rows(before, after) == sorted([rank_key("DS", "aaa", NEW_SNAP),
                                                      rank_key("DS", "aaa", NEW_SNAP, key="ds_positional_rank")])
        assert set(after[after["source_player_id"].eq("aaa") & after["source_name"].eq("DS")
                         & after["snapshot_date"].eq(NEW_SNAP) & after["format"].eq("SF")]["gsis_id"]) == {"G1"}

    def test_a_row_of_another_source_player_snapshot_or_one_that_holds_an_id_is_unchanged(self, ranking_store):
        self.file("DS|aaa")
        before = ranking()
        run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")])
        after = ranking()
        for source, spid, snap, fmt in (("KTC", "aaa", OLD_SNAP, "SF"), ("DS", "bbb", NEW_SNAP, "SF"),
                                        ("DS", "aaa", OLD_SNAP, "SF"), ("DS", "aaa", NEW_SNAP, "TEPP"),
                                        ("DS", "ccc", NEW_SNAP, "SF")):
            mask = lambda f: (f["source_name"].eq(source) & f["source_player_id"].eq(spid)
                              & f["snapshot_date"].eq(snap) & f["format"].eq(fmt))
            pd.testing.assert_frame_equal(before[mask(before)].reset_index(drop=True),
                                          after[mask(after)].reset_index(drop=True))
        assert after[after["format"].eq("TEPP")].iloc[0].gsis_id == "G3"

    def test_a_source_takes_its_own_newest_snapshot_not_the_newest_of_another(self, ranking_store):
        self.file("KTC|kkk")
        before = ranking()
        report, _ = run_dynasty([decision(self.NAME, ("KTC|kkk",), T1, "another_candidate", gsis="G1")])
        assert report["ranked"] == 1
        assert changed_rows(before, ranking()) == [rank_key("KTC", "kkk", OLD_SNAP)]

    @pytest.mark.parametrize("kind, gsis, withdrawn", [
        ("new_player", None, False),
        ("same_player", None, False),
        ("another_candidate", "G9", False),
        ("another_candidate", "G2", False),
        ("another_candidate", "G1", True),
        ("not_sure", None, False)])
    def test_a_new_player_a_refused_a_withdrawn_and_a_not_sure_decision_change_no_ranking_row(
            self, ranking_store, kind, gsis, withdrawn):
        self.file("DS|aaa")
        before = ranking()
        report, lines = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, kind, gsis=gsis, withdrawn=withdrawn)])
        assert report["ranked"] == 0 and lines[0].endswith("ranking rows corrected 0")
        pd.testing.assert_frame_equal(before, ranking())

    def test_a_player_who_is_not_on_the_newest_board_has_no_row_to_correct_and_no_error(self, ranking_store):
        self.file("DS|ddd")
        before = ranking()
        report, _ = run_dynasty([decision(self.NAME, ("DS|ddd",), T1, "another_candidate", gsis="G1")])
        assert (report["applied"], report["ranked"], report["refused"]) == (1, 0, [])
        pd.testing.assert_frame_equal(before, ranking())

    def test_a_second_run_changes_nothing(self, ranking_store):
        self.file("DS|aaa")
        rows = [decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        run_dynasty(rows)
        kept = (ranking(), etl.read_table("dim_dynasty_crosswalk"), stored(self.NAME))
        report, lines = run_dynasty(rows)
        assert (report["applied"], report["again"], report["ranked"]) == (0, 0, 0)
        assert lines[0].endswith("applied again 0, ranking rows corrected 0")
        for was, now in zip(kept, (ranking(), etl.read_table("dim_dynasty_crosswalk"), stored(self.NAME))):
            pd.testing.assert_frame_equal(was, now)

    def test_the_count_line_says_how_many_rows_and_holds_no_value(self, ranking_store):
        self.file("DS|aaa")
        _, lines = run_dynasty([decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")])
        assert lines == ["[review-apply] review_dynasty_crosswalk: applied 1, refused 0, not sure 0, "
                         "decision on a closed row 0, applied again 0, ranking rows corrected 2"]
        assert not any(value in line for line in lines for value in ("G1", "aaa", "DS|aaa"))

    def test_a_held_chain_that_reloads_both_tables_loses_neither_the_decision_nor_its_rows_for_good(
            self, ranking_store):
        self.file("DS|aaa")
        crosswalk_before, ranking_before = etl.read_table("dim_dynasty_crosswalk"), ranking()
        rows = [decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        run_dynasty(rows)
        applied = ranking()
        put_back("dim_dynasty_crosswalk", crosswalk_before)
        put_back(RANKINGS, ranking_before)
        report = run_dynasty_later(rows)
        assert (report["applied"], report["again"], report["ranked"], report["refused"]) == (1, 1, 2, [])
        assert crosswalk_row("DS|aaa").gsis_id == "G1"
        pd.testing.assert_frame_equal(applied, ranking())
        assert stored(self.NAME).iloc[0].resolved_at == LATER
        kept = (ranking(), etl.read_table("dim_dynasty_crosswalk"), stored(self.NAME))
        third = run_dynasty_later(rows)
        assert (third["applied"], third["again"], third["ranked"]) == (0, 0, 0)
        for was, now in zip(kept, (ranking(), etl.read_table("dim_dynasty_crosswalk"), stored(self.NAME))):
            pd.testing.assert_frame_equal(was, now)

    def test_the_rule_of_a_lost_write_is_the_crosswalks_alone(self, ranking_store):
        self.file("DS|aaa")
        rows = [decision(self.NAME, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        run_dynasty(rows)
        put_back(RANKINGS, ranking().assign(gsis_id=None))
        report = run_dynasty_later(rows)
        assert (report["applied"], report["again"], report["ranked"]) == (0, 0, 0)

    def test_only_the_rows_that_change_are_handed_to_the_write(self, ranking_store):
        fixed = apply._ranking_fixes(ranking(), {("DS", "aaa"): "G1", ("DS", "bbb"): None, ("DS", "ccc"): "G1"})
        assert len(fixed) == 2 and set(fixed["gsis_id"]) == {"G1"}
        assert set(zip(fixed["source_player_id"], fixed["metric_key"])) == {("aaa", "ds_overall_rank"),
                                                                           ("aaa", "ds_positional_rank")}
        assert apply._ranking_fixes(ranking(), {("DS", "bbb"): None}) is None
        assert apply._ranking_fixes(None, {("DS", "aaa"): "G1"}) is None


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


LATER = RUN + pd.Timedelta(days=1)
EMPTY_ALIAS = "dim_player_alias"


def put_back(name, frame):
    etl.write_table(name, frame, mode="replace")


def run_fuzzy_later(rows):
    return apply.apply_fuzzy(decisions=decisions(*rows), now=LATER, out=lambda line: None)


def run_dynasty_later(rows):
    return apply.apply_dynasty(decisions=decisions(*rows), now=LATER, out=lambda line: None)


def run_fantrax_later(rows):
    return apply.apply_fantrax(decisions=decisions(*rows), now=LATER, out=lambda line: None)


class TestAWriteThatWasLostIsAppliedAgain:
    """F1 of #1036: at the start of each apply step, a decision stamped `applied:`
    and still live whose write is not in its target table is applied again in
    the same run, whichever run stamped it and whatever took the write away."""

    def test_a_fuzzy_write_a_reload_took_away_is_applied_again_at_the_next_step_and_a_third_run_changes_nothing(
            self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        before = etl.read_table("dim_rookie_prospect")
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "new_player")]
        assert run_fuzzy(rows)["applied"] == 1
        put_back("dim_rookie_prospect", before)
        put_back(EMPTY_ALIAS, etl.empty_frame(etl._table_entry(EMPTY_ALIAS)))
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (1, 1, [])
        assert len(etl.read_table("dim_rookie_prospect")) == 3
        assert len(etl.read_table(EMPTY_ALIAS)) == 1
        row = stored(apply.FUZZY).iloc[0]
        assert (row.resolved_at, row.resolution, row.created_at) == (LATER, "applied:new_player", T1)
        kept = (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        third = apply.apply_fuzzy(decisions=decisions(*rows), now=LATER + pd.Timedelta(days=1), out=lambda line: None)
        assert (third["applied"], third["again"], third["refused"]) == (0, 0, [])
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS),
                                   stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_prospect_that_is_gone_while_his_alias_stands_is_not_added_again(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "new_player")]
        run_fuzzy(rows)
        seeded = etl.read_table("dim_rookie_prospect")
        put_back("dim_rookie_prospect", seeded[seeded["player_key"].isin(["pk1", "pk2"])])
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [])
        assert len(etl.read_table("dim_rookie_prospect")) == 2 and len(etl.read_table(EMPTY_ALIAS)) == 1
        assert stored(apply.FUZZY).iloc[0].resolved_at == RUN

    def test_alias_and_prospect_both_gone_are_both_written_again_and_a_second_run_changes_nothing(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "new_player")]
        run_fuzzy(rows)
        added = etl.read_table("dim_rookie_prospect")
        added = added[~added["player_key"].isin(["pk1", "pk2"])]
        put_back("dim_rookie_prospect", etl.read_table("dim_rookie_prospect").iloc[0:0])
        put_back(EMPTY_ALIAS, etl.read_table(EMPTY_ALIAS).iloc[0:0])
        seed("dim_rookie_prospect", [{"player_key": "pk1", "player_name": "Made Upp", "player_name_clean": "made upp",
                                      "position_raw": "WR", "draft_year": 2027, "source": "seed",
                                      "added_date": "2026-12-01"}])
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"]) == (1, 1)
        got = etl.read_table("dim_rookie_prospect")
        assert set(got["player_key"]) == {"pk1", added.iloc[0].player_key}
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == added.iloc[0].player_key
        kept = (got, etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        assert run_fuzzy_later(rows)["applied"] == 0
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS),
                                   stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_new_player_whose_own_prospect_stands_writes_only_his_alias(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "new_player")]
        run_fuzzy(rows)
        put_back(EMPTY_ALIAS, etl.read_table(EMPTY_ALIAS).iloc[0:0])
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (1, 1, [])
        assert len(etl.read_table("dim_rookie_prospect")) == 3 and len(etl.read_table(EMPTY_ALIAS)) == 1

    def test_an_alias_a_later_decision_replaced_or_one_that_points_elsewhere_is_not_lost(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One", best="pk1"), apply.FUZZY_KEY, now=T1)
        first = decision(apply.FUZZY, ("A One", "src1"), T1, "same_player", did="a")
        run_fuzzy([first])
        etl.file_queue(apply.FUZZY, fuzzy("A One", best="pk2"), apply.FUZZY_KEY, now=T2)
        second = decision(apply.FUZZY, ("A One", "src1"), T2, "another_candidate", pkey="pk2", did="b")
        apply.apply_fuzzy(decisions=decisions(first, second), now=RUN + pd.Timedelta(hours=6), out=lambda line: None)
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == "pk2"
        report = run_fuzzy_later([first, second])
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [])
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == "pk2"
        seed(EMPTY_ALIAS, [{"name_clean": "a one", "position_raw": "WR", "player_key": "pk-other", "decision": "match",
                            "decided_date": "2026-12-20"}])
        assert run_fuzzy_later([first, second])["again"] == 0
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == "pk-other"

    def test_an_alias_that_went_back_to_where_an_older_decision_pointed_is_lost(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One", best="pk1"), apply.FUZZY_KEY, now=T1)
        first = decision(apply.FUZZY, ("A One", "src1"), T1, "same_player", did="a")
        run_fuzzy([first])
        old = etl.read_table(EMPTY_ALIAS)
        etl.file_queue(apply.FUZZY, fuzzy("A One", best="pk2"), apply.FUZZY_KEY, now=T2)
        second = decision(apply.FUZZY, ("A One", "src1"), T2, "another_candidate", pkey="pk2", did="b")
        mid = RUN + pd.Timedelta(hours=6)
        apply.apply_fuzzy(decisions=decisions(first, second), now=mid, out=lambda line: None)
        put_back(EMPTY_ALIAS, old)
        report = run_fuzzy_later([first, second])
        assert (report["applied"], report["again"]) == (1, 1)
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == "pk2"
        got = stored(apply.FUZZY)
        assert got[got["created_at"] == T1].iloc[0].resolved_at == RUN
        assert got[got["created_at"] == T2].iloc[0].resolved_at == LATER

    def test_a_key_with_an_open_row_is_left_alone(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "same_player")]
        run_fuzzy(rows)
        put_back(EMPTY_ALIAS, etl.read_table(EMPTY_ALIAS).iloc[0:0])
        etl.file_queue(apply.FUZZY, fuzzy("A One", source="src2"), apply.FUZZY_KEY, now=T2)
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [])
        assert len(etl.read_table(EMPTY_ALIAS)) == 0
        assert stored(apply.FUZZY)["resolution"].fillna("").tolist().count("applied:same_player") == 1

    def file_one_rookie_twice(self, undecided=False):
        no_school = fuzzy("New Rookie", source="src1").assign(new_school="")
        school = fuzzy("New Rookie", source="src2")
        extra = [fuzzy("New Rookie", source="src3").assign(new_school="")] if undecided else []
        etl.file_queue(apply.FUZZY, pd.concat([no_school, school, *extra]), apply.FUZZY_KEY, now=T1)
        return [decision(apply.FUZZY, ("New Rookie", "src1"), T1, "new_player", did="a"),
                decision(apply.FUZZY, ("New Rookie", "src2"), T1, "new_player", did="b")]

    def a_held_chain_takes_the_prospect_and_the_alias_away(self, rows, before):
        added = etl.read_table("dim_rookie_prospect")
        added = added[~added["player_key"].isin(before["player_key"])]
        put_back("dim_rookie_prospect", before)
        put_back(EMPTY_ALIAS, etl.read_table(EMPTY_ALIAS).iloc[0:0])
        return added

    @pytest.mark.parametrize("undecided", [False, True])
    def test_a_school_row_applied_before_a_held_chain_keeps_its_school_and_key_when_a_row_without_a_school_is_open(
            self, fuzzy_store, undecided):
        rows = self.file_one_rookie_twice(undecided)
        before = etl.read_table("dim_rookie_prospect")
        first = run_fuzzy(rows)
        assert (first["applied"], first["refused"]) == (1, [apply.REASON_NAME_TAKEN])
        added = self.a_held_chain_takes_the_prospect_and_the_alias_away(rows, before)
        assert len(added) == 1 and added.iloc[0].school_raw == "Made Up U"
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (1, 1, [apply.REASON_NAME_TAKEN])
        got = etl.read_table("dim_rookie_prospect")
        made = got[~got["player_key"].isin(before["player_key"])]
        assert made["player_key"].tolist() == added["player_key"].tolist()
        assert made.iloc[0].school_raw == "Made Up U"
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == added.iloc[0].player_key
        rows_now = stored(apply.FUZZY).set_index("source")
        assert rows_now.loc["src2", "resolved_at"] == LATER
        assert pd.isna(rows_now.loc["src1", "resolved_at"])
        assert not undecided or pd.isna(rows_now.loc["src3", "resolved_at"])
        kept = (got, etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        third = apply.apply_fuzzy(decisions=decisions(*rows), now=LATER + pd.Timedelta(days=1), out=lambda line: None)
        assert (third["applied"], third["again"]) == (0, 0)
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS),
                                   stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def test_one_player_at_two_positions_is_written_again_with_both_aliases_when_a_held_chain_took_them_away(
            self, fuzzy_store):
        sources = {"WalterFootball_DT": "DT", "WalterFootball_NT": "NT"}
        etl.file_queue(apply.FUZZY, pd.concat([fuzzy("New Rookie", source=s).assign(new_position=p)
                                               for s, p in sources.items()]), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("New Rookie", s), T1, "new_player", did=s) for s in sources]
        before = etl.read_table("dim_rookie_prospect")
        run_fuzzy(rows)
        added = self.a_held_chain_takes_the_prospect_and_the_alias_away(rows, before)
        report = run_fuzzy_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (2, 2, [])
        got = etl.read_table("dim_rookie_prospect")
        assert got[~got["player_key"].isin(before["player_key"])]["player_key"].tolist() == added["player_key"].tolist()
        assert set(etl.read_table(EMPTY_ALIAS)["player_key"]) == set(added["player_key"])
        assert len(etl.read_table(EMPTY_ALIAS)) == 2
        kept = (got, etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        assert run_fuzzy_later(rows)["applied"] == 0
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS),
                                   stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def a_player_with_three_rows_at_one_position(self):
        sources = {"DT": "WalterFootball_DT", "NT": "WalterFootball_NT", "NT2": "WalterFootball_NT2",
                   "NT3": "WalterFootball_NT3"}

        def file(which, pos, now):
            etl.file_queue(apply.FUZZY, fuzzy("New Rookie", source=sources[which]).assign(new_position=pos),
                           apply.FUZZY_KEY, now=now, within={"source": {sources[which]}})

        def new(which, created):
            return decision(apply.FUZZY, ("New Rookie", sources[which]), created, "new_player", did=which)

        def run(rows, days):
            return apply.apply_fuzzy(decisions=decisions(*rows), now=RUN + pd.Timedelta(days=days),
                                     out=lambda line: None)

        file("DT", "DT", T1)
        file("NT", "NT", T1)
        rows = [new("DT", T1), new("NT", T1)]
        run(rows, 0)
        prospects = etl.read_table("dim_rookie_prospect")
        made = prospects[~prospects["player_key"].isin(["pk1", "pk2"])].iloc[0].player_key
        file("NT2", "NT", T2)
        rows.append(decision(apply.FUZZY, ("New Rookie", sources["NT2"]), T2, "another_candidate", pkey=made,
                             did="NT2"))
        run(rows, 1)
        file("NT3", "NT", T3)
        rows.append(new("NT3", T3))
        assert run(rows, 2)["applied"] == 1
        return rows, run, made

    def test_a_player_decided_new_then_another_candidate_then_new_is_not_counted_again_in_a_fourth_run(
            self, fuzzy_store):
        rows, run, made = self.a_player_with_three_rows_at_one_position()
        kept = (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        assert etl.read_table(EMPTY_ALIAS).set_index("position_raw")["player_key"].to_dict() == {"DT": made, "NT": made}
        report = run(rows, 3)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [])
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS),
                                   stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_prospect_01a_removed_does_not_come_back_after_new_then_another_candidate_then_new(self, fuzzy_store):
        rows, run, made = self.a_player_with_three_rows_at_one_position()
        seeded = etl.read_table("dim_rookie_prospect")
        put_back("dim_rookie_prospect", seeded[seeded["player_key"].isin(["pk1", "pk2"])])
        kept = (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        assert etl.read_table(EMPTY_ALIAS).set_index("position_raw")["player_key"].to_dict() == {"DT": made, "NT": made}
        report = run(rows, 3)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [])
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table(EMPTY_ALIAS),
                                   stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def test_an_alias_of_that_player_that_is_really_gone_is_written_again(self, fuzzy_store):
        rows, run, made = self.a_player_with_three_rows_at_one_position()
        aliases = etl.read_table(EMPTY_ALIAS)
        put_back(EMPTY_ALIAS, aliases[aliases["position_raw"] != "NT"])
        report = run(rows, 3)
        assert (report["applied"], report["again"], report["refused"]) == (1, 1, [])
        assert etl.read_table(EMPTY_ALIAS).set_index("position_raw")["player_key"].to_dict() == {"DT": made, "NT": made}

    def test_a_key_with_an_open_row_that_is_not_a_new_player_leaves_the_applied_new_player_alone(self, fuzzy_store):
        rows = self.file_one_rookie_twice()
        before = etl.read_table("dim_rookie_prospect")
        run_fuzzy(rows)
        self.a_held_chain_takes_the_prospect_and_the_alias_away(rows, before)
        same = decision(apply.FUZZY, ("New Rookie", "src1"), T1, "same_player", did="a")
        report = run_fuzzy_later([same, rows[1]])
        assert (report["applied"], report["again"], report["refused"]) == (1, 0, [])
        assert len(etl.read_table("dim_rookie_prospect")) == 2
        assert etl.read_table(EMPTY_ALIAS).iloc[0].player_key == "pk1"
        assert stored(apply.FUZZY).set_index("source").loc["src2", "resolved_at"] == RUN

    def test_a_decision_the_checks_refuse_the_second_time_opens_its_row(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One", best="pk1"), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "same_player")]
        run_fuzzy(rows)
        seeded = etl.read_table("dim_rookie_prospect")
        put_back("dim_rookie_prospect", seeded[seeded["player_key"] != "pk1"])
        put_back(EMPTY_ALIAS, etl.read_table(EMPTY_ALIAS).iloc[0:0])
        lines = []
        report = apply.apply_fuzzy(decisions=decisions(*rows), now=LATER, out=lines.append)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [apply.REASON_GUESS_GONE])
        row = stored(apply.FUZZY).iloc[0]
        assert pd.isna(row.resolved_at) and row.resolution == "refused:d1:guess_gone" and row.created_at == T1
        assert lines[0].endswith("applied again 0") and "refused 1" in lines[0]

    def test_a_write_that_stands_is_not_applied_again_whichever_run_stamped_it(self, fuzzy_store):
        etl.file_queue(apply.FUZZY, fuzzy("A One"), apply.FUZZY_KEY, now=T1)
        rows = [decision(apply.FUZZY, ("A One", "src1"), T1, "same_player")]
        run_fuzzy(rows)
        before = (etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))
        report = run_fuzzy_later(rows)
        assert report["again"] == 0
        for was, now in zip(before, (etl.read_table(EMPTY_ALIAS), stored(apply.FUZZY))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_dynasty_write_a_reload_took_away_is_applied_again_and_a_second_run_changes_nothing(
            self, dynasty_store):
        etl.file_queue(apply.DYNASTY, dyn("DS|aaa"), apply.DYNASTY_KEY, now=T1)
        before = etl.read_table("dim_dynasty_crosswalk")
        rows = [decision(apply.DYNASTY, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        assert run_dynasty(rows)[0]["applied"] == 1
        put_back("dim_dynasty_crosswalk", before)
        report = run_dynasty_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (1, 1, [])
        assert crosswalk_row("DS|aaa").gsis_id == "G1"
        kept = (etl.read_table("dim_dynasty_crosswalk"), stored(apply.DYNASTY))
        assert run_dynasty_later(rows)["again"] == 0
        for was, now in zip(kept, (etl.read_table("dim_dynasty_crosswalk"), stored(apply.DYNASTY))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_dynasty_row_that_is_gone_while_its_source_has_others_is_lost_and_one_of_an_empty_source_is_not(
            self, dynasty_store):
        etl.file_queue(apply.DYNASTY, dyn("DS|aaa"), apply.DYNASTY_KEY, now=T1)
        rows = [decision(apply.DYNASTY, ("DS|aaa",), T1, "new_player")]
        run_dynasty(rows)
        both = etl.read_table("dim_dynasty_crosswalk")
        put_back("dim_dynasty_crosswalk", both[both["source_uid"] != "DS|aaa"])
        assert run_dynasty_later(rows)["again"] == 1
        assert crosswalk_row("DS|aaa").match_method == "new"
        only = etl.read_table("dim_dynasty_crosswalk")
        put_back("dim_dynasty_crosswalk", only[only["source"] == "KTC"])
        assert run_dynasty(rows)[0]["again"] == 0 and len(etl.read_table("dim_dynasty_crosswalk")) == 1

    def test_a_new_that_became_exact_and_an_id_a_notebook_replaced_stay_as_they_are(self, dynasty_store):
        etl.file_queue(apply.DYNASTY, pd.concat([dyn("DS|aaa"), dyn("DS|bbb")]), apply.DYNASTY_KEY, now=T1)
        rows = [decision(apply.DYNASTY, ("DS|aaa",), T1, "new_player", did="a"),
                decision(apply.DYNASTY, ("DS|bbb",), T1, "another_candidate", gsis="G1", did="b")]
        run_dynasty(rows)
        xw = etl.read_table("dim_dynasty_crosswalk").set_index("source_uid")
        xw.loc["DS|aaa", ["gsis_id", "match_method"]] = ["G3", "exact"]
        xw.loc["DS|bbb", ["gsis_id", "match_method"]] = ["G2", "manual"]
        put_back("dim_dynasty_crosswalk", xw.reset_index()[list(etl.read_table("dim_dynasty_crosswalk").columns)])
        report = run_dynasty_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [])
        assert (crosswalk_row("DS|aaa").gsis_id, crosswalk_row("DS|bbb").gsis_id) == ("G3", "G2")

    def test_a_dynasty_decision_refused_the_second_time_opens_its_row(self, dynasty_store):
        etl.file_queue(apply.DYNASTY, dyn("DS|aaa"), apply.DYNASTY_KEY, now=T1)
        before = etl.read_table("dim_dynasty_crosswalk")
        rows = [decision(apply.DYNASTY, ("DS|aaa",), T1, "another_candidate", gsis="G1")]
        run_dynasty(rows)
        taken = before.set_index("source_uid")
        taken.loc["DS|bbb", ["gsis_id", "match_method"]] = ["G1", "exact"]
        put_back("dim_dynasty_crosswalk", taken.reset_index()[list(before.columns)])
        report = run_dynasty_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (0, 0, [apply.REASON_HELD])
        row = stored(apply.DYNASTY).iloc[0]
        assert pd.isna(row.resolved_at) and row.resolution == "refused:d1:id_held"

    def test_a_fantrax_override_that_is_gone_is_applied_again_and_one_that_stands_is_not(self, fantrax_store):
        etl.file_queue(apply.FANTRAX, fantrax("s1aaa", "G1"), apply.FANTRAX_KEY, now=T1)
        rows = [decision(apply.FANTRAX, ("s1aaa",), T1, "same_player")]
        run_fantrax(rows)
        assert run_fantrax_later(rows)["again"] == 0
        put_back("dim_fantrax_crosswalk_override", etl.read_table("dim_fantrax_crosswalk_override").iloc[0:0])
        report = run_fantrax_later(rows)
        assert (report["applied"], report["again"], report["refused"]) == (1, 1, [])
        assert etl.read_table("dim_fantrax_crosswalk_override").loc[0, "gsis_id"] == "G1"
        assert stored(apply.FANTRAX).iloc[0].resolved_at == LATER

    def test_only_the_newest_applied_decision_of_a_key_is_looked_at(self, fantrax_store):
        etl.file_queue(apply.FANTRAX, fantrax("s1aaa", "G1"), apply.FANTRAX_KEY, now=T1)
        first = decision(apply.FANTRAX, ("s1aaa",), T1, "same_player", did="a")
        run_fantrax([first])
        etl.file_queue(apply.FANTRAX, fantrax("s1aaa", "G3"), apply.FANTRAX_KEY, now=T2)
        second = decision(apply.FANTRAX, ("s1aaa",), T2, "same_player", did="b")
        put_back("dim_fantrax_crosswalk_override", etl.read_table("dim_fantrax_crosswalk_override").iloc[0:0])
        report = apply.apply_fantrax(decisions=decisions(first, second), now=LATER, out=lambda line: None)
        assert (report["applied"], report["again"]) == (1, 0)
        assert etl.read_table("dim_fantrax_crosswalk_override").loc[0, "gsis_id"] == "G3"
        got = stored(apply.FANTRAX)
        assert got[got["created_at"] == T1].iloc[0].resolved_at == RUN

    def test_the_count_line_says_how_many_were_applied_again_and_holds_no_value(self, fantrax_store):
        etl.file_queue(apply.FANTRAX, fantrax("s1aaa", "G1"), apply.FANTRAX_KEY, now=T1)
        rows = [decision(apply.FANTRAX, ("s1aaa",), T1, "same_player")]
        run_fantrax(rows)
        put_back("dim_fantrax_crosswalk_override", etl.read_table("dim_fantrax_crosswalk_override").iloc[0:0])
        lines = []
        apply.apply_fantrax(decisions=decisions(*rows), now=LATER, out=lines.append)
        assert lines == ["[review-apply] review_fantrax_crosswalk: applied 1, refused 0, not sure 0, "
                         "decision on a closed row 0, applied again 1"]
        assert not any(value in line for line in lines for value in ("s1aaa", "G1"))


# --- #1106: a refused decision leaves its reason on the row that stays open -------------------------


def _fuzzy_undo():
    put_back(EMPTY_ALIAS, etl.read_table(EMPTY_ALIAS).iloc[0:0])
    prospects = etl.read_table("dim_rookie_prospect")
    put_back("dim_rookie_prospect", prospects[prospects["player_key"] != "pk1"])


def _without_g1():
    players = etl.read_table("dim_nfl_players")
    put_back("dim_nfl_players", players[players["gsis_id"] != "G1"])


def _fantrax_undo():
    put_back("dim_fantrax_crosswalk_override", etl.read_table("dim_fantrax_crosswalk_override").iloc[0:0])
    _without_g1()


def _dynasty_undo():
    crosswalk = etl.read_table("dim_dynasty_crosswalk")
    mine = crosswalk["source_uid"] == "DS|aaa"
    crosswalk.loc[mine, "gsis_id"] = None
    crosswalk.loc[mine, "match_method"] = "review"
    put_back("dim_dynasty_crosswalk", crosswalk)
    _without_g1()


QUEUES = {
    "fuzzy": types.SimpleNamespace(
        fixture="fuzzy_store", name=apply.FUZZY, keycols=apply.FUZZY_KEY, key=("A One", "src1"),
        plan=apply.plan_fuzzy, reads=apply.FUZZY_READS, apply=apply.apply_fuzzy,
        frame=lambda guess, score: fuzzy("A One", best=guess, score=score), same="pk1", other="pk2",
        bad=lambda did, withdrawn=False, created=T1: decision(
            apply.FUZZY, ("A One", "src1"), created, "another_candidate", pkey="nope", did=did, withdrawn=withdrawn),
        bad_reason=apply.REASON_NOT_PROSPECT,
        good=lambda did, created=T1: decision(apply.FUZZY, ("A One", "src1"), created, "same_player", did=did),
        undo=_fuzzy_undo, again_reason=apply.REASON_GUESS_GONE, values=("A One", "src1", "pk1", "pk2", "nope")),
    "fantrax": types.SimpleNamespace(
        fixture="fantrax_store", name=apply.FANTRAX, keycols=apply.FANTRAX_KEY, key=("s1aaa",),
        plan=apply.plan_fantrax, reads=apply.FANTRAX_READS, apply=apply.apply_fantrax,
        frame=lambda guess, score: fantrax("s1aaa", guess, score), same="G1", other="G3",
        bad=lambda did, withdrawn=False, created=T1: decision(
            apply.FANTRAX, ("s1aaa",), created, "another_candidate", gsis="G9", did=did, withdrawn=withdrawn),
        bad_reason="the gsis_id is not in dim_nfl_players and is not new",
        good=lambda did, created=T1: decision(apply.FANTRAX, ("s1aaa",), created, "same_player", did=did),
        undo=_fantrax_undo, again_reason="the gsis_id is not in dim_nfl_players and is not new",
        values=("s1aaa", "G9", "G1", "G3", "Made Up")),
    "dynasty": types.SimpleNamespace(
        fixture="dynasty_store", name=apply.DYNASTY, keycols=apply.DYNASTY_KEY, key=("DS|aaa",),
        plan=apply.plan_dynasty, reads=apply.DYNASTY_READS, apply=apply.apply_dynasty,
        frame=lambda guess, score: dyn("DS|aaa", key=guess, score=score), same=None, other="pk2",
        bad=lambda did, withdrawn=False, created=T1: decision(
            apply.DYNASTY, ("DS|aaa",), created, "same_player", did=did, withdrawn=withdrawn),
        bad_reason=apply.REASON_NO_GUESS,
        good=lambda did, created=T1: decision(apply.DYNASTY, ("DS|aaa",), created, "another_candidate",
                                              gsis="G1", did=did),
        undo=_dynasty_undo, again_reason=apply.REASON_NOT_REGISTRY, values=("DS|aaa", "aaa", "G1", "pk2")),
}


def mark(did, reason):
    return f"refused:{did}:{apply.REFUSAL_CODES[reason]}"


def file_row(q, guess="same", score=80, now=T1, empty=False):
    frame = q.frame(q.same if guess == "same" else q.other, score)
    etl.file_queue(q.name, frame.iloc[0:0] if empty else frame, q.keycols, now=now)


def run_queue(q, rows, now=RUN):
    return q.apply(decisions=decisions(*rows), now=now, out=lambda line: None)


def the_row(q, created=T1):
    got = stored(q.name)
    return got[got["created_at"] == created].iloc[0]


def not_sure(q, did="d2"):
    return decision(q.name, q.key, T1, "not_sure", did=did)


@pytest.fixture(params=sorted(QUEUES))
def queue(request):
    q = QUEUES[request.param]
    request.getfixturevalue(q.fixture)
    return q


class TestARefusedDecisionLeavesItsReason:
    def test_a_refused_decision_leaves_its_mark_on_the_open_row(self, queue):
        file_row(queue)
        report = run_queue(queue, [queue.bad("d1")])
        assert (report["applied"], report["refused"]) == (0, [queue.bad_reason])
        row = the_row(queue)
        assert pd.isna(row.resolved_at)
        assert row.resolution == mark("d1", queue.bad_reason)

    def test_no_value_of_a_row_stands_in_a_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        resolution = the_row(queue).resolution
        assert re.fullmatch(r"refused:d1:[a-z]+(_[a-z]+)*", resolution)
        assert not any(value in resolution for value in queue.values)

    def test_the_marks_of_a_run_are_in_the_stamps_and_the_log_is_unchanged(self, queue):
        file_row(queue)
        lines = []
        queue.apply(decisions=decisions(queue.bad("d1")), now=RUN, out=lines.append)
        assert lines[0].startswith(f"[review-apply] {queue.name}: applied 0, refused 1 (reasons in the run log)")
        assert lines[1] == f"[review-apply] {queue.name}: 1 refused: {queue.bad_reason}"

    def test_one_applied_later_leaves_applied_and_no_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        report = run_queue(queue, [queue.bad("d1", withdrawn=True), queue.good("d2")], now=LATER)
        assert (report["applied"], report["refused"]) == (1, [])
        row = the_row(queue)
        assert row.resolved_at == LATER and row.resolution.startswith("applied:")

    def test_a_withdrawn_decision_leaves_no_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        run_queue(queue, [queue.bad("d1", withdrawn=True)], now=LATER)
        row = the_row(queue)
        assert pd.isna(row.resolved_at) and pd.isna(row.resolution)

    def test_not_sure_leaves_no_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        report = run_queue(queue, [queue.bad("d1", withdrawn=True), not_sure(queue)], now=LATER)
        assert (report["not_sure"], report["refused"]) == (1, [])
        row = the_row(queue)
        assert pd.isna(row.resolved_at) and pd.isna(row.resolution)

    def test_a_second_decision_that_is_refused_too_leaves_its_own_id(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        run_queue(queue, [queue.bad("d1", withdrawn=True), queue.bad("d2")], now=LATER)
        assert the_row(queue).resolution == mark("d2", queue.bad_reason)

    def test_a_mark_that_is_right_already_is_not_written_again(self, queue):
        file_row(queue)
        first = etl.apply_review(queue.name, queue.plan, queue.reads, decisions=decisions(queue.bad("d1")), now=RUN)
        assert len(first.stamps) == 1
        before = stored(queue.name)
        second = etl.apply_review(queue.name, queue.plan, queue.reads, decisions=decisions(queue.bad("d1")), now=LATER)
        assert len(second.stamps) == 0 and second.report["refused"] == [queue.bad_reason]
        pd.testing.assert_frame_equal(before, stored(queue.name))

    def test_a_row_with_no_refusal_and_no_mark_is_never_written(self, queue):
        file_row(queue)
        made = etl.apply_review(queue.name, queue.plan, queue.reads, decisions=decisions(not_sure(queue)), now=RUN)
        assert len(made.stamps) == 0

    def test_a_decision_applied_before_and_refused_now_opens_its_row_with_the_mark(self, queue):
        file_row(queue)
        assert run_queue(queue, [queue.good("d1")])["applied"] == 1
        assert the_row(queue).resolution.startswith("applied:")
        queue.undo()
        report = run_queue(queue, [queue.good("d1")], now=LATER)
        assert (report["applied"], report["refused"]) == (0, [queue.again_reason])
        row = the_row(queue)
        assert pd.isna(row.resolved_at) and row.resolution == mark("d1", queue.again_reason)

    def test_the_filing_after_the_apply_step_with_the_same_guess_keeps_the_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        filed = etl.file_queue(queue.name, queue.frame(queue.same, 95), queue.keycols, now=T2)
        assert (filed["repeated"], filed["opened"], filed["changed"]) == (1, 0, 0)
        row = the_row(queue)
        assert (row.created_at, pd.isna(row.resolved_at), row.resolution) == (T1, True, mark("d1", queue.bad_reason))

    def test_the_filing_with_another_guess_closes_the_row_and_the_new_row_has_no_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        filed = etl.file_queue(queue.name, queue.frame(queue.other, 80), queue.keycols, now=T2)
        assert (filed["opened"], filed["changed"]) == (1, 1)
        got = stored(queue.name)
        assert list(got["resolution"].fillna("")) == [etl.GUESS_CHANGED, ""]
        assert list(got["resolved_at"].isna()) == [False, True]

    def test_a_row_not_raised_any_more_is_cleared_over_its_mark(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        etl.file_queue(queue.name, queue.frame(queue.same, 80).iloc[0:0], queue.keycols, now=T2)
        row = the_row(queue)
        assert (row.resolved_at, row.resolution) == (T2, "cleared")

    def test_the_mark_survives_a_filing_between_two_apply_steps_and_applies_after_a_new_decision(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        etl.file_queue(queue.name, queue.frame(queue.same, 90), queue.keycols, now=T2)
        report = run_queue(queue, [queue.bad("d1", withdrawn=True), queue.good("d2")], now=LATER)
        assert (report["applied"], report["refused"]) == (1, [])
        assert the_row(queue).resolution.startswith("applied:")

    def test_a_marked_row_is_open_for_every_reader(self, queue):
        file_row(queue)
        run_queue(queue, [queue.bad("d1")])
        assert etl.open_queue_rows(queue.name) == 1
        held = etl.open_review_rows(etl.read_table(queue.name), queue.keycols)
        assert len(held) == 1 and next(iter(held))[:-1] == queue.key
        pairs = apply._pairs(queue.name, queue.keycols, stored(queue.name), decisions(queue.bad("d1")),
                             apply.blank_report())
        assert [(d["decision_id"], again) for _, d, again in pairs] == [("d1", False)]


class TestAFantraxDecisionWithSeveralKinds:
    def test_the_first_kind_is_the_code_and_the_log_keeps_every_kind(self, fantrax_store):
        etl.file_queue(apply.FANTRAX, fantrax("s9zzz", "G9"), apply.FANTRAX_KEY, now=T1)
        lines = []
        apply.apply_fantrax(decisions=decisions(decision(apply.FANTRAX, ("s9zzz",), T1, "another_candidate",
                                                         gsis="G9", did="d1")), now=RUN, out=lines.append)
        kinds = ["the scorer_id is not in dim_fantrax_crosswalk",
                 "the gsis_id is not in dim_nfl_players and is not new"]
        assert lines[1] == f"[review-apply] review_fantrax_crosswalk: 1 refused: {'; '.join(kinds)}"
        assert stored(apply.FANTRAX).iloc[0].resolution == mark("d1", kinds[0])


class TestEveryReasonTheModuleCanGiveHasACode:
    def kinds_of_the_override_check(self):
        crosswalk = pd.DataFrame({"scorer_id": ["a", "b"], "gsis_id": ["G2", None]})
        players = pd.DataFrame({"gsis_id": ["G1", "G2"]})
        overrides = pd.DataFrame({"scorer_id": ["a", "c"], "gsis_id": ["G3", "G1"]})
        kinds = set()
        for scorer, gsis in (("zz", "G1"), ("b", "G9"), ("b", "G2"), ("b", "G1"), ("a", "G1")):
            kinds |= {kind for kind, _ in etl.crosswalk_override_issues(scorer, gsis, False, crosswalk, players,
                                                                         overrides)}
        return kinds

    def test_each_reason_constant_has_a_code(self):
        reasons = {name: value for name, value in vars(apply).items() if name.startswith("REASON_")}
        assert len(reasons) == 11
        assert [name for name, value in reasons.items() if value not in apply.REFUSAL_CODES] == []

    def test_each_kind_of_the_override_check_has_a_code(self):
        kinds = self.kinds_of_the_override_check()
        assert len(kinds) == 5
        assert sorted(k for k in kinds if k not in apply.REFUSAL_CODES) == []

    def test_a_new_kind_in_the_override_check_fails_here_until_it_has_a_case_and_a_code(self):
        assert inspect.getsource(etl.crosswalk_override_issues).count("problems.append(") == 4

    def test_a_code_is_one_short_word_group_with_no_colon_and_the_table_holds_nothing_else(self):
        reasons = {value for name, value in vars(apply).items() if name.startswith("REASON_")}
        assert set(apply.REFUSAL_CODES) == reasons | self.kinds_of_the_override_check()
        for code in apply.REFUSAL_CODES.values():
            assert re.fullmatch(r"[a-z]+(_[a-z]+)*", code), code
        assert len(set(apply.REFUSAL_CODES.values())) == len(apply.REFUSAL_CODES)

    def test_a_reason_with_no_code_is_stored_as_other_and_does_not_stop_the_run(self):
        assert apply._code("a sentence no one wrote down") == "other"
        assert "other" not in apply.REFUSAL_CODES.values()
