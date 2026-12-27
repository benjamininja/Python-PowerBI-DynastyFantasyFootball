"""#879, N1 on the throwaway Postgres: a checked write that replaces the whole
table, and 02e's use of it when the stored ledger date moves under its build.
Skips without TEST_DATABASE_URL (REQUIRE_TEST_DATABASE=1 makes that a failure);
the storage-pg job is its first run. Synthetic changes to the published
snapshot's rows only, in a throwaway database.
"""
import importlib
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import pandas as pd
import pytest

import backfill_postgres as backfill
import etl_helpers as etl
import etl_storage_pg as pg
from test_etl_storage import TABLES, database_url, empty_published

fe = importlib.import_module("02e_fact_fantasy_teams_derive")

pytestmark = pytest.mark.pg

TABLE = fe.TABLE
OLD = pd.Timestamp("2026-12-01 12:00", tz="UTC")
NEW = pd.Timestamp("2026-12-10 12:00", tz="UTC")
READS = {TABLE: ["ledger_captured_at"]}
WAIT_S = 1.5
JOIN_S = 30


@pytest.fixture
def db(monkeypatch):
    url = database_url()
    empty_published(url, TABLES)
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    monkeypatch.setenv(pg.URL_ENV, url)
    try:
        yield url
    finally:
        empty_published(url, TABLES)


def roster(frame, at, method):
    out = frame.copy()
    out["ledger_captured_at"] = pd.Series(at, index=out.index, dtype="datetime64[us, UTC]")
    out["acquired_method"] = method
    return out


@pytest.fixture
def loaded(db):
    frames = backfill.published_frames()
    assert len(frames[TABLE]) > 3
    frames[TABLE] = roster(frames[TABLE], OLD, "claim")
    assert pg.load_published(db, frames, replace=True).problems == []
    return db, frames[TABLE]


def stored(url):
    import psycopg
    with psycopg.connect(url) as conn:
        return conn.execute(
            f"SELECT count(*), min(ledger_captured_at), max(ledger_captured_at), "
            f"min(acquired_method), max(acquired_method) FROM {pg.SCHEMA}.{TABLE}").fetchone()


def in_thread(call, box):
    def target():
        try:
            box["got"] = call()
        except BaseException as exc:
            box["error"] = exc

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    return thread


class TestAReplaceThatTheCheckRefuses:
    def test_leaves_the_table_as_it_was(self, loaded):
        db, frame = loaded
        before = etl.read_table(TABLE)
        got = etl.write_table_checked(TABLE, roster(frame.iloc[:2], NEW, "trade"), reads=READS,
                                      check=lambda held: ["stop"], mode="replace")
        assert got == etl.Checked(["stop"], None)
        pd.testing.assert_frame_equal(etl.read_table(TABLE), before)

    def test_a_clean_one_makes_the_table_the_batch_whole(self, loaded):
        db, frame = loaded
        got = etl.write_table_checked(TABLE, roster(frame.iloc[:2], NEW, "trade"), reads=READS,
                                      check=lambda held: [], mode="replace")
        assert got == etl.Checked([], 2)
        assert stored(db) == (2, NEW, NEW, "trade", "trade")

    def test_sees_the_committed_rows_inside_its_transaction(self, loaded):
        db, frame = loaded
        seen = []
        etl.write_table_checked(TABLE, roster(frame.iloc[:2], NEW, "trade"), reads=READS, mode="replace",
                                check=lambda held: seen.append(held[TABLE]["ledger_captured_at"].max()) or [])
        assert seen == [OLD]

    def test_an_unknown_mode_is_refused(self, loaded):
        db, frame = loaded
        with pytest.raises(etl.StorageError, match="upsert or replace"):
            etl.write_table_checked(TABLE, frame, reads=READS, check=lambda held: [], mode="merge")


class TestTheLoadIsOpenWhen02eReachesItsWrite:
    """The load holds the table's lock; 02e's write waits; the load commits a later
    ledger date and its ledger; 02e is refused, builds once more and writes."""

    def hold_like_the_load(self, url):
        import psycopg
        holder = psycopg.connect(url)
        holder.execute(f"LOCK TABLE {pg.SCHEMA}.{TABLE} IN SHARE ROW EXCLUSIVE MODE")
        return holder

    def commit_the_load(self, holder, at, method):
        holder.execute(f"UPDATE {pg.SCHEMA}.{TABLE} SET ledger_captured_at = %s, acquired_method = %s",
                       (at.to_pydatetime(), method))
        holder.commit()
        holder.close()

    def test_02e_builds_once_more_and_the_new_date_and_ledger_stand(self, loaded):
        db, frame = loaded
        state = {"at": OLD, "method": "claim", "built": 0}

        def build_roster():
            state["built"] += 1
            return roster(frame, state["at"], state["method"]), state["at"], None

        holder = self.hold_like_the_load(db)
        box = {}
        thread = in_thread(lambda: fe.build_and_write(build_roster), box)
        time.sleep(WAIT_S)
        assert thread.is_alive() and state["built"] == 1, "02e wrote while the load held the table"
        state.update(at=NEW, method="trade")
        self.commit_the_load(holder, NEW, "trade")
        thread.join(JOIN_S)
        assert "error" not in box, box
        assert state["built"] == 2
        assert box["got"][3] == len(frame)
        assert stored(db) == (len(frame), NEW, NEW, "trade", "trade")

    def test_a_second_refusal_in_a_row_stops_the_step_and_the_load_stands(self, loaded):
        db, frame = loaded
        state = {"built": 0}

        def build_roster():
            state["built"] += 1
            return roster(frame, OLD, "claim"), OLD, None

        holder = self.hold_like_the_load(db)
        box = {}
        thread = in_thread(lambda: fe.build_and_write(build_roster), box)
        time.sleep(WAIT_S)
        assert thread.is_alive()
        self.commit_the_load(holder, NEW, "trade")
        thread.join(JOIN_S)
        assert isinstance(box.get("error"), fe.LedgerMoved), box
        assert state["built"] == 2
        assert stored(db) == (len(frame), NEW, NEW, "trade", "trade")
