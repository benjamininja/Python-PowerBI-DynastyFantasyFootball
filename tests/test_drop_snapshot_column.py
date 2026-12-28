"""scripts/drop_snapshot_column.py takes a flagged column out of a snapshot (#521).

Built on a small registry and a temporary snapshot folder, never on data/.
"""
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import drop_snapshot_column as dsc
import etl_checks
import etl_helpers as etl

_KEPT = [
    {"name": "demo_id", "dtype": "str", "sql_type": "text"},
    {"name": "season", "dtype": "int64", "sql_type": "integer"},
    {"name": "score", "dtype": "float64", "sql_type": "double precision"},
]
_GONE = {"name": "old_rank", "dtype": "float64", "sql_type": "double precision"}
_DROPS = [{"column": "old_rank", "ticket": 521}]
_TABLES = [
    {"name": "fact_demo", "type": "fact", "schema": "football", "grain": "demo_id",
     "columns": _KEPT, "drops": _DROPS},
    {"name": "fact_plain", "type": "fact", "schema": "football", "grain": "demo_id",
     "columns": _KEPT},
    {"name": "priv_demo", "type": "fact", "schema": "ops", "grain": "demo_id",
     "columns": _KEPT, "drops": _DROPS},
    {"name": "fact_absent", "type": "fact", "schema": "football", "grain": "demo_id",
     "columns": _KEPT, "drops": _DROPS},
]
_ROWS = pd.DataFrame({
    "demo_id": ["c", "a", "b"], "season": [2026, 2025, 2026],
    "old_rank": [3.0, None, 1.5], "score": [0.5, 2.0, None]})


@pytest.fixture
def snap(tmp_path, monkeypatch):
    registry = tmp_path / "data_model.yml"
    registry.write_text(yaml.safe_dump({"tables": _TABLES, "other_tables": []}))
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setattr(etl, "REGISTRY_PATH", registry)
    monkeypatch.setattr(etl.CFG, "data_dir", data, raising=False)
    monkeypatch.setattr(etl, "DATA", data)
    monkeypatch.delenv("ETL_STORAGE", raising=False)
    for name in ("fact_demo", "fact_plain", "priv_demo"):
        _ROWS.to_parquet(data / f"{name}.parquet", index=False)
    return data


def _run(table, capsys):
    rc = dsc.main([table])
    out = capsys.readouterr()
    return rc, out.out, out.err


def _bytes(snap):
    return {p.name: p.read_bytes() for p in sorted(snap.iterdir())}


def test_the_named_column_goes_and_nothing_else_changes(snap, capsys):
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 0 and err == ""
    assert out.splitlines()[-1] == "fact_demo dropped old_rank rows 3 -> 3"
    after = pd.read_parquet(snap / "fact_demo.parquet")
    assert list(after.columns) == ["demo_id", "season", "score"]
    pd.testing.assert_frame_equal(after, _ROWS[["demo_id", "season", "score"]])
    assert after["demo_id"].tolist() == ["c", "a", "b"]


def test_the_output_names_the_table_the_columns_and_the_count_never_a_row(snap, capsys):
    _, out, _ = _run("fact_demo", capsys)
    assert "old_rank" in out and "rows 3 -> 3" in out
    assert "1.5" not in out and "2026" not in out


def test_the_gates_pass_the_snapshot_that_is_left(snap, capsys):
    _run("fact_demo", capsys)
    registry = etl_checks.load_registry(etl.REGISTRY_PATH)
    results = etl_checks.run_suite(["fact_demo"], registry=registry, data_dir=snap,
                                   head_rows=lambda name: 3)
    assert [(r.check, r.detail) for r in results if r.tier == "gate" and not r.ok] == []


def test_the_gates_refuse_the_snapshot_before_the_script_runs(snap):
    registry = etl_checks.load_registry(etl.REGISTRY_PATH)
    results = etl_checks.run_suite(["fact_demo"], registry=registry, data_dir=snap,
                                   head_rows=lambda name: 3)
    failed = [r for r in results if r.tier == "gate" and not r.ok]
    assert [r.check for r in failed] == ["schema"] and "old_rank" in failed[0].detail


def test_refuses_a_table_not_in_the_registry(snap, capsys):
    before = _bytes(snap)
    rc, out, err = _run("fact_nope", capsys)
    assert rc == 1 and out == "" and "not declared" in err
    assert _bytes(snap) == before


def test_refuses_a_private_table(snap, capsys):
    before = _bytes(snap)
    rc, out, err = _run("priv_demo", capsys)
    assert rc == 1 and out == "" and "not a published table" in err
    assert _bytes(snap) == before


def test_refuses_a_table_with_no_snapshot(snap, capsys):
    before = _bytes(snap)
    rc, out, err = _run("fact_absent", capsys)
    assert rc == 1 and out == "" and "no snapshot" in err
    assert _bytes(snap) == before


def test_refuses_a_table_with_no_drops_entry(snap, capsys):
    before = _bytes(snap)
    rc, out, err = _run("fact_plain", capsys)
    assert rc == 1 and out == "" and "drops:" in err
    assert _bytes(snap) == before


def test_a_second_run_refuses_and_leaves_the_file(snap, capsys):
    assert _run("fact_demo", capsys)[0] == 0
    before = _bytes(snap)
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 1 and out == "" and "drops:" in err
    assert _bytes(snap) == before


def test_refuses_a_column_that_is_neither_declared_nor_flagged(snap, capsys):
    stray = _ROWS.assign(stray_col=1)
    stray.to_parquet(snap / "fact_demo.parquet", index=False)
    before = _bytes(snap)
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 1 and " dropped " not in out and "stray_col" in err and "refuses" in err
    assert _bytes(snap) == before


@pytest.mark.parametrize("kind", ["postgres", "mongo"])
def test_refuses_when_etl_storage_is_not_parquet(snap, capsys, monkeypatch, kind):
    monkeypatch.setenv("ETL_STORAGE", kind)
    before = _bytes(snap)
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 1 and out == "" and "ETL_STORAGE" in err
    assert _bytes(snap) == before
