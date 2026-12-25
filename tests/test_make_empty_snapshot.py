"""scripts/make_empty_snapshot.py writes a zero-row first snapshot (#568).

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

import check_data_model as cdm
import etl_checks
import etl_helpers as etl
import make_empty_snapshot as mes

_COLUMNS = [
    {"name": "demo_id", "dtype": "str", "sql_type": "text"},
    {"name": "season", "dtype": "int64", "sql_type": "integer"},
    {"name": "score", "dtype": "float64", "sql_type": "double precision"},
    {"name": "seen_at", "dtype": "datetime64[us, UTC]", "sql_type": "timestamptz"},
]
_TABLES = [
    {"name": "fact_demo", "type": "fact", "schema": "football", "grain": "demo_id",
     "columns": _COLUMNS},
    {"name": "priv_demo", "type": "fact", "schema": "ops", "grain": "demo_id",
     "columns": _COLUMNS},
    # tracked at HEAD in this repo, so it is refused whatever the folder holds
    {"name": "dim_season", "type": "dim", "schema": "football", "grain": "season",
     "columns": [{"name": "season", "dtype": "int64", "sql_type": "integer"}]},
]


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
    return data


def _run(table, capsys):
    rc = mes.main([table])
    out = capsys.readouterr()
    return rc, out.out, out.err


def test_writes_a_zero_row_table_with_the_registry_columns(snap, capsys):
    rc, out, err = _run("fact_demo", capsys)
    assert (rc, out, err) == (0, "fact_demo 4\n", "")
    df = pd.read_parquet(snap / "fact_demo.parquet")
    assert len(df) == 0
    assert list(df.columns) == [c["name"] for c in _COLUMNS]
    assert [str(d) for d in df.dtypes[1:]] == ["int64", "float64", "datetime64[us, UTC]"]
    assert len(etl.read_table("fact_demo")) == 0


def test_the_empty_snapshot_passes_check_data_model(snap, capsys, monkeypatch):
    _run("fact_demo", capsys)
    registry = {"tables": [_TABLES[0]], "other_tables": []}
    monkeypatch.setattr(cdm, "key_errors", lambda t, by_name: [])
    monkeypatch.setattr(cdm, "sql_type_errors", lambda t: [])
    monkeypatch.setattr(cdm, "model_errors", lambda data: [])
    assert cdm.validate(registry) == 0
    assert "FAIL" not in capsys.readouterr().out


def test_refuses_a_table_not_in_the_registry(snap, capsys):
    rc, out, err = _run("fact_nope", capsys)
    assert rc == 1 and out == "" and "not declared" in err
    assert list(snap.iterdir()) == []


def test_refuses_a_private_table(snap, capsys):
    rc, out, err = _run("priv_demo", capsys)
    assert rc == 1 and out == "" and "not a published table" in err
    assert list(snap.iterdir()) == []


def test_refuses_when_a_snapshot_is_in_the_working_tree(snap, capsys):
    (snap / "fact_demo.parquet").write_bytes(b"keep")
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 1 and out == "" and "working tree" in err
    assert (snap / "fact_demo.parquet").read_bytes() == b"keep"


def test_refuses_when_a_snapshot_is_at_head(snap, capsys):
    rc, out, err = _run("dim_season", capsys)
    assert rc == 1 and out == "" and "at HEAD" in err
    assert list(snap.iterdir()) == []


@pytest.mark.parametrize("kind", ["postgres", "mongo"])
def test_refuses_when_etl_storage_is_not_parquet(snap, capsys, monkeypatch, kind):
    monkeypatch.setenv("ETL_STORAGE", kind)
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 1 and out == "" and "ETL_STORAGE" in err
    assert list(snap.iterdir()) == []


def test_a_second_run_refuses(snap, capsys):
    assert _run("fact_demo", capsys)[0] == 0
    before = (snap / "fact_demo.parquet").read_bytes()
    rc, out, err = _run("fact_demo", capsys)
    assert rc == 1 and out == "" and "already exists" in err
    assert (snap / "fact_demo.parquet").read_bytes() == before


def test_a_zero_row_first_snapshot_is_not_a_collapse():
    assert etl_checks.check_shrink(0, None) is None
    assert etl_checks.check_shrink(0, 0) is None
    assert etl_checks.check_shrink(120, 0) is None


def test_the_gates_pass_an_empty_snapshot_and_its_first_real_run(snap, capsys):
    _run("fact_demo", capsys)
    registry = etl_checks.load_registry(etl.REGISTRY_PATH)
    empty = etl_checks.run_suite(["fact_demo"], registry=registry, data_dir=snap,
                                 head_rows=lambda name: None)
    assert all(r.ok for r in empty if r.tier == "gate")
    ts = pd.Timestamp("2026-01-01", tz="UTC").as_unit("us")
    etl.write_table("fact_demo", pd.DataFrame({
        "demo_id": ["a", "b"], "season": [2026, 2026], "score": [1.0, 2.0], "seen_at": [ts, ts]}))
    real = etl_checks.run_suite(["fact_demo"], registry=registry, data_dir=snap,
                                head_rows=lambda name: 0)
    assert [(r.check, r.detail) for r in real if r.tier == "gate" and not r.ok] == []
