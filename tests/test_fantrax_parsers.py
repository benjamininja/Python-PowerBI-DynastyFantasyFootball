"""Parser tests on generated Fantrax fixtures (#115, ADR-0008 amendment
decision 13).

Fixtures in tests/fixtures/fantrax/ are cut from real data/raw payloads by
scripts/make_fixtures.py (allowlisted keys only). When Fantrax changes shape,
regenerate them in a PR; a failure here is the shape drift showing up.

Covered today: 04a player_stats_to_frame, 04u build_future_picks, 04p
getLeagueInfo (periods + divisions), 04r public getTeamRosters, 04s schedule
helpers, per-period requests, live scoring and matchups, 02d draft results +
transaction history. Standings have no parser: #118 built no standings table.
"""
import copy
import importlib
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import pandas as pd
import pytest

import etl_checks as ec

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "fantrax"

fx = importlib.import_module("04a_fantrax_weekly_scrape")
fs = importlib.import_module("04s_fantrax_inseason_capture")
fu = importlib.import_module("04u_fantrax_public_api")
lg = importlib.import_module("04p_fantrax_league_info")
rs = importlib.import_module("04r_fantrax_roster_state")
rt = importlib.import_module("02d_fact_roster_transactions")


def _load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def no_crosswalk(monkeypatch):
    """Parsers join dim_fantrax_crosswalk from data/; pin it for determinism."""
    monkeypatch.setattr(fx, "_load_crosswalk", lambda cfg: {"06jdx": ("00-TEST", "pk-test")})


class TestPlayerStats:
    @pytest.fixture
    def df(self, no_crosswalk):
        return fx.player_stats_to_frame(_load("playerstats_page.json"), fx.CFG, 2026, "01")

    def test_rows_and_grain(self, df):
        # 5 active offense + 4 defense rows, minus the (N/A) row and the
        # offense/defense duplicate.
        assert len(df) == 8
        assert df["scorer_id"].is_unique
        assert (df["season"] == 2026).all() and (df["week"] == "01").all()

    def test_inactive_filtered(self, df):
        assert "040id" not in set(df["scorer_id"])          # teamShortName "(N/A)"

    def test_dual_eligible_first_occurrence_wins(self, df):
        row = df.set_index("scorer_id").loc["060sm"]
        assert row["position_raw"] == "WR,DB"                 # <b> tags stripped
        assert row["fpts"] == pytest.approx(15.40)            # offense page's row

    def test_header_mapped_columns(self, df):
        row = df.set_index("scorer_id").loc["06jdx"]
        assert (row["salary"], row["fpts"], row["games_played"], row["age"]) == (
            15460000.0, pytest.approx(56.76), 1, 24)
        assert (row["gsis_id"], row["player_key"]) == ("00-TEST", "pk-test")
        assert df.set_index("scorer_id").loc["074yk", "is_rookie"]

    def test_universe_check_runs(self, df):
        # Multi-eligible players count under each position ("DL,LB" -> LB too).
        verdict = fx.check_universe(df, minimums={"QB": 4, "LB": 3})
        assert verdict == {"LB": (3, 3, True), "QB": (3, 4, False)}

    def test_rank_derived_when_not_served(self, df):
        # BY_DATE pull: no scorer.rank, so Rk is FPts order across both pages.
        assert df.set_index("scorer_id")["overall_rank"].to_dict() == {
            "06jdx": 1, "06anq": 2, "04mnz": 3, "06amz": 4,
            "05rlj": 5, "074yk": 6, "04cap": 7, "060sm": 8}

    def test_served_rank_wins(self, no_crosswalk):
        # YEAR_TO_DATE pull: Fantrax's pool-wide Rk, not a re-rank of these rows.
        df = fx.player_stats_to_frame(
            _load("playerstats_page_ranked.json"), fx.CFG, 2025, "YTD").set_index("scorer_id")
        assert df["overall_rank"].to_dict() == {
            "06jdy": 1, "04mnz": 2, "048xf": 3, "01cdj": 4,
            "060sm": 762, "04ca0": 99, "04zv3": 117, "060jq": 143}
        assert df.loc["060sm", "fpts"] == pytest.approx(78.15)    # offense page's row
        # Rk at header index 0 shifts every column; shortName mapping still holds.
        row = df.loc["06jdy"]
        assert (row["percent_drafted"], row["games_played"], row["age"]) == (100.0, 17, 23)
        assert "adp" not in df.columns

    def test_fpts_rank_rule(self):
        # Zero / missing FPts are unranked; ties keep input order.
        scored = [("a", 5.0), ("b", 0.0), ("c", 5.0), ("d", None), ("e", 9.0)]
        assert fx._fpts_rank(scored) == {"e": 1, "a": 2, "c": 3}


class TestFuturePicks:
    @pytest.fixture
    def raw(self):
        return _load("public_draftpicks.json")

    @pytest.fixture
    def teams(self, raw):
        ids = sorted({p["originalOwnerTeamId"] for p in raw["futureDraftPicks"]})
        return pd.DataFrame({"fantrax_team_id": ids, "team_key": ["T1", "T2"],
                             "division": ["Riddell", "Wilson"]})

    def test_build(self, raw, teams):
        df = fu.build_future_picks(raw, teams)
        assert len(df) == len(raw["futureDraftPicks"]) == 20
        assert df["pick_ref"].is_unique
        assert int((df["original_owner"] != df["current_owner"]).sum()) == 1
        assert set(df["division_id"]) == set(fu.DIVISION_IDS_BY_LEAGUE[fu.FX_CFG.fantrax_league_id].values())
        assert not df["is_slotted"].any() and not df["is_made"].any()
        assert set(df["draft_season"]) == {"2027-2028", "2028-2029"}

    def test_the_fixture_is_whole(self, raw, teams):
        fu.check_reply(raw, teams, n_teams=2)

    def test_a_team_the_table_lacks_is_refused(self, raw, teams):
        raw["futureDraftPicks"][0]["currentOwnerTeamId"] = "zzzunknownteam"
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.check_reply(raw, teams, n_teams=2)
        assert (e.value.kind, e.value.count) == ("unknown_team", 1)

    def test_a_table_short_of_teams_is_refused(self, raw, teams):
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.check_reply(raw, teams, n_teams=28)
        assert (e.value.kind, e.value.count) == ("unknown_team", 26)

    def test_a_pick_twice_is_refused(self, raw, teams):
        raw["futureDraftPicks"].append(dict(raw["futureDraftPicks"][0]))
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.check_reply(raw, teams, n_teams=2)
        assert (e.value.kind, e.value.count) == ("duplicate_pick", 1)

    def test_a_season_short_of_picks_is_refused(self, raw, teams):
        del raw["futureDraftPicks"][0]
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.check_reply(raw, teams, n_teams=2)
        assert (e.value.kind, e.value.count) == ("season_not_whole", 1)

    def test_a_season_with_a_sixth_round_is_refused(self, raw, teams):
        raw["futureDraftPicks"].append({**raw["futureDraftPicks"][0], "round": 6})
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.check_reply(raw, teams, n_teams=2)
        assert (e.value.kind, e.value.count) == ("season_not_whole", 1)

    def test_a_reply_with_no_pick_is_refused_by_name_before_anything_is_built(self, raw, teams):
        for empty in ([], None):
            raw["futureDraftPicks"] = empty
            with pytest.raises(fu.PickReplyRefused) as e:
                fu.check_reply(raw, teams, n_teams=2)
            assert (e.value.kind, e.value.count) == ("empty_reply", 0)

    def test_a_new_pick_year_with_its_season_is_whole_and_built(self, raw, teams):
        raw["futureDraftPicks"] += [{**p, "year": 2029} for p in raw["futureDraftPicks"] if p["year"] == 2028]
        seasons = {"2026-2027", "2027-2028", "2028-2029", "2029-2030"}
        fu.check_reply(raw, teams, n_teams=2, seasons=seasons)
        df = fu.build_future_picks(raw, teams)
        assert set(df["draft_season"]) == {"2027-2028", "2028-2029", "2029-2030"}

    def test_a_pick_year_with_no_season_in_dim_season_is_refused(self, raw, teams):
        raw["futureDraftPicks"] += [{**p, "year": 2029} for p in raw["futureDraftPicks"] if p["year"] == 2028]
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.check_reply(raw, teams, n_teams=2, seasons={"2026-2027", "2027-2028", "2028-2029"})
        assert (e.value.kind, e.value.count) == ("season_missing", 1)

    def test_the_division_id_comes_from_the_reply_first(self, raw, teams):
        first = teams["fantrax_team_id"][0]
        for p in raw["futureDraftPicks"]:
            p["divisionId"] = "reply-a" if p["originalOwnerTeamId"] == first else "reply-b"
        stored = pd.DataFrame({"original_owner": ["T1"], "division_id": ["stored-a"]})
        assert fu.division_ids(raw, teams, stored) == {"Riddell": "reply-a", "Wilson": "reply-b"}

    def test_the_division_id_comes_from_the_stored_table_before_the_typed_ones(self, raw, teams):
        stored = pd.DataFrame({"original_owner": ["T1", "T2"], "division_id": ["stored-a", "stored-b"]})
        ids = fu.division_ids(raw, teams, stored)
        assert ids == {"Riddell": "stored-a", "Wilson": "stored-b"}
        assert set(fu.build_future_picks(raw, teams, ids)["division_id"]) == {"stored-a", "stored-b"}

    def test_a_division_with_two_stored_ids_is_not_held_and_takes_the_typed_one(self, raw, teams):
        stored = pd.DataFrame({"original_owner": ["T1", "T1"], "division_id": ["x", "y"]})
        typed = fu.DIVISION_IDS_BY_LEAGUE[fu.FX_CFG.fantrax_league_id]
        assert fu.division_ids(raw, teams, stored)["Riddell"] == typed["Riddell"]

    def test_the_typed_ids_stand_when_nothing_else_holds_them(self, raw, teams):
        typed = fu.DIVISION_IDS_BY_LEAGUE[fu.FX_CFG.fantrax_league_id]
        assert fu.division_ids(raw, teams, None) == typed

    def test_another_league_id_stops_when_nothing_else_holds_the_ids(self, raw, teams):
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.division_ids(raw, teams, None, league_id="renewed-league")
        assert (e.value.kind, e.value.count) == ("division_id_unknown", 2)

    def test_a_division_the_typed_ids_lack_stops_by_its_count(self, raw, teams):
        with pytest.raises(fu.PickReplyRefused) as e:
            fu.division_ids(raw, teams.assign(division=["Riddell", "Other"]), None)
        assert (e.value.kind, e.value.count) == ("division_id_unknown", 1)

    def test_owner_changes_count_against_the_stored_table(self, raw, teams):
        df = fu.build_future_picks(raw, teams)
        stored = df[["pick_ref", "current_owner"]].copy()
        stored.loc[stored.index[:3], "current_owner"] = "T-other"
        assert fu.count_owner_changes(df, stored) == 3
        assert fu.count_owner_changes(df, df[["pick_ref", "current_owner"]]) == 0
        assert fu.count_owner_changes(df, None) == 0


class TestFuturePicksRun:
    @pytest.fixture
    def run(self, monkeypatch, tmp_path):
        raw = _load("public_draftpicks.json")
        ids = sorted({p["originalOwnerTeamId"] for p in raw["futureDraftPicks"]})
        teams = pd.DataFrame({"fantrax_team_id": ids, "team_key": ["T1", "T2"],
                              "division": ["Riddell", "Wilson"]})
        state = {"raw": raw, "teams": teams, "stored": None, "writes": [],
                 "seasons": ["2026-2027", "2027-2028", "2028-2029"],
                 "published": ["2026-2027", "2027-2028", "2028-2029"]}

        def read(name):
            if name == "dim_fantasy_teams":
                return state["teams"]
            if name == "dim_season":
                return pd.DataFrame({"season_id": state["seasons"]})
            if state["stored"] is None:
                raise fu.TableNotFound(name)
            return state["stored"]

        def get(method, league_id, expect=()):
            if isinstance(state["raw"], Exception):
                raise state["raw"]
            return state["raw"]

        def read_published(name, data_dir=None):
            assert name == "dim_season" and data_dir == fu.DATA
            return pd.DataFrame({"season_id": state["published"]})

        monkeypatch.setattr(fu, "read_table", read)
        monkeypatch.setattr(fu, "read_stored", read_published)
        monkeypatch.setattr(fu, "fantrax_public_get", get)
        monkeypatch.setattr(fu, "write_table",
                            lambda name, df, **kw: state["writes"].append((name, df, kw)) or len(df))
        monkeypatch.setattr(fu.FX_CFG, "raw_dir", str(tmp_path / "no" / "raw"))
        state["raw_dir"] = tmp_path / "no" / "raw"
        return state

    def test_it_writes_the_table_and_prints_counts_only(self, run, capsys):
        full = fu.build_future_picks(run["raw"], run["teams"])
        run["stored"] = full.assign(current_owner="T-before")
        assert fu.main(n_teams=2) == 0
        out = capsys.readouterr().out
        assert out == ("[ok] fact_draft_pick_future: 20 picks written, 1 held by another team "
                       "than their first owner, 20 changed owner against the stored table, "
                       "0 stored draft seasons kept that the reply no longer holds\n")
        (name, df, kw), = run["writes"]
        assert name == "fact_draft_pick_future" and len(df) == 20
        assert kw == {"mode": "replace_partition", "keys": ("draft_season",)}
        for secret in ("brkcyuhbmmyzna5f", "s6y6g0eamo6p5bqg", "T1", "T2"):
            assert secret not in out

    def test_the_ok_line_counts_the_stored_draft_seasons_the_reply_no_longer_holds(self, run, capsys):
        full = fu.build_future_picks(run["raw"], run["teams"])
        gone = full.iloc[:2].assign(draft_season="2026-2027", pick_ref=["2026|T1|1", "2026|T1|2"])
        run["stored"] = pd.concat([full, gone], ignore_index=True)
        assert fu.main(n_teams=2) == 0
        assert capsys.readouterr().out.endswith(
            "0 changed owner against the stored table, "
            "1 stored draft seasons kept that the reply no longer holds\n")
        (name, df, kw), = run["writes"]
        assert "2026-2027" not in set(df["draft_season"])

    def test_a_reply_with_no_pick_prints_empty_reply_and_builds_nothing(self, run, capsys, monkeypatch):
        monkeypatch.setattr(fu, "build_future_picks", lambda *a, **k: pytest.fail("nothing is built"))
        run["raw"] = {"futureDraftPicks": []}
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=empty_reply count=0\n"
        assert run["writes"] == []

    def test_a_new_pick_year_is_written_like_any_other(self, run, capsys):
        picks = run["raw"]["futureDraftPicks"]
        picks += [{**p, "year": 2029} for p in picks if p["year"] == 2028]
        run["seasons"].append("2029-2030")
        run["published"].append("2029-2030")
        assert fu.main(n_teams=2) == 0
        (name, df, kw), = run["writes"]
        assert set(df["draft_season"]) == {"2027-2028", "2028-2029", "2029-2030"} and len(df) == 30
        assert " 30 picks written" in capsys.readouterr().out

    def test_a_season_the_store_holds_and_the_published_copy_lacks_is_refused_and_nothing_is_written(
            self, run, capsys):
        picks = run["raw"]["futureDraftPicks"]
        picks += [{**p, "year": 2029} for p in picks if p["year"] == 2028]
        run["seasons"].append("2029-2030")
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=season_missing count=1\n"
        assert run["writes"] == []

    def test_a_new_pick_year_with_no_season_stops_with_one_line_and_writes_nothing(self, run, capsys):
        picks = run["raw"]["futureDraftPicks"]
        picks += [{**p, "year": 2029} for p in picks if p["year"] == 2028]
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=season_missing count=1\n"
        assert run["writes"] == []

    @pytest.mark.parametrize("kind", ["no_key", "refused", "no_answer", "unreadable"])
    def test_each_cause_of_a_failed_call_prints_its_own_kind_and_never_its_message(self, run, capsys, kind):
        run["raw"] = fu.FantraxPublicError(kind, "message with key abc123 and team brkcyuhbmmyzna5f")
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == f"[error] kind={kind} count=1\n"
        assert run["writes"] == []

    def test_a_league_id_the_division_ids_do_not_belong_to_stops_the_step(self, run, capsys, monkeypatch):
        monkeypatch.setattr(fu.FX_CFG, "fantrax_league_id", "renewed-league")
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=division_id_unknown count=2\n"
        assert run["writes"] == []

    def test_the_raw_folder_is_made_when_it_is_missing(self, run):
        assert not run["raw_dir"].exists()
        assert fu.main(n_teams=2) == 0
        assert (run["raw_dir"] / "fantrax_public_draftpicks.json").exists()

    def test_a_reply_not_whole_writes_nothing_and_prints_one_line(self, run, capsys):
        del run["raw"]["futureDraftPicks"][0]
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=season_not_whole count=1\n"
        assert run["writes"] == []

    def test_an_unknown_team_and_a_pick_twice_print_their_kind(self, run, capsys):
        run["raw"]["futureDraftPicks"][0]["originalOwnerTeamId"] = "zzzunknownteam"
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=unknown_team count=1\n"
        run["raw"] = _load("public_draftpicks.json")
        run["raw"]["futureDraftPicks"].append(dict(run["raw"]["futureDraftPicks"][0]))
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=duplicate_pick count=1\n"
        assert run["writes"] == []

    def test_any_other_error_prints_its_class_and_no_message(self, run, capsys):
        run["raw"] = RuntimeError("Fantrax public getDraftPicks: error body (key abc123 team brkcyuhbmmyzna5f)")
        assert fu.main(n_teams=2) == 1
        assert capsys.readouterr().out == "[error] kind=RuntimeError count=1\n"
        assert run["writes"] == []


class TestLeagueInfo:
    NOW = pd.Timestamp("2026-10-03T12:00:00Z")           # inside period 4

    @pytest.fixture
    def raw(self):
        return _load("league_info.json")

    @pytest.fixture
    def periods(self, raw):
        return lg.parse_scoring_periods(raw, self.NOW).set_index("period")

    @pytest.fixture
    def teams(self, raw):
        info = raw["teamInfo"]
        return pd.DataFrame({
            "fantrax_team_id": list(info),
            "conference": ["A" if t["division"].strip() == "Riddell" else "B"
                           for t in info.values()]})

    def test_every_period_of_the_season(self, periods):
        assert list(periods.index) == list(range(1, 18))
        assert (periods["season_id"] == "2026-2027").all()

    def test_bounds_and_league_days(self, periods):
        p1 = periods.loc[1]
        assert p1["start_at"] == pd.Timestamp("2026-09-10T00:20:00Z")
        assert p1["end_at"] == pd.Timestamp("2026-09-18T00:14:59Z")
        # The dates are days on the Eastern clock, not UTC days.
        assert (p1["start_date"], p1["end_date"]) == (
            pd.Timestamp("2026-09-09"), pd.Timestamp("2026-09-17"))
        # Period 8 ends after the clocks go back: 20:14:59 at -0500.
        assert periods.loc[8, "end_at"] == pd.Timestamp("2026-11-06T01:14:59Z")
        assert periods.loc[8, "end_date"] == pd.Timestamp("2026-11-05")

    def test_neighbours_share_a_day_but_not_an_instant(self, periods):
        assert periods.loc[1, "end_date"] == periods.loc[2, "start_date"]
        assert periods.loc[1, "end_at"] < periods.loc[2, "start_at"]

    def test_is_playoff_from_the_first_playoff_period(self, periods):
        assert not periods.loc[:12, "is_playoff"].any()
        assert periods.loc[13:, "is_playoff"].all()

    def test_states_at_a_fixed_instant(self, periods):
        state = periods["update_set_state"]
        assert list(state.loc[1:3]) == ["closing"] * 3 and state.loc[4] == "open"
        assert state.loc[5:].isna().all()                 # not started, or playoff
        assert periods["closed_at"].isna().all()

    def test_schema_matches_the_registry(self, raw):
        import etl_checks as ec
        declared = {c["name"]: c["dtype"]
                    for c in ec.load_registry()["dim_scoring_period"]["columns"]}
        df = lg.parse_scoring_periods(raw, self.NOW)
        assert {c: str(t) for c, t in df.dtypes.items()} == declared

    def test_divisions_strip_fantrax_padding(self, raw, teams):
        assert any(t["division"] != t["division"].strip() for t in raw["teamInfo"].values())
        df = lg.parse_divisions(raw, teams, "2026-2027")
        assert df.to_dict("records") == [
            {"season_id": "2026-2027", "conference": "A", "division_name": "Riddell"},
            {"season_id": "2026-2027", "conference": "B", "division_name": "Wilson"}]

    def test_division_in_two_conferences_raises(self, raw, teams):
        teams.loc[0, "conference"] = "B" if teams.loc[0, "conference"] == "A" else "A"
        with pytest.raises(ValueError, match="not one-to-one"):
            lg.parse_divisions(raw, teams, "2026-2027")


class TestPublicRosters:
    DAY = pd.Timestamp("2026-10-04")
    CONTRACTS = {"Minor", "1st", "FA"}

    @pytest.fixture
    def raw(self):
        return _load("public_rosters.json")

    @pytest.fixture
    def teams(self, raw):
        return pd.DataFrame({"fantrax_team_id": sorted(raw["rosters"]),
                             "team_key": ["T1", "T2"]})

    @pytest.fixture
    def df(self, raw, teams):
        return rs.rosters_to_state(raw, teams, self.CONTRACTS, "2026-2027", 1, self.DAY)

    def test_rows_and_grain(self, df):
        assert df.groupby("team_key").size().to_dict() == {"T1": 8, "T2": 8}
        assert not df.duplicated(["team_key", "scorer_id"]).any()
        assert (df["season_id"] == "2026-2027").all() and (df["period"] == 1).all()
        assert (df["capture_date"] == self.DAY).all()

    def test_statuses_map_to_roster_slots(self, raw, df):
        statuses = {it["status"] for r in raw["rosters"].values() for it in r["rosterItems"]}
        assert statuses == set(rs.ROSTER_SLOT)                 # the fixture holds all four
        assert df["roster_slot"].value_counts().to_dict() == {
            "Bench": 5, "Starter": 4, "Minors": 4, "IR": 3}

    def test_salary_and_contract_off_the_row(self, df):
        by = df.set_index("scorer_id")
        row = by.loc["05rls"]
        assert (row["team_key"], row["roster_slot"], row["salary"], row["contract_id"]) == (
            "T1", "Starter", 14380000.0, "1st")
        # The slot and the contract are separate: a Minor contract off the Minors squad.
        assert (by.loc["06sr6", "roster_slot"], by.loc["06sr6", "contract_id"]) == ("IR", "Minor")
        assert by.loc["05rnx", "contract_id"] == "FA"

    def test_schema_matches_the_registry(self, df):
        import etl_checks as ec
        declared = {c["name"]: c["dtype"]
                    for c in ec.load_registry()["fact_roster_state"]["columns"]}
        assert {c: str(t) for c, t in df.dtypes.items()} == declared

    def test_reply_passes_its_checks(self, raw, teams):
        assert rs.check_reply(raw, 1, teams["fantrax_team_id"]) == 1
        assert rs.check_reply(raw, None, teams["fantrax_team_id"]) == 1

    def test_reply_for_another_period_raises(self, raw, teams):
        with pytest.raises(ValueError, match="echoed period 1"):
            rs.check_reply(raw, 2, teams["fantrax_team_id"])


class TestSchedule:
    def test_periods(self):
        assert fs.schedule_periods(_load("schedule.json")) == [
            (1, date(2026, 9, 9)), (2, date(2026, 9, 17))]

    def test_team_ids(self):
        ids = fs.schedule_team_ids(_load("schedule.json"))
        assert len(ids) == 5 and ids == sorted(ids)

    def test_page_error(self):
        assert fs.page_error(_load("schedule.json")) is None
        assert fs.page_error({"pageError": {"code": "X"}}) == {"code": "X"}
        assert fs.page_error({"responses": [{"pageError": {"code": "Y"}}]}) == {"code": "Y"}


def _schema(table):
    return {c["name"]: c["dtype"] for c in ec.load_registry()[table]["columns"]}


class TestLiveScoring:
    """04s on one final period's live scoring: the two teams of the schedule
    fixture's first matchup, every Starter and three non-starters each (#118)."""

    DAY = pd.Timestamp("2026-10-04")

    @pytest.fixture
    def raw(self):
        return _load("live_scoring.json")

    @pytest.fixture
    def teams(self, raw):
        ids = list(raw["responses"][0]["data"]["statsPerTeam"]["allTeamsStats"])
        return pd.DataFrame({"fantrax_team_id": ids, "team_key": ["T1", "T2"]})

    @pytest.fixture
    def df(self, raw, teams):
        return fs.scoring_to_frame(raw, teams, "2026-2027", 1, self.DAY)

    def test_final_flag(self, raw):
        assert fs.is_final(raw)
        raw["responses"][0]["data"]["allEventsFinished"] = False
        assert not fs.is_final(raw)
        assert not fs.is_final({"responses": [{"data": {}}]})

    def test_rows_and_grain(self, df):
        assert df.groupby(["team_key", "is_starter"]).size().to_dict() == {
            ("T1", False): 3, ("T1", True): 15, ("T2", False): 3, ("T2", True): 15}
        assert not df.duplicated(["team_key", "scorer_id"]).any()
        assert (df["season_id"] == "2026-2027").all() and (df["period"] == 1).all()
        assert (df["capture_date"] == self.DAY).all()

    def test_group_totals_are_not_players(self, raw, df):
        groups = raw["responses"][0]["data"]["statsPerTeam"]["allTeamsStats"].values()
        assert all("_1010" in g["ACTIVE"]["statsMap"] for g in groups)   # the fixture holds them
        assert not df["scorer_id"].str.startswith("_").any()

    def test_starters_sum_to_the_team_score(self, df):
        # The schedule fixture's first matchup: away 259.1, home 294.4.
        starters = df[df["is_starter"]].groupby("team_key")["fpts"].sum().round(2)
        assert starters.to_dict() == {"T1": 259.1, "T2": 294.4}

    def test_units_sum_to_fpts(self, df):
        assert ec.unit_sum_errors(df) == []
        # Offense and Defense both score in the fixture; a player with no
        # scoring stat is a row of zeros.
        assert (df[["fpts_offense", "fpts_defense"]] != 0).any().all()
        assert (df["fpts"] == 0).any()

    def test_a_starter_total_off_the_sum_raises(self, raw, teams):
        team = next(iter(raw["responses"][0]["data"]["statsPerTeam"]["allTeamsStats"].values()))
        team["ACTIVE"]["totalFpts"] += 1
        with pytest.raises(ValueError, match="Starters sum to"):
            fs.scoring_to_frame(raw, teams, "2026-2027", 1, self.DAY)

    def test_schema_matches_the_registry(self, df):
        assert {c: str(t) for c, t in df.dtypes.items()} == _schema("fact_period_scoring")


class TestMatchups:
    """04s on the schedule fixture: week 1, two matchups (#118)."""

    DAY = pd.Timestamp("2026-10-04")

    @pytest.fixture
    def teams(self):
        week1 = _load("schedule.json")["responses"][0]["data"]["tableList"][0]
        ids = [c["teamId"] for r in week1["rows"] for c in r["cells"] if "teamId" in c]
        return pd.DataFrame({"fantrax_team_id": ids, "team_key": ["T1", "T2", "T3", "T4"]})

    @pytest.fixture
    def df(self, teams):
        return fs.matchups_to_frame(_load("schedule.json"), teams, "2026-2027", 1, self.DAY)

    def test_two_mirrored_rows_per_matchup(self, df):
        by = df.set_index("team_key")[["opponent_team_key", "is_home", "fpts_for", "fpts_against"]]
        assert by.loc["T1"].tolist() == ["T2", False, 259.1, 294.4]      # row cells: away first
        assert by.loc["T2"].tolist() == ["T1", True, 294.4, 259.1]
        assert by.loc["T3"].tolist() == ["T4", False, 227.18, 215.83]
        assert len(df) == 4 and ec.mirror_errors(df) == []
        assert (df["period"] == 1).all() and (df["capture_date"] == self.DAY).all()

    def test_the_live_fixture_is_the_first_matchup(self, teams):
        live = _load("live_scoring.json")["responses"][0]["data"]["statsPerTeam"]["allTeamsStats"]
        assert list(live) == teams["fantrax_team_id"].tolist()[:2]

    def test_a_week_that_misses_a_team_raises(self, teams):
        more = pd.concat([teams, pd.DataFrame({"fantrax_team_id": ["zz"], "team_key": ["T5"]})])
        with pytest.raises(ValueError, match="4 teams, expected 5"):
            fs.matchups_to_frame(_load("schedule.json"), more, "2026-2027", 1, self.DAY)

    def test_a_week_the_schedule_lacks_raises(self, teams):
        with pytest.raises(ValueError, match="0 tables for week 9"):
            fs.matchups_to_frame(_load("schedule.json"), teams, "2026-2027", 9, self.DAY)

    def test_schema_matches_the_registry(self, df):
        assert {c: str(t) for c, t in df.dtypes.items()} == _schema("fact_matchup")


class TestLiveCounts:
    OK = {"responses": [{"data": {}}]}

    def test_live_counts_skip_group_totals(self):
        live = {"responses": [{"data": {"statsPerTeam": {"allTeamsStats": {
            "t1": {"ACTIVE": {"statsMap": {"_1010": {}, "a": {}, "b": {}}},
                   "BENCH": {"statsMap": {"_1020": {}, "c": {}}}},
            "t2": {"ACTIVE": {"statsMap": {"d": {}}}},
        }}}}]}
        assert fs.live_counts(live) == {"teams": 2, "ACTIVE": 3, "BENCH": 1}
        assert fs.live_counts(self.OK) == {"teams": 0, "ACTIVE": 0, "BENCH": 0}


def _team_lut(team_ids):
    return {t: f"T{i:02d}" for i, t in enumerate(sorted(set(team_ids)), 1)}


def _slot_table(payloads):
    """The slot table the loader makes from `getDraftResults` payloads."""
    return importlib.import_module("load_draft_and_overrides").slots_from_payloads(payloads)


class TestDraftResults:
    @pytest.fixture
    def raw(self):
        return _load("draft_results.json")

    @staticmethod
    def _slots(raw):
        return raw["responses"][0]["data"]["draftPicksOrdered"]

    def _grid(self, raw):
        lut = _team_lut(p["teamId"] for p in self._slots(raw))
        return rt.build_draft_picks(rt.parse_draft_results(_slot_table([raw])), lut, "2026-2027")

    def test_slots(self, raw):
        picks = rt.parse_draft_results(_slot_table([raw]))
        assert len(picks) == 28                               # rounds 1-2, 14 teams
        assert sorted(picks["overall_slot"]) == list(range(1, 29))
        slot = picks[(picks["round"] == 2) & (picks["pickNumber"] == 3)]
        assert slot["overall_slot"].tolist() == [17]

    def test_dedupe_keeps_latest_capture(self, raw):
        later = copy.deepcopy(raw)
        self._slots(later)[0]["teamId"] = "recaptured"
        picks = rt.parse_draft_results(_slot_table([raw, later]))          # oldest first
        assert len(picks) == 28
        first = picks[(picks["round"] == 1) & (picks["pickNumber"] == 1)]
        assert first["teamId"].tolist() == ["recaptured"]

    def test_grid(self, raw):
        grid = self._grid(raw)
        assert grid["pick_ref"].is_unique and grid["is_made"].all()
        assert grid["pick_ref"].iloc[0] == "2026-2027|svxeyvvgmmvk3jnh|S001"
        assert grid["current_owner"].notna().all()

    def test_traded_slot_keeps_its_original_owner(self, raw):
        grid = self._grid(raw)
        r1 = grid[grid["round"] == 1].set_index("pick_in_round")["current_owner"]
        r2 = grid[grid["round"] == 2]
        assert (grid.loc[grid["round"] == 1, "original_owner"] == r1.to_numpy()).all()
        # Snake: round 2's slot k first belonged to round 1's slot 15 - k.
        assert (r2["original_owner"].to_numpy()
                == r1.loc[15 - r2["pick_in_round"]].to_numpy()).all()
        traded = grid[grid["current_owner"] != grid["original_owner"]]
        assert sorted(zip(traded["round"], traded["pick_in_round"])) == [(2, 3), (2, 10)]

    def test_slot_not_yet_picked(self, raw):
        del self._slots(raw)[-1]["scorerId"]
        grid = self._grid(raw)
        assert int((~grid["is_made"]).sum()) == 1


class TestTxnHistory:
    @pytest.fixture
    def rows(self):
        return rt.rows_from_pages(_load("txn_history.json"))

    @staticmethod
    def _lut(rows):
        return _team_lut(c["teamId"] for r in rows for c in r["cells"] if "teamId" in c)

    @pytest.fixture
    def parsed(self, rows):
        return rt.parse_txn_rows(rows, self._lut(rows), {"06an4": "00-TEST"})

    def test_counts(self, parsed):
        log, legs, stats = parsed
        assert stats == {"trade_rows": 4, "claim_drop_rows": 4, "no_player": 0, "no_team": 0}
        assert len(log) == 4 and log["transaction_id"].nunique() == 1
        assert [l["kind"] for l in legs] == ["trade", "trade", "claim", "drop", "claim", "drop"]

    def test_trade_date_carried_across_the_set(self, parsed):
        # Only the first row of a trade carries the date cell.
        log = parsed[0]
        assert (log["event_date"] == pd.Timestamp("2026-07-13 16:24")).all()

    def test_pick_legs(self, parsed):
        picks = parsed[0][parsed[0]["asset_kind"] == "pick"]
        assert picks["draft_round"].tolist() == [1, 1]
        assert picks["draft_year"].tolist() == [2027, 2028]
        assert picks["pick_in_round"].isna().all()            # future pick: no slot yet
        assert picks["pick_owner_hint"].tolist() == ["Team (X)", "Team (X)"]
        assert picks["scorer_id"].isna().all() and picks["gsis_id"].isna().all()

    def test_player_legs(self, parsed):
        log, legs, _ = parsed
        players = log[log["asset_kind"] == "player"]
        assert players["scorer_id"].tolist() == ["06an4", "06jeb"]
        assert players["gsis_id"].iloc[0] == "00-TEST" and pd.isna(players["gsis_id"].iloc[1])
        a, b = legs[0], legs[1]                               # the two legs go opposite ways
        assert (a["team_from"], a["team_to"]) == (b["team_to"], b["team_from"])

    def test_drop_inherits_its_claims_team_and_date(self, parsed):
        claim, drop = parsed[1][2], parsed[1][3]
        assert (claim["kind"], drop["kind"]) == ("claim", "drop")
        assert drop["team_to"] == claim["team_to"]
        assert drop["event_dt"] == claim["event_dt"] == pd.Timestamp("2026-07-24 16:24")

    def test_every_leg_carries_an_int_period(self, parsed):
        # The Scoring Period a move takes effect in, read off the row's `week` cell.
        legs = parsed[1]
        assert len(legs) == 6
        assert all(type(l["period"]) is int for l in legs)

    def test_every_leg_carries_its_rows_txsetid(self, rows, parsed):
        # Fantrax's txSetId is the ledger's transaction_id for a move.
        trades, churn = parsed[1][:2], parsed[1][2:]
        assert {l["transaction_id"] for l in trades} == set(parsed[0]["transaction_id"])
        assert [l["transaction_id"] for l in churn] == [
            r["txSetId"] for r in rows if r.get("transactionCode") in ("CLAIM", "DROP")]

    def test_unmapped_team_is_skipped(self, rows):
        lut = self._lut(rows)
        lut.pop("66ao8djmmn0kdqp0")                           # the lone drop's team
        _, legs, stats = rt.parse_txn_rows(rows, lut, {})
        assert stats["no_team"] == 1 and len(legs) == 5

    @staticmethod
    def _with_bids(rows, bids):
        """Give each CLAIM/DROP row a `bid` cell, in capture order (None: no cell)."""
        churn = [r for r in rows if r.get("transactionCode") in ("CLAIM", "DROP")]
        for r, bid in zip(churn, bids, strict=True):
            if bid is not None:
                r["cells"].append({"key": "bid", "content": bid, "align": "right"})
        return rows

    def _churn(self, rows, bids):
        rows = self._with_bids(rows, bids)
        legs = rt.parse_txn_rows(rows, self._lut(rows), {})[1][2:]
        return [(l["kind"], l["claim_method"], l["claim_bid"]) for l in legs]

    def test_a_bid_makes_a_claim_a_waiver_claim(self, rows):
        # Capture order: a claim and its drop, a lone claim, a lone drop.
        got = self._churn(rows, ["12.50", "", "", ""])
        assert got[0] == ("claim", "waiver", 12.5)
        assert got[2][:2] == ("claim", "free_agent") and pd.isna(got[2][2])

    def test_a_zero_bid_is_still_a_waiver_claim(self, rows):
        assert self._churn(rows, ["0.00", "", "$1,250.00", ""])[::2] == [
            ("claim", "waiver", 0.0), ("claim", "waiver", 1250.0)]

    def test_a_drop_takes_its_claims_method_and_no_bid(self, rows):
        for bid, method in (("3.00", "waiver"), ("", "free_agent")):
            kind, got, amount = self._churn(copy.deepcopy(rows), [bid, "", "", ""])[1]
            assert (kind, got) == ("drop", method) and pd.isna(amount)

    def test_a_bid_that_is_not_a_number_is_a_waiver_claim_with_no_amount(self, rows):
        kind, method, amount = self._churn(rows, ["n/a", "", "", ""])[0]
        assert (kind, method) == ("claim", "waiver") and pd.isna(amount)

    def test_a_drop_takes_the_first_method_its_transaction_has(self, rows):
        # Two claims and a drop by one team in one transaction: the first
        # claim's capture has no bid cell, so the second one's method stands.
        claim = next(r for r in rows if r.get("transactionCode") == "CLAIM")
        second = copy.deepcopy(claim)
        second["cells"] = [{"key": "week", "content": "1"},
                           {"key": "bid", "content": "", "align": "right"}]
        rows.insert(rows.index(claim) + 1, second)
        legs = [l for l in rt.parse_txn_rows(rows, self._lut(rows), {})[1]
                if l["transaction_id"] == claim["txSetId"]]
        assert [l["kind"] for l in legs] == ["claim", "claim", "drop"]
        assert pd.isna(legs[0]["claim_method"])
        assert [l["claim_method"] for l in legs[1:]] == ["free_agent", "free_agent"]

    def test_a_drop_on_its_own_has_no_method(self, rows):
        kind, method, amount = self._churn(rows, ["3.00", "", "", ""])[3]
        assert kind == "drop" and pd.isna(method) and pd.isna(amount)

    def test_a_drop_listed_above_its_claim_still_takes_the_method(self, rows):
        rows = self._with_bids(rows, ["3.00", "", "", ""])
        i = next(n for n, r in enumerate(rows) if r.get("transactionCode") == "CLAIM")
        claim, drop = rows[i], rows[i + 1]
        assert claim["txSetId"] == drop["txSetId"]
        # The group's first row carries the team/date/week cells: move them too.
        head = [c for c in claim["cells"] if c["key"] in ("team", "date", "week")]
        claim["cells"] = [c for c in claim["cells"] if c["key"] == "bid"] + [
            c for c in drop["cells"] if c["key"] == "week"]
        drop["cells"] = head + [c for c in drop["cells"] if c["key"] == "bid"]
        rows[i], rows[i + 1] = drop, claim
        legs = rt.parse_txn_rows(rows, self._lut(rows), {})[1][2:4]
        assert [(l["kind"], l["claim_method"]) for l in legs] == [
            ("drop", "waiver"), ("claim", "waiver")]

    def test_a_capture_with_no_bid_cell_leaves_the_method_unknown(self, parsed):
        # The fixture predates the bid cell.
        assert all(pd.isna(l["claim_method"]) and pd.isna(l["claim_bid"]) for l in parsed[1][2:])

    def test_a_trade_leg_has_no_claim_fields(self, parsed):
        assert all("claim_method" not in l for l in parsed[1][:2])

    def test_legs_resolve_in_time_order(self, parsed):
        # Same timestamp: the drop frees the spot its paired claim fills.
        order = [(l["kind"], l["scorer_id"]) for l in rt.sort_legs(parsed[1])]
        assert order == [("drop", "06anf"), ("trade", "06an4"), ("trade", "06jeb"),
                         ("drop", "05jel"), ("claim", "05rll"), ("claim", "07521")]
