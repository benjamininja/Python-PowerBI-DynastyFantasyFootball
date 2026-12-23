"""Write the first, zero-row snapshot of one new published table (#568).

    .venv/Scripts/python.exe scripts/make_empty_snapshot.py <table>

A PR that adds a published table cannot pass `check_data_model.py` or the
tests until `data/<table>.parquet` exists, and only the table's own step
writes it. This writes that file with no rows, the columns and dtypes of the
table's `docs/data_model.yml` entry, through the storage seam (`write_table`).
Commit it with the PR; the table's first real run then grows it.

It refuses, writing nothing, when the table is not in the registry, is
private or not published, already has a snapshot in the working tree or at
`HEAD`, or when `ETL_STORAGE` is `postgres`. It never touches the database.
On success it prints the table's name and its column count.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))
import etl_helpers as etl  # noqa: E402


class Refused(Exception):
    """A reason to write nothing."""


def _at_head(name: str) -> bool:
    """Is data/<name>.parquet tracked at HEAD?"""
    done = subprocess.run(["git", "cat-file", "-e", f"HEAD:data/{name}.parquet"],
                          cwd=REPO, capture_output=True)
    return done.returncode == 0


def make_empty_snapshot(name: str) -> int:
    """Write the empty first snapshot of `name`; return its column count."""
    kind = os.environ.get("ETL_STORAGE") or "parquet"
    if kind != "parquet":
        raise Refused(f"ETL_STORAGE={kind!r}: this writes the parquet snapshot only")
    if name not in etl._registry():
        raise Refused(f"{name}: not declared in docs/data_model.yml")
    if name not in etl.published_names():
        raise Refused(f"{name}: not a published table (private schema)")
    if etl._table_path(name).exists():
        raise Refused(f"{name}: a snapshot already exists in the working tree")
    if _at_head(name):
        raise Refused(f"{name}: a snapshot already exists at HEAD")
    entry = etl._table_entry(name)
    etl.write_table(name, etl.empty_frame(entry))
    return len(entry["columns"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("table")
    args = ap.parse_args(argv)
    try:
        columns = make_empty_snapshot(args.table)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    print(f"{args.table} {columns}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
