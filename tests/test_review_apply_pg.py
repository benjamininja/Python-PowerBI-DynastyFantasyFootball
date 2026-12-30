"""#789 on the throwaway Postgres: the apply step's one transaction, through the
seam. The open rows are locked FOR UPDATE before the decisions are read, so a
decision withdrawn before the lock is not applied and one withdrawn after it is
refused by the guard. The three real planners (`plan_fuzzy`, `plan_fantrax`,
`plan_dynasty`) each apply one decision here on made-up rows and the written
tables are read back, so their typed reads and upserts run where the daily run
runs them (#1045). The decisions are written by the admin login of the
throwaway server (PGUSER, PGPASSWORD): etl_writer may only read
app.review_decision. Made-up rows only. Skips without TEST_DATABASE_URL
(REQUIRE_TEST_DATABASE=1 makes that a failure).
"""
import json
import os
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import pandas as pd
import pytest

import etl_helpers as etl
import etl_review_apply as ra
import etl_storage_pg as pg
from test_etl_storage import database_url, empty_published
from test_review_apply import (NEW_SNAP, changed_rows, dyn, rank_key, rank_row, ranking, seed,
                               fantrax as fantrax_row, fuzzy as fuzzy_row)
from test_review_tables import T1, T2, T3, fantrax, stored

pytestmark = pytest.mark.pg

NAME = "review_fantrax_crosswalk"
KEY = ["scorer_id"]
DECIDER = "00000000-0000-0000-0000-0000000000d1"


def admin_url(url):
    user, secret = os.environ.get("PGUSER"), os.environ.get("PGPASSWORD")
    if not user or not secret or user == "etl_writer":
        if os.environ.get("REQUIRE_TEST_DATABASE"):
            pytest.fail("REQUIRE_TEST_DATABASE is set but PGUSER and PGPASSWORD are not", pytrace=False)
        pytest.skip("PGUSER and PGPASSWORD (the admin login of the throwaway server) are not set")
    from psycopg.conninfo import make_conninfo
    return make_conninfo(url, user=user, password=secret)


@pytest.fixture
def db(monkeypatch, tmp_path):
    import psycopg
    url = database_url()
    admin = admin_url(url)

    def clear():
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute("DELETE FROM app.review_decision")
            conn.execute(f"DELETE FROM ops.{NAME}")
    clear()
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    monkeypatch.setenv(pg.URL_ENV, url)
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    try:
        yield admin
    finally:
        clear()


def decide(admin, scorer, created_at, decision="same_player"):
    import psycopg
    with psycopg.connect(admin, autocommit=True) as conn:
        return str(conn.execute(
            "INSERT INTO app.review_decision (review_table, row_key, row_created_at, decision, decided_by) "
            "VALUES (%s, %s::jsonb, %s, %s, %s) RETURNING decision_id",
            (NAME, json.dumps({"scorer_id": scorer}), created_at.to_pydatetime(), decision, DECIDER)).fetchone()[0])


def withdraw(admin, decision_id):
    import psycopg
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute("UPDATE app.review_decision SET withdrawn = true WHERE decision_id = %s::uuid", (decision_id,))


def planner(seen=None, hold=None):
    """Stamps every open row that has a live decision, as the real planners do.
    `seen` collects the decisions as read; `hold` is called once the rows and
    the decisions are read and the transaction is still open."""
    def plan(rows, live, stored_tables, now):
        report = ra.blank_report()
        if seen is not None:
            seen.append(live)
        stamped = []
        for row, d, _again in ra._pairs(NAME, KEY, rows, live, report):
            if d is not None:
                stamped.append(ra._stamp(row, d["decision"], now))
                report["applied"] += 1
        if hold is not None:
            hold()
        return etl.Applied([], ra._stamps(stamped, NAME), report)
    return plan


def run(plan=None, now=T2):
    return etl.apply_review(NAME, plan or planner(), {}, now=now)


def by_scorer():
    return stored(NAME).set_index("scorer_id")


def test_a_decided_row_is_stamped_once_and_never_applied_twice(db):
    etl.file_queue(NAME, fantrax("s1", "s2"), KEY, now=T1)
    decide(db, "s1", T1)
    assert run().report["applied"] == 1
    got = by_scorer()
    assert (got.at["s1", "resolved_at"], got.at["s1", "resolution"]) == (T2, "applied:same_player")
    assert got["resolved_at"].isna().tolist() == [False, True]
    assert run().report["applied"] == 0
    assert by_scorer().at["s1", "resolved_at"] == T2


def test_the_decision_columns_come_back_typed(db):
    etl.file_queue(NAME, fantrax("s1"), KEY, now=T1)
    decision_id = decide(db, "s1", T1, "not_sure")
    seen = []
    run(planner(seen))
    live = seen[0]
    row = live.iloc[0]
    assert (row["decision_id"], row["review_table"], row["decision"]) == (decision_id, NAME, "not_sure")
    assert json.loads(row["row_key"]) == {"scorer_id": "s1"}
    assert row["row_created_at"] == T1 and not bool(row["withdrawn"])
    assert by_scorer().at["s1", "resolution"] == "applied:not_sure"


def test_a_withdrawal_before_the_run_is_not_applied(db):
    etl.file_queue(NAME, fantrax("s1"), KEY, now=T1)
    withdraw(db, decide(db, "s1", T1))
    assert run().report["applied"] == 0
    assert by_scorer()["resolved_at"].isna().all()


def test_a_withdrawal_between_the_read_and_the_stamp_is_refused(db):
    import psycopg
    etl.file_queue(NAME, fantrax("s1"), KEY, now=T1)
    decision_id = decide(db, "s1", T1)
    read_done, go = threading.Event(), threading.Event()
    outcome = {}

    def hold():
        read_done.set()
        assert go.wait(30), "the withdrawal was never seen to wait"

    def apply():
        try:
            outcome["applied"] = run(planner(hold=hold)).report["applied"]
        except BaseException as exc:
            outcome["apply_error"] = exc
            read_done.set()

    def withdrawing():
        try:
            withdraw(db, decision_id)
            outcome["withdrew"] = True
        except psycopg.errors.RaiseException as exc:
            outcome["refused"] = exc

    applier = threading.Thread(target=apply)
    applier.start()
    assert read_done.wait(30), "the apply never reached its read"
    assert "apply_error" not in outcome, outcome.get("apply_error")
    withdrawer = threading.Thread(target=withdrawing)
    withdrawer.start()
    deadline = time.monotonic() + 15
    waiting = False
    with psycopg.connect(db, autocommit=True) as watch:
        while time.monotonic() < deadline and not waiting:
            waiting = watch.execute(
                "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock' "
                "AND query LIKE 'UPDATE app.review_decision%'").fetchone()[0] > 0
            time.sleep(0.1)
    go.set()
    applier.join(30)
    withdrawer.join(30)
    assert waiting, "the withdrawal did not wait on the locked review row"
    assert outcome.get("applied") == 1 and "withdrew" not in outcome and "refused" in outcome
    assert by_scorer().at["s1", "resolution"] == "applied:same_player"
    with psycopg.connect(db, autocommit=True) as conn:
        assert conn.execute("SELECT withdrawn FROM app.review_decision").fetchall() == [(False,)]


def test_a_decision_made_before_the_guess_changed_is_never_applied(db):
    etl.file_queue(NAME, fantrax("s1"), KEY, now=T1)
    decide(db, "s1", T1)
    assert etl.file_queue(NAME, fantrax("s1", gsis="00-0000001"), KEY, now=T2)["changed"] == 1
    made = run(now=T3)
    assert (made.report["applied"], made.report["closed"]) == (0, 1)
    got = stored(NAME)
    assert got["resolution"].iloc[0] == "guess_changed" and pd.isna(got["resolution"].iloc[1])
    assert got["resolved_at"].isna().tolist() == [False, True]


FOOTBALL = ["dim_nfl_players", "dim_dynasty_metric", "dim_position", "dim_school", "dim_rookie_prospect",
            "dim_player_alias", "dim_fantrax_crosswalk", "dim_dynasty_crosswalk", "fact_dynasty_ranking_metrics",
            etl.GSIS_LINK_TABLE]
OPS = ["review_fuzzy_matches", "review_dynasty_crosswalk", "dim_fantrax_crosswalk_override"]


@pytest.fixture
def world(db):
    """The football tables a real planner reads or writes and the queues it works
    on, emptied before and after, so each case seeds what it needs."""
    import psycopg
    url = database_url()

    def clear():
        empty_published(url, FOOTBALL)
        with psycopg.connect(db, autocommit=True) as conn:
            for name in OPS:
                conn.execute(f"DELETE FROM ops.{name}")
    clear()
    try:
        yield db
    finally:
        clear()


def decide_row(admin, table, key, created_at, decision, gsis=None):
    import psycopg
    with psycopg.connect(admin, autocommit=True) as conn:
        return str(conn.execute(
            "INSERT INTO app.review_decision (review_table, row_key, row_created_at, decision, chosen_gsis_id, "
            "decided_by) VALUES (%s, %s::jsonb, %s, %s, %s, %s) RETURNING decision_id",
            (table, json.dumps(key), created_at.to_pydatetime(), decision, gsis, DECIDER)).fetchone()[0])


def seed_players():
    seed("dim_nfl_players", [{"gsis_id": g, "display_name": f"Made Up {g}", "position": "WR", "status": "ACT",
                              "entry_year": 2020, "last_season": 2026} for g in ("G1", "G2", "G3")])


def the_row(table):
    return stored(table).iloc[0]


class TestTheRealPlannersOnPostgres:
    def test_fantrax_same_player_is_recorded_as_an_override_and_the_row_stamped(self, world):
        seed_players()
        seed("dim_fantrax_crosswalk", [{"scorer_id": "s1aaa", "gsis_id": None, "match_score": 0},
                                       {"scorer_id": "s2bbb", "gsis_id": None, "match_score": 0},
                                       {"scorer_id": "s3ccc", "gsis_id": "G2", "match_score": 100}])
        etl.file_queue(ra.FANTRAX, fantrax_row("s1aaa", "G1"), ra.FANTRAX_KEY, now=T1)
        decision_id = decide_row(world, ra.FANTRAX, {"scorer_id": "s1aaa"}, T1, "same_player")
        report = ra.apply_fantrax(now=T2, out=lambda line: None)
        assert (report["applied"], report["refused"]) == (1, [])
        over = etl.read_table("dim_fantrax_crosswalk_override").iloc[0]
        assert (over.scorer_id, over.gsis_id, over.origin, over.note) == (
            "s1aaa", "G1", "apply_script", f"review decision {decision_id}")
        assert over.recorded_at == T2
        row = the_row(ra.FANTRAX)
        assert (row.resolved_at, row.resolution) == (T2, "applied:same_player")
        again = ra.apply_fantrax(now=T3, out=lambda line: None)
        assert (again["applied"], again["again"], again["refused"]) == (0, 0, [])
        assert the_row(ra.FANTRAX).resolved_at == T2 and len(etl.read_table("dim_fantrax_crosswalk_override")) == 1

    def test_fuzzy_new_player_adds_a_prospect_and_an_alias_and_stamps_the_row(self, world):
        seed("dim_rookie_prospect", [
            {"player_key": "pk1", "player_name": "Made Upp", "player_name_clean": "made upp", "position_raw": "WR",
             "fantasy_relevant": True, "school_raw": "Made Up U", "draft_year": 2027, "source": "seed",
             "added_date": "2026-12-01"},
            {"player_key": "pk2", "player_name": "Other One", "player_name_clean": "other one",
             "position_raw": "WR", "fantasy_relevant": True, "school_raw": "Made Up U", "draft_year": 2027,
             "source": "seed", "added_date": "2026-12-01"}])
        seed("dim_position", [{"position_raw": "WR", "position_detail": "Wide Receiver", "position_group": "WR",
                               "position_sort_order": 3, "side_of_ball": "Offense", "side_of_ball_sort_order": 1,
                               "fantasy_relevant": True}])
        seed("dim_school", [{"school_raw": "Made Up U", "school_canonical": "Made Up University",
                             "school_abbr": "MUU", "conference": "Test"}])
        etl.file_queue(ra.FUZZY, fuzzy_row("A One"), ra.FUZZY_KEY, now=T1)
        decide_row(world, ra.FUZZY, {"new_name": "A One", "source": "src1"}, T1, "new_player")
        report = ra.apply_fuzzy(now=T2, out=lambda line: None)
        assert (report["applied"], report["refused"]) == (1, [])
        prospects = etl.read_table("dim_rookie_prospect")
        added = prospects[~prospects["player_key"].isin(["pk1", "pk2"])].iloc[0]
        assert len(prospects) == 3
        assert (added.player_name, added.position_group, added.school_canonical) == ("A One", "WR", "Made Up University")
        alias = etl.read_table("dim_player_alias").iloc[0]
        assert (alias.name_clean, alias.position_raw, alias.player_key, alias.decision) == (
            "a one", "WR", added.player_key, "new")
        row = the_row(ra.FUZZY)
        assert (row.resolved_at, row.resolution) == (T2, "applied:new_player")
        kept = (prospects, etl.read_table("dim_player_alias"))
        again = ra.apply_fuzzy(now=T3, out=lambda line: None)
        assert (again["applied"], again["again"], again["refused"]) == (0, 0, [])
        for was, now in zip(kept, (etl.read_table("dim_rookie_prospect"), etl.read_table("dim_player_alias"))):
            pd.testing.assert_frame_equal(was, now)

    def seed_dynasty(self):
        seed_players()
        seed("dim_dynasty_metric", [{"metric_key": k, "metric_label": k, "metric_group": "rank", "metric_order": i,
                                     "value_type": "rank", "direction": "lower", "source_name": "DS"}
                                    for i, k in enumerate(("ds_overall_rank", "ds_positional_rank"))])
        seed("dim_dynasty_crosswalk", [
            dict(dyn("DS|aaa").iloc[0]),
            dict(dyn("DS|bbb").iloc[0]),
            dict(dyn("DS|ccc", gsis="G2", method="exact", score=100).iloc[0]),
            dict(dyn("KTC|ccc", gsis="G3", method="exact", score=100, source="KTC").iloc[0])])
        seed("fact_dynasty_ranking_metrics", [
            rank_row("DS", "aaa", NEW_SNAP, key="ds_overall_rank", num=11.0),
            rank_row("DS", "aaa", NEW_SNAP, key="ds_positional_rank", num=5.0),
            rank_row("DS", "aaa", NEW_SNAP - pd.Timedelta(days=7), num=14.0),
            rank_row("DS", "bbb", NEW_SNAP, num=21.0),
            rank_row("DS", "ccc", NEW_SNAP, gsis="G2", num=31.0)])
        etl.file_queue(ra.DYNASTY, dyn("DS|aaa"), ra.DYNASTY_KEY, now=T1)

    def test_dynasty_another_candidate_is_kept_on_the_crosswalk_row_and_sets_the_loaded_ranking_rows(self, world):
        self.seed_dynasty()
        decide_row(world, ra.DYNASTY, {"source_uid": "DS|aaa"}, T1, "another_candidate", gsis="G1")
        crosswalk_before, ranking_before = etl.read_table("dim_dynasty_crosswalk"), ranking()
        report = ra.apply_dynasty(now=T2, out=lambda line: None)
        assert (report["applied"], report["ranked"], report["refused"]) == (1, 2, [])
        row = etl.read_table("dim_dynasty_crosswalk").set_index("source_uid").loc["DS|aaa"]
        assert (row.gsis_id, row.match_method, row.match_score) == ("G1", "manual", 100)
        assert len(etl.read_table("dim_dynasty_crosswalk")) == len(crosswalk_before)
        assert changed_rows(ranking_before, ranking()) == sorted([
            rank_key("DS", "aaa", NEW_SNAP), rank_key("DS", "aaa", NEW_SNAP, key="ds_positional_rank")])
        got = the_row(ra.DYNASTY)
        assert (got.resolved_at, got.resolution) == (T2, "applied:another_candidate")
        kept = (ranking(), etl.read_table("dim_dynasty_crosswalk"), stored(ra.DYNASTY))
        again = ra.apply_dynasty(now=T3, out=lambda line: None)
        assert (again["applied"], again["again"], again["ranked"]) == (0, 0, 0)
        for was, now in zip(kept, (ranking(), etl.read_table("dim_dynasty_crosswalk"), stored(ra.DYNASTY))):
            pd.testing.assert_frame_equal(was, now)

    def test_a_dynasty_transaction_that_fails_changes_neither_the_crosswalk_nor_the_ranking_rows(self, world):
        self.seed_dynasty()
        decide_row(world, ra.DYNASTY, {"source_uid": "DS|aaa"}, T1, "another_candidate", gsis="G1")

        def failing(rows, live, stored_tables, now):
            made = ra.plan_dynasty(rows, live, stored_tables, now)
            assert made.report["applied"] == 1 and made.report["ranked"] == 2
            bad = pd.DataFrame([rank_row("DS", "aaa", NEW_SNAP, key="no_such_metric")])
            return etl.Applied([*made.writes, (etl._table_entry(ra.RANKINGS), bad, "upsert", None)],
                               made.stamps, made.report)

        before = (etl.read_table("dim_dynasty_crosswalk"), ranking(), stored(ra.DYNASTY))
        with pytest.raises(etl.StorageError):
            etl.apply_review(ra.DYNASTY, failing, ra.DYNASTY_READS, now=T2)
        for was, now in zip(before, (etl.read_table("dim_dynasty_crosswalk"), ranking(), stored(ra.DYNASTY))):
            pd.testing.assert_frame_equal(was, now)
        assert pd.isna(the_row(ra.DYNASTY)["resolved_at"])
        report = ra.apply_dynasty(now=T3, out=lambda line: None)
        assert (report["applied"], report["ranked"]) == (1, 2)


class TestARefusedDecisionLeavesItsReasonOnPostgres:
    """#1106: the mark `refused:<decision_id>:<code>` is written by the apply step's one transaction, as an
    upsert of the open row, kept by the next filing, and cleared when its decision is withdrawn."""

    def seed_fantrax(self):
        seed_players()
        seed("dim_fantrax_crosswalk", [{"scorer_id": "s1aaa", "gsis_id": None, "match_score": 0},
                                       {"scorer_id": "s3ccc", "gsis_id": "G2", "match_score": 100}])
        etl.file_queue(ra.FANTRAX, fantrax_row("s1aaa", "G1"), ra.FANTRAX_KEY, now=T1)

    def test_a_fantrax_refusal_is_marked_kept_by_the_next_filing_and_cleared_by_a_withdrawal(self, world):
        self.seed_fantrax()
        decision_id = decide_row(world, ra.FANTRAX, {"scorer_id": "s1aaa"}, T1, "another_candidate", gsis="G9")
        report = ra.apply_fantrax(now=T2, out=lambda line: None)
        reason = "the gsis_id is not in dim_nfl_players and is not new"
        assert (report["applied"], report["refused"]) == (0, [reason])
        mark = f"refused:{decision_id}:{ra.REFUSAL_CODES[reason]}"
        row = the_row(ra.FANTRAX)
        assert pd.isna(row.resolved_at) and row.resolution == mark
        assert etl.open_queue_rows(ra.FANTRAX) == 1
        filed = etl.file_queue(ra.FANTRAX, fantrax_row("s1aaa", "G1", 95), ra.FANTRAX_KEY, now=T3)
        assert (filed["repeated"], filed["changed"]) == (1, 0)
        assert the_row(ra.FANTRAX).resolution == mark
        again = ra.apply_fantrax(now=T3, out=lambda line: None)
        assert again["refused"] == [reason] and the_row(ra.FANTRAX).resolution == mark
        withdraw(world, decision_id)
        ra.apply_fantrax(now=T3, out=lambda line: None)
        row = the_row(ra.FANTRAX)
        assert pd.isna(row.resolved_at) and pd.isna(row.resolution)

    def test_a_fuzzy_refusal_is_marked(self, world):
        seed("dim_rookie_prospect", [
            {"player_key": "pk1", "player_name": "Made Upp", "player_name_clean": "made upp", "position_raw": "WR",
             "fantasy_relevant": True, "school_raw": "Made Up U", "draft_year": 2027, "source": "seed",
             "added_date": "2026-12-01"}])
        etl.file_queue(ra.FUZZY, fuzzy_row("A One"), ra.FUZZY_KEY, now=T1)
        decision_id = decide_row(world, ra.FUZZY, {"new_name": "A One", "source": "src1"}, T1,
                                 "another_candidate", gsis="G9")
        report = ra.apply_fuzzy(now=T2, out=lambda line: None)
        assert report["refused"] == [ra.REASON_NO_KEY]
        row = the_row(ra.FUZZY)
        assert pd.isna(row.resolved_at) and row.resolution == f"refused:{decision_id}:{ra.REFUSAL_CODES[ra.REASON_NO_KEY]}"

    def test_a_dynasty_refusal_is_marked(self, world):
        TestTheRealPlannersOnPostgres.seed_dynasty(self)
        decision_id = decide_row(world, ra.DYNASTY, {"source_uid": "DS|aaa"}, T1, "same_player")
        report = ra.apply_dynasty(now=T2, out=lambda line: None)
        assert report["refused"] == [ra.REASON_NO_GUESS]
        row = the_row(ra.DYNASTY)
        assert pd.isna(row.resolved_at)
        assert row.resolution == f"refused:{decision_id}:{ra.REFUSAL_CODES[ra.REASON_NO_GUESS]}"
