"""#848: a player nflverse gives no years_of_experience for is written blank.

Runs 01e's shipped select-and-save cell (by its id) on a small source frame,
against the repo's registry and an empty data folder.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import etl_helpers as etl

SOURCE_COLUMNS = [
    "gsis_id", "display_name", "first_name", "last_name", "birth_date", "status",
    "latest_team", "position", "position_group", "jersey_number", "years_of_experience",
    "college_name", "college_conference", "rookie_season", "last_season", "draft_year",
    "draft_team", "draft_round", "draft_pick", "height", "weight", "pfr_id", "espn_id",
    "esb_id", "nfl_id", "otc_id", "smart_id",
]
NUMBERS = {"rookie_season": 2020, "last_season": 2026, "draft_year": 2020.0,
           "draft_round": 1.0, "draft_pick": 1.0, "height": 72.0, "weight": 200.0}


def source_player(gsis_id, years):
    row = {c: "x" for c in SOURCE_COLUMNS}
    row.update(NUMBERS, gsis_id=gsis_id, smart_id=gsis_id, status="ACT",
               years_of_experience=years)
    return row


def run_cell(folder, rows):
    nb = json.loads((REPO / "notebooks" / "01e_dim_nfl_players_seed.ipynb").read_text(encoding="utf-8"))
    cell = next(c for c in nb["cells"] if c["id"] == "3e691cb6")
    exec("".join(cell["source"]), {"pd": pd, "etl": etl, "DATA": folder, "players_raw": pd.DataFrame(rows)})


@pytest.fixture
def written(tmp_path, monkeypatch):
    """The folder after the cell ran on one player with a count and one without."""
    monkeypatch.setattr(etl.CFG, "data_dir", str(tmp_path))
    monkeypatch.delenv("ETL_STORAGE", raising=False)
    run_cell(tmp_path, [source_player("00-1", 3), source_player("00-2", None)])
    return tmp_path


def test_a_blank_on_a_later_run_replaces_a_stored_count(written):
    run_cell(written, [source_player("00-1", None), source_player("00-2", 4)])
    stored = pd.read_parquet(written / "dim_nfl_players.parquet").set_index("gsis_id")
    assert pd.isna(stored.loc["00-1", "years_of_experience"])
    assert stored.loc["00-2", "years_of_experience"] == 4
    assert str(stored["years_of_experience"].dtype) == "Int32"


def test_a_blank_years_of_experience_stays_blank(written):
    stored = pd.read_parquet(written / "dim_nfl_players.parquet").set_index("gsis_id")
    assert list(stored.index) == ["00-1", "00-2"]
    assert stored.loc["00-1", "years_of_experience"] == 3
    assert pd.isna(stored.loc["00-2", "years_of_experience"])


def test_the_file_holds_a_32_bit_whole_number_with_a_null(written):
    """What Power BI reads: the parquet type, not the pandas dtype."""
    column = pq.read_table(written / "dim_nfl_players.parquet").column("years_of_experience")
    assert column.type == pa.int32()
    assert column.null_count == 1
