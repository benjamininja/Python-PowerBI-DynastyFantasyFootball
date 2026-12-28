"""#1079: the class year of a rookie source, and the repair of a stored one.
Made-up rows only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

import pandas as pd
import pytest

import etl_helpers as etl


@pytest.mark.parametrize("source, year", [
    ("WalterFootball", etl.CFG.rookie_class_year),
    ("WalterFootball_DL", etl.CFG.rookie_class_year),
    ("WalterFootball_OLB34", etl.CFG.rookie_class_year),
    ("DraftSharks", etl.CFG.draft_year),
    ("manual", etl.CFG.draft_year),
    ("", etl.CFG.draft_year),
])
def test_a_walterfootball_source_has_the_class_year_and_any_other_the_startup_year(source, year):
    assert etl.rookie_class_year(source) == year


def test_the_two_years_differ_so_the_function_has_something_to_choose():
    assert etl.CFG.rookie_class_year != etl.CFG.draft_year


def prospect(key, year, source="seed"):
    return {"player_key": key, "player_name": key, "source": source, "draft_year": year}


def rank(key, year, source="s"):
    return {"player_key": key, "source_name": source, "phase": "post_draft", "draft_year": year}


class TestRepair:
    def frames(self):
        prospects = pd.DataFrame([
            prospect("wrong", 2026), prospect("right", 2027), prospect("two", 2026), prospect("none", 2026),
            prospect("combine", 2026, "nflverse_combine"), prospect("noyear", None)])
        rankings = pd.DataFrame([
            rank("wrong", 2027), rank("wrong", 2027, "t"), rank("right", 2027),
            rank("two", 2026), rank("two", 2027, "t"), rank("combine", 2027), rank("combine", 2027, "t"),
            rank("noyear", 2027), rank("elsewhere", 2027)])
        return prospects, rankings

    def test_only_a_prospect_whose_rankings_are_all_of_another_class_changes(self):
        prospects, rankings = self.frames()
        fixed, count = etl.repair_prospect_draft_year(prospects, rankings)
        got = dict(zip(fixed["player_key"], fixed["draft_year"]))
        assert count == 2
        assert got["wrong"] == 2027 and got["noyear"] == 2027
        assert got["right"] == 2027 and got["two"] == 2026 and got["none"] == 2026 and got["combine"] == 2026

    def test_a_combine_prospect_keeps_his_class_and_one_of_another_source_gets_the_ranking_year(self):
        prospects = pd.DataFrame([prospect("c", 2026, "nflverse_combine"), prospect("f", 2026, "FantasyPros")])
        rankings = pd.DataFrame([rank("c", 2027), rank("f", 2027)])
        fixed, count = etl.repair_prospect_draft_year(prospects, rankings)
        assert count == 1 and dict(zip(fixed["player_key"], fixed["draft_year"])) == {"c": 2026, "f": 2027}

    def test_a_frame_with_no_source_column_is_repaired_as_any_other_source(self):
        prospects = pd.DataFrame([{"player_key": "x", "draft_year": 2026}])
        fixed, count = etl.repair_prospect_draft_year(prospects, pd.DataFrame([rank("x", 2027)]))
        assert count == 1 and fixed.loc[0, "draft_year"] == 2027

    def test_nothing_but_draft_year_changes_and_the_input_is_kept(self):
        prospects, rankings = self.frames()
        original = prospects.copy()
        fixed, _ = etl.repair_prospect_draft_year(prospects, rankings)
        pd.testing.assert_frame_equal(prospects, original)
        pd.testing.assert_frame_equal(fixed.drop(columns="draft_year"), original.drop(columns="draft_year"))
        assert fixed["draft_year"].dtype == original["draft_year"].dtype

    def test_a_second_pass_changes_nothing(self):
        prospects, rankings = self.frames()
        fixed, _ = etl.repair_prospect_draft_year(prospects, rankings)
        again, count = etl.repair_prospect_draft_year(fixed, rankings)
        assert count == 0
        pd.testing.assert_frame_equal(again, fixed)

    def test_no_rankings_or_no_prospects_change_nothing(self):
        prospects, rankings = self.frames()
        for p, r in ((prospects, rankings.iloc[0:0]), (prospects.iloc[0:0], rankings), (prospects, None)):
            assert etl.repair_prospect_draft_year(p, r)[1] == 0
