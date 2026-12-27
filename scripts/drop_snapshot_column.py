"""Take a dropped column out of one published table's snapshot (#521).

    .venv/Scripts/python.exe scripts/drop_snapshot_column.py <table>

A PR that drops a column (ADR-0018 decision 3, the `drops:` path of #534)
cannot pass the Table Gates of `run_pipeline.py --check-only` or the storage
tests while `data/<table>.parquet` still holds it, and a table no scheduled step
writes any more will not publish itself without the column. This reads the
published file, leaves out each column the table's own `drops:` entry names
(`etl.without_dropped_columns`, the one place that holds that rule), and writes
it back through the storage seam (`write_table`). Every other column, every row
and the row order stay as they are. Commit the file with the PR.

It refuses, writing nothing, when `ETL_STORAGE` is `postgres`, when the table is
not in the registry or not published, when there is no snapshot, when the file
holds none of the columns `drops:` names, or when the seam refuses what is left
(a column neither declared nor flagged). It never touches the database. On
success it prints the table's name, the column names left out and the row
count before and after, never a row.
"""
import argparse
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_helpers as etl  # noqa: E402


class Refused(Exception):
    """A reason to write nothing."""


def drop_snapshot_column(name: str) -> tuple[list[str], int, int]:
    """Rewrite the snapshot of `name` without its flagged columns; return the
    column names left out and the row count before and after."""
    kind = os.environ.get("ETL_STORAGE") or "parquet"
    if kind != "parquet":
        raise Refused(f"ETL_STORAGE={kind!r}: this writes the parquet snapshot only")
    if name not in etl._registry():
        raise Refused(f"{name}: not declared in docs/data_model.yml")
    if name not in etl.published_names():
        raise Refused(f"{name}: not a published table (private schema)")
    entry = etl._table_entry(name)
    try:
        stored = etl.read_stored(name)
    except etl.TableNotFound:
        raise Refused(f"{name}: no snapshot in the working tree") from None
    left = [d["column"] for d in entry.get("drops") or [] if d["column"] in stored.columns]
    if not left:
        raise Refused(f"{name}: the snapshot holds no column that its drops: entry names")
    kept = etl.without_dropped_columns(stored, entry)
    try:
        rows = etl.write_table(name, kept)
    except etl.StorageError as exc:
        raise Refused(f"{name}: the seam refuses what is left: {exc}") from None
    return left, len(stored), rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("table")
    args = ap.parse_args(argv)
    try:
        left, before, after = drop_snapshot_column(args.table)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    print(f"{args.table} dropped {','.join(left)} rows {before} -> {after}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
