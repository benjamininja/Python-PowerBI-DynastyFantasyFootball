"""The team-name crosswalk (#770): etl_helpers' team-name match and
scripts/load_team_names.py (the seed and --apply), on made-up teams.

Every team name and id below is invented. The command runs against a
throwaway data dir; the capture file is built here in 04t's shape.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pytest

import etl_helpers as etl

_spec = importlib.util.spec_from_file_location("load_team_names", REPO / "scripts" / "load_team_names.py")
ln = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ln)

TEAMS = pd.DataFrame([("A01", "f1", "Team Alpha"), ("A02", "f2", "Team Bravo"), ("A03", "f3", "Team Charlie")],
                     columns=["team_key", "fantrax_team_id", "team_name"])


def aliases(*rows):
    return pd.DataFrame(rows, columns=["name_clean", "fantrax_team_id"])


class TestCleanTeamName:
    def test_trim_case_and_inner_spaces(self):
        assert etl.clean_team_name("  Team   ALPHA Club ") == "team alpha club"

    def test_anything_but_text_is_the_empty_name(self):
        assert etl.clean_team_name(None) == "" and etl.clean_team_name(float("nan")) == ""


class TestTeamNames:
    def test_the_crosswalk_and_the_current_names_resolve(self):
        known = etl.team_names(TEAMS, aliases(("old alpha", "f1")))
        assert known.lookup["old alpha"] == ("f1", "crosswalk")
        assert known.lookup["team bravo"] == ("f2", "current")
        assert ("old alpha", "f1") in known.known and not known.ambiguous

    def test_a_name_given_to_two_teams_resolves_to_neither(self):
        known = etl.team_names(TEAMS, aliases(("team bravo", "f1")))
        assert "team bravo" in known.ambiguous and "team bravo" not in known.lookup
        assert {("team bravo", "f1"), ("team bravo", "f2")} <= set(known.known)

    def test_a_row_of_a_team_id_no_longer_held_keeps_its_name_ambiguous(self):
        known = etl.team_names(TEAMS, aliases(("team bravo", "f9"), ("gone club", "f9")))
        assert "team bravo" in known.ambiguous and "team bravo" not in known.lookup
        assert "gone club" not in known.ambiguous and "gone club" not in known.lookup
        assert not {t for _, t in known.known} - {"f1", "f2", "f3"}

    def test_two_crosswalk_rows_keep_a_name_ambiguous_after_its_holder_renames(self):
        renamed = TEAMS.assign(team_name=["Team Omega", "Team Bravo", "Team Charlie"])
        known = etl.team_names(renamed, aliases(("team alpha", "f1"), ("team alpha", "f2")))
        assert "team alpha" in known.ambiguous and "team alpha" not in known.lookup


class TestMatchTeamName:
    KNOWN = [("alpha", "f1"), ("alpha two", "f1"), ("bravo", "f2"), ("charlie", "f3")]

    @pytest.fixture
    def scores(self, monkeypatch):
        table = {}
        monkeypatch.setattr(etl.fuzz, "token_sort_ratio", lambda a, b: table.get(b, 0))
        return table

    def test_ninety_or_more_is_taken(self, scores):
        scores.update({"alpha": 60, "alpha two": 92, "bravo": 75})
        assert etl.match_team_name("x", self.KNOWN) == etl.TeamMatch("f1", "guess_90", 92, "f1")

    def test_seventy_to_eighty_nine_goes_to_the_list_with_its_guess(self, scores):
        scores.update({"alpha": 89, "bravo": 69})
        assert etl.match_team_name("x", self.KNOWN) == etl.TeamMatch(None, "guess_70_89", 89, "f1")

    def test_under_seventy_goes_to_the_list_with_none(self, scores):
        scores.update({"alpha": 69, "bravo": 50})
        assert etl.match_team_name("x", self.KNOWN) == etl.TeamMatch(None, "no_guess", None, None)

    def test_two_teams_in_one_band_always_go_to_the_list(self, scores):
        scores.update({"alpha": 95, "bravo": 90})
        assert etl.match_team_name("x", self.KNOWN).reason == "two_teams"
        scores.update({"alpha": 80, "bravo": 70})
        assert etl.match_team_name("x", self.KNOWN) == etl.TeamMatch(None, "two_teams", 80, "f1")

    def test_a_runner_up_in_a_lower_band_does_not_stop_the_guess(self, scores):
        scores.update({"alpha": 91, "bravo": 89})
        assert etl.match_team_name("x", self.KNOWN).fantrax_team_id == "f1"

    def test_the_real_scorer_takes_a_one_letter_slip(self):
        known = etl.team_names(TEAMS).known
        assert etl.match_team_name("Team Alphaa", known).fantrax_team_id == "f1"
        assert etl.match_team_name("Zulu Club", known).reason == "no_guess"


def capture(path: Path, cells):
    """One 04t capture file of one page, a row per (key, teamId, content)."""
    rows = [{"txSetId": f"t{i}", "cells": [{"key": k, "teamId": t, "content": c}]}
            for i, (k, t, c) in enumerate(cells)]
    path.write_text(json.dumps([{"responses": [{"data": {"table": {"rows": rows}}}]}]), encoding="utf-8")


@pytest.fixture
def store(tmp_path, monkeypatch):
    data = tmp_path / "data"
    (data / "raw").mkdir(parents=True)
    TEAMS.assign(conference="A").to_parquet(data / "dim_fantasy_teams.parquet", index=False)
    monkeypatch.setattr(etl.CFG, "data_dir", str(data))
    monkeypatch.setattr(ln.rt, "TXN_GLOB", str(data / "raw" / "fantrax_txn_history_*.json"))
    monkeypatch.setattr(ln, "REVIEW_PATH", tmp_path / "review_team_names.csv")
    return data


def crosswalk(data):
    return pd.read_parquet(data / f"{etl.TEAM_ALIAS_TABLE}.parquet").set_index("name_clean")


def pairs(data):
    """The stored (name_clean, fantrax_team_id) pairs."""
    table = pd.read_parquet(data / f"{etl.TEAM_ALIAS_TABLE}.parquet")
    return set(zip(table["name_clean"], table["fantrax_team_id"]))


def store_rows(*rows):
    """Crosswalk rows (name_clean, fantrax_team_id, decision) into the temp store."""
    etl.write_table(etl.TEAM_ALIAS_TABLE, ln._frame(
        [(n, t, d, None, "test", pd.Timestamp("2026-11-28", tz="UTC")) for n, t, d in rows]))


class TestSeed:
    def test_the_current_names_seed_with_no_capture(self, store, capsys):
        counts = ln.main([])
        table = crosswalk(store)
        assert sorted(table.index) == ["team alpha", "team bravo", "team charlie"]
        assert set(table["decision"]) == {"seed"} and set(table["source"]) == {"dim_fantasy_teams"}
        assert counts["new"] == 3 and "no 04t capture" in capsys.readouterr().out

    def test_the_capture_adds_an_earlier_name_beside_its_id(self, store):
        capture(store / "raw" / "fantrax_txn_history_2026.json",
                [("team", "f1", "Old Alpha"), ("from", "f2", "Team Bravo"), ("to", "f9", "Gone Team"),
                 ("date", None, "Mon Jul 13, 2026, 4:24PM")])
        counts = ln.main([])
        table = crosswalk(store)
        assert table.loc["old alpha", "fantrax_team_id"] == "f1"
        assert table.loc["old alpha", "source"] == "txn_capture"
        assert table.loc["team bravo", "source"] == "dim_fantasy_teams"
        assert counts["unknown_id"] == 1 and "gone team" not in table.index

    def test_a_name_the_capture_gives_one_team_while_another_holds_it_is_stored_for_both(self, store, capsys):
        capture(store / "raw" / "fantrax_txn_history_2026.json", [("team", "f2", "Team Alpha")])
        counts = ln.main([])
        assert {("team alpha", "f1"), ("team alpha", "f2")} <= pairs(store)
        assert counts["two_teams"] == 1 and "1 name(s) held for two teams" in capsys.readouterr().out
        stored = pd.read_parquet(store / f"{etl.TEAM_ALIAS_TABLE}.parquet")
        assert "team alpha" in etl.team_names(TEAMS, stored).ambiguous
        renamed = TEAMS.assign(team_name=["Team Omega", "Team Bravo", "Team Charlie"])
        assert "team alpha" in etl.team_names(renamed, stored).ambiguous

    def test_a_name_stored_for_its_holder_gains_a_second_team_from_a_later_capture(self, store):
        ln.main([])
        assert ("team bravo", "f2") in pairs(store)
        capture(store / "raw" / "fantrax_txn_history_2026.json", [("to", "f3", "Team Bravo")])
        counts = ln.main([])
        assert counts["new"] == 1 and counts["two_teams"] == 1
        assert {("team bravo", "f2"), ("team bravo", "f3")} <= pairs(store)
        stored = pd.read_parquet(store / f"{etl.TEAM_ALIAS_TABLE}.parquet")
        assert "team bravo" in etl.team_names(TEAMS, stored).ambiguous

    def test_the_seed_is_idempotent_and_never_changes_a_stored_row(self, store):
        store_rows(("team bravo", "f3", "owner"))
        first = ln.main([])
        before = pd.read_parquet(store / f"{etl.TEAM_ALIAS_TABLE}.parquet")
        second = ln.main([])
        pd.testing.assert_frame_equal(pd.read_parquet(store / f"{etl.TEAM_ALIAS_TABLE}.parquet"), before)
        assert first["new"] == 3 and first["two_teams"] == 1
        assert second["new"] == 0 and second["stored"] == 3 and second["two_teams"] == 1
        owner = before[before["decision"] == "owner"]
        assert list(zip(owner["name_clean"], owner["fantrax_team_id"])) == [("team bravo", "f3")]

    def test_no_two_team_name_says_so_and_asks_for_nothing(self, store, capsys):
        counts = ln.main([])
        out = capsys.readouterr().out
        assert counts["two_teams"] == 0 and "0 name(s) held for two teams" in out and "#819" not in out

    def test_the_output_names_no_team(self, store, capsys):
        capture(store / "raw" / "fantrax_txn_history_2026.json", [("team", "f1", "Old Alpha")])
        ln.main([])
        out = capsys.readouterr().out
        for value in ("Alpha", "alpha", "Bravo", "f1", "f2", "A01"):
            assert value not in out


def review_file(path: Path, rows):
    pd.DataFrame(rows, columns=etl.TEAM_NAME_REVIEW_COLS).to_csv(path, index=False)


class TestApply:
    def test_a_filled_row_is_owner_and_an_untouched_guess_is_guess(self, store):
        review_file(ln.REVIEW_PATH, [
            ("Zulu Club", 3, "no_guess", None, None, None, "f2"),
            ("Team Alphaa", 1, "guess_90", "A01", "Team Alpha", 95, "f1"),
            ("Team Charly", 2, "guess_70_89", "A03", "Team Charlie", 80, ""),
        ])
        counts = ln.main(["--apply"])
        table = crosswalk(store)
        assert table.loc["zulu club", "decision"] == "owner" and table.loc["zulu club", "fantrax_team_id"] == "f2"
        assert table.loc["team alphaa", "decision"] == "guess" and table.loc["team alphaa", "score"] == 95
        assert "team charly" not in table.index
        assert counts["owner"] == 1 and counts["guess"] == 1 and counts["blank"] == 1

    def test_a_guess_the_owner_changed_is_his(self, store):
        review_file(ln.REVIEW_PATH, [("Team Alphaa", 1, "guess_90", "A01", "Team Alpha", 95, "f3")])
        ln.main(["--apply"])
        assert crosswalk(store).loc["team alphaa", "decision"] == "owner"

    def test_an_unknown_id_or_a_name_given_two_ids_is_refused(self, store):
        review_file(ln.REVIEW_PATH, [("Zulu Club", 1, "no_guess", None, None, None, "f9"),
                                     ("Yankee", 1, "no_guess", None, None, None, "f1"),
                                     ("YANKEE ", 1, "no_guess", None, None, None, "f2")])
        counts = ln.main(["--apply"])
        assert counts["unknown_id"] == 1 and counts["two_ids"] == 2
        assert not (store / f"{etl.TEAM_ALIAS_TABLE}.parquet").exists()

    @pytest.mark.parametrize("decision", ["owner", "guess"])
    def test_a_correction_replaces_the_one_owner_or_guess_row_and_twice_changes_nothing(self, store, decision):
        store_rows(("zulu club", "f1", decision))
        review_file(ln.REVIEW_PATH, [("Zulu Club", 1, "no_guess", None, None, None, "f2")])
        counts = ln.main(["--apply"])
        assert counts["replaced"] == 1 and counts["added"] == 0
        assert pairs(store) == {("zulu club", "f2")}
        assert crosswalk(store).loc["zulu club", "decision"] == "owner"
        assert ln.main(["--apply"])["unchanged"] == 1 and pairs(store) == {("zulu club", "f2")}

    def test_an_answer_that_gives_a_seed_name_another_team_is_a_second_row(self, store):
        ln.main([])
        review_file(ln.REVIEW_PATH, [("Team Bravo", 1, "two_teams", None, None, None, "f3")])
        counts = ln.main(["--apply"])
        assert counts["added"] == 1 and counts["replaced"] == 0
        assert {("team bravo", "f2"), ("team bravo", "f3")} <= pairs(store)
        seed = crosswalk(store).loc["team bravo"].set_index("fantrax_team_id")
        assert seed.loc["f2", "decision"] == "seed" and seed.loc["f3", "decision"] == "owner"

    def test_a_name_the_crosswalk_holds_for_two_teams_is_refused_and_counted(self, store, capsys):
        store_rows(("yankee", "f1", "seed"), ("yankee", "f2", "owner"))
        review_file(ln.REVIEW_PATH, [("Yankee", 1, "two_teams", None, None, None, "f3"),
                                     ("Yankee", 1, "two_teams", None, None, None, "f3")])
        counts = ln.main(["--apply"])
        assert counts["two_teams"] == 2 and counts["owner"] == 0
        assert pairs(store) == {("yankee", "f1"), ("yankee", "f2")}
        out = capsys.readouterr().out
        assert "2 row(s) of a name held for two teams" in out
        for value in ("Yankee", "yankee", "f1", "f2", "f3"):
            assert value not in out

    def test_a_name_one_row_gives_one_team_while_another_holds_it_now_is_refused(self, store):
        store_rows(("zulu club", "f1", "owner"))
        TEAMS.assign(conference="A", team_name=["Team Alpha", "Zulu Club", "Team Charlie"]).to_parquet(
            store / "dim_fantasy_teams.parquet", index=False)
        review_file(ln.REVIEW_PATH, [("Zulu Club", 1, "two_teams", None, None, None, "f2")])
        counts = ln.main(["--apply"])
        assert counts["two_teams"] == 1 and counts["replaced"] == 0 and counts["owner"] == 0
        assert pairs(store) == {("zulu club", "f1")}

    def test_no_list_stops_with_a_message(self, store):
        with pytest.raises(SystemExit, match="no review_team_names.csv"):
            ln.main(["--apply"])
