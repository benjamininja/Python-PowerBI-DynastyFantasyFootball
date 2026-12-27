"""#789 on the throwaway Postgres: the apply step's one transaction, through the
seam. The open rows are locked FOR UPDATE before the decisions are read, so a
decision withdrawn before the lock is not applied and one withdrawn after it is
refused by the guard. The decisions are written by the admin login of the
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
from test_etl_storage import database_url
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
