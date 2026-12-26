"""#789: the daily run's three review apply steps and how the notice keeps their counts."""
import subprocess
import sys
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
    OUT = ("[review-apply] review_fantrax_crosswalk: applied 1, refused 1 (reasons in the step's log), "
           "not sure 0, decision on a closed row 0\n"
           "[review-apply]   refused abcde: gsis_id 00-1 is already claimed by scorer_id fghij in dim_fantrax_crosswalk\n"
           "other chatter\n"
           "[shadow] a shadow count\n")

    def test_a_count_line_is_kept_and_a_refusal_line_naming_a_row_is_not(self):
        assert rp.shadow_lines(self.OUT) == [
            "[review-apply] review_fantrax_crosswalk: applied 1, refused 1 (reasons in the step's log), "
            "not sure 0, decision on a closed row 0",
            "[shadow] a shadow count"]

    def test_the_lines_the_apply_prints_are_the_ones_kept(self):
        lines = ra.report_lines("review_fuzzy_matches",
                                {"applied": 2, "refused": [("A One|src", "no player_key to link to")],
                                 "not_sure": 1, "closed": 3})
        assert rp.shadow_lines("\n".join(lines)) == [lines[0]]


@pytest.mark.parametrize("script", ["apply_fuzzy_review.py", "apply_fantrax_crosswalk_review.py",
                                    "apply_dynasty_crosswalk_review.py"])
def test_a_step_without_a_database_applies_nothing_and_passes(script, monkeypatch):
    monkeypatch.delenv("ETL_STORAGE", raising=False)
    result = subprocess.run([sys.executable, str(REPO / "scripts" / script)], capture_output=True, text=True)
    assert result.returncode == 0 and "nothing applied" in result.stdout
