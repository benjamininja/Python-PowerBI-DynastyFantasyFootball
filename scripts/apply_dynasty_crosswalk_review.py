"""Apply the dynasty-crosswalk decisions the review queue page wrote (#789).

    apply_dynasty_crosswalk_review.py

The daily run's 04h_apply_review step, before 04h and 04x rebuild the crosswalk.
It reads the live decisions on the open rows of `ops.review_dynasty_crosswalk`
from `app.review_decision` and keeps each one on the player's own row of
`dim_dynasty_crosswalk` (`match_method` `manual`, or `new`), which the rebuild
reads first (`etl.stored_manual_overrides`). It also sets the empty `gsis_id` on
that player's loaded rows of `fact_dynasty_ranking_metrics`, in the source's
newest snapshot, in the same transaction as the crosswalk row. It stamps each
row it applied. A
decision the checks refuse leaves its row open. Nothing signs in and no file is
read. Without a database (`ETL_STORAGE` is not postgres) it says so and applies
nothing.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_review_apply as ra  # noqa: E402


def main() -> int:
    return ra.main(ra.apply_dynasty)


if __name__ == "__main__":
    sys.exit(main())
