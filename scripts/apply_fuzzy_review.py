"""Apply the fuzzy-match decisions the review queue page wrote (#789).

    apply_fuzzy_review.py

The daily run's 03z step. It does what the notebook `03z_apply_fuzzy_review`
does, through `etl_review_apply.apply_fuzzy`; the run starts this script because a
notebook's printed counts stay in the notebook and the run's notice keeps the
counts a step prints. It reads the live decisions on the open rows of
`ops.review_fuzzy_matches` from `app.review_decision`, writes `dim_rookie_prospect`
and `dim_player_alias`, and stamps each row it applied. A decision the checks
refuse leaves its row open. Nothing signs in and no file is read. Without a
database (`ETL_STORAGE` is not postgres) it says so and applies nothing.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_review_apply as ra  # noqa: E402


def main() -> int:
    return ra.main(ra.apply_fuzzy)


if __name__ == "__main__":
    sys.exit(main())
