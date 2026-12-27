"""Apply the Fantrax crosswalk decisions the review queue page wrote (#789).

    apply_fantrax_crosswalk_review.py

A step of the daily run. It reads the live decisions on the open rows of
`ops.review_fantrax_crosswalk` from `app.review_decision`, checks each one with
the Record a crosswalk override workflow's check (`etl.crosswalk_override_problems`),
writes one row of `ops.dim_fantrax_crosswalk_override` for each that passes, which
04z reads first, and stamps the review row. A decision the check refuses leaves its
row open; the run log holds each kind of reason with its count and no scorer_id or
other value of a row. A decision stamped applied whose override row is no longer in
the table is applied again at the start of the step. Nothing signs in and no file
is read. Without a database (`ETL_STORAGE` is not postgres) it says so and
applies nothing. The Record a crosswalk override workflow stays for a scorer_id that
is not in the queue.

Before #789 this script was a retired stub (#431).
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_review_apply as ra  # noqa: E402


def main() -> int:
    return ra.main(ra.apply_fantrax)


if __name__ == "__main__":
    sys.exit(main())
