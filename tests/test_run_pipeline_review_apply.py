"""#789: the daily run's three review apply steps and how the notice keeps their counts."""
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
sys.path.insert(0, str(REPO / "scripts"))

import pytest

import etl_review_apply as ra
import run_pipeline as rp

STEPS = {s["name"]: s for s in rp.build_steps(None)}
ORDER = [s["name"] for s in rp.build_steps(None)]


class TestTheSteps:
    def test_the_fuzzy_apply_runs_first_in_the_rookie_chain(self):
        step = STEPS["03z_apply_fuzzy_review"]
        assert (step["chain"], step["group"], step["needs"], step["cadence"]) == ("rookie", "rookie", [], "daily")
        assert Path(step["cmd"][1]).name == "apply_fuzzy_review.py"
        assert ORDER.index("03z_apply_fuzzy_review") < ORDER.index("03b_walterfootball") \
            < ORDER.index("03d_draftsharks_rookie")

    def test_the_fantrax_apply_needs_no_sign_in_and_is_not_retired(self):
        step = STEPS["04z_apply_review"]
        assert (step["chain"], step["needs"], step["cadence"]) == ("fantrax_core", [], "daily")
        assert Path(step["cmd"][1]).name == "apply_fantrax_crosswalk_review.py"
        assert not step["retired"] and not rp.signs_in(step)
        assert ORDER.index("04z_apply_review") < ORDER.index("04z_crosswalk")

    def test_the_dynasty_apply_runs_daily_before_the_pull_that_rebuilds_the_crosswalk(self):
        step = STEPS["04h_apply_review"]
        assert (step["chain"], step["needs"], step["cadence"]) == ("dynasty_profile", [], "daily")
        assert Path(step["cmd"][1]).name == "apply_dynasty_crosswalk_review.py"
        assert not step["retired"] and not rp.signs_in(step)
        assert ORDER.index("04h_apply_review") < ORDER.index("04c_dim_dynasty_metric") \
            < ORDER.index("04h_draftsharks_boards")

    def test_every_queue_is_applied_by_a_step_it_names(self):
        for queue, step in (("review_fuzzy_matches", "03z"), ("review_fantrax_crosswalk", "04z_apply_review"),
                            ("review_dynasty_crosswalk", "04h_apply_review")):
            assert step in rp.REVIEW_QUEUES[queue]

    def test_the_queues_name_the_page_as_the_way_to_decide(self):
        assert all("review page" in action for action in rp.REVIEW_QUEUES.values())


class TestTheNoticeKeepsTheCounts:
    OUT = ("[review-apply] review_fantrax_crosswalk: applied 1, refused 1 (reasons in the run log), "
           "not sure 0, decision on a closed row 0, applied again 1\n"
           "[review-apply] review_fantrax_crosswalk: 1 refused: the gsis_id is already claimed by another "
           "scorer_id in dim_fantrax_crosswalk\n"
           "other chatter\n"
           "[shadow] a shadow count\n")

    def test_the_count_line_and_each_reason_line_are_kept_and_other_output_is_not(self):
        assert rp.shadow_lines(self.OUT) == [
            "[review-apply] review_fantrax_crosswalk: applied 1, refused 1 (reasons in the run log), "
            "not sure 0, decision on a closed row 0, applied again 1",
            "[review-apply] review_fantrax_crosswalk: 1 refused: the gsis_id is already claimed by another "
            "scorer_id in dim_fantrax_crosswalk",
            "[shadow] a shadow count"]

    def test_the_lines_the_apply_prints_are_all_kept_and_hold_no_value_of_a_row(self):
        lines = ra.report_lines("review_fuzzy_matches",
                                {"applied": 2, "refused": [ra.REASON_NO_KEY, ra.REASON_NO_KEY, ra.REASON_CONFLICT],
                                 "not_sure": 1, "closed": 3})
        assert rp.shadow_lines("\n".join(lines)) == lines and len(lines) == 3
        assert lines[1].endswith(f"2 refused: {ra.REASON_NO_KEY}")


class TestTheDigestCountsTheRefusedDecisions:
    COUNT = ("[review-apply] {q}: applied 1, refused {n} (reasons in the run log), "
             "not sure 0, decision on a closed row 0, applied again 1")

    @staticmethod
    def result(name, status, detail):
        return {"name": name, "status": status, "detail": detail}

    def test_the_count_is_read_from_each_apply_steps_count_line(self):
        results = [self.result("03z_apply_fuzzy_review", "ok", self.COUNT.format(q="review_fuzzy_matches", n=2)),
                   self.result("04h_apply_review", "ok", self.COUNT.format(q="review_dynasty_crosswalk", n=0)
                               + "\n[review-apply] review_dynasty_crosswalk: 3 refused: a reason")]
        assert rp.refused_counts(results) == {"review_fuzzy_matches": 2, "review_fantrax_crosswalk": None,
                                              "review_dynasty_crosswalk": 0}

    def test_a_step_that_failed_or_had_no_database_reads_as_none_never_as_zero(self):
        results = [self.result("03z_apply_fuzzy_review", "failed", ""),
                   self.result("04z_apply_review", "ok",
                               "[review-apply] review_fantrax_crosswalk: ETL_STORAGE is not postgres; the "
                               "decisions are in the database only, nothing applied"),
                   self.result("04h_apply_review", "skipped", "")]
        assert set(rp.refused_counts(results).values()) == {None}

    def test_the_digest_shows_the_number_at_this_run_and_where_the_reasons_are(self):
        text = rp.digest_text(date(2026, 12, 29), None, None, {
            "review_fuzzy_matches": {"rows": 9, "action": "x", "refused": 2},
            "review_fantrax_crosswalk": {"rows": 1, "action": "x", "refused": None},
            "review_dynasty_crosswalk": {"rows": -1, "action": "x", "refused": 4}})
        assert ("📥 Review queues: review_fuzzy_matches 9 open (2 refused) · "
                "review_fantrax_crosswalk 1 open (refused: not read) · review_dynasty_crosswalk not available") in text
        assert "not summed; the reasons are in the run log of each apply step" in text
        assert "refused 0" not in text and "(0 refused)" not in text

    def test_review_counts_start_with_the_refused_count_unread(self, monkeypatch):
        monkeypatch.setattr(rp.etl_helpers, "open_queue_rows", lambda name: 1)
        assert {v["refused"] for v in rp.review_counts().values()} == {None}


class TestNothingUndoesAStampAtTheEndOfARun:
    def test_the_run_keeps_no_record_of_reloads_and_opens_no_row_after_the_publish(self):
        for gone in ("RELOADED", "reopen_lost_decisions", "_reopen_after_publish", "_reload"):
            assert not hasattr(rp, gone)
        assert not hasattr(rp.etl_helpers, "reopen_applied")


@pytest.mark.parametrize("script", ["apply_fuzzy_review.py", "apply_fantrax_crosswalk_review.py",
                                    "apply_dynasty_crosswalk_review.py"])
def test_a_step_without_a_database_applies_nothing_and_passes(script, monkeypatch):
    monkeypatch.delenv("ETL_STORAGE", raising=False)
    result = subprocess.run([sys.executable, str(REPO / "scripts" / script)], capture_output=True, text=True)
    assert result.returncode == 0 and "nothing applied" in result.stdout
