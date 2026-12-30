"""#784: the run files its Review findings and its queue rows into the four
ops.review_* tables through the seam, and the summary's counts come from them.
The CSV files are still written. Made-up rows only. The parquet store here;
the same lifecycle on Postgres is in test_review_tables_pg.py.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import pandas as pd
import pytest

import etl_checks as ec
import etl_helpers as etl
import run_pipeline as rp

T1, T2, T3 = (pd.Timestamp(f"2026-11-{d} 11:17:00", tz="UTC") for d in (10, 11, 12))
QUEUES = ("review_fantrax_crosswalk", "review_dynasty_crosswalk", "review_fuzzy_matches")


@pytest.fixture
def store(tmp_path, monkeypatch):
    """The parquet store in a temp folder; returns the CSV folder."""
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    review = tmp_path / "review"
    review.mkdir()
    return review


def finding(row_key="*", detail="2 of 9 rows have a null grain column", ok=False):
    return [ec.Result("grain_null_key", "fact_a", "rookie", "review", ok,
                      findings=[] if ok else [(row_key, detail)])]


def stored(name="review_check"):
    return etl.read_table(name).sort_values("created_at").reset_index(drop=True)


def fantrax(*scorers, action="", gsis=None):
    return pd.DataFrame([{"scorer_id": s, "player_name": f"Made Up {s}", "position_raw": "WR",
                          "nfl_team": "AAA", "is_rookie": False, "gsis_id": gsis, "player_key": None,
                          "match_method": "review", "match_score": 80, "resolved_date": "2026-11-10",
                          "action": action} for s in scorers])


def dynasty(player, gsis=None):
    return pd.DataFrame([{"source": "src", "source_player_id": player, "source_player_name": f"Made Up {player}",
                          "source_position": "RB", "source_team": "FA", "gsis_id": gsis,
                          "player_key": None, "match_method": "review", "match_score": 79,
                          "resolved_date": "2026-11-10", "source_uid": f"src|{player}", "action": ""}])


def fuzzy(name, source, score=80):
    return pd.DataFrame([{"new_name": name, "new_name_clean": name.lower(), "new_position": "WR",
                          "new_school": "", "best_match_name": "made upp", "best_match_key": "pk1",
                          "fuzzy_score": score, "action": "", "source": source}])


class TestAFindingAcrossThreeRuns:
    def test_opened_seen_again_and_cleared(self, store):
        csv = store / "review_check.csv"
        assert ec.file_review(finding(), "r1", path=csv, now=T1) == {
            "opened": 1, "repeated": 0, "cleared": 0, "open": 1}
        assert ec.file_review(finding(detail="3 of 9 rows have a null grain column"), "r2",
                              path=csv, now=T2) == {"opened": 0, "repeated": 1, "cleared": 0, "open": 1}
        row = stored().iloc[0]
        assert (row.created_at, row.last_seen_at, row.run_id) == (T1, T2, "r2")
        assert json.loads(row.detail) == "3 of 9 rows have a null grain column"
        assert pd.isna(row.resolved_at)

        assert ec.file_review(finding(ok=True), "r3", path=csv, now=T3) == {
            "opened": 0, "repeated": 0, "cleared": 1, "open": 0}
        row = stored().iloc[0]
        assert (len(stored()), row.created_at, row.resolved_at, row.resolution) == (1, T1, T3, "cleared")

    def test_the_row_key_is_json_text_never_a_json_null(self, store):
        ec.file_review(finding(), "r1", path=store / "review_check.csv", now=T1)
        assert list(stored()["row_key"]) == ['"*"']

    def test_a_recurrence_opens_a_new_row(self, store):
        csv = store / "review_check.csv"
        ec.file_review(finding(), "r1", path=csv, now=T1)
        ec.file_review(finding(ok=True), "r2", path=csv, now=T2)
        assert ec.file_review(finding(), "r3", path=csv, now=T3)["opened"] == 1
        got = stored()
        assert list(got["created_at"]) == [T1, T3] and list(got["resolution"].isna()) == [False, True]

    def test_a_check_that_did_not_run_clears_nothing(self, store):
        csv = store / "review_check.csv"
        ec.file_review(finding(), "r1", path=csv, now=T1)
        assert ec.file_review([], "r2", path=csv, now=T2) == {
            "opened": 0, "repeated": 0, "cleared": 0, "open": 1}
        assert stored()["resolved_at"].isna().all()

    def test_the_csv_is_still_written_with_the_whole_filing(self, store):
        csv = store / "review_check.csv"
        ec.file_review(finding(), "r1", path=csv, now=T1)
        ec.file_review(finding(ok=True), "r2", path=csv, now=T2)
        back = pd.read_csv(csv, dtype=str, keep_default_na=False)
        assert list(back.columns) == ec.FILING_COLUMNS
        assert (len(back), back.at[0, "row_key"], back.at[0, "resolution"]) == (1, "*", "cleared")

    def test_without_the_store_the_csv_alone_is_the_filing(self, store):
        csv = store / "review_check.csv"
        ec.file_review(finding(), "r1", path=csv, now=T1, store=False)
        assert ec.file_review(finding(), "r2", path=csv, now=T2, store=False)["repeated"] == 1
        assert not etl.table_exists("review_check")

    def test_check_only_on_postgres_leaves_the_table_alone(self, monkeypatch):
        seen = {}
        monkeypatch.setenv("ETL_STORAGE", "postgres")
        monkeypatch.setattr(rp.etl_checks, "run_suite", lambda **k: [])
        monkeypatch.setattr(rp.etl_checks, "file_review", lambda results, run_id, store: seen.update(
            store=store) or {"open": 0, "opened": 0, "repeated": 0, "cleared": 0})
        assert rp.check_only([]) == 0 and seen == {"store": False}

    def test_a_null_detail_stays_null(self):
        row = ec.filing_as_rows(pd.DataFrame([dict.fromkeys(ec.FILING_COLUMNS, "") | {
            "row_key": "*", "created_at": "2026-11-10T11:17:00+00:00"}]))
        assert pd.isna(row.at[0, "detail"]) and row.at[0, "row_key"] == '"*"'

    def test_an_empty_table_starts_from_the_pc_csv(self, store):
        csv = store / "review_check.csv"
        pd.DataFrame([{"check_name": "grain_null_key", "table_name": "fact_a", "row_key": "*",
                       "detail": "2 rows", "run_id": "r0", "created_at": "2026-10-03T21:40:19+00:00",
                       "last_seen_at": "2026-10-03T21:40:19+00:00", "pending": "False",
                       "resolved_at": "", "resolution": ""}]).to_csv(csv, index=False)
        assert ec.file_review(finding(), "r1", path=csv, now=T1)["repeated"] == 1
        row = stored().iloc[0]
        assert (row.created_at, row.last_seen_at) == (pd.Timestamp("2026-10-03 21:40:19", tz="UTC"), T1)


class TestAQueueAcrossThreeRuns:
    def test_opened_seen_again_and_cleared(self, store):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        assert etl.file_queue(name, fantrax("s1", "s2"), key, now=T1) == {
            "opened": 2, "repeated": 0, "cleared": 0, "changed": 0, "open": 2}
        again = fantrax("s1").assign(match_score=85)
        assert etl.file_queue(name, again, key, now=T2) == {
            "opened": 0, "repeated": 1, "cleared": 1, "changed": 0, "open": 1}
        got = stored(name).set_index("scorer_id")
        assert (got.at["s1", "created_at"], got.at["s1", "match_score"]) == (T1, 85)
        assert pd.isna(got.at["s1", "resolved_at"]) and pd.isna(got.at["s1", "action"])
        assert (got.at["s2", "resolved_at"], got.at["s2", "resolution"]) == (T2, "cleared")
        assert etl.file_queue(name, fantrax(), key, now=T3)["cleared"] == 1
        assert stored(name)["resolved_at"].notna().all()

    def test_a_filled_action_is_never_wiped_by_an_empty_one(self, store):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        etl.file_queue(name, fantrax("s1", action="G1"), key, now=T1)
        etl.file_queue(name, fantrax("s1"), key, now=T2)
        assert list(stored(name)["action"]) == ["G1"]

    @pytest.mark.parametrize("name, key, first, moved", [
        ("review_fantrax_crosswalk", ["scorer_id"], lambda: fantrax("s1", gsis="G1"),
         lambda: fantrax("s1", gsis="G2")),
        ("review_dynasty_crosswalk", ["source_uid"], lambda: dynasty("p1", gsis="G1"),
         lambda: dynasty("p1", gsis="G2")),
        ("review_fuzzy_matches", ["new_name", "source"], lambda: fuzzy("A One", "src1"),
         lambda: fuzzy("A One", "src1").assign(best_match_key="pk2"))])
    def test_a_changed_guess_closes_the_row_and_opens_a_new_one(self, store, name, key, first, moved):
        etl.file_queue(name, first(), key, now=T1)
        assert etl.file_queue(name, moved(), key, now=T2) == {
            "opened": 1, "repeated": 0, "cleared": 0, "changed": 1, "open": 1}
        got = stored(name)
        assert list(got["created_at"]) == [T1, T2]
        assert list(got["resolved_at"].isna()) == [False, True]
        assert (got.at[0, "resolved_at"], got.at[0, "resolution"]) == (T2, etl.GUESS_CHANGED)
        assert pd.isna(got.at[1, "resolution"])

    @pytest.mark.parametrize("name, key, first, again", [
        ("review_fantrax_crosswalk", ["scorer_id"], lambda: fantrax("s1", gsis="G1"),
         lambda: fantrax("s1", gsis="G1").assign(match_score=95, match_method="fuzzy")),
        ("review_dynasty_crosswalk", ["source_uid"], lambda: dynasty("p1", gsis="G1"),
         lambda: dynasty("p1", gsis="G1").assign(match_score=95, match_method="fuzzy")),
        ("review_fuzzy_matches", ["new_name", "source"], lambda: fuzzy("A One", "src1"),
         lambda: fuzzy("A One", "src1", score=95))])
    def test_the_same_ids_with_a_new_score_keep_the_row(self, store, name, key, first, again):
        etl.file_queue(name, first(), key, now=T1)
        assert etl.file_queue(name, again(), key, now=T2) == {
            "opened": 0, "repeated": 1, "cleared": 0, "changed": 0, "open": 1}
        got = stored(name)
        assert list(got["created_at"]) == [T1] and pd.isna(got.at[0, "resolved_at"])

    def test_a_player_key_change_alone_is_a_changed_guess(self, store):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        etl.file_queue(name, fantrax("s1", gsis="G1"), key, now=T1)
        filed = etl.file_queue(name, fantrax("s1", gsis="G1").assign(player_key="pk9"), key, now=T2)
        assert filed["changed"] == 1

    def test_a_guess_that_goes_from_none_to_none_is_not_a_change(self, store):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        etl.file_queue(name, fantrax("s1"), key, now=T1)
        assert etl.file_queue(name, fantrax("s1"), key, now=T2)["changed"] == 0

    def test_a_new_row_is_never_filed_at_or_before_the_old_ones_second(self, store):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        etl.file_queue(name, fantrax("s1", gsis="G1"), key, now=T1)
        etl.file_queue(name, fantrax("s1", gsis="G2"), key, now=T1)
        got = stored(name)
        assert list(got["created_at"]) == [T1, T1 + pd.Timedelta(seconds=1)]
        assert list(got["resolved_at"].isna()) == [False, True]

    def test_only_the_sources_that_ran_clear(self, store):
        name, key = "review_fuzzy_matches", ["new_name", "source"]
        etl.file_queue(name, pd.concat([fuzzy("A One", "src1"), fuzzy("B Two", "src2")]), key, now=T1)
        filed = etl.file_queue(name, fuzzy("C Three", "src1"), key, within={"source": {"src1"}}, now=T2)
        assert (filed["cleared"], filed["open"]) == (1, 2)
        got = stored(name).set_index("new_name")
        assert got.at["A One", "resolution"] == "cleared" and pd.isna(got.at["B Two", "resolved_at"])


MARK = "refused:d1:no_key"


def test_the_mark_the_apply_step_writes_is_the_one_the_database_read_looks_for():
    import etl_review_apply as ra
    import generate_migrations as gm
    assert etl.REFUSED_MARK == ra.REFUSED == gm.REFUSED_MARK == "refused:"


FILED = [
    ("review_fantrax_crosswalk", ["scorer_id"], lambda g, score=80: fantrax("s1", gsis=g).assign(match_score=score)),
    ("review_dynasty_crosswalk", ["source_uid"], lambda g, score=80: dynasty("p1", gsis=g).assign(match_score=score)),
    ("review_fuzzy_matches", ["new_name", "source"],
     lambda g, score=80: fuzzy("A One", "src1", score).assign(best_match_key=g))]


def mark_the_open_row(name):
    """What an apply step leaves on an open row whose decision it refused (#1106)."""
    etl.write_table(name, stored(name).assign(resolution=MARK), mode="upsert")


@pytest.mark.parametrize("name, key, frame", FILED)
class TestAFilingKeepsTheReasonOfARefusedDecision:
    def test_a_row_raised_again_with_the_same_guess_keeps_its_mark(self, store, name, key, frame):
        etl.file_queue(name, frame("G1"), key, now=T1)
        mark_the_open_row(name)
        filed = etl.file_queue(name, frame("G1", 95), key, now=T2)
        assert filed == {"opened": 0, "repeated": 1, "cleared": 0, "changed": 0, "open": 1}
        row = stored(name).iloc[0]
        assert (row.created_at, row.resolution) == (T1, MARK) and pd.isna(row.resolved_at)

    def test_the_mark_is_kept_through_every_later_filing_of_the_same_guess(self, store, name, key, frame):
        etl.file_queue(name, frame("G1"), key, now=T1)
        mark_the_open_row(name)
        for now in (T2, T3):
            etl.file_queue(name, frame("G1"), key, now=now)
        assert list(stored(name)["resolution"]) == [MARK]

    def test_a_row_raised_again_with_another_guess_is_closed_and_the_new_row_has_no_mark(self, store, name, key, frame):
        etl.file_queue(name, frame("G1"), key, now=T1)
        mark_the_open_row(name)
        filed = etl.file_queue(name, frame("G2"), key, now=T2)
        assert (filed["opened"], filed["changed"]) == (1, 1)
        got = stored(name)
        assert list(got["resolution"].fillna("")) == [etl.GUESS_CHANGED, ""]
        assert list(got["resolved_at"].isna()) == [False, True]

    def test_a_row_not_raised_again_is_cleared_over_its_mark(self, store, name, key, frame):
        etl.file_queue(name, frame("G1"), key, now=T1)
        mark_the_open_row(name)
        filed = etl.file_queue(name, frame("G1").iloc[0:0], key, now=T2)
        assert filed["cleared"] == 1
        row = stored(name).iloc[0]
        assert (row.resolved_at, row.resolution) == (T2, "cleared")

    def test_a_row_first_raised_has_no_mark_and_a_marked_row_is_open_for_every_reader(self, store, name, key, frame):
        etl.file_queue(name, frame("G1"), key, now=T1)
        assert pd.isna(stored(name).iloc[0].resolution)
        mark_the_open_row(name)
        assert etl.open_queue_rows(name) == 1
        assert len(etl.open_review_rows(etl.read_table(name), key)) == 1
        assert etl.file_queue(name, frame("G1"), key, now=T2)["open"] == 1

    def test_a_filled_action_and_a_mark_are_both_kept(self, store, name, key, frame):
        first = frame("G1").assign(action="G7")
        etl.file_queue(name, first, key, now=T1)
        mark_the_open_row(name)
        etl.file_queue(name, frame("G1").assign(action=""), key, now=T2)
        row = stored(name).iloc[0]
        assert (row.action, row.resolution) == ("G7", MARK)


def stale_first_read(monkeypatch):
    """The next whole-table read sees an empty table, as a filing that read
    just before another one landed would."""
    real, first = etl.read_table, [True]

    def read(name, columns=None):
        if first[0] and columns is None:
            first[0] = False
            return etl.empty_frame(etl._table_entry(name))
        return real(name, columns)
    monkeypatch.setattr(etl, "read_table", read)


class TestOverlappingFilings:
    def test_the_write_is_refused_when_the_open_rows_moved(self, store):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        etl.file_queue(name, fantrax("s1"), key, now=T1)
        batch = stored(name).assign(scorer_id="s2", created_at=T2)
        assert not etl.upsert_if_open_unchanged(name, batch, key, set())
        assert list(stored(name)["scorer_id"]) == ["s1"]

    def test_a_queue_filing_that_read_too_early_reads_again(self, store, monkeypatch):
        name, key = "review_fantrax_crosswalk", ["scorer_id"]
        etl.file_queue(name, fantrax("s1"), key, now=T1)
        stale_first_read(monkeypatch)
        assert etl.file_queue(name, fantrax("s1"), key, now=T2)["repeated"] == 1
        assert list(stored(name)["created_at"]) == [T1]

    def test_a_finding_filing_that_read_too_early_reads_again(self, store, monkeypatch):
        csv = store / "review_check.csv"
        ec.file_review(finding(), "r1", path=csv, now=T1)
        stale_first_read(monkeypatch)
        assert ec.file_review(finding(), "r2", path=csv, now=T2)["repeated"] == 1
        assert len(stored()) == 1

    def test_open_rows_that_keep_moving_file_nothing(self, store, monkeypatch):
        monkeypatch.setattr(etl, "upsert_if_open_unchanged", lambda *a: False)
        with pytest.raises(etl.StorageError):
            etl.file_queue("review_fantrax_crosswalk", fantrax("s1"), ["scorer_id"], now=T1)
        assert not etl.table_exists("review_fantrax_crosswalk")


class TestAFailedFilingNeverHoldsThePublish:
    def test_the_run_reports_the_kind_and_goes_on(self, monkeypatch):
        def boom(*a, **k):
            raise etl.LockWaitTimeout("review_check: waited")
        monkeypatch.setattr(rp.etl_checks, "file_review", boom)
        filed = rp.file_findings_guarded([])
        assert filed == {"error": "LockWaitTimeout"}
        text = rp.summarize("INSEASON", "12", [], {}, "no data changes", filed=filed)
        assert "Review findings not filed (LockWaitTimeout); the publish went ahead" in text


class TestTheWritersFileOnlyIntoTheTables:
    def test_append_review_files_the_table_and_writes_no_csv(self, store):
        etl.append_review([fuzzy("A One", "src1")])
        assert etl.open_queue_rows("review_fuzzy_matches") == 1
        assert not list(store.rglob("*.csv"))

    def test_a_matched_source_with_nothing_flagged_clears_its_rows(self, store):
        etl.append_review([fuzzy("A One", "src1")])
        etl.append_review([], sources=["src1"])
        assert etl.open_queue_rows("review_fuzzy_matches") == 0

    def test_write_dynasty_review_files_the_table_and_writes_no_csv(self, store):
        xwalk = pd.DataFrame([{"source": "src", "source_player_id": p, "source_player_name": f"Made Up {p}",
                               "source_position": "RB", "source_team": "FA", "gsis_id": None,
                               "player_key": None, "match_method": m, "match_score": 79,
                               "resolved_date": "2026-11-10", "source_uid": f"src|{p}"}
                              for p, m in (("p1", "review"), ("p2", "exact"))])
        assert etl.write_dynasty_review(xwalk) == 1
        assert list(stored("review_dynasty_crosswalk")["source_uid"]) == ["src|p1"]
        etl.write_dynasty_review(xwalk.assign(match_method="exact"))
        assert etl.open_queue_rows("review_dynasty_crosswalk") == 0
        assert not list(store.rglob("*.csv"))


class TestTheRunCountsComeFromTheTables:
    def test_review_counts_are_the_open_rows(self, store):
        etl.file_queue("review_fantrax_crosswalk", fantrax("s1", "s2"), ["scorer_id"], now=T1)
        etl.file_queue("review_fantrax_crosswalk", fantrax("s1"), ["scorer_id"], now=T2)
        counts = rp.review_counts()
        assert set(counts) == set(QUEUES)
        assert counts["review_fantrax_crosswalk"]["rows"] == 1
        assert counts["review_fuzzy_matches"]["rows"] == 0

    def test_a_table_that_cannot_be_read_counts_minus_one(self, store, monkeypatch):
        def boom(name):
            raise etl.StorageError("unreadable")
        monkeypatch.setattr(etl, "open_queue_rows", boom)
        assert {v["rows"] for v in rp.review_counts().values()} == {-1}

    def test_the_summary_lists_the_queues_by_table(self):
        reviews = {"review_fuzzy_matches": {"rows": 2, "action": "run 03z_apply_fuzzy_review"}}
        text = rp.summarize("INSEASON", "12", [], reviews, "no data changes",
                            filed={"open": 1, "opened": 0, "cleared": 1})
        assert "review_fuzzy_matches: 2 rows" in text
        assert "Review findings: 1 open (0 new, 1 cleared)" in text

