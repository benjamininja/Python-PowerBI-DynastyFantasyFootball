# %% [markdown]
# # 02l_contract_choices  (the owners' choices and their deadlines -> the snapshot)
#
# **Purpose:** an owner's contract choice locks at its deadline and is public
# from then on (ADR-0025 decision 3). In the database it sits in
# `app.contract_choices`, which no page, report or rollover step can read. This
# step publishes it, once its deadline has passed, as `fact_contract_choices`,
# and publishes `ops.choice_deadline` as `dim_choice_window` (#962).
#
# **What it reads:** both source tables through `etl.read_source`, as the
# `etl_writer` role. That role's policy shows a choice only once its deadline has
# passed, so the step copies every row it sees and has no filter of its own. It
# asks for the columns the published tables hold and no others: never
# `changed_by` or `locked_value` (ADR-0026 decision 9), and nothing of a
# commissioner's action but the `origin` value.
#
# **What it writes:**
# - `fact_contract_choices`, only the rows that are new or differ from the
#   published ones, so a run with nothing changed writes nothing, and a
#   commissioner's correction is carried by the next run.
# - `dim_choice_window`, the whole table, only when it differs from the source.
#
# **A published choice is never unpublished.** If a choice it published is no
# longer in the source, or a published deadline that had passed is gone or
# changed (the database freezes a passed deadline), the step fails before it
# writes anything, to either table. A deadline still open follows the source. A
# deadline within ten minutes of the runner's clock counts as open, since the
# database's clock decides. The window is written first, then the choices, each in
# one transaction, so a failure of the second leaves the first as the source has it.
#
# **No database** (`ETL_STORAGE` is not postgres): it says so, writes nothing and
# exits 0; the tables keep their last published rows.
#
# **Output:** counts only. No value is printed.
#
# **Run:**  python notebooks/02l_contract_choices.py   (no login; the `contract_choices` Chain)

# %%
import sys
from pathlib import Path

import pandas as pd

for _p in (Path.cwd() / "notebooks", Path.cwd(), Path.cwd().parent):
    if (_p / "etl_helpers.py").exists():
        sys.path.insert(0, str(_p)); break
import etl_helpers as etl

FACT = "fact_contract_choices"
WINDOW = "dim_choice_window"
SOURCE_FACT = ("app", "contract_choices")
SOURCE_WINDOW = ("ops", "choice_deadline")
FACT_KEY = ["season_id", "team_key", "scorer_id", "choice_kind"]
WINDOW_KEY = ["season_id", "choice_kind"]
FACT_COLUMNS = FACT_KEY + ["choice", "origin", "changed_at"]
WINDOW_COLUMNS = WINDOW_KEY + ["deadline_at", "final_at"]
CLOCK_SKEW = pd.Timedelta(minutes=10)
NO_DATABASE = ("02l_contract_choices: ETL_STORAGE is not postgres; the choices are read "
               "from the database only, nothing published")


def empty(name: str) -> pd.DataFrame:
    return etl.empty_frame(etl._table_entry(name))


def source_frame(source: tuple[str, str], name: str) -> pd.DataFrame:
    """The source table as the role sees it, in the columns of the published
    table `name`; an empty frame when it shows no row."""
    columns = list(empty(name).columns)
    try:
        return etl.read_source(source[0], source[1], columns)
    except etl.TableNotFound:
        return empty(name)


def published_frame(name: str) -> pd.DataFrame:
    """What the published table holds now; an empty frame when it holds no row."""
    try:
        return etl.read_table(name)
    except etl.TableNotFound:
        return empty(name)


def keys_of(frame: pd.DataFrame, key: list[str]) -> set:
    return set(map(tuple, frame[key].to_numpy().tolist()))


def compare(source: pd.DataFrame, published: pd.DataFrame, key: list[str]) -> dict:
    """Counts of the source rows against the published ones, by key:
    `new` (key not published), `changed` (key published, other values differ),
    `same`, and `gone` (published keys the source no longer shows)."""
    merged = source.merge(published, how="left", on=key, suffixes=("", "_pub"), indicator=True)
    others = [c for c in source.columns if c not in key]
    seen = merged["_merge"].eq("both")
    differs = pd.Series(False, index=merged.index)
    for c in others:
        differs |= seen & (merged[c] != merged[f"{c}_pub"])
    return {"new": int((~seen).sum()), "changed": int(differs.sum()),
            "same": int((seen & ~differs).sum()),
            "gone": len(keys_of(published, key) - keys_of(source, key)),
            "rows": merged.loc[~seen | differs, list(source.columns)].reset_index(drop=True)}


def frozen_problems(source: pd.DataFrame, published: pd.DataFrame, now) -> list[str]:
    """A published deadline that had passed and is gone from the source or differs
    from it. A deadline still open may move or go, so it is left to the source."""
    passed = published[published["deadline_at"] < now - CLOCK_SKEW]
    both = passed.merge(source, how="left", on=WINDOW_KEY, suffixes=("_pub", ""), indicator=True)
    seen = both["_merge"].eq("both")
    gone = int((~seen).sum())
    moved = int((seen & ((both["deadline_at_pub"] != both["deadline_at"])
                         | (both["final_at_pub"] != both["final_at"]))).sum())
    problems = []
    if gone:
        problems.append(f"{WINDOW}: {gone} published deadline(s) that had passed are not in the source")
    if moved:
        problems.append(f"{WINDOW}: {moved} published deadline(s) that had passed differ from the source")
    return problems


def vanished_problems(published: pd.DataFrame, source: pd.DataFrame) -> list[str]:
    gone = len(keys_of(published, FACT_KEY) - keys_of(source, FACT_KEY))
    return [f"{FACT}: {gone} published choice(s) are not in the source"] if gone else []


def run(now=None) -> int:
    if not etl.source_available():
        print(NO_DATABASE)
        return 0
    now = pd.Timestamp.now(tz="UTC") if now is None else now
    src_fact = source_frame(SOURCE_FACT, FACT)
    src_window = source_frame(SOURCE_WINDOW, WINDOW)
    pub_fact = published_frame(FACT)
    pub_window = published_frame(WINDOW)
    problems = vanished_problems(pub_fact, src_fact) + frozen_problems(src_window, pub_window, now)
    if problems:
        for line in problems:
            print(f"FAILED: {line}")
        print("nothing written")
        return 1
    fact = compare(src_fact, pub_fact, FACT_KEY)
    window = compare(src_window, pub_window, WINDOW_KEY)
    window_gone = window["gone"]
    print(f"{FACT}: read {len(src_fact)}, new {fact['new']}, changed {fact['changed']}, same {fact['same']}")
    print(f"{WINDOW}: read {len(src_window)}, new {window['new']}, changed {window['changed']}, "
          f"same {window['same']}, open ones gone {window_gone}")
    if window["new"] or window["changed"] or window_gone:
        total = etl.write_table(WINDOW, src_window, mode="replace")
        print(f"{WINDOW}: replaced with {len(src_window)} row(s), the table holds {total}")
    else:
        print(f"{WINDOW}: nothing to write")
    if fact["new"] or fact["changed"]:
        checked = etl.write_table_checked(
            FACT, fact["rows"], reads={FACT: None},
            check=lambda stored: vanished_problems(
                empty(FACT) if stored[FACT] is None else stored[FACT], src_fact))
        if checked.problems:
            for line in checked.problems:
                print(f"FAILED: {line}")
            print(f"{FACT}: nothing written")
            return 1
        print(f"{FACT}: wrote {len(fact['rows'])} row(s), the table holds {checked.total}")
    else:
        print(f"{FACT}: nothing to write")
    return 0


def main() -> int:
    try:
        return run()
    except etl.StorageError as exc:
        print(f"FAILED: {type(exc).__name__}: {(str(exc).splitlines() or [''])[0]}")
        return 1
    except Exception as exc:
        print(f"FAILED: {type(exc).__name__} (no detail printed: it may hold a value)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
