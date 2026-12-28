"""#784 on the throwaway Postgres: a finding and a queue row opened, seen
again and cleared across three runs, through the seam. Made-up rows only.
Skips without TEST_DATABASE_URL (REQUIRE_TEST_DATABASE=1 makes that a failure).
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import pytest

import etl_checks as ec
import etl_helpers as etl
import etl_storage_pg as pg
import run_pipeline as rp
from test_etl_storage import database_url
from test_review_tables import QUEUES, T1, T2, T3, fantrax, finding, stored

pytestmark = pytest.mark.pg


@pytest.fixture
def db(monkeypatch, tmp_path):
    import psycopg
    url = database_url()

    def clear():
        with psycopg.connect(url) as conn:
            for name in ("review_check", *QUEUES):
                conn.execute(f"DELETE FROM ops.{name}")
    clear()
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    monkeypatch.setenv(pg.URL_ENV, url)
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    try:
        yield tmp_path
    finally:
        clear()


def test_a_finding_across_three_runs(db):
    csv = db / "review_check.csv"
    assert ec.file_review(finding(), "r1", path=csv, now=T1)["opened"] == 1
    assert ec.file_review(finding(), "r2", path=csv, now=T2)["repeated"] == 1
    assert ec.file_review(finding(ok=True), "r3", path=csv, now=T3)["cleared"] == 1
    row = stored().iloc[0]
    assert (len(stored()), row.created_at, row.last_seen_at, row.resolved_at) == (1, T1, T2, T3)
    assert row.row_key == '"*"'


def test_a_queue_across_three_runs(db):
    name, key = "review_fantrax_crosswalk", ["scorer_id"]
    etl.file_queue(name, fantrax("s1", "s2"), key, now=T1)
    etl.file_queue(name, fantrax("s1"), key, now=T2)
    etl.file_queue(name, fantrax(), key, now=T3)
    got = stored(name).set_index("scorer_id")
    assert (got.at["s1", "created_at"], got.at["s1", "resolved_at"]) == (T1, T3)
    assert got.at["s2", "resolved_at"] == T2
    assert rp.review_counts()[name]["rows"] == 0
