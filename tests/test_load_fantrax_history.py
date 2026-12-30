"""scripts/load_fantrax_history.py (#761), on a made-up download.

Every name, team and date below is invented; the headers are the real ones.
The loader runs against a throwaway data dir: dim_contract and dim_season are
copied from data/, the rest is built here, and every path the loader and 02d
write is pointed at the temp dir.
"""
import csv
import importlib.util
import json
import os
import shutil
import socket
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pytest

_spec = importlib.util.spec_from_file_location("load_fantrax_history",
                                               REPO / "scripts" / "load_fantrax_history.py")
lf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lf)
rt = lf.rt
_spec = importlib.util.spec_from_file_location("load_team_names", REPO / "scripts" / "load_team_names.py")
ln = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ln)
etl = lf.etl
etl_checks = lf.etl_checks

SEASON = "2026-2027"
TEAMS = {"A01": ("f1", "Team Alpha"), "A02": ("f2", "Team Bravo"), "A03": ("f3", "Team Charlie")}
PLAYERS = [("s1", "Alex Drafted", "KC", "WR"), ("s2", "Blake Drafted", "DAL", "RB"),
           ("s3", "Sam Same", "BUF", "QB"), ("s4", "Sam Same", "NYJ", "LB"),
           ("s5", "Pat Claimer", "MIA", "WR")]
CLAIM_ROWS = [
    ["Pat Claimer", "MIA", "WR", "Claim", "Team Alpha", "$5.00", "Wed Sep 16, 2026, 8:00AM", "2"],
    ["Alex Drafted", "KC", "WR", "Drop", "Team Alpha", "", "Wed Sep 16, 2026, 8:00AM", "2"],
    ["Sam Same", "NYJ", "LB", "Claim", "Team Bravo", "", "Thu Sep 17, 2026, 2:15PM", "2"],
    ["Nobody Known", "SEA", "TE", "Claim", "Team Charlie", "", "Thu Sep 17, 2026, 3:00PM", "2"],
    ["Sam Same", "NYJ", "LB", "Lineup Change", "Team Bravo", "", "Fri Sep 18, 2026, 9:00AM", "2"],
]
TRADE_ROWS = [
    ["Blake Drafted", "DAL", "RB", "Team Bravo", "Team Charlie", "Fri Sep 25, 2026, 3:30PM", "3"],
    ["2027 Draft Pick, Round 1 (Team Charlie)", "", "", "Team Charlie", "Team Bravo",
     "Fri Sep 25, 2026, 3:30PM", "3"],
]
LATE_CLAIM = ["Sam Same", "BUF", "QB", "Claim", "Team Charlie", "$1.00",
              "Wed Oct 07, 2026, 8:00AM", "5"]
# The same claims, Team Bravo's under a one-letter slip (a guess of 90 or
# more), and a claim by a name no stored name is near (the owner's list).
ZULU = ["Sam Same", "BUF", "QB", "Claim", "Zulu Club", "", "Thu Sep 17, 2026, 4:00PM", "2"]
RENAMED = CLAIM_ROWS[:2] + [CLAIM_ROWS[2][:4] + ["Team Bravoo"] + CLAIM_ROWS[2][5:]] + CLAIM_ROWS[3:] + [ZULU]


def write_csv(path: Path, view: str, rows: list):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, quoting=csv.QUOTE_ALL)
        writer.writerow(lf.HEADER[view])
        writer.writerows(rows)
    return path


def download(raw: Path, stamp: str, claims=CLAIM_ROWS, trades=TRADE_ROWS):
    """One download of both views, named as the site names them plus `_hhmm`."""
    write_csv(raw / f"Fantrax-Transaction-History-Claims+Drops-Made Up League-{stamp}.csv",
              "CLAIM_DROP", claims)
    write_csv(raw / f"Fantrax-Transaction-History-Trade-Made Up League-{stamp}.csv",
              "TRADE", trades)


# The league has 28 teams, 14 to a Conference, and the Gates on the tables that
# follow the ledger say so: the three named teams above and 25 more.
LEAGUE = {**TEAMS, **{f"A{i:02d}": (f"f{i}", f"Team {i:02d}") for i in range(4, 29)}}
# One startup-drafted player for each team that has none above.
EXTRA_PLAYERS = [(f"t{i:02d}", f"Filler {i:02d}", "NYG", "TE") for i in range(3, 29) if i not in (1, 2)]
HOLDER = {"s1": "A01", "s2": "A02", **{f"t{i:02d}": f"A{i:02d}" for i in range(3, 29)}}


def put(data: Path, name: str, rows: list):
    """`rows` (dicts) as the registry's table `name`, in the temp store."""
    entry = etl._table_entry(name)
    frame = pd.DataFrame(rows, columns=[c["name"] for c in entry["columns"]])
    if not rows:
        frame = etl.empty_frame(entry)
    for col in entry["columns"]:
        if rows and "datetime64" in str(col["dtype"]):
            frame[col["name"]] = pd.to_datetime(frame[col["name"]], utc="," in str(col["dtype"])
                                                ).astype(str(col["dtype"]))
    etl._coerce(frame, entry).to_parquet(data / f"{name}.parquet", index=False)


def write_store(data: Path):
    for dim in ("dim_contract", "dim_season"):
        shutil.copy(REPO / "data" / f"{dim}.parquet", data / f"{dim}.parquet")
    put(data, "dim_fantasy_teams",
        [{"team_key": k, "fantrax_team_id": f, "team_name": n, "conference": "A" if i <= 14 else "B",
          "division": "D1", "original_cap": 200_000_000, "reinvestment_cap": 0}
         for i, (k, (f, n)) in enumerate(LEAGUE.items(), 1)])
    put(data, "dim_scoring_period",
        [{"season_id": SEASON, "period": 1, "start_date": "2026-09-10", "end_date": "2026-09-16",
          "start_at": "2026-09-10", "end_at": "2026-09-16", "is_playoff": False}])
    put(data, "dim_choice_window", [])
    put(data, "dim_nfl_players", [{"gsis_id": "g1", "display_name": "Made Up", "position": "WR",
                                   "team_abbr": "KC", "entry_year": 2020, "last_season": 2026}])
    put(data, "fact_minor_eligibility", [{"scorer_id": "s1", "player_name": "Alex Drafted",
                                          "position_raw": "WR", "nfl_team": "KC", "season": 2026,
                                          "week": "02", "capture_date": "2026-09-16"}])
    pd.DataFrame([(s, n, p, t, None, None) for s, n, t, p in PLAYERS + EXTRA_PLAYERS],
                 columns=["scorer_id", "player_name", "position_raw", "nfl_team", "gsis_id",
                          "player_key"]).to_parquet(data / "dim_fantrax_crosswalk.parquet", index=False)
    pd.DataFrame([(f"{SEASON}|D1|S{i:03d}", SEASON, "D1", 1, i, i, k, k, True, "Startup")
                  for i, k in enumerate(TEAMS, 1)],
                 columns=["pick_ref", "draft_season", "division_id", "round", "pick_in_round",
                          "overall_slot", "current_owner", "original_owner", "is_made", "draft_type"]
                 ).to_parquet(data / "fact_draft_pick.parquet", index=False)
    pd.DataFrame([(f"2027|{k}|1", "2027-2028", 1, k, k) for k in TEAMS],
                 columns=["pick_ref", "draft_season", "round", "original_owner", "current_owner"]
                 ).to_parquet(data / "fact_draft_pick_future.parquet", index=False)
    pd.DataFrame([(i, "player", sid, None, None, None) for i, sid in enumerate(HOLDER, 1)],
                 columns=rt.ASSET_COLS).to_parquet(data / "dim_roster_asset.parquet", index=False)
    startup = pd.DataFrame([
        {"transaction_id": f"{SEASON}|D1|S{i:03d}", "season_id": SEASON, "event_type": rt.EVENT_TYPE,
         "team_key": team, "asset_id": i, "event_seq": i,
         "event_date": pd.Timestamp("2026-06-09"), "period": 1, "contract_id": "1st",
         "contract_year": 1.0, "contract_value": 3_000_000.0, "contract_source": "default",
         "status": "active", "scorer_id": sid, "gsis_id": None, "draft_round": 1.0,
         "pick_in_round": float(i), "pick_overall": float(i), "source": rt.SOURCE,
         "claim_method": None, "claim_bid": None}
        for i, (sid, team) in enumerate(HOLDER.items(), 1)])
    startup["period"] = startup["period"].astype("Int64")
    rt.claim_dtypes(startup)[rt.LEDGER_COLS].to_parquet(
        data / "fact_roster_transactions.parquet", index=False)


@pytest.fixture
def data(tmp_path, monkeypatch):
    """A temp store and raw folder, with the loader and 02d pointed at them."""
    store, raw, review = tmp_path / "data", tmp_path / "raw", tmp_path / "review"
    for d in (store, raw, review):
        d.mkdir()
    write_store(store)
    monkeypatch.setattr(rt.CFG, "data_dir", str(store))
    for name, value in list(vars(rt).items()):
        if name.endswith("_PATH"):
            monkeypatch.setattr(rt, name, review / Path(value).name)
    monkeypatch.setattr(lf, "REVIEW_PATH", review / lf.REVIEW_PATH.name)
    monkeypatch.setattr(lf, "TEAM_REVIEW_PATH", review / lf.TEAM_REVIEW_PATH.name)
    monkeypatch.setattr(lf, "SHADOW_DIR", review / "shadow")
    monkeypatch.setattr(lf, "HEAD_ROWS", lambda name: None)
    pin_league_day(monkeypatch, "2026-12-01")
    return tmp_path


def pin_league_day(monkeypatch, day):
    """The league day the season hold reads: the one given when none is asked
    for, so no test here depends on the date it runs."""
    real = etl.league_date
    pinned = pd.Timestamp(day).date()
    monkeypatch.setattr(etl, "league_date", lambda d=None: pinned if d is None else real(d))


def run(data, *flags):
    return lf.main(["--raw-dir", str(data / "raw"), "--shadow-dir", str(data / "review" / "shadow"),
                    *flags])


def table(data, name, shadow=False):
    folder = data / "review" / "shadow" if shadow else data / "data"
    return pd.read_parquet(folder / f"{name}.parquet")


def moves(ledger):
    return ledger[ledger["event_type"].isin(rt.TXN_EVENT_TYPES)]


class TestFiles:
    def test_the_newest_download_is_picked_by_the_stamp_in_its_name(self, tmp_path):
        old = write_csv(tmp_path / "Fantrax-Transaction-History-Trade-L-20261121_0800.csv", "TRADE", [])
        new = write_csv(tmp_path / "Fantrax-Transaction-History-Trade-L-20261128_0753.csv", "TRADE", [])
        os.utime(new, (1, 1))                      # older on disk; the name still wins
        assert lf.newest_file(tmp_path, "TRADE") == new
        assert lf.newest_file(tmp_path, "CLAIM_DROP") is None
        assert old.exists()

    def test_an_unstamped_download_newer_on_disk_is_named(self, tmp_path):
        stamped = write_csv(tmp_path / "Fantrax-Transaction-History-Trade-L-20261128_0753.csv", "TRADE", [])
        os.utime(stamped, (1, 1))
        write_csv(tmp_path / "Fantrax-Transaction-History-Trade-L-20261128 (1).csv", "TRADE", [])
        assert lf.newest_file(tmp_path, "TRADE") == stamped
        assert lf.unstamped_newer(tmp_path, "TRADE", stamped) == 1
        assert lf.stamp_of(stamped) == "20261128_0753"

    def test_a_changed_header_stops_the_load(self, tmp_path):
        path = tmp_path / "x.csv"
        path.write_text('"Player","Team","When"\n', encoding="utf-8")
        with pytest.raises(SystemExit, match="header"):
            lf.read_view(path, "TRADE")

    def test_columns_are_read_by_position(self, tmp_path):
        path = write_csv(tmp_path / "c.csv", "CLAIM_DROP", CLAIM_ROWS[:1])
        frame = lf.read_view(path, "CLAIM_DROP")
        assert list(frame.columns) == lf.COLUMNS["CLAIM_DROP"] + ["line"]
        assert frame.loc[0, "team"] == "Team Alpha" and frame.loc[0, "nfl_team"] == "MIA"


class TestNames:
    def names(self, roster=(), twin=True):
        teams = pd.DataFrame([(k, f, n) for k, (f, n) in TEAMS.items()]
                             + ([("A04", "f4", "team alpha ")] if twin else []),
                             columns=["team_key", "fantrax_team_id", "team_name"])
        cross = pd.DataFrame([(s, n, t, p) for s, n, t, p in PLAYERS],
                             columns=["scorer_id", "player_name", "nfl_team", "position_raw"])
        return lf.Names(teams, cross, set(roster))

    def test_a_team_name_two_teams_share_is_not_guessed(self):
        names = self.names()
        assert names.team("Team Bravo") == ("A02", "f2")
        assert names.team("TEAM ALPHA") == (None, "ambiguous_team")
        assert names.team("Team Zulu") == (None, "unknown_team")

    def test_a_shared_name_is_narrowed_by_nfl_team_then_position(self):
        names = self.names()
        assert names.player("Sam Same", "NYJ", "LB", "A02") == ("s4", None)
        assert names.player("Sam Same", "FA", "QB", "A02") == ("s3", None)

    def test_roster_state_narrows_what_team_and_position_leave(self):
        names = self.names(roster={("A02", "s4")})
        assert names.player("Sam Same", "FA", "", "A02") == ("s4", None)

    def test_an_unknown_or_unsplit_name_goes_to_review(self):
        names = self.names()
        assert names.player("Nobody Known", "SEA", "TE", "A01") == (None, "unknown_player")
        assert names.player("Sam Same", "FA", "", "A01") == (None, "ambiguous_player")


class TestIds:
    def names(self):
        return TestNames().names(twin=False)

    def test_a_minted_id_is_the_same_for_the_same_parts(self):
        assert lf.mint("a", 1) == lf.mint("a", 1) != lf.mint("a", 2)
        assert lf.mint("a", 1).startswith(lf.MINTED)

    def test_a_stored_claim_keeps_its_id_and_its_drop_is_minted(self):
        frame = pd.DataFrame([r + [i] for i, r in enumerate(CLAIM_ROWS[:2], 2)],
                             columns=lf.COLUMNS["CLAIM_DROP"] + ["line"])
        at = pd.Timestamp("2026-09-16 08:00")
        counts, review = {}, []
        rows = lf.claim_drop_rows(frame, self.names(), {(rt.CLAIM_EVENT, "s5", "A01", at): "fx1"},
                                  review, counts)
        assert [r["txSetId"] for r in rows][0] == "fx1"
        assert rows[1]["txSetId"].startswith(lf.MINTED)
        assert counts == {"reused": 1, "minted": 1, "unsure_pairing": 0} and not review

    def test_a_drop_among_several_moves_of_its_minute_is_counted(self):
        extra = ["Sam Same", "BUF", "QB", "Claim", "Team Alpha", "", CLAIM_ROWS[0][6], "2"]
        frame = pd.DataFrame([r + [i] for i, r in enumerate(CLAIM_ROWS[:2] + [extra], 2)],
                             columns=lf.COLUMNS["CLAIM_DROP"] + ["line"])
        counts = {}
        lf.claim_drop_rows(frame, self.names(), {}, [], counts)
        assert counts["unsure_pairing"] == 1

    def test_legs_of_one_minute_group_by_the_teams_they_connect(self):
        other = ["Sam Same", "BUF", "QB", "Team Alpha", "Team Zulu", TRADE_ROWS[0][5], "3"]
        frame = pd.DataFrame([r + [i] for i, r in enumerate(TRADE_ROWS + [other], 2)],
                             columns=lf.COLUMNS["TRADE"] + ["line"])
        review, counts = [], {}
        rows = lf.trade_rows(frame, self.names(), {}, {}, review, counts)
        assert rows[0]["txSetId"] == rows[1]["txSetId"]
        assert review == [("TRADE", 4, "Sam Same", "Team Alpha", "unknown_team")]
        assert rows[1]["draftPickDisplayParts"]["roundInfo"] == "Round <b>1</b> (Team Charlie)"

    def test_a_minute_the_store_holds_as_two_trades_is_counted_not_merged(self):
        frame = pd.DataFrame([r + [i] for i, r in enumerate(TRADE_ROWS, 2)],
                             columns=lf.COLUMNS["TRADE"] + ["line"])
        at = pd.Timestamp("2026-09-25 15:30")
        counts = {}
        rows = lf.trade_rows(frame, self.names(), {(rt.TRADE_IN, "s2", "A03", at): "fx1"},
                             {(2027, 1, 0, "A03", "A02", at): "fx2"}, [], counts)
        assert [r["txSetId"] for r in rows] == ["fx1", "fx2"]
        assert counts.get("ungroupable_legs", 0) == 0 and counts["reused"] == 2


class TestLoad:
    def test_a_shadow_load_writes_only_the_shadow(self, data):
        download(data / "raw", "20261128_0752")
        before = (data / "data" / "fact_roster_transactions.parquet").read_bytes()
        rt.PICK_REVIEW_PATH.write_text("a real review file", encoding="utf-8")
        result = run(data)
        assert (data / "data" / "fact_roster_transactions.parquet").read_bytes() == before
        assert rt.PICK_REVIEW_PATH.read_text(encoding="utf-8") == "a real review file"
        shadow = moves(table(data, "fact_roster_transactions", shadow=True))
        assert sorted(shadow["event_type"]) == ["claim", "claim", "drop", "trade", "trade_away"]
        assert result["review"] == 1 and result["ledger"]["new"] == 5
        assert pd.read_csv(data / "review" / lf.REVIEW_PATH.name)["reason"].tolist() == ["unknown_player"]
        log = table(data, "fact_trade_log", shadow=True)
        assert sorted(log["asset_kind"]) == ["pick", "player"] and log["transaction_id"].nunique() == 1

    def test_what_the_files_hold_reaches_the_ledger(self, data):
        download(data / "raw", "20261128_0752")
        run(data, "--write")
        ledger = moves(table(data, "fact_roster_transactions")).set_index(["event_type", "scorer_id"])
        assert ledger.loc[("claim", "s5"), "claim_method"] == rt.CLAIM_WAIVER
        assert ledger.loc[("claim", "s5"), "claim_bid"] == 5.0
        assert ledger.loc[("claim", "s4"), "claim_method"] == rt.CLAIM_FREE_AGENT
        assert ledger.loc[("drop", "s1"), "claim_method"] == rt.CLAIM_WAIVER   # paired by minute
        assert ledger.loc[("trade_away", "s2"), "team_key"] == "A02"
        assert ledger.loc[("trade", "s2"), "period"] == 3
        assert ledger["transaction_id"].str.startswith(lf.MINTED).all()

    def test_the_same_files_twice_change_nothing(self, data):
        download(data / "raw", "20261128_0752")
        run(data, "--write")
        first = {n: table(data, n) for n in lf.SHADOW_TABLES}
        result = run(data, "--write")
        for name, frame in first.items():
            pd.testing.assert_frame_equal(table(data, name), frame)
        assert result["ledger"] == {"same": 5, "changed": 0, "new": 0, "gone": 0}
        assert result["store_only"] == 0 and result["reused"] == 5 and "minted" not in result

    def test_a_newer_download_adds_only_the_new_move(self, data):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        download(data / "raw", "20261128_0752", claims=CLAIM_ROWS + [LATE_CLAIM])
        result = run(data, "--write")
        assert result["ledger"] == {"same": 5, "changed": 0, "new": 1, "gone": 0}
        assert result["minted"] == 1

    def test_write_refuses_a_download_that_lacks_a_stored_move(self, data, capsys):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        before = table(data, "fact_roster_transactions")
        download(data / "raw", "20261128_0752", claims=CLAIM_ROWS[1:])
        with pytest.raises(SystemExit, match="nothing written"):
            run(data, "--write")
        pd.testing.assert_frame_equal(table(data, "fact_roster_transactions"), before)
        capsys.readouterr()
        assert run(data)["store_only"] == 1                # a shadow load still reports it
        assert f"by season {{'{SEASON}': 1}}" in capsys.readouterr().out

    def test_write_refuses_a_download_that_lacks_a_stored_pick_leg(self, data):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        before = table(data, "fact_trade_log")
        download(data / "raw", "20261128_0752", trades=TRADE_ROWS[:1])
        with pytest.raises(SystemExit, match="nothing written"):
            run(data, "--write")
        pd.testing.assert_frame_equal(table(data, "fact_trade_log"), before)
        result = run(data)
        assert result["store_only"] == 0 and result["trade_log"]["gone"] == 1

    def test_a_blank_week_stops_the_load_naming_no_scorer(self, data):
        download(data / "raw", "20261128_0752", trades=[TRADE_ROWS[0][:6] + [""]])
        with pytest.raises(RuntimeError) as err:
            run(data)
        assert "s2" not in str(err.value) and "1 transaction leg(s)" in str(err.value)

    def test_the_output_names_no_scorer_team_or_player(self, data, capsys):
        download(data / "raw", "20261128_0752")
        run(data)
        out = capsys.readouterr().out
        for value in ("s1", "s2", "s4", "s5", "A01", "A02", "A03", "Team ", "Drafted", "Claimer"):
            assert value not in out

    def test_the_output_names_no_listed_or_guessed_team(self, data, capsys):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        run(data)
        out = capsys.readouterr().out
        for value in ("Bravoo", "Zulu", "f2", "f3"):
            assert value not in out

    def test_no_network_request(self, data, monkeypatch):
        def refuse(*args, **kwargs):
            raise AssertionError("the loader opened a network connection")
        monkeypatch.setattr(socket.socket, "connect", refuse)
        monkeypatch.setattr(socket, "create_connection", refuse)
        download(data / "raw", "20261128_0752")
        run(data)


def store_bytes(data):
    return {p.name: p.read_bytes() for p in (data / "data").glob("*.parquet")}


def gate_failures(data):
    """The Gates of the seven tables, on the temp store as it stands."""
    suite = etl_checks.run_suite(lf.UNIT_TABLES, data_dir=data / "data", head_rows=lambda name: None)
    return [(r.check, r.table) for r in suite if r.tier == "gate" and not r.ok]


class TestUnit:
    """#879: the ledger and the tables that follow it are one unit."""

    def test_a_new_drop_of_a_guaranteed_contract_has_its_dead_money_and_cap_row(self, data):
        download(data / "raw", "20261128_0752")
        result = run(data, "--write")
        assert result["unit_refused"] is None and result["gates_failed"] == []
        dead = table(data, "fact_dead_money")
        assert set(dead["scorer_id"]) == {"s1"} and set(dead["team_key"]) == {"A01"}
        assert dict(zip(dead["season_id"], dead["dead_money"])) == {SEASON: 1_500_000.0,
                                                                    "2027-2028": 1_200_000.0}
        cap = table(data, "fact_team_cap").set_index(["season_id", "team_key"])
        assert cap.loc[(SEASON, "A01"), "dead_money"] == 1_500_000.0
        assert cap.loc[("2027-2028", "A01"), "dead_money"] == 1_200_000.0
        roster = table(data, "fact_fantasy_teams")
        assert roster["team_key"].nunique() == 28 and "s1" not in set(roster["scorer_id"])
        assert gate_failures(data) == []

    def test_a_gate_that_fails_in_the_shadow_leaves_the_store_as_it_was(self, data, monkeypatch, capsys):
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        monkeypatch.setattr(lf.dead_money, "build_dead_money",
                            lambda ledger, contracts, seasons: etl.empty_frame(
                                etl._table_entry("fact_dead_money")))
        with pytest.raises(SystemExit, match="nothing written to the store") as err:
            run(data, "--write")
        assert "schedule fact_dead_money" in str(err.value)
        assert store_bytes(data) == before
        out = capsys.readouterr().out
        assert "[error] Gate schedule on fact_dead_money: 1 message(s)" in out
        for value in ("s1", "A01", "Team ", "Alex"):
            assert value not in out

    def test_a_missing_team_on_the_roster_holds_the_load_on_the_coverage_gate(self, data):
        download(data / "raw", "20261128_0752")
        ledger = table(data, "fact_roster_transactions")
        ledger[ledger["team_key"] != "A28"].to_parquet(
            data / "data" / "fact_roster_transactions.parquet", index=False)
        before = store_bytes(data)
        with pytest.raises(SystemExit, match="coverage fact_fantasy_teams"):
            run(data, "--write")
        assert store_bytes(data) == before

    def test_a_shadow_run_builds_and_gates_the_unit_and_writes_nothing_to_the_store(self, data):
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        result = run(data)
        assert store_bytes(data) == before
        assert result["gates_failed"] == [] and result["unit_refused"] is None
        assert result["unit"]["fact_fantasy_teams"] == 29       # 28 startup copies, a drop, two claims
        for name in lf.UNIT_TABLES[3:]:
            assert not (data / "data" / f"{name}.parquet").exists()
            assert table(data, name, shadow=True) is not None

    def test_a_write_that_fails_halfway_puts_the_store_back(self, data, monkeypatch):
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        stored = {n: table(data, n) for n in lf.UNIT_TABLES if f"{n}.parquet" in before}
        real, refused = etl.write_table, []

        def refuse_the_cap_table_once(name, df, **kw):
            if name == "fact_team_cap" and etl._capture_dir is None and not refused:
                refused.append(name)
                raise etl.StorageError("refused")
            return real(name, df, **kw)
        monkeypatch.setattr(etl, "write_table", refuse_the_cap_table_once)
        with pytest.raises(SystemExit, match="fact_team_cap was refused.*the store is as it was"):
            run(data, "--write")
        for name in lf.UNIT_TABLES:
            path = data / "data" / f"{name}.parquet"
            if name in stored:
                pd.testing.assert_frame_equal(pd.read_parquet(path), stored[name])
            else:
                assert not path.exists() or len(pd.read_parquet(path)) == 0

    def test_no_saved_roster_reply_in_season_writes_nothing(self, data, capsys):
        now = pd.Timestamp.now(tz="UTC")
        put(data / "data", "dim_scoring_period",
            [{"season_id": SEASON, "period": 1, "start_date": (now - pd.Timedelta(days=3)).tz_localize(None),
              "end_date": (now + pd.Timedelta(days=3)).tz_localize(None),
              "start_at": now - pd.Timedelta(days=3), "end_at": now + pd.Timedelta(days=3),
              "is_playoff": False}])
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        with pytest.raises(SystemExit, match="getTeamRosters.*nothing written"):
            run(data, "--write")
        assert store_bytes(data) == before
        capsys.readouterr()
        assert "getTeamRosters" in run(data)["unit_refused"]       # a shadow run says so and goes on

    def test_the_ledger_is_stamped_with_the_older_download_in_central_time(self, data, tmp_path):
        paths = {"CLAIM_DROP": tmp_path / "x-20261128_0752.csv", "TRADE": tmp_path / "y-20261121_0800.csv"}
        assert lf.ledger_stamp(paths) == pd.Timestamp("2026-11-21 14:00", tz="UTC")
        assert lf.ledger_stamp({**paths, "TRADE": tmp_path / "y-unstamped.csv"}) is None
        assert lf.ledger_stamp({**paths, "TRADE": tmp_path / "y-20261121.csv"}) is None
        download(data / "raw", "20261128_0752")
        run(data, "--write")
        stamped = table(data, "fact_fantasy_teams")["ledger_captured_at"]
        assert set(stamped) == {pd.Timestamp("2026-11-28 13:52", tz="UTC")}

    @pytest.mark.parametrize("name", ["20261128", "unstamped"])
    def test_a_download_with_no_time_in_its_name_leaves_the_stored_ledger_time(self, data, name):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        first = {pd.Timestamp("2026-11-21 14:00", tz="UTC")}
        assert set(table(data, "fact_fantasy_teams")["ledger_captured_at"]) == first
        for old in (data / "raw").glob("*.csv"):
            old.unlink()
        download(data / "raw", name)
        result = run(data, "--write")
        assert result["unit_refused"] is None
        assert set(table(data, "fact_fantasy_teams")["ledger_captured_at"]) == first

    def test_an_old_capture_file_in_the_raw_folder_does_not_take_the_ledger_time_back(self, data):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        first = {pd.Timestamp("2026-11-21 14:00", tz="UTC")}
        old = data / "raw" / "fantrax_txn_history_2026.json"
        old.write_text("{}", encoding="utf-8")
        long_ago = pd.Timestamp("2026-11-01", tz="UTC").timestamp()
        os.utime(old, (long_ago, long_ago))
        for csv_file in (data / "raw").glob("*.csv"):
            csv_file.unlink()
        download(data / "raw", "20261128")
        assert run(data, "--write")["unit_refused"] is None
        assert set(table(data, "fact_fantasy_teams")["ledger_captured_at"]) == first

    def test_the_loaded_rows_hold_up_under_the_gsis_rekey(self, data):
        crosswalk = pd.read_parquet(data / "data" / "dim_fantrax_crosswalk.parquet")
        crosswalk.loc[crosswalk["scorer_id"] == "s5", "gsis_id"] = "oldg"
        entry = etl._table_entry("dim_fantrax_crosswalk")
        crosswalk = crosswalk.reindex(columns=[c["name"] for c in entry["columns"]])
        crosswalk["is_rookie"], crosswalk["match_score"] = False, 100
        crosswalk["match_method"], crosswalk["resolved_date"] = "test", "2026-11-01"
        etl._coerce(crosswalk, entry).to_parquet(data / "data" / "dim_fantrax_crosswalk.parquet",
                                                  index=False)
        put(data / "data", "dim_nfl_players",
            [{"gsis_id": "newg", "display_name": "Pat Claimer", "position": "WR",
              "team_abbr": "MIA", "entry_year": 2020, "last_season": 2026}])
        put(data / "data", "dim_gsis_link", [{"old_gsis_id": "oldg", "new_gsis_id": "newg", "method": "test",
                                     "decided_date": "2026-11-01"}])
        download(data / "raw", "20261128_0752")
        run(data, "--write")
        moved = etl.rekey_gsis_tables()
        assert moved["refused"] == {}
        ledger = table(data, "fact_roster_transactions")
        assert set(ledger.loc[ledger["scorer_id"] == "s5", "gsis_id"].dropna()) == {"newg"}
        assert gate_failures(data) == []


def store_roster_read_at(data, at):
    path = data / "data" / "fact_fantasy_teams.parquet"
    frame = pd.read_parquet(path)
    frame["roster_captured_at"] = pd.Series(pd.Timestamp(at, tz="UTC"), index=frame.index,
                                            dtype="datetime64[us, UTC]")
    frame.to_parquet(path, index=False)


def save_reply(raw, captured_at, period=5, rosters=None, year=2026):
    body = {"captured_at": captured_at}
    if rosters is not None:
        body.update(period=period, rosters=rosters)
    (raw / f"fantrax_public_rosters_{year}_p{period:02d}.json").write_text(
        json.dumps(body), encoding="utf-8")


def full_rosters():
    """A getTeamRosters reply that holds every team's players, invented, as the
    ledger of CLAIM_ROWS and TRADE_ROWS leaves them: a team's startup player,
    less the one cut or traded away, plus the ones claimed or traded in."""
    held = {key: [] for key in LEAGUE}
    for scorer, team in HOLDER.items():
        held[team].append(scorer)
    held["A01"].remove("s1")
    held["A01"].append("s5")
    held["A02"].remove("s2")
    held["A02"].append("s4")
    held["A03"].append("s2")
    status = {"s5": "RESERVE", "s4": "MINORS"}
    return {LEAGUE[key][0]: {"rosterItems": [{"id": s, "status": status.get(s, "ACTIVE"),
                                              "contract": {"name": "1st"}, "salary": 3_000_000}
                                             for s in scorers]}
            for key, scorers in held.items()}


class TestRosterReplyAge:
    """F1 of PR #928: the roster is built from the saved reply whatever its age,
    so a reply older than the stored roster must stop the load."""

    @pytest.fixture
    def stored(self, data):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        store_roster_read_at(data, "2026-12-10 12:00")
        return data

    @pytest.mark.parametrize("reply", ["2026-12-01T12:00:00+00:00", None], ids=["older", "none saved"])
    def test_a_reply_older_than_the_stored_roster_or_none_writes_nothing(self, stored, reply, capsys):
        data = stored
        if reply:
            save_reply(data / "raw", reply)
        download(data / "raw", "20261128_0752", claims=CLAIM_ROWS + [LATE_CLAIM])
        before = store_bytes(data)
        with pytest.raises(SystemExit, match=r"older than the roster in the store.*run 04r.*nothing written"):
            run(data, "--write")
        assert store_bytes(data) == before
        result = run(data)
        assert "older than the roster in the store" in result["unit_refused"]
        assert ".\\run.ps1 -Store notebooks\\04r_fantrax_roster_state.py" in result["unit_refused"]
        assert result["unit"] == {} and result["gates_failed"] == []
        assert store_bytes(data) == before
        out = capsys.readouterr().out
        assert "[warn] the tables that follow the ledger were not built" in out
        read = "never (none saved" if reply is None else "at 2026-12-01T12:00:00+00:00"
        assert read in out and (result["roster_reply_at"] is None) == (reply is None)

    def test_a_reply_as_new_as_the_stored_roster_passes_the_check(self, stored):
        save_reply(stored / "raw", "2026-12-10T12:00:00+00:00")
        lf.check_roster_reply(stored / "raw")
        save_reply(stored / "raw", "2026-12-11T00:00:00+00:00", period=6)
        lf.check_roster_reply(stored / "raw")

    def test_a_store_that_never_held_a_roster_read_time_needs_no_reply(self, data):
        download(data / "raw", "20261128_0752")
        lf.check_roster_reply(data / "raw")
        assert run(data, "--write")["unit_refused"] is None


class TestRosterReplyWithRosters:
    """F15 of PR #928 (#968): a load with a saved reply that holds every team's
    roster, through the unit and its Gates."""

    def test_a_load_with_a_full_roster_reply_builds_the_unit_from_it_and_passes_the_gates(self, data):
        read = "2026-11-28T14:00:00+00:00"
        save_reply(data / "raw", read, rosters=full_rosters())
        download(data / "raw", "20261128_0752")
        shadow = run(data)
        assert shadow["unit_refused"] is None and shadow["gates_failed"] == []
        assert shadow["roster_reply_at"] == pd.Timestamp(read)
        assert shadow["unit"]["fact_fantasy_teams"] == 29
        written = run(data, "--write")
        assert written["unit_refused"] is None and written["gates_failed"] == []
        roster = table(data, "fact_fantasy_teams")
        assert set(roster["roster_captured_at"]) == {pd.Timestamp(read)}
        assert set(roster["ledger_captured_at"]) == {pd.Timestamp("2026-11-28 13:52", tz="UTC")}
        assert roster["roster_slot"].notna().all()
        assert dict(roster.set_index("scorer_id")["roster_slot"].loc[["s5", "s4", "s2"]]) == {
            "s5": "Bench", "s4": "Minors", "s2": "Starter"}
        assert roster["team_key"].nunique() == 28 and "s1" not in set(roster["scorer_id"])
        assert set(roster.loc[roster["scorer_id"] == "s2", "team_key"]) == {"A03"}
        for name in lf.UNIT_TABLES:
            assert (data / "data" / f"{name}.parquet").exists()
            assert len(table(data, name)) > 0 or name == "fact_contract_move"      # no list on this roster
        dead = table(data, "fact_dead_money")
        assert set(dead["scorer_id"]) == {"s1"}
        cap = table(data, "fact_team_cap").set_index(["season_id", "team_key"])
        assert cap.loc[(SEASON, "A01"), "dead_money"] == 1_500_000.0
        assert gate_failures(data) == []


class TestSeasonHold:
    """ADR-0024, decision 10: while the season Fantrax reports is not the
    dim_season season of the league day, the Daily Run puts fantrax_core back
    each day, so `--write` refuses and a shadow load is unchanged."""

    HELD = [("2027-02-20", 2027), ("2027-03-05", 2026)]

    @pytest.mark.parametrize("day,year", HELD, ids=["Fantrax ahead", "Fantrax behind"])
    def test_write_refuses_while_the_two_seasons_differ(self, data, monkeypatch, day, year):
        pin_league_day(monkeypatch, day)
        save_reply(data / "raw", "2026-11-28T14:00:00+00:00", rosters=full_rosters(), year=year)
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        with pytest.raises(SystemExit, match=r"--write: Fantrax reports season .* publishes nothing.*"
                                             r"ADR-0024.*Nothing written to the store"):
            run(data, "--write")
        assert store_bytes(data) == before

    @pytest.mark.parametrize("day,year", HELD, ids=["Fantrax ahead", "Fantrax behind"])
    def test_a_shadow_load_is_unchanged_in_a_hold(self, data, monkeypatch, day, year):
        pin_league_day(monkeypatch, day)
        save_reply(data / "raw", "2026-11-28T14:00:00+00:00", rosters=full_rosters(), year=year)
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        result = run(data)
        assert result["unit_refused"] is None and result["gates_failed"] == []
        assert store_bytes(data) == before

    def test_write_goes_through_when_the_two_seasons_agree(self, data, monkeypatch):
        pin_league_day(monkeypatch, "2026-12-01")
        save_reply(data / "raw", "2026-11-28T14:00:00+00:00", rosters=full_rosters(), year=2026)
        download(data / "raw", "20261128_0752")
        assert run(data, "--write")["unit_refused"] is None
        assert len(table(data, "fact_fantasy_teams")) > 0

    def test_a_raw_folder_with_no_reply_is_no_hold(self, data, monkeypatch):
        pin_league_day(monkeypatch, "2027-03-05")
        assert lf.season_hold_now(data / "raw") is None


class TestRosterReplyAgainstTheDownload:
    """F14 (#968): a reply read before the newer download is refused; one as new
    or newer goes on; a name with no time cannot be compared."""

    DOWNLOAD_AT = pd.Timestamp("2026-11-28 13:52", tz="UTC")      # 20261128_0752, Central

    def load(self, data, stamp="20261128_0752"):
        download(data / "raw", stamp)

    @pytest.mark.parametrize("read", [
        "2026-11-28T13:51:00+00:00",
        "2026-11-28T10:00:00+00:00",      # later than 07:52 as clock text, earlier as the instant
        "2026-11-28T07:51:00-06:00",      # 13:51 UTC
    ], ids=["a minute older", "older only as an instant", "other offset"])
    def test_a_reply_read_before_the_download_writes_nothing(self, data, read, capsys):
        save_reply(data / "raw", read, rosters=full_rosters())
        self.load(data)
        before = store_bytes(data)
        with pytest.raises(SystemExit, match=r"before the newer download.*run 04r.*nothing written to the store"):
            run(data, "--write")
        assert store_bytes(data) == before
        result = run(data)
        text = result["unit_refused"]
        assert pd.Timestamp(read).tz_convert("UTC").isoformat() in text
        assert self.DOWNLOAD_AT.isoformat() in text
        assert ".\\run.ps1 -Store notebooks\\04r_fantrax_roster_state.py" in text
        assert result["unit"] == {} and result["gates_failed"] == []
        assert store_bytes(data) == before
        assert "[warn] the tables that follow the ledger were not built" in capsys.readouterr().out

    def test_a_reply_older_than_the_download_is_refused_with_no_stored_roster_time(self, data):
        save_reply(data / "raw", "2026-11-28T13:51:00+00:00", rosters=full_rosters())
        self.load(data)
        assert not (data / "data" / "fact_fantasy_teams.parquet").exists()
        with pytest.raises(lf.UnitRefused, match="before the newer download"):
            lf.check_download_time(data / "raw", self.DOWNLOAD_AT)

    @pytest.mark.parametrize("read", ["2026-11-28T13:52:00+00:00", "2026-11-28T13:53:00+00:00",
                                      "2026-11-28T07:53:00-06:00", "2026-12-02T09:00:00+00:00"],
                             ids=["as new", "a minute newer", "newer, other offset", "days newer"])
    def test_a_reply_as_new_as_the_download_or_newer_goes_on(self, data, read, capsys):
        save_reply(data / "raw", read, rosters=full_rosters())
        self.load(data)
        lf.check_download_time(data / "raw", self.DOWNLOAD_AT)
        capsys.readouterr()
        result = run(data, "--write")
        assert result["unit_refused"] is None and result["gates_failed"] == []
        assert set(table(data, "fact_fantasy_teams")["roster_captured_at"]) == {pd.Timestamp(read)}
        assert "cannot be compared" not in capsys.readouterr().out

    @pytest.mark.parametrize("stamp", ["20261128", "unstamped"])
    def test_a_download_name_with_no_time_says_so_in_one_line_and_goes_on(self, data, stamp, capsys):
        save_reply(data / "raw", "2026-11-01T00:00:00+00:00", rosters=full_rosters())
        self.load(data, stamp)
        result = run(data, "--write")
        assert result["unit_refused"] is None and result["gates_failed"] == []
        out = capsys.readouterr().out
        assert out.count("cannot be compared") == 1
        line = next(l for l in out.splitlines() if "cannot be compared" in l)
        assert line.startswith("[info] a download's name holds no time")

    def two_downloads(self, data, claims, trades):
        write_csv(data / "raw" / f"Fantrax-Transaction-History-Claims+Drops-Made Up League-{claims}.csv",
                  "CLAIM_DROP", CLAIM_ROWS)
        write_csv(data / "raw" / f"Fantrax-Transaction-History-Trade-Made Up League-{trades}.csv",
                  "TRADE", TRADE_ROWS)

    @pytest.mark.parametrize("claims, trades", [("20261128_0752", "20261128_0900"),
                                                ("20261128_0900", "20261128_0752")],
                             ids=["trades newer", "claims newer"])
    @pytest.mark.parametrize("read", ["2026-11-28T13:55:00+00:00", "2026-11-28T14:59:00+00:00"],
                             ids=["between the downloads", "a minute before the newer"])
    def test_a_reply_read_between_two_downloads_is_refused_with_the_newer_ones_time(
            self, data, claims, trades, read):
        self.two_downloads(data, claims, trades)
        save_reply(data / "raw", read, rosters=full_rosters())
        before = store_bytes(data)
        with pytest.raises(SystemExit, match=r"before the newer download.*nothing written to the store"):
            run(data, "--write")
        assert store_bytes(data) == before
        text = run(data)["unit_refused"]
        assert "2026-11-28T15:00:00+00:00" in text and "2026-11-28T13:52:00+00:00" not in text

    @pytest.mark.parametrize("read", ["2026-11-28T15:00:00+00:00", "2026-11-28T15:30:00+00:00"],
                             ids=["as new as the newer", "newer than both"])
    def test_a_reply_as_new_as_the_newer_of_two_downloads_goes_on_and_the_ledger_stays_the_older(
            self, data, read):
        self.two_downloads(data, "20261128_0752", "20261128_0900")
        save_reply(data / "raw", read, rosters=full_rosters())
        assert run(data, "--write")["unit_refused"] is None
        assert set(table(data, "fact_fantasy_teams")["ledger_captured_at"]) == {self.DOWNLOAD_AT}

    @pytest.mark.parametrize("claims, trades", [("20261128_0752", "20261128"), ("20261128", "20261128_0752")],
                             ids=["trade name has no time", "claims name has no time"])
    def test_a_name_with_no_time_on_either_download_cannot_be_compared_and_goes_on(
            self, data, claims, trades, capsys):
        self.two_downloads(data, claims, trades)
        save_reply(data / "raw", "2026-11-01T00:00:00+00:00", rosters=full_rosters())
        assert run(data)["unit_refused"] is None
        assert capsys.readouterr().out.count("cannot be compared") == 1

    def test_a_name_with_no_time_and_no_saved_reply_has_nothing_to_compare(self, data, capsys):
        self.load(data, "20261128")
        lf.check_download_time(data / "raw", None)
        assert run(data)["unit_refused"] is None
        assert "cannot be compared" not in capsys.readouterr().out


class FakeBackend:
    """Stands in for etl_storage_pg: records the one load it is given."""
    URL_ENV = "FAKE_DATABASE_URL"

    def __init__(self, problems=(), error=None):
        self.calls, self.problems, self.error = [], list(problems), error

    def load_published(self, url, frames, replace=False, built_roster_at=None):
        self.calls.append((url, dict(frames), replace))
        self.built = built_roster_at
        if self.error:
            raise self.error
        return types.SimpleNamespace(problems=self.problems)

    @staticmethod
    def describe(exc):
        return type(exc).__name__

    @staticmethod
    def scrub(text):
        return "scrubbed"


class TestWriteUnit:
    """F2 of PR #928: the unit is one transaction on Postgres, and an interrupt
    puts the parquet store back."""

    @pytest.fixture
    def shadow(self, data):
        download(data / "raw", "20261128_0752")
        run(data)
        return data, data / "review" / "shadow"

    def backend(self, monkeypatch, **kw):
        fake = FakeBackend(**kw)
        monkeypatch.setattr(etl, "_backend", lambda: fake)
        monkeypatch.setenv(fake.URL_ENV, "postgresql://made-up")
        return fake

    def test_postgres_gets_the_whole_unit_in_one_replacing_load(self, shadow, monkeypatch):
        data, folder = shadow
        before = store_bytes(data)
        fake = self.backend(monkeypatch)
        assert lf.write_unit(folder) == len(lf.UNIT_TABLES)
        (url, frames, replace), = fake.calls
        assert url == "postgresql://made-up" and replace is True
        assert list(frames) == list(lf.UNIT_TABLES)
        pd.testing.assert_frame_equal(frames["fact_dead_money"], table(data, "fact_dead_money", shadow=True),
                                      check_dtype=False)
        assert store_bytes(data) == before                        # the checkout's files are not the store

    def test_the_roster_time_the_unit_was_built_from_goes_to_the_transaction(self, shadow, monkeypatch):
        data, folder = shadow
        fake = self.backend(monkeypatch)
        lf.write_unit(folder)
        assert fake.built is None                                  # built from the ledger replay: no read time
        at = pd.Timestamp("2026-12-10 12:00", tz="UTC")
        path = folder / "fact_fantasy_teams.parquet"
        frame = pd.read_parquet(path)
        frame["roster_captured_at"] = pd.Series(at, index=frame.index, dtype="datetime64[us, UTC]")
        frame.to_parquet(path, index=False)
        lf.write_unit(folder)
        assert fake.built == at

    def test_a_refusal_for_a_newer_stored_roster_writes_nothing(self, shadow, monkeypatch):
        data, folder = shadow
        self.backend(monkeypatch, problems=["fact_fantasy_teams: the stored roster is newer"])
        with pytest.raises(SystemExit, match=r"refused the unit.*nothing written"):
            lf.write_unit(folder)

    def test_a_filled_in_review_file_open_elsewhere_does_not_hide_a_finished_load(self, data, monkeypatch,
                                                                                   capsys):
        download(data / "raw", "20261128_0752")

        def locked(shadow_dir):
            raise PermissionError("open in another program")
        monkeypatch.setattr(lf, "copy_review_files", locked)
        run(data, "--write")
        out = capsys.readouterr().out
        assert "[warn] the tables are written, but the pick-review files could not be copied" in out
        assert "PermissionError" in out
        assert "fact_team_cap.parquet" in {p.name for p in (data / "data").glob("*.parquet")}

    @pytest.mark.parametrize("kw, match", [
        ({"problems": ["fk of a row"]}, r"refused the unit \(1 problem\(s\); scrubbed\); nothing written"),
        ({"error": ConnectionError("lost")}, r"database load failed \(ConnectionError\); nothing written")],
        ids=["refused", "lost connection"])
    def test_a_refusal_or_a_lost_connection_writes_nothing(self, shadow, monkeypatch, kw, match):
        data, folder = shadow
        self.backend(monkeypatch, **kw)
        with pytest.raises(SystemExit, match=match):
            lf.write_unit(folder)

    def test_no_database_url_writes_nothing(self, shadow, monkeypatch):
        data, folder = shadow
        fake = self.backend(monkeypatch)
        monkeypatch.delenv(fake.URL_ENV)
        with pytest.raises(SystemExit, match=r"FAKE_DATABASE_URL is not set; nothing written"):
            lf.write_unit(folder)
        assert not fake.calls

    def test_an_interrupt_halfway_puts_the_parquet_store_back_and_goes_on_up(self, data, monkeypatch):
        download(data / "raw", "20261128_0752")
        before = store_bytes(data)
        stored = {n: table(data, n) for n in lf.UNIT_TABLES if f"{n}.parquet" in before}
        real, hit = etl.write_table, []

        def interrupt_on_the_cap_table_once(name, df, **kw):
            if name == "fact_team_cap" and etl._capture_dir is None and not hit:
                hit.append(name)
                raise KeyboardInterrupt
            return real(name, df, **kw)
        monkeypatch.setattr(etl, "write_table", interrupt_on_the_cap_table_once)
        with pytest.raises(KeyboardInterrupt):
            run(data, "--write")
        assert hit
        for name in lf.UNIT_TABLES:
            path = data / "data" / f"{name}.parquet"
            if name in stored:
                pd.testing.assert_frame_equal(pd.read_parquet(path), stored[name])
            else:
                assert not path.exists() or len(pd.read_parquet(path)) == 0


class TestBackendInTheAnswer:
    """F3 of PR #928: a write to the checkout's files does not claim a publish."""

    def test_a_parquet_write_says_it_is_not_the_store_the_daily_run_publishes_from(self, data, capsys):
        download(data / "raw", "20261128_0752")
        run(data, "--write")
        out = capsys.readouterr().out
        assert "[warn] written to the checkout's data/ files: 7 table(s)" in out
        assert "NOT the store the Daily Run publishes from" in out
        assert "run.ps1 -Store scripts\\load_fantrax_history.py --write" in out
        assert "next Daily Run publishes them" not in out and "Postgres store" not in out

    def test_a_shadow_run_claims_no_write_at_all(self, data, capsys):
        download(data / "raw", "20261128_0752")
        run(data)
        out = capsys.readouterr().out
        assert "written to" not in out and "publishes" not in out

    def test_the_docstring_gives_the_store_command(self):
        assert ".\\run.ps1 -Store scripts\\load_fantrax_history.py [--write]" in lf.__doc__


def alias(*rows):
    """Crosswalk rows (name_clean, fantrax_team_id, decision) into the temp store."""
    etl.write_table(etl.TEAM_ALIAS_TABLE, ln._frame(
        [(n, t, d, None, "test", pd.Timestamp("2026-11-28", tz="UTC")) for n, t, d in rows]))


class TestTeamNameCrosswalk:
    def test_an_old_name_resolves_through_the_crosswalk(self, data):
        alias(("old bravo", "f2", "owner"))
        claims = CLAIM_ROWS[:2] + [CLAIM_ROWS[2][:4] + ["Old  BRAVO"] + CLAIM_ROWS[2][5:]] + CLAIM_ROWS[3:]
        download(data / "raw", "20261128_0752", claims=claims)
        result = run(data)
        assert result["team_names"]["crosswalk"] == 1 and result["team_names"]["listed"] == 0
        assert result["review"] == 1                       # the unknown player only
        shadow = moves(table(data, "fact_roster_transactions", shadow=True)).set_index(["event_type", "scorer_id"])
        assert shadow.loc[("claim", "s4"), "team_key"] == "A02"
        assert not lf.TEAM_REVIEW_PATH.exists()

    def test_a_guess_is_used_in_the_shadow_and_listed_after_the_names_that_need_the_owner(self, data):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        result = run(data)
        assert result["team_names"] == {"crosswalk": 0, "current": 3, "guess": 1, "listed": 1}
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        assert list(listed.columns) == etl.TEAM_NAME_REVIEW_COLS
        assert listed["reason"].tolist() == ["no_guess", "guess_90"]
        assert listed.loc[0, "name"] == "Zulu Club" and pd.isna(listed.loc[0, "fantrax_team_id"])
        assert listed.loc[1, "fantrax_team_id"] == "f2" and listed.loc[1, "best_guess_team_key"] == "A02"
        reasons = pd.read_csv(lf.REVIEW_PATH)["reason"].tolist()
        assert sorted(reasons) == ["unknown_player", "unknown_team"]
        shadow = moves(table(data, "fact_roster_transactions", shadow=True)).set_index(["event_type", "scorer_id"])
        assert shadow.loc[("claim", "s4"), "team_key"] == "A02"

    def test_write_refuses_while_a_name_resolves_only_by_a_guess(self, data):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        before = table(data, "fact_roster_transactions")
        with pytest.raises(SystemExit, match="guess not yet applied"):
            run(data, "--write")
        pd.testing.assert_frame_equal(table(data, "fact_roster_transactions"), before)

    def test_the_owner_list_applied_resolves_every_name_and_write_goes_through(self, data, monkeypatch):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        run(data)
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        listed.loc[listed["name"] == "Zulu Club", "fantrax_team_id"] = "f3"
        listed.to_csv(lf.TEAM_REVIEW_PATH, index=False)
        monkeypatch.setattr(ln, "REVIEW_PATH", lf.TEAM_REVIEW_PATH)
        assert ln.main(["--apply"])["owner"] == 1
        result = run(data, "--write")
        assert result["team_names"] == {"crosswalk": 2, "current": 3, "guess": 0, "listed": 0}
        ledger = moves(table(data, "fact_roster_transactions")).set_index(["event_type", "scorer_id"])
        assert ledger.loc[("claim", "s3"), "team_key"] == "A03"
        assert not lf.TEAM_REVIEW_PATH.exists()

    def fill(self, name, team_id):
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        listed.loc[listed["name"] == name, "fantrax_team_id"] = team_id
        listed.to_csv(lf.TEAM_REVIEW_PATH, index=False)

    def test_a_second_run_keeps_the_team_id_the_owner_filled(self, data, capsys):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        run(data)
        self.fill("Zulu Club", "f3")
        capsys.readouterr()
        run(data)
        out = capsys.readouterr().out
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str).set_index("name")
        assert listed.loc["Zulu Club", "fantrax_team_id"] == "f3"
        assert listed.loc["Zulu Club", "reason"] == "no_guess"
        assert listed.loc["Team Bravoo", "fantrax_team_id"] == "f2"
        assert len(listed) == 2
        assert "1 team id(s) the owner filled carried onto the new list, 0 kept" in out
        for value in ("Zulu", "Bravoo", "f2", "f3"):
            assert value not in out

    def test_a_guess_the_loader_filled_is_rebuilt_not_kept(self, data, capsys):
        download(data / "raw", "20261121_0800", claims=RENAMED)
        run(data)
        download(data / "raw", "20261128_0752", claims=CLAIM_ROWS + [ZULU])
        capsys.readouterr()
        run(data)
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        assert listed["name"].tolist() == ["Zulu Club"]
        assert pd.isna(listed.loc[0, "fantrax_team_id"])
        assert "carried" not in capsys.readouterr().out

    def test_a_guess_the_owner_changed_is_his(self, data):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        run(data)
        self.fill("Team Bravoo", "f1")
        run(data)
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str).set_index("name")
        assert listed.loc["Team Bravoo", "fantrax_team_id"] == "f1"

    def test_a_filled_row_stays_until_the_crosswalk_holds_it(self, data, monkeypatch, capsys):
        download(data / "raw", "20261121_0800", claims=RENAMED)
        run(data)
        self.fill("Zulu Club", "f3")
        download(data / "raw", "20261128_0752", claims=CLAIM_ROWS)
        capsys.readouterr()
        run(data)
        assert "0 team id(s) the owner filled carried onto the new list, 1 kept" in capsys.readouterr().out
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        assert listed["name"].tolist() == ["Zulu Club"] and listed.loc[0, "fantrax_team_id"] == "f3"
        monkeypatch.setattr(ln, "REVIEW_PATH", lf.TEAM_REVIEW_PATH)
        assert ln.main(["--apply"])["owner"] == 1
        run(data)
        assert not lf.TEAM_REVIEW_PATH.exists()

    def test_a_list_that_lacks_a_column_stops_the_run_and_is_left_as_it_is(self, data):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        run(data)
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str).drop(columns="reason")
        listed.to_csv(lf.TEAM_REVIEW_PATH, index=False)
        before = lf.TEAM_REVIEW_PATH.read_bytes()
        with pytest.raises(SystemExit, match=r"lacks column\(s\) \['reason'\].*left as it is"):
            run(data)
        assert lf.TEAM_REVIEW_PATH.read_bytes() == before

    def test_a_name_the_owner_gave_two_ids_keeps_both_rows_and_apply_refuses_them(self, data, monkeypatch,
                                                                                capsys):
        download(data / "raw", "20261128_0752", claims=RENAMED)
        run(data)
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        listed.loc[listed["name"] == "Zulu Club", "fantrax_team_id"] = "f3"
        extra = listed[listed["name"] == "Zulu Club"].assign(name="zulu  CLUB", fantrax_team_id="f1")
        pd.concat([listed, extra]).to_csv(lf.TEAM_REVIEW_PATH, index=False)
        capsys.readouterr()
        run(data)
        assert "2 given two team ids" in capsys.readouterr().out
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        zulu = listed[listed["name"].map(etl.clean_team_name) == "zulu club"]
        assert sorted(zulu["fantrax_team_id"]) == ["f1", "f3"]
        monkeypatch.setattr(ln, "REVIEW_PATH", lf.TEAM_REVIEW_PATH)
        result = ln.main(["--apply"])
        assert result["two_ids"] == 2 and result["owner"] == 0

    def test_a_kept_row_says_why_it_is_kept(self, data, capsys):
        alias(("team alpha", "f2", "owner"))
        download(data / "raw", "20261121_0800", claims=CLAIM_ROWS + [ZULU])
        run(data)
        self.fill("Team Alpha", "f1")
        self.fill("Zulu Club", "f3")
        download(data / "raw", "20261128_0752", claims=CLAIM_ROWS[2:])
        capsys.readouterr()
        run(data)
        out = capsys.readouterr().out
        assert "2 kept until the crosswalk holds them, 1 still ambiguous in the crosswalk, " \
               "1 not yet in the crosswalk" in out

    def test_the_warning_counts_only_names_with_no_team_id_filled(self, data, capsys):
        download(data / "raw", "20261128_0752", claims=RENAMED + [["Sam Same", "BUF", "QB", "Claim",
                                                                    "Yankee Club", "", "Thu Sep 17, 2026, 5:00PM", "2"]])
        run(data)
        self.fill("Zulu Club", "f3")
        capsys.readouterr()
        run(data)
        assert "1 name(s) need the owner's team id, 1 filled by him, 1 taken guess(es)" in capsys.readouterr().out

    def test_a_pick_hint_is_a_team_name_too(self):
        names = TestIds().names()
        names.known = etl.team_names(pd.DataFrame([(k, f, n) for k, (f, n) in TEAMS.items()],
                                                  columns=["team_key", "fantrax_team_id", "team_name"]),
                                     pd.DataFrame([("old charlie", "f3")], columns=["name_clean", "fantrax_team_id"]))
        frame = pd.DataFrame([["2027 Draft Pick, Round 1 (Old Charlie)"] + TRADE_ROWS[1][1:] + [2],
                              ["2027 Draft Pick, Round 2 (Zulu Club)"] + TRADE_ROWS[1][1:] + [3]],
                             columns=lf.COLUMNS["TRADE"] + ["line"])
        lf.trade_rows(frame, names, {}, {}, [], {})
        assert names.pick_hints()["old charlie"] == "A03"
        assert names.review_frame()["name"].tolist() == ["Zulu Club"]

    def renamed_into_a_crosswalk_name(self):
        """Team A03 now carries the name the crosswalk holds for team A02."""
        teams = pd.DataFrame([("A01", "f1", "Team Alpha"), ("A02", "f2", "Team Bravo"),
                              ("A03", "f3", "Old Bravo")], columns=["team_key", "fantrax_team_id", "team_name"])
        aliases = pd.DataFrame([("old bravo", "f2"), ("gone club", "f9")],
                               columns=["name_clean", "fantrax_team_id"])
        return lf.Names(teams, pd.DataFrame(columns=["scorer_id", "player_name", "nfl_team", "position_raw"]),
                        set(), aliases)

    def test_a_name_two_teams_carry_resolves_in_neither_the_loader_nor_the_pick_hints(self):
        names = self.renamed_into_a_crosswalk_name()
        assert names.team("Old Bravo") == (None, "ambiguous_team")
        hints = names.pick_hints()
        assert "old bravo" not in hints and hints["team bravo"] == "A02"
        twins = TestNames().names()                          # two current teams share a name
        assert "team alpha" not in twins.pick_hints() and "team alpha " not in twins.pick_hints()

    def test_a_crosswalk_row_of_a_team_id_no_longer_held_resolves_nothing(self):
        names = self.renamed_into_a_crosswalk_name()
        assert names.stale_aliases == 1 and ("gone club", "f9") not in names.known.known
        assert names.team("Gone Club") == (None, "unknown_team")

    def test_a_crosswalk_row_of_a_team_id_no_longer_held_keeps_its_name_ambiguous(self):
        teams = pd.DataFrame([(k, f, n) for k, (f, n) in TEAMS.items()],
                             columns=["team_key", "fantrax_team_id", "team_name"])
        names = lf.Names(teams, pd.DataFrame(columns=["scorer_id", "player_name", "nfl_team", "position_raw"]),
                         set(), pd.DataFrame([("team bravo", "f9")], columns=["name_clean", "fantrax_team_id"]))
        assert names.stale_aliases == 1
        assert names.team("Team Bravo") == (None, "ambiguous_team")
        assert "team bravo" not in names.pick_hints()

    @pytest.mark.parametrize("holder_renamed", [False, True], ids=["while the holder keeps it", "after he renames"])
    def test_every_row_of_a_name_two_teams_carried_goes_to_the_owner_s_list(self, data, holder_renamed):
        alias(("team bravo", "f2", "seed"), ("team bravo", "f3", "seed"))
        if holder_renamed:
            teams = pd.read_parquet(data / "data" / "dim_fantasy_teams.parquet")
            teams.loc[teams["team_key"] == "A02", "team_name"] = "Team Omega"
            teams.to_parquet(data / "data" / "dim_fantasy_teams.parquet", index=False)
        download(data / "raw", "20261128_0752")
        result = run(data)
        review = pd.read_csv(lf.REVIEW_PATH)
        assert review["reason"].tolist().count("ambiguous_team") == 3
        assert result["review"] == 4                        # three Team Bravo rows and the unknown player
        listed = pd.read_csv(lf.TEAM_REVIEW_PATH, dtype=str)
        assert listed["reason"].tolist() == ["two_teams"] and listed.loc[0, "rows"] == "3"
        shadow = moves(table(data, "fact_roster_transactions", shadow=True))
        assert "s4" not in set(shadow.loc[shadow["event_type"] == "claim", "scorer_id"])

    def test_a_name_as_the_run_saw_it_reaches_the_pick_hints(self):
        names = TestIds().names()
        names.team("  Team   BRAVO ")
        assert names.pick_hints()["team   bravo"] == "A02"

    def test_02d_gets_only_the_loader_s_names(self, data, monkeypatch):
        alias(("team alpha", "f2", "owner"))                 # the crosswalk and the current name disagree
        seen = {}
        resolve = rt.resolve_pick_legs

        def spy(trade_log, slotted, future, name_lut):
            seen.update(name_lut)
            return resolve(trade_log, slotted, future, name_lut)
        monkeypatch.setattr(rt, "resolve_pick_legs", spy)
        download(data / "raw", "20261128_0752")
        run(data)
        assert seen and "team alpha" not in seen and seen["team charlie"] == "A03"

    def test_a_left_out_pick_leg_of_the_same_year_and_round_explains_a_gap(self, data):
        shadow = data / "review" / "shadow"
        shadow.mkdir()
        pd.DataFrame([("2027|A01|1", "A01", "A02"), (f"{SEASON}|D1|S001", "A01", "A03")],
                     columns=rt.PICK_OWNER_REVIEW_COLS).to_csv(shadow / rt.PICK_OWNER_REVIEW_PATH.name, index=False)
        assert lf.pick_gaps(shadow, [(2027, 1)]) == {"explained": 1, "not_explained": 1}
        left = []
        frame = pd.DataFrame([["2027 Draft Pick, Round 1 (Team Charlie)", "", "", "Zulu Club", "Team Bravo",
                               TRADE_ROWS[1][5], "3", 2]], columns=lf.COLUMNS["TRADE"] + ["line"])
        lf.trade_rows(frame, TestIds().names(), {}, {}, [], {}, left)
        assert left == [(2027, 1)]


def older(n, day="Fri Sep 11, 2026"):
    """`n` made-up trades of a filler player to Team Alpha, one minute apart, all
    before the stored trade of TRADE_ROWS (Sep 25)."""
    teams = range(4, 4 + n)                 # Team 03 is "Team Charlie" in this league
    # A ring: each team passes its one filler to the next, so every team still holds one.
    return [[f"Filler {i:02d}", "NYG", "TE", f"Team {i:02d}", f"Team {4 + (i - 3) % n:02d}",
             f"{day}, 10:{i:02d}AM", "1"] for i in teams]


class TestOlderTrades:
    """#1181: a download of every submitted trade, not the completed ones."""

    LOG = pd.DataFrame({"event_date": pd.to_datetime(["2026-09-25 15:30:40", "2026-09-25 15:30:50",
                                                      "2026-09-20 08:00:00"])})

    def test_none_are_older(self):
        assert lf.older_trades([pd.Timestamp("2026-09-26 09:00")], self.LOG) == 0
        assert lf.older_trades([], self.LOG) == 0

    def test_some_are_older_and_not_stored(self):
        minutes = [pd.Timestamp("2026-09-11 10:03"), pd.Timestamp("2026-09-12 10:04"),
                   pd.Timestamp("2026-09-20 08:00"), pd.Timestamp("2026-09-26 09:00")]
        assert lf.older_trades(minutes, self.LOG) == 2          # the stored minute and the newer one: not counted

    def test_no_log_or_an_empty_one_gives_zero(self):
        minutes = [pd.Timestamp("2026-09-11 10:03")]
        assert lf.older_trades(minutes, None) == 0
        assert lf.older_trades(minutes, self.LOG.iloc[0:0]) == 0

    def test_a_trade_at_the_newest_stored_minute_is_counted_only_when_not_stored(self):
        assert lf.older_trades([pd.Timestamp("2026-09-25 15:30")], self.LOG) == 0   # stored, by the minute
        log = pd.DataFrame({"event_date": pd.to_datetime(["2026-09-25 15:30:40", "2026-09-10 08:00:00"])})
        assert lf.older_trades([pd.Timestamp("2026-09-25 15:30")], log) == 0        # the newest itself

    def test_a_trade_newer_than_the_newest_is_not_counted(self):
        assert lf.older_trades([pd.Timestamp("2026-09-25 15:31")], self.LOG) == 0

    def test_two_legs_of_one_minute_count_once(self):
        at = pd.Timestamp("2026-09-11 10:03")
        assert lf.older_trades([at, at, pd.Timestamp("2026-09-11 10:03")], self.LOG) == 1

    def test_the_limit_is_not_zero(self):
        assert lf.OLDER_TRADES_MAX == 3

    def stored_then(self, data, n, **kw):
        download(data / "raw", "20261121_0800")
        run(data, "--write")
        download(data / "raw", "20261128_0752", trades=TRADE_ROWS + older(n), **kw)

    def test_four_older_trades_warn_in_a_shadow_run_and_end_well(self, data, capsys):
        self.stored_then(data, 4)
        capsys.readouterr()
        result = run(data)
        out = capsys.readouterr().out
        assert result["older_trades"] == 4
        assert "[warn] 4 trade(s) are older than the newest stored one and are not in the store" in out
        assert "completed trades only" in out

    def test_four_older_trades_refuse_write_and_leave_the_store(self, data, capsys):
        self.stored_then(data, 4)
        before = store_bytes(data)
        with pytest.raises(SystemExit, match=r"\[error\] --write: 4 trade\(s\) are older.*[Nn]othing written"):
            run(data, "--write")
        assert store_bytes(data) == before

    def test_three_older_trades_write_and_the_count_stands(self, data, capsys):
        self.stored_then(data, 3)
        capsys.readouterr()
        result = run(data, "--write")
        out = capsys.readouterr().out
        assert result["older_trades"] == 3
        assert "[info] 3 trade(s) are older than the newest stored one and are not in the store" in out
        assert "[warn] 3 trade(s)" not in out
        assert "[ok] written" in out or "[warn] written" in out

    def test_a_trade_left_out_for_a_name_is_not_counted(self, data):
        self.stored_then(data, 3, claims=CLAIM_ROWS)
        extra = ["Nobody Known", "SEA", "TE", "Team 04", "Team 05", "Fri Sep 11, 2026, 11:00AM", "1"]
        download(data / "raw", "20261129_0900", trades=TRADE_ROWS + older(3) + [extra])
        assert run(data)["older_trades"] == 3

    def test_the_output_names_no_team_or_player(self, data, capsys):
        self.stored_then(data, 4)
        capsys.readouterr()
        run(data)
        out = capsys.readouterr().out
        for value in ("Team ", "Filler", "Drafted", "A03", "t03", "2026-09-11"):
            assert value not in out
