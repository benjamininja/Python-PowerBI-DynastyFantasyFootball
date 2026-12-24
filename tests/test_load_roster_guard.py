"""The hand load's check of the roster, inside the load's own transaction (#879, F12).

`load_published(..., built_roster_at=...)` locks `fact_fantasy_teams`, reads the
newest roster read time it holds, and refuses before the first delete when that
is later than the roster the frames were built from. Runs on TEST_DATABASE_URL
only (the storage-pg job); the module carries the pg marker.
"""
import sys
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

pytestmark = pytest.mark.pg

OLD = pd.Timestamp("2026-12-01 12:00", tz="UTC")
NEW = pd.Timestamp("2026-12-10 12:00", tz="UTC")


@pytest.fixture
def db(monkeypatch):
    url = database_url()
    empty_published(url, TABLES)
    monkeypatch.setenv(pg.URL_ENV, url)
    try:
        yield url
    finally:
        empty_published(url, TABLES)


def roster(frame, at):
    out = frame.copy()
    out["roster_captured_at"] = pd.Series(at, index=out.index, dtype="datetime64[us, UTC]")
    return out


def stored_read_time(url):
    import psycopg
    with psycopg.connect(url) as conn:
        return pd.Timestamp(conn.execute(
            f"SELECT max(roster_captured_at) FROM {pg.SCHEMA}.fact_fantasy_teams").fetchone()[0])


@pytest.fixture
def loaded(db):
    frames = backfill.published_frames()
    assert len(frames["fact_fantasy_teams"])
    frames["fact_fantasy_teams"] = roster(frames["fact_fantasy_teams"], NEW)
    assert pg.load_published(db, frames, replace=True).problems == []
    return db, frames


def test_a_unit_built_from_an_older_roster_is_refused_and_the_store_is_as_it_was(loaded):
    db, frames = loaded
    unit = {"fact_fantasy_teams": roster(frames["fact_fantasy_teams"], OLD),
            "fact_dead_money": frames["fact_dead_money"].iloc[0:0]}
    report = pg.load_published(db, unit, replace=True, built_roster_at=OLD)
    assert len(report.problems) == 1 and "newer than the one this load was built from" in report.problems[0]
    assert stored_read_time(db) == NEW
    import psycopg
    with psycopg.connect(db) as conn:
        held = conn.execute(f"SELECT count(*) FROM {pg.SCHEMA}.fact_dead_money").fetchone()[0]
    assert held == len(frames["fact_dead_money"])


def test_a_unit_built_from_the_stored_roster_is_written(loaded):
    db, frames = loaded
    unit = {"fact_fantasy_teams": roster(frames["fact_fantasy_teams"], NEW)}
    assert pg.load_published(db, unit, replace=True, built_roster_at=NEW).problems == []
    assert stored_read_time(db) == NEW


def test_a_unit_built_from_a_newer_roster_is_written(loaded):
    db, frames = loaded
    newer = NEW + pd.Timedelta(days=1)
    unit = {"fact_fantasy_teams": roster(frames["fact_fantasy_teams"], newer)}
    assert pg.load_published(db, unit, replace=True, built_roster_at=newer).problems == []
    assert stored_read_time(db) == newer


def test_with_no_roster_time_given_the_load_checks_nothing(loaded):
    db, frames = loaded
    unit = {"fact_fantasy_teams": roster(frames["fact_fantasy_teams"], OLD)}
    assert pg.load_published(db, unit, replace=True).problems == []
    assert stored_read_time(db) == OLD
