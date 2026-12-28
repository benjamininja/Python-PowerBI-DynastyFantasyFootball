"""#93 brief 6 on the throwaway Postgres: the loader writes the three private
tables through the seam, and 02d and 04z read back what the parquet route reads.
Synthetic payloads only. Skips without TEST_DATABASE_URL (REQUIRE_TEST_DATABASE=1
makes that a failure).
"""
import importlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import pandas as pd
import pytest

import etl_helpers as etl
import etl_storage_pg as pg
from test_etl_storage import database_url
from test_supply_private_tables import NOTE, crosswalk, grid, payload, scorer

loader = importlib.import_module("load_draft_and_overrides")
rt = importlib.import_module("02d_fact_roster_transactions")

pytestmark = pytest.mark.pg
NOW = pd.Timestamp("2026-11-07 12:00:00.123456", tz="UTC")


def empty_private(url):
    import psycopg
    with psycopg.connect(url) as conn:
        for name in loader.TABLES:
            conn.execute(f"DELETE FROM ops.{name}")


@pytest.fixture
def db(monkeypatch, tmp_path):
    url = database_url()
    empty_private(url)
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    monkeypatch.setenv(pg.URL_ENV, url)
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    try:
        yield url
    finally:
        empty_private(url)


@pytest.fixture
def raw(tmp_path, monkeypatch):
    folder = tmp_path / "raw"
    folder.mkdir()
    (folder / "fantrax_draftresults_2026.json").write_text(
        json.dumps(payload(grid(), [scorer(f"s{i:03d}") for i in range(2, 13)])), encoding="utf-8")
    pd.DataFrame({"scorer_id": ["a", "n"], "gsis_id": ["G1", "new"], "note": [NOTE, None]}
                 ).to_csv(folder / loader.OVERRIDES_FILE, index=False)
    for name, value in (("SLOTS", 12), ("MADE", 11), ("UNMADE", 1), ("MANUAL", 1), ("NEW", 1)):
        monkeypatch.setattr(loader, name, value)
    return folder


def run_loader(raw):
    lines = []
    code = loader.load(raw, decisions={}, crosswalk=crosswalk([("a", "G1")], ["n"]),
                       now=NOW, out=lines.append)
    return code, lines


class TestLoaderThroughTheSeam:
    def test_the_three_tables_read_back_as_written(self, db, raw):
        code, lines = run_loader(raw)
        assert code == 0, lines
        want = loader.slots_from_payloads([json.loads(
            (raw / "fantrax_draftresults_2026.json").read_text(encoding="utf-8"))])
        got = etl.read_table("fact_startup_draft_slot")
        entry = etl._table_entry("fact_startup_draft_slot")
        assert pg.differences(got, want, entry) == []
        assert got["picked_at"].isna().sum() == 1 and got["scorer_id"].isna().sum() == 1
        over = etl.read_table("dim_fantrax_crosswalk_override").set_index("scorer_id")
        assert over.loc["a", "note"] == NOTE and pd.isna(over.loc["n", "note"])
        assert (over["recorded_at"] == NOW).all() and over["origin"].eq("csv").all()
        assert len(etl.read_table("dim_startup_draft_scorer")) == 11

    def test_a_second_run_is_refused_and_changes_nothing(self, db, raw):
        assert run_loader(raw)[0] == 0
        code, lines = run_loader(raw)
        assert code == 1 and "already holds rows" in "\n".join(lines)
        assert len(etl.read_table("fact_startup_draft_slot")) == 12

    def test_the_origin_check_refuses_another_origin(self, db):
        bad = pd.DataFrame({"scorer_id": ["a"], "gsis_id": ["G1"], "note": [None],
                            "recorded_at": [NOW], "origin": ["elsewhere"]})
        with pytest.raises(etl.StorageError):
            etl.write_table("dim_fantrax_crosswalk_override", bad)


def counts(url):
    import psycopg
    with psycopg.connect(url) as conn:
        return {t: conn.execute(f"SELECT count(*) FROM ops.{t}").fetchone()[0]
                for t in (*loader.TABLES, "etl_run_log", "review_check")}


class TestAllOrNothing:
    def frames(self):
        from test_supply_private_tables import TestTheLoaderWritesAllOrNothing
        return TestTheLoaderWritesAllOrNothing().frames()

    def test_a_refusal_on_the_last_table_leaves_every_target_empty(self, db):
        frames = self.frames()
        frames[loader.OVERRIDE_TABLE] = frames[loader.OVERRIDE_TABLE].assign(origin="elsewhere")
        with pytest.raises(etl.StorageError):
            etl.write_tables_once(frames)             # the CHECK on origin refuses the last insert
        assert [counts(db)[t] for t in loader.TABLES] == [0, 0, 0]

    def test_the_already_holds_rows_check_runs_inside_the_transaction(self, db):
        frames = self.frames()
        etl.write_table(loader.SLOT_TABLE, frames[loader.SLOT_TABLE])
        with pytest.raises(etl.StorageError, match="already hold rows"):
            etl.write_tables_once(frames)
        got = counts(db)
        assert got[loader.SCORER_TABLE] == 0 and got[loader.OVERRIDE_TABLE] == 0

    def test_a_clean_write_fills_all_three(self, db):
        done = etl.write_tables_once(self.frames())
        assert done == {t: counts(db)[t] for t in done} and all(done.values())


class TestTheComparisonWritesNothing:
    def test_a_read_only_session_refuses_a_write_and_a_capture_changes_no_count(self, db, tmp_path):
        frames = TestAllOrNothing().frames()
        etl.write_tables_once(frames)
        before = counts(db)
        extra = frames[loader.OVERRIDE_TABLE].assign(scorer_id="zz")
        with pg.session_read_only():
            with pytest.raises(etl.StorageError):
                etl.write_table(loader.OVERRIDE_TABLE, extra, mode="upsert")
            folder = tmp_path / "cap"
            folder.mkdir()
            with etl.capturing(folder):
                etl.write_table(loader.OVERRIDE_TABLE, extra, mode="upsert")
                assert len(etl.read_table(loader.OVERRIDE_TABLE)) == 2
            assert len(etl.read_stored(loader.OVERRIDE_TABLE)) == 1
        assert counts(db) == before                  # every private table, the run log and the review queue


class TestTheReadersSeeTheSameInput:
    def test_02d_gets_the_slots_the_parquet_route_gets(self, db, raw, tmp_path, monkeypatch):
        assert run_loader(raw)[0] == 0
        from_pg = rt.parse_draft_results(rt.load_draft())
        monkeypatch.delenv("ETL_STORAGE")
        folder = tmp_path / "parquet"
        folder.mkdir()
        monkeypatch.setattr(etl.CFG, "data_dir", str(folder))
        expected = loader.slots_from_payloads([json.loads(
            (raw / "fantrax_draftresults_2026.json").read_text(encoding="utf-8"))])
        etl.write_table("fact_startup_draft_slot", expected)
        from_parquet = rt.parse_draft_results(rt.load_draft())
        key = ["divisionId", "round", "pickNumber"]
        pd.testing.assert_frame_equal(from_pg.sort_values(key).reset_index(drop=True),
                                      from_parquet.sort_values(key).reset_index(drop=True),
                                      check_dtype=False)

    def test_04z_gets_the_overrides_and_draft_scorers(self, db, raw):
        assert run_loader(raw)[0] == 0
        over = etl.read_table("dim_fantrax_crosswalk_override")
        assert dict(zip(over["scorer_id"], over["gsis_id"])) == {"a": "G1", "n": "new"}
        scorers = etl.read_table("dim_startup_draft_scorer").set_index("scorer_id")
        assert scorers.loc["s002", "position_raw"] == "WR,DB" and bool(scorers.loc["s002", "is_rookie"])


class TestTheTeamNameCrosswalk:
    """#770: the private team-name crosswalk through the seam. Made-up names."""

    @pytest.fixture
    def alias_db(self, db):
        import psycopg

        def clear():
            with psycopg.connect(db) as conn:
                conn.execute(f"DELETE FROM ops.{etl.TEAM_ALIAS_TABLE}")
        clear()
        try:
            yield db
        finally:
            clear()

    def rows(self, *rows):
        return pd.DataFrame([(n, t, d, s, "test", NOW) for n, t, d, s in rows],
                            columns=["name_clean", "fantrax_team_id", "decision", "score", "source",
                                     "recorded_at"]).astype({"score": "Int64"})

    def pairs(self):
        got = etl.read_table(etl.TEAM_ALIAS_TABLE)
        return sorted(zip(got["name_clean"], got["fantrax_team_id"], got["decision"]))

    def test_one_name_written_for_two_teams_reads_back_as_two_rows(self, alias_db):
        etl.write_table(etl.TEAM_ALIAS_TABLE, self.rows(("old alpha", "f1", "seed", None),
                                                        ("alpha two", "f1", "guess", 95)), mode="upsert")
        etl.write_table(etl.TEAM_ALIAS_TABLE, self.rows(("old alpha", "f2", "seed", None)), mode="upsert")
        assert self.pairs() == [("alpha two", "f1", "guess"), ("old alpha", "f1", "seed"),
                                ("old alpha", "f2", "seed")]
        got = etl.read_table(etl.TEAM_ALIAS_TABLE).set_index("name_clean")
        assert got.loc["alpha two", "score"] == 95 and (got["recorded_at"] == NOW).all()

    def test_a_name_written_whole_replaces_its_rows(self, alias_db):
        etl.write_table(etl.TEAM_ALIAS_TABLE, self.rows(("old alpha", "f1", "owner", None),
                                                        ("alpha two", "f1", "seed", None)), mode="upsert")
        etl.write_table(etl.TEAM_ALIAS_TABLE, self.rows(("old alpha", "f2", "owner", None)),
                        mode="replace_partition", keys=["name_clean"])
        assert self.pairs() == [("alpha two", "f1", "seed"), ("old alpha", "f2", "owner")]

    def test_the_decision_check_refuses_another_word(self, alias_db):
        with pytest.raises(etl.StorageError):
            etl.write_table(etl.TEAM_ALIAS_TABLE, self.rows(("old alpha", "f1", "fuzzy", None)))


REVIEW = ("review_fantrax_crosswalk", "review_dynasty_crosswalk", "review_fuzzy_matches", "review_check")
LATER = NOW + pd.Timedelta(days=1)
ROW_KEYS = ['{"team_key": "T01"}', '{"week": "05", "scorer_id": "s1"}']
DETAILS = ['"3 rows with a null key"', '{"count": 2, "columns": ["a", "b"]}']


def review_frame(name):
    """Two made-up sightings per table, one settled and one open, cast to the
    registry dtypes. The jsonb values are written in the text form jsonb gives
    back, so both stores read back the same strings."""
    sighting = {"created_at": [NOW, LATER], "resolved_at": [LATER, pd.NaT],
                "resolution": ["cleared", None]}
    match = {"gsis_id": ["G1", None], "player_key": [None, "pk1"], "match_method": ["fuzzy", "none"],
             "match_score": [88, None], "resolved_date": ["2026-11-08", None], "action": ["add", None]}
    frames = {
        "review_fantrax_crosswalk": {"scorer_id": ["s1", "s1"], "player_name": ["Made Up", "Made Up"],
                                     "position_raw": ["WR", "WR,DB"], "nfl_team": ["AAA", None],
                                     "is_rookie": [True, False], **match},
        "review_dynasty_crosswalk": {"source": ["src", "src"], "source_player_id": ["p1", "p1"],
                                     "source_player_name": ["Made Up", "Made Up"],
                                     "source_position": ["RB", None], "source_team": ["AAA", None],
                                     "source_uid": ["src:p1", "src:p1"], **match},
        "review_fuzzy_matches": {"new_name": ["Made Up", "Made Up"], "new_name_clean": ["made up", "made up"],
                                 "new_position": ["LB", None], "new_school": ["Nowhere", None],
                                 "best_match_name": ["Made Upp", None], "best_match_key": ["pk1", None],
                                 "fuzzy_score": [81, None], "action": [None, "new"], "source": ["src", "src"]},
        "review_check": {"check_name": ["grain_null_key", "grain_null_key"], "table_name": ["fact_a", "fact_a"],
                         "row_key": ROW_KEYS, "detail": DETAILS, "run_id": ["r1", "r2"],
                         "last_seen_at": [NOW, LATER], "pending": [False, True]},
    }
    entry = etl._table_entry(name)
    df = pd.DataFrame({**frames[name], **sighting})
    df = df[[c["name"] for c in entry["columns"] if c["name"] in df.columns]]
    return df.astype({c["name"]: c["dtype"] for c in entry["columns"]
                      if c["name"] in df.columns and c["dtype"] not in ("str", "object")})


@pytest.fixture
def review_db(db):
    import psycopg

    def clear():
        with psycopg.connect(db) as conn:
            for name in REVIEW:
                conn.execute(f"DELETE FROM ops.{name}")
    clear()
    try:
        yield db
    finally:
        clear()


class TestTheReviewTables:
    """#793: the four review tables through the seam by name, in both stores.
    Made-up rows; row_key and detail are jsonb, written and read as JSON text."""

    @pytest.mark.parametrize("name", REVIEW)
    def test_parquet_reads_back_what_it_wrote(self, name, tmp_path, monkeypatch):
        monkeypatch.delenv("ETL_STORAGE", raising=False)
        monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
        want = review_frame(name)
        assert etl.write_table(name, want) == 2
        assert pg.differences(etl.read_table(name), want, etl._table_entry(name)) == []

    @pytest.mark.parametrize("name", REVIEW)
    def test_postgres_reads_back_what_it_wrote(self, name, review_db):
        want = review_frame(name)
        assert etl.write_table(name, want) == 2
        assert pg.differences(etl.read_table(name), want, etl._table_entry(name)) == []

    def test_a_jsonb_value_reads_back_as_its_json_text(self, review_db):
        etl.write_table("review_check", review_frame("review_check"))
        got = etl.read_table("review_check").sort_values("created_at")
        assert list(got["row_key"]) == ROW_KEYS and list(got["detail"]) == DETAILS
        assert [json.loads(v) for v in got["detail"]] == ["3 rows with a null key", {"count": 2, "columns": ["a", "b"]}]

    def test_the_open_finding_index_compares_the_key_as_json(self, review_db):
        etl.write_table("review_check", review_frame("review_check"))
        again = review_frame("review_check").iloc[[1]].assign(
            row_key='{"scorer_id":"s1","week":"05"}', created_at=LATER + pd.Timedelta(days=1))
        with pytest.raises(etl.StorageError):
            etl.write_table("review_check", again, mode="upsert")
