"""scripts/roster_shadow.py: the daily capture of every roster (#551, brief 3).

Made-up replies in the shapes Fantrax serves (`getTeamRosters`, `getLeagueInfo`),
four teams in two Conferences, a throwaway parquet store.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import etl_helpers as etl  # noqa: E402
import etl_roster_diff as diff  # noqa: E402
import roster_shadow as rs  # noqa: E402

SINCE = pd.Timestamp("2026-12-30 12:00", tz="UTC")
DAY1 = "2026-12-30T14:00:00+00:00"
DAY2 = "2026-12-31T14:00:00+00:00"
DAY3 = "2027-01-01T14:00:00+00:00"
DAY4 = "2027-01-02T14:00:00+00:00"
BEFORE = "2026-12-30T09:00:00+00:00"

TEAMS = pd.DataFrame({"team_key": ["TK1", "TK2", "TK3", "TK4"],
                      "fantrax_team_id": ["fx1", "fx2", "fx3", "fx4"],
                      "conference": ["East", "East", "West", "West"]})
DIVISION = {"fx1": "Riddell ", "fx2": "Riddell ", "fx3": "Wilson", "fx4": "Wilson"}
ROSTERED = {"fx1": ["ZA1", "ZA2"], "fx2": ["ZA3"], "fx3": ["ZB1", "ZA1"], "fx4": ["ZB2"]}


def item(scorer_id):
    return {"id": scorer_id, "status": "ACTIVE", "salary": 1500000.0, "contract": {"name": "1st"}}


def roster_reply(stamp=DAY1, rosters=None, drop_team=None):
    rosters = ROSTERED if rosters is None else rosters
    body = {"period": 3, "rosters": {team: {"rosterItems": [item(p) for p in players]}
                                     for team, players in rosters.items() if team != drop_team}}
    return body if stamp is None else {"captured_at": stamp, "season_id": "2026-2027", **body}


def league_reply(stamp=DAY1, statuses=None, season=2026, pool_keys=("Riddell", "Wilson"), division=None):
    """`statuses` is {(division key, scorer_id): status}; every rostered player is T."""
    statuses = {("Riddell", p): "T" for p in ("ZA1", "ZA2", "ZA3")} | {("Wilson", p): "T" for p in ("ZB1", "ZB2", "ZA1")} \
        if statuses is None else statuses
    pool = {}
    for (key, scorer_id), status in statuses.items():
        pool.setdefault(key, {})[scorer_id] = {"eligiblePos": ["QB"], "status": status}
    body = {"seasonYear": season, "teamInfo": {t: {"id": t, "division": d} for t, d in (division or DIVISION).items()},
            "playerInfo": {k: pool.get(k.strip(), {}) for k in pool_keys}}
    return body if stamp is None else {"captured_at": stamp, **body}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path / "data"))
    (tmp_path / "data").mkdir()
    raw = tmp_path / "raw"
    raw.mkdir()
    TEAMS.to_parquet(tmp_path / "data" / "dim_fantasy_teams.parquet", index=False)
    pd.DataFrame({"contract_id": ["1st", "2nd"]}).to_parquet(tmp_path / "data" / "dim_contract.parquet", index=False)
    pd.DataFrame({"season_id": ["2026-2027", "2027-2028"],
                  "season_fantasy_start_date": pd.to_datetime(["2026-03-01", "2027-03-01"]),
                  "season_fantasy_end_date": pd.to_datetime(["2027-02-28", "2028-02-29"])}
                 ).to_parquet(tmp_path / "data" / "dim_season.parquet", index=False)

    class World:
        def __init__(self):
            self.raw, self.lines = raw, []

        def roster(self, **kw):
            (raw / "fantrax_public_rosters_2026_p03.json").write_text(json.dumps(roster_reply(**kw)), encoding="utf-8")

        def league(self, **kw):
            (raw / etl.LEAGUEINFO_RAW).write_text(json.dumps(league_reply(**kw)), encoding="utf-8")

        def both(self, stamp=DAY1, rosters=None, statuses=None):
            self.roster(stamp=stamp, rosters=rosters)
            self.league(stamp=stamp, statuses=statuses)

        def run(self, since=SINCE):
            self.lines = []
            return rs.run(since, raw, out=lambda line: self.lines.append(f"{rs.PREFIX} {line}"))

        def table(self):
            return etl.read_table(rs.TABLE)

    return World()


def at(table, stamp):
    return table[table["captured_at"] == pd.Timestamp(stamp)]


def row(table, stamp, scorer_id, conference):
    hit = at(table, stamp)
    hit = hit[(hit["scorer_id"] == scorer_id) & (hit["conference"] == conference)]
    assert len(hit) == 1
    return hit.iloc[0]


class TestACapture:
    def test_a_run_on_made_up_replies_writes_one_capture(self, world):
        world.both()
        assert world.run() == 0
        table = world.table()
        assert len(table) == 6 and table["captured_at"].nunique() == 1
        assert list(table.columns) == rs.COLUMNS
        assert table["season_id"].unique().tolist() == ["2026-2027"]
        assert table["capture_date"].unique().tolist() == [pd.Timestamp("2026-12-30")]
        assert set(table["conference"]) == {"East", "West"}
        assert (table["pool_captured_at"] == pd.Timestamp(DAY1)).all()
        za1_west = row(table, DAY1, "ZA1", "West")
        assert (za1_west["team_key"], za1_west["roster_slot"], za1_west["salary"], za1_west["contract_id"],
                za1_west["pool_status"]) == ("TK3", "Starter", 1500000.0, "1st", "T")
        assert set(table.loc[table["scorer_id"] == "ZA1", "conference"]) == {"East", "West"}

    def test_the_lines_are_counts_that_start_with_the_marker_and_name_nothing(self, world):
        world.both()
        world.run()
        assert world.lines and all(line.startswith("[shadow] ") for line in world.lines)
        text = "\n".join(world.lines)
        assert "wrote 6 row(s), 6 new: 6 on a roster, 0 on no roster" in text
        for value in ("ZA1", "ZB2", "TK1", "fx1", "Riddell", "East", "1500000"):
            assert value not in text

    def test_the_same_replies_twice_add_no_row(self, world):
        world.both()
        world.run()
        before = world.table()
        assert world.run() == 0
        pd.testing.assert_frame_equal(world.table().sort_values(rs.KEY, ignore_index=True),
                                      before.sort_values(rs.KEY, ignore_index=True))
        assert "wrote 6 row(s), 0 new" in "\n".join(world.lines)

    def test_a_later_capture_is_kept_beside_the_first(self, world):
        world.both()
        world.run()
        world.both(stamp=DAY2)
        world.run(since=SINCE)
        assert world.table().groupby("captured_at").size().tolist() == [6, 6]

    def test_the_capture_reads_in_the_diffs_shape(self, world):
        world.both()
        world.run()
        result = diff.diff_captures(pd.DataFrame(columns=diff.CAPTURE_COLS), world.table()[diff.CAPTURE_COLS], [])
        assert result.counts["seeded"] == 6


class TestAPlayerOnNoRoster:
    LEFT = {"fx1": ["ZA2"], "fx2": ["ZA3"], "fx3": ["ZB1", "ZA1"], "fx4": ["ZB2"]}

    def statuses(self, override=None):
        base = {("Riddell", "ZA1"): "FA", ("Riddell", "ZA2"): "T", ("Riddell", "ZA3"): "T",
                ("Wilson", "ZB1"): "T", ("Wilson", "ZB2"): "T", ("Wilson", "ZA1"): "T"}
        return {**base, **(override or {})}

    def test_a_dropped_player_gets_a_row_with_no_team_and_his_status(self, world):
        world.both()
        world.run()
        world.both(stamp=DAY2, rosters=self.LEFT, statuses=self.statuses())
        assert world.run() == 0
        dropped = row(world.table(), DAY2, "ZA1", "East")
        assert pd.isna(dropped["team_key"]) and dropped["pool_status"] == "FA"
        assert pd.isna(dropped["roster_slot"]) and pd.isna(dropped["salary"]) and pd.isna(dropped["contract_id"])
        assert "1 on no roster by pool_status (FA 1)" in "\n".join(world.lines)

    def test_a_player_who_was_held_stays_in_the_next_capture_until_he_is_free(self, world):
        world.both()
        world.run()
        held = self.statuses({("Riddell", "ZA1"): "T"})
        world.both(stamp=DAY2, rosters=self.LEFT, statuses=held)
        world.run()
        assert row(world.table(), DAY2, "ZA1", "East")["pool_status"] == "T"
        world.both(stamp=DAY3, rosters=self.LEFT, statuses=held)
        world.run()
        assert row(world.table(), DAY3, "ZA1", "East")["pool_status"] == "T"
        assert "held from the capture before" not in "\n".join(world.lines)
        world.both(stamp=DAY4, rosters=self.LEFT, statuses=self.statuses())
        world.run()
        assert row(world.table(), DAY4, "ZA1", "East")["pool_status"] == "FA"
        later = "2027-01-03T14:00:00+00:00"
        world.both(stamp=later, rosters=self.LEFT, statuses=self.statuses())
        world.run()
        assert not ((at(world.table(), later)["scorer_id"] == "ZA1") & (at(world.table(), later)["conference"] == "East")).any()

    def test_a_player_the_league_reply_does_not_list_gets_an_empty_status(self, world):
        world.both()
        world.run()
        statuses = self.statuses()
        del statuses[("Riddell", "ZA1")]
        world.both(stamp=DAY2, rosters=self.LEFT, statuses=statuses)
        world.run()
        gone = row(world.table(), DAY2, "ZA1", "East")
        assert pd.isna(gone["team_key"]) and pd.isna(gone["pool_status"])
        assert "(not listed 1)" in "\n".join(world.lines)
        world.both(stamp=DAY3, rosters=self.LEFT, statuses=statuses)
        world.run()
        assert pd.isna(row(world.table(), DAY3, "ZA1", "East")["pool_status"])

    def test_the_other_conference_keeps_its_own_copy(self, world):
        world.both()
        world.run()
        world.both(stamp=DAY2, rosters=self.LEFT, statuses=self.statuses())
        world.run()
        assert row(world.table(), DAY2, "ZA1", "West")["team_key"] == "TK3"


class TestARepliesNotOfThisRun:
    def test_a_missing_roster_reply_writes_nothing_and_does_not_fail(self, world):
        world.league()
        assert world.run() == 0
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] nothing written, not of this run: roster reply: missing"]

    def test_a_missing_league_reply_writes_nothing_and_does_not_fail(self, world):
        world.roster()
        assert world.run() == 0
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] nothing written, not of this run: league reply: missing"]

    def test_an_unstamped_reply_writes_nothing(self, world):
        world.roster(stamp=None)
        world.league()
        assert world.run() == 0
        assert not etl.table_exists(rs.TABLE)
        assert "roster reply: no stamp" in world.lines[0]

    def test_an_unstamped_league_reply_writes_nothing(self, world):
        world.roster()
        world.league(stamp=None)
        assert world.run() == 0
        assert not etl.table_exists(rs.TABLE)
        assert "league reply: no stamp" in world.lines[0]

    def test_an_old_reply_writes_nothing(self, world):
        world.roster(stamp=BEFORE)
        world.league()
        assert world.run() == 0
        assert not etl.table_exists(rs.TABLE)
        assert "roster reply: stamped before this run began" in world.lines[0]

    def test_an_old_league_reply_writes_nothing(self, world):
        world.roster()
        world.league(stamp=BEFORE)
        assert world.run() == 0
        assert not etl.table_exists(rs.TABLE)
        assert "league reply: stamped before this run began" in world.lines[0]

    def test_both_replies_named_in_one_line(self, world):
        assert world.run() == 0
        assert world.lines == ["[shadow] nothing written, not of this run: roster reply: missing; league reply: missing"]


class TestTheSeason:
    def test_a_capture_of_2027_02_20_whose_reply_says_2027_has_season_2026_2027(self, world):
        stamp = "2027-02-20T15:00:00+00:00"
        world.roster(stamp=stamp)
        world.league(stamp=stamp, season=2027)
        assert world.run(since=pd.Timestamp("2027-02-20 12:00", tz="UTC")) == 0
        table = world.table()
        assert table["season_id"].unique().tolist() == ["2026-2027"]
        assert table["capture_date"].unique().tolist() == [pd.Timestamp("2027-02-20")]
        assert "the league reply's season is not the capture's season_id" in "\n".join(world.lines)

    def test_a_reply_that_agrees_says_nothing_of_the_season(self, world):
        world.both()
        world.run()
        assert "season" not in "\n".join(world.lines)

    def test_the_day_is_the_leagues_eastern_day(self, world):
        stamp = "2027-03-01T03:00:00+00:00"
        world.roster(stamp=stamp)
        world.league(stamp=stamp, season=2026)
        assert world.run(since=pd.Timestamp("2027-02-28 12:00", tz="UTC")) == 0
        table = world.table()
        assert table["capture_date"].unique().tolist() == [pd.Timestamp("2027-02-28")]
        assert table["season_id"].unique().tolist() == ["2026-2027"]

    def test_a_day_no_span_holds_stops_the_step_with_a_named_error(self, world):
        stamp = "2029-06-01T15:00:00+00:00"
        world.both(stamp=stamp)
        assert world.run(since=pd.Timestamp("2029-06-01 12:00", tz="UTC")) == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: no dim_season span holds the capture day; nothing written"]


class TestAReplyItCannotRead:
    def test_a_reply_that_lacks_a_team_writes_nothing_and_says_so_with_a_count(self, world):
        world.roster(drop_team="fx4")
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: roster reply: 1 team(s) of dim_fantasy_teams lacking, "
                               "0 not in it; nothing written"]

    def test_a_reply_that_holds_a_team_the_dim_lacks_writes_nothing(self, world):
        world.roster(rosters={**ROSTERED, "fxZ": ["ZZ9"]})
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert "0 team(s) of dim_fantasy_teams lacking, 1 not in it" in world.lines[0]

    def test_a_player_held_twice_in_a_conference_writes_nothing(self, world):
        world.roster(rosters={**ROSTERED, "fx2": ["ZA3", "ZA1"]})
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: roster reply: 1 player copy(ies) held twice in a "
                               "Conference; nothing written"]

    def test_one_team_that_lists_a_player_twice_with_another_slot_writes_nothing(self, world):
        body = roster_reply()
        again = {**item("ZA1"), "status": "RESERVE", "salary": 2500000.0, "contract": {"name": "2nd"}}
        body["rosters"]["fx1"]["rosterItems"].append(again)
        (world.raw / "fantrax_public_rosters_2026_p03.json").write_text(json.dumps(body), encoding="utf-8")
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: roster reply: 1 player copy(ies) held twice in a "
                               "Conference; nothing written"]

    def test_a_reply_that_is_not_json_stops_with_a_count_and_names_no_value(self, world):
        (world.raw / "fantrax_public_rosters_2026_p03.json").write_text("{not json ZSECRET", encoding="utf-8")
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: roster reply (1 file) cannot be read as JSON; nothing written"]

    def test_a_league_reply_that_is_not_json_stops_with_a_count(self, world):
        world.roster()
        (world.raw / etl.LEAGUEINFO_RAW).write_text("{not json", encoding="utf-8")
        assert world.run() == 1
        assert world.lines == ["[shadow] stopped: league reply (1 file) cannot be read as JSON; nothing written"]

    def test_a_roster_reply_of_another_shape_stops_with_a_count(self, world):
        body = roster_reply()
        body["rosters"]["fx1"] = ["not", "an", "object"]
        (world.raw / "fantrax_public_rosters_2026_p03.json").write_text(json.dumps(body), encoding="utf-8")
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: roster reply has another shape (1 of 4 team entry(ies) not an "
                               "object with its roster items); nothing written"]

    def test_a_contract_the_dim_lacks_writes_nothing_and_names_no_value(self, world):
        body = roster_reply()
        body["rosters"]["fx1"]["rosterItems"][0]["contract"] = {"name": "ZZZ-contract"}
        (world.raw / "fantrax_public_rosters_2026_p03.json").write_text(json.dumps(body), encoding="utf-8")
        world.league()
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: roster reply is refused by 04r's checks (ValueError); "
                               "nothing written"]

    def test_the_first_failure_leaves_an_earlier_capture_as_it_was(self, world):
        world.both()
        world.run()
        before = world.table()
        world.roster(stamp=DAY2, drop_team="fx4")
        world.league(stamp=DAY2)
        assert world.run() == 1
        pd.testing.assert_frame_equal(world.table(), before)


class TestTheDivisions:
    def test_a_division_name_with_a_trailing_space_is_matched_on_both_sides(self, world):
        world.roster()
        world.league(pool_keys=("Riddell ", "Wilson "), division={**DIVISION, "fx3": "Wilson ", "fx4": " Wilson"})
        assert world.run() == 0
        assert (world.table()["pool_status"] == "T").all()

    def test_a_division_no_team_names_stops_the_step_with_a_count(self, world):
        world.roster()
        world.league(pool_keys=("Riddell", "Wilson", "Elsewhere"), statuses={("Elsewhere", "ZQ"): "T"})
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert "playerInfo has 1 division(s)" in world.lines[0]

    def test_a_conference_with_no_division_in_the_reply_stops_the_step(self, world):
        world.roster()
        world.league(pool_keys=("Riddell",))
        assert world.run() == 1
        assert "lacks 1 Conference(s)" in world.lines[0]

    def test_an_empty_division_stops_the_step_with_a_count(self, world):
        world.roster()
        world.league(statuses={("Wilson", p): "T" for p in ("ZB1", "ZB2", "ZA1")})
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert world.lines == ["[shadow] stopped: league reply: 1 Conference(s) in which no listed player has a "
                               "status (an empty division included); nothing written"]

    def test_a_conference_in_which_no_player_has_a_status_stops_the_step(self, world):
        world.roster()
        world.league(statuses={("Riddell", "ZA1"): None, ("Riddell", "ZA2"): "  ", ("Wilson", "ZB1"): "T"})
        assert world.run() == 1
        assert not etl.table_exists(rs.TABLE)
        assert "1 Conference(s) in which no listed player has a status" in world.lines[0]

    def test_a_player_without_a_status_is_saved_with_an_empty_status_and_counted(self, world):
        world.roster()
        statuses = {("Riddell", p): "T" for p in ("ZA2", "ZA3")} | {("Riddell", "ZA1"): None} \
            | {("Wilson", p): "T" for p in ("ZB1", "ZB2", "ZA1")}
        world.league(statuses=statuses)
        assert world.run() == 0
        saved = row(world.table(), DAY1, "ZA1", "East")
        assert saved["team_key"] == "TK1" and pd.isna(saved["pool_status"])
        assert row(world.table(), DAY1, "ZA1", "West")["pool_status"] == "T"
        assert "[shadow] listed without a status: 1 in the reply, 1 of them in this capture" in world.lines

    def test_a_player_without_a_status_on_no_roster_is_told_from_one_not_listed(self, world):
        world.both()
        world.run()
        statuses = {("Riddell", "ZA1"): None, ("Riddell", "ZA2"): "T", ("Riddell", "ZA3"): "T",
                    ("Wilson", "ZB1"): "T", ("Wilson", "ZB2"): "T", ("Wilson", "ZA1"): "T"}
        world.both(stamp=DAY2, rosters=TestAPlayerOnNoRoster.LEFT, statuses=statuses)
        assert world.run() == 0
        assert pd.isna(row(world.table(), DAY2, "ZA1", "East")["pool_status"])
        text = "\n".join(world.lines)
        assert "1 on no roster by pool_status (listed without a status 1)" in text
        assert "not listed" not in text
        assert "[shadow] listed without a status: 1 in the reply, 1 of them in this capture" in world.lines

    def test_no_extra_line_when_every_listed_player_has_a_status(self, world):
        world.both()
        world.run()
        assert "listed without a status:" not in "\n".join(world.lines)

    def test_a_status_that_is_not_text_stops_the_step_with_a_count(self, world):
        world.roster()
        world.league(statuses={("Riddell", "ZA1"): 7, ("Wilson", "ZB1"): "T"})
        assert world.run() == 1
        assert "1 row(s) that are not an object with a text status" in world.lines[0]

    def test_a_reply_with_no_player_info_stops_the_step(self, world):
        world.roster()
        body = league_reply()
        del body["playerInfo"]
        (world.raw / etl.LEAGUEINFO_RAW).write_text(json.dumps(body), encoding="utf-8")
        assert world.run() == 1
        assert "playerInfo is missing or empty" in world.lines[0]

    def test_a_division_split_over_two_conferences_stops_the_step(self, world):
        world.roster()
        world.league(division={**DIVISION, "fx3": "Riddell "})
        assert world.run() == 1
        assert "teamInfo (4 team(s)) does not give each Conference one division" in world.lines[0]


class TestTheStatusWordsInTheLines:
    ODD = "Waiver ZSECRET-code"

    def test_a_status_of_one_to_four_capital_letters_is_printed_as_served(self, world):
        world.both()
        world.run()
        left = TestAPlayerOnNoRoster.LEFT
        for stamp, code in ((DAY2, "WW"), (DAY3, "IR"), (DAY4, "FA")):
            statuses = TestAPlayerOnNoRoster().statuses({("Riddell", "ZA1"): code})
            world.both(stamp=stamp, rosters=left, statuses=statuses)
            world.run()
            assert f"({code} 1)" in "\n".join(world.lines)

    def test_any_other_text_is_counted_as_other_text_and_never_printed(self, world):
        world.both()
        world.run()
        for odd in (self.ODD, "fa", "T1234", "W-W", " T"):
            statuses = TestAPlayerOnNoRoster().statuses({("Riddell", "ZA1"): odd})
            world.both(stamp=DAY2, rosters=TestAPlayerOnNoRoster.LEFT, statuses=statuses)
            world.run()
            text = "\n".join(world.lines)
            assert "(other text 1)" in text
            assert f"({odd} 1)" not in text
            assert row(world.table(), DAY2, "ZA1", "East")["pool_status"] == odd

    def test_the_odd_text_does_not_appear_in_any_line(self, world):
        world.both()
        world.run()
        statuses = TestAPlayerOnNoRoster().statuses({("Riddell", "ZA1"): self.ODD})
        world.both(stamp=DAY2, rosters=TestAPlayerOnNoRoster.LEFT, statuses=statuses)
        world.run()
        assert "ZSECRET" not in "\n".join(world.lines) and "Waiver" not in "\n".join(world.lines)
        assert row(world.table(), DAY2, "ZA1", "East")["pool_status"] == self.ODD


class TestNoPublishedTableChanges:
    def test_the_script_changes_no_other_table_file(self, world, tmp_path):
        data = tmp_path / "data"

        def files():
            return {p.relative_to(data).as_posix(): p.read_bytes() for p in data.rglob("*") if p.is_file()}

        world.both()
        before = files()
        assert world.run() == 0
        world.both(stamp=DAY2)
        assert world.run() == 0
        after = files()
        assert all(after[name] == body for name, body in before.items())
        assert {name for name in after if name not in before and rs.TABLE not in name} == set()
        assert any(rs.TABLE in name for name in after)


class TestTheCommandLine:
    def test_since_is_required(self):
        with pytest.raises(SystemExit):
            rs.main([])

    @pytest.mark.parametrize("value", ["NaT", "nat", "", "  "])
    def test_a_since_of_not_a_time_or_empty_writes_nothing(self, value, capsys):
        assert rs.main(["--since", value]) == 1
        assert capsys.readouterr().out.startswith("[shadow] stopped: --since is not a time")

    def test_a_since_that_is_not_a_time_writes_nothing(self, capsys):
        assert rs.main(["--since", "yesterday-ish"]) == 1
        assert capsys.readouterr().out.startswith("[shadow] stopped: --since is not a time")

    def test_the_capture_columns_cover_the_diffs_names(self):
        assert set(diff.CAPTURE_COLS) <= set(rs.COLUMNS)
